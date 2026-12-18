from pathlib import Path
import sys
from assemblerV3 import assemble

src = Path(sys.argv[1])
out = Path(sys.argv[2] if len(sys.argv) > 2 else "firmware.bin")

words = assemble(src.read_text(encoding="utf-8"))
out.write_text("\n".join(str(w) for w in words) + "\n", encoding="utf-8")
print(f"{len(words)} woorden -> {out}")