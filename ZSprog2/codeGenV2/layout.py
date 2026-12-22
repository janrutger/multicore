from dataclasses import dataclass, field
from transformer import (
    Program,
    StructDef,
    Block,
    HeapInit,
    RepeatTimes,
    IfStmt,
    RepeatUntil,
    MatchStmt,
    SyncStmt,
    AtomicBlock,
)
from validate import ValidationResult, ContextContract

PRIVATE_HEADER_SIZE = 4
MAX_PRIVATE_SLOTS = 3
CPU0_FRAME_BODY_OFFSET = 2  # komt overeen met SLOT_BODY_OFFSET in emit.py


@dataclass
class PrivateSlotLayout:
    header_size: int
    max_slots: int
    pool_size: int
    slots_base_offset: int
    frame_sizes: dict[str, int] = field(default_factory=dict)


@dataclass
class SegmentLayout:
    section: str
    size: int
    base: int = 0

    @property
    def end(self) -> int:
        return self.base + self.size


@dataclass
class StructLayout:
    name: str
    field_offsets: dict[str, int]
    field_types: dict[str, str]
    size: int


@dataclass
class VarSlot:
    name: str
    scope: str                      # "CPU0" | "CONTEXT:<naam>"
    kind: str                       # "scalar" | "block"
    offset: int                     # SHARED-offset bij block, frame-offset bij scalar
    size: int                       # 1 voor scalar, array_size voor block
    storage: str = "SHARED"         # "SHARED" | "PRIVATE_FRAME"
    heap_size: int | None = None
    struct_type: str | None = None


@dataclass
class LayoutResult:
    segments: dict[str, SegmentLayout] = field(default_factory=dict)
    structs: dict[str, StructLayout] = field(default_factory=dict)
    cpu0_slots: dict[str, VarSlot] = field(default_factory=dict)
    context_slots: dict[str, dict[str, VarSlot]] = field(default_factory=dict)
    contracts: dict[str, ContextContract] = field(default_factory=dict)
    pool_size: int | None = None
    scale: int | None = None
    private_layout: PrivateSlotLayout | None = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def _collect_heap_sizes(stmts: list[object], out: dict[str, int]) -> None:
    for stmt in stmts:
        if isinstance(stmt, HeapInit) and isinstance(stmt.size, int):
            out[stmt.base] = stmt.size
        elif isinstance(stmt, RepeatTimes):
            _collect_heap_sizes(stmt.body, out)
        elif isinstance(stmt, RepeatUntil):
            _collect_heap_sizes(stmt.body, out)
        elif isinstance(stmt, IfStmt):
            _collect_heap_sizes(stmt.then_body, out)
            _collect_heap_sizes(stmt.else_body, out)
        elif isinstance(stmt, MatchStmt):
            for arm in stmt.arms:
                _collect_heap_sizes(arm.body, out)
        elif isinstance(stmt, (SyncStmt, AtomicBlock)):
            _collect_heap_sizes(stmt.body, out)


def build_layout(
    program: Program,
    validation: ValidationResult,
    segment_bases: dict[str, int] | None = None,
) -> LayoutResult:
    bases = segment_bases or {}
    res = LayoutResult(
        contracts=dict(validation.contracts),
        pool_size=program.map_config.pool,
        scale=program.map_config.scale,
    )

    if not validation.ok:
        res.errors.append("Layout geweigerd: validatie bevat nog fouten")
        return res

    # 1. Segmenten (cumulatieve bases uit MAP, tenzij expliciet overschreven)
    cursor_addr = 0
    for mem in program.map_config.memory or []:
        sec = mem.section.upper()
        base = bases[sec] if sec in bases else cursor_addr
        res.segments[sec] = SegmentLayout(
            section=sec,
            size=mem.size,
            base=base,
        )
        cursor_addr = base + mem.size

    # 2. Struct-layouts (1 woord per veld + veldtype)
    cpu0: Block | None = next((b for b in program.blocks if b.kind == "CPU0"), None)
    if cpu0 and cpu0.declare:
        for s in cpu0.declare.structs:
            offsets = {f.name: idx for idx, f in enumerate(s.fields)}
            field_types = {f.name: getattr(f, "value_type", "VAL") for f in s.fields}
            res.structs[s.name] = StructLayout(
                name=s.name,
                field_offsets=offsets,
                field_types=field_types,
                size=len(s.fields),
            )
            
    # 3. CPU0-slots: BLOCKs in SHARED, scalars in PRIVATE_FRAME
    heap_sizes: dict[str, int] = {}
    if cpu0:
        _collect_heap_sizes(cpu0.stmts, heap_sizes)

    shared_cursor = 0
    private_cursor = CPU0_FRAME_BODY_OFFSET
    if cpu0 and cpu0.declare:
        for v in cpu0.declare.vars:
            if v.kind == "block" and isinstance(v.array_size, int):
                slot_size = v.array_size
                res.cpu0_slots[v.name] = VarSlot(
                    name=v.name,
                    scope="CPU0",
                    kind="block",
                    offset=shared_cursor,
                    size=slot_size,
                    storage="SHARED",
                    heap_size=heap_sizes.get(v.name),
                )
                shared_cursor += slot_size
            else:
                res.cpu0_slots[v.name] = VarSlot(
                    name=v.name,
                    scope="CPU0",
                    kind="scalar",
                    offset=private_cursor,
                    size=1,
                    storage="PRIVATE_FRAME",
                )
                private_cursor += 1

    # 4. Context-lokale slots (gescheiden per CONTEXT)
    for block in program.blocks:
        if block.kind != "CONTEXT" or not block.name:
            continue
        ctx_cursor = 0
        slots: dict[str, VarSlot] = {}
        if block.declare:
            for v in block.declare.vars:
                size = v.array_size if (v.kind == "block" and isinstance(v.array_size, int)) else 1
                storage = "SHARED" if v.kind == "block" else "PRIVATE_FRAME"
                slots[v.name] = VarSlot(
                    name=v.name,
                    scope=f"CONTEXT:{block.name}",
                    kind=v.kind,
                    offset=ctx_cursor,
                    size=size,
                    storage=storage,
                )
                ctx_cursor += size
        res.context_slots[block.name] = slots

    # 5. PRIVATE-slotlayout en capaciteitschecks
    priv = res.segments.get("PRIVATE")
    priv_size = priv.size if priv is not None else 512
    pool_size = res.pool_size
    if pool_size is None:
        pool_size = max(1, (priv_size - PRIVATE_HEADER_SIZE) // MAX_PRIVATE_SLOTS)

    frame_sizes = {
        ctx_name: sum(s.size for s in slots.values())
        for ctx_name, slots in res.context_slots.items()
    }
    frame_sizes["CPU0"] = private_cursor

    res.private_layout = PrivateSlotLayout(
        header_size=PRIVATE_HEADER_SIZE,
        max_slots=MAX_PRIVATE_SLOTS,
        pool_size=pool_size,
        slots_base_offset=PRIVATE_HEADER_SIZE,
        frame_sizes=frame_sizes,
    )

    needed_priv = PRIVATE_HEADER_SIZE + MAX_PRIVATE_SLOTS * pool_size
    if priv is not None and needed_priv > priv.size:
        res.warnings.append(
            f"PRIVATE ({priv.size}) kleiner dan {PRIVATE_HEADER_SIZE} header + "
            f"{MAX_PRIVATE_SLOTS}x POOL ({pool_size}) = {needed_priv}"
        )

    for ctx_name, fsize in frame_sizes.items():
        if ctx_name != "CPU0" and fsize > pool_size:
            res.errors.append(
                f"CONTEXT '{ctx_name}' frame ({fsize}) past niet in POOL ({pool_size})"
            )

    shared = res.segments.get("SHARED")
    if shared is not None and shared_cursor > shared.size:
        res.errors.append(f"CPU0 SHARED-layout ({shared_cursor}) past niet in SHARED ({shared.size})")

    return res