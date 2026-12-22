from pathlib import Path
import subprocess
import sys

cases = sorted(Path("zsprograms/test_errors").glob("neg_*.zsp"))
if not cases:
    print("Geen neg_*.zsp cases gevonden")
    sys.exit(1)

failures = []
for case in cases:
    res = subprocess.run(
        [sys.executable, "compiler.py", str(case)],
        capture_output=True,
        text=True,
    )
    if res.returncode == 0:
        failures.append((case.name, "Ten onrechte geaccepteerd (returncode 0)"))
    else:
        print(f"[REJECTED OK] {case.name}")

if failures:
    print("\nOnverwachte successen:")
    for name, reason in failures:
        print(f"  - {name}: {reason}")
    sys.exit(1)