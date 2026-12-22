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