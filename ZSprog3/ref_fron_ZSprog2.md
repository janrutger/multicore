# ZSprog2 Context Bundle

## Bestanden
- `assemblerV3.py`
- `codeGenV2/emit.py`
- `codeGenV2/layout.py`
- `codeGenV2/peephole.py`
- `codeGenV2/print_layout.py`
- `codeGenV2/std_fixpoint.py`
- `codeGenV2/std_mem.py`
- `codeGenV2/std_msg.py`
- `compiler.py`
- `grammar.lark`
- `parser.py`
- `run_negative_tests.py`
- `tools/bundle_context.py`
- `transformer.py`
- `validate.py`
- `zsprograms/FP_test.zsp`
- `zsprograms/free_isolate_test.zsp`
- `zsprograms/key_test.zsp`
- `zsprograms/mandelbrotSLOT.zsp`
- `zsprograms/msg_test.zsp`
- `zsprograms/msg_types_test.zsp`
- `zsprograms/test_errors/neg_fout1.zsp`
- `zsprograms/test_errors/neg_fout2.zsp`
- `zsprograms/test_errors/neg_free_block_field.zsp`
- `zsprograms/test_errors/neg_free_static_block.zsp`
- `zsprograms/test_errors/neg_heap_oversize.zsp`
- `zsprograms/test_errors/neg_heap_scalar.zsp`
- `zsprograms/test_errors/neg_heap_zero.zsp`
- `zsprograms/test_errors/neg_key_in_context.zsp`
- `zsprograms/test_errors/neg_plot_in_context.zsp`
- `zsprograms/test_errors/neg_prtc_in_context.zsp`
- `zsprograms/test_errors/neg_write_expr.zsp`
- `zsprograms/test_errors/neg_write_mulfp.zsp`
- `zsprograms/test_version1/test1.zsp`
- `zsprograms/test_version1/test1a.zsp`
- `zsprograms/test_version1/test1b.zsp`
- `zsprograms/test_version1/test1c.zsp`
- `zsprograms/test_version1/test1d.zsp`
- `zsprograms/test_version1/test2.zsp`
- `zsprograms/test_version1/test3.zsp`
- `zsprograms/test_version1/test3a.zsp`
- `zsprograms/test_version1/test3b.zsp`
- `zsprograms/test_version1/test_suiteV1.zsp`

## Recente wijzigingen
### git diff --stat
```text
SternZ32A/graphDisplay.py           |  2 +-
 ZSprog2/zsprograms/mandelbrotMSG.zs | 41 ++++++++++++++++++++++++++++++++++++-
 2 files changed, 41 insertions(+), 2 deletions(-)
```

### git diff
```diff
diff --git a/SternZ32A/graphDisplay.py b/SternZ32A/graphDisplay.py
index 3850ec8..977b9a6 100644
--- a/SternZ32A/graphDisplay.py
+++ b/SternZ32A/graphDisplay.py
@@ -90,4 +90,4 @@ class GraphicalDisplay:
                     
                     # Teken een 1x1 pixel (of groter blok op basis van je pixel-schaal)
-                    self.canvas.create_rectangle(x, y, x+0, y+0, outline=color, fill=color)
+                    self.canvas.create_rectangle(x, y, x+0, y+0, outline="", fill=color)
 
diff --git a/ZSprog2/zsprograms/mandelbrotMSG.zs b/ZSprog2/zsprograms/mandelbrotMSG.zs
index af87fb7..0220366 100644
--- a/ZSprog2/zsprograms/mandelbrotMSG.zs
+++ b/ZSprog2/zsprograms/mandelbrotMSG.zs
@@ -11,5 +11,5 @@ MAP {
     CONST TAG_PIXEL = 201
     CONST TAG_DONE  = 209
-    CONST EXPECTED_DONE = 8
+    CONST EXPECTED_DONE = 36
 
     # cursor_state[0] = volgende regel (0..IMG_H)
@@ -59,4 +59,43 @@ CPU0 {
     mandel_msg_worker(BLOCK:cursor_state)
 
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+    mandel_msg_worker(BLOCK:cursor_state)
+
+
+
+    
+
     REPEAT UNTIL (done_seen == EXPECTED_DONE) {
         READ(TAG_PIXEL, px, py, color) {

```

## `assemblerV3.py`
```py
# assembler.py
# assembler.py
import sys
import os

# Voeg de specifieke map direct toe aan het zoekpad
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../SternZ32A")))

from opcodes import (
    Op, 
    FORMAT_ZERO, 
    FORMAT_ONE_ADDR, 
    FORMAT_ONE_REG, 
    FORMAT_TWO_REG_REG, 
    FORMAT_TWO_REG_VAL
)

# Handige mapping voor de registernummers
REGISTERS = {
    'I': 0, 'R0': 0,
    'A': 1, 'R1': 1,
    'B': 2, 'R2': 2,
    'C': 3, 'R3': 3,
    'K': 4, 'R4': 4,
    'L': 5, 'R5': 5,
    'M': 6, 'R6': 6,
    'X': 7, 'R7': 7,
    'Y': 8, 'R8': 8,
    'Z': 9, 'R9': 9,
}

def assemble(source_code: str) -> list:
    """Vertaalt STERN assembly tekst naar een lijst met machinecode integers."""
    lines = []
    
    # --- STAP 1: Schoonmaken van de code ---
    for line in source_code.splitlines():
        # Verwijder comments en spaties aan de randen
        line = line.split(';')[0].strip()
        if not line:
            continue
        lines.append(line)

    # --- STAP 2: PASS 1 - Labels verzamelen ---
    labels = {}
    instruction_lines = []
    current_address = 0

    for line in lines:
        if line.endswith(':'):
            # FIX: Altijd naar UPPERCASE om case-sensitivity fouten te voorkomen!
            label_name = line[:-1].strip().upper()
            labels[label_name] = current_address
        else:
            # Dit is een daadwerkelijke instructie
            instruction_lines.append(line)
            current_address += 1

    

    # --- STAP 3: PASS 2 - Vertalen naar STERN Machinecode ---
    machine_code = []

    for current_address, line in enumerate(instruction_lines):
        # Haal komma's weg en splits op whitespaces
        parts = line.replace(',', ' ').split()
        mnemonic = parts[0].upper()
        
        if not hasattr(Op, mnemonic):
            raise SyntaxError(f"Onbekende instructie '{mnemonic}' op adres {current_address}")
        
        op_enum_val = getattr(Op, mnemonic)
        opcode = int(op_enum_val)

        # === FORMAT: ZERO (Bijv. HALT, NOP, CLOSE, IOSYNC) ===
        if op_enum_val in FORMAT_ZERO:
            if len(parts) != 1:
                raise SyntaxError(f"Instructie '{mnemonic}' verwacht GEEN argumenten op adres {current_address} (gekregen: {len(parts)-1})")
            machine_code.append(opcode)
            continue

        # === FORMAT: ONE_ADDR (Bijv. JMP, JMPF, SUCCES, FAIL) ===
        if op_enum_val in FORMAT_ONE_ADDR:
            if len(parts) != 2:
                raise SyntaxError(f"Instructie '{mnemonic}' verwacht exact 1 adres/label op adres {current_address} (gekregen: {len(parts)-1})")
            target = parts[1].upper()
            
            addr = labels[target] if target in labels else int(target)
            val = addr * 100 + opcode
            machine_code.append(val)
            continue

        # === FORMAT: ONE_REG (Bijv: INC K of DEC A of RETURN A) ===
        if op_enum_val in FORMAT_ONE_REG:
            if len(parts) != 2:
                raise SyntaxError(f"Instructie '{mnemonic}' verwacht exact 1 register op adres {current_address} (gekregen: {len(parts)-1})")
            reg1_str = parts[1].upper()
            if reg1_str not in REGISTERS:
                raise SyntaxError(f"Onbekend register '{reg1_str}' op adres {current_address}")
            reg1 = REGISTERS[reg1_str]
            
            val = reg1 * 100 + opcode
            machine_code.append(val)
            continue

        # === FORMAT: TWO_REG_REG en TWO_REG_VAL (LDI, ADD, STO, CONTEXT, etc.) ===
        if op_enum_val in FORMAT_TWO_REG_REG or op_enum_val in FORMAT_TWO_REG_VAL:
            if len(parts) != 3:
                raise SyntaxError(f"Instructie '{mnemonic}' verwacht exact 2 argumenten op adres {current_address} (gekregen: {len(parts)-1})")
            
            reg1_str = parts[1].upper()
            if reg1_str not in REGISTERS:
                raise SyntaxError(f"Onbekend register '{reg1_str}' op adres {current_address}")
            reg1 = REGISTERS[reg1_str]

            arg2_str = parts[2].upper()
            
            # Is het tweede argument een register? (Bijv. ADD A B)
            if arg2_str in REGISTERS:
                # Extra check: Als het formaat uitsluitend een DIRECTE WAARDE vereist, kun je hier optioneel nog strenger valideren
                reg2 = REGISTERS[arg2_str]
                val = (reg2 * 10 + reg1) * 100 + opcode
            else:
                # Het is een waarde, IO-poort of label (Bijv. LDI A 42, CONTEXT A THREAD_START)
                try:
                    arg2 = labels[arg2_str] if arg2_str in labels else int(arg2_str)
                except ValueError:
                    raise SyntaxError(f"Ongeldig tweede argument '{arg2_str}' (geen register, label of integer) op adres {current_address}")
                val = (arg2 * 10 + reg1) * 100 + opcode

            machine_code.append(val)
            continue

        raise SyntaxError(f"Instructie '{mnemonic}' is niet gekoppeld aan een bekend formaat op adres {current_address}")

    return machine_code
```

## `codeGenV2/emit.py`
```py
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
```

## `codeGenV2/layout.py`
```py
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
```

## `codeGenV2/peephole.py`
```py
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Callable

BARRIER_OPCODES = {
    "LOCK",
    "UNLOCK",
    "LOCKP",
    "UNLOCKP",
    "IOSYNC",
    "ALLSYNC",
    "SYNC",
    "RCONTEXT",
    "CONTEXT",
    "SUCCES",
    "FAIL",
    "HALT",
    "AUTOCLOSE",
    "MSG_START",
    "MSG_WRITE",
    "MSG_DONE",
    "MSG_PROBE",
    "MSG_OPEN",
    "MSG_READ",
    "MSG_CLOSE",
}

WRITE_OPCODES = {
    "LDI",
    "LD",
    "ADD",
    "SUB",
    "MUL",
    "DIV",
    "MOD",
    "ADDI",
    "MULI",
    "DIVI",
    "INC",
    "DEC",
    "IN",
    "LDX",
    "MSG_READ",
}

_LABEL_ONLY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*:\s*$")


@dataclass(frozen=True)
class Instr:
    op: str
    args: tuple[str, ...]
    comment: str
    indent: str
    raw: str


@dataclass
class PeepholeStats:
    passes: int = 0
    removed_noop_moves: int = 0
    folded_frame_base_to_ld: int = 0
    removed_redundant_frame_base: int = 0
    removed_redundant_zero: int = 0
    folded_add_k_to_addi: int = 0

    @property
    def total_removed(self) -> int:
        return (
            self.removed_noop_moves
            + self.folded_frame_base_to_ld
            + self.removed_redundant_frame_base
            + self.removed_redundant_zero
            + self.folded_add_k_to_addi
        )


PeepholeRule = Callable[[list[str], int, PeepholeStats], tuple[list[str], int, bool] | None]


def split_code_and_comment(line: str) -> tuple[str, str]:
    if ";" not in line:
        return line.strip(), ""
    code, comment = line.split(";", 1)
    return code.strip(), comment.strip()


def parse_instr(line: str) -> Instr | None:
    stripped = line.strip()
    if not stripped or stripped.startswith("#") or stripped.startswith(";"):
        return None
    if stripped.endswith(":"):
        return None

    code, comment = split_code_and_comment(stripped)
    if not code:
        return None

    # Laat regels met een inline label voorlopig met rust
    if ":" in code:
        return None

    parts = [p for p in re.split(r"[\s,]+", code) if p]
    if not parts:
        return None

    indent = line[: len(line) - len(line.lstrip(" \t"))] or "    "
    op = parts[0].upper()
    args = tuple(p.upper() for p in parts[1:])
    return Instr(op=op, args=args, comment=comment, indent=indent, raw=line)


def is_barrier(line: str) -> bool:
    stripped = line.strip()
    if not stripped or stripped.startswith("#") or stripped.startswith(";"):
        return True
    if stripped.endswith(":") or _LABEL_ONLY_RE.match(stripped):
        return True
    if stripped.startswith("@") or stripped.upper().startswith("LABEL "):
        return True

    instr = parse_instr(line)
    if instr is None:
        return True
    if instr.op in BARRIER_OPCODES or instr.op.startswith("JMP"):
        return True
    return False


def _written_regs(instr: Instr) -> set[str]:
    if not instr.args:
        return set()
    if instr.op in WRITE_OPCODES:
        return {instr.args[0]}
    return set()


def _reg_is_live_later_in_block(lines: list[str], start_idx: int, reg: str) -> bool:
    """Geeft True als `reg` binnen het huidige blok wordt gelezen vóór een write naar `reg`."""
    reg = reg.upper()
    for j in range(start_idx, len(lines)):
        if is_barrier(lines[j]):
            return False
        instr = parse_instr(lines[j])
        if instr is None:
            return True
        op = instr.op
        args = instr.args

        # Reads van `reg`
        if op == "OUT" and args and args[0] == reg:
            return True
        if op in {"ADD", "SUB", "MUL", "DIV", "MOD", "TSTE", "TSTG"} and reg in args[1:]:
            return True
        if op == "LD" and len(args) == 2 and args[1] == reg:
            return True
        if op in {"STX", "RCONTEXT", "CONTEXT", "MSG_WRITE"} and reg in args:
            return True

        # Writes naar `reg` doden een eerdere waarde
        if op in WRITE_OPCODES and args and args[0] == reg:
            return False
        if op in {"INC", "DEC"} and args and args[0] == reg:
            return False

    return False


def _rule_noop_move(
    lines: list[str],
    idx: int,
    stats: PeepholeStats,
) -> tuple[list[str], int, bool] | None:
    """Stap 1: verwijder triviale `LD r, r` zonder commentaar."""
    instr = parse_instr(lines[idx])
    if instr is None:
        return None
    if instr.op == "LD" and len(instr.args) == 2 and instr.args[0] == instr.args[1] and not instr.comment:
        stats.removed_noop_moves += 1
        return [], idx + 1, True
    return None


def _rule_fold_frame_base(
    lines: list[str],
    idx: int,
    stats: PeepholeStats,
) -> tuple[list[str], int, bool] | None:
    """Stap 2: vouw `LDI I, 0` + `ADD I, X` om naar `LD I, X`."""
    if idx + 1 >= len(lines):
        return None
    if is_barrier(lines[idx + 1]):
        return None

    i1 = parse_instr(lines[idx])
    i2 = parse_instr(lines[idx + 1])
    if i1 is None or i2 is None:
        return None

    if (
        i1.op == "LDI"
        and i1.args == ("I", "0")
        and i2.op == "ADD"
        and i2.args == ("I", "X")
    ):
        note = i1.comment or i2.comment
        suffix = f" ; {note}" if note else ""
        stats.folded_frame_base_to_ld += 1
        return [f"{i1.indent}LD I, X{suffix}"], idx + 2, True
    return None


def _rule_fold_add_k_to_addi(
    lines: list[str],
    idx: int,
    stats: PeepholeStats,
) -> tuple[list[str], int, bool] | None:
    """Stap 5: vouw `LDI K, c` + `ADD A, K` om naar `ADDI A, c` als `K` daarna niet live is."""
    if idx + 1 >= len(lines):
        return None
    if is_barrier(lines[idx + 1]):
        return None

    i1 = parse_instr(lines[idx])
    i2 = parse_instr(lines[idx + 1])
    if i1 is None or i2 is None:
        return None

    if (
        i1.op == "LDI"
        and len(i1.args) == 2
        and i1.args[0] == "K"
        and i2.op == "ADD"
        and i2.args == ("A", "K")
    ):
        imm = i1.args[1]
        if not imm.lstrip("-").isdigit():
            return None
        if _reg_is_live_later_in_block(lines, idx + 2, "K"):
            return None

        note = i1.comment or i2.comment
        suffix = f" ; {note}" if note else ""
        stats.folded_add_k_to_addi += 1
        return [f"{i1.indent}ADDI A, {imm}{suffix}"], idx + 2, True
    return None


RULES: tuple[PeepholeRule, ...] = (
    _rule_noop_move,
    _rule_fold_frame_base,
    _rule_fold_add_k_to_addi,
)


def _run_single_pass(lines: list[str], stats: PeepholeStats) -> tuple[list[str], bool]:
    out: list[str] = []
    changed = False
    frame_base_valid = False
    zero_regs: set[str] = set()
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        if is_barrier(line):
            frame_base_valid = False
            zero_regs.clear()
            out.append(line)
            i += 1
            continue

        matched = False
        for rule in RULES:
            result = rule(lines, i, stats)
            if result is not None:
                replacement, next_idx, rule_changed = result
                # Als stap 2 net `LD I, X` heeft gemaakt, direct meenemen in frame_base_valid
                if len(replacement) == 1:
                    rep_instr = parse_instr(replacement[0])
                    if rep_instr is not None and rep_instr.op == "LD" and rep_instr.args == ("I", "X"):
                        zero_regs.discard("I")
                        if frame_base_valid and not rep_instr.comment:
                            stats.removed_redundant_frame_base += 1
                            changed = True
                            i = next_idx
                            matched = True
                            break
                        frame_base_valid = True
                    elif rep_instr is not None and rep_instr.op == "ADDI" and rep_instr.args and rep_instr.args[0] == "A":
                        zero_regs.discard("A")
                        zero_regs.discard("K")
                out.extend(replacement)
                i = next_idx
                changed = changed or rule_changed
                matched = True
                break

        if matched:
            continue

        instr = parse_instr(line)
        if instr is not None:
            # Stap 4: blok-lokale zero-tracking op `LDI r, 0`
            if instr.op == "LDI" and len(instr.args) == 2 and instr.args[1] == "0":
                reg = instr.args[0]
                if reg in zero_regs and not instr.comment:
                    stats.removed_redundant_zero += 1
                    changed = True
                    i += 1
                    continue
                zero_regs.add(reg)
                if reg == "I":
                    frame_base_valid = False
                out.append(line)
                i += 1
                continue

            # Eerst registers die door deze instructie worden geschreven uit zero_regs halen
            written = _written_regs(instr)
            if written:
                zero_regs.difference_update(written)

            # Stap 3: blok-lokale deduplicatie van `LD I, X`
            if instr.op == "LD" and instr.args == ("I", "X"):
                if frame_base_valid and not instr.comment:
                    stats.removed_redundant_frame_base += 1
                    changed = True
                    i += 1
                    continue
                frame_base_valid = True
            elif instr.op == "ADD" and instr.args == ("I", "X"):
                frame_base_valid = True
            elif "I" in written or "X" in written:
                frame_base_valid = False

        out.append(line)
        i += 1

    return out, changed


def optimize_lines(lines: list[str], max_passes: int = 3) -> tuple[list[str], PeepholeStats]:
    """
    Minimale, barrière-bewuste peephole-optimizer op symbolische ASM-regels.
    Draait vóór label-resolutie.
    """
    stats = PeepholeStats()
    current = list(lines)

    for pass_idx in range(max_passes):
        stats.passes = pass_idx + 1
        current, changed = _run_single_pass(current, stats)
        if not changed:
            break

    return current, stats
```

## `codeGenV2/print_layout.py`
```py
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "codeGenV2"))

from parser import parse_file
from validate import validate_program
import layout


def print_layout(name: str, lay: layout.LayoutResult) -> None:
    status = "OK" if lay.ok else "FOUT"
    print(f"\n=== {name} [{status}] ===")
    print(f"POOL: {lay.pool_size} | SCALE: {lay.scale}")

    if lay.errors:
        print("Fouten:", "; ".join(lay.errors))
    if lay.warnings:
        print("Waarschuwingen:", "; ".join(lay.warnings))

    if lay.segments:
        print("\nSegmenten:")
        print(f"  {'SECTIE':<10} {'BASE':>6} {'SIZE':>6} {'END':>6}")
        for seg in lay.segments.values():
            print(f"  {seg.section:<10} {seg.base:>6} {seg.size:>6} {seg.end:>6}")

    if lay.structs:
        print("\nStructs:")
        for st in lay.structs.values():
            velden = ", ".join(f"{k}+{v}" for k, v in st.field_offsets.items())
            print(f"  {st.name} (size={st.size}): {velden}")

    if lay.cpu0_slots:
        shared = lay.segments.get("SHARED")
        shared_base = shared.base if shared is not None else None
        priv_slots = [s for s in lay.cpu0_slots.values() if getattr(s, "storage", "SHARED") == "PRIVATE_FRAME"]
        shared_slots = [s for s in lay.cpu0_slots.values() if getattr(s, "storage", "SHARED") != "PRIVATE_FRAME"]

        if priv_slots:
            print("\nCPU0 PRIVATE frame (basis X):")
            print(f"  {'NAAM':<12} {'KIND':<8} {'FRAME_OFF':<11} {'SIZE':>4} {'HEAP':>6} {'STRUCT'}")
            for slot in priv_slots:
                rel = f"+{slot.offset}"
                heap = "-" if slot.heap_size is None else str(slot.heap_size)
                st = slot.struct_type or "-"
                print(f"  {slot.name:<12} {slot.kind:<8} {rel:<11} {slot.size:>4} {heap:>6} {st}")

        if shared_slots:
            print("\nCPU0 SHARED slots:")
            print(f"  {'NAAM':<12} {'KIND':<8} {'REL':<11} {'ADDR':<13} {'HEAP':>6} {'STRUCT'}")
            for slot in shared_slots:
                rel = f"{slot.offset}..{slot.offset + slot.size}"
                if shared_base is not None:
                    a0 = shared_base + slot.offset
                    addr = f"{a0}..{a0 + slot.size}"
                else:
                    addr = "-"
                heap = "-" if slot.heap_size is None else str(slot.heap_size)
                st = slot.struct_type or "-"
                print(f"  {slot.name:<12} {slot.kind:<8} {rel:<11} {addr:<13} {heap:>6} {st}")
            
    if lay.context_slots:
        print("\nContext locals:")
        for ctx_name, slots in lay.context_slots.items():
            items = ", ".join(f"{s.name}@{s.offset}({s.size})" for s in slots.values())
            print(f"  {ctx_name}: {items or '(geen)'}")

    if lay.contracts:
        print("\nContracten:")
        for ctx_name, c in lay.contracts.items():
            velden = ", ".join(sorted(c.fields_used)) or "-"
            idx = ", ".join(sorted(c.indexed_fields_used)) or "-"
            print(f"  {ctx_name}: {c.tag} (struct={c.struct_name or '-'}, velden={velden}, idx={idx})")


def main() -> None:
    for name in ("test1.zsp", "test2.zsp", "test3.zsp"):
        path = ROOT / "zsprograms" / name
        prog = parse_file(str(path))
        val = validate_program(prog)
        lay = layout.build_layout(prog, val)
        print_layout(name, lay)


if __name__ == "__main__":
    main()
```

## `codeGenV2/std_fixpoint.py`
```py
# std_fixedpoint.py
from __future__ import annotations


class StdFixedPointEmitter:
    """
    Zelfstandige fixed-point emitter voor ZSprog / STERN-Z32.
    Gebruikt een centrale schaalfactor (bijv. 100 of 1000) en half = scale // 2
    voor round-to-nearest afronding op basis van MUL, DIV, ADDI en MULI.
    """

    DEFAULT_SCALE = 1000

    def __init__(self, scale: int = DEFAULT_SCALE) -> None:
        if not isinstance(scale, int) or isinstance(scale, bool) or scale < 1:
            raise ValueError(f"Ongeldige fixed-point SCALE '{scale}' (moet een positief geheel getal zijn)")
        self.scale = scale
        self.half = scale // 2

    def emit_to_fp(
        self,
        val_reg: str,
        lines: list[str],
    ) -> None:
        """
        Zet een geheeltallige waarde in `val_reg` om naar fixed-point:
        `val_reg = val_reg * scale`.
        """
        if self.scale != 1:
            lines.append(f"MULI {val_reg} {self.scale}")

    def emit_from_fp(
        self,
        val_reg: str,
        lines: list[str],
    ) -> None:
        """
        Zet een fixed-point waarde in `val_reg` terug naar een integer met afronding:
        `val_reg = (val_reg + half) / scale`.
        """
        if self.half != 0:
            lines.append(f"ADDI {val_reg} {self.half}")
        if self.scale != 1:
            lines.append(f"DIVI {val_reg} {self.scale}")

    def emit_mul_fp(
        self,
        lhs_reg: str,
        rhs_reg: str,
        lines: list[str],
    ) -> None:
        """
        Vermenigvuldigt twee fixed-point waarden (`lhs_reg` * `rhs_reg`) en schaalt terug:
        `lhs_reg = (lhs_reg * rhs_reg + half) / scale`.
        """
        lines.append(f"MUL {lhs_reg} {rhs_reg}")
        if self.half != 0:
            lines.append(f"ADDI {lhs_reg} {self.half}")
        if self.scale != 1:
            lines.append(f"DIVI {lhs_reg} {self.scale}")

    def emit_div_fp(
        self,
        lhs_reg: str,
        rhs_reg: str,
        lines: list[str],
    ) -> None:
        """
        Deelt twee fixed-point waarden (`lhs_reg` / `rhs_reg`) op fixed-point schaal:
        `lhs_reg = (lhs_reg * scale + half) / rhs_reg`.
        """
        if self.scale != 1:
            lines.append(f"MULI {lhs_reg} {self.scale}")
        if self.half != 0:
            lines.append(f"ADDI {lhs_reg} {self.half}")
        lines.append(f"DIV {lhs_reg} {rhs_reg}")
```

## `codeGenV2/std_mem.py`
```py
# std_mem.py

class PrivateSlotEmitter:
    """Genereert inline STERN-assembly voor PRIVATE slot-beheer (3 slots, 4-woorden header)."""

    HEADER_SIZE = 4
    MAX_SLOTS = 3

    def __init__(self, priv_start: int, pool_size: int) -> None:
        if pool_size < 1:
            raise ValueError("pool_size moet minimaal 1 zijn")
        self.priv_start = priv_start
        self.pool_size = pool_size
        self.slots_base_start = priv_start + self.HEADER_SIZE
        self._label_seq = 0

    def _next_id(self) -> int:
        val = self._label_seq
        self._label_seq += 1
        return val

    def emit_slot_claim(
        self,
        out_base_reg: str = "A",
        out_slot_reg: str = "B",
        lines: list[str] | None = None,
    ) -> list[str]:
        """
        Zoekt het eerste vrije slot (0..2), markeert het als bezet (1) en schrijft:
        - `out_base_reg`: startadres van het slot (`priv_start + 4 + slot_nr * pool_size`), of 0 als vol
        - `out_slot_reg`: toegewezen `slot_nr` (0..2), of 0 bij vol
        Gebruikt tijdelijk: I, A, B, C.
        """
        if out_base_reg == out_slot_reg:
            raise ValueError("out_base_reg en out_slot_reg moeten verschillende registers zijn")
        if lines is None:
            lines = []

        uid = self._next_id()
        lock_addr = self.priv_start
        status_base = self.priv_start + 1

        lines.extend([
            f"; --- slot_claim (id={uid}, priv_start={self.priv_start}, pool={self.pool_size}) ---",
            "LDI C 0",
            f"_slot_claim_lock_{uid}:",
            f"LOCK {lock_addr}",
            f"FAIL _slot_claim_lock_{uid}",
            f"_slot_claim_loop_{uid}:",
            f"LDI I {status_base}",
            "ADD I C",
            "LDX A 0",
            "TSTZ A",
            f"JMPT _slot_claim_found_{uid}",
            "INC C",
            f"LDI A {self.MAX_SLOTS}",
            "TSTE C A",
            f"JMPT _slot_claim_full_{uid}",
            f"JMP _slot_claim_loop_{uid}",
            f"_slot_claim_found_{uid}:",
            f"LDI I {status_base}",
            "ADD I C",
            "LDI A 1",
            "STX A 0",
            # Bereken basisadres in A: slots_base_start + C * pool_size
            f"LDI A {self.slots_base_start}",
            "LDI B 0",
            f"_slot_claim_mul_{uid}:",
            "TSTE B C",
            f"JMPT _slot_claim_done_{uid}",
            f"LDI I {self.pool_size}",
            "ADD A I",
            "INC B",
            f"JMP _slot_claim_mul_{uid}",
            f"_slot_claim_done_{uid}:",
            f"UNLOCK {lock_addr}",
        ])

        if out_base_reg == "C" and out_slot_reg == "A":
            lines.append("LD B A")
            lines.append("LD A C")
            lines.append("LD C B")
        elif out_slot_reg == "A":
            if out_base_reg != "A":
                lines.append(f"LD {out_base_reg} A")
            lines.append("LD A C")
        else:
            if out_slot_reg != "C":
                lines.append(f"LD {out_slot_reg} C")
            if out_base_reg != "A":
                lines.append(f"LD {out_base_reg} A")

        lines.extend([
            f"JMP _slot_claim_exit_{uid}",
            f"_slot_claim_full_{uid}:",
            f"UNLOCK {lock_addr}",
            f"LDI {out_base_reg} 0",
            f"LDI {out_slot_reg} 0",
            f"_slot_claim_exit_{uid}:",
        ])
        return lines

    def emit_slot_release(
        self,
        slot_reg: str = "B",
        lines: list[str] | None = None,
    ) -> list[str]:
        """
        Geeft slot `slot_reg` (0..2) weer vrij (zet statuswoord op `priv_start + 1 + slot_nr` op 0).
        Gebruikt tijdelijk: I, A.
        """
        if lines is None:
            lines = []

        uid = self._next_id()
        lock_addr = self.priv_start
        status_base = self.priv_start + 1

        lines.extend([
            f"; --- slot_release (id={uid}, priv_start={self.priv_start}) ---",
            f"_slot_release_lock_{uid}:",
            f"LOCK {lock_addr}",
            f"FAIL _slot_release_lock_{uid}",
            f"LDI I {status_base}",
            f"ADD I {slot_reg}",
            "LDI A 0",
            "STX A 0",
            f"UNLOCK {lock_addr}",
        ])
        return lines


class StdMemEmitter:
    """Genereert inline STERN-assembly voor de std_mem heap-library in SHARED RAM."""

    def __init__(self, heap_base: int, heap_size: int) -> None:
        if heap_size < 8:
            raise ValueError(f"Heap te klein ({heap_size} woorden); minimaal 8 nodig")
        self.heap_base = heap_base
        self.heap_size = heap_size
        self._label_seq = 0

    def _next_id(self) -> int:
        val = self._label_seq
        self._label_seq += 1
        return val

    def emit_init(self, lines: list[str]) -> None:
        """Initialiseert de heap-header aan het begin van CPU0."""
        usable_size = self.heap_size - 3
        bumper_start = self.heap_base + 3

        lines.extend([
            f"; --- std_mem: heap_init (base={self.heap_base}, size={self.heap_size}) ---",
            f"LDI I {self.heap_base}",
            "LDI A 0",
            "STX A 0",
            f"LDI A {usable_size}",
            "STX A 1",
            f"LDI A {bumper_start}",
            "STX A 2",
        ])

    def emit_alloc(self, size_reg: str, out_reg: str, lines: list[str]) -> None:
        """
        Alloceert `size_reg` woorden op de SHARED heap.
        Zet het startadres van het object in `out_reg` (of 0 bij out-of-memory).
        Gebruikt registers: I, A, B, C (waarbij `size_reg` en `out_reg` behouden/gevuld worden).
        """
        uid = self._next_id()
        base = self.heap_base
        heap_end = base + self.heap_size

        lines.extend([
            f"; --- std_mem: ALLOC (id={uid}) ---",
            f"LD C {size_reg}",
            f"_alloc_lock_{uid}:",
            f"LOCK {base}",
            f"FAIL _alloc_lock_{uid}",
            f"LDI B {base + 3}",
            f"_alloc_scan_{uid}:",
            f"LDI I {base}",
            "LDX A 2",
            f"TSTE B A",
            f"JMPT _alloc_bump_{uid}",
            f"TSTG B A",
            f"JMPT _alloc_bump_{uid}",
            "LD I B",
            "LDX A 1",
            "TSTZ A",
            f"JMPT _alloc_check_{uid}",
            f"JMP _alloc_next_{uid}",
            f"_alloc_check_{uid}:",
            "LD I B",
            "LDX A 2",
            "TSTG C A",
            f"JMPT _alloc_next_{uid}",
            "LDI A 1",
            "STX A 1",
            "LD A B",
            f"JMP _alloc_ok_{uid}",
            f"_alloc_next_{uid}:",
            "LD I B",
            "LDX A 2",
            "ADDI A 3",
            "ADD B A",
            f"JMP _alloc_scan_{uid}",
            f"_alloc_bump_{uid}:",
            "LD A B",
            "ADD B C",
            "ADDI B 3",
            f"LDI I {heap_end}",
            "TSTG B I",
            f"JMPT _alloc_fail_{uid}",
            f"LDI I {base}",
            "STX B 2",
            "LD I A",
            "LDI B 0",
            "STX B 0",
            "LDI B 1",
            "STX B 1",
            "STX C 2",
            f"_alloc_ok_{uid}:",
            f"UNLOCK {base}",
            f"LD {out_reg} A",
            f"JMP _alloc_done_{uid}",
            f"_alloc_fail_{uid}:",
            f"UNLOCK {base}",
            f"LDI {out_reg} 0",
            f"_alloc_done_{uid}:",
        ])

    def emit_free(self, ptr_reg: str, lines: list[str]) -> None:
        """Geeft een eerder gealloceerd blok in `ptr_reg` vrij (Status = 0)."""
        uid = self._next_id()
        base = self.heap_base

        lines.extend([
            f"; --- std_mem: FREE (id={uid}) ---",
            f"_free_base_{uid}:",
            f"LOCK {base}",
            f"FAIL _free_base_{uid}",
            f"_free_obj_{uid}:",
            f"LOCKP {ptr_reg}",
            f"FAIL _free_obj_{uid}",
            f"LD I {ptr_reg}",
            "LDI A 0",
            "STX A 1",
            f"UNLOCKP {ptr_reg}",
            f"UNLOCK {base}",
        ])
```

## `codeGenV2/std_msg.py`
```py
from __future__ import annotations

from typing import Callable

MAX_MSG_PAYLOAD = 4
MSG_BARRIER_OPCODES = {
    "MSG_START",
    "MSG_WRITE",
    "MSG_DONE",
    "MSG_PROBE",
    "MSG_OPEN",
    "MSG_READ",
    "MSG_CLOSE",
}

# # --- CIU MAILBOX API (FORMAT: TWO_REG_REG) ---
#     MSG_START = 83  # msg_start Rx, Ry (Rx = TAG, Ry = SIZE -> TxSlotID)
#     MSG_WRITE = 84  # msg_write Ry, Rx (Ry = TxSlotID, Rx = Value)
#     MSG_READ  = 88  # msg_read Ry, Rx  (Ry = RxSlotID, Rx <- Data)
# # --- CIU MAILBOX API (FORMAT: ONE_REG) ---
#     MSG_DONE  = 85  # msg_done Ry      (Ry = TxSlotID)
#     MSG_OPEN  = 86  # msg_open Rx      (Rx <- RxSlotID)
#     MSG_PROBE = 87  # msg_probe Rx     (Rx <- TAG)
#     MSG_CLOSE = 89  # msg_close Ry     (Ry = RxSlotID)

ExprEmitter = Callable[[str, set[str], list[str]], None]
TargetStore = Callable[[str, set[str], list[str]], None]
FrameSlotOp = Callable[[list[str]], None]
BodyEmitter = Callable[[set[str], list[str]], None]


class StdMsgEmitter:
    """Genereert frame-veilige STERN-assembly voor upstream CIU-mailbox WRITE en READ."""

    def __init__(self, slot_base_reg: str = "X", handle_reg: str = "I") -> None:
        self.slot_base_reg = slot_base_reg
        self.handle_reg = handle_reg
        self._label_seq = 0

    def _next_id(self) -> int:
        val = self._label_seq
        self._label_seq += 1
        return val

    def emit_write(
        self,
        msg_type: int,
        expr_emitters: list[ExprEmitter],
        lines: list[str],
        store_handle: FrameSlotOp,
        load_handle: FrameSlotOp,
    ) -> None:
        if not isinstance(msg_type, int) or isinstance(msg_type, bool):
            raise TypeError("msg_type bij WRITE moet een constante integer zijn")
        if len(expr_emitters) > MAX_MSG_PAYLOAD:
            raise ValueError(
                f"WRITE ondersteunt maximaal {MAX_MSG_PAYLOAD} waarden "
                f"(gekregen: {len(expr_emitters)})"
            )

        uid = self._next_id()
        n_vals = len(expr_emitters)
        protected = {self.slot_base_reg, self.handle_reg, "B"}

        lines.append(f"    ; --- std_msg: WRITE upstream type={msg_type} n={n_vals} (id={uid}) ---")
        lines.append(f"    LDI {self.handle_reg}, {n_vals}")
        lines.append(f"    LDI B, {msg_type}")
        lines.append(f"    MSG_START B, {self.handle_reg}")
        store_handle(lines)

        for idx, emit_expr in enumerate(expr_emitters):
            lines.append(f"    ; payload[{idx}]")
            emit_expr("A", set(protected), lines)
            load_handle(lines)
            lines.append(f"    MSG_WRITE {self.handle_reg}, A")

        load_handle(lines)
        lines.append(f"    MSG_DONE {self.handle_reg}")

    def emit_read(
        self,
        msg_type: int,
        target_stores: list[TargetStore],
        emit_body: BodyEmitter,
        lines: list[str],
        store_handle: FrameSlotOp,
        load_handle: FrameSlotOp,
    ) -> None:
        if not isinstance(msg_type, int) or isinstance(msg_type, bool):
            raise TypeError("msg_type bij READ moet een constante integer zijn")
        if len(target_stores) > MAX_MSG_PAYLOAD:
            raise ValueError(
                f"READ ondersteunt maximaal {MAX_MSG_PAYLOAD} doelen "
                f"(gekregen: {len(target_stores)})"
            )

        uid = self._next_id()
        skip_label = f"_msg_read_skip_{uid}"
        protected = {self.slot_base_reg, self.handle_reg, "B"}

        lines.append(
            f"    ; --- std_msg: READ upstream type={msg_type} n={len(target_stores)} (id={uid}) ---"
        )
        lines.append(f"    LDI B, {msg_type}")
        lines.append("    MSG_PROBE B")
        lines.append(f"    FAIL {skip_label}")

        lines.append(f"    MSG_OPEN {self.handle_reg}")
        store_handle(lines)

        for idx, store_target in enumerate(target_stores):
            lines.append(f"    ; read payload[{idx}]")
            load_handle(lines)
            lines.append(f"    MSG_READ {self.handle_reg}, A")
            store_target("A", protected, lines)

        load_handle(lines)
        lines.append(f"    MSG_CLOSE {self.handle_reg}")

        emit_body({self.slot_base_reg}, lines)
        lines.append(f"{skip_label}:")
```

## `compiler.py`
```py
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "codeGenV2"))

from parser import parse_file
from validate import validate_program
import layout
from print_layout import print_layout
from peephole import optimize_lines

try:
    from emit import emit_program
except ImportError:
    from emmit import emit_program  # fallback als het bestand nog emmit.py heet


def _load_assembler():
    try:
        from assemblerV3 import assemble
        return assemble
    except ImportError:
        sys.path.insert(0, str(ROOT.parent / "SternZ32A"))
        from assemblerV3 import assemble
        return assemble


def resolve_labels(lines: list[str]) -> tuple[list[str], dict[str, int], list[str]]:
    """
    Lost label-definities op naar instructie-indices (exclusief label-regels en lege regels).
    Geeft (instructies_met_commentaar, label_map, fouten).
    """
    label_map: dict[str, int] = {}
    raw_items: list[tuple[str, str]] = []
    errors: list[str] = []

    pc = 0
    for raw in lines:
        stripped = raw.strip()
        if not stripped or stripped.startswith(";"):
            continue
        if stripped.endswith(":"):
            lbl = stripped[:-1].strip()
            if lbl in label_map:
                errors.append(f"Dubbel label: {lbl}")
            label_map[lbl] = pc
            continue

        code_part, comment_part = (stripped.split(";", 1) + [""])[:2]
        code_part = code_part.strip()
        comment = f" ; {comment_part.strip()}" if comment_part.strip() else ""
        raw_items.append((code_part, comment))
        pc += 1

    resolved: list[str] = []
    branch_mnemonics = {
        "JMP", "JMPT", "JMPF", "SUCCES", "FAIL",
        "SYNC", "ALLSYNC", "CONTEXT", "RCONTEXT", "RBOOT", "JOIN",
    }

    for code_part, comment in raw_items:
        parts = code_part.split(None, 1)
        mnemonic = parts[0].upper()
        if mnemonic in branch_mnemonics and len(parts) == 2:
            target = parts[1].strip()
            if mnemonic in {"CONTEXT", "RCONTEXT"} and "," in target:
                reg_part, lbl_part = [p.strip() for p in target.split(",", 1)]
                if lbl_part in label_map:
                    code_part = f"{mnemonic} {reg_part}, {label_map[lbl_part]}"
                elif not lbl_part.lstrip("-").isdigit():
                    errors.append(f"Onbekend label '{lbl_part}' bij {mnemonic}")
            elif target in label_map:
                code_part = f"{mnemonic} {label_map[target]}"
            elif not target.lstrip("-").isdigit():
                errors.append(f"Onbekend label '{target}' bij {mnemonic}")
        resolved.append(f"    {code_part}{comment}")

    return resolved, label_map, errors


def compile_file(
    source_path: Path,
    out_asm: Path | None = None,
    use_peephole: bool = False,
    out_bin: Path | None = None,
    show_layout: bool = False,
    resolve_addr: bool = False,
    assemble_machine: bool = False,
) -> int:
    prog = parse_file(str(source_path))
    val = validate_program(prog)
    if not val.ok:
        print(f"[VALIDATE FOUT] {source_path}")
        for err in val.errors:
            print("  -", err)
        return 1

    lay = layout.build_layout(prog, val)
    if show_layout:
        print_layout(source_path.name, lay)
    if not lay.ok:
        print(f"[LAYOUT FOUT] {source_path}")
        for err in lay.errors:
            print("  -", err)
        return 1

    em = emit_program(prog, val, lay)
    for w in em.warnings:
        print(f"[WAARSCHUWING] {w}")
    if not em.ok:
        print(f"[EMIT FOUT] {source_path}")
        for err in em.errors:
            print("  -", err)
        return 1
    
    asm_lines = em.lines
    if use_peephole:
        asm_lines, peep_stats = optimize_lines(asm_lines)
        noop = getattr(peep_stats, "removed_noop_moves", 0)
        folded = getattr(peep_stats, "folded_frame_base_to_ld", 0)
        dedup_fb = getattr(peep_stats, "removed_redundant_frame_base", 0)
        stx_ldx = getattr(peep_stats, "forwarded_store_to_load", 0)
        zero = getattr(peep_stats, "removed_redundant_zero", 0)
        addi_k = getattr(peep_stats, "folded_add_k_to_addi", 0)
        print(
            f"\n[PEEPHOLE] {peep_stats.total_removed} acties "
            f"(passes={peep_stats.passes}, "
            f"noop={noop}, "
            f"fold_fb={folded}, "
            f"dedup_fb={dedup_fb}, "
            f"stx->ldx={stx_ldx}, "
            f"zero={zero}, "
            f"addi_k={addi_k})"
        )

    final_lines = asm_lines
    if resolve_addr:
        final_lines, label_map, lbl_errors = resolve_labels(asm_lines)
        if lbl_errors:
            print(f"[LABEL FOUT] {source_path}")
            for err in lbl_errors:
                print("  -", err)
            return 1
        

        print(f"\nGevonden labels ({len(label_map)}):")
        items = sorted(label_map.items(), key=lambda kv: kv[1])
        cols = 3
        col_w = max((len(f"{name}@{addr}") for name, addr in items), default=0) + 3
        for i in range(0, len(items), cols):
            row = "".join(f"{name}@{addr}".ljust(col_w) for name, addr in items[i : i + cols])
            print(f"  {row.rstrip()}")

    output_text = "\n".join(final_lines) + "\n"

    machine_code: list[int] | None = None
    if assemble_machine or out_bin is not None:
        assemble = _load_assembler()
        try:
            machine_code = assemble(output_text)
        except SyntaxError as exc:
            print(f"[ASSEMBLE FOUT] {source_path}: {exc}")
            return 1

        if assemble_machine:
            print(
                f"Machinecode ({len(machine_code)} woorden): "
                f"{machine_code[:12]}{' ...' if len(machine_code) > 12 else ''}"
            )

    if out_bin is not None and machine_code is not None:
        instr_count = sum(
            1
            for raw in output_text.splitlines()
            if (s := raw.split(";", 1)[0].strip()) and not s.endswith(":")
        )
        if len(machine_code) != instr_count:
            print(
                f"[WAARSCHUWING] Woordtelling wijkt af: "
                f"{len(machine_code)} words vs {instr_count} ASM-instructies"
            )

        out_bin.parent.mkdir(parents=True, exist_ok=True)
        payload = "\n".join(str(word) for word in machine_code) + ("\n" if machine_code else "")
        out_bin.write_text(payload, encoding="utf-8")
        print(f"Firmware geschreven naar {out_bin} ({len(machine_code)} regels)")

    if out_asm is not None:
        out_asm.parent.mkdir(parents=True, exist_ok=True)
        out_asm.write_text(output_text, encoding="utf-8")
        print(f"Geschreven naar {out_asm} ({len(final_lines)} regels)")
    elif out_bin is None:
        print(f"\n=== ASM: {source_path.name} ===")
        print(output_text)

    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Compileer een .zsp bestand via validate -> layout -> emit")
    ap.add_argument("source", type=Path, help="Pad naar .zsp bestand (bijv. zsprograms/test2.zsp)")
    ap.add_argument("-o", "--out", type=Path, default=None, help="Schrijf assembly naar bestand")
    ap.add_argument("-b", "--bin", type=Path, default=None, help="Schrijf firmware (1 machinewoord per regel)")
    ap.add_argument("--layout", action="store_true", help="Print pretty layout-tabel")
    ap.add_argument("--resolve-labels", action="store_true", help="Vervang spronglabels door numerieke PC-adressen")
    ap.add_argument("--assemble", action="store_true", help="Assembleer output met assemblerV3.assemble()")
    ap.add_argument(
        "--peephole",
        action="store_true",
        help="Voer lokale peephole-optimalisatie uit vóór label-resolutie",
    )

    args = ap.parse_args()
    return compile_file(
        source_path=args.source,
        out_asm=args.out,
        out_bin=args.bin,
        show_layout=args.layout,
        resolve_addr=args.resolve_labels,
        assemble_machine=args.assemble,
        use_peephole=args.peephole,
    )


if __name__ == "__main__":
    raise SystemExit(main())
```

## `grammar.lark`
```ebnf
?start: program

program: map_block cpu0_block context_block*

// --- MAP ---
map_block: "MAP" "{" map_item* "}"
map_item: pool_stmt
        | scale_stmt
        | const_stmt
        | memory_block

pool_stmt: "POOL" INT
scale_stmt: "SCALE" INT
const_stmt: "CONST" IDENT "=" const_expr
memory_block: "MEMORY" "{" mem_entry+ "}"
mem_entry: MEM_SEG INT

MEM_SEG: "PROGRAM" | "SHARED" | "PRIVATE"

?const_expr: const_expr "+" const_term   -> add
           | const_expr "-" const_term   -> sub
           | const_term
?const_term: const_term "*" const_factor -> mul
           | const_term "/" const_factor -> div
           | const_term "%" const_factor -> mod
           | const_factor
?const_factor: INT
              | "-" const_factor         -> neg
              | IDENT
              | "(" const_expr ")"

// --- BLOCKS & DECLARATIONS ---
cpu0_block: "CPU0" "{" declare_block? stmt* "}"
context_block: "CONTEXT" IDENT "(" IDENT? ")" "{" declare_block? stmt* "}"

declare_block: "DECLARE" "{" decl_item* "}"
decl_item: struct_def
         | block_decl
         | scalar_decl

struct_def: "STRUCT" IDENT "{" struct_field+ "}"
struct_field: IDENT "(" expr ")" (":" CTX_TAG)

block_decl: IDENT "[" const_expr "]"
scalar_decl: IDENT "(" expr ")"

// --- STATEMENTS ---
?stmt: heap_stmt
     | free_stmt
     | poke_stmt
     | prtc_stmt
     | plot_stmt
     | write_stmt
     | read_stmt
     | sync_stmt
     | atomic_stmt
     | if_stmt
     | repeat_times_stmt
     | repeat_until_stmt
     | match_stmt
     | context_call
     | assign_stmt

msg_tag: INT | IDENT
msg_expr_list: expr ("," expr)*
msg_target_list: lvalue ("," lvalue)*

write_stmt: "WRITE" "(" msg_tag ("," msg_expr_list)? ")"
read_stmt:  "READ" "(" msg_tag ("," msg_target_list)? ")" block_body

heap_stmt: "HEAP" "(" IDENT "," const_expr ")"
free_stmt: "FREE" "(" expr ")"
poke_stmt: "POKE" "(" expr "," expr ")"
prtc_stmt: "PRTC" "(" expr ")"
plot_stmt: "PLOT" "(" expr "," expr "," expr ")"

sync_stmt: "SYNC" block_body?
atomic_stmt: "ATOMIC" IDENT block_body
block_body: "{" stmt* "}"

if_stmt: "IF" "(" cond ")" block_body ("ELSE" block_body)?
repeat_times_stmt: "REPEAT" "TIMES" const_expr block_body
repeat_until_stmt: "REPEAT" "UNTIL" "(" cond ")" block_body

match_stmt: "MATCH" expr "{" match_arm* "}"
match_arm: "DEFAULT" block_body          -> match_default
         | COMP_OP expr block_body       -> match_cond
         | expr block_body               -> match_value

// Monomorfe CONTEXT-aanroep (contract wordt in checkpas gevalideerd)
context_call: IDENT "(" ctx_arg ")"
ctx_arg: CTX_TAG ":" IDENT
CTX_TAG: "VAL" | "BLOCK" | "PTR"

assign_stmt: lvalue "=" expr

?lvalue: IDENT "." IDENT "[" expr "]" -> field_index_lval
       | IDENT "[" expr "]"           -> index_lval
       | IDENT "." IDENT              -> field_lval
       | IDENT                        -> var_lval

// --- CONDITIONS & EXPRESSIONS ---
cond: cond_atom
cond_atom: expr COMP_OP expr
COMP_OP: "==" | ">" | "<"

?expr: expr "+" term   -> add
     | expr "-" term   -> sub
     | term

?term: term "*" factor -> mul
     | term "/" factor -> div
     | term "%" factor -> mod
     | factor

?factor: "NEW" IDENT                              -> new_expr
       | "BLOCK" IDENT                            -> block_ref
       | "ALLOC" "(" expr ")"                     -> alloc_expr
       | "KEY"                                    -> key_expr
       | "toFP" "(" expr ")"                      -> to_fp
       | "fromFP" "(" expr ")"                    -> from_fp
       | "mulFP" "(" expr "," expr ")"            -> mul_fp
       | "divFP" "(" expr "," expr ")"            -> div_fp
       | IDENT "." IDENT "[" expr "]"             -> field_index_read
       | IDENT "[" expr "]"                       -> index_read
       | IDENT "." IDENT                          -> field_read
       | "-" factor                               -> neg
       | "(" expr ")"
       | INT
       | IDENT

// --- LEXER ---
IDENT: /[a-zA-Z_][a-zA-Z0-9_]*/
INT: /[0-9]+/
COMMENT: /#[^\n]*/

%import common.WS
%ignore WS
%ignore COMMENT
```

## `parser.py`
```py
import argparse
import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from pprint import pprint
from lark import Lark
from transformer import SternTransformer, Program, resolve_constants
from validate import validate_program, ValidationResult


def create_parser() -> Lark:
    return Lark.open(
        "grammar.lark",
        rel_to=__file__,
        parser="lalr",
        start="start",
    )


def parse_file(filepath: str) -> Program:
    parser = create_parser()
    transformer = SternTransformer()
    with open(filepath, "r", encoding="utf-8") as f:
        tree = parser.parse(f.read())
    program = transformer.transform(tree)
    return resolve_constants(program)


def parse_and_validate(filepath: str) -> tuple[Program, ValidationResult]:
    program = parse_file(filepath)
    result = validate_program(program)
    return program, result


def _to_json_ready(obj):
    if isinstance(obj, set):
        return sorted(obj)
    if isinstance(obj, dict):
        return {k: _to_json_ready(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_to_json_ready(v) for v in obj]
    if is_dataclass(obj):
        return asdict(obj)
    return obj


def _build_cli() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="ZSprog2 frontend parser & validator")
    ap.add_argument("input_file", help="Pad naar het .zsp bronbestand")
    ap.add_argument(
        "-f",
        "--format",
        choices=("pretty", "json", "contracts", "summary", "tree"),
        default="pretty",
        help="Uitvoerformaat (standaard: pretty)",
    )
    ap.add_argument(
        "-o",
        "--output",
        help="Optioneel pad om de uitvoer naar weg te schrijven",
    )
    ap.add_argument(
        "--no-validate",
        action="store_true",
        help="Sla de validatiepas over (alleen parse + resolve_constants)",
    )
    ap.add_argument(
        "--strict",
        action="store_true",
        help="Behandel waarschuwingen als fouten",
    )
    return ap


def main(argv: list[str] | None = None) -> int:
    args = _build_cli().parse_args(argv)
    input_path = Path(args.input_file)

    if args.format == "tree":
        lark_parser = create_parser()
        tree = lark_parser.parse(input_path.read_text(encoding="utf-8"))
        rendered = tree.pretty()
    else:
        program = parse_file(str(input_path))
        result: ValidationResult | None = None

        if not args.no_validate:
            result = validate_program(program)
            for w in result.warnings:
                print(f"WAARSCHUWING: {w}")
            if not result.ok or (args.strict and result.warnings):
                for e in result.errors:
                    print(f"FOUT: {e}")
                return 1

        if args.format == "json":
            payload = {
                "program": _to_json_ready(program),
                "contracts": _to_json_ready(result.contracts) if result else {},
                "warnings": result.warnings if result else [],
            }
            rendered = json.dumps(payload, indent=2)
        elif args.format == "contracts":
            rendered = json.dumps(
                _to_json_ready(result.contracts) if result else {},
                indent=2,
            )
        elif args.format == "summary":
            cpu0 = next((b for b in program.blocks if b.kind == "CPU0"), None)
            contexts = [b.name for b in program.blocks if b.kind == "CONTEXT"]
            lines = [
                f"file: {input_path}",
                f"pool: {program.map_config.pool}",
                f"scale: {program.map_config.scale}",
                f"memory: {[(m.section, m.size) for m in (program.map_config.memory or [])]}",
                f"cpu0_stmts: {len(cpu0.stmts) if cpu0 else 0}",
                f"contexts: {contexts}",
                f"contracts: {list(result.contracts.keys()) if result else []}",
            ]
            rendered = "\n".join(lines)
        else:
            from io import StringIO
            import contextlib

            buf = StringIO()
            with contextlib.redirect_stdout(buf):
                pprint(program)
                if result is not None:
                    pprint(result.contracts)
            rendered = buf.getvalue().rstrip()

    if args.output:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## `run_negative_tests.py`
```py
from pathlib import Path
import subprocess
import sys

cases = sorted(Path("zsprograms/test_errors").glob("neg_*.zsp"))
if not cases:
    print("Geen neg_*.zsp cases gevonden")
    sys.exit(1)

failures = []
for case in cases:
    res = subprocess.run(
        [sys.executable, "compiler.py", str(case)],
        capture_output=True,
        text=True,
    )
    if res.returncode == 0:
        failures.append((case.name, "Ten onrechte geaccepteerd (returncode 0)"))
    else:
        print(f"[REJECTED OK] {case.name}")

if failures:
    print("\nOnverwachte successen:")
    for name, reason in failures:
        print(f"  - {name}: {reason}")
    sys.exit(1)
```

## `tools/bundle_context.py`
```py
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

SKIP_DIRS = {"__pycache__", ".git", "build", "WASTE", ".pytest_cache", ".mypy_cache"}
INCLUDE_EXTS = {".py", ".lark", ".md", ".zsp"}
MAX_BYTES_PER_FILE = 120_000


def iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix in INCLUDE_EXTS:
            files.append(path)
    return files


def git_diff(root: Path) -> str:
    try:
        res = subprocess.run(
            ["git", "diff", "--stat"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        stat = res.stdout.strip()
        diff = subprocess.run(
            ["git", "diff", "--unified=2"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        parts = []
        if stat:
            parts.append(f"### git diff --stat\n```text\n{stat}\n```")
        if diff.stdout.strip():
            parts.append(f"### git diff\n```diff\n{diff.stdout[:20_000]}\n```")
        return "\n\n".join(parts)
    except OSError:
        return ""


def main() -> None:
    ap = argparse.ArgumentParser(description="Bundel ZSprog2-bronbestanden voor context")
    ap.add_argument("--root", type=Path, default=Path("."), help="Map van ZSprog2")
    ap.add_argument("-o", "--out", type=Path, default=Path("build/zsprog2_bundle.md"))
    ap.add_argument("--with-diff", action="store_true", help="Voeg recente git diff toe")
    args = ap.parse_args()

    root = args.root.resolve()
    files = iter_files(root)

    chunks: list[str] = [
        "# ZSprog2 Context Bundle",
        "",
        "## Bestanden",
        *(f"- `{p.relative_to(root)}`" for p in files),
        "",
    ]

    if args.with_diff:
        diff_md = git_diff(root)
        if diff_md:
            chunks.extend(["## Recente wijzigingen", diff_md, ""])

    for path in files:
        rel = path.relative_to(root)
        raw = path.read_text(encoding="utf-8", errors="replace")
        truncated = False
        if len(raw.encode("utf-8")) > MAX_BYTES_PER_FILE:
            raw = raw[:MAX_BYTES_PER_FILE]
            truncated = True
        lang = path.suffix.lstrip(".") or "text"
        if lang == "lark":
            lang = "ebnf"
        chunks.append(f"## `{rel}`")
        if truncated:
            chunks.append("_(ingekort wegens grootte)_")
        chunks.append(f"```{lang}\n{raw.rstrip()}\n```\n")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(chunks), encoding="utf-8")
    print(f"Bundel geschreven naar {args.out} ({len(files)} bestanden)")


if __name__ == "__main__":
    main()
```

## `transformer.py`
```py
from dataclasses import dataclass
from lark import Transformer, Token


@dataclass
class MemoryEntry:
    section: str
    size: int


@dataclass
class ConstDecl:
    name: str
    expr: object


@dataclass
class MapConfig:
    pool: int | None = None
    scale: int | None = None
    consts: list[ConstDecl] | None = None
    memory: list[MemoryEntry] | None = None


@dataclass
class StructField:
    name: str
    expr: object
    value_type: str = "VAL"  # "VAL" | "PTR" | "BLOCK"


@dataclass
class StructDef:
    name: str
    fields: list[StructField]


@dataclass
class VarDecl:
    name: str
    kind: str  # "scalar" | "block"
    init_expr: object | None = None
    array_size: object | None = None


@dataclass
class DeclareBlock:
    structs: list[StructDef]
    vars: list[VarDecl]


@dataclass
class Block:
    kind: str  # "CPU0" | "CONTEXT"
    name: str | None
    params: list[str]
    declare: DeclareBlock | None
    stmts: list[object]


@dataclass
class Program:
    map_config: MapConfig
    blocks: list[Block]


# --- Expressions ---
@dataclass
class BinOp:
    op: str
    left: object
    right: object


@dataclass
class UnaryOp:
    op: str
    operand: object


@dataclass
class NewExpr:
    struct_name: str


@dataclass
class BlockRef:
    name: str


@dataclass
class Alloc:
    size: object


@dataclass
class KeyRead:
    pass


@dataclass
class ToFp:
    value: object


@dataclass
class FromFp:
    value: object


@dataclass
class MulFp:
    left: object
    right: object


@dataclass
class DivFp:
    left: object
    right: object


@dataclass
class IndexRead:
    base: str
    index: object


@dataclass
class FieldRead:
    base: str
    field: str


@dataclass
class FieldIndexRead:
    base: str
    field: str
    index: object


# --- Conditions & Match ---
@dataclass
class CondAtom:
    op: str
    left: object
    right: object


@dataclass
class Cond:
    atoms: list[CondAtom]


@dataclass
class MatchValueArm:
    value_expr: object
    body: list[object]


@dataclass
class MatchCondArm:
    op: str
    rhs_expr: object
    body: list[object]


@dataclass
class MatchDefaultArm:
    body: list[object]


# --- Statements ---
@dataclass
class HeapInit:
    base: str
    size: object


@dataclass
class Free:
    ptr: object


@dataclass
class Poke:
    address: object
    value: object


@dataclass
class PrtcStmt:
    char_expr: object


@dataclass
class PlotStmt:
    x_expr: object
    y_expr: object
    color_expr: object


@dataclass
class SyncStmt:
    body: list[object]


@dataclass
class AtomicBlock:
    target: str
    body: list[object]


@dataclass
class IfStmt:
    cond: Cond
    then_body: list[object]
    else_body: list[object]


@dataclass
class RepeatTimes:
    count: object
    body: list[object]


@dataclass
class RepeatUntil:
    cond: Cond
    body: list[object]


@dataclass
class MatchStmt:
    target_expr: object
    arms: list[object]


@dataclass
class ContextArg:
    tag: str  # "VAL" | "BLOCK" | "PTR"
    name: str


@dataclass
class ContextCall:
    name: str
    arg: ContextArg


@dataclass
class Assign:
    target: str
    value: object


@dataclass
class IndexAssign:
    target: str
    index: object
    value: object


@dataclass
class FieldAssign:
    target: str
    field: str
    value: object


@dataclass
class FieldIndexAssign:
    target: str
    field: str
    index: object
    value: object

@dataclass
class MsgWrite:
    tag: object  # int of str (CONST-naam, later opgelost)
    values: list[object]


@dataclass
class MsgRead:
    tag: object
    targets: list[object]  # lvalue-tuples uit var_lval/index_lval/field_lval/field_index_lval
    body: list[object]


_STMT_TYPES = (
    HeapInit,
    Free,
    Poke,
    PrtcStmt,
    PlotStmt,
    SyncStmt,
    AtomicBlock,
    IfStmt,
    RepeatTimes,
    RepeatUntil,
    MatchStmt,
    ContextCall,
    Assign,
    IndexAssign,
    FieldAssign,
    FieldIndexAssign,
    MsgWrite,
    MsgRead,
)


class SternTransformer(Transformer):
    def start(self, items):
        return items[0]

    def program(self, items):
        map_cfg = items[0]
        cpu0 = items[1]
        contexts = list(items[2:])
        return Program(map_config=map_cfg, blocks=[cpu0, *contexts])

    # --- MAP ---
    def map_block(self, items):
        pool = None
        scale = None
        consts: list[ConstDecl] = []
        memory: list[MemoryEntry] = []
        for item in items:
            if isinstance(item, tuple) and item[0] == "POOL":
                pool = item[1]
            elif isinstance(item, tuple) and item[0] == "SCALE":
                scale = item[1]
            elif isinstance(item, ConstDecl):
                consts.append(item)
            elif isinstance(item, list):
                memory.extend(item)
        return MapConfig(pool=pool, scale=scale, consts=consts, memory=memory)

    def map_item(self, items):
        return items[0]

    def decl_item(self, items):
        return items[0]

    def pool_stmt(self, items):
        return ("POOL", int(items[0]))

    def scale_stmt(self, items):
        return ("SCALE", int(items[0]))

    def const_stmt(self, items):
        return ConstDecl(name=str(items[0]), expr=items[1])

    def memory_block(self, items):
        return list(items)

    def mem_entry(self, items):
        return MemoryEntry(section=str(items[0]).upper(), size=int(items[1]))

    # --- Blocks & Declarations ---
    def cpu0_block(self, items):
        declare = None
        stmts = []
        for item in items:
            if isinstance(item, DeclareBlock):
                declare = item
            elif isinstance(item, _STMT_TYPES):
                stmts.append(item)
        return Block(kind="CPU0", name="main", params=[], declare=declare, stmts=stmts)

    def context_block(self, items):
        name = str(items[0])
        params: list[str] = []
        declare = None
        stmts = []

        for item in items[1:]:
            if isinstance(item, DeclareBlock):
                declare = item
            elif isinstance(item, _STMT_TYPES):
                stmts.append(item)
            elif isinstance(item, (str, Token)) and not declare and not stmts:
                # Optionele parameter-IDENT uit CONTEXT name(param)
                params.append(str(item))

        return Block(kind="CONTEXT", name=name, params=params, declare=declare, stmts=stmts)

    def declare_block(self, items):
        structs: list[StructDef] = []
        vars_: list[VarDecl] = []
        for item in items:
            if isinstance(item, StructDef):
                structs.append(item)
            elif isinstance(item, VarDecl):
                vars_.append(item)
        return DeclareBlock(structs=structs, vars=vars_)

    def struct_def(self, items):
        return StructDef(name=str(items[0]), fields=list(items[1:]))

    def struct_field(self, items):
        name = str(items[0])
        expr = items[1]
        value_type = str(items[2]).upper() if len(items) > 2 else "VAL"
        return StructField(name=name, expr=expr, value_type=value_type)

    def block_decl(self, items):
        return VarDecl(name=str(items[0]), kind="block", array_size=items[1])

    def scalar_decl(self, items):
        return VarDecl(name=str(items[0]), kind="scalar", init_expr=items[1])

    # --- Statements ---
    def block_body(self, items):
        return [item for item in items if isinstance(item, _STMT_TYPES)]

    def heap_stmt(self, items):
        return HeapInit(base=str(items[0]), size=items[1])

    def free_stmt(self, items):
        return Free(ptr=items[0])

    def poke_stmt(self, items):
        return Poke(address=items[0], value=items[1])

    def prtc_stmt(self, items):
        return PrtcStmt(char_expr=items[0])

    def plot_stmt(self, items):
        return PlotStmt(x_expr=items[0], y_expr=items[1], color_expr=items[2])

    def sync_stmt(self, items):
        body = items[0] if items else []
        return SyncStmt(body=body)

    def atomic_stmt(self, items):
        return AtomicBlock(target=str(items[0]), body=items[1])

    def if_stmt(self, items):
        cond = items[0]
        then_body = items[1]
        else_body = items[2] if len(items) > 2 else []
        return IfStmt(cond=cond, then_body=then_body, else_body=else_body)

    def repeat_times_stmt(self, items):
        return RepeatTimes(count=items[0], body=items[1])

    def repeat_until_stmt(self, items):
        return RepeatUntil(cond=items[0], body=items[1])

    def match_stmt(self, items):
        return MatchStmt(target_expr=items[0], arms=list(items[1:]))

    def match_default(self, items):
        return MatchDefaultArm(body=items[0])

    def match_cond(self, items):
        return MatchCondArm(op=str(items[0]), rhs_expr=items[1], body=items[2])

    def match_value(self, items):
        return MatchValueArm(value_expr=items[0], body=items[1])

    def ctx_arg(self, items):
        return ContextArg(tag=str(items[0]).upper(), name=str(items[1]))

    def context_call(self, items):
        return ContextCall(name=str(items[0]), arg=items[1])

    def var_lval(self, items):
        return ("var", str(items[0]))

    def index_lval(self, items):
        return ("index", str(items[0]), items[1])

    def field_lval(self, items):
        return ("field", str(items[0]), str(items[1]))

    def field_index_lval(self, items):
        return ("field_index", str(items[0]), str(items[1]), items[2])

    def assign_stmt(self, items):
        lval, rhs = items[0], items[1]
        kind = lval[0]
        if kind == "var":
            return Assign(target=lval[1], value=rhs)
        if kind == "index":
            return IndexAssign(target=lval[1], index=lval[2], value=rhs)
        if kind == "field":
            return FieldAssign(target=lval[1], field=lval[2], value=rhs)
        if kind == "field_index":
            return FieldIndexAssign(target=lval[1], field=lval[2], index=lval[3], value=rhs)
        raise ValueError(f"Onbekende lvalue: {lval!r}")

    # --- Conditions & Expressions ---
    def cond_atom(self, items):
        return CondAtom(left=items[0], op=str(items[1]), right=items[2])

    def cond(self, items):
        return Cond(atoms=list(items))

    def add(self, items):
        return BinOp("+", items[0], items[1])

    def sub(self, items):
        return BinOp("-", items[0], items[1])

    def mul(self, items):
        return BinOp("*", items[0], items[1])

    def div(self, items):
        return BinOp("/", items[0], items[1])

    def mod(self, items):
        return BinOp("%", items[0], items[1])

    def neg(self, items):
        return UnaryOp("-", items[0])

    def new_expr(self, items):
        return NewExpr(struct_name=str(items[0]))

    def block_ref(self, items):
        return BlockRef(name=str(items[0]))

    def alloc_expr(self, items):
        return Alloc(size=items[0])

    def key_expr(self, _items):
        return KeyRead()

    def to_fp(self, items):
        return ToFp(value=items[0])

    def from_fp(self, items):
        return FromFp(value=items[0])

    def mul_fp(self, items):
        return MulFp(left=items[0], right=items[1])

    def div_fp(self, items):
        return DivFp(left=items[0], right=items[1])

    def field_index_read(self, items):
        return FieldIndexRead(base=str(items[0]), field=str(items[1]), index=items[2])

    def index_read(self, items):
        return IndexRead(base=str(items[0]), index=items[1])

    def field_read(self, items):
        return FieldRead(base=str(items[0]), field=str(items[1]))

    def INT(self, tok):
        return int(tok)

    def IDENT(self, tok):
        return str(tok)

    def msg_tag(self, items):
        return items[0]

    def msg_expr_list(self, items):
        return list(items)

    def msg_target_list(self, items):
        return list(items)

    def write_stmt(self, items):
        tag = items[0]
        values = items[1] if len(items) > 1 and items[1] is not None else []
        return MsgWrite(tag=tag, values=values)

    def read_stmt(self, items):
        if len(items) == 1:
            return MsgRead(tag=items[0], targets=[], body=[])
        if len(items) == 2:
            return MsgRead(tag=items[0], targets=[], body=items[1])
        return MsgRead(tag=items[0], targets=items[1], body=items[2])


def _eval_const_expr(expr, const_map: dict[str, int]):
    if isinstance(expr, int):
        return expr
    if isinstance(expr, str):
        return const_map.get(expr, expr)
    if isinstance(expr, UnaryOp) and expr.op == "-":
        val = _eval_const_expr(expr.operand, const_map)
        return -val if isinstance(val, int) else UnaryOp("-", val)
    if isinstance(expr, BinOp):
        left = _eval_const_expr(expr.left, const_map)
        right = _eval_const_expr(expr.right, const_map)
        if isinstance(left, int) and isinstance(right, int):
            if expr.op == "+":
                return left + right
            if expr.op == "-":
                return left - right
            if expr.op == "*":
                return left * right
            if expr.op == "/":
                return left // right if right else 0
            if expr.op == "%":
                return left % right if right else 0
        return BinOp(expr.op, left, right)
    if isinstance(expr, ToFp):
        return ToFp(_eval_const_expr(expr.value, const_map))
    if isinstance(expr, FromFp):
        return FromFp(_eval_const_expr(expr.value, const_map))
    if isinstance(expr, MulFp):
        return MulFp(
            _eval_const_expr(expr.left, const_map),
            _eval_const_expr(expr.right, const_map),
        )
    if isinstance(expr, DivFp):
        return DivFp(
            _eval_const_expr(expr.left, const_map),
            _eval_const_expr(expr.right, const_map),
        )
    return expr


def resolve_constants(program: Program) -> Program:
    const_map: dict[str, int] = {}
    for c in program.map_config.consts or []:
        val = _eval_const_expr(c.expr, const_map)
        if isinstance(val, int):
            const_map[c.name] = val
            c.expr = val

    for block in program.blocks:
        if block.declare:
            for s in block.declare.structs:
                for f in s.fields:
                    f.expr = _eval_const_expr(f.expr, const_map)
            for v in block.declare.vars:
                if v.init_expr is not None:
                    v.init_expr = _eval_const_expr(v.init_expr, const_map)
                if v.array_size is not None:
                    v.array_size = _eval_const_expr(v.array_size, const_map)
        _resolve_stmts(block.stmts, const_map)

    return program


def _resolve_stmts(stmts: list[object], const_map: dict[str, int]) -> None:
    for stmt in stmts:
        if isinstance(stmt, HeapInit):
            stmt.size = _eval_const_expr(stmt.size, const_map)
        elif isinstance(stmt, Free):
            stmt.ptr = _eval_const_expr(stmt.ptr, const_map)
        elif isinstance(stmt, Poke):
            stmt.address = _eval_const_expr(stmt.address, const_map)
            stmt.value = _eval_const_expr(stmt.value, const_map)
        elif isinstance(stmt, PrtcStmt):
            stmt.char_expr = _eval_const_expr(stmt.char_expr, const_map)
        elif isinstance(stmt, PlotStmt):
            stmt.x_expr = _eval_const_expr(stmt.x_expr, const_map)
            stmt.y_expr = _eval_const_expr(stmt.y_expr, const_map)
            stmt.color_expr = _eval_const_expr(stmt.color_expr, const_map)
        elif isinstance(stmt, Assign):
            stmt.value = _eval_const_expr(stmt.value, const_map)
        elif isinstance(stmt, IndexAssign):
            stmt.index = _eval_const_expr(stmt.index, const_map)
            stmt.value = _eval_const_expr(stmt.value, const_map)
        elif isinstance(stmt, FieldAssign):
            stmt.value = _eval_const_expr(stmt.value, const_map)
        elif isinstance(stmt, FieldIndexAssign):
            stmt.index = _eval_const_expr(stmt.index, const_map)
            stmt.value = _eval_const_expr(stmt.value, const_map)
        elif isinstance(stmt, RepeatTimes):
            stmt.count = _eval_const_expr(stmt.count, const_map)
            _resolve_stmts(stmt.body, const_map)
        elif isinstance(stmt, RepeatUntil):
            _resolve_cond(stmt.cond, const_map)
            _resolve_stmts(stmt.body, const_map)
        elif isinstance(stmt, IfStmt):
            _resolve_cond(stmt.cond, const_map)
            _resolve_stmts(stmt.then_body, const_map)
            _resolve_stmts(stmt.else_body, const_map)
        elif isinstance(stmt, MatchStmt):
            stmt.target_expr = _eval_const_expr(stmt.target_expr, const_map)
            for arm in stmt.arms:
                if isinstance(arm, (MatchValueArm, MatchDefaultArm)):
                    if isinstance(arm, MatchValueArm):
                        arm.value_expr = _eval_const_expr(arm.value_expr, const_map)
                    _resolve_stmts(arm.body, const_map)
                elif isinstance(arm, MatchCondArm):
                    arm.rhs_expr = _eval_const_expr(arm.rhs_expr, const_map)
                    _resolve_stmts(arm.body, const_map)
        elif isinstance(stmt, (SyncStmt, AtomicBlock)):
            _resolve_stmts(stmt.body, const_map)
        elif isinstance(stmt, MsgWrite):
            stmt.tag = _eval_const_expr(stmt.tag, const_map)
            stmt.values = [_eval_const_expr(v, const_map) for v in stmt.values]
        elif isinstance(stmt, MsgRead):
            stmt.tag = _eval_const_expr(stmt.tag, const_map)
            stmt.targets = [_resolve_lvalue(t, const_map) for t in stmt.targets]
            _resolve_stmts(stmt.body, const_map)


def _resolve_lvalue(lval, const_map: dict[str, int]):
    if not isinstance(lval, tuple) or not lval:
        return lval
    kind = lval[0]
    if kind == "index":
        return ("index", lval[1], _eval_const_expr(lval[2], const_map))
    if kind == "field_index":
        return ("field_index", lval[1], lval[2], _eval_const_expr(lval[3], const_map))
    return lval


def _resolve_cond(cond: Cond, const_map: dict[str, int]) -> None:
    for atom in cond.atoms:
        atom.left = _eval_const_expr(atom.left, const_map)
        atom.right = _eval_const_expr(atom.right, const_map)
```

## `validate.py`
```py
from dataclasses import dataclass, field
from transformer import (
    Program,
    Block,
    StructDef,
    VarDecl,
    ContextCall,
    Assign,
    IndexAssign,
    FieldAssign,
    FieldIndexAssign,
    FieldRead,
    FieldIndexRead,
    IndexRead,
    KeyRead,
    NewExpr,
    HeapInit,
    Free,
    AtomicBlock,
    IfStmt,
    RepeatTimes,
    RepeatUntil,
    MatchStmt,
    MatchValueArm,
    MatchCondArm,
    MatchDefaultArm,
    SyncStmt,
    BinOp,
    UnaryOp,
    ToFp,
    FromFp,
    MulFp,
    DivFp,
    Alloc,
    Poke,
    PrtcStmt,
    PlotStmt,
    MsgRead,
    MsgWrite,
)

VALID_STRUCT_FIELD_TYPES = {"PTR", "VAL", "BLOCK"}
INDEXABLE_STRUCT_FIELD_TYPES = {"PTR", "BLOCK"}
MAX_MSG_PAYLOAD = 4


@dataclass
class ContextContract:
    tag: str
    struct_name: str | None = None
    fields_used: set[str] = field(default_factory=set)
    indexed_fields_used: set[str] = field(default_factory=set)


@dataclass
class BlockContract:
    block_name: str
    indexed_reads: int = 0
    indexed_writes: int = 0
    used_in_atomic: bool = False


@dataclass
class ValContract:
    mutated_locally: bool = False


@dataclass
class ValidationResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    contracts: dict[str, ContextContract] = field(default_factory=dict)
    block_contracts: dict[str, BlockContract] = field(default_factory=dict)
    val_contracts: dict[str, ValContract] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.errors


def validate_program(program: Program) -> ValidationResult:
    res = ValidationResult()

    # 1. Verzamel structs, vars en CONTEXT-blokken
    structs: dict[str, StructDef] = {}
    blocks_by_name: dict[str, Block] = {}
    cpu0: Block | None = None

    for block in program.blocks:
        if block.kind == "CPU0":
            cpu0 = block
        elif block.kind == "CONTEXT" and block.name:
            if block.name in blocks_by_name:
                res.errors.append(f"Dubbele CONTEXT-definitie: '{block.name}'")
            blocks_by_name[block.name] = block

        if block.declare:
            seen_names: set[str] = set()
            for s in block.declare.structs:
                if s.name in structs:
                    res.errors.append(f"Dubbele STRUCT-definitie: '{s.name}'")
                structs[s.name] = s
                _validate_struct_fields(s, res)
            for v in block.declare.vars:
                if v.name in seen_names:
                    res.errors.append(f"Dubbele declaratie '{v.name}' in {block.name or block.kind}")
                seen_names.add(v.name)
                if v.kind == "block" and not isinstance(v.array_size, int):
                    res.errors.append(f"Blok '{v.name}' mist een oplosbare integer-grootte")
                elif v.kind == "block" and v.array_size <= 0:
                    res.errors.append(f"Blok '{v.name}' moet grootte > 0 hebben")

    if cpu0 is None:
        res.errors.append("Programma mist een CPU0-blok")
        return res

    # 2. MAP-basischecks
    if program.map_config.pool is not None and program.map_config.pool <= 0:
        res.errors.append("POOL moet groter zijn dan 0")
    for mem in program.map_config.memory or []:
        if mem.size <= 0:
            res.errors.append(f"MEMORY-segment {mem.section} moet grootte > 0 hebben")

    # 3. Leid variabele-types in CPU0 af (vooral struct-types via NEW)
    cpu0_vars: dict[str, VarDecl] = {}
    if cpu0.declare:
        for v in cpu0.declare.vars:
            cpu0_vars[v.name] = v
    var_struct_types: dict[str, str] = {}
    pointer_vars: set[str] = set()
    block_sizes: dict[str, int] = {
        name: v.array_size
        for name, v in cpu0_vars.items()
        if v.kind == "block" and isinstance(v.array_size, int)
    }
    block_names: set[str] = set(block_sizes.keys())

    def infer_cpu0_stmts(stmts: list[object]) -> None:
        for stmt in stmts:
            if isinstance(stmt, Assign):
                if stmt.target not in cpu0_vars:
                    res.errors.append(
                        f"Toewijzing aan onbekende variabele '{stmt.target}' (ontbreekt in DECLARE)"
                    )
                elif isinstance(stmt.value, NewExpr):
                    if stmt.value.struct_name not in structs:
                        res.errors.append(f"Onbekende STRUCT '{stmt.value.struct_name}' in NEW")
                    else:
                        var_struct_types[stmt.target] = stmt.value.struct_name
                        pointer_vars.add(stmt.target)
                elif isinstance(stmt.value, Alloc):
                    pointer_vars.add(stmt.target)
                    var_struct_types.pop(stmt.target, None)
                elif isinstance(stmt.value, int) and stmt.value == 0:
                    pointer_vars.discard(stmt.target)
                    var_struct_types.pop(stmt.target, None)
                else:
                    _check_cpu0_expr(stmt.value, structs, var_struct_types, res)
            elif isinstance(stmt, FieldAssign):
                _check_cpu0_field(
                    stmt.target, stmt.field, structs, var_struct_types, res, indexed=False
                )
                _check_cpu0_expr(stmt.value, structs, var_struct_types, res)
            elif isinstance(stmt, FieldIndexAssign):
                _check_cpu0_field(
                    stmt.target, stmt.field, structs, var_struct_types, res, indexed=True
                )
                _check_cpu0_expr(stmt.index, structs, var_struct_types, res)
                _check_cpu0_expr(stmt.value, structs, var_struct_types, res)
            elif isinstance(stmt, IndexAssign):
                _check_cpu0_expr(stmt.index, structs, var_struct_types, res)
                _check_cpu0_expr(stmt.value, structs, var_struct_types, res)
            elif isinstance(stmt, ContextCall):
                ctx_name = stmt.name
                tag = stmt.arg.tag
                arg_name = stmt.arg.name
                inferred_struct = var_struct_types.get(arg_name) if tag == "PTR" else None

                contract = res.contracts.get(ctx_name)
                if contract is None:
                    res.contracts[ctx_name] = ContextContract(tag=tag, struct_name=inferred_struct)
                else:
                    if contract.tag != tag:
                        res.errors.append(
                            f"CONTEXT '{ctx_name}' heeft botsende tags: '{contract.tag}' vs '{tag}'"
                        )
                    if tag == "PTR" and contract.struct_name and inferred_struct:
                        if contract.struct_name != inferred_struct:
                            res.errors.append(
                                f"CONTEXT '{ctx_name}' verwacht PTR({contract.struct_name}), "
                                f"maar krijgt PTR({inferred_struct}) via '{arg_name}'"
                            )
                    elif tag == "PTR" and contract.struct_name is None and inferred_struct:
                        contract.struct_name = inferred_struct
            elif isinstance(stmt, HeapInit):
                if stmt.base not in block_names:
                    res.errors.append(f"HEAP-buffer '{stmt.base}' is geen gedeclareerd blok")
                elif not isinstance(stmt.size, int) or stmt.size <= 0:
                    res.errors.append(f"HEAP-grootte voor '{stmt.base}' is ongeldig")
                elif stmt.size > block_sizes[stmt.base]:
                    res.errors.append(
                        f"HEAP-grootte ({stmt.size}) voor '{stmt.base}' overschrijdt "
                        f"blokgrootte ({block_sizes[stmt.base]})"
                    )
                elif stmt.size < 8:
                    res.warnings.append(
                        f"HEAP-grootte ({stmt.size}) voor '{stmt.base}' is kleiner dan "
                        "aanbevolen minimum (8 woorden incl. 3-woorden header)"
                    )
            elif isinstance(stmt, Free):
                if isinstance(stmt.ptr, str):
                    if stmt.ptr in block_names:
                        res.errors.append(f"FREE op statisch blok '{stmt.ptr}' is niet toegestaan")
                    elif stmt.ptr not in cpu0_vars:
                        res.errors.append(f"FREE op onbekende variabele '{stmt.ptr}'")
                    elif stmt.ptr not in pointer_vars:
                        res.warnings.append(
                            f"FREE op '{stmt.ptr}' zonder voorafgaande ALLOC of NEW"
                        )
                elif isinstance(stmt.ptr, FieldRead):
                    _check_cpu0_field(
                        stmt.ptr.base, stmt.ptr.field, structs, var_struct_types, res, indexed=False
                    )
                    struct_name = var_struct_types.get(stmt.ptr.base)
                    struct_def = structs.get(struct_name) if struct_name else None
                    field_def = next(
                        (f for f in struct_def.fields if f.name == stmt.ptr.field), None
                    ) if struct_def else None
                    if field_def is not None:
                        ftype = getattr(field_def, "value_type", "VAL")
                        if ftype == "BLOCK":
                            res.errors.append(
                                f"CPU0: FREE op BLOCK-veld '{stmt.ptr.base}.{stmt.ptr.field}' is niet toegestaan"
                            )
                        elif ftype != "PTR":
                            res.warnings.append(
                                f"CPU0: FREE op '{stmt.ptr.base}.{stmt.ptr.field}' (type={ftype}) zonder PTR-annotatie"
                            )
                else:
                    res.errors.append("FREE vereist een pointer-variabele of struct-veld")
            elif isinstance(stmt, RepeatTimes):
                if not isinstance(stmt.count, int) or stmt.count < 0:
                    res.errors.append("REPEAT TIMES vereist een oplosbaar niet-negatief getal")
                infer_cpu0_stmts(stmt.body)
            elif isinstance(stmt, (SyncStmt, AtomicBlock)):
                infer_cpu0_stmts(stmt.body)
            elif isinstance(stmt, IfStmt):
                infer_cpu0_stmts(stmt.then_body)
                infer_cpu0_stmts(stmt.else_body)
            elif isinstance(stmt, RepeatUntil):
                infer_cpu0_stmts(stmt.body)
            elif isinstance(stmt, MatchStmt):
                for arm in stmt.arms:
                    infer_cpu0_stmts(arm.body)
            elif isinstance(stmt, MsgWrite):
                _validate_msg_tag(stmt.tag, "CPU0", res)
                _validate_msg_arity("WRITE", len(stmt.values), "CPU0", res)
                for v in stmt.values:
                    _check_cpu0_expr(v, structs, var_struct_types, res)
            elif isinstance(stmt, MsgRead):
                _validate_msg_tag(stmt.tag, "CPU0", res)
                _validate_msg_arity("READ", len(stmt.targets), "CPU0", res)
                for t in stmt.targets:
                    _check_cpu0_read_target(t, cpu0_vars, structs, var_struct_types, res)
                infer_cpu0_stmts(stmt.body)
            

    infer_cpu0_stmts(cpu0.stmts)

    # 4. Controleer alle CONTEXT-blokken tegen hun contract
    for name, ctx_block in blocks_by_name.items():
        contract = res.contracts.get(name)
        if contract is None:
            res.warnings.append(f"CONTEXT '{name}' wordt nergens aangeroepen")
            continue

        param_name = ctx_block.params[0] if ctx_block.params else None
        local_names = {v.name for v in (ctx_block.declare.vars if ctx_block.declare else [])}
        if param_name and param_name in local_names:
            res.errors.append(
                f"CONTEXT '{name}': parameter '{param_name}' conflicteert met lokale DECLARE"
            )

        def check_ctx_stmts(stmts: list[object]) -> None:
            for stmt in stmts:
                if isinstance(stmt, AtomicBlock):
                    if param_name and stmt.target == param_name and contract.tag == "VAL":
                        res.errors.append(
                            f"CONTEXT '{name}': ATOMIC op VAL-parameter '{param_name}' is ongeldig"
                        )
                    check_ctx_stmts(stmt.body)
                elif isinstance(stmt, FieldAssign):
                    _check_field(name, stmt.target, stmt.field, structs, contract, param_name, res, indexed=False)
                    _check_expr(name, stmt.value, structs, contract, param_name, res)
                elif isinstance(stmt, FieldIndexAssign):
                    _check_field(name, stmt.target, stmt.field, structs, contract, param_name, res, indexed=True)
                    _check_expr(name, stmt.index, structs, contract, param_name, res)
                    _check_expr(name, stmt.value, structs, contract, param_name, res)
                elif isinstance(stmt, IndexAssign):
                    _check_expr(name, stmt.index, structs, contract, param_name, res)
                    _check_expr(name, stmt.value, structs, contract, param_name, res)
                elif isinstance(stmt, Assign):
                    _check_expr(name, stmt.value, structs, contract, param_name, res)
                elif isinstance(stmt, Poke):
                    _check_expr(name, stmt.address, structs, contract, param_name, res)
                    _check_expr(name, stmt.value, structs, contract, param_name, res)
                elif isinstance(stmt, PrtcStmt):
                    res.errors.append(
                        f"CONTEXT '{name}': PRTC mag alleen in CPU0 gebruikt worden"
                    )
                    _check_expr(name, stmt.char_expr, structs, contract, param_name, res)
                elif isinstance(stmt, Free):
                    if isinstance(stmt.ptr, str) and param_name and stmt.ptr == param_name and contract.tag == "VAL":
                        res.errors.append(
                            f"CONTEXT '{name}': FREE op VAL-parameter '{param_name}' is ongeldig"
                        )
                    elif isinstance(stmt.ptr, FieldRead) and param_name and stmt.ptr.base == param_name and contract.struct_name:
                        struct_def = structs.get(contract.struct_name)
                        field_def = next(
                            (f for f in struct_def.fields if f.name == stmt.ptr.field), None
                        ) if struct_def else None
                        if field_def is not None and getattr(field_def, "value_type", "VAL") == "BLOCK":
                            res.errors.append(
                                f"CONTEXT '{name}': FREE op BLOCK-veld '{stmt.ptr.base}.{stmt.ptr.field}' is niet toegestaan"
                            )
                    _check_expr(name, stmt.ptr, structs, contract, param_name, res)
                elif isinstance(stmt, PlotStmt):
                    res.errors.append(
                        f"CONTEXT '{name}': PLOT mag alleen in CPU0 gebruikt worden"
                    )
                    _check_expr(name, stmt.x_expr, structs, contract, param_name, res)
                    _check_expr(name, stmt.y_expr, structs, contract, param_name, res)
                    _check_expr(name, stmt.color_expr, structs, contract, param_name, res)
                elif isinstance(stmt, RepeatTimes):
                    check_ctx_stmts(stmt.body)
                elif isinstance(stmt, RepeatUntil):
                    check_ctx_stmts(stmt.body)
                elif isinstance(stmt, IfStmt):
                    check_ctx_stmts(stmt.then_body)
                    check_ctx_stmts(stmt.else_body)
                elif isinstance(stmt, SyncStmt):
                    check_ctx_stmts(stmt.body)
                elif isinstance(stmt, MatchStmt):
                    _check_expr(name, stmt.target_expr, structs, contract, param_name, res)
                    for arm in stmt.arms:
                        if isinstance(arm, MatchValueArm):
                            _check_expr(name, arm.value_expr, structs, contract, param_name, res)
                        elif isinstance(arm, MatchCondArm):
                            _check_expr(name, arm.rhs_expr, structs, contract, param_name, res)
                        check_ctx_stmts(arm.body)
                elif isinstance(stmt, MsgRead):
                    res.errors.append(
                        f"CONTEXT '{name}': READ mag alleen in CPU0 gebruikt worden"
                    )
                    _validate_msg_tag(stmt.tag, f"CONTEXT '{name}'", res)
                    _validate_msg_arity("READ", len(stmt.targets), f"CONTEXT '{name}'", res)
                    check_ctx_stmts(stmt.body)
                elif isinstance(stmt, MsgWrite):
                    _validate_msg_tag(stmt.tag, f"CONTEXT '{name}'", res)
                    _validate_msg_arity("WRITE", len(stmt.values), f"CONTEXT '{name}'", res)
                    for v in stmt.values:
                        _check_expr(name, v, structs, contract, param_name, res)

        check_ctx_stmts(ctx_block.stmts)

    return res


def _validate_struct_fields(struct_def: StructDef, res: ValidationResult) -> None:
    seen_fields: set[str] = set()
    for f in struct_def.fields:
        if f.name in seen_fields:
            res.errors.append(f"Dubbel veld '{f.name}' in STRUCT '{struct_def.name}'")
        seen_fields.add(f.name)

        ftype = getattr(f, "value_type", "VAL")
        if ftype not in VALID_STRUCT_FIELD_TYPES:
            res.errors.append(
                f"STRUCT '{struct_def.name}': ongeldig veldtype '{ftype}' op '{f.name}'"
            )


def _check_struct_field_type(
    scope_label: str,
    target: str,
    field_name: str,
    struct_name: str | None,
    structs: dict[str, StructDef],
    res: ValidationResult,
    indexed: bool,
) -> None:
    if not struct_name:
        return
    struct_def = structs.get(struct_name)
    if not struct_def:
        return
    field_map = {f.name: f for f in struct_def.fields}
    field_def = field_map.get(field_name)
    if field_def is None:
        res.errors.append(
            f"{scope_label}: onbekend veld '{field_name}' op STRUCT '{struct_name}'"
        )
        return
    ftype = getattr(field_def, "value_type", "VAL")
    if indexed and ftype not in INDEXABLE_STRUCT_FIELD_TYPES:
        res.errors.append(
            f"{scope_label}: geïndexeerde toegang '{target}.{field_name}[...]' vereist PTR- of BLOCK-veld "
            f"(gevonden: {ftype})"
        )


def _check_cpu0_field(
    target: str,
    field_name: str,
    structs: dict[str, StructDef],
    var_struct_types: dict[str, str],
    res: ValidationResult,
    indexed: bool,
) -> None:
    struct_name = var_struct_types.get(target)
    if struct_name is None:
        return
    _check_struct_field_type(
        "CPU0", target, field_name, struct_name, structs, res, indexed=indexed
    )


def _check_cpu0_expr(
    expr: object,
    structs: dict[str, StructDef],
    var_struct_types: dict[str, str],
    res: ValidationResult,
) -> None:
    if isinstance(expr, KeyRead):
        return
    if isinstance(expr, FieldRead):
        _check_cpu0_field(expr.base, expr.field, structs, var_struct_types, res, indexed=False)
    elif isinstance(expr, FieldIndexRead):
        _check_cpu0_field(expr.base, expr.field, structs, var_struct_types, res, indexed=True)
        _check_cpu0_expr(expr.index, structs, var_struct_types, res)
    elif isinstance(expr, IndexRead):
        _check_cpu0_expr(expr.index, structs, var_struct_types, res)
    elif isinstance(expr, BinOp):
        _check_cpu0_expr(expr.left, structs, var_struct_types, res)
        _check_cpu0_expr(expr.right, structs, var_struct_types, res)
    elif isinstance(expr, UnaryOp):
        _check_cpu0_expr(expr.operand, structs, var_struct_types, res)
    elif isinstance(expr, (ToFp, FromFp)):
        _check_cpu0_expr(expr.value, structs, var_struct_types, res)
    elif isinstance(expr, (MulFp, DivFp)):
        _check_cpu0_expr(expr.left, structs, var_struct_types, res)
        _check_cpu0_expr(expr.right, structs, var_struct_types, res)
    elif isinstance(expr, Alloc):
        _check_cpu0_expr(expr.size, structs, var_struct_types, res)


def _check_field(
    ctx_name: str,
    target: str,
    field_name: str,
    structs: dict[str, StructDef],
    contract: ContextContract,
    param_name: str | None,
    res: ValidationResult,
    indexed: bool,
) -> None:
    if param_name and target == param_name:
        if contract.tag != "PTR":
            res.errors.append(
                f"CONTEXT '{ctx_name}': veldtoegang '{target}.{field_name}' vereist PTR-contract"
            )
            return
        _check_struct_field_type(
            f"CONTEXT '{ctx_name}'",
            target,
            field_name,
            contract.struct_name,
            structs,
            res,
            indexed=indexed,
        )
        contract.fields_used.add(field_name)
        if indexed:
            contract.indexed_fields_used.add(field_name)


def _check_expr(
    ctx_name: str,
    expr: object,
    structs: dict[str, StructDef],
    contract: ContextContract,
    param_name: str | None,
    res: ValidationResult,
) -> None:
    if isinstance(expr, KeyRead):
        res.errors.append(
            f"CONTEXT '{ctx_name}': KEY mag alleen in CPU0 gebruikt worden"
        )
    elif isinstance(expr, FieldRead):
        _check_field(ctx_name, expr.base, expr.field, structs, contract, param_name, res, indexed=False)
    elif isinstance(expr, FieldIndexRead):
        _check_field(ctx_name, expr.base, expr.field, structs, contract, param_name, res, indexed=True)
        _check_expr(ctx_name, expr.index, structs, contract, param_name, res)
    elif isinstance(expr, IndexRead):
        _check_expr(ctx_name, expr.index, structs, contract, param_name, res)
    elif isinstance(expr, BinOp):
        _check_expr(ctx_name, expr.left, structs, contract, param_name, res)
        _check_expr(ctx_name, expr.right, structs, contract, param_name, res)
    elif isinstance(expr, UnaryOp):
        _check_expr(ctx_name, expr.operand, structs, contract, param_name, res)
    elif isinstance(expr, (ToFp, FromFp)):
        _check_expr(ctx_name, expr.value, structs, contract, param_name, res)
    elif isinstance(expr, (MulFp, DivFp)):
        _check_expr(ctx_name, expr.left, structs, contract, param_name, res)
        _check_expr(ctx_name, expr.right, structs, contract, param_name, res)
    elif isinstance(expr, Alloc):
        _check_expr(ctx_name, expr.size, structs, contract, param_name, res)

def _validate_msg_tag(tag: object, scope_label: str, res: ValidationResult) -> None:
    if not isinstance(tag, int) or isinstance(tag, bool):
        res.errors.append(
            f"{scope_label}: bericht-tag moet een oplosbare integer of CONST zijn (gevonden: {tag!r})"
        )


def _validate_msg_arity(kind: str, count: int, scope_label: str, res: ValidationResult) -> None:
    if count > MAX_MSG_PAYLOAD:
        res.errors.append(
            f"{scope_label}: {kind} ondersteunt maximaal {MAX_MSG_PAYLOAD} waarden (gevonden: {count})"
        )


def _check_cpu0_read_target(
    target: object,
    cpu0_vars: dict[str, VarDecl],
    structs: dict[str, StructDef],
    var_struct_types: dict[str, str],
    res: ValidationResult,
) -> None:
    if not isinstance(target, tuple) or not target:
        res.errors.append("CPU0: ongeldig READ-doel")
        return
    kind = target[0]
    if kind == "var":
        if target[1] not in cpu0_vars:
            res.errors.append(f"CPU0: READ naar onbekende variabele '{target[1]}'")
    elif kind == "index":
        if target[1] not in cpu0_vars:
            res.errors.append(f"CPU0: READ naar onbekend blok/pointer '{target[1]}'")
        _check_cpu0_expr(target[2], structs, var_struct_types, res)
    elif kind == "field":
        _check_cpu0_field(target[1], target[2], structs, var_struct_types, res, indexed=False)
    elif kind == "field_index":
        _check_cpu0_field(target[1], target[2], structs, var_struct_types, res, indexed=True)
        _check_cpu0_expr(target[3], structs, var_struct_types, res)
```

## `zsprograms/FP_test.zsp`
```zsp
MAP {
    POOL 128
    SCALE 1000
    MEMORY {
        PROGRAM 2048
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        a(0)
        b(0)
        neg_a(0)
        prod(0)
        quot(0)
        nested(0)
        roundtrip(0)
        prod_np(0)
        prod_nn(0)
        quot_np(0)
        round_neg(0)
    }

    a = toFP(3)
    b = toFP(2)
    neg_a = toFP(-3)

    prod = mulFP(a, b)
    quot = divFP(a, b)
    nested = mulFP(divFP(toFP(6), toFP(2)), toFP(4))
    roundtrip = fromFP(prod)

    prod_np = mulFP(neg_a, b)
    prod_nn = mulFP(neg_a, toFP(-2))
    quot_np = divFP(neg_a, b)
    round_neg = fromFP(prod_np)

    POKE(2048, prod)
    POKE(2049, quot)
    POKE(2050, nested)
    POKE(2051, roundtrip)
    POKE(2052, prod_np)
    POKE(2053, prod_nn)
    POKE(2054, quot_np)
    POKE(2055, round_neg)

    PRTC(70)
    PRTC(80)
}
```

## `zsprograms/free_isolate_test.zsp`
```zsp
MAP {
    POOL 128
    MEMORY {
        PROGRAM 2048
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        heap_buf[64]
        p(0)
    }

    HEAP(heap_buf, 64)
    p = ALLOC(4)
    p[0] = 99
    POKE(2560, p)
    POKE(2561, p[0])
    PRTC(65)        # 'A' (na ALLOC)

    FREE(p)
    PRTC(70)        # 'F' (na FREE)

    p = ALLOC(4)
    p[0] = 77
    POKE(2562, p)
    POKE(2563, p[0])
    FREE(p)
    PRTC(79)        # 'O' (na hergebruik + FREE)
}
```

## `zsprograms/key_test.zsp`
```zsp
MAP {
    POOL 128
    MEMORY {
        PROGRAM 2048
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        toets(0)
        klaar(0)
    }

    REPEAT UNTIL (klaar == 1) {
        toets = KEY
        MATCH toets {
            0 {
                PLOT(10, 10, 12)
            }
            27 {
                PRTC(88)
                klaar = 1
            }
            > 31 {
                PRTC(toets)
                klaar = 1
            }
            DEFAULT {
                PRTC(63)
            }
        }
    }
}
```

## `zsprograms/mandelbrotSLOT.zsp`
```zsp
MAP {
    POOL 160
    SCALE 1000

    CONST NUM_SLOTS = 12
    CONST IMG_W = 200
    CONST IMG_H = 200
    CONST TOTAL_PIXELS = IMG_W * IMG_H
    CONST STEP_SIZE = 15
    CONST MAX_ITER = 32

    MEMORY {
        PROGRAM 2048
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        STRUCT MandelMailbox {
            pixel_id(0) : VAL
            px(0) : VAL
            py(0) : VAL
            color(0) : VAL
            status(0) : VAL
        }

        mb_ptrs[12]
        heap_buf[256]

        cur_mb(0)
        cur_pixel(0)
        active_count(0)
        done_flag(0)

        idx(0)

        st_val(0)
        px_val(0)
        py_val(0)
        col_val(0)
        draw_x(0)
        draw_y(0)
        draw_col(0)
    }

    HEAP(heap_buf, 256)

    cur_pixel = 0
    active_count = 0
    done_flag = 0

    idx = 0
    REPEAT UNTIL (idx == NUM_SLOTS) {
        cur_mb = NEW MandelMailbox
        cur_mb.pixel_id = 0
        cur_mb.px = 0
        cur_mb.py = 0
        cur_mb.color = 0
        cur_mb.status = 0

        mb_ptrs[idx] = cur_mb
        idx = idx + 1
    }

    REPEAT UNTIL (done_flag == 1) {
        idx = 0
        REPEAT UNTIL (idx == NUM_SLOTS) {
            cur_mb = mb_ptrs[idx]
            st_val = cur_mb.status

            # 1. Verwerk voltooide slot (status == 2 -> DONE)
            IF (st_val == 2) {
                col_val = cur_mb.color
                px_val = cur_mb.px
                py_val = cur_mb.py

                IF (col_val == MAX_ITER) {
                    draw_col = 0
                } ELSE {
                    draw_col = (col_val % 15) + 1
                    draw_x = px_val + 220
                    draw_y = py_val + 140
                    PLOT(draw_x, draw_y, draw_col)
                }

                cur_mb.status = 0
                active_count = active_count - 1
            }

            # 2. Vul lege slot (status == 0 -> EMPTY)
            st_val = cur_mb.status
            IF (st_val == 0) {
                IF (TOTAL_PIXELS > cur_pixel) {
                    cur_mb.pixel_id = cur_pixel
                    cur_mb.color = 0
                    cur_mb.status = 1

                    cur_pixel = cur_pixel + 1
                    active_count = active_count + 1

                    mandel_worker(PTR:cur_mb)
                }
            }

            idx = idx + 1
        }

        IF (cur_pixel == TOTAL_PIXELS) {
            IF (active_count == 0) {
                done_flag = 1
            }
        }
    }

    SYNC

    idx = 0
    REPEAT UNTIL (idx == NUM_SLOTS) {
        cur_mb = mb_ptrs[idx]
        FREE(cur_mb)
        idx = idx + 1
    }
}

CONTEXT mandel_worker(ctx_mb) {
    DECLARE {
        pid(0)
        px(0)
        py(0)
        cx(0)
        cy(0)
        zx(0)
        zy(0)
        zx2(0)
        zy2(0)
        norm2(0)
        next_x(0)
        next_y(0)
        iters(0)
        klaar(0)
    }

    pid = ctx_mb.pixel_id
    px = pid % IMG_W
    py = pid / IMG_W

    cx = (px * STEP_SIZE) - 2000
    cy = (py * STEP_SIZE) - 1500

    zx = 0
    zy = 0
    iters = 0
    klaar = 0

    REPEAT UNTIL (klaar == 1) {
        zx2 = mulFP(zx, zx)
        zy2 = mulFP(zy, zy)
        norm2 = zx2 + zy2

        IF (norm2 > 4000) {
            klaar = 1
        } ELSE {
            next_x = (zx2 - zy2) + cx
            next_y = mulFP(2 * zx, zy) + cy

            zx = next_x
            zy = next_y
            iters = iters + 1

            IF (iters == MAX_ITER) {
                klaar = 1
            }
        }
    }

    ATOMIC ctx_mb {
        ctx_mb.px = px
        ctx_mb.py = py
        ctx_mb.color = iters
        ctx_mb.status = 2
    }
}
```

## `zsprograms/msg_test.zsp`
```zsp
MAP {
    POOL 128
    CONST TAG_PAIR = 101
    CONST TAG_SUM  = 102
    CONST TAG_DONE = 109
    CONST TAG_NONE = 199
    CONST EXPECTED_MSGS = 4
    MEMORY {
        PROGRAM 2048
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        a(0)
        b(0)
        c(0)
        part_sum(0)
        vlag(0)
        msgs_seen(0)
        pair_seen(0)
        sum_seen(0)
        done_seen(0)
        none_seen(0)
        out_buf[8]
    }

    msgs_seen = 0
    pair_seen = 0
    sum_seen = 0
    done_seen = 0
    none_seen = 0
    out_buf[0] = 1
    out_buf[5] = 0

    # Asynchrone start zonder SYNC: 2 workers op TAG_SUM + 1x TAG_PAIR + 1x lege TAG_DONE
    vlag = 10
    worker_sum(VAL:vlag)
    worker_pair(VAL:vlag)
    worker_sum(VAL:vlag)
    worker_done(VAL:vlag)
    out_buf[1] = 2

    REPEAT UNTIL (msgs_seen == EXPECTED_MSGS) {
        READ(TAG_PAIR, a, b, c) {
            out_buf[2] = a
            out_buf[3] = b
            out_buf[4] = c
            pair_seen = pair_seen + 1
            msgs_seen = msgs_seen + 1
            PRTC(80)           # 'P'
        }

        READ(TAG_SUM, part_sum) {
            out_buf[5] = out_buf[5] + part_sum
            sum_seen = sum_seen + 1
            msgs_seen = msgs_seen + 1
            PRTC(83)           # 'S'
        }

        READ(TAG_DONE) {
            out_buf[6] = 1
            done_seen = done_seen + 1
            msgs_seen = msgs_seen + 1
            PRTC(68)           # 'D'
        }

        # Mag nooit matchen of msgs_seen verhogen
        READ(TAG_NONE, a) {
            none_seen = 1
            msgs_seen = msgs_seen + 1
            PRTC(69)           # 'E'
        }
    }

    out_buf[7] = pair_seen * 100 + sum_seen * 10 + done_seen
    PRTC(79)                   # 'O'
}

CONTEXT worker_pair(base_val) {
    DECLARE {
        x(0)
        y(0)
        z(0)
    }
    x = base_val
    y = base_val * 2 + 1
    z = base_val * 3 + 2
    WRITE(TAG_PAIR, x, y, z)
}

CONTEXT worker_sum(base_val) {
    DECLARE {
        totaal(0)
    }
    totaal = (base_val * 6) + 3
    WRITE(TAG_SUM, totaal)
}

CONTEXT worker_done(base_val) {
    WRITE(TAG_DONE)
}
```

## `zsprograms/msg_types_test.zsp`
```zsp
MAP {
    POOL 160
    CONST TAG_BLK = 220
    CONST TAG_PTR = 221
    CONST TAG_DONE = 229
    CONST EXPECTED_MSGS = 3
    MEMORY {
        PROGRAM 2048
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        heap_buf[64]
        data_blk[4]
        p_data(0)

        got_blk_addr(0)
        got_ptr_addr(0)
        got_tag(0)
        msgs_seen(0)
        tmp(0)
    }

    HEAP(heap_buf, 64)
    data_blk[0] = 42
    p_data = ALLOC(4)
    p_data[0] = 99
    p_data[1] = 0

    msgs_seen = 0
    worker_blk(BLOCK:data_blk)
    worker_ptr(PTR:p_data)
    worker_done(VAL:got_tag)

    # SYNC

    REPEAT UNTIL (msgs_seen == EXPECTED_MSGS) {
        READ(TAG_BLK, got_blk_addr) {
            msgs_seen = msgs_seen + 1
            # got_blk_addr[0] = 42
            tmp = got_blk_addr[0]
            PRTC(66)    # 'B'
        }

        READ(TAG_PTR, got_ptr_addr) {
            msgs_seen = msgs_seen + 1
            PRTC(80)    # 'P'

            FREE(p_data)
        }

        READ(TAG_DONE) {
            msgs_seen = msgs_seen + 1
            PRTC(68)    # 'D'
        }
    }

    POKE(2560, got_blk_addr)
    POKE(2561, got_ptr_addr)
    POKE(2562, p_data[0])
    POKE(2563, p_data[1])
    # FREE(p_data)
    PRTC(79)            # 'O'
}

CONTEXT worker_blk(b) {
    WRITE(TAG_BLK, b)
}

CONTEXT worker_ptr(p) {
    DECLARE {
        som(0)
    }
    ATOMIC p {
        som = p[0] + 1
        p[0] = som
        p[1] = 123
     }
    WRITE(TAG_PTR, p)
}

CONTEXT worker_done(dummy) {
    WRITE(TAG_DONE)
}
```

## `zsprograms/test_errors/neg_fout1.zsp`
```zsp
MAP {
    POOL 128
    MEMORY {
        PROGRAM 2048
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        STRUCT Pakket {
            data(0)
        }
        reeks[4]
        pak(0)
        val_x(10)
    }

    pak = NEW Pakket

    # 1. Botsende tags op dezelfde CONTEXT
    werk(PTR:pak)
    werk(VAL:val_x)

    # 2. Onbekende STRUCT in NEW
    pak = NEW BestaatNiet

    # 3. ATOMIC op VAL-parameter + onbekend structveld in CONTEXT
    lees_val(VAL:val_x)
}

CONTEXT werk(ctx) {
    DECLARE {
        ctx(0)
    }

    ATOMIC ctx {
        ctx.onbekend = 1
    }
}

CONTEXT lees_val(v) {
    ATOMIC v {
        v = v + 1
    }
}
```

## `zsprograms/test_errors/neg_fout2.zsp`
```zsp
MAP {
    POOL 128
    MEMORY {
        PROGRAM 2048
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        buf[16]
        scalar_x(0)
    }

    # 1. HEAP op een scalar (geen blok)
    HEAP(scalar_x, 16)

    # 2. HEAP-grootte groter dan het blok
    HEAP(buf, 64)

    # 3. FREE op een statisch blok
    FREE(buf)

    # 4. Ongeldige / niet-positieve HEAP-grootte
    HEAP(buf, 0)
}
```

## `zsprograms/test_errors/neg_free_block_field.zsp`
```zsp
MAP {
    POOL 128
    MEMORY { PROGRAM 2048 SHARED 1024 PRIVATE 512 }
}
CPU0 {
    DECLARE {
        STRUCT Pakket {
            ruw(0) : BLOCK
        }
        blok[4]
        p(0)
    }
    p = NEW Pakket
    p.ruw = blok
    FREE(p.ruw)
}
```

## `zsprograms/test_errors/neg_free_static_block.zsp`
```zsp
MAP {
    POOL 128
    MEMORY { PROGRAM 512 SHARED 512 PRIVATE 256 }
}
CPU0 {
    DECLARE {
        buf[16]
    }
    FREE(buf)
}
```

## `zsprograms/test_errors/neg_heap_oversize.zsp`
```zsp
MAP {
    POOL 128
    MEMORY { PROGRAM 512 SHARED 512 PRIVATE 256 }
}
CPU0 {
    DECLARE {
        buf[16]
    }
    HEAP(buf, 64)
}
```

## `zsprograms/test_errors/neg_heap_scalar.zsp`
```zsp
MAP {
    POOL 128
    MEMORY { PROGRAM 512 SHARED 512 PRIVATE 256 }
}
CPU0 {
    DECLARE {
        scalar_x(0)
    }
    HEAP(scalar_x, 16)
}
```

## `zsprograms/test_errors/neg_heap_zero.zsp`
```zsp
MAP {
    POOL 128
    MEMORY { PROGRAM 512 SHARED 512 PRIVATE 256 }
}
CPU0 {
    DECLARE {
        buf[16]
    }
    HEAP(buf, 0)
}
```

## `zsprograms/test_errors/neg_key_in_context.zsp`
```zsp
MAP {
    POOL 128
    MEMORY {
        PROGRAM 1024
        SHARED  512
        PRIVATE 256
    }
}

CPU0 {
    DECLARE {
        vlag(0)
    }

    lees_toets(VAL:vlag)
    SYNC
}

CONTEXT lees_toets(v) {
    DECLARE {
        k(0)
    }

    k = KEY
    v = k
}
```

## `zsprograms/test_errors/neg_plot_in_context.zsp`
```zsp
MAP {
    POOL 128
    MEMORY {
        PROGRAM 1024
        SHARED  512
        PRIVATE 256
    }
}

CPU0 {
    DECLARE {
        vlag(0)
    }

    plot_ctx(VAL:vlag)
    SYNC
}

CONTEXT plot_ctx(v) {
    PLOT(10, 10, v)
}
```

## `zsprograms/test_errors/neg_prtc_in_context.zsp`
```zsp
MAP {
    POOL 128
    MEMORY {
        PROGRAM 1024
        SHARED  512
        PRIVATE 256
    }
}

CPU0 {
    DECLARE {
        vlag(0)
    }

    print_ctx(VAL:vlag)
    SYNC
}

CONTEXT print_ctx(v) {
    PRTC(v)
}
```

## `zsprograms/test_errors/neg_write_expr.zsp`
```zsp
MAP {
    POOL 128
    CONST TAG_TEST = 210
    MEMORY {
        PROGRAM 1024
        SHARED  512
        PRIVATE 256
    }
}

CPU0 {
    DECLARE {
        a(10)
        b(20)
    }
    WRITE(TAG_TEST, a + b)
}
```

## `zsprograms/test_errors/neg_write_mulfp.zsp`
```zsp
MAP {
    POOL 128
    SCALE 1000
    CONST TAG_FP = 211
    MEMORY {
        PROGRAM 1024
        SHARED  512
        PRIVATE 256
    }
}

CPU0 {
    DECLARE {
        v(10)
    }
    w_fp(VAL:v)
    SYNC
}

CONTEXT w_fp(x) {
    WRITE(TAG_FP, mulFP(x, x))
}
```

## `zsprograms/test_version1/test1.zsp`
```zsp
MAP {
    POOL 160
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        STRUCT WerkPakket {
            heap_data(0) : PTR
            ruw_data(0) : BLOCK
            som(0) : VAL
        }
        ruw_blok[4]
        heap_buf[128]
        pakket(0)
    }

    HEAP(heap_buf, 128)
    pakket = NEW WerkPakket
    pakket.heap_data = ALLOC(4)
    pakket.ruw_data = ruw_blok

    pakket.heap_data[0] = 100
    pakket.heap_data[1] = 200
    pakket.ruw_data[0] = 15
    pakket.ruw_data[1] = 25
    pakket.som = pakket.heap_data[0] + pakket.heap_data[1] + pakket.ruw_data[0] + pakket.ruw_data[1]

    verwerk(PTR:pakket)
    SYNC

    FREE(pakket)
}

CONTEXT verwerk(ctx) {
    DECLARE {
        extra(50)
    }

    ATOMIC ctx {
        ctx.heap_data[2] = extra
        ctx.som = ctx.som + ctx.heap_data[2]
    }
}
```

## `zsprograms/test_version1/test1a.zsp`
```zsp
MAP {
    POOL 160
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        heap_buf[128]
        p1(0)
        p2(0)
        p3(0)
        som(0)
    }

    HEAP(heap_buf, 128)
    p1 = ALLOC(4)
    p2 = ALLOC(2)

    p1[0] = 100
    p1[1] = 200
    p2[0] = 15

    POKE(1201, p1[0])
    POKE(1202, p1[1])
    POKE(1203, p2[0])

    som = p1[0] + p1[1] + p2[0]
    POKE(1200, som)
    
    FREE(p1)

    p3 = ALLOC(4)
    p3[0] = 77

    FREE(p2)
    FREE(p3)
}
```

## `zsprograms/test_version1/test1b.zsp`
```zsp
MAP {
    POOL 160
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}



CPU0 {
    DECLARE {
        heap_buf[128]
        p1(0)
        som(0)
    }

    HEAP(heap_buf, 128)
    p1 = ALLOC(4)
    p1[0] = 100
    p1[1] = 200
    som = p1[0] + p1[1]
    POKE(1200, som)

    POKE(1210, 0)
    verwerk_blok(PTR: p1)

    SYNC {
        POKE(1213, 999)
    }

    POKE(1212, p1[1])
    FREE(p1)
}

CONTEXT verwerk_blok(ptr) {
    DECLARE {
        waarde(0)
    }

    waarde = ptr[0] + ptr[1]
    POKE(1211, waarde)

    ptr[1] = 555
    POKE(1210, 1)
}
```

## `zsprograms/test_version1/test1c.zsp`
```zsp
MAP {
    POOL 160
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}


CPU0 {
    DECLARE {
        heap_buf[128]
        acct(0)
    }

    HEAP(heap_buf, 128)
    acct = ALLOC(4)
    acct[0] = 1000
    POKE(1220, acct[0])

    stort(PTR: acct)
    neem_op(PTR: acct)

    SYNC {
        POKE(1223, 1)
    }

    POKE(1224, acct[0])
    FREE(acct)
}
CONTEXT stort(acct) {
    DECLARE {
        teller(0)
    }

    REPEAT TIMES 20 {
        ATOMIC acct {
            acct[0] = acct[0] + 10
        }
        teller = teller + 1
    }
    POKE(1221, teller)
}

CONTEXT neem_op(acct) {
    DECLARE {
        teller(0)
    }

    REPEAT TIMES 20 {
        ATOMIC acct {
            acct[0] = acct[0] - 5
        }
        teller = teller + 1
    }
    POKE(1222, teller)
}
```

## `zsprograms/test_version1/test1d.zsp`
```zsp
MAP {
    POOL 160
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        heap_buf[128]
        acct(0)
        sub_acct(0)
    }

    HEAP(heap_buf, 128)
    acct = ALLOC(4)
    acct[0] = 1000
    POKE(1220, acct[0])

    # Context alloc't een eigen heap-blok en parkeert de pointer op 1230
    maak_subrekening(PTR: acct)

    SYNC {
        POKE(1223, 1)
    }

    # Lees pointer terug die door de context op de heap is gezet
    # (als je compiler geen expr-POKE ondersteunt, check 1230 in de dump)
    POKE(1231, 1)

    stort(PTR: acct)
    neem_op(PTR: acct)

    SYNC {
        POKE(1225, 1)
    }

    POKE(1224, acct[0])

    FREE(acct)
    POKE(1232, 1)
}

CONTEXT maak_subrekening(acct) {
    DECLARE {
        bonus(0)
    }

    bonus = ALLOC(4)
    bonus[0] = 777
    POKE(1230, bonus)
    POKE(1226, bonus[0])
}

CONTEXT stort(acct) {
    DECLARE {
        teller(0)
    }

    REPEAT TIMES 20 {
        ATOMIC acct {
            acct[0] = acct[0] + 10
        }
        teller = teller + 1
    }
    POKE(1221, teller)
}

CONTEXT neem_op(acct) {
    DECLARE {
        teller(0)
    }

    REPEAT TIMES 20 {
        ATOMIC acct {
            acct[0] = acct[0] - 5
        }
        teller = teller + 1
    }
    POKE(1222, teller)
}
```

## `zsprograms/test_version1/test2.zsp`
```zsp
MAP {
    POOL 160
    SCALE 256
    CONST STAPPEN = 2 + 2
    CONST DREMPEL = 100
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        teller(0)
        status(0)
        som(0)
        vlag(1)
        buf[4]
    }

    teller = 0
    REPEAT TIMES STAPPEN {
        teller = teller + 1
        som = som + teller * 10
    }

    IF (teller == 4) {
        status = 1
    } ELSE {
        status = 2
    }

    REPEAT UNTIL (teller < 1) {
        buf[teller - 1] = som
        teller = teller - 1
    }

    MATCH status {
        1 {
            PRTC(79)
            PLOT(10, 20, 3)
        }
        > 1 {
            PRTC(69)
        }
        DEFAULT {
            PRTC(63)
        }
    }

    # vlag = vlag + 1

}
```

## `zsprograms/test_version1/test3.zsp`
```zsp
MAP {
    POOL 128
    CONST BLOK_LEN = 8
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        reeks[8]
        drempel(50)
        uitkomst(0)
    }

    reeks[0] = 10
    reeks[1] = 20
    reeks[2] = 30

    tel_blok(BLOCK:reeks)
    # SYNC

    meet_waarde(VAL:drempel)
    SYNC

    IF (uitkomst < drempel) {
        POKE(1024, uitkomst)
    }
}

CONTEXT tel_blok(buf) {
    DECLARE {
        i(0)
        totaal(0)
    }

    ATOMIC buf {
        REPEAT TIMES 3 {
            totaal = totaal + buf[i]
            i = i + 1
        }
        POKE(1040, totaal)
        POKE(1041, i)
    }
}

CONTEXT meet_waarde(v) {
    DECLARE {
        bias(5)
    }

    IF (v < 100) {
        v = v + bias
    }
    POKE(1042, v)
}
```

## `zsprograms/test_version1/test3a.zsp`
```zsp
MAP {
    POOL 128
    CONST BLOK_LEN = 8
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        reeks[8]
        drempel(50)
        uitkomst(0)
    }

    reeks[0] = 10
    reeks[1] = 20
    reeks[2] = 30


    meet_waarde(VAL:drempel)
    SYNC

    IF (uitkomst > drempel) {
        POKE(1024, uitkomst)
    }
}


CONTEXT meet_waarde(v) {
    DECLARE {
        bias(5)
    }

    IF (v < 100) {
        v = v + bias
    }
}
```

## `zsprograms/test_version1/test3b.zsp`
```zsp
MAP {
    POOL 128
    CONST BLOK_LEN = 8
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        reeks[8]
        drempel(50)
        uitkomst(0)
    }

    reeks[0] = 10
    reeks[1] = 20
    reeks[2] = 30

    tel_blok(BLOCK:reeks)
    SYNC

    IF (uitkomst > drempel) {
        POKE(1024, uitkomst)
    }
}

CONTEXT tel_blok(buf) {
    DECLARE {
        i(0)
        totaal(0)
    }

    ATOMIC buf {
        REPEAT TIMES 3 {
            totaal = totaal + buf[i]
            i = i + 1
        }
    }
}
```

## `zsprograms/test_version1/test_suiteV1.zsp`
```zsp
MAP {
    POOL 160
    CONST STAPPEN = 20
    CONST O_CHAR = 79
    CONST E_CHAR = 69
    MEMORY {
        PROGRAM 2048
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        STRUCT WerkPakket {
            heap_data(0) : PTR
            ruw_data(0) : BLOCK
            som(0) : VAL
        }
        ruw_blok[4]
        reeks[8]
        heap_buf[192]
        pakket(0)
        acct(0)
        p_hergebruik(0)
        drempel(50)
        ok_vlag(1)
    }

    HEAP(heap_buf, 192)

    # 1. Typed STRUCT + PTR + BLOCK + VAL + CONTEXT(PTR)
    pakket = NEW WerkPakket
    pakket.heap_data = ALLOC(4)
    pakket.ruw_data = ruw_blok
    pakket.heap_data[0] = 100
    pakket.heap_data[1] = 200
    pakket.ruw_data[0] = 15
    pakket.ruw_data[1] = 25
    pakket.som = pakket.heap_data[0] + pakket.heap_data[1] + pakket.ruw_data[0] + pakket.ruw_data[1]
    POKE(2200, pakket.som)

    verwerk_pakket(PTR:pakket)
    SYNC
    IF (pakket.som > 391) {
        IF (pakket.som < 389) {
            ok_vlag = 0
        }
    }
    FREE(pakket)

    # 2. BLOCK- en VAL-aanroepen
    reeks[0] = 10
    reeks[1] = 20
    reeks[2] = 30
    tel_blok(BLOCK:reeks)
    meet_waarde(VAL:drempel)
    SYNC

    # 3. Concurrerende ATOMIC PTR-updates (20 * +10 en 20 * -5 op 1000 => 1100)
    acct = ALLOC(4)
    acct[0] = 1000
    POKE(2201, acct[0])
    stort(PTR:acct)
    neem_op(PTR:acct)
    SYNC
    POKE(2202, acct[0])
    IF (acct[0] > 1101) {
        ok_vlag = 0
    }
    IF (acct[0] < 1099) {
        ok_vlag = 0
    }
    FREE(acct)

    POKE(2220, acct)

    # 4. Alloc / FREE / hergebruik
    p_hergebruik = ALLOC(2)
    POKE(2221, p_hergebruik)
    p_hergebruik[0] = 77
    POKE(2203, p_hergebruik[0])
    FREE(p_hergebruik)
    p_hergebruik = ALLOC(4)
    p_hergebruik[0] = 88
    POKE(2204, p_hergebruik[0])
    FREE(p_hergebruik)

    # Eindresultaat op scherm: 'O' bij ok, 'E' bij fout
    IF (ok_vlag == 1) {
        PRTC(O_CHAR)
        PLOT(10, 20, 3)
    }
    IF (ok_vlag == 0) {
        PRTC(E_CHAR)
    }
}

CONTEXT verwerk_pakket(ctx) {
    DECLARE {
        extra(50)
    }
    ATOMIC ctx {
        ctx.heap_data[2] = extra
        ctx.som = ctx.som + ctx.heap_data[2]
    }
}

CONTEXT tel_blok(buf) {
    DECLARE {
        i(0)
        totaal(0)
    }
    ATOMIC buf {
        REPEAT TIMES 3 {
            totaal = totaal + buf[i]
            i = i + 1
        }
        POKE(2210, totaal)
    }
}

CONTEXT meet_waarde(v) {
    DECLARE {
        bias(5)
    }
    IF (v < 100) {
        v = v + bias
    }
    POKE(2211, v)
}

CONTEXT stort(acct) {
    DECLARE {
        teller(0)
    }
    REPEAT TIMES STAPPEN {
        ATOMIC acct {
            acct[0] = acct[0] + 10
        }
        teller = teller + 1
    }
    POKE(2212, teller)
}

CONTEXT neem_op(acct) {
    DECLARE {
        teller(0)
    }
    REPEAT TIMES STAPPEN {
        ATOMIC acct {
            acct[0] = acct[0] - 5
        }
        teller = teller + 1
    }
    POKE(2213, teller)
}
```
