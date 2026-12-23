import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "codeGenV2"))

from parser import parse_file
from validate import validate_program
import layout
from print_layout import print_layout
from peephole import optimize_lines

try:
    from emit import emit_program
except ImportError:
    from emmit import emit_program  # fallback als het bestand nog emmit.py heet


def _load_assembler():
    try:
        from assemblerV3 import assemble
        return assemble
    except ImportError:
        sys.path.insert(0, str(ROOT.parent / "SternZ32A"))
        from assemblerV3 import assemble
        return assemble


def resolve_labels(lines: list[str]) -> tuple[list[str], dict[str, int], list[str]]:
    """
    Lost label-definities op naar instructie-indices (exclusief label-regels en lege regels).
    Geeft (instructies_met_commentaar, label_map, fouten).
    """
    label_map: dict[str, int] = {}
    raw_items: list[tuple[str, str]] = []
    errors: list[str] = []

    pc = 0
    for raw in lines:
        stripped = raw.strip()
        if not stripped or stripped.startswith(";"):
            continue
        if stripped.endswith(":"):
            lbl = stripped[:-1].strip()
            if lbl in label_map:
                errors.append(f"Dubbel label: {lbl}")
            label_map[lbl] = pc
            continue

        code_part, comment_part = (stripped.split(";", 1) + [""])[:2]
        code_part = code_part.strip()
        comment = f" ; {comment_part.strip()}" if comment_part.strip() else ""
        raw_items.append((code_part, comment))
        pc += 1

    resolved: list[str] = []
    branch_mnemonics = {
        "JMP", "JMPT", "JMPF", "SUCCES", "FAIL",
        "SYNC", "ALLSYNC", "CONTEXT", "RCONTEXT", "RBOOT", "JOIN",
    }

    for code_part, comment in raw_items:
        parts = code_part.split(None, 1)
        mnemonic = parts[0].upper()
        if mnemonic in branch_mnemonics and len(parts) == 2:
            target = parts[1].strip()
            if mnemonic in {"CONTEXT", "RCONTEXT"} and "," in target:
                reg_part, lbl_part = [p.strip() for p in target.split(",", 1)]
                if lbl_part in label_map:
                    code_part = f"{mnemonic} {reg_part}, {label_map[lbl_part]}"
                elif not lbl_part.lstrip("-").isdigit():
                    errors.append(f"Onbekend label '{lbl_part}' bij {mnemonic}")
            elif target in label_map:
                code_part = f"{mnemonic} {label_map[target]}"
            elif not target.lstrip("-").isdigit():
                errors.append(f"Onbekend label '{target}' bij {mnemonic}")
        resolved.append(f"    {code_part}{comment}")

    return resolved, label_map, errors


def compile_file(
    source_path: Path,
    out_asm: Path | None = None,
    use_peephole: bool = False,
    out_bin: Path | None = None,
    show_layout: bool = False,
    resolve_addr: bool = False,
    assemble_machine: bool = False,
) -> int:
    prog = parse_file(str(source_path))
    val = validate_program(prog)
    if not val.ok:
        print(f"[VALIDATE FOUT] {source_path}")
        for err in val.errors:
            print("  -", err)
        return 1

    lay = layout.build_layout(prog, val)
    if show_layout:
        print_layout(source_path.name, lay)
    if not lay.ok:
        print(f"[LAYOUT FOUT] {source_path}")
        for err in lay.errors:
            print("  -", err)
        return 1

    em = emit_program(prog, val, lay)
    for w in em.warnings:
        print(f"[WAARSCHUWING] {w}")
    if not em.ok:
        print(f"[EMIT FOUT] {source_path}")
        for err in em.errors:
            print("  -", err)
        return 1
    
    asm_lines = em.lines
    if use_peephole:
        asm_lines, peep_stats = optimize_lines(asm_lines)
        noop = getattr(peep_stats, "removed_noop_moves", 0)
        folded = getattr(peep_stats, "folded_frame_base_to_ld", 0)
        dedup_fb = getattr(peep_stats, "removed_redundant_frame_base", 0)
        stx_ldx = getattr(peep_stats, "forwarded_store_to_load", 0)
        zero = getattr(peep_stats, "removed_redundant_zero", 0)
        addi_k = getattr(peep_stats, "folded_add_k_to_addi", 0)
        print(
            f"\n[PEEPHOLE] {peep_stats.total_removed} acties "
            f"(passes={peep_stats.passes}, "
            f"noop={noop}, "
            f"fold_fb={folded}, "
            f"dedup_fb={dedup_fb}, "
            f"stx->ldx={stx_ldx}, "
            f"zero={zero}, "
            f"addi_k={addi_k})"
        )

    final_lines = asm_lines
    if resolve_addr:
        final_lines, label_map, lbl_errors = resolve_labels(asm_lines)
        if lbl_errors:
            print(f"[LABEL FOUT] {source_path}")
            for err in lbl_errors:
                print("  -", err)
            return 1
        

        print(f"\nGevonden labels ({len(label_map)}):")
        items = sorted(label_map.items(), key=lambda kv: kv[1])
        cols = 3
        col_w = max((len(f"{name}@{addr}") for name, addr in items), default=0) + 3
        for i in range(0, len(items), cols):
            row = "".join(f"{name}@{addr}".ljust(col_w) for name, addr in items[i : i + cols])
            print(f"  {row.rstrip()}")

    output_text = "\n".join(final_lines) + "\n"

    machine_code: list[int] | None = None
    if assemble_machine or out_bin is not None:
        assemble = _load_assembler()
        try:
            machine_code = assemble(output_text)
        except SyntaxError as exc:
            print(f"[ASSEMBLE FOUT] {source_path}: {exc}")
            return 1

        if assemble_machine:
            print(
                f"Machinecode ({len(machine_code)} woorden): "
                f"{machine_code[:12]}{' ...' if len(machine_code) > 12 else ''}"
            )

    if out_bin is not None and machine_code is not None:
        instr_count = sum(
            1
            for raw in output_text.splitlines()
            if (s := raw.split(";", 1)[0].strip()) and not s.endswith(":")
        )
        if len(machine_code) != instr_count:
            print(
                f"[WAARSCHUWING] Woordtelling wijkt af: "
                f"{len(machine_code)} words vs {instr_count} ASM-instructies"
            )

        out_bin.parent.mkdir(parents=True, exist_ok=True)
        payload = "\n".join(str(word) for word in machine_code) + ("\n" if machine_code else "")
        out_bin.write_text(payload, encoding="utf-8")
        print(f"Firmware geschreven naar {out_bin} ({len(machine_code)} regels)")

    if out_asm is not None:
        out_asm.parent.mkdir(parents=True, exist_ok=True)
        out_asm.write_text(output_text, encoding="utf-8")
        print(f"Geschreven naar {out_asm} ({len(final_lines)} regels)")
    elif out_bin is None:
        print(f"\n=== ASM: {source_path.name} ===")
        print(output_text)

    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Compileer een .zsp bestand via validate -> layout -> emit")
    ap.add_argument("source", type=Path, help="Pad naar .zsp bestand (bijv. zsprograms/test2.zsp)")
    ap.add_argument("-o", "--out", type=Path, default=None, help="Schrijf assembly naar bestand")
    ap.add_argument("-b", "--bin", type=Path, default=None, help="Schrijf firmware (1 machinewoord per regel)")
    ap.add_argument("--layout", action="store_true", help="Print pretty layout-tabel")
    ap.add_argument("--resolve-labels", action="store_true", help="Vervang spronglabels door numerieke PC-adressen")
    ap.add_argument("--assemble", action="store_true", help="Assembleer output met assemblerV3.assemble()")
    ap.add_argument(
        "--peephole",
        action="store_true",
        help="Voer lokale peephole-optimalisatie uit vóór label-resolutie",
    )

    args = ap.parse_args()
    return compile_file(
        source_path=args.source,
        out_asm=args.out,
        out_bin=args.bin,
        show_layout=args.layout,
        resolve_addr=args.resolve_labels,
        assemble_machine=args.assemble,
        use_peephole=args.peephole,
    )


if __name__ == "__main__":
    raise SystemExit(main())