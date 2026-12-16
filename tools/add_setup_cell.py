#!/usr/bin/env python3
"""
Insert (or refresh) a "Colab setup" cell as the first code cell of every root-level notebook.
The EXTRAS list in each cell is computed from the notebook's real imports
(see scan_imports.py),
so re-running this after changes keeps the cells in sync.
Safe to re-run.

Usage (from the repo root, Python 3.10+):
    python tools/add_setup_cell.py [repo_root] [--check]

Options:
  --check    change nothing; exit 1 if any notebook is out of date (for CI)
  --dry-run  an alias for the same
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import nbio  # noqa: E402
import scan_imports as si  # noqa: E402

REPO_URL = "https://github.com/MarkGotham/Data_Compression"
TAG = "setup"

TEMPLATE = '''# Setup: on Colab, fetch the repo files and install anything this notebook needs that Colab lacks.
# (Does nothing when run locally.)
import importlib.util, os, subprocess, sys

EXTRAS = {extras}  # import name -> pip name

if "google.colab" in sys.modules:
    if not os.path.isdir("implementations"):
        if not os.path.isdir("Data_Compression"):
            subprocess.run(["git", "clone", "--depth", "1", "-q",
                            "{url}"], check=True)
        os.chdir("Data_Compression")
    missing = [pip for mod, pip in EXTRAS.items() if importlib.util.find_spec(mod) is None]
    if missing:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", *missing], check=True)
'''


def setup_source(ext):
    extras = {n: si.PIP_NAME.get(n, n) for n in sorted(ext - si.COLAB_HAS)}
    return TEMPLATE.format(extras=json.dumps(extras), url=REPO_URL)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv or "--dry-run" in sys.argv
    root = Path(args[0] if args else ".")
    results, _ = si.scan(root)
    stale = 0

    for name, (ext, _missing) in results.items():
        path = root / name
        nb, fmt, raw = nbio.load(path)
        original = copy.deepcopy(nb)
        cells = nb["cells"]
        text = setup_source(ext)

        existing = [c for c in cells if TAG in c.get("metadata", {}).get("tags", [])]
        if not existing:
            # A notebook editor may have dropped the tag from an otherwise intact setup cell.
            for cell in cells:
                if cell["cell_type"] == "code" and nbio.source_text(cell).strip() == text.strip():
                    cell.setdefault("metadata", {}).setdefault("tags", []).append(TAG)
                    existing.append(cell)
                    break
        if existing:
            nbio.set_source(existing[0], text)
        else:
            cell = {"cell_type": "code", "execution_count": None,
                    "metadata": {"tags": [TAG]}, "outputs": [], "source": []}
            nbio.set_source(cell, text)
            cells.insert(1 if cells and cells[0]["cell_type"] == "markdown" else 0, cell)

        if nb != original:
            stale += 1
            print(f"{'out of date' if check else 'updated'}: {name}  (extras: {sorted(ext - si.COLAB_HAS) or 'none'})")
            if not check:
                path.write_text(nbio.render(nb, fmt), encoding="utf-8")

    if check and stale:
        print(f"\n{stale} notebook(s) need `python tools/add_setup_cell.py`")
        sys.exit(1)


if __name__ == "__main__":
    main()
