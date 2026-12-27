from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from emit_host import EmitHost

RoundMode = Literal["trunc", "floor", "nearest"]


@dataclass(frozen=True)
class FPConfig:
    scale: int = 1000
    round_mode: RoundMode = "nearest"
    scratch_a: str = "K"
    scratch_b: str = "L"

    def validate(self) -> str | None:
        if isinstance(self.scale, bool) or not isinstance(self.scale, int) or self.scale <= 0:
            return f"Ongeldige FixedPoint SCALE: {self.scale!r} (moet int > 0 zijn)"
        if self.round_mode not in ("trunc", "floor", "nearest"):
            return f"Ongeldige afrondingsmodus: {self.round_mode!r}"
        if self.scratch_a == self.scratch_b:
            return "FixedPoint scratch-registers moeten verschillend zijn"
        return None


class StdFP:
    """Fixed-point code-emitter bovenop het EmitHost-protocol."""

    def __init__(self, host: EmitHost, config: FPConfig | None = None) -> None:
        self.host = host
        self.config = config or FPConfig()

    def _check_dst(self, dst: str, op_name: str) -> bool:
        err = self.config.validate()
        if err:
            self.host.error(err)
            return False
        forbidden = {self.host.slot_base_reg, self.host.index_reg}
        if dst in forbidden:
            self.host.error(f"Verboden: {op_name} mag '{dst}' niet als doel gebruiken")
            return False
        if dst in (self.config.scratch_a, self.config.scratch_b):
            self.host.error(
                f"Verboden: {op_name} doel '{dst}' botst met scratch-register"
            )
            return False
        return True

    def _emit_negate_reg(self, reg: str, sa: str, sb: str, comment: str = "") -> None:
        self.host.emit(f"LDI {sa}, 0")
        self.host.emit(f"SUB {sa}, {reg}")
        self.host.emit(f"LD {reg}, {sa}", comment)

    def _emit_div_scale(self, dst: str, mode: RoundMode, tag: str) -> None:
        """Deelt dst door config.scale volgens mode, compenserend voor floor-DIV."""
        scale = self.config.scale
        if scale == 1:
            return

        sa = self.config.scratch_a
        sb = self.config.scratch_b

        if mode == "floor":
            self.host.emit(f"LDI {sa}, {scale}", "fp scale")
            self.host.emit(f"DIV {dst}, {sa}", f"{tag} floor")
            return

        if mode == "trunc":
            # Bij floor-DIV (//): voor negatieve dst met rest != 0 corrigeren richting 0.
            # Gebruik teken-vlag via tmp_slot zodat exacte veelvouden (-5000000) intact blijven.
            sign_slot = self.host.alloc_tmp_slot()
            neg_lbl = self.host.fresh_label(f"{tag}_trunc_neg")
            pos_lbl = self.host.fresh_label(f"{tag}_trunc_pos")
            div_lbl = self.host.fresh_label(f"{tag}_trunc_div")
            done_lbl = self.host.fresh_label(f"{tag}_trunc_done")
            try:
                self.host.emit(f"LDI {sa}, 0")
                self.host.frame_store(sign_slot, sa, f"{tag} sign=0")
                self.host.emit(f"LDI {sa}, 0")
                self.host.emit(f"TSTG {dst}, {sa}")
                self.host.emit(f"JMPT {pos_lbl}")
                self.host.emit(f"LDI {sa}, 1")
                self.host.frame_store(sign_slot, sa, f"{tag} sign=1")
                self._emit_negate_reg(dst, sa, sb, f"{tag} abs")
                self.host.label(pos_lbl) if hasattr(self.host, "label") else self.host.emit(f"{pos_lbl}:")
                self.host.emit(f"LDI {sa}, {scale}", "fp scale")
                self.host.emit(f"DIV {dst}, {sa}", f"{tag} trunc")
                self.host.frame_load(sign_slot, sa, f"{tag} load sign")
                self.host.emit(f"TSTZ {sa}")
                self.host.emit(f"JMPT {done_lbl}")
                self._emit_negate_reg(dst, sa, sb, f"{tag} restore sign")
                self.host.emit(f"{done_lbl}:")
            finally:
                self.host.release_tmp_slot(sign_slot)
            return

        # mode == "nearest" (half-away-from-zero, floor-DIV veilig)
        half = scale // 2
        sign_slot = self.host.alloc_tmp_slot()
        pos_lbl = self.host.fresh_label(f"{tag}_near_pos")
        restore_lbl = self.host.fresh_label(f"{tag}_near_restore")
        done_lbl = self.host.fresh_label(f"{tag}_near_done")
        try:
            self.host.emit(f"LDI {sa}, 0")
            self.host.frame_store(sign_slot, sa, f"{tag} sign=0")
            self.host.emit(f"LDI {sa}, 0")
            self.host.emit(f"TSTG {dst}, {sa}")
            self.host.emit(f"JMPT {pos_lbl}")
            self.host.emit(f"LDI {sa}, 1")
            self.host.frame_store(sign_slot, sa, f"{tag} sign=1")
            self._emit_negate_reg(dst, sa, sb, f"{tag} abs")
            self.host.emit(f"{pos_lbl}:")
            if half > 0:
                self.host.emit(f"LDI {sb}, {half}", "fp half")
                self.host.emit(f"ADD {dst}, {sb}", f"{tag} round +0.5")
            self.host.emit(f"LDI {sa}, {scale}", "fp scale")
            self.host.emit(f"DIV {dst}, {sa}", f"{tag} rescale")
            self.host.frame_load(sign_slot, sa, f"{tag} load sign")
            self.host.emit(f"TSTZ {sa}")
            self.host.emit(f"JMPT {done_lbl}")
            self._emit_negate_reg(dst, sa, sb, f"{tag} restore sign")
            self.host.emit(f"{done_lbl}:")
        finally:
            self.host.release_tmp_slot(sign_slot)

    def emit_to_fp(self, expr: Any, dst: str) -> None:
        """Converteert een gehele waarde naar fixed-point: dst = expr * SCALE."""
        if not self._check_dst(dst, "to_fp"):
            return
        scale = self.config.scale
        sa = self.config.scratch_a
        self.host.emit_expr(expr, dst)
        if scale != 1:
            self.host.emit(f"LDI {sa}, {scale}", "fp scale")
            self.host.emit(f"MUL {dst}, {sa}", "to_fp")

    def emit_from_fp(self, expr: Any, dst: str, *, round_mode: RoundMode | None = None) -> None:
        """Converteert een fixed-point waarde terug naar integer."""
        if not self._check_dst(dst, "from_fp"):
            return
        mode = round_mode or self.config.round_mode
        self.host.emit_expr(expr, dst)
        self._emit_div_scale(dst, mode, "from_fp")

    def emit_mul_fp(
        self,
        lhs: Any,
        rhs: Any,
        dst: str,
        *,
        round_mode: RoundMode | None = None,
    ) -> None:
        """Vermenigvuldigt twee fixed-point waarden: (lhs * rhs) / SCALE."""
        if not self._check_dst(dst, "mul_fp"):
            return
        mode = round_mode or self.config.round_mode
        sa = self.config.scratch_a

        rhs_slot = self.host.alloc_tmp_slot()
        try:
            self.host.emit_expr(rhs, "B")
            self.host.frame_store(rhs_slot, "B", "fp_mul rhs")
            self.host.emit_expr(lhs, dst)
            self.host.frame_load(rhs_slot, sa, "fp_mul rhs")
            self.host.emit(f"MUL {dst}, {sa}", "fp_mul raw")
            self._emit_div_scale(dst, mode, "fp_mul")
        finally:
            self.host.release_tmp_slot(rhs_slot)

    def emit_div_fp(self, lhs: Any, rhs: Any, dst: str) -> None:
        """Deelt twee fixed-point waarden: (lhs * SCALE) / rhs."""
        if not self._check_dst(dst, "div_fp"):
            return
        scale = self.config.scale
        sa = self.config.scratch_a

        rhs_slot = self.host.alloc_tmp_slot()
        try:
            self.host.emit_expr(rhs, "B")
            self.host.frame_store(rhs_slot, "B", "fp_div rhs")
            self.host.emit_expr(lhs, dst)
            if scale != 1:
                self.host.emit(f"LDI {sa}, {scale}", "fp scale")
                self.host.emit(f"MUL {dst}, {sa}", "fp_div upscale")
            self.host.frame_load(rhs_slot, sa, "fp_div rhs")
            self.host.emit(f"DIV {dst}, {sa}", "fp_div")
        finally:
            self.host.release_tmp_slot(rhs_slot)