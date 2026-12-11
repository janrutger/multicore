# postmortem_debugger.py


class PostMortemDebugger:
    """Eenvoudige interactieve post-mortem inspector voor MMU en CPU's na HALT."""

    def __init__(self, mmu, cpus, default_start: int = 1024, default_count: int = 24) -> None:
        self.mmu = mmu
        self.cpus = cpus
        self.default_start = default_start
        self.default_count = default_count

    def dump(self, start: int, count: int, cpu_id: int = 0) -> None:
        count = max(1, count)
        end = start + count
        print(f"\n--- GEHEUGEN DUMP [{start} .. {end - 1}] (CPU {cpu_id}) ---")
        for addr in range(start, end):
            waarde = self.mmu.memRead(addr, cpu_id=cpu_id)
            print(f"Adres {addr:<5} | Waarde: {waarde:>10}")

    def cpus_summary(self) -> None:
        print("\n--- CPU OVERZICHT ---")
        for cpu in self.cpus:
            max_ctx = getattr(cpu, "max_contexts", 0)
            print(
                f"CPU {cpu.ID}: state={cpu.fsm_state} | PC={cpu.PC} | "
                f"vrije_cores={len(cpu.free_cores)}/32 | max_ctx={max_ctx}"
            )

    def run(self) -> None:
        print("\n[PostMortemDebugger] Typ 'q' om te stoppen, 'h' voor commando's.")
        self.dump(self.default_start, self.default_count, cpu_id=0)

        while True:
            try:
                raw = input("dbg> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nAfsluiten debugger.")
                break

            if not raw:
                continue

            parts = raw.split()
            cmd = parts[0].lower()

            if cmd in ("q", "quit", "exit"):
                break
            elif cmd in ("h", "help", "?"):
                print("Commando's:")
                print("  q              - verlaat debugger direct")
                print("  m <start> [n]  - dump geheugen vanaf <start> (standaard n=24 woorden)")
                print("  s [n]          - dump SHARED vanaf 1024 (n woorden)")
                print("  p [n]          - dump PRIVATE vanaf 2048 (n woorden)")
                print("  c              - toon korte CPU-status")
            elif cmd == "c":
                self.cpus_summary()
            elif cmd == "s":
                n = int(parts[1]) if len(parts) > 1 else self.default_count
                self.dump(1024, n, cpu_id=0)
            elif cmd == "p":
                n = int(parts[1]) if len(parts) > 1 else self.default_count
                self.dump(2048, n, cpu_id=0)
            elif cmd == "m":
                if len(parts) < 2:
                    print("Gebruik: m <start_adres> [aantal_woorden]")
                    continue
                try:
                    start = int(parts[1])
                    n = int(parts[2]) if len(parts) > 2 else self.default_count
                except ValueError:
                    print("Ongeldig getal.")
                    continue
                self.dump(start, n, cpu_id=0)
            else:
                print(f"Onbekend commando '{cmd}'. Typ 'q' om te stoppen of 'h' voor hulp.")