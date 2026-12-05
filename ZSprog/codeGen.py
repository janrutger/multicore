# codeGen.py
from dataclasses import dataclass
from transformer import (
    Program,
    Assign,
    IndexAssign,
    IndexRead,
    Poke,
    BinOp,
    Alloc,
    Free,
    HeapInit,
)
from assemblerV3 import assemble
from std_mem import StdMemEmitter

ALL_REGS = ("I", "A", "B", "C", "K", "L", "M", "X", "Y", "Z")
PAYLOAD_OFFSET = 3  # 3 headerwoorden in std_mem (+0 lock, +1 status, +2 size)


@dataclass
class VarEntry:
    name: str
    addr: int
    size: int = 1
    segment: str = "PRIVATE"
    kind: str = "scalar"  # "scalar" | "pointer" | "block"


class SymbolTable:
    def __init__(self) -> None:
        self._entries: dict[str, VarEntry] = {}

    def declare(
        self,
        name: str,
        addr: int,
        size: int = 1,
        segment: str = "PRIVATE",
        kind: str = "scalar",
    ) -> VarEntry:
        if name in self._entries:
            raise NameError(f"Variabele '{name}' is al gedeclareerd")
        entry = VarEntry(name=name, addr=addr, size=size, segment=segment, kind=kind)
        self._entries[name] = entry
        return entry

    def get(self, name: str) -> VarEntry:
        if name not in self._entries:
            raise NameError(f"Onbekende variabele '{name}'")
        return self._entries[name]


class TempPool:
    """Beheert herbruikbare tijdelijke woorden in het PRIVATE-segment."""

    def __init__(self, start_addr: int, end_addr: int) -> None:
        self._next_addr = start_addr
        self._end_addr = end_addr
        self._free_list: list[int] = []

    def acquire(self) -> int:
        if self._free_list:
            return self._free_list.pop()
        if self._next_addr > self._end_addr:
            raise MemoryError("PRIVATE-geheugenlimiet overschreden voor tijdelijke slots")
        addr = self._next_addr
        self._next_addr += 1
        return addr

    def release(self, addr: int) -> None:
        self._free_list.append(addr)


def _resolve_memory_bounds(program: Program) -> tuple[int, int, int, int]:
    """Geeft (shared_start, shared_end, private_start, private_end) op basis van MAP."""
    sizes = {entry.section.upper(): entry.size for entry in program.map_config.memory}
    prog_size = sizes.get("PROGRAM", 1024)
    shared_size = sizes.get("SHARED", 1024)
    private_size = sizes.get("PRIVATE", 512)

    shared_start = prog_size
    shared_end = shared_start + shared_size - 1
    private_start = prog_size + shared_size
    private_end = private_start + private_size - 1
    return shared_start, shared_end, private_start, private_end


def _emit_init_all_registers(lines: list[str]) -> None:
    """Initialiseert alle 10 architecturale registers op 0."""
    lines.append("; --- init all registers ---")
    for reg in ALL_REGS:
        lines.append(f"LDI {reg} 0")


def _pick_distinct_reg(preferred: str, forbidden: set[str]) -> str:
    if preferred not in forbidden:
        return preferred
    for cand in ("K", "L", "M", "X", "Y", "Z", "C", "B", "A"):
        if cand not in forbidden:
            return cand
    raise RuntimeError("Geen vrij scratch-register beschikbaar")


def _emit_compute_index_addr_in_i(
    base_name: str,
    index_expr: object,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempPool,
    lines: list[str],
) -> None:
    """
    Berekent het effectieve geheugenadres in register I:
    - Voor 'block': basisadres is entry.addr
    - Voor 'pointer': basisadres is inhoud op entry.addr + PAYLOAD_OFFSET
    - Daarna + index_expr
    """
    entry = symbols.get(base_name)
    if entry.kind == "block":
        lines.append(f"LDI I {entry.addr}")
    elif entry.kind == "pointer":
        lines.append(f"LDM I {entry.addr}")
        if PAYLOAD_OFFSET != 0:
            lines.append(f"LDI B {PAYLOAD_OFFSET}")
            lines.append("ADD I B")
    else:
        raise TypeError(
            f"Variabele '{base_name}' (kind={entry.kind}) ondersteunt geen indexering"
        )

    # Bewaar berekend basisadres in I rondom index-evaluatie als die complex is
    need_save_i = isinstance(index_expr, (BinOp, IndexRead, Alloc))
    saved_i_addr: int | None = None
    if need_save_i:
        saved_i_addr = temps.acquire()
        lines.append(f"STO I {saved_i_addr}")

    _emit_eval_expr(
        index_expr,
        target_reg="B",
        scratch_reg="C",
        symbols=symbols,
        heap=heap,
        temps=temps,
        lines=lines,
    )

    if saved_i_addr is not None:
        lines.append(f"LDM I {saved_i_addr}")
        temps.release(saved_i_addr)

    lines.append("ADD I B")


def _emit_load_into_reg(
    operand: object,
    reg: str,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempPool,
    lines: list[str],
) -> None:
    if isinstance(operand, int):
        lines.append(f"LDI {reg} {operand}")
    elif isinstance(operand, str):
        entry = symbols.get(operand)
        lines.append(f"LDM {reg} {entry.addr}")
    elif isinstance(operand, Alloc):
        if heap is None:
            raise RuntimeError("ALLOC gebruikt voordat HEAP(base, size) is aangeroepen")
        _emit_eval_expr(operand.size, "C", "B", symbols, heap, temps, lines)
        heap.emit_alloc(size_reg="C", out_reg=reg, lines=lines)
    elif isinstance(operand, IndexRead):
        _emit_compute_index_addr_in_i(
            base_name=operand.base,
            index_expr=operand.index,
            symbols=symbols,
            heap=heap,
            temps=temps,
            lines=lines,
        )
        lines.append(f"LDX {reg} 0")
    else:
        raise ValueError(f"Onbekende of nog niet ondersteunde operand: {operand!r}")


def _emit_eval_expr(
    expr: object,
    target_reg: str,
    scratch_reg: str,
    symbols: SymbolTable,
    heap: StdMemEmitter | None,
    temps: TempPool,
    lines: list[str],
) -> None:
    if isinstance(expr, (int, str, Alloc, IndexRead)):
        _emit_load_into_reg(expr, target_reg, symbols, heap, temps, lines)
        return

    if isinstance(expr, BinOp):
        # 1. Evalueer linkeroperand in target_reg en parkeer op temp-slot
        _emit_eval_expr(expr.left, target_reg, scratch_reg, symbols, heap, temps, lines)
        tmp_left = temps.acquire()
        lines.append(f"STO {target_reg} {tmp_left}")

        # 2. Kies een veilig register voor rechteroperand zodat target_reg niet botst
        rhs_reg = _pick_distinct_reg(scratch_reg, {target_reg})
        rhs_scratch = _pick_distinct_reg(scratch_reg, {target_reg, rhs_reg})
        _emit_eval_expr(expr.right, rhs_reg, rhs_scratch, symbols, heap, temps, lines)

        # 3. Haal linkeroperand terug in target_reg en pas operator toe
        lines.append(f"LDM {target_reg} {tmp_left}")
        temps.release(tmp_left)

        if expr.op == "+":
            lines.append(f"ADD {target_reg} {rhs_reg}")
        elif expr.op == "-":
            lines.append(f"SUB {target_reg} {rhs_reg}")
        else:
            raise ValueError(f"Operator '{expr.op}' wordt nog niet ondersteund")
        return

    raise ValueError(f"Expressietype wordt nog niet ondersteund: {expr!r}")


def generate_asm(program: Program) -> tuple[str, SymbolTable]:
    cpu0 = next((b for b in program.blocks if b.kind == "CPU0"), None)
    if cpu0 is None:
        raise ValueError("Geen CPU0-blok gevonden")

    shared_start, shared_end, priv_start, priv_end = _resolve_memory_bounds(program)
    symbols = SymbolTable()
    heap: StdMemEmitter | None = None
    next_priv_addr = priv_start
    next_shared_addr = shared_start
    lines: list[str] = ["; --- SternZ32 codegen ---"]

    _emit_init_all_registers(lines)

    # 1. Declaraties verwerken
    if cpu0.declare:
        for v in cpu0.declare.vars:
            is_block_reserve = v.target is None and isinstance(v.array_size, int)
            if is_block_reserve:
                size = v.array_size
                if size < 1:
                    raise ValueError(f"Blokgrootte voor '{v.name}' moet minimaal 1 zijn")
                if next_shared_addr + size - 1 > shared_end:
                    raise MemoryError(
                        f"SHARED-geheugenlimiet overschreden bij blok '{v.name}'"
                    )
                symbols.declare(
                    name=v.name,
                    addr=next_shared_addr,
                    size=size,
                    segment="SHARED",
                    kind="block",
                )
                next_shared_addr += size
                continue

            size = v.array_size if isinstance(v.array_size, int) else 1
            if next_priv_addr + size - 1 > priv_end:
                raise MemoryError(
                    f"PRIVATE-geheugenlimiet overschreden bij variabele '{v.name}'"
                )

            kind = "pointer" if v.name == "ptr" or v.name.endswith("_ptr") else "scalar"
            entry = symbols.declare(
                name=v.name,
                addr=next_priv_addr,
                size=size,
                segment="PRIVATE",
                kind=kind,
            )
            next_priv_addr += size

            if isinstance(v.target, int):
                lines.append(f"LDI A {v.target}")
                lines.append(f"STO A {entry.addr}")

    temps = TempPool(start_addr=next_priv_addr, end_addr=priv_end)

    # 2. Statements in CPU0 genereren
    for stmt in cpu0.stmts:
        if isinstance(stmt, HeapInit):
            if isinstance(stmt.base, str):
                base_entry = symbols.get(stmt.base)
                heap_base = base_entry.addr
                reserved_size = base_entry.size
            elif isinstance(stmt.base, int):
                heap_base = stmt.base
                reserved_size = None
            else:
                raise ValueError("Ongeldige base voor HEAP(base, size)")

            if not isinstance(stmt.size, int):
                raise ValueError("HEAP(base, size) verwacht momenteel een constante size")

            if reserved_size is not None and stmt.size > reserved_size:
                raise ValueError(
                    f"HEAP-grootte ({stmt.size}) is groter dan gereserveerd voor '{stmt.base}' ({reserved_size})"
                )

            if heap_base < shared_start or (heap_base + stmt.size - 1) > shared_end:
                raise MemoryError(
                    f"HEAP({heap_base}, {stmt.size}) valt buiten het SHARED-bereik ({shared_start}..{shared_end})"
                )

            heap = StdMemEmitter(heap_base=heap_base, heap_size=stmt.size)
            heap.emit_init(lines)

        elif isinstance(stmt, IndexAssign):
            tmp_val_addr = temps.acquire()
            _emit_eval_expr(
                stmt.value,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                lines=lines,
            )
            lines.append(f"STO A {tmp_val_addr}")
            _emit_compute_index_addr_in_i(
                base_name=stmt.target,
                index_expr=stmt.index,
                symbols=symbols,
                heap=heap,
                temps=temps,
                lines=lines,
            )
            lines.append(f"LDM A {tmp_val_addr}")
            lines.append("STX A 0")
            temps.release(tmp_val_addr)

        elif isinstance(stmt, Assign):
            target_entry = symbols.get(stmt.target)
            if isinstance(stmt.value, Alloc):
                target_entry.kind = "pointer"
            _emit_eval_expr(
                stmt.value,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                lines=lines,
            )
            lines.append(f"STO A {target_entry.addr}")

        elif isinstance(stmt, Poke):
            if isinstance(stmt.address, int):
                poke_addr = stmt.address
            elif isinstance(stmt.address, str):
                poke_addr = symbols.get(stmt.address).addr
            else:
                raise ValueError(
                    "POKE met een samengestelde expressie als adres vraagt nog indirecte adressering"
                )

            _emit_eval_expr(
                stmt.value,
                target_reg="A",
                scratch_reg="B",
                symbols=symbols,
                heap=heap,
                temps=temps,
                lines=lines,
            )
            lines.append(f"STO A {poke_addr}")

        elif isinstance(stmt, Free):
            if heap is None:
                raise RuntimeError("FREE gebruikt voordat HEAP(base, size) is aangeroepen")
            _emit_eval_expr(
                stmt.ptr,
                target_reg="B",
                scratch_reg="A",
                symbols=symbols,
                heap=heap,
                temps=temps,
                lines=lines,
            )
            heap.emit_free(ptr_reg="B", lines=lines)

    lines.append("HALT")
    return "\n".join(lines), symbols


if __name__ == "__main__":
    from pathlib import Path
    from parser import parse_file

    prog = parse_file("test.src")
    asm_code, sym_tab = generate_asm(prog)
    print("=== SYMBOL TABLE ===")
    for name, info in sym_tab._entries.items():
        print(f"  {name}: {info}")

    print("\n=== GENERATED ASM ===")
    print(asm_code)

    machine_code = assemble(asm_code)

    out_path = Path("firmware.bin")
    with out_path.open("w", encoding="utf-8") as f:
        for word in machine_code:
            f.write(f"{word}\n")

    print(f"\n=== FIRMWARE GESCHREVEN NAAR {out_path.resolve()} ({len(machine_code)} woorden) ===")