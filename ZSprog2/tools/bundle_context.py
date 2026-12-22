from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

SKIP_DIRS = {"__pycache__", ".git", "build", "WASTE", ".pytest_cache", ".mypy_cache"}
INCLUDE_EXTS = {".py", ".lark", ".md", ".zsp"}
MAX_BYTES_PER_FILE = 120_000


def iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix in INCLUDE_EXTS:
            files.append(path)
    return files


def git_diff(root: Path) -> str:
    try:
        res = subprocess.run(
            ["git", "diff", "--stat"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        stat = res.stdout.strip()
        diff = subprocess.run(
            ["git", "diff", "--unified=2"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        parts = []
        if stat:
            parts.append(f"### git diff --stat\n```text\n{stat}\n```")
        if diff.stdout.strip():
            parts.append(f"### git diff\n```diff\n{diff.stdout[:20_000]}\n```")
        return "\n\n".join(parts)
    except OSError:
        return ""


def main() -> None:
    ap = argparse.ArgumentParser(description="Bundel ZSprog2-bronbestanden voor context")
    ap.add_argument("--root", type=Path, default=Path("."), help="Map van ZSprog2")
    ap.add_argument("-o", "--out", type=Path, default=Path("build/zsprog2_bundle.md"))
    ap.add_argument("--with-diff", action="store_true", help="Voeg recente git diff toe")
    args = ap.parse_args()

    root = args.root.resolve()
    files = iter_files(root)

    chunks: list[str] = [
        "# ZSprog2 Context Bundle",
        "",
        "## Bestanden",
        *(f"- `{p.relative_to(root)}`" for p in files),
        "",
    ]

    if args.with_diff:
        diff_md = git_diff(root)
        if diff_md:
            chunks.extend(["## Recente wijzigingen", diff_md, ""])

    for path in files:
        rel = path.relative_to(root)
        raw = path.read_text(encoding="utf-8", errors="replace")
        truncated = False
        if len(raw.encode("utf-8")) > MAX_BYTES_PER_FILE:
            raw = raw[:MAX_BYTES_PER_FILE]
            truncated = True
        lang = path.suffix.lstrip(".") or "text"
        if lang == "lark":
            lang = "ebnf"
        chunks.append(f"## `{rel}`")
        if truncated:
            chunks.append("_(ingekort wegens grootte)_")
        chunks.append(f"```{lang}\n{raw.rstrip()}\n```\n")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(chunks), encoding="utf-8")
    print(f"Bundel geschreven naar {args.out} ({len(files)} bestanden)")


if __name__ == "__main__":
    main()