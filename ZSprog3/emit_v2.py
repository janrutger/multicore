from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from emit_host import EmitHost
from std_fp import FPConfig, StdFP
from layout import BlockLayout, ProgramLayout, SharedBlock
from transformer import (
    Assign,
    AtomicBlock,
    BinOp,
    Block,
    Cond,
    CondAtom,
    ContextCall,
    TryContextCall,
    IfStmt,
    IndexAssign,
    IndexRead,
    KeyRead,
    MatchCondArm,
    MatchDefaultArm,
    MatchStmt,
    MatchValueArm,
    MsgRead,
    MsgWrite,
    PlotStmt,
    Poke,
    Program,
    PrtcStmt,
    RepeatTimes,
    RepeatUntil,
    SyncStmt,
    UnaryOp,
    DivFpExpr,
    FromFpExpr,
    MulFpExpr,
    ToFpExpr,
    AddrExpr,
    BindStmt,
    RndExpr,
)

SLOT_BASE_REG = "X"
HANDLE_REG = "Y"
TRANSFER_REG = "Z"
INDEX_REG = "I"

SLOT_ID_HEADER_OFFSET = 1
SLOT_VALID_HEADER_OFFSET = 2
FRAME_BODY_OFFSET = 3

MAX_CPU_SLOTS = 3
MAX_MSG_PAYLOAD = 4

SCRATCH_REGS = ("A", "B", "C", "K", "L", "M")
ALL_REGS = (INDEX_REG, HANDLE_REG, *SCRATCH_REGS, SLOT_BASE_REG, TRANSFER_REG)

MUTATING_DEST_OPS = frozenset({
    "LDI", "LD", "LDX", "IN", "ADD", "SUB", "MUL", "DIV", "MOD", "INC", "DEC",
})


@dataclass
class EmitResult:
    lines: list[str] = field(default_factory=list)
    labels: dict[str, int] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


class ScratchAllocator:
    def __init__(self, pool: tuple[str, ...] = SCRATCH_REGS) -> None:
        self._pool = pool
        self._pinned: set[str] = set()

    def pin(self, *regs: str) -> None:
        for r in regs:
            if r not in (SLOT_BASE_REG, TRANSFER_REG, INDEX_REG, HANDLE_REG):
                self._pinned.add(r)

    def unpin(self, *regs: str) -> None:
        for r in regs:
            self._pinned.discard(r)

    def acquire(self, preferred: str | None = None, avoid: set[str] | None = None) -> str:
        blocked = (avoid or set()) | self._pinned | {SLOT_BASE_REG, TRANSFER_REG, INDEX_REG, HANDLE_REG}
        if preferred and preferred not in blocked and preferred in self._pool:
            self._pinned.add(preferred)
            return preferred
        for reg in self._pool:
            if reg not in blocked:
                self._pinned.add(reg)
                return reg
        raise RuntimeError("Geen vrij scratch-register beschikbaar")


def _parse_instr(raw: str) -> tuple[str, list[str]]:
    stripped = raw.strip()
    code = stripped.split(";", 1)[0].strip()
    parts = [p.strip(",") for p in code.replace(",", " ").split() if p.strip(",")]
    if not parts:
        return "", []
    return parts[0].upper(), [p.upper() for p in parts[1:]]


def verify_asm_invariants(lines: list[str]) -> list[str]:
    errors: list[str] = []
    x_bound_in_scope = False
    lock_depth = 0
    scope_name = "<top>"

    for idx, raw in enumerate(lines):
        stripped = raw.strip()
        if not stripped or stripped.startswith(";"):
            continue

        if stripped.endswith(":"):
            lbl = stripped[:-1].strip()
            if lbl == "main" or lbl.startswith("_ctx_"):
                if lock_depth > 0:
                    errors.append(
                        f"Invariant-schending regel {idx} ({scope_name}): open LOCK bij scope-wissel ({lock_depth})"
                    )
                scope_name = lbl
                x_bound_in_scope = False
                lock_depth = 0
            continue

        mnem, ops = _parse_instr(stripped)
        if not mnem:
            continue

        if "GUARD X <-" in stripped.upper():
            if x_bound_in_scope:
                errors.append(f"Invariant-schending regel {idx} ({scope_name}): dubbele GUARD X")
            x_bound_in_scope = True
            continue

        if x_bound_in_scope and len(ops) >= 1:
            if mnem in MUTATING_DEST_OPS and ops[0] == SLOT_BASE_REG:
                errors.append(
                    f"Invariant-schending regel {idx} ({scope_name}): mutatie van X in '{stripped}'"
                )

        if mnem == "LOCK":
            lock_depth += 1
        elif mnem == "UNLOCK":
            lock_depth -= 1
            if lock_depth < 0:
                lock_depth = 0
        elif mnem in {"HALT", "AUTOCLOSE"}:
            if lock_depth > 0:
                errors.append(
                    f"Invariant-schending regel {idx} ({scope_name}): {mnem} met open LOCK (depth={lock_depth})"
                )
            lock_depth = 0

    if lock_depth > 0:
        errors.append(f"Invariant-schending einde ({scope_name}): open LOCK-diepte={lock_depth}")
    return errors


class ZSprog3EmitterV2(EmitHost):
    def __init__(
        self,
        program: Program,
        layout: ProgramLayout,
        *,
        slot_table_base: int | None = None,
        shared_base: int | None = None,
        strict_x_verify: bool = True,
    ) -> None:
        self.program = program
        self.layout = layout
        self.strict_x_verify = strict_x_verify

        self.lines: list[str] = []
        self.labels: dict[str, int] = {}
        self.errors: list[str] = []
        self.warnings: list[str] = []

        self._pc = 0
        self._lbl_seq = 0
        self._x_locked = False
        self._x_bound_in_scope = False
        self._scratch = ScratchAllocator()
        self._i_tracks_slot_base = False
        self._y_handle_locked = False
        self._allow_y_reload = False


        self._active_scope_key: str = "main"
        self._active_block: BlockLayout | None = None
        self._active_ctx_name: str | None = None
        self._tmp_slot_cursor: dict[str, int] = {}
        self._tmp_free_slots: dict[str, list[int]] = {}
        self._atomic_locks: dict[str, int] = {}

        shared_size = layout.memory_limits.get("SHARED", 1024)
        self.shared_base = (
            shared_base
            if shared_base is not None
            else layout.memory_limits.get("PROGRAM", 0)
        )
        self.pool_size = max(1, layout.pool_limit or 128)
        self.slot_table_base = (
            slot_table_base
            if slot_table_base is not None
            else self.shared_base + shared_size
        )
        self.slot_status_base = self.slot_table_base + 1
        self.slots_data_base = self.slot_table_base + 4

        self._next_lock_addr = self.slot_table_base - 1

        self._contexts: dict[str, Block] = {
            b.name: b for b in program.blocks if b.kind == "CONTEXT" and b.name
        }

    # --- EmitHost contract ---
    @property
    def slot_base_reg(self) -> str:
        return SLOT_BASE_REG

    @property
    def index_reg(self) -> str:
        return INDEX_REG

    def emit(self, instr: str, comment: str = "") -> None:
        mnem, ops = _parse_instr(instr)
        if self._x_locked:
            if mnem in MUTATING_DEST_OPS and ops and ops[0] == SLOT_BASE_REG:
                self.errors.append(f"X-LOCK: verboden mutatie van X in '{instr}'")
                return
        if self._y_handle_locked and not self._allow_y_reload:
            if mnem in MUTATING_DEST_OPS and ops and ops[0] == HANDLE_REG:
                self.errors.append(
                    f"Y-LOCK: verboden mutatie van Y tijdens actieve MSG-sessie in '{instr}'"
                )
                return
        suffix = f"  ; {comment}" if comment else ""
        self.lines.append(f"    {instr}{suffix}")
        self._pc += 1

        if mnem in MUTATING_DEST_OPS and ops and ops[0] == INDEX_REG:
            self._i_tracks_slot_base = False

    def fresh_label(self, prefix: str) -> str:
        self._lbl_seq += 1
        return f"__L_{prefix}_{self._lbl_seq}"

    def alloc_tmp_slot(self) -> int:
        key = self._active_scope_key
        free = self._tmp_free_slots.setdefault(key, [])
        if free:
            return free.pop()
        off = self._tmp_slot_cursor.get(key, FRAME_BODY_OFFSET)
        self._tmp_slot_cursor[key] = off + 1
        return off

    def release_tmp_slot(self, slot: int) -> None:
        key = self._active_scope_key
        free = self._tmp_free_slots.setdefault(key, [])
        if slot not in free:
            free.append(slot)

    def frame_load(self, offset: int, dst: str, comment: str = "") -> None:
        if dst == SLOT_BASE_REG:
            self.errors.append("Verboden: frame_load naar X")
            return
        if not self._i_tracks_slot_base:
            self.emit(f"LD {INDEX_REG}, {SLOT_BASE_REG}")
            self._i_tracks_slot_base = True
        self.emit(f"LDX {dst}, {offset}", comment)
        if dst == INDEX_REG:
            self._i_tracks_slot_base = False

    def frame_store(self, offset: int, src: str, comment: str = "") -> None:
        if not self._i_tracks_slot_base:
            self.emit(f"LD {INDEX_REG}, {SLOT_BASE_REG}")
            self._i_tracks_slot_base = True
        self.emit(f"STX {src}, {offset}", comment)

    def emit_expr(self, expr: Any, dst: str) -> None:
        self._emit_expr(expr, dst)

    def label(self, name: str) -> None:
        self._label(name)

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    # --- Program & scope emissie ---
    def emit_program(self) -> EmitResult:
        cpu0 = next((b for b in self.program.blocks if b.kind == "CPU0"), None)
        if cpu0 is None:
            self.errors.append("Geen CPU0-blok gevonden")
            return EmitResult(errors=self.errors, warnings=self.warnings)

        cpu0_layout = self.layout.blocks.get("main")
        if cpu0_layout is None:
            self.errors.append("Geen BlockLayout voor 'main' gevonden")
            return EmitResult(errors=self.errors, warnings=self.warnings)

        self._begin_scope("main", cpu0_layout, ctx_name=None, preserve_transfer=False)
        self._label("main")
        self._emit_init_registers(exclude=set())
        fail_halt_lbl = self.fresh_label("cpu0_slot_fail")
        self._emit_prologue_slot_binding("cpu0", on_full_lbl=fail_halt_lbl)
        self._emit_scalar_inits(cpu0, cpu0_layout)
        for stmt in cpu0.stmts:
            self._emit_stmt(stmt)

        self._emit_epilogue_slot_release("cpu0")
        self._label(fail_halt_lbl)
        self.emit("HALT")
        self._end_scope()

        for ctx_name, ctx in self._contexts.items():
            ctx_layout = self.layout.blocks.get(ctx_name)
            if ctx_layout is None:
                self.errors.append(f"Geen BlockLayout voor CONTEXT '{ctx_name}'")
                continue
            self._emit_context(ctx, ctx_layout)

        if self.strict_x_verify:
            self.errors.extend(verify_asm_invariants(self.lines))

        return EmitResult(
            lines=self.lines,
            labels=self.labels,
            errors=self.errors,
            warnings=self.warnings,
        )

    def _emit_context(self, ctx: Block, ctx_layout: BlockLayout) -> None:
        ctx_name = ctx.name or "anon"
        self._begin_scope(ctx_name, ctx_layout, ctx_name=ctx_name, preserve_transfer=True)
        self._label(f"_ctx_{ctx_name}")

        self._emit_init_registers(exclude={TRANSFER_REG})
        fail_close_lbl = self.fresh_label(f"ctx_{ctx_name}_slot_fail")
        self._emit_prologue_slot_binding(f"ctx:{ctx_name}", on_full_lbl=fail_close_lbl)

        if ctx.params:
            param = ctx.params[0]
            if param not in ctx_layout.param_aliases and param in ctx_layout.offsets:
                self.frame_store(
                    FRAME_BODY_OFFSET + ctx_layout.offsets[param],
                    TRANSFER_REG,
                    f"param {param}",
                )

        self._emit_scalar_inits(ctx, ctx_layout)
        for stmt in ctx.stmts:
            self._emit_stmt(stmt)

        self._emit_epilogue_slot_release(f"ctx:{ctx_name}")
        self._label(fail_close_lbl)
        self.emit("AUTOCLOSE")
        self._end_scope()

    def _reload_handle(self, handle_slot: int, comment: str) -> None:
        self._allow_y_reload = True
        try:
            self.frame_load(handle_slot, HANDLE_REG, comment)
        finally:
            self._allow_y_reload = False

    def _begin_scope(
        self,
        scope_key: str,
        block_layout: BlockLayout,
        *,
        ctx_name: str | None,
        preserve_transfer: bool,
    ) -> None:
        self._active_scope_key = scope_key
        self._active_block = block_layout
        self._active_ctx_name = ctx_name
        self._tmp_slot_cursor[scope_key] = FRAME_BODY_OFFSET + block_layout.frame_size
        self._tmp_free_slots[scope_key] = []
        self._x_locked = False
        self._x_bound_in_scope = False
        self._i_tracks_slot_base = False
        self._y_handle_locked = False
        self._allow_y_reload = False
        self._scratch = ScratchAllocator()
        if preserve_transfer:
            self._scratch.pin(TRANSFER_REG)
            
    def _end_scope(self) -> None:
        self._x_locked = False
        self._active_block = None
        self._active_ctx_name = None

    def _bind_slot_base(self, src_reg: str, reason: str) -> None:
        if self._x_bound_in_scope:
            self.errors.append(f"X-CONTRACT: dubbele binding van X in scope ({reason})")
            return
        if src_reg not in SCRATCH_REGS:
            self.errors.append(f"X-CONTRACT: ongeldige bron '{src_reg}' voor X")
            return
        self._x_locked = False
        self.emit(f"LD {SLOT_BASE_REG}, {src_reg}", f"GUARD X <- {src_reg} ({reason})")
        self._x_bound_in_scope = True
        self._x_locked = True

    def _emit_init_registers(self, exclude: set[str]) -> None:
        for reg in ALL_REGS:
            if reg in exclude:
                continue
            if reg == SLOT_BASE_REG and self._x_locked:
                continue
            self.emit(f"LDI {reg}, 0")

    def _emit_prologue_slot_binding(self, tag: str, *, on_full_lbl: str) -> None:
        lock_addr = self.slot_table_base
        status_base = self.slot_status_base

        ok_lbl = self.fresh_label(f"slot_ok_{tag}")
        fail_unlock_lbl = self.fresh_label(f"slot_full_unlock_{tag}")
        done_lbl = self.fresh_label(f"slot_bound_{tag}")

        lock_retry = self.fresh_label("slot_lock")
        self._label(lock_retry)
        self.emit(f"LOCK {lock_addr}")
        self.emit(f"FAIL {lock_retry}")

        self.emit("LDI C, 0")
        loop_lbl = self.fresh_label("slot_scan")
        self._label(loop_lbl)
        self.emit(f"LDI {INDEX_REG}, {status_base}")
        self.emit(f"ADD {INDEX_REG}, C")
        self.emit("LDX A, 0")
        self.emit("TSTZ A")
        self.emit(f"JMPT {ok_lbl}")
        self.emit("INC C")
        self.emit(f"LDI A, {MAX_CPU_SLOTS}")
        self.emit("TSTE C, A")
        self.emit(f"JMPT {fail_unlock_lbl}")
        self.emit(f"JMP {loop_lbl}")

        self._label(ok_lbl)
        self.emit(f"LDI {INDEX_REG}, {status_base}")
        self.emit(f"ADD {INDEX_REG}, C")
        self.emit("LDI A, 1")
        self.emit("STX A, 0")

        self.emit(f"LDI A, {self.slots_data_base}")
        self.emit("LDI B, 0")
        mul_lbl = self.fresh_label("slot_mul")
        mul_done = self.fresh_label("slot_mul_done")
        self._label(mul_lbl)
        self.emit("TSTE B, C")
        self.emit(f"JMPT {mul_done}")
        self.emit(f"LDI {INDEX_REG}, {self.pool_size}")
        self.emit(f"ADD A, {INDEX_REG}")
        self.emit("INC B")
        self.emit(f"JMP {mul_lbl}")

        self._label(mul_done)
        self.emit(f"UNLOCK {lock_addr}")
        self.emit("LDI K, 1")
        self._bind_slot_base("A", f"{tag} slot_base")
        self.frame_store(SLOT_ID_HEADER_OFFSET, "C", f"{tag} slot_id")
        self.frame_store(SLOT_VALID_HEADER_OFFSET, "K", f"{tag} slot_valid=1")
        self.emit(f"JMP {done_lbl}")

        self._label(fail_unlock_lbl)
        self.emit(f"UNLOCK {lock_addr}")
        self.emit(f"JMP {on_full_lbl}")

        self._label(done_lbl)

    def _emit_epilogue_slot_release(self, tag: str) -> None:
        lock_addr = self.slot_table_base
        status_base = self.slot_status_base
        skip_lbl = self.fresh_label(f"skip_release_{tag}")
        retry_lbl = self.fresh_label(f"rel_lock_{tag}")

        self.frame_load(SLOT_VALID_HEADER_OFFSET, "A", "check slot_valid")
        self.emit("TSTZ A")
        self.emit(f"JMPT {skip_lbl}")

        self.frame_load(SLOT_ID_HEADER_OFFSET, "C", "load slot_id")
        self._label(retry_lbl)
        self.emit(f"LOCK {lock_addr}")
        self.emit(f"FAIL {retry_lbl}")
        self.emit(f"LDI {INDEX_REG}, {status_base}")
        self.emit(f"ADD {INDEX_REG}, C")
        self.emit("LDI A, 0")
        self.emit("STX A, 0")
        self.emit(f"UNLOCK {lock_addr}")

        self._label(skip_lbl)

    def _emit_scalar_inits(self, block: Block, bl: BlockLayout) -> None:
        if not block.declare:
            return
        for decl in block.declare.vars:
            if decl.kind == "scalar" and isinstance(decl.init_expr, int) and decl.init_expr != 0:
                off = bl.offsets.get(decl.name)
                if off is not None:
                    self.emit(f"LDI A, {decl.init_expr}")
                    self.frame_store(FRAME_BODY_OFFSET + off, "A", f"init {decl.name}")

    def _resolve_shared_block(self, name: str) -> SharedBlock | None:
        if self._active_block and name in self._active_block.param_aliases:
            target = self._active_block.param_aliases[name]
            return self.layout.shared_blocks.get(target)
        return self.layout.shared_blocks.get(name)

    def _shared_block_addr(self, name: str) -> int | None:
        sb = self._resolve_shared_block(name)
        if sb is None:
            self.errors.append(f"Onbekend SHARED_BLOCK '{name}'")
            return None
        cursor = 0
        for bname, item in self.layout.shared_blocks.items():
            if bname == sb.name:
                return self.shared_base + cursor + sb.header_words
            cursor += item.size
        return None

    def _alloc_atomic_lock(self, target: str) -> int:
        sb = self._resolve_shared_block(target)
        key = sb.name if sb else target
        if key not in self._atomic_locks:
            addr = self._next_lock_addr
            self._next_lock_addr -= 1
            self._atomic_locks[key] = addr
        return self._atomic_locks[key]

    def _emit_stmt(self, stmt: Any) -> None:
        bl = self._active_block
        if bl is None:
            return

        if isinstance(stmt, Assign):
            self._emit_expr(stmt.value, "A")
            if stmt.target in bl.offsets:
                self.frame_store(FRAME_BODY_OFFSET + bl.offsets[stmt.target], "A", stmt.target)
            else:
                self.errors.append(f"Onbekende frame-variabele '{stmt.target}' in {bl.block_name}")

        elif isinstance(stmt, IndexAssign):
            addr = self._shared_block_addr(stmt.target)
            if addr is None:
                return
            idx_slot = self.alloc_tmp_slot()
            try:
                self._emit_expr(stmt.index, "B")
                self.frame_store(idx_slot, "B", "idx_assign idx")
                self._emit_expr(stmt.value, "M")
                self.frame_load(idx_slot, INDEX_REG, "idx_assign idx")
                self.emit(f"STX M, {addr}", f"{stmt.target}[i]")
            finally:
                self.release_tmp_slot(idx_slot)

        elif isinstance(stmt, Poke):
            self._emit_expr(stmt.value, "A")
            if isinstance(stmt.address, int):
                self.emit(f"STO A, {stmt.address}", "POKE")
            elif isinstance(stmt.address, str) and stmt.address in self.layout.constants:
                self.emit(f"STO A, {self.layout.constants[stmt.address]}", f"POKE {stmt.address}")
            else:
                self.errors.append("POKE met niet-constante adres nog niet ondersteund")

        elif isinstance(stmt, PrtcStmt):
            self._emit_expr(stmt.char_expr, "A")
            self.emit("LDI B, 1")
            self.emit("OUT B, 0")
            self.emit("OUT A, 1")
            self.emit("OUT B, 5")
            self.emit("IOSYNC")

        elif isinstance(stmt, PlotStmt):
            self._emit_expr(stmt.x_expr, "B")
            self._emit_expr(stmt.y_expr, "C")
            self._emit_expr(stmt.color_expr, "A")
            self.emit("LDI K, 2")
            self.emit("OUT K, 0")
            self.emit("OUT A, 1")
            self.emit("OUT B, 2")
            self.emit("OUT C, 3")
            self.emit("OUT K, 5")
            self.emit("IOSYNC")

        elif isinstance(stmt, ContextCall):
            if stmt.name not in self._contexts:
                self.errors.append(f"Onbekende CONTEXT '{stmt.name}'")
                return
            if stmt.arg.tag == "BLOCK":
                addr = self._shared_block_addr(stmt.arg.name)
                if addr is None:
                    return
                self.emit(f"LDI {TRANSFER_REG}, {addr}", f"BLOCK:{stmt.arg.name}")
            else:
                if stmt.arg.name not in bl.offsets:
                    self.errors.append(f"Onbekende VAL-bron '{stmt.arg.name}'")
                    return
                self.frame_load(
                    FRAME_BODY_OFFSET + bl.offsets[stmt.arg.name],
                    TRANSFER_REG,
                    f"VAL:{stmt.arg.name}",
                )

            retry_lbl = self.fresh_label(f"spawn_{stmt.name}")
            done_lbl = self.fresh_label(f"spawned_{stmt.name}")
            ctx_lbl = f"_ctx_{stmt.name}"
            self._label(retry_lbl)
            self.emit(f"RCONTEXT {TRANSFER_REG}, {ctx_lbl}")
            self.emit(f"SUCCES {done_lbl}")
            self.emit(f"CONTEXT {TRANSFER_REG}, {ctx_lbl}")
            self.emit(f"SUCCES {done_lbl}")
            self.emit(f"JMP {retry_lbl}")
            self._label(done_lbl)

        elif isinstance(stmt, TryContextCall):
            if stmt.name not in self._contexts:
                self.errors.append(f"Onbekende CONTEXT '{stmt.name}'")
                return
            if stmt.arg.tag == "BLOCK":
                addr = self._shared_block_addr(stmt.arg.name)
                if addr is None:
                    return
                self.emit(f"LDI {TRANSFER_REG}, {addr}", f"BLOCK:{stmt.arg.name}")
            else:
                if stmt.arg.name not in bl.offsets:
                    self.errors.append(f"Onbekende VAL-bron '{stmt.arg.name}'")
                    return
                self.frame_load(
                    FRAME_BODY_OFFSET + bl.offsets[stmt.arg.name],
                    TRANSFER_REG,
                    f"VAL:{stmt.arg.name}",
                )

            retry_lbl = self.fresh_label(f"try_spawn_{stmt.name}")
            done_lbl = self.fresh_label(f"try_spawned_{stmt.name}")
            fail_lbl = self.fresh_label(f"try_fail_{stmt.name}")
            end_lbl = self.fresh_label(f"try_end_{stmt.name}")
            ctx_lbl = f"_ctx_{stmt.name}"

            tries_slot: int | None = None
            if stmt.retry_count is not None:
                tries_slot = self.alloc_tmp_slot()
                self.emit(f"LDI B, {stmt.retry_count}", "try retry_count")
                self.frame_store(tries_slot, "B", "try retry_count")

            try:
                self._label(retry_lbl)
                self.emit(f"RCONTEXT {TRANSFER_REG}, {ctx_lbl}")
                self.emit(f"SUCCES {done_lbl}")
                self.emit(f"CONTEXT {TRANSFER_REG}, {ctx_lbl}")
                self.emit(f"SUCCES {done_lbl}")

                if tries_slot is not None:
                    self.frame_load(tries_slot, "B", "try dec")
                    self.emit("DEC B")
                    self.frame_store(tries_slot, "B", "try next")
                    self.emit("TSTZ B")
                    self.emit(f"JMPF {retry_lbl}")

                self.emit(f"JMP {fail_lbl}")

                self._label(done_lbl)
                self.emit(f"JMP {end_lbl}")

                self._label(fail_lbl)
                for inner in stmt.exception_body:
                    self._emit_stmt(inner)

                self._label(end_lbl)
            finally:
                if tries_slot is not None:
                    self.release_tmp_slot(tries_slot)

        elif isinstance(stmt, AtomicBlock):
            lock_addr = self._alloc_atomic_lock(stmt.target)
            acq_lbl = self.fresh_label("atomic_acq")
            self._label(acq_lbl)
            self.emit(f"LOCK {lock_addr}")
            self.emit(f"FAIL {acq_lbl}")
            for inner in stmt.body:
                self._emit_stmt(inner)
            self.emit(f"UNLOCK {lock_addr}")

        elif isinstance(stmt, BindStmt):
            if stmt.alias not in bl.param_aliases:
                self.errors.append(f"Onopgeloste BIND '{stmt.alias}' in {bl.block_name}")

        elif isinstance(stmt, SyncStmt):
            if not stmt.body:
                sync_lbl = self.fresh_label("sync")
                self._label(sync_lbl)
                self.emit(f"ALLSYNC {sync_lbl}")
            else:
                poll_lbl = self.fresh_label("sync_poll")
                self._label(poll_lbl)
                for inner in stmt.body:
                    self._emit_stmt(inner)
                self.emit(f"ALLSYNC {poll_lbl}")
                for inner in stmt.body:
                    self._emit_stmt(inner)

        elif isinstance(stmt, IfStmt):
            else_lbl = self.fresh_label("else")
            end_lbl = self.fresh_label("endif")
            target = else_lbl if stmt.else_body else end_lbl
            self._emit_cond_jump_false(stmt.cond, target)
            for inner in stmt.then_body:
                self._emit_stmt(inner)
            if stmt.else_body:
                self.emit(f"JMP {end_lbl}")
                self._label(else_lbl)
                for inner in stmt.else_body:
                    self._emit_stmt(inner)
            self._label(end_lbl)

        elif isinstance(stmt, RepeatTimes):
            cnt_slot = self.alloc_tmp_slot()
            loop_lbl = self.fresh_label("rep_times")
            end_lbl = self.fresh_label("rep_times_end")
            try:
                self.emit(f"LDI B, {stmt.count}")
                self.frame_store(cnt_slot, "B", "repeat counter")

                self._label(loop_lbl)
                self.frame_load(cnt_slot, "B", "repeat cur")
                self.emit("TSTZ B")
                self.emit(f"JMPT {end_lbl}")
                for inner in stmt.body:
                    self._emit_stmt(inner)
                self.frame_load(cnt_slot, "B", "repeat dec")
                self.emit("DEC B")
                self.frame_store(cnt_slot, "B", "repeat next")
                self.emit(f"JMP {loop_lbl}")
                self._label(end_lbl)
            finally:
                self.release_tmp_slot(cnt_slot)

        elif isinstance(stmt, RepeatUntil):
            loop_lbl = self.fresh_label("rep_until")
            self._label(loop_lbl)
            for inner in stmt.body:
                self._emit_stmt(inner)
            self._emit_cond_jump_false(stmt.cond, loop_lbl)

        elif isinstance(stmt, MatchStmt):
            end_lbl = self.fresh_label("match_end")
            for arm in stmt.arms:
                next_lbl = self.fresh_label("match_next")
                if isinstance(arm, MatchDefaultArm):
                    for inner in arm.body:
                        self._emit_stmt(inner)
                    self.emit(f"JMP {end_lbl}")
                elif isinstance(arm, MatchCondArm):
                    cond = Cond([CondAtom(arm.op, stmt.target_expr, arm.rhs_expr)])
                    self._emit_cond_jump_false(cond, next_lbl)
                    for inner in arm.body:
                        self._emit_stmt(inner)
                    self.emit(f"JMP {end_lbl}")
                    self._label(next_lbl)
                elif isinstance(arm, MatchValueArm):
                    self._emit_expr(stmt.target_expr, "A")
                    self._emit_expr(arm.value_expr, "B")
                    self.emit("TSTE A, B")
                    self.emit(f"JMPF {next_lbl}")
                    for inner in arm.body:
                        self._emit_stmt(inner)
                    self.emit(f"JMP {end_lbl}")
                    self._label(next_lbl)
            self._label(end_lbl)

        elif isinstance(stmt, MsgWrite):
            if len(stmt.values) > MAX_MSG_PAYLOAD:
                self.errors.append(f"WRITE heeft meer dan {MAX_MSG_PAYLOAD} waarden")
                return
            handle_slot = self.alloc_tmp_slot()
            try:
                self.emit(f"LDI {HANDLE_REG}, {len(stmt.values)}")
                self.emit(f"LDI B, {stmt.tag}")
                self.emit(f"MSG_START B, {HANDLE_REG}")
                self._y_handle_locked = True
                self.frame_store(handle_slot, HANDLE_REG, "tx handle")
                for val in stmt.values:
                    self._emit_expr(val, "A")
                    self._reload_handle(handle_slot, "tx handle")
                    self.emit(f"MSG_WRITE {HANDLE_REG}, A")
                self._reload_handle(handle_slot, "tx handle")
                self.emit(f"MSG_DONE {HANDLE_REG}")
            finally:
                self._y_handle_locked = False
                self.release_tmp_slot(handle_slot)

        elif isinstance(stmt, MsgRead):
            if len(stmt.targets) > MAX_MSG_PAYLOAD:
                self.errors.append(f"READ heeft meer dan {MAX_MSG_PAYLOAD} doelen")
                return

            skip_lbl = self.fresh_label("msg_skip")
            handle_slot = self.alloc_tmp_slot()
            try:
                self.emit(f"LDI B, {stmt.tag}")
                self.emit("MSG_PROBE B")
                self.emit(f"FAIL {skip_lbl}")
                self.emit(f"MSG_OPEN {HANDLE_REG}")
                self._y_handle_locked = True
                self.frame_store(handle_slot, HANDLE_REG, "rx handle")
                for target in stmt.targets:
                    self._reload_handle(handle_slot, "rx handle")
                    self.emit(f"MSG_READ {HANDLE_REG}, A")
                    self._emit_store_lvalue(target, "A")
                self._reload_handle(handle_slot, "rx handle")
                self.emit(f"MSG_CLOSE {HANDLE_REG}")
                for inner in stmt.body:
                    self._emit_stmt(inner)
                self._label(skip_lbl)
            finally:
                self._y_handle_locked = False
                self.release_tmp_slot(handle_slot)

        else:
            self.errors.append(f"Niet-ondersteund statement in emitter: {type(stmt).__name__}")

    def _emit_store_lvalue(self, target: Any, src_reg: str) -> None:
        bl = self._active_block
        if bl is None or not isinstance(target, tuple):
            return
        if target[0] == "var":
            name = target[1]
            if name in bl.offsets:
                self.frame_store(FRAME_BODY_OFFSET + bl.offsets[name], src_reg, name)
            else:
                self.errors.append(f"Onbekend READ-doel '{name}'")

        elif target[0] == "index":
            name, idx_expr = target[1], target[2]
            addr = self._shared_block_addr(name)
            if addr is None:
                return
            val_slot = self.alloc_tmp_slot()
            try:
                self.frame_store(val_slot, src_reg, "rx idx val")
                self._emit_expr(idx_expr, INDEX_REG)
                self.frame_load(val_slot, "M", "rx idx val")
                self.emit(f"STX M, {addr}", f"{name}[i]")
            finally:
                self.release_tmp_slot(val_slot)

    def _emit_cond_jump_false(self, cond: Cond, target_lbl: str) -> None:
        for atom in cond.atoms:
            self._emit_expr(atom.left, "A")
            self._emit_expr(atom.right, "B")
            if atom.op == "==":
                self.emit("TSTE A, B")
                self.emit(f"JMPF {target_lbl}")
            elif atom.op == ">":
                self.emit("TSTG A, B")
                self.emit(f"JMPF {target_lbl}")
            elif atom.op == "<":
                self.emit("TSTG B, A")
                self.emit(f"JMPF {target_lbl}")
            else:
                self.errors.append(f"Onbekende conditie-operator '{atom.op}'")

    def _emit_expr(self, expr: Any, dst: str) -> None:
        if dst == SLOT_BASE_REG:
            self.errors.append("Verboden: expressie-doel mag X niet zijn")
            return
        bl = self._active_block
        if isinstance(expr, int):
            self.emit(f"LDI {dst}, {expr}")
        elif isinstance(expr, str):
            if expr in self.layout.constants:
                self.emit(f"LDI {dst}, {self.layout.constants[expr]}")
            elif bl and expr in bl.offsets:
                self.frame_load(FRAME_BODY_OFFSET + bl.offsets[expr], dst, expr)
            else:
                self.errors.append(f"Onbekende identifier '{expr}'")
        elif isinstance(expr, KeyRead):
            if self._active_ctx_name is not None:
                self.errors.append("KEY mag alleen in CPU0 gebruikt worden")
                return
            self.emit("IOSYNC")
            self.emit(f"IN {dst}, 6")
        elif isinstance(expr, IndexRead):
            addr = self._shared_block_addr(expr.base)
            if addr is None:
                return
            self._emit_expr(expr.index, INDEX_REG)
            self.emit(f"LDX {dst}, {addr}", f"{expr.base}[i]")
        elif isinstance(expr, UnaryOp) and expr.op == "-":
            self._emit_expr(expr.operand, dst)
            tmp = "K" if dst != "K" else "L"
            self.emit(f"LDI {tmp}, 0")
            self.emit(f"SUB {tmp}, {dst}")
            self.emit(f"LD {dst}, {tmp}")
        elif isinstance(expr, BinOp):
            op_map = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD"}
            mnemonic = op_map.get(expr.op)
            if not mnemonic:
                self.errors.append(f"Onbekende operator '{expr.op}'")
                return
            if isinstance(expr.right, int) and not isinstance(expr.right, bool) and dst != "K":
                self._emit_expr(expr.left, dst)
                self.emit(f"LDI K, {expr.right}", "binop rhs imm")
                self.emit(f"{mnemonic} {dst}, K")
                return
            rhs_slot = self.alloc_tmp_slot()
            try:
                self._emit_expr(expr.right, "B")
                self.frame_store(rhs_slot, "B", "binop rhs")
                self._emit_expr(expr.left, dst)
                self.frame_load(rhs_slot, "K", "binop rhs")
                self.emit(f"{mnemonic} {dst}, K")
            finally:
                self.release_tmp_slot(rhs_slot)
        elif isinstance(expr, (ToFpExpr, FromFpExpr, MulFpExpr, DivFpExpr)):
            scale = self.layout.fp_scale
            if scale is None:
                self.errors.append("Fixed-point expressie vereist SCALE in MAP")
                return
            fp = StdFP(self, FPConfig(scale=scale, round_mode="nearest"))
            if isinstance(expr, ToFpExpr):
                fp.emit_to_fp(expr.expr, dst)
            elif isinstance(expr, FromFpExpr):
                fp.emit_from_fp(expr.expr, dst)
            elif isinstance(expr, MulFpExpr):
                fp.emit_mul_fp(expr.left, expr.right, dst)
            elif isinstance(expr, DivFpExpr):
                fp.emit_div_fp(expr.left, expr.right, dst)
        elif isinstance(expr, AddrExpr):
            addr = self._shared_block_addr(expr.target)
            if addr is None:
                return
            self.emit(f"LDI {dst}, {addr}", f"ADDR:{expr.target}")
        elif isinstance(expr, RndExpr):
            if bl is None or expr.seed not in bl.offsets:
                self.errors.append(f"Onbekende seed-variabele '{expr.seed}' in {bl.block_name if bl else 'scope'}")
                return
            if not isinstance(expr.size, int) or isinstance(expr.size, bool) or not (1 <= expr.size <= 32):
                self.errors.append(f"RND size moet een constante in 1..32 zijn (kreeg {expr.size!r})")
                return

            seed_offset = FRAME_BODY_OFFSET + bl.offsets[expr.seed]
            self.frame_load(seed_offset, dst, f"rnd seed {expr.seed}")
            self.emit(f"RND32 {dst}, 21", f"rnd32 {expr.seed}")
            self.frame_store(seed_offset, dst, f"rnd seed {expr.seed}")

            shift = 32 - expr.size
            if shift > 0:
                self.emit(f"SHIFTR {dst}, {shift}", f"rnd {expr.size}-bit")
        else:
            self.errors.append(f"Niet-ondersteunde expressie in emitter: {type(expr).__name__}")

    def _label(self, name: str) -> None:
        self.labels[name] = self._pc
        self._i_tracks_slot_base = False
        self.lines.append(f"{name}:")


def emit_program_v2(
    program: Program,
    layout: ProgramLayout,
    *,
    slot_table_base: int | None = None,
    shared_base: int | None = None,
    strict_x_verify: bool = True,
) -> EmitResult:
    return ZSprog3EmitterV2(
        program,
        layout,
        slot_table_base=slot_table_base,
        shared_base=shared_base,
        strict_x_verify=strict_x_verify,
    ).emit_program()