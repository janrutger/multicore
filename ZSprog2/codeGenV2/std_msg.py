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

    