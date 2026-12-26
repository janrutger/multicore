from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from layout import BlockLayout, ProgramLayout, SharedBlock
from transformer import (
    Assign,
    AtomicBlock,
    BinOp,
    Block,
    Cond,
    CondAtom,
    ContextCall,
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
    """
    Controleert de ASM per top-level scope (main / _ctx_*):
    - X mag na de eerste GUARD X <- ... niet meer gemuteerd worden binnen die scope.
    - Bij HALT / AUTOCLOSE mag de lock-diepte van dat blok niet > 0 zijn.
    - LOCK / UNLOCK op één lijn/pad mag niet onder 0 zakken.
    """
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


class ZSprog3Emitter:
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

        self._active_block: BlockLayout | None = None
        self._active_ctx_name: str | None = None
        self._tmp_slot_cursor: dict[str, int] = {}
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

    def emit(self) -> EmitResult:
        cpu0 = next((b for b in self.program.blocks if b.kind == "CPU0"), None)
        if cpu0 is None:
            self.errors.append("Geen CPU0-blok gevonden")
            return EmitResult(errors=self.errors, warnings=self.warnings)

        cpu0_layout = self.layout.blocks.get("main")
        if cpu0_layout is None:
            self.errors.append("Geen BlockLayout voor 'main' gevonden")
            return EmitResult(errors=self.errors, warnings=self.warnings)

        # --- CPU0 (main) ---
        self._begin_scope("main", cpu0_layout, ctx_name=None, preserve_transfer=False)
        self._label("main")
        self._emit_init_registers(exclude=set())
        fail_halt_lbl = self._new_label("cpu0_slot_fail")
        self._emit_prologue_slot_binding("cpu0", on_full_lbl=fail_halt_lbl)
        self._emit_scalar_inits(cpu0, cpu0_layout)
        for stmt in cpu0.stmts:
            self._emit_stmt(stmt)
        
        self._emit_epilogue_slot_release("cpu0")
        self._label(fail_halt_lbl)
        self._emit("HALT")
        self._end_scope()

        # --- CONTEXT-blokken ---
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
        fail_close_lbl = self._new_label(f"ctx_{ctx_name}_slot_fail")
        self._emit_prologue_slot_binding(f"ctx:{ctx_name}", on_full_lbl=fail_close_lbl)

        if ctx.params:
            param = ctx.params[0]
            if param not in ctx_layout.param_aliases and param in ctx_layout.offsets:
                self._emit_frame_store(
                    FRAME_BODY_OFFSET + ctx_layout.offsets[param],
                    TRANSFER_REG,
                    f"param {param}",
                )

        self._emit_scalar_inits(ctx, ctx_layout)
        for stmt in ctx.stmts:
            self._emit_stmt(stmt)

        self._emit_epilogue_slot_release(f"ctx:{ctx_name}")
        self._label(fail_close_lbl)
        self._emit("AUTOCLOSE") 
        self._end_scope()

    def _begin_scope(
        self,
        scope_key: str,
        block_layout: BlockLayout,
        *,
        ctx_name: str | None,
        preserve_transfer: bool,
    ) -> None:
        self._active_block = block_layout
        self._active_ctx_name = ctx_name
        self._tmp_slot_cursor[scope_key] = FRAME_BODY_OFFSET + block_layout.frame_size
        self._x_locked = False
        self._x_bound_in_scope = False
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
        self._emit(f"LD {SLOT_BASE_REG}, {src_reg}  ; GUARD X <- {src_reg} ({reason})")
        self._x_bound_in_scope = True
        self._x_locked = True

    def _emit_init_registers(self, exclude: set[str]) -> None:
        for reg in ALL_REGS:
            if reg in exclude:
                continue
            if reg == SLOT_BASE_REG and self._x_locked:
                continue
            self._emit(f"LDI {reg}, 0")

    def _emit_prologue_slot_binding(self, tag: str, *, on_full_lbl: str) -> None:
        lock_addr = self.slot_table_base
        status_base = self.slot_status_base

        ok_lbl = self._new_label(f"slot_ok_{tag}")
        fail_unlock_lbl = self._new_label(f"slot_full_unlock_{tag}")
        done_lbl = self._new_label(f"slot_bound_{tag}")

        lock_retry = self._new_label("slot_lock")
        self._label(lock_retry)
        self._emit(f"LOCK {lock_addr}")
        self._emit(f"FAIL {lock_retry}")

        self._emit("LDI C, 0")
        loop_lbl = self._new_label("slot_scan")
        self._label(loop_lbl)
        self._emit(f"LDI {INDEX_REG}, {status_base}")
        self._emit(f"ADD {INDEX_REG}, C")
        self._emit("LDX A, 0")
        self._emit("TSTZ A")
        self._emit(f"JMPT {ok_lbl}")
        self._emit("INC C")
        self._emit(f"LDI A, {MAX_CPU_SLOTS}")
        self._emit("TSTE C, A")
        self._emit(f"JMPT {fail_unlock_lbl}")
        self._emit(f"JMP {loop_lbl}")

        self._label(ok_lbl)
        self._emit(f"LDI {INDEX_REG}, {status_base}")
        self._emit(f"ADD {INDEX_REG}, C")
        self._emit("LDI A, 1")
        self._emit("STX A, 0")

        self._emit(f"LDI A, {self.slots_data_base}")
        self._emit("LDI B, 0")
        mul_lbl = self._new_label("slot_mul")
        mul_done = self._new_label("slot_mul_done")
        self._label(mul_lbl)
        self._emit("TSTE B, C")
        self._emit(f"JMPT {mul_done}")
        self._emit(f"LDI {INDEX_REG}, {self.pool_size}")
        self._emit(f"ADD A, {INDEX_REG}")
        self._emit("INC B")
        self._emit(f"JMP {mul_lbl}")

        self._label(mul_done)
        self._emit(f"UNLOCK {lock_addr}")
        self._emit("LDI K, 1")
        self._bind_slot_base("A", f"{tag} slot_base")
        self._emit_frame_store(SLOT_ID_HEADER_OFFSET, "C", f"{tag} slot_id")
        self._emit_frame_store(SLOT_VALID_HEADER_OFFSET, "K", f"{tag} slot_valid=1")
        self._emit(f"JMP {done_lbl}")

        self._label(fail_unlock_lbl)
        self._emit(f"UNLOCK {lock_addr}")
        self._emit(f"JMP {on_full_lbl}")

        self._label(done_lbl)

    def _emit_epilogue_slot_release(self, tag: str) -> None:
        lock_addr = self.slot_table_base
        status_base = self.slot_status_base
        skip_lbl = self._new_label(f"skip_release_{tag}")
        retry_lbl = self._new_label(f"rel_lock_{tag}")

        self._emit_frame_load(SLOT_VALID_HEADER_OFFSET, "A", "check slot_valid")
        self._emit("TSTZ A")
        self._emit(f"JMPT {skip_lbl}")

        self._emit_frame_load(SLOT_ID_HEADER_OFFSET, "C", "load slot_id")
        self._label(retry_lbl)
        self._emit(f"LOCK {lock_addr}")
        self._emit(f"FAIL {retry_lbl}")
        self._emit(f"LDI {INDEX_REG}, {status_base}")
        self._emit(f"ADD {INDEX_REG}, C")
        self._emit("LDI A, 0")
        self._emit("STX A, 0")
        self._emit(f"UNLOCK {lock_addr}")

        self._label(skip_lbl)

    def _emit_scalar_inits(self, block: Block, bl: BlockLayout) -> None:
        if not block.declare:
            return
        for decl in block.declare.vars:
            if decl.kind == "scalar" and isinstance(decl.init_expr, int) and decl.init_expr != 0:
                off = bl.offsets.get(decl.name)
                if off is not None:
                    self._emit(f"LDI A, {decl.init_expr}")
                    self._emit_frame_store(FRAME_BODY_OFFSET + off, "A", f"init {decl.name}")

    def _emit_frame_load(self, frame_offset: int, dst: str, comment: str = "") -> None:
        if dst == SLOT_BASE_REG:
            self.errors.append("Verboden: frame_load naar X")
            return
        self._emit(f"LD {INDEX_REG}, {SLOT_BASE_REG}")
        suffix = f"  ; {comment}" if comment else ""
        self._emit(f"LDX {dst}, {frame_offset}{suffix}")

    def _emit_frame_store(self, frame_offset: int, src: str, comment: str = "") -> None:
        self._emit(f"LD {INDEX_REG}, {SLOT_BASE_REG}")
        suffix = f"  ; {comment}" if comment else ""
        self._emit(f"STX {src}, {frame_offset}{suffix}")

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

    def _alloc_tmp_frame_slot(self) -> int:
        key = self._active_ctx_name or "main"
        off = self._tmp_slot_cursor.get(key, FRAME_BODY_OFFSET)
        self._tmp_slot_cursor[key] = off + 1
        return off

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
                self._emit_frame_store(FRAME_BODY_OFFSET + bl.offsets[stmt.target], "A", stmt.target)
            else:
                self.errors.append(f"Onbekende frame-variabele '{stmt.target}' in {bl.block_name}")

        elif isinstance(stmt, IndexAssign):
            addr = self._shared_block_addr(stmt.target)
            if addr is None:
                return
            idx_slot = self._alloc_tmp_frame_slot()
            self._emit_expr(stmt.index, "B")
            self._emit_frame_store(idx_slot, "B", "idx_assign idx")
            self._emit_expr(stmt.value, "M")
            self._emit_frame_load(idx_slot, INDEX_REG, "idx_assign idx")
            self._emit(f"STX M, {addr}  ; {stmt.target}[i]")

        elif isinstance(stmt, Poke):
            self._emit_expr(stmt.value, "A")
            if isinstance(stmt.address, int):
                self._emit(f"STO A, {stmt.address}  ; POKE")
            elif isinstance(stmt.address, str) and stmt.address in self.layout.constants:
                self._emit(f"STO A, {self.layout.constants[stmt.address]}  ; POKE {stmt.address}")
            else:
                self.errors.append("POKE met niet-constante adres nog niet ondersteund")

        elif isinstance(stmt, PrtcStmt):
            self._emit_expr(stmt.char_expr, "A")
            self._emit("LDI B, 1")
            self._emit("OUT B, 0")
            self._emit("OUT A, 1")
            self._emit("OUT B, 5")
            self._emit("IOSYNC")

        elif isinstance(stmt, PlotStmt):
            self._emit_expr(stmt.x_expr, "B")
            self._emit_expr(stmt.y_expr, "C")
            self._emit_expr(stmt.color_expr, "A")
            self._emit("LDI K, 2")
            self._emit("OUT K, 0")
            self._emit("OUT A, 1")
            self._emit("OUT B, 2")
            self._emit("OUT C, 3")
            self._emit("OUT K, 5")
            self._emit("IOSYNC")

        elif isinstance(stmt, ContextCall):
            if stmt.name not in self._contexts:
                self.errors.append(f"Onbekende CONTEXT '{stmt.name}'")
                return
            if stmt.arg.tag == "BLOCK":
                addr = self._shared_block_addr(stmt.arg.name)
                if addr is None:
                    return
                self._emit(f"LDI {TRANSFER_REG}, {addr}  ; BLOCK:{stmt.arg.name}")
            else:
                if stmt.arg.name not in bl.offsets:
                    self.errors.append(f"Onbekende VAL-bron '{stmt.arg.name}'")
                    return
                self._emit_frame_load(
                    FRAME_BODY_OFFSET + bl.offsets[stmt.arg.name],
                    TRANSFER_REG,
                    f"VAL:{stmt.arg.name}",
                )

            retry_lbl = self._new_label(f"spawn_{stmt.name}")
            done_lbl = self._new_label(f"spawned_{stmt.name}")
            ctx_lbl = f"_ctx_{stmt.name}"
            self._label(retry_lbl)
            self._emit(f"RCONTEXT {TRANSFER_REG}, {ctx_lbl}")
            self._emit(f"SUCCES {done_lbl}")
            self._emit(f"CONTEXT {TRANSFER_REG}, {ctx_lbl}")
            self._emit(f"SUCCES {done_lbl}")
            self._emit(f"JMP {retry_lbl}")
            self._label(done_lbl)

        elif isinstance(stmt, AtomicBlock):
            lock_addr = self._alloc_atomic_lock(stmt.target)
            acq_lbl = self._new_label("atomic_acq")
            self._label(acq_lbl)
            self._emit(f"LOCK {lock_addr}")
            self._emit(f"FAIL {acq_lbl}")
            for inner in stmt.body:
                self._emit_stmt(inner)
            self._emit(f"UNLOCK {lock_addr}")

        elif isinstance(stmt, SyncStmt):
            sync_lbl = self._new_label("sync")
            for inner in stmt.body:
                self._emit_stmt(inner)
            self._label(sync_lbl)
            self._emit(f"ALLSYNC {sync_lbl}")

        elif isinstance(stmt, IfStmt):
            else_lbl = self._new_label("else")
            end_lbl = self._new_label("endif")
            target = else_lbl if stmt.else_body else end_lbl
            self._emit_cond_jump_false(stmt.cond, target)
            for inner in stmt.then_body:
                self._emit_stmt(inner)
            if stmt.else_body:
                self._emit(f"JMP {end_lbl}")
                self._label(else_lbl)
                for inner in stmt.else_body:
                    self._emit_stmt(inner)
            self._label(end_lbl)

        elif isinstance(stmt, RepeatTimes):
            cnt_slot = self._alloc_tmp_frame_slot()
            loop_lbl = self._new_label("rep_times")
            end_lbl = self._new_label("rep_times_end")

            self._emit(f"LDI B, {stmt.count}")
            self._emit_frame_store(cnt_slot, "B", "repeat counter")

            self._label(loop_lbl)
            self._emit_frame_load(cnt_slot, "B", "repeat cur")
            self._emit("TSTZ B")
            self._emit(f"JMPT {end_lbl}")
            for inner in stmt.body:
                self._emit_stmt(inner)
            self._emit_frame_load(cnt_slot, "B", "repeat dec")
            self._emit("DEC B")
            self._emit_frame_store(cnt_slot, "B", "repeat next")
            self._emit(f"JMP {loop_lbl}")
            self._label(end_lbl)

        elif isinstance(stmt, RepeatUntil):
            loop_lbl = self._new_label("rep_until")
            self._label(loop_lbl)
            for inner in stmt.body:
                self._emit_stmt(inner)
            self._emit_cond_jump_false(stmt.cond, loop_lbl)

        elif isinstance(stmt, MatchStmt):
            end_lbl = self._new_label("match_end")
            for arm in stmt.arms:
                next_lbl = self._new_label("match_next")
                if isinstance(arm, MatchDefaultArm):
                    for inner in arm.body:
                        self._emit_stmt(inner)
                    self._emit(f"JMP {end_lbl}")
                elif isinstance(arm, MatchCondArm):
                    cond = Cond([CondAtom(arm.op, stmt.target_expr, arm.rhs_expr)])
                    self._emit_cond_jump_false(cond, next_lbl)
                    for inner in arm.body:
                        self._emit_stmt(inner)
                    self._emit(f"JMP {end_lbl}")
                    self._label(next_lbl)
                elif isinstance(arm, MatchValueArm):
                    self._emit_expr(stmt.target_expr, "A")
                    self._emit_expr(arm.value_expr, "B")
                    self._emit("TSTE A, B")
                    self._emit(f"JMPF {next_lbl}")
                    for inner in arm.body:
                        self._emit_stmt(inner)
                    self._emit(f"JMP {end_lbl}")
                    self._label(next_lbl)
            self._label(end_lbl)

        elif isinstance(stmt, MsgWrite):
            if len(stmt.values) > MAX_MSG_PAYLOAD:
                self.errors.append(f"WRITE heeft meer dan {MAX_MSG_PAYLOAD} waarden")
                return
            handle_slot = self._alloc_tmp_frame_slot()
            self._emit(f"LDI {HANDLE_REG}, {len(stmt.values)}")
            self._emit(f"LDI B, {stmt.tag}")
            self._emit(f"MSG_START B, {HANDLE_REG}")
            self._emit_frame_store(handle_slot, HANDLE_REG, "tx handle")
            for val in stmt.values:
                self._emit_expr(val, "A")
                self._emit_frame_load(handle_slot, HANDLE_REG, "tx handle")
                self._emit(f"MSG_WRITE {HANDLE_REG}, A")
            self._emit_frame_load(handle_slot, HANDLE_REG, "tx handle")
            self._emit(f"MSG_DONE {HANDLE_REG}")

        elif isinstance(stmt, MsgRead):
            if len(stmt.targets) > MAX_MSG_PAYLOAD:
                self.errors.append(f"READ heeft meer dan {MAX_MSG_PAYLOAD} doelen")
                return
            
            skip_lbl = self._new_label("msg_skip")
            handle_slot = self._alloc_tmp_frame_slot()
            self._emit(f"LDI B, {stmt.tag}")
            self._emit("MSG_PROBE B")
            self._emit(f"FAIL {skip_lbl}")
            self._emit(f"MSG_OPEN {HANDLE_REG}")
            self._emit_frame_store(handle_slot, HANDLE_REG, "rx handle")
            for target in stmt.targets:
                self._emit_frame_load(handle_slot, HANDLE_REG, "rx handle")
                self._emit(f"MSG_READ {HANDLE_REG}, A")
                self._emit_store_lvalue(target, "A")
            self._emit_frame_load(handle_slot, HANDLE_REG, "rx handle")
            self._emit(f"MSG_CLOSE {HANDLE_REG}")
            for inner in stmt.body:
                self._emit_stmt(inner)
            self._label(skip_lbl)

        else:
            self.errors.append(f"Niet-ondersteund statement in emitter: {type(stmt).__name__}")

    def _emit_store_lvalue(self, target: Any, src_reg: str) -> None:
        bl = self._active_block
        if bl is None or not isinstance(target, tuple):
            return
        if target[0] == "var":
            name = target[1]
            if name in bl.offsets:
                self._emit_frame_store(FRAME_BODY_OFFSET + bl.offsets[name], src_reg, name)
            else:
                self.errors.append(f"Onbekend READ-doel '{name}'")

        elif target[0] == "index":
            name, idx_expr = target[1], target[2]
            addr = self._shared_block_addr(name)
            if addr is None:
                return
            val_slot = self._alloc_tmp_frame_slot()
            self._emit_frame_store(val_slot, src_reg, "rx idx val")
            self._emit_expr(idx_expr, INDEX_REG)
            self._emit_frame_load(val_slot, "M", "rx idx val")
            self._emit(f"STX M, {addr}  ; {name}[i]")

    def _emit_cond_jump_false(self, cond: Cond, target_lbl: str) -> None:
        for atom in cond.atoms:
            self._emit_expr(atom.left, "A")
            self._emit_expr(atom.right, "B")
            if atom.op == "==":
                self._emit("TSTE A, B")
                self._emit(f"JMPF {target_lbl}")
            elif atom.op == ">":
                self._emit("TSTG A, B")
                self._emit(f"JMPF {target_lbl}")
            elif atom.op == "<":
                self._emit("TSTG B, A")
                self._emit(f"JMPF {target_lbl}")
            else:
                self.errors.append(f"Onbekende conditie-operator '{atom.op}'")

    def _emit_expr(self, expr: Any, dst: str) -> None:
        if dst == SLOT_BASE_REG:
            self.errors.append("Verboden: expressie-doel mag X niet zijn")
            return
        bl = self._active_block
        if isinstance(expr, int):
            self._emit(f"LDI {dst}, {expr}")
        elif isinstance(expr, str):
            if expr in self.layout.constants:
                self._emit(f"LDI {dst}, {self.layout.constants[expr]}")
            elif bl and expr in bl.offsets:
                self._emit_frame_load(FRAME_BODY_OFFSET + bl.offsets[expr], dst, expr)
            else:
                self.errors.append(f"Onbekende identifier '{expr}'")
        elif isinstance(expr, KeyRead):
            if self._active_ctx_name is not None:
                self.errors.append("KEY mag alleen in CPU0 gebruikt worden")
                return
            self._emit("IOSYNC")
            self._emit(f"IN {dst}, 6")
        elif isinstance(expr, IndexRead):
            addr = self._shared_block_addr(expr.base)
            if addr is None:
                return
            self._emit_expr(expr.index, INDEX_REG)
            self._emit(f"LDX {dst}, {addr}  ; {expr.base}[i]")
        elif isinstance(expr, UnaryOp) and expr.op == "-":
            self._emit_expr(expr.operand, dst)
            tmp = "K" if dst != "K" else "L"
            self._emit(f"LDI {tmp}, 0")
            self._emit(f"SUB {tmp}, {dst}")
            self._emit(f"LD {dst}, {tmp}")
        elif isinstance(expr, BinOp):
            op_map = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD"}
            mnemonic = op_map.get(expr.op)
            if not mnemonic:
                self.errors.append(f"Onbekende operator '{expr.op}'")
                return
            rhs_slot = self._alloc_tmp_frame_slot()
            self._emit_expr(expr.right, "B")
            self._emit_frame_store(rhs_slot, "B", "binop rhs")
            self._emit_expr(expr.left, dst)
            self._emit_frame_load(rhs_slot, "K", "binop rhs")
            self._emit(f"{mnemonic} {dst}, K")
        else:
            self.errors.append(f"Niet-ondersteunde expressie in emitter: {type(expr).__name__}")

    def _new_id(self) -> int:
        self._lbl_seq += 1
        return self._lbl_seq

    def _new_label(self, prefix: str) -> str:
        return f"__L_{prefix}_{self._new_id()}"

    def _emit(self, instr: str) -> None:
        if self._x_locked:
            mnem, ops = _parse_instr(instr)
            if mnem in MUTATING_DEST_OPS and ops and ops[0] == SLOT_BASE_REG:
                self.errors.append(f"X-LOCK: verboden mutatie van X in '{instr}'")
                return
        self.lines.append(f"    {instr}")
        self._pc += 1

    def _label(self, name: str) -> None:
        self.labels[name] = self._pc
        self.lines.append(f"{name}:")


def emit_program(
    program: Program,
    layout: ProgramLayout,
    *,
    slot_table_base: int | None = None,
    shared_base: int | None = None,
    strict_x_verify: bool = True,
) -> EmitResult:
    return ZSprog3Emitter(
        program,
        layout,
        slot_table_base=slot_table_base,
        shared_base=shared_base,
        strict_x_verify=strict_x_verify,
    ).emit()