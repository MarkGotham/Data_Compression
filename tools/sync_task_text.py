#!/usr/bin/env python3
"""Refresh only Markdown cells with synced_from metadata."""
import argparse
import re
from pathlib import Path

import nbio

BANNER = "<!-- Generated from {rel} by tools/sync_task_text.py. Edit that file, not this cell. -->\n\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path("."))
    parser.add_argument("--check", action="store_true", help="Report stale cells without writing files.")
    args = parser.parse_args()
    stale = errors = 0

    for path in sorted(args.root.glob("*.ipynb")):
        nb, fmt, _ = nbio.load(path)
        changed = False
        for i, cell in enumerate(nb["cells"]):
            if cell["cell_type"] != "markdown" or "synced_from" not in cell.get("metadata", {}):
                continue
            rel = cell["metadata"]["synced_from"]
            if not isinstance(rel, str) or not re.fullmatch(r"tasks/[^/]+\.md", rel):
                print(f"error: {path.name} [cell {i}] expected tasks/*.md, got {rel!r}")
                errors += 1
                continue
            src = args.root / rel
            if not src.is_file():
                print(f"error: {path.name} [cell {i}] refers to missing file {rel}")
                errors += 1
                continue
            text = BANNER.format(rel=rel) + src.read_text(encoding="utf-8").rstrip("\n")
            if nbio.source_text(cell) != text:
                nbio.set_source(cell, text)
                changed = True

        if changed:
            stale += 1
            print(f"{'out of sync' if args.check else 'updated'}: {path.name}")
            if not args.check:
                path.write_text(nbio.render(nb, fmt), encoding="utf-8")

    if args.check and stale:
        print(f"\n{stale} notebook(s) need `python tools/sync_task_text.py`")
    if errors or (args.check and stale):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
