from __future__ import annotations

import argparse
import json
from dataclasses import fields, is_dataclass
from pathlib import Path
from lark import Lark

from layout import (
    ProgramLayoutError,
    compute_layout,
    format_layout_text,
    write_layout_json,
    write_layout_text,
)
from transformer import Program, SternV3Transformer, resolve_constants
from validate import ProgramValidationError, validate_program

_GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
_PARSER: Lark | None = None


def get_parser() -> Lark:
    global _PARSER
    if _PARSER is None:
        grammar = _GRAMMAR_PATH.read_text(encoding="utf-8")
        _PARSER = Lark(grammar, parser="lalr", start="start")
    return _PARSER


def parse_source(
    source: str,
    *,
    resolve: bool = True,
    validate: bool = True,
) -> Program:
    """Parset, resolvet constanten en valideert ZSprog3-broncode."""
    tree = get_parser().parse(source)
    program = SternV3Transformer().transform(tree)
    if resolve:
        program = resolve_constants(program)
    if validate:
        validate_program(program, strict=True)
    return program


def parse_file(
    path: str | Path,
    *,
    resolve: bool = True,
    validate: bool = True,
) -> Program:
    """Leest, parset en valideert een .zsp-bestand."""
    source = Path(path).read_text(encoding="utf-8")
    return parse_source(source, resolve=resolve, validate=validate)


def _serialize(obj: object) -> object:
    if is_dataclass(obj) and not isinstance(obj, type):
        out: dict[str, object] = {"$type": type(obj).__name__}
        for f in fields(obj):
            out[f.name] = _serialize(getattr(obj, f.name))
        return out
    if isinstance(obj, list):
        return [_serialize(x) for x in obj]
    if isinstance(obj, tuple):
        return [_serialize(x) for x in obj]
    if isinstance(obj, set):
        return [_serialize(x) for x in sorted(obj, key=repr)]
    if isinstance(obj, dict):
        return {str(k): _serialize(v) for k, v in obj.items()}
    return obj


def ast_to_json(program: Program) -> str:
    payload = {
        "map_config": _serialize(program.map_config),
        "blocks": [_serialize(b) for b in program.blocks],
    }
    return json.dumps(payload, indent=2)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Parse, valideer en bereken layout voor ZSprog3")
    ap.add_argument("input", type=Path, help="Pad naar .zsp-bestand")
    ap.add_argument("-o", "--out", type=Path, help="Schrijf AST als JSON naar dit pad")
    ap.add_argument("--dump-layout", type=Path, help="Schrijf frame-layout als JSON naar dit pad")
    ap.add_argument("--align", type=int, default=1, help="Alignment binnen frame (standaard 1)")
    ap.add_argument(
        "--header-words",
        type=int,
        default=0,
        help="Headerwoorden per gedeclareerd blok (standaard 0)",
    )
    ap.add_argument("--no-resolve", action="store_true", help="Sla resolve_constants over")
    ap.add_argument("--no-validate", action="store_true", help="Sla validate_program over")
    ap.add_argument("--no-layout", action="store_true", help="Sla compute_layout over")
    ap.add_argument("--dump-layout-txt", type=Path, help="Schrijf leesbare layout naar dit pad")
    ap.add_argument("--print-layout", action="store_true", help="Print leesbare layout naar stdout")
    args = ap.parse_args(argv)

    resolve = not args.no_resolve
    validate = not args.no_validate
    do_layout = not args.no_layout

    source = args.input.read_text(encoding="utf-8")
    tree = get_parser().parse(source)
    program = SternV3Transformer().transform(tree)
    if resolve:
        program = resolve_constants(program)

    validation_failed = False
    if validate:
        try:
            validate_program(program, strict=True)
        except ProgramValidationError as exc:
            validation_failed = True
            print(f"VALIDATIEFOUTEN:\n{exc}")

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(ast_to_json(program) + "\n", encoding="utf-8")
        print(f"AST weggeschreven naar {args.out}")

    layout_failed = False
    if do_layout:
        try:
            layout = compute_layout(
                program,
                align=args.align,
                header_per_block=args.header_words,
                already_resolved=resolve,
                strict=True,
            )
            
            if args.print_layout:
                print(format_layout_text(layout))
            if args.dump_layout is not None:
                write_layout_json(layout, args.dump_layout)
                print(f"Layout weggeschreven naar {args.dump_layout}")
            if args.dump_layout_txt is not None:
                write_layout_text(layout, args.dump_layout_txt)
                print(f"Leesbare layout weggeschreven naar {args.dump_layout_txt}")
    
        except ProgramLayoutError as exc:
            layout_failed = True
            print(f"LAYOUTFOUTEN:\n{exc}")

    if validation_failed or layout_failed:
        return 2

    print(f"OK: {len(program.blocks)} blokken, pool={program.map_config.pool}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())