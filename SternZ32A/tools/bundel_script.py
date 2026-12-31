from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

SKIP_DIRS = {
    "__pycache__",
    ".git",
    "build",
    "docs",
    "archive",
    "WASTE",
    "OLD-FILES",
    ".pytest_cache",
    ".mypy_cache",
}
SKIP_FILES = set[str]()
DEFAULT_EXTS = {".py", ".lark", ".zsp", ".zs", ".txt", ".md"}
MAX_BYTES_PER_FILE = 120_000


def iter_files(root: Path, include_exts: set[str], excludes: set[str]) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        rel_str = path.relative_to(root).as_posix()
        if path.name in SKIP_FILES or rel_str in excludes:
            continue
        if path.is_file() and path.suffix in include_exts:
            files.append(path)
    return files


def git_diff(root: Path) -> str:
    try:
        top_res = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if top_res.returncode != 0 or not top_res.stdout.strip():
            return ""
        repo_root = Path(top_res.stdout.strip()).resolve()
        try:
            rel_root = root.relative_to(repo_root).as_posix()
        except ValueError:
            rel_root = "."
        pathspec = [] if rel_root in ("", ".") else ["--", rel_root]

        status_res = subprocess.run(
            ["git", "status", "--short", *pathspec],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
        stat_res = subprocess.run(
            ["git", "diff", "HEAD", "--stat", *pathspec],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
        diff_res = subprocess.run(
            ["git", "diff", "HEAD", "--unified=2", *pathspec],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )

        parts: list[str] = []
        if status_res.stdout.strip():
            parts.append(f"### git status --short\n```text\n{status_res.stdout.strip()}\n```")
        if stat_res.stdout.strip():
            parts.append(f"### git diff HEAD --stat\n```text\n{stat_res.stdout.strip()}\n```")
        if diff_res.stdout.strip():
            parts.append(f"### git diff HEAD\n```diff\n{diff_res.stdout[:20_000]}\n```")
        return "\n\n".join(parts)
    except OSError:
        return ""


def _fence_lang(path: Path) -> str:
    ext = path.suffix.lstrip(".").lower()
    mapping = {
        "lark": "ebnf",
        "md": "markdown",
        "zsp": "text",
        "zs": "text",
        "txt": "text",
    }
    return mapping.get(ext, ext or "text")


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Bundel SternZ32 virtuele hardware-bestanden tot een Markdown contextbundel"
    )
    ap.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "SternZ32A",
        help="Map van SternZ32 (standaard: ../SternZ32A)",
    )
    ap.add_argument(
        "-o",
        "--out",
        type=Path,
        default=Path("build/sternz32_bundle.md"),
        help="Uitvoerbestand (standaard: build/sternz32_bundle.md)",
    )
    ap.add_argument(
        "--ext",
        action="append",
        default=[],
        help="Extra extensie om mee te nemen (bijv. --ext .json)",
    )
    ap.add_argument(
        "--no-md",
        action="store_true",
        help="Sluit Markdown-bestanden uit",
    )
    ap.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Relatief pad om uit te sluiten (meerdere keren te gebruiken)",
    )
    ap.add_argument(
        "--max-bytes",
        type=int,
        default=MAX_BYTES_PER_FILE,
        help="Max bytes per bestand vóór afkappen (standaard: 120000)",
    )
    ap.add_argument(
        "--with-diff",
        action="store_true",
        help="Voeg recente git status/diff binnen --root toe",
    )
    args = ap.parse_args()

    root = args.root.resolve()
    if not root.exists():
        raise SystemExit(f"Doelmap bestaat niet: {root}")

    include_exts = set(DEFAULT_EXTS)
    if args.no_md:
        include_exts.discard(".md")
    for ext in args.ext:
        include_exts.add(ext if ext.startswith(".") else f".{ext}")

    excludes = {p.replace("\\", "/").lstrip("./") for p in args.exclude}
    files = iter_files(root, include_exts, excludes)

    chunks: list[str] = [
        "# SternZ32 Context Bundle",
        "",
        f"Root: `{root}`",
        "",
        "## Bestanden",
        *(f"- `{p.relative_to(root).as_posix()}`" for p in files),
        "",
    ]

    if args.with_diff:
        diff_md = git_diff(root)
        if diff_md:
            chunks.extend(["## Recente wijzigingen", diff_md, ""])

    for path in files:
        rel = path.relative_to(root).as_posix()
        raw = path.read_text(encoding="utf-8", errors="replace")
        truncated = False
        encoded = raw.encode("utf-8")
        if len(encoded) > args.max_bytes:
            raw = encoded[: args.max_bytes].decode("utf-8", errors="ignore")
            truncated = True
        lang = _fence_lang(path)
        chunks.append(f"## `{rel}`")
        if truncated:
            chunks.append("_(ingekort wegens grootte)_")
        chunks.append(f"```{lang}\n{raw.rstrip()}\n```\n")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(chunks), encoding="utf-8")
    print(f"Bundel geschreven naar {args.out} ({len(files)} bestanden)")


if __name__ == "__main__":
    main()