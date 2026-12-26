from __future__ import annotations

import argparse
import json
from dataclasses import fields, is_dataclass
from pathlib import Path
from lark import Lark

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
    ap = argparse.ArgumentParser(description="Parse en valideer een ZSprog3-bestand")
    ap.add_argument("input", type=Path, help="Pad naar .zsp-bestand")
    ap.add_argument("-o", "--out", type=Path, help="Schrijf AST als JSON naar dit pad")
    ap.add_argument("--no-resolve", action="store_true", help="Sla resolve_constants over")
    ap.add_argument("--no-validate", action="store_true", help="Sla validate_program over")
    args = ap.parse_args(argv)

    resolve = not args.no_resolve
    validate = not args.no_validate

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

    if validation_failed:
        return 2

    print(f"OK: {len(program.blocks)} blokken, pool={program.map_config.pool}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())