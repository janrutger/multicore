# std_msg.py
from __future__ import annotations
from typing import Callable

MAX_MSG_PAYLOAD = 4


def _noop_handle(_out_lines: list[str]) -> None:
    pass


class StdMsgEmitter:
    """Genereert slot-veilige STERN-assembly voor CIU-mailbox WRITE en READ."""

    def __init__(self, slot_base_reg: str = "X") -> None:
        self.slot_base_reg = slot_base_reg
        self._label_seq = 0

    def _next_id(self) -> int:
        val = self._label_seq
        self._label_seq += 1
        return val

    def emit_write(
        self,
        msg_type: int,
        expr_emitters: list[Callable[[str, set[str], list[str]], None]],
        lines: list[str],
        save_handle: Callable[[list[str]], None] | None = None,
        restore_handle: Callable[[list[str]], None] | None = None,
    ) -> None:
        """
        Schrijft 0..4 expressies naar een bericht met constante `msg_type`.
        `save_handle` en `restore_handle` beschermen register I (tx_slotID)
        rondom de evaluatie van elke payload-expressie.
        """
        if not isinstance(msg_type, int) or isinstance(msg_type, bool):
            raise TypeError("msg_type bij WRITE moet een constante integer zijn")
        if len(expr_emitters) > MAX_MSG_PAYLOAD:
            raise ValueError(
                f"WRITE ondersteunt maximaal {MAX_MSG_PAYLOAD} waarden "
                f"(gekregen: {len(expr_emitters)})"
            )

        uid = self._next_id()
        n_vals = len(expr_emitters)
        protected = {self.slot_base_reg, "I", "B"}

        lines.append(f"; --- std_msg: WRITE type={msg_type} n={n_vals} (id={uid}) ---")
        lines.append(f"LDI I, {n_vals}")
        lines.append(f"LDI B, {msg_type}")
        lines.append("MSG_START B, I")  # I bevat nu tx_slotID

        for idx, emit_expr in enumerate(expr_emitters):
            lines.append(f"; payload[{idx}]")
            if save_handle is not None:
                save_handle(lines)
            emit_expr("A", protected, lines)
            if restore_handle is not None:
                restore_handle(lines)
            lines.append("MSG_WRITE I, A")

        lines.append("MSG_DONE I")

    def emit_read(
        self,
        msg_type: int,
        target_stores: list[Callable[[str, set[str], list[str]], None]],
        emit_body: Callable[[set[str], list[str]], None],
        lines: list[str],
        save_handle: Callable[[list[str]], None] = _noop_handle,
        restore_handle: Callable[[list[str]], None] = _noop_handle,
    ) -> None:
        """
        Peilt op `msg_type`; bij match wordt de handle geopend, tot 4 waarden gelezen en
        weggeschreven (met bescherming van I via save/restore_handle), de handle met
        MSG_CLOSE gesloten, en daarna `emit_body` uitgevoerd.
        """
        if not isinstance(msg_type, int) or isinstance(msg_type, bool):
            raise TypeError("msg_type bij READ moet een constante integer zijn")
        if len(target_stores) > MAX_MSG_PAYLOAD:
            raise ValueError(
                f"READ ondersteunt maximaal {MAX_MSG_PAYLOAD} doelen "
                f"(gekregen: {len(target_stores)})"
            )

        uid = self._next_id()
        skip_label = f"_msg_read_skip_{uid}"
        protected = {self.slot_base_reg, "I", "B"}

        lines.append(
            f"; --- std_msg: READ type={msg_type} n={len(target_stores)} (id={uid}) ---"
        )
        lines.append(f"LDI B, {msg_type}")
        lines.append("MSG_PROBE B")
        lines.append(f"FAIL {skip_label}")

        lines.append("MSG_OPEN I")
        for idx, store_target in enumerate(target_stores):
            lines.append(f"; read payload[{idx}]")
            lines.append("MSG_READ I, A")
            save_handle(lines)
            store_target("A", protected, lines)
            restore_handle(lines)
        lines.append("MSG_CLOSE I")

        emit_body({self.slot_base_reg}, lines)
        lines.append(f"{skip_label}:")