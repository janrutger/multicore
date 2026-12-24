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