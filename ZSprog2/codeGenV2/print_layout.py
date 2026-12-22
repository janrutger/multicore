import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "codeGenV2"))

from parser import parse_file
from validate import validate_program
import layout


def print_layout(name: str, lay: layout.LayoutResult) -> None:
    status = "OK" if lay.ok else "FOUT"
    print(f"\n=== {name} [{status}] ===")
    print(f"POOL: {lay.pool_size} | SCALE: {lay.scale}")

    if lay.errors:
        print("Fouten:", "; ".join(lay.errors))
    if lay.warnings:
        print("Waarschuwingen:", "; ".join(lay.warnings))

    if lay.segments:
        print("\nSegmenten:")
        print(f"  {'SECTIE':<10} {'BASE':>6} {'SIZE':>6} {'END':>6}")
        for seg in lay.segments.values():
            print(f"  {seg.section:<10} {seg.base:>6} {seg.size:>6} {seg.end:>6}")

    if lay.structs:
        print("\nStructs:")
        for st in lay.structs.values():
            velden = ", ".join(f"{k}+{v}" for k, v in st.field_offsets.items())
            print(f"  {st.name} (size={st.size}): {velden}")

    if lay.cpu0_slots:
        shared = lay.segments.get("SHARED")
        shared_base = shared.base if shared is not None else None
        priv_slots = [s for s in lay.cpu0_slots.values() if getattr(s, "storage", "SHARED") == "PRIVATE_FRAME"]
        shared_slots = [s for s in lay.cpu0_slots.values() if getattr(s, "storage", "SHARED") != "PRIVATE_FRAME"]

        if priv_slots:
            print("\nCPU0 PRIVATE frame (basis X):")
            print(f"  {'NAAM':<12} {'KIND':<8} {'FRAME_OFF':<11} {'SIZE':>4} {'HEAP':>6} {'STRUCT'}")
            for slot in priv_slots:
                rel = f"+{slot.offset}"
                heap = "-" if slot.heap_size is None else str(slot.heap_size)
                st = slot.struct_type or "-"
                print(f"  {slot.name:<12} {slot.kind:<8} {rel:<11} {slot.size:>4} {heap:>6} {st}")

        if shared_slots:
            print("\nCPU0 SHARED slots:")
            print(f"  {'NAAM':<12} {'KIND':<8} {'REL':<11} {'ADDR':<13} {'HEAP':>6} {'STRUCT'}")
            for slot in shared_slots:
                rel = f"{slot.offset}..{slot.offset + slot.size}"
                if shared_base is not None:
                    a0 = shared_base + slot.offset
                    addr = f"{a0}..{a0 + slot.size}"
                else:
                    addr = "-"
                heap = "-" if slot.heap_size is None else str(slot.heap_size)
                st = slot.struct_type or "-"
                print(f"  {slot.name:<12} {slot.kind:<8} {rel:<11} {addr:<13} {heap:>6} {st}")
            
    if lay.context_slots:
        print("\nContext locals:")
        for ctx_name, slots in lay.context_slots.items():
            items = ", ".join(f"{s.name}@{s.offset}({s.size})" for s in slots.values())
            print(f"  {ctx_name}: {items or '(geen)'}")

    if lay.contracts:
        print("\nContracten:")
        for ctx_name, c in lay.contracts.items():
            velden = ", ".join(sorted(c.fields_used)) or "-"
            idx = ", ".join(sorted(c.indexed_fields_used)) or "-"
            print(f"  {ctx_name}: {c.tag} (struct={c.struct_name or '-'}, velden={velden}, idx={idx})")


def main() -> None:
    for name in ("test1.zsp", "test2.zsp", "test3.zsp"):
        path = ROOT / "zsprograms" / name
        prog = parse_file(str(path))
        val = validate_program(prog)
        lay = layout.build_layout(prog, val)
        print_layout(name, lay)


if __name__ == "__main__":
    main()