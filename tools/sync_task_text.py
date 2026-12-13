#!/usr/bin/env python3
"""
Keep the task text inside each notebook in sync with tasks/*.md (the single source of truth).

- First run: a code cell that is just `Markdown("./tasks/x.md")` (plus its import / comments)
  becomes a plain markdown cell holding that file's text. This renders on GitHub, needs no files at
  run time (so it also works on Colab before the repo is cloned), and cannot go stale.
- Later runs: every markdown cell with `synced_from` metadata is refreshed from its file.

Usage (from the repo root, Python 3.10+):  python tools/sync_task_text.py [repo_root] [--check]
  --check   change nothing; exit 1 if any notebook is out of sync (for CI).
"""
import copy
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import nbio  # noqa: E402

CALL = re.compile(r"""^Markdown\(\s*["']\./(tasks/[\w.\-]+\.md)["']\s*\)\s*(#.*)?$""")
IMPORT = "from IPython.display import Markdown"
BANNER = "<!-- Generated from {rel} by tools/sync_task_text.py. Edit that file, not this cell. -->\n\n"


def legacy_target(cell):
    """If a code cell only loads a task file with Markdown(), return its path (e.g. 'tasks/x.md')."""
    if cell["cell_type"] != "code":
        return None
    rel = None
    for line in nbio.source_text(cell).splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s == IMPORT:
            continue
        m = CALL.match(s)
        if m and rel is None:
            rel = m.group(1)
            continue
        return None
    return rel


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv
    root = Path(args[0] if args else ".")
    stale, errors = 0, 0

    for path in sorted(root.glob("*.ipynb")):
        nb, fmt, _raw = nbio.load(path)
        original = copy.deepcopy(nb)
        cells = nb["cells"]

        removed_import = False
        for i, cell in enumerate(cells):  # 1. convert legacy loader cells
            rel = legacy_target(cell)
            if rel:
                removed_import |= IMPORT in nbio.source_text(cell)
                cells[i] = {"cell_type": "markdown", "metadata": {"synced_from": rel}, "source": []}
        if removed_import and any("Markdown(" in nbio.source_text(c) for c in cells if c["cell_type"] == "code"):
            print(f"warning: {path.name} still calls Markdown() elsewhere, but its import was in a removed cell")

        for i, cell in enumerate(cells):  # 2. refresh managed cells from their files
            rel = cell.get("metadata", {}).get("synced_from") if cell["cell_type"] == "markdown" else None
            if not rel:
                continue
            src = root / rel
            if not src.exists():
                print(f"error: {path.name} [cell {i}] refers to missing file {rel}")
                errors += 1
                continue
            body = src.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
            nbio.set_source(cell, BANNER.format(rel=rel) + body)

        if nb != original:
            stale += 1
            print(f"{'out of sync' if check else 'updated'}: {path.name}")
            if not check:
                path.write_text(nbio.render(nb, fmt), encoding="utf-8")

    if errors or (check and stale):
        if check and stale:
            print(f"\n{stale} notebook(s) need `python tools/sync_task_text.py`")
        sys.exit(1)


if __name__ == "__main__":
    main()
