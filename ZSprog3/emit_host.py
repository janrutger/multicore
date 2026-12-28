from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


class EmitHost(Protocol):
    @property
    def slot_base_reg(self) -> str: ...

    @property
    def index_reg(self) -> str: ...

    def emit(self, instr: str, comment: str = "") -> None: ...

    def fresh_label(self, prefix: str) -> str: ...

    def alloc_tmp_slot(self) -> int: ...

    def release_tmp_slot(self, slot: int) -> None: ...

    def frame_load(self, offset: int, dst: str, comment: str = "") -> None: ...

    def frame_store(self, offset: int, src: str, comment: str = "") -> None: ...

    def emit_expr(self, expr: Any, dst: str) -> None: ...

    def label(self, name: str) -> None: ...

    def error(self, msg: str) -> None: ...


@dataclass
class FakeEmitHost:
    """Minimale host voor unit-tests van externe emitters (zoals std_fp.py)."""

    _lbl_seq: int = 0
    _next_tmp: int = 100
    _free_tmps: list[int] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    labels: dict[str, int] = field(default_factory=dict)

    @property
    def slot_base_reg(self) -> str:
        return "X"

    @property
    def index_reg(self) -> str:
        return "I"

    def label(self, name: str) -> None:
        self.labels[name] = len(self.lines)
        self.lines.append(f"{name}:")

    def emit(self, instr: str, comment: str = "") -> None:
        suffix = f"  ; {comment}" if comment else ""
        self.lines.append(f"    {instr}{suffix}")

    def fresh_label(self, prefix: str) -> str:
        self._lbl_seq += 1
        return f"__L_{prefix}_{self._lbl_seq}"

    def alloc_tmp_slot(self) -> int:
        if self._free_tmps:
            return self._free_tmps.pop()
        slot = self._next_tmp
        self._next_tmp += 1
        return slot

    def release_tmp_slot(self, slot: int) -> None:
        self._free_tmps.append(slot)

    def frame_load(self, offset: int, dst: str, comment: str = "") -> None:
        self.emit(f"LD {self.index_reg}, {self.slot_base_reg}")
        self.emit(f"LDX {dst}, {offset}", comment)

    def frame_store(self, offset: int, src: str, comment: str = "") -> None:
        self.emit(f"LD {self.index_reg}, {self.slot_base_reg}")
        self.emit(f"STX {src}, {offset}", comment)

    def emit_expr(self, expr: Any, dst: str) -> None:
        if isinstance(expr, int):
            self.emit(f"LDI {dst}, {expr}")
        else:
            self.emit(f"LD {dst}, {expr}")

    def error(self, msg: str) -> None:
        self.errors.append(msg)