import argparse
import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from pprint import pprint
from lark import Lark
from transformer import SternTransformer, Program, resolve_constants
from validate import validate_program, ValidationResult


def create_parser() -> Lark:
    return Lark.open(
        "grammar.lark",
        rel_to=__file__,
        parser="lalr",
        start="start",
    )


def parse_file(filepath: str) -> Program:
    parser = create_parser()
    transformer = SternTransformer()
    with open(filepath, "r", encoding="utf-8") as f:
        tree = parser.parse(f.read())
    program = transformer.transform(tree)
    return resolve_constants(program)


def parse_and_validate(filepath: str) -> tuple[Program, ValidationResult]:
    program = parse_file(filepath)
    result = validate_program(program)
    return program, result


def _to_json_ready(obj):
    if isinstance(obj, set):
        return sorted(obj)
    if isinstance(obj, dict):
        return {k: _to_json_ready(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_to_json_ready(v) for v in obj]
    if is_dataclass(obj):
        return asdict(obj)
    return obj


def _build_cli() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="ZSprog2 frontend parser & validator")
    ap.add_argument("input_file", help="Pad naar het .zsp bronbestand")
    ap.add_argument(
        "-f",
        "--format",
        choices=("pretty", "json", "contracts", "summary", "tree"),
        default="pretty",
        help="Uitvoerformaat (standaard: pretty)",
    )
    ap.add_argument(
        "-o",
        "--output",
        help="Optioneel pad om de uitvoer naar weg te schrijven",
    )
    ap.add_argument(
        "--no-validate",
        action="store_true",
        help="Sla de validatiepas over (alleen parse + resolve_constants)",
    )
    ap.add_argument(
        "--strict",
        action="store_true",
        help="Behandel waarschuwingen als fouten",
    )
    return ap


def main(argv: list[str] | None = None) -> int:
    args = _build_cli().parse_args(argv)
    input_path = Path(args.input_file)

    if args.format == "tree":
        lark_parser = create_parser()
        tree = lark_parser.parse(input_path.read_text(encoding="utf-8"))
        rendered = tree.pretty()
    else:
        program = parse_file(str(input_path))
        result: ValidationResult | None = None

        if not args.no_validate:
            result = validate_program(program)
            for w in result.warnings:
                print(f"WAARSCHUWING: {w}")
            if not result.ok or (args.strict and result.warnings):
                for e in result.errors:
                    print(f"FOUT: {e}")
                return 1

        if args.format == "json":
            payload = {
                "program": _to_json_ready(program),
                "contracts": _to_json_ready(result.contracts) if result else {},
                "warnings": result.warnings if result else [],
            }
            rendered = json.dumps(payload, indent=2)
        elif args.format == "contracts":
            rendered = json.dumps(
                _to_json_ready(result.contracts) if result else {},
                indent=2,
            )
        elif args.format == "summary":
            cpu0 = next((b for b in program.blocks if b.kind == "CPU0"), None)
            contexts = [b.name for b in program.blocks if b.kind == "CONTEXT"]
            lines = [
                f"file: {input_path}",
                f"pool: {program.map_config.pool}",
                f"scale: {program.map_config.scale}",
                f"memory: {[(m.section, m.size) for m in (program.map_config.memory or [])]}",
                f"cpu0_stmts: {len(cpu0.stmts) if cpu0 else 0}",
                f"contexts: {contexts}",
                f"contracts: {list(result.contracts.keys()) if result else []}",
            ]
            rendered = "\n".join(lines)
        else:
            from io import StringIO
            import contextlib

            buf = StringIO()
            with contextlib.redirect_stdout(buf):
                pprint(program)
                if result is not None:
                    pprint(result.contracts)
            rendered = buf.getvalue().rstrip()

    if args.output:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())