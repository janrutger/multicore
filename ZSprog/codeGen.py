# codeGen.py
from dataclasses import dataclass
from transformer import (
    Program,
    Block,
    StructDef,
    NewExpr,
    FieldRead,
    FieldAssign,
    FieldIndexRead,
    FieldIndexAssign,
    Assign,
    IndexAssign,
    IndexRead,
    Poke,
    BinOp,
    ToFp,
    FromFp,
    MulFp,
    DivFp,
    Alloc,
    Free,
    HeapInit,
    ContextCall,
    SyncStmt,
    AtomicBlock,
    Cond,
    IfStmt,
    RepeatTimes,
    RepeatUntil,
    MatchStmt,
    MatchValueArm,
    MatchCondArm,
    MatchDefaultArm,
    KeyRead,
    PrtcStmt,
    PlotStmt,
    resolve_constants,
)
from assemblerV3 import assemble
from post_opt import optimize_asm
from std_mem import StdMemEmitter, PrivateSlotEmitter
from std_io import StdIoEmitter
from std_fixpoint import StdFixedPointEmitter

ALL_REGS = ("I", "A", "B", "C", "K", "L", "M", "X", "Y", "Z")
SLOT_BASE_REG = "X"
PAYLOAD_OFFSET = 3  # 3 headerwoorden in std_mem (+0 lock, +1 status, +2 size)
SLOT_HEADER_SIZE = 4
MAX_SLOTS_PER_CPU = 3
SLOT_ID_OFFSET = 1
SLOT_BODY_OFFSET = 2  # +0 slot_base (in X), +1 slot_id, +2.. lokale vars & temps
HEAP_HEADER_SIZE = 3  # +0 lock, +1 status, +2 size

ParamSpec = tuple[str, int, str | None]  # (kind, payload_offset, struct_type)


@dataclass
class FieldMeta:
    index: int
    kind: str = "scalar"
    payload_offset: int = 0
    struct_type: str | None = None


@dataclass
class VarEntry:
    name: str
    addr: int | None = None
    slot_offset: int | None = None
    size: int = 1
    segment: str = "PRIVATE"
    kind: str = "scalar"  # "scalar" | "pointer" | "block"
    payload_offset: int = 0
    struct_type: str | None = None


class SymbolTable:
    def __init__(self) -> None:
        self._entries: dict[str, VarEntry] = {}

    def declare(
        self,
        name: str,
        *,
        addr: int | None = None,
        slot_offset: int | None = None,
        size: int = 1,
        segment: str = "PRIVATE",
        kind: str = "scalar",
        payload_offset: int = 0,
        struct_type: str | None = None,
    ) -> VarEntry:
        if name in self._entries:
            raise NameError(f"Variabele '{name}' is al gedeclareerd")
        entry = VarEntry(
            name=name,
            addr=addr,
            slot_offset=slot_offset,
            size=size,
            segment=segment,
            kind=kind,
            payload_offset=payload_offset,
            struct_type=struct_type,
        )
        self._entries[name] = entry
        return entry

    def get(self, name: str) -> VarEntry:
        if name not in self._entries:
            raise NameError(f"Onbekende variabele '{name}'")
        return self._entries[name]


class TempAllocator:
    """Beheert tijdelijke slots (als vaste adressen voor CPU0 of relatieve offsets voor CONTEXT)."""

    def __init__(self, start_val: int, end_val: int) -> None:
        self._next_val = start_val
        self._end_val = end_val
        self._free_list: list[int] = []

    def acquire(self) -> int:
        if self._free_list:
            return self._free_list.pop()
        if self._next_val > self._end_val:
            raise MemoryError("PRIVATE-slotlimiet overschreden voor tijdelijke slots")
        val = self._next_val
        self._next_val += 1
        return val

    def release(self, val: int) -> None:
        self._free_list.append(val)


@dataclass(frozen=True)
class SlotLayout:
    """Beschrijft de PRIVATE-slotindeling voor een CPU (4-woorden header + 3 slots)."""

    priv_start: int
    priv_end: int
    pool_size: int

    @property
    def priv_total_size(self) -> int:
        return self.priv_end - self.priv_start + 1

    @property
    def slots_base_start(self) -> int:
        return self.priv_start + SLOT_HEADER_SIZE

    def slot_bounds(self, slot_index: int) -> tuple[int, int]:
        if not (0 <= slot_index < MAX_SLOTS_PER_CPU):
            raise ValueError(
                f"Ongeldige slot_index {slot_index} (moet 0..{MAX_SLOTS_PER_CPU - 1} zijn)"
            )
        base = self.slots_base_start + slot_index * self.pool_size
        limit = base + self.pool_size - 1
        return base, limit


def _resolve_memory_bounds(program: Program) -> tuple[int, int, int, int]:
    """Geeft (shared_start, shared_end, private_start, private_end) op basis van MAP."""
    sizes = {entry.section.upper(): entry.size for entry in program.map_config.memory}
    prog_size = sizes.get("PROGRAM", 1024)
    shared_size = sizes.get("SHARED", 1024)
    private_size = sizes.get("PRIVATE", 512)

    shared_start = prog_size
    shared_end = shared_start + shared_size - 1
    private_start = prog_size + shared_size
    private_end = private_start + private_size - 1
    return shared_start, shared_end, private_start, private_end


def _build_slot_layout(program: Program, priv_start: int, priv_end: int) -> SlotLayout:
    priv_total_size = priv_end - priv_start + 1
    pool_size = program.map_config.pool
    if pool_size is None:
        pool_size = max(1, (priv_total_size - SLOT_HEADER_SIZE) // MAX_SLOTS_PER_CPU)
    if pool_size < 1:
        raise ValueError("POOL moet minimaal 1 woord zijn")

    layout = SlotLayout(priv_start=priv_start, priv_end=priv_end, pool_size=pool_size)

    _, slot0_limit = layout.slot_bounds(0)
    if slot0_limit > priv_end:
        raise MemoryError(
            f"POOL ({pool_size}) + {SLOT_HEADER_SIZE} headerwoorden past niet in PRIVATE ({priv_total_size} woorden)"
        )

    total_needed_3_slots = SLOT_HEADER_SIZE + (MAX_SLOTS_PER_CPU * pool_size)
    if total_needed_3_slots > priv_total_size:
        print(
            f"WAARSCHUWING: {SLOT_HEADER_SIZE} header + {MAX_SLOTS_PER_CPU}x POOL ({pool_size}) = "
            f"{total_needed_3_slots} woorden past niet in PRIVATE ({priv_total_size} woorden)."
        )

    return layout


def _register_structs_from_block(block: Block, structs: dict[str, StructDef]) -> None:
    if not block.declare:
        return
    for s_def in block.declare.structs:
        structs[s_def.name] = s_def


def _build_struct_field_table(
    s_def: StructDef,
    symbols: SymbolTable | None = None,
) -> dict[str, FieldMeta]:
    table: dict[str, FieldMeta] = {}
    for idx, f in enumerate(s_def.fields):
        kind = "scalar"
        payload_offset = 0
        struct_type = f.expr.struct_name if isinstance(f.expr, NewExpr) else None

        if isinstance(f.expr, (Alloc, NewExpr)):
            kind = "pointer"
            payload_offset = HEAP_HEADER_SIZE
        elif isinstance(f.expr, str) and symbols is not None and f.expr in symbols._entries:
            src = symbols.get(f.expr)
            if src.kind == "block":
                kind = "pointer"
                payload_offset = 0
            elif src.kind == "pointer":
                kind = "pointer"
                payload_offset = src.payload_offset
                struct_type = src.struct_type

        table[f.name] = FieldMeta(
            index=idx,
            kind=kind,
            payload_offset=payload_offset,
            struct_type=struct_type,
        )
    return table


def _init_field_tables(
    structs: dict[str, StructDef],
    symbols: SymbolTable | None = None,
    existing: dict[str, dict[str, FieldMeta]] | None = None,
) -> dict[str, dict[str, FieldMeta]]:
    tables: dict[str, dict[str, FieldMeta]] = existing if existing is not None else {}
    for name, s_def in structs.items():
        if name not in tables:
            tables[name] = _build_struct_field_table(s_def, symbols)
    return tables


def _resolve_field_meta(
    base_name: str,
    field_name: str,
    symbols: SymbolTable,
    structs: dict[str, StructDef],
    field_tables: dict[str, dict[str, FieldMeta]],
) -> FieldMeta:
    entry = symbols.get(base_name)
    if not entry.struct_type:
        raise TypeError(
            f"Variabele '{base_name}' is geen STRUCT-instantie (kan veld '{field_name}' niet lezen/schrijven)"
        )
    s_def = structs.get(entry.struct_type)
    if s_def is None:
        raise NameError(f"Onbekend STRUCT-type '{entry.struct_type}' op variabele '{base_name}'")
    ftable = field_tables.setdefault(entry.struct_type, _build_struct_field_table(s_def, symbols))
    if field_name not in ftable:
        raise AttributeError(
            f"STRUCT '{entry.struct_type}' heeft geen veld '{field_name}'"
        )
    return ftable[field_name]


def _resolve_field_index(
    base_name: str,
    field_name: str,
    symbols: SymbolTable,
    structs: dict[str, StructDef],
    field_tables: dict[str, dict[str, FieldMeta]] | None = None,
) -> int:
    if field_tables is not None:
        return _resolve_field_meta(base_name, field_name, symbols, structs, field_tables).index
    entry = symbols.get(base_name)
    if not entry.struct_type:
        raise TypeError(
            f"Variabele '{base_name}' is geen STRUCT-instantie (kan veld '{field_name}' niet lezen/schrijven)"
        )
    s_def = structs.get(entry.struct_type)
    if s_def is None:
        raise NameError(f"Onbekend STRUCT-type '{entry.struct_type}' op variabele '{base_name}'")
    for idx, f in enumerate(s_def.fields):
        if f.name == field_name:
            return idx
    raise AttributeError(
        f"STRUCT '{entry.struct_type}' heeft geen veld '{field_name}'"
    )


def _infer_expr_pointer_meta(
    value: object,
    symbols: SymbolTable,
    structs: dict[str, StructDef],
    field_tables: dict[str, dict[str, FieldMeta]],
) -> tuple[str, int, str | None]:
    if isinstance(value, NewExpr):
        if value.struct_name not in structs:
            raise NameError(f"Onbekende STRUCT '{value.struct_name}'")
        return "pointer", HEAP_HEADER_SIZE, value.struct_name

    if isinstance(value, Alloc):
        return "pointer", HEAP_HEADER_SIZE, None

    if isinstance(value, str):
        src_entry = symbols.get(value)
        if src_entry.kind == "block":
            return "pointer", 0, None
        return src_entry.kind, src_entry.payload_offset, src_entry.struct_type

    if isinstance(value, FieldRead):
        base_entry = symbols.get(value.base)
        if base_entry.struct_type and base_entry.struct_type in field_tables:
            fmeta = field_tables[base_entry.struct_type].get(value.field)
            if fmeta is not None:
                return fmeta.kind, fmeta.payload_offset, fmeta.struct_type

    return "scalar", 0, None


def _emit_compute_field_addr_in_i(
    base_name: str,
    field_name: str,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempAllocator,
    use_slot_rel: bool,
    lines: list[str],
    structs: dict[str, StructDef],
    field_tables: dict[str, dict[str, FieldMeta]],
) -> FieldMeta:
    fmeta = _resolve_field_meta(base_name, field_name, symbols, structs, field_tables)
    _emit_compute_index_addr_in_i(
        base_name=base_name,
        index_expr=fmeta.index,
        symbols=symbols,
        heap=heap,
        temps=temps,
        use_slot_rel=use_slot_rel,
        lines=lines,
        structs=structs,
        field_tables=field_tables,
    )
    return fmeta


def _emit_compute_field_index_addr_in_i(
    base_name: str,
    field_name: str,
    index_expr: object,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempAllocator,
    use_slot_rel: bool,
    lines: list[str],
    live_regs: set[str] | None = None,
    io: StdIoEmitter | None = None,
    fp: StdFixedPointEmitter | None = None,
    structs: dict[str, StructDef] | None = None,
    field_tables: dict[str, dict[str, FieldMeta]] | None = None,
) -> None:
    struct_reg = structs or {}
    ftables = field_tables or {}
    fmeta = _resolve_field_meta(base_name, field_name, symbols, struct_reg, ftables)

    # 1. Bereken adres van het structveld zelf en lees de opgeslagen pointerwaarde in I
    _emit_compute_index_addr_in_i(
        base_name=base_name,
        index_expr=fmeta.index,
        symbols=symbols,
        heap=heap,
        temps=temps,
        use_slot_rel=use_slot_rel,
        lines=lines,
        live_regs=live_regs,
        io=io,
        fp=fp,
        structs=struct_reg,
        field_tables=ftables,
    )
    lines.append("LDX I 0")

    # 2. Tel payload_offset erbij op (3 bij ALLOC/NEW, 0 bij block/zonder header)
    if fmeta.payload_offset != 0:
        off_reg = _pick_distinct_reg("B", {SLOT_BASE_REG, "I"} | (live_regs or set()))
        lines.append(f"LDI {off_reg} {fmeta.payload_offset}")
        lines.append(f"ADD I {off_reg}")

    # 3. Evalueer index en tel bij I op
    need_save_i = isinstance(
        index_expr,
        (BinOp, IndexRead, FieldRead, FieldIndexRead, NewExpr, Alloc, KeyRead, ToFp, FromFp, MulFp, DivFp),
    )
    saved_i_slot: int | None = None
    if need_save_i:
        saved_i_slot = temps.acquire()
        _emit_store_temp(saved_i_slot, "I", use_slot_rel, lines)

    active_live = {SLOT_BASE_REG, "I"} | (live_regs or set())
    idx_target = _pick_distinct_reg("B", active_live)
    idx_scratch = _pick_distinct_reg("C", active_live, {idx_target})

    _emit_eval_expr(
        index_expr,
        target_reg=idx_target,
        scratch_reg=idx_scratch,
        symbols=symbols,
        heap=heap,
        temps=temps,
        use_slot_rel=use_slot_rel,
        lines=lines,
        io=io,
        fp=fp,
        structs=struct_reg,
        field_tables=ftables,
    )

    if saved_i_slot is not None:
        _emit_load_temp(saved_i_slot, "I", use_slot_rel, lines)
        temps.release(saved_i_slot)

    lines.append(f"ADD I {idx_target}")


def _emit_save_reg(src_reg: str, save_reg: str, forbidden: set[str], lines: list[str]) -> None:
    if save_reg == SLOT_BASE_REG or save_reg in forbidden or save_reg == src_reg:
        raise ValueError(f"Ongeldig save_reg '{save_reg}' voor '{src_reg}'")
    lines.append(f"LD {save_reg} {src_reg}")


def _emit_restore_reg(dst_reg: str, save_reg: str, lines: list[str]) -> None:
    lines.append(f"LD {dst_reg} {save_reg}")


def _emit_init_all_registers(lines: list[str], exclude: set[str] | None = None) -> None:
    """Initialiseert architecturale registers op 0 (met optionele uitsluitingen)."""
    skipped = exclude or set()
    lines.append("; --- init all registers ---")
    for reg in ALL_REGS:
        if reg not in skipped:
            lines.append(f"LDI {reg} 0")


def _pick_distinct_reg(
    preferred: str,
    live_regs: set[str],
    extra_blocked: set[str] | None = None,
) -> str:
    blocked = live_regs | {SLOT_BASE_REG} | (extra_blocked or set())
    if preferred not in blocked:
        return preferred
    for cand in ("K", "L", "M", "C", "B", "A", "Y", "Z"):
        if cand not in blocked:
            return cand
    raise RuntimeError("Geen vrij scratch-register beschikbaar")


def _emit_set_i_to_slot_base(lines: list[str]) -> None:
    """
    Zet I op slot_base (uit SLOT_BASE_REG / X).
    Leest: X. Overschrijft: I.
    Let op: een eerder in I berekend adres gaat verloren tenzij het vooraf is bewaard.
    """
    lines.append("LDI I 0")
    lines.append(f"ADD I {SLOT_BASE_REG}")


def _emit_load_slot_var(entry: VarEntry, reg: str, lines: list[str]) -> None:
    assert entry.slot_offset is not None
    _emit_set_i_to_slot_base(lines)
    lines.append(f"LDX {reg} {entry.slot_offset}")


def _emit_store_slot_var(entry: VarEntry, reg: str, lines: list[str]) -> None:
    assert entry.slot_offset is not None
    _emit_set_i_to_slot_base(lines)
    lines.append(f"STX {reg} {entry.slot_offset}")


def _emit_load_temp(temp_slot: int, reg: str, use_slot_rel: bool, lines: list[str]) -> None:
    if use_slot_rel:
        _emit_set_i_to_slot_base(lines)
        lines.append(f"LDX {reg} {temp_slot}")
    else:
        lines.append(f"LDM {reg} {temp_slot}")


def _emit_store_temp(temp_slot: int, reg: str, use_slot_rel: bool, lines: list[str]) -> None:
    if use_slot_rel:
        _emit_set_i_to_slot_base(lines)
        lines.append(f"STX {reg} {temp_slot}")
    else:
        lines.append(f"STO {reg} {temp_slot}")


def _emit_heap_ptr_into_reg(
    entry: VarEntry,
    out_reg: str,
    lines: list[str],
) -> None:
    """Laadt het basisadres van een heap-pointer in `out_reg` (zonder payload_offset of index)."""
    if entry.segment == "PRIVATE" and entry.slot_offset is not None:
        _emit_load_slot_var(entry, out_reg, lines)
    else:
        assert entry.addr is not None
        lines.append(f"LDM {out_reg} {entry.addr}")


def _emit_compute_index_addr_in_i(
    base_name: str,
    index_expr: object,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempAllocator,
    use_slot_rel: bool,
    lines: list[str],
    live_regs: set[str] | None = None,
    io: StdIoEmitter | None = None,
    fp: StdFixedPointEmitter | None = None,
    structs: dict[str, StructDef] | None = None,
    field_tables: dict[str, dict[str, FieldMeta]] | None = None,
) -> None:
    entry = symbols.get(base_name)
    if entry.kind in ("block", "pointer"):
        if entry.segment == "PRIVATE" and entry.slot_offset is not None:
            _emit_load_slot_var(entry, "I", lines)
        elif entry.addr is not None:
            if entry.kind == "block":
                lines.append(f"LDI I {entry.addr}")
            else:
                lines.append(f"LDM I {entry.addr}")
        else:
            raise AssertionError(
                f"Variabele '{base_name}' (kind={entry.kind}) heeft geen adres of slot_offset"
            )
    else:
        raise TypeError(
            f"Variabele '{base_name}' (kind={entry.kind}) ondersteunt geen indexering"
        )

    if entry.payload_offset != 0:
        offset_reg = _pick_distinct_reg("B", {SLOT_BASE_REG, "I"} | (live_regs or set()))
        lines.append(f"LDI {offset_reg} {entry.payload_offset}")
        lines.append(f"ADD I {offset_reg}")

    need_save_i = isinstance(
        index_expr,
        (BinOp, IndexRead, FieldRead, FieldIndexRead, NewExpr, Alloc, KeyRead, ToFp, FromFp, MulFp, DivFp),
    )
    saved_i_slot: int | None = None
    if need_save_i:
        saved_i_slot = temps.acquire()
        _emit_store_temp(saved_i_slot, "I", use_slot_rel, lines)

    active_live = {SLOT_BASE_REG, "I"} | (live_regs or set())
    idx_target = _pick_distinct_reg("B", active_live)
    idx_scratch = _pick_distinct_reg("C", active_live, {idx_target})

    _emit_eval_expr(
        index_expr,
        target_reg=idx_target,
        scratch_reg=idx_scratch,
        symbols=symbols,
        heap=heap,
        temps=temps,
        use_slot_rel=use_slot_rel,
        lines=lines,
        io=io,
        fp=fp,
        structs=structs,
        field_tables=field_tables,
    )

    if saved_i_slot is not None:
        _emit_load_temp(saved_i_slot, "I", use_slot_rel, lines)
        temps.release(saved_i_slot)

    lines.append(f"ADD I {idx_target}")


def _emit_new_struct(
    expr: NewExpr,
    target_reg: str,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempAllocator,
    use_slot_rel: bool,
    lines: list[str],
    live_regs: set[str] | None = None,
    io: StdIoEmitter | None = None,
    fp: StdFixedPointEmitter | None = None,
    structs: dict[str, StructDef] | None = None,
    field_tables: dict[str, dict[str, FieldMeta]] | None = None,
) -> None:
    if heap is None:
        raise RuntimeError(
            f"NEW {expr.struct_name} gebruikt voordat HEAP(base, size) is aangeroepen"
        )
    struct_registry = structs or {}
    s_def = struct_registry.get(expr.struct_name)
    if s_def is None:
        raise NameError(f"Onbekende STRUCT '{expr.struct_name}' in NEW")

    field_count = len(s_def.fields)
    alloc_size = max(1, field_count)
    active_live = {SLOT_BASE_REG, target_reg} | (live_regs or set())

    size_reg = _pick_distinct_reg("C", active_live)
    lines.append(f"LDI {size_reg} {alloc_size}")
    heap.emit_alloc(size_reg=size_reg, out_reg=target_reg, lines=lines)

    # Bewaar pointer-basisadres in een temp-slot tijdens veld-initialisatie
    ptr_slot = temps.acquire()
    _emit_store_temp(ptr_slot, target_reg, use_slot_rel, lines)

    for idx, field in enumerate(s_def.fields):
        # I = ptr_base + HEAP_HEADER_SIZE + idx
        _emit_load_temp(ptr_slot, "I", use_slot_rel, lines)
        lines.append(f"LDI B {HEAP_HEADER_SIZE + idx}")
        lines.append("ADD I B")
        _emit_save_reg(src_reg="I", save_reg="Y", forbidden={SLOT_BASE_REG}, lines=lines)

        _emit_eval_expr(
            field.expr,
            target_reg="A",
            scratch_reg="B",
            symbols=symbols,
            heap=heap,
            temps=temps,
            use_slot_rel=use_slot_rel,
            lines=lines,
            live_regs={SLOT_BASE_REG, "I", "Y"},
            io=io,
            fp=fp,
            structs=struct_registry,
            field_tables=field_tables,
        )
        _emit_restore_reg(dst_reg="I", save_reg="Y", lines=lines)
        lines.append("STX A 0")

    _emit_load_temp(ptr_slot, target_reg, use_slot_rel, lines)
    temps.release(ptr_slot)


def _emit_load_into_reg(
    operand: object,
    reg: str,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempAllocator,
    use_slot_rel: bool,
    lines: list[str],
    live_regs: set[str] | None = None,
    io: StdIoEmitter | None = None,
    fp: StdFixedPointEmitter | None = None,
    structs: dict[str, StructDef] | None = None,
    field_tables: dict[str, dict[str, FieldMeta]] | None = None,
) -> None:
    active_live = {SLOT_BASE_REG, reg} | (live_regs or set())

    if isinstance(operand, int):
        lines.append(f"LDI {reg} {operand}")
    elif isinstance(operand, str):
        entry = symbols.get(operand)
        if entry.segment == "PRIVATE" and entry.slot_offset is not None:
            _emit_load_slot_var(entry, reg, lines)
        elif entry.kind == "block":
            assert entry.addr is not None
            lines.append(f"LDI {reg} {entry.addr}")
        else:
            assert entry.addr is not None
            lines.append(f"LDM {reg} {entry.addr}")
    elif isinstance(operand, NewExpr):
        _emit_new_struct(
            expr=operand,
            target_reg=reg,
            symbols=symbols,
            heap=heap,
            temps=temps,
            use_slot_rel=use_slot_rel,
            lines=lines,
            live_regs=active_live,
            io=io,
            fp=fp,
            structs=structs,
            field_tables=field_tables,
        )
    elif isinstance(operand, Alloc):
        if heap is None:
            raise RuntimeError("ALLOC gebruikt voordat HEAP(base, size) is aangeroepen")
        size_target = _pick_distinct_reg("C", active_live)
        size_scratch = _pick_distinct_reg("B", active_live, {size_target})
        _emit_eval_expr(
            operand.size,
            size_target,
            size_scratch,
            symbols,
            heap,
            temps,
            use_slot_rel,
            lines,
            live_regs=active_live | {size_target},
            io=io,
            fp=fp,
            structs=structs,
            field_tables=field_tables,
        )
        heap.emit_alloc(size_reg=size_target, out_reg=reg, lines=lines)
    elif isinstance(operand, KeyRead):
        if io is None:
            raise RuntimeError("KEY is alleen beschikbaar op CPU0 met een actieve IO-emitter")
        io.emit_key(out_reg=reg, lines=lines)
    elif isinstance(operand, IndexRead):
        _emit_compute_index_addr_in_i(
            base_name=operand.base,
            index_expr=operand.index,
            symbols=symbols,
            heap=heap,
            temps=temps,
            use_slot_rel=use_slot_rel,
            lines=lines,
            live_regs=active_live,
            io=io,
            fp=fp,
            structs=structs,
            field_tables=field_tables,
        )
        lines.append(f"LDX {reg} 0")
    elif isinstance(operand, FieldIndexRead):
        _emit_compute_field_index_addr_in_i(
            base_name=operand.base,
            field_name=operand.field,
            index_expr=operand.index,
            symbols=symbols,
            heap=heap,
            temps=temps,
            use_slot_rel=use_slot_rel,
            lines=lines,
            live_regs=active_live,
            io=io,
            fp=fp,
            structs=structs,
            field_tables=field_tables,
        )
        lines.append(f"LDX {reg} 0")
    elif isinstance(operand, FieldRead):
        _emit_compute_field_addr_in_i(
            base_name=operand.base,
            field_name=operand.field,
            symbols=symbols,
            heap=heap,
            temps=temps,
            use_slot_rel=use_slot_rel,
            lines=lines,
            structs=structs or {},
            field_tables=field_tables or {},
        )
        lines.append(f"LDX {reg} 0")
    elif isinstance(operand, (ToFp, FromFp, MulFp, DivFp)):
        _emit_eval_expr(
            operand,
            target_reg=reg,
            scratch_reg=_pick_distinct_reg("B", active_live),
            symbols=symbols,
            heap=heap,
            temps=temps,
            use_slot_rel=use_slot_rel,
            lines=lines,
            live_regs=active_live,
            io=io,
            fp=fp,
            structs=structs,
            field_tables=field_tables,
        )
    else:
        raise ValueError(f"Onbekende of nog niet ondersteunde operand: {operand!r}")


def _emit_eval_expr(
    expr: object,
    target_reg: str,
    scratch_reg: str,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempAllocator,
    use_slot_rel: bool,
    lines: list[str],
    live_regs: set[str] | None = None,
    io: StdIoEmitter | None = None,
    fp: StdFixedPointEmitter | None = None,
    structs: dict[str, StructDef] | None = None,
    field_tables: dict[str, dict[str, FieldMeta]] | None = None,
) -> None:
    active_live = {SLOT_BASE_REG} | (live_regs or set())

    if isinstance(
        expr,
        (
            int,
            str,
            NewExpr,
            Alloc,
            IndexRead,
            FieldRead,
            FieldIndexRead,
            KeyRead,
            ToFp,
            FromFp,
            MulFp,
            DivFp,
        ),
    ):
        if isinstance(expr, (int, str, NewExpr, Alloc, IndexRead, FieldRead, FieldIndexRead, KeyRead)):
            _emit_load_into_reg(
                expr,
                target_reg,
                symbols,
                heap,
                temps,
                use_slot_rel,
                lines,
                live_regs=active_live,
                io=io,
                fp=fp,
                structs=structs,
                field_tables=field_tables,
            )
            return

        if isinstance(expr, ToFp):
            if fp is None:
                raise RuntimeError("toFP vereist een actieve StdFixedPointEmitter")
            _emit_eval_expr(
                expr.value,
                target_reg=target_reg,
                scratch_reg=scratch_reg,
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                live_regs=active_live,
                io=io,
                fp=fp,
                structs=structs,
                field_tables=field_tables,
            )
            fp.emit_to_fp(val_reg=target_reg, lines=lines)
            return

        if isinstance(expr, FromFp):
            if fp is None:
                raise RuntimeError("fromFP vereist een actieve StdFixedPointEmitter")
            _emit_eval_expr(
                expr.value,
                target_reg=target_reg,
                scratch_reg=scratch_reg,
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                live_regs=active_live,
                io=io,
                fp=fp,
                structs=structs,
                field_tables=field_tables,
            )
            fp.emit_from_fp(val_reg=target_reg, lines=lines)
            return

        if isinstance(expr, (MulFp, DivFp)):
            if fp is None:
                raise RuntimeError("mulFP/divFP vereist een actieve StdFixedPointEmitter")
            _emit_eval_expr(
                expr.left,
                target_reg=target_reg,
                scratch_reg=scratch_reg,
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                live_regs=active_live,
                io=io,
                fp=fp,
                structs=structs,
                field_tables=field_tables,
            )
            tmp_left = temps.acquire()
            _emit_store_temp(tmp_left, target_reg, use_slot_rel, lines)

            rhs_live = active_live | {target_reg}
            rhs_reg = _pick_distinct_reg(scratch_reg, rhs_live)
            rhs_scratch = _pick_distinct_reg(scratch_reg, rhs_live, {rhs_reg})
            _emit_eval_expr(
                expr.right,
                target_reg=rhs_reg,
                scratch_reg=rhs_scratch,
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                live_regs=rhs_live | {rhs_reg},
                io=io,
                fp=fp,
                structs=structs,
                field_tables=field_tables,
            )

            _emit_load_temp(tmp_left, target_reg, use_slot_rel, lines)
            temps.release(tmp_left)

            if isinstance(expr, MulFp):
                fp.emit_mul_fp(lhs_reg=target_reg, rhs_reg=rhs_reg, lines=lines)
            else:
                fp.emit_div_fp(lhs_reg=target_reg, rhs_reg=rhs_reg, lines=lines)
            return

    if isinstance(expr, BinOp):
        _emit_eval_expr(
            expr.left,
            target_reg,
            scratch_reg,
            symbols,
            heap,
            temps,
            use_slot_rel,
            lines,
            live_regs=active_live,
            io=io,
            fp=fp,
            structs=structs,
            field_tables=field_tables,
        )
        tmp_left = temps.acquire()
        _emit_store_temp(tmp_left, target_reg, use_slot_rel, lines)

        rhs_live = active_live | {target_reg}
        rhs_reg = _pick_distinct_reg(scratch_reg, rhs_live)
        rhs_scratch = _pick_distinct_reg(scratch_reg, rhs_live, {rhs_reg})
        _emit_eval_expr(
            expr.right,
            rhs_reg,
            rhs_scratch,
            symbols=symbols,
            heap=heap,
            temps=temps,
            use_slot_rel=use_slot_rel,
            lines=lines,
            live_regs=rhs_live | {rhs_reg},
            io=io,
            fp=fp,
            structs=structs,
            field_tables=field_tables,
        )

        _emit_load_temp(tmp_left, target_reg, use_slot_rel, lines)
        temps.release(tmp_left)

        if expr.op == "+":
            lines.append(f"ADD {target_reg} {rhs_reg}")
        elif expr.op == "-":
            lines.append(f"SUB {target_reg} {rhs_reg}")
        elif expr.op == "*":
            lines.append(f"MUL {target_reg} {rhs_reg}")
        elif expr.op == "/":
            lines.append(f"DIV {target_reg} {rhs_reg}")
        elif expr.op == "%":
            lines.append(f"MOD {target_reg} {rhs_reg}")
        else:
            raise ValueError(f"Operator '{expr.op}' wordt nog niet ondersteund")
        return

    raise ValueError(f"Expressietype wordt nog niet ondersteund: {expr!r}")


def _emit_sub_stmts(
    stmts: list[object],
    parent_block: Block,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempAllocator,
    shared_start: int,
    shared_end: int,
    use_slot_rel: bool,
    context_names: set[str],
    lines: list[str],
    context_param_specs: dict[str, list[ParamSpec]] | None = None,
    io: StdIoEmitter | None = None,
    fp: StdFixedPointEmitter | None = None,
    structs: dict[str, StructDef] | None = None,
    field_tables: dict[str, dict[str, FieldMeta]] | None = None,
) -> StdMemEmitter | None:
    sub_block = Block(
        kind=parent_block.kind,
        name=parent_block.name,
        params=[],
        declare=None,
        stmts=stmts,
    )
    return _emit_block_body(
        block=sub_block,
        symbols=symbols,
        heap=heap,
        temps=temps,
        shared_start=shared_start,
        shared_end=shared_end,
        use_slot_rel=use_slot_rel,
        context_names=context_names,
        lines=lines,
        context_param_specs=context_param_specs,
        io=io,
        fp=fp,
        structs=structs,
        field_tables=field_tables,
    )


def _emit_compare_regs(op: str, lhs_reg: str, rhs_reg: str, lines: list[str]) -> None:
    """
    Zet de hardware-testvlag voor `lhs <op> rhs` met `TSTE` of `TSTG`.
    Let op: `<` wordt omgezet naar `rhs > lhs` via `TSTG rhs_reg, lhs_reg`.
    """
    if op == "==":
        lines.append(f"TSTE {lhs_reg} {rhs_reg}")
    elif op == ">":
        lines.append(f"TSTG {lhs_reg} {rhs_reg}")
    elif op == "<":
        lines.append(f"TSTG {rhs_reg} {lhs_reg}")
    else:
        raise ValueError(f"Onbekende vergelijkingsoperator: {op!r}")


def _emit_cond_test(
    cond: Cond,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempAllocator,
    use_slot_rel: bool,
    lines: list[str],
    io: StdIoEmitter | None = None,
    fp: StdFixedPointEmitter | None = None,
    structs: dict[str, StructDef] | None = None,
    field_tables: dict[str, dict[str, FieldMeta]] | None = None,
) -> None:
    lhs_reg = "A"
    _emit_eval_expr(
        cond.left,
        target_reg=lhs_reg,
        scratch_reg="B",
        symbols=symbols,
        heap=heap,
        temps=temps,
        use_slot_rel=use_slot_rel,
        lines=lines,
        live_regs={SLOT_BASE_REG},
        io=io,
        fp=fp,
        structs=structs,
        field_tables=field_tables,
    )
    tmp_lhs = temps.acquire()
    _emit_store_temp(tmp_lhs, lhs_reg, use_slot_rel, lines)

    rhs_reg = "B"
    _emit_eval_expr(
        cond.right,
        target_reg=rhs_reg,
        scratch_reg="C",
        symbols=symbols,
        heap=heap,
        temps=temps,
        use_slot_rel=use_slot_rel,
        lines=lines,
        live_regs={SLOT_BASE_REG},
        io=io,
        fp=fp,
        structs=structs,
        field_tables=field_tables,
    )

    _emit_load_temp(tmp_lhs, lhs_reg, use_slot_rel, lines)
    temps.release(tmp_lhs)
    _emit_compare_regs(cond.op, lhs_reg, rhs_reg, lines)


def _emit_block_body(
    block: Block,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempAllocator,
    shared_start: int,
    shared_end: int,
    use_slot_rel: bool,
    context_names: set[str],
    lines: list[str],
    context_param_specs: dict[str, list[ParamSpec]] | None = None,
    io: StdIoEmitter | None = None,
    fp: StdFixedPointEmitter | None = None,
    structs: dict[str, StructDef] | None = None,
    field_tables: dict[str, dict[str, FieldMeta]] | None = None,
) -> StdMemEmitter | None:
    struct_registry = structs or {}
    ftables = _init_field_tables(struct_registry, symbols, field_tables)

    for stmt in block.stmts:
        if isinstance(stmt, HeapInit):
            if isinstance(stmt.base, str):
                base_entry = symbols.get(stmt.base)
                assert base_entry.addr is not None
                heap_base = base_entry.addr
                reserved_size = base_entry.size
            elif isinstance(stmt.base, int):
                heap_base = stmt.base
                reserved_size = None
            else:
                raise ValueError("Ongeldige base voor HEAP(base, size)")

            if not isinstance(stmt.size, int):
                raise ValueError("HEAP(base, size) verwacht momenteel een constante size")

            if reserved_size is not None and stmt.size > reserved_size:
                raise ValueError(
                    f"HEAP-grootte ({stmt.size}) is groter dan gereserveerd voor '{stmt.base}' ({reserved_size})"
                )

            if heap_base < shared_start or (heap_base + stmt.size - 1) > shared_end:
                raise MemoryError(
                    f"HEAP({heap_base}, {stmt.size}) valt buiten het SHARED-bereik ({shared_start}..{shared_end})"
                )

            heap = StdMemEmitter(heap_base=heap_base, heap_size=stmt.size)
            heap.emit_init(lines)

        elif isinstance(stmt, PrtcStmt):
            if io is None:
                raise RuntimeError("PRTC is alleen beschikbaar op CPU0")
            io.ensure_cpu0(block.kind)
            _emit_eval_expr(
                stmt.char_expr,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                live_regs={SLOT_BASE_REG},
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            io.emit_prtc(char_reg="A", lines=lines, blocked={SLOT_BASE_REG})

        elif isinstance(stmt, PlotStmt):
            if io is None:
                raise RuntimeError("PLOT is alleen beschikbaar op CPU0")
            io.ensure_cpu0(block.kind)

            _emit_eval_expr(
                stmt.x_expr,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                live_regs={SLOT_BASE_REG},
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            x_slot = temps.acquire()
            _emit_store_temp(x_slot, "A", use_slot_rel, lines)

            _emit_eval_expr(
                stmt.y_expr,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                live_regs={SLOT_BASE_REG},
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            y_slot = temps.acquire()
            _emit_store_temp(y_slot, "A", use_slot_rel, lines)

            _emit_eval_expr(
                stmt.color_expr,
                target_reg="C",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                live_regs={SLOT_BASE_REG},
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )

            _emit_load_temp(x_slot, "A", use_slot_rel, lines)
            _emit_load_temp(y_slot, "B", use_slot_rel, lines)
            temps.release(y_slot)
            temps.release(x_slot)

            io.emit_plot(
                x_reg="A",
                y_reg="B",
                color_reg="C",
                lines=lines,
                blocked={SLOT_BASE_REG},
            )

        elif isinstance(stmt, FieldIndexAssign):
            _emit_compute_field_index_addr_in_i(
                base_name=stmt.target,
                field_name=stmt.field,
                index_expr=stmt.index,
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                live_regs={SLOT_BASE_REG},
                lines=lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            _emit_save_reg(src_reg="I", save_reg="Y", forbidden={SLOT_BASE_REG}, lines=lines)
            _emit_eval_expr(
                stmt.value,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                live_regs={SLOT_BASE_REG, "I", "Y"},
                lines=lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            _emit_restore_reg(dst_reg="I", save_reg="Y", lines=lines)
            lines.append("STX A 0")

        elif isinstance(stmt, FieldAssign):
            fmeta = _resolve_field_meta(stmt.target, stmt.field, symbols, struct_registry, ftables)
            f_kind, f_offset, f_stype = _infer_expr_pointer_meta(
                stmt.value, symbols, struct_registry, ftables
            )
            fmeta.kind = f_kind
            fmeta.payload_offset = f_offset
            fmeta.struct_type = f_stype

            _emit_compute_index_addr_in_i(
                base_name=stmt.target,
                index_expr=fmeta.index,
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                live_regs={SLOT_BASE_REG},
                lines=lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            _emit_save_reg(src_reg="I", save_reg="Y", forbidden={SLOT_BASE_REG}, lines=lines)
            _emit_eval_expr(
                stmt.value,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                live_regs={SLOT_BASE_REG, "I", "Y"},
                lines=lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            _emit_restore_reg(dst_reg="I", save_reg="Y", lines=lines)
            lines.append("STX A 0")

        elif isinstance(stmt, IndexAssign):
            _emit_compute_index_addr_in_i(
                base_name=stmt.target,
                index_expr=stmt.index,
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                live_regs={SLOT_BASE_REG},
                lines=lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            _emit_save_reg(src_reg="I", save_reg="Y", forbidden={SLOT_BASE_REG}, lines=lines)
            _emit_eval_expr(
                stmt.value,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                live_regs={SLOT_BASE_REG, "I", "Y"},
                lines=lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            _emit_restore_reg(dst_reg="I", save_reg="Y", lines=lines)
            lines.append("STX A 0")

        elif isinstance(stmt, Assign):
            target_entry = symbols.get(stmt.target)
            if isinstance(stmt.value, NewExpr):
                if stmt.value.struct_name not in struct_registry:
                    raise NameError(f"Onbekende STRUCT '{stmt.value.struct_name}'")
                target_entry.kind = "pointer"
                target_entry.payload_offset = HEAP_HEADER_SIZE
                target_entry.struct_type = stmt.value.struct_name
            elif isinstance(stmt.value, Alloc):
                target_entry.kind = "pointer"
                target_entry.payload_offset = HEAP_HEADER_SIZE
                target_entry.struct_type = None
            elif isinstance(stmt.value, str):
                src_entry = symbols.get(stmt.value)
                target_entry.kind = src_entry.kind
                target_entry.payload_offset = src_entry.payload_offset
                target_entry.struct_type = src_entry.struct_type
            elif isinstance(stmt.value, FieldRead):
                f_kind, f_offset, f_stype = _infer_expr_pointer_meta(
                    stmt.value, symbols, struct_registry, ftables
                )
                target_entry.kind = f_kind
                target_entry.payload_offset = f_offset
                target_entry.struct_type = f_stype
            elif isinstance(stmt.value, (int, KeyRead, ToFp, FromFp, MulFp, DivFp)):
                target_entry.kind = "scalar"
                target_entry.payload_offset = 0
                target_entry.struct_type = None

            _emit_eval_expr(
                stmt.value,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            if target_entry.segment == "PRIVATE" and target_entry.slot_offset is not None:
                _emit_store_slot_var(target_entry, "A", lines)
            else:
                assert target_entry.addr is not None
                lines.append(f"STO A {target_entry.addr}")

        elif isinstance(stmt, ContextCall):
            if stmt.name not in context_names:
                raise NameError(f"Onbekend CONTEXT-blok '{stmt.name}'")

            arg_entry = symbols.get(stmt.arg)
            if context_param_specs is not None:
                context_param_specs[stmt.name] = [
                    (arg_entry.kind, arg_entry.payload_offset, arg_entry.struct_type)
                ]

            if arg_entry.segment == "PRIVATE" and arg_entry.slot_offset is not None:
                _emit_load_slot_var(arg_entry, "Z", lines)
            elif arg_entry.kind == "block":
                assert arg_entry.addr is not None
                lines.append(f"LDI Z {arg_entry.addr}")
            else:
                assert arg_entry.addr is not None
                lines.append(f"LDM Z {arg_entry.addr}")

            uid = len(lines)
            retry_label = f"_ctx_spawn_{stmt.name}_{uid}"
            done_label = f"_ctx_spawned_{stmt.name}_{uid}"
            ctx_label = f"_ctx_{stmt.name}"

            lines.append(f"{retry_label}:")
            lines.append(f"RCONTEXT Z {ctx_label}")
            lines.append(f"SUCCES {done_label}")
            lines.append(f"CONTEXT Z {ctx_label}")
            lines.append(f"SUCCES {done_label}")
            lines.append(f"JMP {retry_label}")
            lines.append(f"{done_label}:")

        elif isinstance(stmt, SyncStmt):
            uid = len(lines)
            if stmt.body:
                sync_label = f"_sync_loop_{uid}"
                lines.append(f"; --- SYNC {{ ... }} (id={uid}) ---")
                lines.append(f"{sync_label}:")
                heap = _emit_sub_stmts(
                    stmt.body,
                    block,
                    symbols,
                    heap,
                    temps,
                    shared_start,
                    shared_end,
                    use_slot_rel,
                    context_names,
                    lines,
                    context_param_specs,
                    io=io,
                    fp=fp,
                    structs=struct_registry,
                    field_tables=ftables,
                )
                lines.append(f"ALLSYNC {sync_label}")
            else:
                sync_label = f"_sync_{uid}"
                lines.append(f"; --- SYNC (id={uid}) ---")
                lines.append(f"{sync_label}:")
                lines.append(f"ALLSYNC {sync_label}")

        elif isinstance(stmt, IfStmt):
            uid = len(lines)
            else_label = f"_if_else_{uid}"
            end_label = f"_if_end_{uid}"
            false_target = else_label if stmt.else_body else end_label

            _emit_cond_test(
                stmt.cond,
                symbols,
                heap,
                temps,
                use_slot_rel,
                lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            lines.append(f"JMPF {false_target}")

            heap = _emit_sub_stmts(
                stmt.then_body,
                block,
                symbols,
                heap,
                temps,
                shared_start,
                shared_end,
                use_slot_rel,
                context_names,
                lines,
                context_param_specs,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )

            if stmt.else_body:
                lines.append(f"JMP {end_label}")
                lines.append(f"{else_label}:")
                heap = _emit_sub_stmts(
                    stmt.else_body,
                    block,
                    symbols,
                    heap,
                    temps,
                    shared_start,
                    shared_end,
                    use_slot_rel,
                    context_names,
                    lines,
                    context_param_specs,
                    io=io,
                    fp=fp,
                    structs=struct_registry,
                    field_tables=ftables,
                )

            lines.append(f"{end_label}:")

        elif isinstance(stmt, RepeatTimes):
            uid = len(lines)
            loop_label = f"_rep_times_{uid}"
            end_label = f"_rep_times_end_{uid}"

            _emit_eval_expr(
                stmt.count,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                live_regs={SLOT_BASE_REG},
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            cnt_slot = temps.acquire()
            _emit_store_temp(cnt_slot, "A", use_slot_rel, lines)

            lines.append(f"{loop_label}:")
            _emit_load_temp(cnt_slot, "A", use_slot_rel, lines)
            lines.append("TSTZ A")
            lines.append(f"JMPT {end_label}")

            heap = _emit_sub_stmts(
                stmt.body,
                block,
                symbols,
                heap,
                temps,
                shared_start,
                shared_end,
                use_slot_rel,
                context_names,
                lines,
                context_param_specs,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )

            _emit_load_temp(cnt_slot, "A", use_slot_rel, lines)
            lines.append("DEC A")
            _emit_store_temp(cnt_slot, "A", use_slot_rel, lines)
            lines.append(f"JMP {loop_label}")
            lines.append(f"{end_label}:")
            temps.release(cnt_slot)

        elif isinstance(stmt, RepeatUntil):
            uid = len(lines)
            start_label = f"_rep_until_{uid}"

            lines.append(f"{start_label}:")
            heap = _emit_sub_stmts(
                stmt.body,
                block,
                symbols,
                heap,
                temps,
                shared_start,
                shared_end,
                use_slot_rel,
                context_names,
                lines,
                context_param_specs,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )

            _emit_cond_test(
                stmt.cond,
                symbols,
                heap,
                temps,
                use_slot_rel,
                lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            lines.append(f"JMPF {start_label}")

        elif isinstance(stmt, MatchStmt):
            uid = len(lines)
            end_label = f"_match_end_{uid}"

            _emit_eval_expr(
                stmt.target_expr,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                live_regs={SLOT_BASE_REG},
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            val_slot = temps.acquire()
            _emit_store_temp(val_slot, "A", use_slot_rel, lines)

            has_cond_arms = any(isinstance(a, MatchCondArm) for a in stmt.arms)
            default_arms = [a for a in stmt.arms if isinstance(a, MatchDefaultArm)]

            for idx, arm in enumerate(stmt.arms):
                if isinstance(arm, MatchValueArm):
                    skip_label = f"_match_skip_{uid}_{idx}"
                    _emit_load_temp(val_slot, "A", use_slot_rel, lines)
                    _emit_eval_expr(
                        arm.value_expr,
                        target_reg="B",
                        scratch_reg="C",
                        symbols=symbols,
                        heap=heap,
                        temps=temps,
                        use_slot_rel=use_slot_rel,
                        lines=lines,
                        live_regs={SLOT_BASE_REG, "A"},
                        io=io,
                        fp=fp,
                        structs=struct_registry,
                        field_tables=ftables,
                    )
                    lines.append("TSTE A B")
                    lines.append(f"JMPF {skip_label}")
                    heap = _emit_sub_stmts(
                        arm.body,
                        block,
                        symbols,
                        heap,
                        temps,
                        shared_start,
                        shared_end,
                        use_slot_rel,
                        context_names,
                        lines,
                        context_param_specs,
                        io=io,
                        fp=fp,
                        structs=struct_registry,
                        field_tables=ftables,
                    )
                    lines.append(f"JMP {end_label}")
                    lines.append(f"{skip_label}:")

                elif isinstance(arm, MatchCondArm):
                    skip_label = f"_match_skip_{uid}_{idx}"
                    _emit_load_temp(val_slot, "A", use_slot_rel, lines)
                    _emit_eval_expr(
                        arm.rhs_expr,
                        target_reg="B",
                        scratch_reg="C",
                        symbols=symbols,
                        heap=heap,
                        temps=temps,
                        use_slot_rel=use_slot_rel,
                        lines=lines,
                        live_regs={SLOT_BASE_REG, "A"},
                        io=io,
                        fp=fp,
                        structs=struct_registry,
                        field_tables=ftables,
                    )
                    _emit_compare_regs(arm.op, "A", "B", lines)
                    lines.append(f"JMPF {skip_label}")
                    heap = _emit_sub_stmts(
                        arm.body,
                        block,
                        symbols,
                        heap,
                        temps,
                        shared_start,
                        shared_end,
                        use_slot_rel,
                        context_names,
                        lines,
                        context_param_specs,
                        io=io,
                        fp=fp,
                        structs=struct_registry,
                        field_tables=ftables,
                    )
                    lines.append(f"{skip_label}:")

            if not has_cond_arms and default_arms:
                for d_arm in default_arms:
                    heap = _emit_sub_stmts(
                        d_arm.body,
                        block,
                        symbols,
                        heap,
                        temps,
                        shared_start,
                        shared_end,
                        use_slot_rel,
                        context_names,
                        lines,
                        context_param_specs,
                        io=io,
                        fp=fp,
                        structs=struct_registry,
                        field_tables=ftables,
                    )

            temps.release(val_slot)
            lines.append(f"{end_label}:")

        elif isinstance(stmt, Poke):
            if isinstance(stmt.address, int):
                poke_addr = stmt.address
            elif isinstance(stmt.address, str):
                poke_entry = symbols.get(stmt.address)
                assert poke_entry.addr is not None
                poke_addr = poke_entry.addr
            else:
                raise ValueError(
                    "POKE met een samengestelde expressie als adres vraagt nog indirecte adressering"
                )

            _emit_eval_expr(
                stmt.value,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            lines.append(f"STO A {poke_addr}")

        elif isinstance(stmt, Free):
            if heap is None:
                raise RuntimeError("FREE gebruikt voordat HEAP(base, size) is aangeroepen")
            _emit_eval_expr(
                stmt.ptr,
                target_reg="B",
                scratch_reg="A",
                symbols=symbols,
                heap=heap,
                temps=temps,
                use_slot_rel=use_slot_rel,
                lines=lines,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )
            heap.emit_free(ptr_reg="B", lines=lines)

        elif isinstance(stmt, AtomicBlock):
            target_entry = symbols.get(stmt.target)
            uid = len(lines)
            acquire_label = f"_atomic_acquire_{uid}"
            crit_label = f"_atomic_crit_{uid}"
            unlock_label = f"_atomic_unlock_{uid}"

            is_ptr = target_entry.kind == "pointer"
            if is_ptr:
                lock_reg = "L"
                _emit_heap_ptr_into_reg(target_entry, lock_reg, lines)
                lock_inst = f"LOCKP {lock_reg}"
                unlock_inst = f"UNLOCKP {lock_reg}"
            else:
                assert target_entry.addr is not None
                lock_inst = f"LOCK {target_entry.addr}"
                unlock_inst = f"UNLOCK {target_entry.addr}"

            lines.append(f"; --- ATOMIC {stmt.target} (id={uid}) ---")
            lines.append(f"{acquire_label}:")
            lines.append(lock_inst)
            lines.append(f"SUCCES {crit_label}")
            lines.append(f"JMP {acquire_label}")
            lines.append(f"{crit_label}:")

            inner_block = Block(
                kind=block.kind,
                name=block.name,
                params=[],
                declare=None,
                stmts=stmt.body,
            )
            heap = _emit_block_body(
                block=inner_block,
                symbols=symbols,
                heap=heap,
                temps=temps,
                shared_start=shared_start,
                shared_end=shared_end,
                use_slot_rel=use_slot_rel,
                context_names=context_names,
                lines=lines,
                context_param_specs=context_param_specs,
                io=io,
                fp=fp,
                structs=struct_registry,
                field_tables=ftables,
            )

            lines.append(f"{unlock_label}:")
            if is_ptr:
                _emit_heap_ptr_into_reg(target_entry, "L", lines)
            lines.append(unlock_inst)

    return heap


def _emit_context_block(
    ctx: Block,
    layout: SlotLayout,
    slot_emitter: PrivateSlotEmitter,
    shared_start: int,
    shared_end: int,
    next_shared_addr: int,
    heap: StdMemEmitter | None,
    lines: list[str],
    param_specs: list[ParamSpec] | None = None,
    fp: StdFixedPointEmitter | None = None,
    structs: dict[str, StructDef] | None = None,
    field_tables: dict[str, dict[str, FieldMeta]] | None = None,
) -> int:
    ctx_name = ctx.name or "anon_context"
    label = f"_ctx_{ctx_name}:"
    lines.append("")
    lines.append(f"; --- CONTEXT {ctx_name} ---")
    lines.append(label)
    _emit_init_all_registers(lines, exclude={"Z"})

    ctx_structs = dict(structs or {})
    _register_structs_from_block(ctx, ctx_structs)

    # Claim PRIVATE slot: A = slot_base, B = slot_nr
    slot_emitter.emit_slot_claim(out_base_reg="A", out_slot_reg="B", lines=lines)

    # Bewaar slot_base in SLOT_BASE_REG (X) en slot_nr op slot_base + 1
    lines.append(f"LD {SLOT_BASE_REG} A")
    _emit_set_i_to_slot_base(lines)
    lines.append(f"STX B {SLOT_ID_OFFSET}")

    ctx_symbols = SymbolTable()
    next_slot_offset = SLOT_BODY_OFFSET

    # Parameter (bijv. invoer of struct-contract) wordt op basis van aanroep-metadata in slot opgenomen
    param_names = list(ctx.params)
    specs = param_specs or []
    for idx, p_name in enumerate(param_names):
        if next_slot_offset > layout.pool_size - 1:
            raise MemoryError(
                f"POOL-limiet ({layout.pool_size}) overschreden bij parameter '{p_name}' in CONTEXT '{ctx_name}'"
            )
        p_kind, p_offset, p_struct = specs[idx] if idx < len(specs) else ("scalar", 0, None)
        p_entry = ctx_symbols.declare(
            name=p_name,
            slot_offset=next_slot_offset,
            size=1,
            segment="PRIVATE",
            kind=p_kind,
            payload_offset=p_offset,
            struct_type=p_struct,
        )
        next_slot_offset += 1
        _emit_store_slot_var(p_entry, "Z", lines)

    if ctx.declare:
        for v in ctx.declare.vars:
            if v.name in ctx_symbols._entries:
                continue

            is_block_reserve = v.target is None and isinstance(v.array_size, int)
            if is_block_reserve:
                size = v.array_size
                if size < 1:
                    raise ValueError(f"Blokgrootte voor '{v.name}' moet minimaal 1 zijn")
                if next_shared_addr + size - 1 > shared_end:
                    raise MemoryError(
                        f"SHARED-geheugenlimiet overschreden bij blok '{v.name}' in CONTEXT '{ctx_name}'"
                    )
                ctx_symbols.declare(
                    name=v.name,
                    addr=next_shared_addr,
                    size=size,
                    segment="SHARED",
                    kind="block",
                )
                next_shared_addr += size
                continue

            size = v.array_size if isinstance(v.array_size, int) else 1
            if next_slot_offset + size - 1 > layout.pool_size - 1:
                raise MemoryError(
                    f"POOL-limiet ({layout.pool_size}) overschreden bij '{v.name}' in CONTEXT '{ctx_name}'"
                )

            v_entry = ctx_symbols.declare(
                name=v.name,
                slot_offset=next_slot_offset,
                size=size,
                segment="PRIVATE",
                kind="scalar",
            )
            next_slot_offset += size

            if isinstance(v.target, int):
                lines.append(f"LDI A {v.target}")
                _emit_store_slot_var(v_entry, "A", lines)

    ctx_ftables = _init_field_tables(ctx_structs, ctx_symbols, field_tables)

    temps = TempAllocator(start_val=next_slot_offset, end_val=layout.pool_size - 1)
    _emit_block_body(
        block=ctx,
        symbols=ctx_symbols,
        heap=heap,
        temps=temps,
        shared_start=shared_start,
        shared_end=shared_end,
        use_slot_rel=True,
        context_names=set(),
        lines=lines,
        io=None,
        fp=fp,
        structs=ctx_structs,
        field_tables=ctx_ftables,
    )

    # Haal slot_nr op uit slot_base + 1, geef slot vrij en sluit context af
    _emit_set_i_to_slot_base(lines)
    lines.append(f"LDX B {SLOT_ID_OFFSET}")
    slot_emitter.emit_slot_release(slot_reg="B", lines=lines)
    lines.append("AUTOCLOSE")
    return next_shared_addr


def generate_asm(
    program: Program,
    optimize: bool = False,
    verbose: bool = False,
) -> tuple[str, SymbolTable]:
    
    program = resolve_constants(program)
    cpu0 = next((b for b in program.blocks if b.kind == "CPU0"), None)
    if cpu0 is None:
        raise ValueError("Geen CPU0-blok gevonden")

    shared_start, shared_end, priv_start, priv_end = _resolve_memory_bounds(program)
    layout = _build_slot_layout(program, priv_start, priv_end)
    cpu0_slot_base, pool_limit_addr = layout.slot_bounds(0)

    raw_scale = getattr(program.map_config, "scale", None)
    fp_scale = StdFixedPointEmitter.DEFAULT_SCALE if raw_scale is None else raw_scale
    fp = StdFixedPointEmitter(scale=fp_scale)

    structs: dict[str, StructDef] = {}
    _register_structs_from_block(cpu0, structs)

    symbols = SymbolTable()
    heap: StdMemEmitter | None = None
    io = StdIoEmitter(slot_base_reg=SLOT_BASE_REG)
    next_shared_addr = shared_start
    lines: list[str] = ["; --- SternZ32 codegen ---"]

    _emit_init_all_registers(lines)

    slot_emitter = PrivateSlotEmitter(priv_start=layout.priv_start, pool_size=layout.pool_size)
    slot_emitter.emit_slot_claim(out_base_reg="A", out_slot_reg="B", lines=lines)

    # Bewaar slot_base in X en slot_nr op slot_base + 1
    lines.append(f"LD {SLOT_BASE_REG} A")
    _emit_set_i_to_slot_base(lines)
    lines.append(f"STX B {SLOT_ID_OFFSET}")

    next_priv_addr = cpu0_slot_base + SLOT_BODY_OFFSET

    # 1. CPU0 declaraties verwerken
    if cpu0.declare:
        for v in cpu0.declare.vars:
            is_block_reserve = v.target is None and isinstance(v.array_size, int)
            if is_block_reserve:
                size = v.array_size
                if size < 1:
                    raise ValueError(f"Blokgrootte voor '{v.name}' moet minimaal 1 zijn")
                if next_shared_addr + size - 1 > shared_end:
                    raise MemoryError(
                        f"SHARED-geheugenlimiet overschreden bij blok '{v.name}'"
                    )
                symbols.declare(
                    name=v.name,
                    addr=next_shared_addr,
                    size=size,
                    segment="SHARED",
                    kind="block",
                )
                next_shared_addr += size
                continue

            size = v.array_size if isinstance(v.array_size, int) else 1
            if next_priv_addr + size - 1 > pool_limit_addr:
                raise MemoryError(
                    f"POOL-limiet ({layout.pool_size}) overschreden bij variabele '{v.name}'"
                )

            entry = symbols.declare(
                name=v.name,
                addr=next_priv_addr,
                size=size,
                segment="PRIVATE",
                kind="scalar",
            )
            next_priv_addr += size

            if isinstance(v.target, int):
                lines.append(f"LDI A {v.target}")
                lines.append(f"STO A {entry.addr}")

    field_tables = _init_field_tables(structs, symbols)
    temps = TempAllocator(start_val=next_priv_addr, end_val=pool_limit_addr)

    context_names = {
        b.name for b in program.blocks if b.kind == "CONTEXT" and b.name is not None
    }

    context_param_specs: dict[str, list[ParamSpec]] = {}

    # 2. CPU0 statements genereren
    heap = _emit_block_body(
        block=cpu0,
        symbols=symbols,
        context_names=context_names,
        heap=heap,
        temps=temps,
        shared_start=shared_start,
        shared_end=shared_end,
        use_slot_rel=False,
        lines=lines,
        context_param_specs=context_param_specs,
        io=io,
        fp=fp,
        structs=structs,
        field_tables=field_tables,
    )

    sync_label = f"_allsync_{len(lines)}"
    lines.append(f"{sync_label}:")
    lines.append(f"ALLSYNC {sync_label}")
    lines.append("HALT")

    # 3. CONTEXT-blokken genereren na HALT
    for block in program.blocks:
        if block.kind == "CONTEXT":
            ctx_name = block.name or "anon_context"
            next_shared_addr = _emit_context_block(
                ctx=block,
                layout=layout,
                slot_emitter=slot_emitter,
                shared_start=shared_start,
                shared_end=shared_end,
                next_shared_addr=next_shared_addr,
                heap=heap,
                lines=lines,
                param_specs=context_param_specs.get(ctx_name, []),
                fp=fp,
                structs=structs,
                field_tables=field_tables,
            )

    if optimize:
        lines, _ = optimize_asm(lines, enabled=True, verbose=True)

    return "\n".join(lines), symbols


if __name__ == "__main__":
    import argparse
    import sys
    from pathlib import Path
    from parser import parse_file

    arg_parser = argparse.ArgumentParser(
        description="Genereer SternZ32 ASM en firmware.bin vanuit een bronbestand."
    )
    arg_parser.add_argument(
        "src",
        nargs="?",
        default="test.src",
        help="Pad naar het bronbestand (standaard: test.src)",
    )
    arg_parser.add_argument(
        "--opt",
        action="store_true",
        default=False,
        help="Schakel de post-assembler peephole-optimalisator in (standaard uit)",
    )
    arg_parser.add_argument(
        "--no-opt",
        action="store_true",
        default=True,
        help="Schakel de post-assembler peephole-optimalisator uit (standaard aan)",
    )

    args = arg_parser.parse_args()
    # --opt zet de optimalisator aan; zonder --opt blijft no-opt de standaard
    optimize_enabled = bool(args.opt)

    src_path = Path(args.src)
    if not src_path.is_file():
        print(f"Fout: bronbestand '{src_path}' niet gevonden.", file=sys.stderr)
        sys.exit(1)

    prog = parse_file(str(src_path))
    asm_code, sym_tab = generate_asm(prog, optimize=optimize_enabled)

    # if optimize_enabled:
    #     asm_lines, _ = optimize_asm(asm_code.splitlines(), enabled=True, verbose=True)
    #     asm_code = "\n".join(asm_lines)

    print("=== SYMBOL TABLE ===")
    for name, info in sym_tab._entries.items():
        print(f"  {name}: {info}")

    print("\n=== GENERATED ASM ===")
    print(asm_code)

    machine_code = assemble(asm_code)

    out_path = Path("firmware.bin")
    with out_path.open("w", encoding="utf-8") as f:
        for word in machine_code:
            f.write(f"{word}\n")

    print(f"\n=== FIRMWARE GESCHREVEN NAAR {out_path.resolve()} ({len(machine_code)} woorden) ===")