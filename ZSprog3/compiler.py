from __future__ import annotations

import argparse
import sys
from pathlib import Path

from lark.exceptions import LarkError

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emit import emit_program
from emit_v2 import emit_program_v2
from layout import ProgramLayoutError, compute_layout
from parser import parse_source

from validate import ProgramValidationError, validate_program
from transformer import (
    Assign,
    AtomicBlock,
    BinOp,
    Block,
    Cond,
    CondAtom,
    DivFpExpr,
    FromFpExpr,
    IfStmt,
    IndexAssign,
    IndexRead,
    MatchCondArm,
    MatchDefaultArm,
    MatchStmt,
    MatchValueArm,
    MsgRead,
    MsgWrite,
    MulFpExpr,
    PlotStmt,
    Poke,
    Program,
    PrtcStmt,
    RepeatTimes,
    RepeatUntil,
    SyncStmt,
    ToFpExpr,
    UnaryOp,
    resolve_constants,
)

_FP_EXPR_TYPES = (ToFpExpr, FromFpExpr, MulFpExpr, DivFpExpr)
_FP_MSG = "Fixed-point (SCALE/TO_FP/FROM_FP/MUL/DIV) vereist --emitter v2"


def _expr_has_fp(node: object) -> bool:
    if isinstance(node, _FP_EXPR_TYPES):
        return True
    if isinstance(node, UnaryOp):
        return _expr_has_fp(node.operand)
    if isinstance(node, BinOp):
        return _expr_has_fp(node.left) or _expr_has_fp(node.right)
    if isinstance(node, IndexRead):
        return _expr_has_fp(node.index)
    if isinstance(node, CondAtom):
        return _expr_has_fp(node.left) or _expr_has_fp(node.right)
    if isinstance(node, Cond):
        return any(_expr_has_fp(atom) for atom in node.atoms)
    return False


def _stmts_have_fp(stmts: list[object]) -> bool:
    for st in stmts:
        if isinstance(st, Assign):
            if _expr_has_fp(st.value):
                return True
        elif isinstance(st, IndexAssign):
            if _expr_has_fp(st.index) or _expr_has_fp(st.value):
                return True
        elif isinstance(st, Poke):
            if _expr_has_fp(st.address) or _expr_has_fp(st.value):
                return True
        elif isinstance(st, PrtcStmt):
            if _expr_has_fp(st.char_expr):
                return True
        elif isinstance(st, PlotStmt):
            if (
                _expr_has_fp(st.x_expr)
                or _expr_has_fp(st.y_expr)
                or _expr_has_fp(st.color_expr)
            ):
                return True
        elif isinstance(st, MsgWrite):
            if any(_expr_has_fp(v) for v in st.values):
                return True
        elif isinstance(st, MsgRead):
            for t in st.targets:
                if isinstance(t, tuple) and t[0] == "index" and _expr_has_fp(t[2]):
                    return True
            if _stmts_have_fp(st.body):
                return True
        elif isinstance(st, (SyncStmt, AtomicBlock, RepeatTimes)):
            if _stmts_have_fp(st.body):
                return True
        elif isinstance(st, IfStmt):
            if (
                _expr_has_fp(st.cond)
                or _stmts_have_fp(st.then_body)
                or _stmts_have_fp(st.else_body)
            ):
                return True
        elif isinstance(st, RepeatUntil):
            if _expr_has_fp(st.cond) or _stmts_have_fp(st.body):
                return True
        elif isinstance(st, MatchStmt):
            if _expr_has_fp(st.target_expr):
                return True
            for arm in st.arms:
                if isinstance(arm, MatchDefaultArm) and _stmts_have_fp(arm.body):
                    return True
                if isinstance(arm, MatchCondArm) and (
                    _expr_has_fp(arm.rhs_expr) or _stmts_have_fp(arm.body)
                ):
                    return True
                if isinstance(arm, MatchValueArm) and (
                    _expr_has_fp(arm.value_expr) or _stmts_have_fp(arm.body)
                ):
                    return True
    return False


def _find_fp_usage(program: Program) -> list[str]:
    if program.map_config.scale is not None:
        return [_FP_MSG]
    for block in program.blocks:
        if _stmts_have_fp(block.stmts):
            return [_FP_MSG]
    return []

def _load_assembler():
    """Laadt assemblerV3.assemble() direct uit de ZSprog3-root."""
    stern_dir = ROOT.parent / "SternZ32A"
    if stern_dir.exists() and str(stern_dir) not in sys.path:
        sys.path.insert(0, str(stern_dir))

    from assemblerV3 import assemble  # type: ignore[import-not-found]
    return assemble


def resolve_labels_for_assembler(lines: list[str]) -> tuple[list[str], dict[str, int], list[str]]:
    """
    Zet symbolische ASM-regels om naar assemblerV3-compatibele regels:
    - Verwijdert lege regels en commentaarregels
    - Normaliseert labels naar UPPERCASE (zoals assemblerV3 verwacht)
    - Lost sprong-/contextlabels op naar numerieke PC-adressen
    - Verwijdert komma's zodat TWO_REG_* formats schoon parsen
    """
    label_map: dict[str, int] = {}
    raw_items: list[tuple[str, str]] = []
    errors: list[str] = []

    pc = 0
    for raw in lines:
        stripped = raw.strip()
        if not stripped or stripped.startswith(";") or stripped.startswith("#"):
            continue
        if stripped.endswith(":"):
            lbl = stripped[:-1].strip().upper()
            if lbl in label_map:
                errors.append(f"Dubbel label: {lbl}")
            label_map[lbl] = pc
            continue

        code_part, comment_part = (stripped.split(";", 1) + [""])[:2]
        code_part = code_part.strip()
        comment = f" ; {comment_part.strip()}" if comment_part.strip() else ""
        raw_items.append((code_part, comment))
        pc += 1

    branch_mnemonics = {
        "JMP", "JMPT", "JMPF", "SUCCES", "FAIL",
        "SYNC", "ALLSYNC", "CONTEXT", "RCONTEXT", "RBOOT", "JOIN",
    }

    resolved: list[str] = []
    for code_part, comment in raw_items:
        norm = code_part.replace(",", " ")
        parts = norm.split()
        mnemonic = parts[0].upper()

        if mnemonic in {"CONTEXT", "RCONTEXT"} and len(parts) == 3:
            reg_part, lbl_part = parts[1].upper(), parts[2].upper()
            if lbl_part in label_map:
                norm = f"{mnemonic} {reg_part} {label_map[lbl_part]}"
            elif not lbl_part.lstrip("-").isdigit():
                errors.append(f"Onbekend label '{lbl_part}' bij {mnemonic}")
        elif mnemonic in branch_mnemonics and len(parts) == 2:
            target = parts[1].upper()
            if target in label_map:
                norm = f"{mnemonic} {label_map[target]}"
            elif not target.lstrip("-").isdigit():
                errors.append(f"Onbekend label '{target}' bij {mnemonic}")
        else:
            norm = " ".join(p.upper() for p in parts)

        resolved.append(f"    {norm}{comment}")

    return resolved, label_map, errors


def compile_source(
    source: str,
    *,
    align: int = 1,
    header_words: int = 0,
    slot_table_base: int | None = None,
    shared_base: int | None = None,
    emitter: str = "v1",
) -> tuple[str | None, list[int] | None, list[str]]:
    errors: list[str] = []

    try:
        program = parse_source(source, resolve=False, validate=False)
        program = resolve_constants(program)
        validate_program(program, strict=True)
        layout = compute_layout(
            program,
            align=align,
            header_per_block=header_words,
            already_resolved=True,
            strict=True,
        )
    except LarkError as exc:
        line = getattr(exc, "line", None)
        col = getattr(exc, "column", None)
        loc = f" (regel {line}, kolom {col})" if line is not None else ""
        return None, None, [f"Syntaxfout{loc}: {exc}"]
    except (ProgramValidationError, ProgramLayoutError, ValueError, KeyError, ZeroDivisionError) as exc:
        return None, None, [str(exc)]
    
    if emitter == "v2":
        em = emit_program_v2(
            program,
            layout,
            slot_table_base=slot_table_base,
            shared_base=shared_base,
        )
    elif emitter == "v1":
        fp_errors = _find_fp_usage(program)
        if fp_errors:
            return None, None, fp_errors
        em = emit_program(
            program,
            layout,
            slot_table_base=slot_table_base,
            shared_base=shared_base,
        )
    else:
        return None, None, [f"Onbekende emitter '{emitter}' (gebruik 'v1' of 'v2')"]

    if not em.ok:
        return None, None, em.errors

    resolved_lines, _, lbl_errors = resolve_labels_for_assembler(em.lines)
    if lbl_errors:
        return None, None, lbl_errors

    asm_text = "\n".join(resolved_lines) + ("\n" if resolved_lines else "")

    try:
        assemble = _load_assembler()
        machine_code = assemble(asm_text)
    except (ImportError, SyntaxError) as exc:
        return asm_text, None, [f"ASSEMBLE FOUT: {exc}"]

    return asm_text, machine_code, errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="ZSprog3 compiler (basis)")
    ap.add_argument("source", type=Path, help="Pad naar .zsp bronbestand")
    ap.add_argument("-asm", dest="out_asm", type=Path, default=None, help="Schrijf alleen assembly naar bestand")
    ap.add_argument("-bin", dest="out_bin", type=Path, default=None, help="Schrijf binary/firmware (1 woord per regel)")
    ap.add_argument("--align", type=int, default=1, help="Alignment binnen frame (standaard 1)")
    ap.add_argument("--header-words", type=int, default=0, help="Headerwoorden per gedeeld blok")
    ap.add_argument("--slot-table-base", type=int, default=None, help="Basisadres voor slot-tabel per CPU")
    ap.add_argument("--shared-base", type=int, default=None, help="Basisadres voor SHARED-segment")
    ap.add_argument(
        "--emitter",
        choices=("v1", "v2"),
        default="v1",
        help="Codegenerator om te gebruiken (standaard: v1)",
    )
    args = ap.parse_args(argv)

    if args.out_asm is None and args.out_bin is None:
        ap.error("Geef minimaal -asm of -bin op")

    source = args.source.read_text(encoding="utf-8")
    asm_text, machine_code, errors = compile_source(
        source,
        align=args.align,
        header_words=args.header_words,
        slot_table_base=args.slot_table_base,
        shared_base=args.shared_base,
        emitter=args.emitter,
    )

    if errors:
        for err in errors:
            print(f"[FOUT] {err}")
        return 1

    if args.out_asm is not None and asm_text is not None:
        args.out_asm.parent.mkdir(parents=True, exist_ok=True)
        args.out_asm.write_text(asm_text, encoding="utf-8")
        print(f"ASM geschreven naar {args.out_asm}")

    if args.out_bin is not None and machine_code is not None:
        args.out_bin.parent.mkdir(parents=True, exist_ok=True)
        payload = "\n".join(str(word) for word in machine_code) + ("\n" if machine_code else "")
        args.out_bin.write_text(payload, encoding="utf-8")
        print(f"BIN geschreven naar {args.out_bin} ({len(machine_code)} woorden)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
