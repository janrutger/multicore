# std_io.py
from __future__ import annotations

PORT_DEV = 0
PORT_VAL = 1
PORT_X = 2
PORT_Y = 3
PORT_CMD = 5
PORT_KBD = 6

DEV_CHAR = 1
DEV_GFX = 2

CMD_PRINT = 1
CMD_PLOT = 2
CMD_CLEAR = 3

SCRATCH_CANDIDATES = ("K", "L", "M", "C", "B", "A", "Y", "Z")


class StdIoEmitter:
    """
    Zelfstandige I/O-emitter voor STERN-Z32 (gebonden aan CPU0).
    Elke PRTC- en PLOT-aanroep injecteert zijn eigen device en sluit af met IOSYNC.
    """

    def __init__(self, slot_base_reg: str = "X") -> None:
        self.slot_base_reg = slot_base_reg

    def ensure_cpu0(self, block_kind: str) -> None:
        if block_kind != "CPU0":
            raise RuntimeError(
                f"Hardware I/O is gebonden aan CPU0 en kan niet in '{block_kind}' worden gebruikt"
            )

    def _pick_scratch(self, blocked: set[str]) -> str:
        forbidden = blocked | {self.slot_base_reg}
        for reg in SCRATCH_CANDIDATES:
            if reg not in forbidden:
                return reg
        raise RuntimeError("Geen vrij scratch-register beschikbaar voor I/O")

    def _emit_out_imm(
        self,
        val: int,
        port: int,
        lines: list[str],
        blocked: set[str] | None = None,
    ) -> None:
        reg = self._pick_scratch(blocked or set())
        lines.append(f"LDI {reg} {val}")
        lines.append(f"OUT {reg} {port}")

    def emit_prtc(
        self,
        char_reg: str,
        lines: list[str],
        blocked: set[str] | None = None,
    ) -> None:
        """Print karakter (ASCII in char_reg) op Character Display (DEV 1) en sync."""
        active_blocked = set(blocked or set()) | {char_reg}
        self._emit_out_imm(DEV_CHAR, PORT_DEV, lines, blocked=active_blocked)
        lines.append(f"OUT {char_reg} {PORT_VAL}")
        self._emit_out_imm(CMD_PRINT, PORT_CMD, lines, blocked=active_blocked)
        lines.append("IOSYNC")

    def emit_plot(
        self,
        x_reg: str,
        y_reg: str,
        color_reg: str,
        lines: list[str],
        blocked: set[str] | None = None,
    ) -> None:
        """Plot pixel op (x_reg, y_reg) met kleur color_reg op Graphical Display (DEV 2) en sync."""
        active_blocked = set(blocked or set()) | {x_reg, y_reg, color_reg}
        self._emit_out_imm(DEV_GFX, PORT_DEV, lines, blocked=active_blocked)
        lines.append(f"OUT {color_reg} {PORT_VAL}")
        lines.append(f"OUT {x_reg} {PORT_X}")
        lines.append(f"OUT {y_reg} {PORT_Y}")
        self._emit_out_imm(CMD_PLOT, PORT_CMD, lines, blocked=active_blocked)
        lines.append("IOSYNC")

    def emit_key(self, out_reg: str, lines: list[str], sync_first: bool = True) -> None:
        """Leest een toets (ASCII of 0) uit poort 6 in out_reg."""
        if sync_first:
            lines.append("IOSYNC")
        lines.append(f"IN {out_reg} {PORT_KBD}")