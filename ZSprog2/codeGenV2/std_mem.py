# std_mem.py

class PrivateSlotEmitter:
    """Genereert inline STERN-assembly voor PRIVATE slot-beheer (3 slots, 4-woorden header)."""

    HEADER_SIZE = 4
    MAX_SLOTS = 3

    def __init__(self, priv_start: int, pool_size: int) -> None:
        if pool_size < 1:
            raise ValueError("pool_size moet minimaal 1 zijn")
        self.priv_start = priv_start
        self.pool_size = pool_size
        self.slots_base_start = priv_start + self.HEADER_SIZE
        self._label_seq = 0

    def _next_id(self) -> int:
        val = self._label_seq
        self._label_seq += 1
        return val

    def emit_slot_claim(
        self,
        out_base_reg: str = "A",
        out_slot_reg: str = "B",
        lines: list[str] | None = None,
    ) -> list[str]:
        """
        Zoekt het eerste vrije slot (0..2), markeert het als bezet (1) en schrijft:
        - `out_base_reg`: startadres van het slot (`priv_start + 4 + slot_nr * pool_size`), of 0 als vol
        - `out_slot_reg`: toegewezen `slot_nr` (0..2), of 0 bij vol
        Gebruikt tijdelijk: I, A, B, C.
        """
        if out_base_reg == out_slot_reg:
            raise ValueError("out_base_reg en out_slot_reg moeten verschillende registers zijn")
        if lines is None:
            lines = []

        uid = self._next_id()
        lock_addr = self.priv_start
        status_base = self.priv_start + 1

        lines.extend([
            f"; --- slot_claim (id={uid}, priv_start={self.priv_start}, pool={self.pool_size}) ---",
            "LDI C 0",
            f"_slot_claim_lock_{uid}:",
            f"LOCK {lock_addr}",
            f"FAIL _slot_claim_lock_{uid}",
            f"_slot_claim_loop_{uid}:",
            f"LDI I {status_base}",
            "ADD I C",
            "LDX A 0",
            "TSTZ A",
            f"JMPT _slot_claim_found_{uid}",
            "INC C",
            f"LDI A {self.MAX_SLOTS}",
            "TSTE C A",
            f"JMPT _slot_claim_full_{uid}",
            f"JMP _slot_claim_loop_{uid}",
            f"_slot_claim_found_{uid}:",
            f"LDI I {status_base}",
            "ADD I C",
            "LDI A 1",
            "STX A 0",
            # Bereken basisadres in A: slots_base_start + C * pool_size
            f"LDI A {self.slots_base_start}",
            "LDI B 0",
            f"_slot_claim_mul_{uid}:",
            "TSTE B C",
            f"JMPT _slot_claim_done_{uid}",
            f"LDI I {self.pool_size}",
            "ADD A I",
            "INC B",
            f"JMP _slot_claim_mul_{uid}",
            f"_slot_claim_done_{uid}:",
            f"UNLOCK {lock_addr}",
        ])

        if out_base_reg == "C" and out_slot_reg == "A":
            lines.append("LD B A")
            lines.append("LD A C")
            lines.append("LD C B")
        elif out_slot_reg == "A":
            if out_base_reg != "A":
                lines.append(f"LD {out_base_reg} A")
            lines.append("LD A C")
        else:
            if out_slot_reg != "C":
                lines.append(f"LD {out_slot_reg} C")
            if out_base_reg != "A":
                lines.append(f"LD {out_base_reg} A")

        lines.extend([
            f"JMP _slot_claim_exit_{uid}",
            f"_slot_claim_full_{uid}:",
            f"UNLOCK {lock_addr}",
            f"LDI {out_base_reg} 0",
            f"LDI {out_slot_reg} 0",
            f"_slot_claim_exit_{uid}:",
        ])
        return lines

    def emit_slot_release(
        self,
        slot_reg: str = "B",
        lines: list[str] | None = None,
    ) -> list[str]:
        """
        Geeft slot `slot_reg` (0..2) weer vrij (zet statuswoord op `priv_start + 1 + slot_nr` op 0).
        Gebruikt tijdelijk: I, A.
        """
        if lines is None:
            lines = []

        uid = self._next_id()
        lock_addr = self.priv_start
        status_base = self.priv_start + 1

        lines.extend([
            f"; --- slot_release (id={uid}, priv_start={self.priv_start}) ---",
            f"_slot_release_lock_{uid}:",
            f"LOCK {lock_addr}",
            f"FAIL _slot_release_lock_{uid}",
            f"LDI I {status_base}",
            f"ADD I {slot_reg}",
            "LDI A 0",
            "STX A 0",
            f"UNLOCK {lock_addr}",
        ])
        return lines


class StdMemEmitter:
    """Genereert inline STERN-assembly voor de std_mem heap-library in SHARED RAM."""

    def __init__(self, heap_base: int, heap_size: int) -> None:
        if heap_size < 8:
            raise ValueError(f"Heap te klein ({heap_size} woorden); minimaal 8 nodig")
        self.heap_base = heap_base
        self.heap_size = heap_size
        self._label_seq = 0

    def _next_id(self) -> int:
        val = self._label_seq
        self._label_seq += 1
        return val

    def emit_init(self, lines: list[str]) -> None:
        """Initialiseert de heap-header aan het begin van CPU0."""
        usable_size = self.heap_size - 3
        bumper_start = self.heap_base + 3

        lines.extend([
            f"; --- std_mem: heap_init (base={self.heap_base}, size={self.heap_size}) ---",
            f"LDI I {self.heap_base}",
            "LDI A 0",
            "STX A 0",
            f"LDI A {usable_size}",
            "STX A 1",
            f"LDI A {bumper_start}",
            "STX A 2",
        ])

    def emit_alloc(self, size_reg: str, out_reg: str, lines: list[str]) -> None:
        """
        Alloceert `size_reg` woorden op de SHARED heap.
        Zet het startadres van het object in `out_reg` (of 0 bij out-of-memory).
        Gebruikt registers: I, A, B, C (waarbij `size_reg` en `out_reg` behouden/gevuld worden).
        """
        uid = self._next_id()
        base = self.heap_base
        heap_end = base + self.heap_size

        lines.extend([
            f"; --- std_mem: ALLOC (id={uid}) ---",
            f"LD C {size_reg}",
            f"_alloc_lock_{uid}:",
            f"LOCK {base}",
            f"FAIL _alloc_lock_{uid}",
            f"LDI B {base + 3}",
            f"_alloc_scan_{uid}:",
            f"LDI I {base}",
            "LDX A 2",
            f"TSTE B A",
            f"JMPT _alloc_bump_{uid}",
            f"TSTG B A",
            f"JMPT _alloc_bump_{uid}",
            "LD I B",
            "LDX A 1",
            "TSTZ A",
            f"JMPT _alloc_check_{uid}",
            f"JMP _alloc_next_{uid}",
            f"_alloc_check_{uid}:",
            "LD I B",
            "LDX A 2",
            "TSTG C A",
            f"JMPT _alloc_next_{uid}",
            "LDI A 1",
            "STX A 1",
            "LD A B",
            f"JMP _alloc_ok_{uid}",
            f"_alloc_next_{uid}:",
            "LD I B",
            "LDX A 2",
            "ADDI A 3",
            "ADD B A",
            f"JMP _alloc_scan_{uid}",
            f"_alloc_bump_{uid}:",
            "LD A B",
            "ADD B C",
            "ADDI B 3",
            f"LDI I {heap_end}",
            "TSTG B I",
            f"JMPT _alloc_fail_{uid}",
            f"LDI I {base}",
            "STX B 2",
            "LD I A",
            "LDI B 0",
            "STX B 0",
            "LDI B 1",
            "STX B 1",
            "STX C 2",
            f"_alloc_ok_{uid}:",
            f"UNLOCK {base}",
            f"LD {out_reg} A",
            f"JMP _alloc_done_{uid}",
            f"_alloc_fail_{uid}:",
            f"UNLOCK {base}",
            f"LDI {out_reg} 0",
            f"_alloc_done_{uid}:",
        ])

    def emit_free(self, ptr_reg: str, lines: list[str]) -> None:
        """Geeft een eerder gealloceerd blok in `ptr_reg` vrij (Status = 0)."""
        uid = self._next_id()
        base = self.heap_base

        lines.extend([
            f"; --- std_mem: FREE (id={uid}) ---",
            f"_free_base_{uid}:",
            f"LOCK {base}",
            f"FAIL _free_base_{uid}",
            f"_free_obj_{uid}:",
            f"LOCKP {ptr_reg}",
            f"FAIL _free_obj_{uid}",
            f"LD I {ptr_reg}",
            "LDI A 0",
            "STX A 1",
            f"UNLOCKP {ptr_reg}",
            f"UNLOCK {base}",
        ])