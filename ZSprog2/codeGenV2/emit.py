from dataclasses import dataclass, field
from typing import Any

from transformer import (
    Program,
    Assign,
    BinOp,
    UnaryOp,
    IndexRead,
    IndexAssign,
    NewExpr,
    FieldRead,
    FieldAssign,
    FieldIndexRead,
    FieldIndexAssign,
    Poke,
    SyncStmt,
    AtomicBlock,
    ContextCall,
    ToFp,
    FromFp,
    MulFp,
    DivFp,
    Cond,
    CondAtom,
    IfStmt,
    RepeatTimes,
    RepeatUntil,
    MatchStmt,
    MatchValueArm,
    MatchCondArm,
    MatchDefaultArm,
    PrtcStmt,
    PlotStmt,
    HeapInit,
    Alloc,
    KeyRead,
    Free,
    MsgWrite,
    MsgRead,
)
from validate import ValidationResult
from layout import LayoutResult
from std_mem import PrivateSlotEmitter, StdMemEmitter
from std_fixpoint import StdFixedPointEmitter
from std_msg import StdMsgEmitter

SLOT_BASE_REG = "X"
SLOT_ID_OFFSET = 1
SLOT_BODY_OFFSET = 2
HEAP_HEADER_SIZE = 3  # +0 lock, +1 status, +2 size

ALL_REGS = ("I", "A", "B", "C", "K", "L", "M", "X", "Y", "Z")


@dataclass
class EmitResult:
    lines: list[str] = field(default_factory=list)
    labels: dict[str, int] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


class EmitterV2:
    def __init__(self, program: Program, validation: ValidationResult, layout_res: LayoutResult):
        self.program = program
        self.validation = validation
        self.layout = layout_res
        self.lines: list[str] = []
        self.labels: dict[str, int] = {}
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self._atomic_lock_addrs: dict[str, int] = {}
        self._lbl_id = 0
        self._pc = 0

        self._heap_emitter: StdMemEmitter | None = None
        self._heap_bases: dict[str, int] = {}
        self._pointer_vars: set[str] = set()
        self._var_struct_types: dict[str, str] = {}
        self._struct_defs = {
            s.name: s
            for b in self.program.blocks
            if b.declare
            for s in b.declare.structs
        }

        self._fp_emitter: StdFixedPointEmitter | None = None
        self._msg_emitter = StdMsgEmitter(slot_base_reg=SLOT_BASE_REG, handle_reg="Y")


        self._ctx_param_tags: dict[str, str] = {}
        self._ctx_ptr_params: set[str] = set()
        self._loop_frame_stack: list[int] = []
        self._next_tmp_frame_offset: dict[str, int] = {}
        self._free_loop_slots: dict[str, list[int]] = {}

        self._active_ctx: str | None = None
        self._ctx_param_map: dict[str, str] = {}
        self._ctx_val_slots: dict[str, int] = {}
        self._ctx_blocks = {
            b.name: b for b in self.program.blocks
            if b.kind == "CONTEXT" and b.name
        }

        self._cpu0_scalar_offsets: dict[str, int] = {}
        for name, slot in self.layout.cpu0_slots.items():
            if slot.kind == "scalar" and slot.storage == "PRIVATE_FRAME":
                self._cpu0_scalar_offsets[name] = slot.offset

        priv = self.layout.segments.get("PRIVATE")
        priv_base = priv.base if priv else 1024
        pool_size = (
            self.layout.private_layout.pool_size
            if self.layout.private_layout
            else (self.layout.pool_size or 160)
        )
        self._slot_emitter = PrivateSlotEmitter(priv_start=priv_base, pool_size=pool_size)

    def _emit_init_all_registers(self, exclude: set[str] | None = None) -> None:
        skipped = exclude or set()
        for reg in ALL_REGS:
            if reg not in skipped:
                self._emit(f"LDI {reg}, 0")

    def _is_pointer_var(self, name: str) -> bool:
        if name in self._pointer_vars:
            return True
        if self._active_ctx is not None and name in self._ctx_ptr_params:
            return True
        slot = self.layout.cpu0_slots.get(name)
        return slot is not None and slot.kind == "pointer"

    def _emit_pointer_base_to_reg(self, name: str, dst: str) -> None:
        p_off = self._private_scalar_offset(name)
        if p_off is not None:
            self._emit_frame_load(p_off, dst, f"ptr {name}")
            return
        addr = self._slot_addr(name)
        if addr is not None:
            self._emit(f"LDM {dst}, {addr}  ; ptr {name}")

    def _private_scalar_offset(self, name: str) -> int | None:
        if self._active_ctx is not None:
            return self._ctx_val_slots.get(name)
        return self._cpu0_scalar_offsets.get(name)

    def _resolve_struct_field(self, base: str, field_name: str) -> tuple[int, str] | None:
        struct_name = self._var_struct_types.get(base)
        if not struct_name and self._active_ctx is not None:
            contract = self.validation.contracts.get(self._active_ctx)
            if contract and contract.struct_name:
                struct_name = contract.struct_name
        if not struct_name:
            self.errors.append(f"Onbekend struct-type voor '{base}' bij veld '{field_name}'")
            return None
        sl = self.layout.structs.get(struct_name)
        if not sl or field_name not in sl.field_offsets:
            self.errors.append(f"Onbekend veld '{field_name}' op STRUCT '{struct_name}'")
            return None
        return sl.field_offsets[field_name], sl.field_types.get(field_name, "VAL")

    def _alloc_loop_slot(self, scope_key: str) -> int:
        pool = self._free_loop_slots.setdefault(scope_key, [])
        if pool:
            return pool.pop()

        off = self._next_tmp_frame_offset.get(scope_key, SLOT_BODY_OFFSET + 4)
        self._next_tmp_frame_offset[scope_key] = off + 1
        return off

    def _release_loop_slot(self, scope_key: str, slot_off: int) -> None:
        pool = self._free_loop_slots.setdefault(scope_key, [])
        pool.append(slot_off)

    def _make_handle_ops(
        self,
        scope_key: str,
        comment: str,
    ) -> tuple[int, Any, Any]:
        handle_slot = self._alloc_loop_slot(scope_key)

        def store_handle(out: list[str]) -> None:
            saved_lines = self.lines
            self.lines = out
            self._sync_pc_from_lines()
            self._emit_frame_store(handle_slot, self._msg_emitter.handle_reg, comment)
            self.lines = saved_lines

        def load_handle(out: list[str]) -> None:
            saved_lines = self.lines
            self.lines = out
            self._sync_pc_from_lines()
            self._emit_frame_load(handle_slot, self._msg_emitter.handle_reg, comment)
            self.lines = saved_lines

        return handle_slot, store_handle, load_handle

    def _emit_in_buffer(self, out: list[str], fn: Any) -> None:
        saved_lines = self.lines
        self.lines = out
        self._sync_pc_from_lines()
        try:
            fn()
        finally:
            self._sync_pc_from_lines()
            self.lines = saved_lines

    def _emit_context_block(self, ctx: Any) -> None:
        ctx_name = ctx.name or "anon"
        self._label(f"_ctx_{ctx_name}")
        self._emit_init_all_registers(exclude={"Z"})
        self._slot_emitter.emit_slot_claim(out_base_reg="A", out_slot_reg="B", lines=self.lines)
        self._sync_pc_from_lines()
        self._emit(f"LD {SLOT_BASE_REG}, A")
        self._emit_frame_store(SLOT_ID_OFFSET, "B", "ctx slot_id")

        prev_ctx = self._active_ctx
        self._active_ctx = ctx_name
        ctx_slots = self.layout.context_slots.get(ctx_name, {})
        next_off = SLOT_BODY_OFFSET
        offsets: dict[str, int] = {}

        prev_ptr_params = self._ctx_ptr_params
        self._ctx_ptr_params = set()
        if ctx.params:
            p0 = ctx.params[0]
            offsets[p0] = next_off
            self._emit_frame_store(next_off, "Z", f"param {p0}")
            if self._ctx_param_tags.get(ctx_name) == "PTR":
                self._ctx_ptr_params.add(p0)
            next_off += 1

        if ctx.declare:
            for v in ctx.declare.vars:
                if v.name in offsets:
                    continue
                slot = ctx_slots.get(v.name)
                size = slot.size if slot else 1
                offsets[v.name] = next_off
                init_val = getattr(v, "init_expr", None)
                if isinstance(init_val, int):
                    self._emit(f"LDI A, {init_val}")
                    self._emit_frame_store(next_off, "A", f"init {v.name}")
                next_off += size

        self._ctx_val_slots = offsets
        self._next_tmp_frame_offset[ctx_name] = next_off
        for s in ctx.stmts:
            self._emit_stmt(s)

        self._emit_frame_load(SLOT_ID_OFFSET, "B", "ctx slot_id")
        self._slot_emitter.emit_slot_release(slot_reg="B", lines=self.lines)
        self._sync_pc_from_lines()
        self._emit("AUTOCLOSE")
        self._ctx_ptr_params = prev_ptr_params
        self._active_ctx = prev_ctx

    def _emit_set_i_to_slot_base(self) -> None:
        self._emit("LDI I, 0")
        self._emit(f"ADD I, {SLOT_BASE_REG}")
        # self._emit(f"LD I, {SLOT_BASE_REG}")

    def _emit_frame_load(self, offset: int, dst: str, comment: str = "") -> None:
        self._emit_set_i_to_slot_base()
        suffix = f"  ; {comment}" if comment else ""
        self._emit(f"LDX {dst}, {offset}{suffix}")

    def _emit_frame_store(self, offset: int, src: str, comment: str = "") -> None:
        self._emit_set_i_to_slot_base()
        suffix = f"  ; {comment}" if comment else ""
        self._emit(f"STX {src}, {offset}{suffix}")

    def _shared_addr(self, name: str) -> int | None:
        slot = self.layout.cpu0_slots.get(name)
        if slot is None:
            self.errors.append(f"Onbekend CPU0-slot: {name}")
            return None
        shared = self.layout.segments.get("SHARED")
        base = shared.base if shared else 0
        return base + slot.offset

    def _ctx_block_addr(self, name: str) -> int | None:
        if self._active_ctx is not None:
            ctx = self._ctx_blocks.get(self._active_ctx)
            if ctx and ctx.params and name == ctx.params[0]:
                mapped = self._ctx_param_map.get(self._active_ctx)
                if mapped:
                    return self._shared_addr(mapped)
        return self._shared_addr(name)

    def _new_label(self, prefix: str) -> str:
        self._lbl_id += 1
        return f"__L_{prefix}_{self._lbl_id}"

    def _emit(self, instr: str) -> None:
        self.lines.append(f"    {instr}")
        self._pc += 1

    def _label(self, name: str) -> None:
        self.labels[name] = self._pc
        self.lines.append(f"{name}:")

    def _alloc_shared_lock_word(self, target: str) -> int:
        shared_base = self.layout.segments["SHARED"].base
        shared_end = shared_base + self.layout.segments["SHARED"].size
        used_locks = set(self._atomic_lock_addrs.values())

        candidate = shared_end - 1
        while candidate >= shared_base:
            if candidate not in used_locks and not self._addr_in_shared_slots(candidate):
                return candidate
            candidate -= 1

        raise RuntimeError(f"Geen vrije lock-cel in SHARED voor ATOMIC target '{target}'")

    def _addr_in_shared_slots(self, addr: int) -> bool:
        shared = self.layout.segments.get("SHARED")
        base = shared.base if shared else 0
        for slot in self.layout.cpu0_slots.values():
            if slot.storage == "SHARED" or slot.kind == "block":
                start = base + slot.offset
                size = getattr(slot, "size", 1) or 1
                if start <= addr < start + size:
                    return True
        return False

    def _atomic_lock_addr(self, target: str) -> int | None:
        base_addr = self._ctx_block_addr(target)
        if base_addr is None:
            return None
        if target not in self._atomic_lock_addrs:
            lock_addr = self._alloc_shared_lock_word(target)
            self._atomic_lock_addrs[target] = lock_addr
        return self._atomic_lock_addrs[target]

    def _sync_pc_from_lines(self) -> None:
        self._pc = sum(
            1
            for raw in self.lines
            if (s := raw.split(";", 1)[0].strip()) and not s.endswith(":")
        )

    def _get_fp_emitter(self) -> StdFixedPointEmitter | None:
        if self._fp_emitter is not None:
            return self._fp_emitter
        scale = self.layout.scale
        if scale is None or not isinstance(scale, int) or isinstance(scale, bool) or scale < 1:
            self.errors.append("Fixed-point operatie vereist SCALE > 0 in MAP")
            return None
        self._fp_emitter = StdFixedPointEmitter(scale=scale)
        return self._fp_emitter

    def _slot_addr(self, name: str) -> int | None:
        slot = self.layout.cpu0_slots.get(name)
        if slot is None:
            self.errors.append(f"Onbekend CPU0-slot: {name}")
            return None
        shared = self.layout.segments.get("SHARED")
        base = shared.base if shared else 0
        return base + slot.offset

    def _emit_read_target_store(self, target: Any, src_reg: str = "A") -> None:
        if not isinstance(target, tuple) or not target:
            self.errors.append("Ongeldig READ-doel")
            return

        kind = target[0]
        if kind == "var":
            name = target[1]
            if src_reg != "A":
                self._emit(f"LD A, {src_reg}")
            p_off = self._private_scalar_offset(name)
            if p_off is not None:
                self._emit_frame_store(p_off, "A", name)
            else:
                addr = self._slot_addr(name)
                if addr is not None:
                    self._emit(f"STO A, {addr}  ; {name}")

        elif kind == "index":
            name, idx_expr = target[1], target[2]
            if src_reg != "M":
                self._emit(f"LD M, {src_reg}")
            if self._is_pointer_var(name):
                self._emit_expr_to_reg(idx_expr, "C")
                self._emit_pointer_base_to_reg(name, "A")
                self._emit(f"LDI I, {HEAP_HEADER_SIZE}")
                self._emit("ADD I, A")
                self._emit("ADD I, C")
                self._emit(f"STX M, 0  ; (*{name})[i]")
                return
            addr = self._ctx_block_addr(name)
            if addr is not None:
                self._emit_expr_to_reg(idx_expr, "I")
                self._emit(f"STX M, {addr}  ; {name}[i]")

        elif kind == "field":
            base, field_name = target[1], target[2]
            info = self._resolve_struct_field(base, field_name)
            if info is None:
                return
            field_off, _ = info
            if src_reg != "M":
                self._emit(f"LD M, {src_reg}")
            self._emit_pointer_base_to_reg(base, "A")
            self._emit(f"LDI I, {HEAP_HEADER_SIZE + field_off}")
            self._emit("ADD I, A")
            self._emit(f"STX M, 0  ; {base}.{field_name}")

        elif kind == "field_index":
            base, field_name, idx_expr = target[1], target[2], target[3]
            info = self._resolve_struct_field(base, field_name)
            if info is None:
                return
            field_off, ftype = info
            if src_reg != "M":
                self._emit(f"LD M, {src_reg}")
            self._emit_expr_to_reg(idx_expr, "C")
            self._emit_pointer_base_to_reg(base, "A")
            self._emit(f"LDI I, {HEAP_HEADER_SIZE + field_off}")
            self._emit("ADD I, A")
            self._emit("LDX B, 0")
            if ftype == "PTR":
                self._emit(f"LDI I, {HEAP_HEADER_SIZE}")
                self._emit("ADD I, B")
            else:
                self._emit(f"LD I, B")
            self._emit("ADD I, C")
            self._emit(f"STX M, 0  ; {base}.{field_name}[i]")

        else:
            self.errors.append(f"Onbekend READ-doel: {kind}")

    def emit(self) -> EmitResult:
        if not self.validation.ok:
            self.errors.append("Emit geweigerd: validatie bevat fouten")
        if not self.layout.ok:
            self.errors.append("Emit geweigerd: layout bevat fouten")
        if self.errors:
            return EmitResult(errors=self.errors, warnings=self.warnings)

        cpu0 = next((b for b in self.program.blocks if b.kind == "CPU0"), None)
        if cpu0 is None:
            self.errors.append("Geen CPU0-blok gevonden")
            return EmitResult(errors=self.errors, warnings=self.warnings)

        self._label("main")
        self._emit_init_all_registers()
        self._slot_emitter.emit_slot_claim(out_base_reg="A", out_slot_reg="B", lines=self.lines)
        self._sync_pc_from_lines()
        self._emit(f"LD {SLOT_BASE_REG}, A")
        self._emit_frame_store(SLOT_ID_OFFSET, "B", "cpu0 slot_id")
        if cpu0.declare:
            for v in cpu0.declare.vars:
                init_val = getattr(v, "init_expr", None)
                if isinstance(init_val, int) and init_val != 0:
                    p_off = self._private_scalar_offset(v.name)
                    if p_off is not None:
                        self._emit(f"LDI A, {init_val}")
                        self._emit_frame_store(p_off, "A", f"init {v.name}")
                    else:
                        addr = self._slot_addr(v.name)
                        if addr is not None:
                            self._emit(f"LDI A, {init_val}")
                            self._emit(f"STO A, {addr}  ; init {v.name}")
        cpu0_slots = self.layout.cpu0_slots.values()
        max_end = max(
            [SLOT_ID_OFFSET + 1]
            + [
                s.offset + (getattr(s, "size", 1) or 1)
                for s in cpu0_slots
                if s.storage == "PRIVATE_FRAME"
            ]
        )
        self._next_tmp_frame_offset["__cpu0__"] = max_end
        for stmt in cpu0.stmts:
            self._emit_stmt(stmt)
        self._emit_frame_load(SLOT_ID_OFFSET, "B", "cpu0 slot_id")
        self._slot_emitter.emit_slot_release(slot_reg="B", lines=self.lines)
        self._sync_pc_from_lines()
        self._emit("HALT")

        for ctx_name, ctx in self._ctx_blocks.items():
            self._emit_context_block(ctx)

        return EmitResult(
            lines=self.lines,
            labels=self.labels,
            errors=self.errors,
            warnings=self.warnings,
        )

    def _emit_stmt(self, stmt: Any) -> None:
        if isinstance(stmt, Assign):
            if isinstance(stmt.value, NewExpr):
                self._pointer_vars.add(stmt.target)
                self._var_struct_types[stmt.target] = stmt.value.struct_name
            elif isinstance(stmt.value, Alloc):
                self._pointer_vars.add(stmt.target)
                self._var_struct_types.pop(stmt.target, None)
            elif isinstance(stmt.value, int) and stmt.value == 0:
                self._pointer_vars.discard(stmt.target)
                self._var_struct_types.pop(stmt.target, None)

            self._emit_expr_to_reg(stmt.value, "A")
            p_off = self._private_scalar_offset(stmt.target)
            if p_off is not None:
                self._emit_frame_store(p_off, "A", stmt.target)
            else:
                addr = self._slot_addr(stmt.target)
                if addr is not None:
                    self._emit(f"STO A, {addr}  ; {stmt.target}")

        elif isinstance(stmt, FieldAssign):
            info = self._resolve_struct_field(stmt.target, stmt.field)
            if info is None:
                return
            field_off, _ = info
            self._emit_expr_to_reg(stmt.value, "M")
            self._emit_pointer_base_to_reg(stmt.target, "A")
            self._emit(f"LDI I, {HEAP_HEADER_SIZE + field_off}")
            self._emit("ADD I, A")
            self._emit(f"STX M, 0  ; {stmt.target}.{stmt.field}")

        elif isinstance(stmt, FieldIndexAssign):
            info = self._resolve_struct_field(stmt.target, stmt.field)
            if info is None:
                return
            field_off, ftype = info
            self._emit_expr_to_reg(stmt.value, "M")
            self._emit_expr_to_reg(stmt.index, "C")
            self._emit_pointer_base_to_reg(stmt.target, "A")
            self._emit(f"LDI I, {HEAP_HEADER_SIZE + field_off}")
            self._emit("ADD I, A")
            self._emit("LDX B, 0")
            if ftype == "PTR":
                self._emit(f"LDI I, {HEAP_HEADER_SIZE}")
                self._emit("ADD I, B")
            else:
                self._emit("LD I, B")
            self._emit("ADD I, C")
            self._emit(f"STX M, 0  ; {stmt.target}.{stmt.field}[i]")

        elif isinstance(stmt, IndexAssign):
            if self._is_pointer_var(stmt.target):
                self._emit_expr_to_reg(stmt.value, "M")
                self._emit_expr_to_reg(stmt.index, "C")
                self._emit_pointer_base_to_reg(stmt.target, "A")
                self._emit(f"LDI I, {HEAP_HEADER_SIZE}")
                self._emit("ADD I, A")
                self._emit("ADD I, C")
                self._emit(f"STX M, 0  ; (*{stmt.target})[i]")
                return

            addr = self._ctx_block_addr(stmt.target)
            if addr is None:
                return
            self._emit_expr_to_reg(stmt.value, "M")
            self._emit_expr_to_reg(stmt.index, "I")
            self._emit(f"STX M, {addr}  ; {stmt.target}[i]")

        elif isinstance(stmt, RepeatTimes):
            scope_key = self._active_ctx or "__cpu0__"
            slot_off = self._alloc_loop_slot(scope_key)
            loop_lbl = self._new_label("rep_times")
            end_lbl = self._new_label("rep_times_end")

            if isinstance(stmt.count, int):
                self._emit(f"LDI B, {stmt.count}")
            else:
                self._emit_expr_to_reg(stmt.count, "B")
            self._emit_frame_store(slot_off, "B", "rep_times init")

            self._loop_frame_stack.append(slot_off)
            try:
                self._label(loop_lbl)
                self._emit_frame_load(slot_off, "B", "rep_times cur")
                self._emit("TSTZ B")
                self._emit(f"JMPT {end_lbl}")
                for s in stmt.body:
                    self._emit_stmt(s)
                self._emit_frame_load(slot_off, "B", "rep_times dec")
                self._emit("DEC B")
                self._emit_frame_store(slot_off, "B", "rep_times next")
                self._emit(f"JMP {loop_lbl}")
                self._label(end_lbl)
            finally:
                self._loop_frame_stack.pop()
                self._release_loop_slot(scope_key, slot_off)

        elif isinstance(stmt, RepeatUntil):
            loop_lbl = self._new_label("rep_until")
            self._label(loop_lbl)
            for s in stmt.body:
                self._emit_stmt(s)
            self._emit_cond_jump_if_false(stmt.cond, loop_lbl)

        elif isinstance(stmt, IfStmt):
            else_lbl = self._new_label("else")
            end_lbl = self._new_label("endif")
            target_lbl = else_lbl if stmt.else_body else end_lbl
            self._emit_cond_jump_if_false(stmt.cond, target_lbl)
            for s in stmt.then_body:
                self._emit_stmt(s)
            if stmt.else_body:
                self._emit(f"JMP {end_lbl}")
                self._label(else_lbl)
                for s in stmt.else_body:
                    self._emit_stmt(s)
            self._label(end_lbl)

        elif isinstance(stmt, MatchStmt):
            end_lbl = self._new_label("match_end")
            for arm in stmt.arms:
                next_lbl = self._new_label("match_next")
                if isinstance(arm, MatchDefaultArm):
                    for s in arm.body:
                        self._emit_stmt(s)
                    self._emit(f"JMP {end_lbl}")
                elif isinstance(arm, MatchCondArm):
                    atom = CondAtom(op=arm.op, left=stmt.target_expr, right=arm.rhs_expr)
                    self._emit_atom_jump_if_false(atom, next_lbl)
                    for s in arm.body:
                        self._emit_stmt(s)
                    self._emit(f"JMP {end_lbl}")
                    self._label(next_lbl)
                elif isinstance(arm, MatchValueArm):
                    self._emit_expr_to_reg(stmt.target_expr, "A")
                    self._emit_expr_to_reg(arm.value_expr, "B")
                    self._emit("TSTE A, B")
                    self._emit(f"JMPF {next_lbl}")
                    for s in arm.body:
                        self._emit_stmt(s)
                    self._emit(f"JMP {end_lbl}")
                    self._label(next_lbl)
                else:
                    self.errors.append(f"Onbekende MATCH-arm: {type(arm).__name__}")
            self._label(end_lbl)

        elif isinstance(stmt, Poke):
            if isinstance(stmt.address, int):
                self._emit_expr_to_reg(stmt.value, "A")
                self._emit(f"STO A, {stmt.address}  ; POKE")
            elif isinstance(stmt.address, str):
                addr = self._shared_addr(stmt.address)
                if addr is not None:
                    self._emit_expr_to_reg(stmt.value, "A")
                    self._emit(f"STO A, {addr}  ; POKE {stmt.address}")
            else:
                self.errors.append("POKE met expressie-adres nog niet ondersteund")

        elif isinstance(stmt, SyncStmt):
            lbl = self._new_label("sync")
            for s in stmt.body or []:
                self._emit_stmt(s)
            self._label(lbl)
            self._emit(f"ALLSYNC {lbl}")

        elif isinstance(stmt, AtomicBlock):
            if self._is_pointer_var(stmt.target):
                lock_reg = "Y"
                acq = self._new_label("atomic_ptr_acq")
                self._emit_pointer_base_to_reg(stmt.target, lock_reg)
                self._label(acq)
                self._emit(f"LOCKP {lock_reg}")
                self._emit(f"FAIL {acq}")
                for s in stmt.body:
                    self._emit_stmt(s)
                self._emit_pointer_base_to_reg(stmt.target, lock_reg)
                self._emit(f"UNLOCKP {lock_reg}")
                return

            lock_addr = self._atomic_lock_addr(stmt.target)
            if lock_addr is None:
                return
            acq = self._new_label("atomic_acq")
            self._label(acq)
            self._emit(f"LOCK {lock_addr}")
            self._emit(f"FAIL {acq}")
            for s in stmt.body:
                self._emit_stmt(s)
            self._emit(f"UNLOCK {lock_addr}")

        elif isinstance(stmt, ContextCall):
            ctx = self._ctx_blocks.get(stmt.name)
            if ctx is None:
                self.errors.append(f"Onbekende CONTEXT: {stmt.name}")
                return
            arg_name = stmt.arg.name

            if stmt.arg.tag == "BLOCK":
                arg_addr = self._shared_addr(arg_name)
                if arg_addr is None:
                    return
                self._emit(f"LDI Z, {arg_addr}  ; BLOCK:{arg_name}")
                self._ctx_param_map[stmt.name] = arg_name
                self._ctx_param_tags[stmt.name] = "BLOCK"
            elif stmt.arg.tag == "PTR":
                p_off = self._cpu0_scalar_offsets.get(arg_name)
                if p_off is not None:
                    self._emit_frame_load(p_off, "Z", f"PTR:{arg_name}")
                else:
                    arg_addr = self._shared_addr(arg_name)
                    if arg_addr is None:
                        return
                    self._emit(f"LDM Z, {arg_addr}  ; PTR:{arg_name}")
                self._ctx_param_map[stmt.name] = arg_name
                self._ctx_param_tags[stmt.name] = "PTR"
            else:
                p_off = self._cpu0_scalar_offsets.get(arg_name)
                if p_off is not None:
                    self._emit_frame_load(p_off, "Z", f"VAL:{arg_name}")
                else:
                    arg_addr = self._shared_addr(arg_name)
                    if arg_addr is None:
                        return
                    self._emit(f"LDM Z, {arg_addr}  ; VAL:{arg_name}")

            retry = self._new_label(f"spawn_{stmt.name}")
            done = self._new_label(f"spawned_{stmt.name}")
            ctx_lbl = f"_ctx_{stmt.name}"
            self._label(retry)
            self._emit(f"RCONTEXT Z, {ctx_lbl}")
            self._emit(f"SUCCES {done}")
            self._emit(f"CONTEXT Z, {ctx_lbl}")
            self._emit(f"SUCCES {done}")
            self._emit(f"JMP {retry}")
            self._label(done)

        elif isinstance(stmt, PrtcStmt):
            self._emit_expr_to_reg(stmt.char_expr, "A")
            self._emit("LDI B, 1")
            self._emit("OUT B, 0")
            self._emit("OUT A, 1")
            self._emit("OUT B, 5")
            self._emit("IOSYNC")

        elif isinstance(stmt, PlotStmt):
            self._emit_expr_to_reg(stmt.x_expr, "B")
            self._emit_expr_to_reg(stmt.y_expr, "C")
            self._emit_expr_to_reg(stmt.color_expr, "A")
            self._emit("LDI K, 2")
            self._emit("OUT K, 0")
            self._emit("OUT A, 1")
            self._emit("OUT B, 2")
            self._emit("OUT C, 3")
            self._emit("OUT K, 5")
            self._emit("IOSYNC")

        elif isinstance(stmt, HeapInit):
            addr = self._shared_addr(stmt.base)
            if addr is None:
                return
            if not isinstance(stmt.size, int) or stmt.size < 8:
                self.errors.append(
                    f"HEAP({stmt.base}, {stmt.size}) vereist een constante grootte >= 8"
                )
                return
            heap = StdMemEmitter(heap_base=addr, heap_size=stmt.size)
            heap.emit_init(self.lines)
            self._sync_pc_from_lines()
            self._heap_emitter = heap
            self._heap_bases[stmt.base] = addr

        elif isinstance(stmt, Free):
            if self._heap_emitter is None:
                self.errors.append("FREE gebruikt vóór HEAP(...)")
                return
            if isinstance(stmt.ptr, str) and not self._is_pointer_var(stmt.ptr):
                self.errors.append(f"FREE op niet-pointer '{stmt.ptr}'")
                return

            self._emit_expr_to_reg(stmt.ptr, "B")
            skip_lbl = self._new_label("free_null")
            self._emit("TSTZ B")
            self._emit(f"JMPT {skip_lbl}")
            self._heap_emitter.emit_free(ptr_reg="B", lines=self.lines)
            self._sync_pc_from_lines()
            self._label(skip_lbl)

        elif isinstance(stmt, MsgWrite):
            if not isinstance(stmt.tag, int) or isinstance(stmt.tag, bool):
                self.errors.append(f"WRITE vereist een oplosbare integer-tag (gevonden: {stmt.tag!r})")
                return
            scope_key = self._active_ctx or "__cpu0__"
            handle_slot, store_handle, load_handle = self._make_handle_ops(
                scope_key, "msg tx handle"
            )

            expr_emitters = []
            for val_expr in stmt.values:
                def make_emitter(e: Any):
                    def _emit_val(dst: str, protected: set[str], out: list[str]) -> None:
                        if dst in protected:
                            self.errors.append(
                                f"WRITE payload mag niet naar protected register '{dst}' schrijven"
                            )
                            return
                        self._emit_in_buffer(out, lambda: self._emit_expr_to_reg(e, dst))
                    return _emit_val
                expr_emitters.append(make_emitter(val_expr))

            try:
                self._msg_emitter.emit_write(
                # self._msg_emitter.emit_write_smoke(
                    msg_type=stmt.tag,
                    expr_emitters=expr_emitters,
                    lines=self.lines,
                    store_handle=store_handle,
                    load_handle=load_handle,
                )
            except (TypeError, ValueError) as exc:
                self.errors.append(str(exc))
            finally:
                self._sync_pc_from_lines()
                self._release_loop_slot(scope_key, handle_slot)

        elif isinstance(stmt, MsgRead):
            if self._active_ctx is not None:
                self.errors.append("READ mag alleen in CPU0 gebruikt worden")
                return
            if not isinstance(stmt.tag, int) or isinstance(stmt.tag, bool):
                self.errors.append(f"READ vereist een oplosbare integer-tag (gevonden: {stmt.tag!r})")
                return

            scope_key = "__cpu0__"
            handle_slot, store_handle, load_handle = self._make_handle_ops(
                scope_key, "msg rx handle"
            )

            target_stores = []
            for target in stmt.targets:
                def make_store(t: Any):
                    def _store(src: str, protected: set[str], out: list[str]) -> None:
                        self._emit_in_buffer(out, lambda: self._emit_read_target_store(t, src))
                    return _store
                target_stores.append(make_store(target))

            def emit_body(protected: set[str], out: list[str]) -> None:
                self._emit_in_buffer(
                    out,
                    lambda: [self._emit_stmt(s) for s in stmt.body],
                )

            try:
                self._msg_emitter.emit_read(
                    msg_type=stmt.tag,
                    target_stores=target_stores,
                    emit_body=emit_body,
                    lines=self.lines,
                    store_handle=store_handle,
                    load_handle=load_handle,
                )
            except (TypeError, ValueError) as exc:
                self.errors.append(str(exc))
            finally:
                self._sync_pc_from_lines()
                self._release_loop_slot(scope_key, handle_slot)

        else:
            self.errors.append(f"Nog niet ondersteund in emitV2 (subset test3): {type(stmt).__name__}")

    def _emit_atom_jump_if_false(self, atom: CondAtom, target_lbl: str) -> None:
        if atom.op == "ZERO":
            self._emit_expr_to_reg(atom.left, "A")
            self._emit("TSTZ A")
            self._emit(f"JMPT {target_lbl}")
            return

        self._emit_expr_to_reg(atom.left, "A")
        self._emit_expr_to_reg(atom.right, "B")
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
            self.errors.append(f"Onbekende conditie-operator: {atom.op}")

    def _emit_cond_jump_if_false(self, cond: Cond, target_lbl: str) -> None:
        for atom in cond.atoms:
            self._emit_atom_jump_if_false(atom, target_lbl)

    def _emit_expr_to_reg(self, expr: Any, dst: str) -> None:
        if isinstance(expr, int):
            self._emit(f"LDI {dst}, {expr}")

        elif isinstance(expr, str):
            slot = self.layout.cpu0_slots.get(expr)
            if slot is not None and slot.kind == "block" and slot.storage == "SHARED":
                addr = self._shared_addr(expr)
                if addr is not None:
                    self._emit(f"LDI {dst}, {addr}  ; BLOCK addr {expr}")
                return
            p_off = self._private_scalar_offset(expr)
            if p_off is not None:
                self._emit_frame_load(p_off, dst, expr)
            else:
                addr = self._slot_addr(expr)
                if addr is not None:
                    self._emit(f"LDM {dst}, {addr}  ; {expr}")

        elif isinstance(expr, NewExpr):
            if self._heap_emitter is None:
                self.errors.append("NEW gebruikt vóór HEAP(...)")
                return
            sl = self.layout.structs.get(expr.struct_name)
            if sl is None:
                self.errors.append(f"Onbekende STRUCT in NEW: {expr.struct_name}")
                return
            self._emit(f"LDI C, {sl.size}")
            self._heap_emitter.emit_alloc(size_reg="C", out_reg="A", lines=self.lines)
            self._sync_pc_from_lines()
            sdef = self._struct_defs.get(expr.struct_name)
            if sdef is not None:
                for f in sdef.fields:
                    if isinstance(f.expr, int):
                        foff = sl.field_offsets[f.name]
                        self._emit(f"LDI I, {HEAP_HEADER_SIZE + foff}")
                        self._emit("ADD I, A")
                        self._emit(f"LDI M, {f.expr}")
                        self._emit(f"STX M, 0  ; init {expr.struct_name}.{f.name}")
            if dst != "A":
                self._emit(f"LD {dst}, A")

        elif isinstance(expr, FieldRead):
            info = self._resolve_struct_field(expr.base, expr.field)
            if info is None:
                return
            field_off, _ = info
            ptr_reg = "B" if dst != "B" else "L"
            self._emit_pointer_base_to_reg(expr.base, ptr_reg)
            self._emit(f"LDI I, {HEAP_HEADER_SIZE + field_off}")
            self._emit(f"ADD I, {ptr_reg}")
            self._emit(f"LDX {dst}, 0  ; {expr.base}.{expr.field}")

        elif isinstance(expr, FieldIndexRead):
            info = self._resolve_struct_field(expr.base, expr.field)
            if info is None:
                return
            field_off, ftype = info
            ptr_reg = "B" if dst != "B" else "L"
            idx_reg = "C" if dst != "C" and ptr_reg != "C" else "M"
            self._emit_expr_to_reg(expr.index, idx_reg)
            self._emit_pointer_base_to_reg(expr.base, ptr_reg)
            self._emit(f"LDI I, {HEAP_HEADER_SIZE + field_off}")
            self._emit(f"ADD I, {ptr_reg}")
            self._emit(f"LDX {ptr_reg}, 0")
            # if ftype == "PTR":
            #     self._emit(f"LDI I, {HEAP_HEADER_SIZE}")
            #     self._emit("ADD I, {ptr_reg}".replace("{ptr_reg}", ptr_reg))
            if ftype == "PTR":
                self._emit(f"LDI I, {HEAP_HEADER_SIZE}")
                self._emit(f"ADD I, {ptr_reg}")
            else:
                self._emit(f"LD I, {ptr_reg}")
            self._emit(f"ADD I, {idx_reg}")
            self._emit(f"LDX {dst}, 0  ; {expr.base}.{expr.field}[i]")

        elif isinstance(expr, IndexRead):
            if self._is_pointer_var(expr.base):
                ptr_reg = "B" if dst != "B" else "L"
                idx_reg = "C" if dst != "C" and ptr_reg != "C" else "M"
                self._emit_expr_to_reg(expr.index, idx_reg)
                self._emit_pointer_base_to_reg(expr.base, ptr_reg)
                self._emit(f"LDI I, {HEAP_HEADER_SIZE}")
                self._emit(f"ADD I, {ptr_reg}")
                self._emit(f"ADD I, {idx_reg}")
                self._emit(f"LDX {dst}, 0  ; (*{expr.base})[i]")
                return

            addr = self._ctx_block_addr(expr.base)
            if addr is not None:
                self._emit_expr_to_reg(expr.index, "I")
                self._emit(f"LDX {dst}, {addr}  ; {expr.base}[i]")

        elif isinstance(expr, KeyRead):
            if self._active_ctx is not None:
                self.errors.append("KEY mag alleen in CPU0 gebruikt worden")
                return
            self._emit("IOSYNC")
            self._emit(f"IN {dst}, 6")

        elif isinstance(expr, UnaryOp):
            self._emit_expr_to_reg(expr.operand, dst)
            if expr.op == "-":
                tmp = "K" if dst != "K" else "L"
                self._emit(f"LDI {tmp}, 0")
                self._emit(f"SUB {tmp}, {dst}")
                self._emit(f"LD {dst}, {tmp}")

        elif isinstance(stmt_or_expr := expr, BinOp):
            tmp = "K" if dst != "K" else "L"
            self._emit_expr_to_reg(stmt_or_expr.left, dst)
            self._emit_expr_to_reg(stmt_or_expr.right, tmp)
            op_map = {
                "+": "ADD",
                "-": "SUB",
                "*": "MUL",
                "/": "DIV",
                "%": "MOD",
                "^": "XOR",
            }
            mnemonic = op_map.get(stmt_or_expr.op)
            if mnemonic:
                self._emit(f"{mnemonic} {dst}, {tmp}")
            else:
                self.errors.append(f"Onbekende binaire operator: {stmt_or_expr.op}")

        elif isinstance(expr, ToFp):
            fp = self._get_fp_emitter()
            if fp is None:
                return
            self._emit_expr_to_reg(expr.value, dst)
            fp.emit_to_fp(dst, self.lines)
            self._sync_pc_from_lines()

        elif isinstance(expr, FromFp):
            fp = self._get_fp_emitter()
            if fp is None:
                return
            self._emit_expr_to_reg(expr.value, dst)
            fp.emit_from_fp(dst, self.lines)
            self._sync_pc_from_lines()

        elif isinstance(expr, MulFp):
            fp = self._get_fp_emitter()
            if fp is None:
                return
            scope_key = self._active_ctx or "__cpu0__"
            rhs_slot = self._alloc_loop_slot(scope_key)
            try:
                self._emit_expr_to_reg(expr.right, "M")
                self._emit_frame_store(rhs_slot, "M", "mulFP rhs")
                self._emit_expr_to_reg(expr.left, dst)
                self._emit_frame_load(rhs_slot, "K", "mulFP rhs")
                fp.emit_mul_fp(dst, "K", self.lines)
                self._sync_pc_from_lines()
            finally:
                self._release_loop_slot(scope_key, rhs_slot)

        elif isinstance(expr, DivFp):
            fp = self._get_fp_emitter()
            if fp is None:
                return
            scope_key = self._active_ctx or "__cpu0__"
            rhs_slot = self._alloc_loop_slot(scope_key)
            try:
                self._emit_expr_to_reg(expr.right, "M")
                self._emit_frame_store(rhs_slot, "M", "divFP rhs")
                self._emit_expr_to_reg(expr.left, dst)
                self._emit_frame_load(rhs_slot, "K", "divFP rhs")
                fp.emit_div_fp(dst, "K", self.lines)
                self._sync_pc_from_lines()
            finally:
                self._release_loop_slot(scope_key, rhs_slot)

        elif isinstance(expr, Alloc):
            if self._heap_emitter is None:
                self.errors.append("ALLOC gebruikt vóór HEAP(...)")
                return
            self._emit_expr_to_reg(expr.size, "C")
            self._heap_emitter.emit_alloc(size_reg="C", out_reg="A", lines=self.lines)
            self._sync_pc_from_lines()
            if dst != "A":
                self._emit(f"LD {dst}, A")

        else:
            self.errors.append(f"Onbekende expressie in emitV2: {type(expr).__name__}")


def emit_program(
    program: Program,
    validation: ValidationResult,
    layout_res: LayoutResult,
) -> EmitResult:
    return EmitterV2(program, validation, layout_res).emit()
