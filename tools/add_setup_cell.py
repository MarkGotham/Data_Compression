#!/usr/bin/env python3
"""
Insert (or refresh) a "Colab setup" cell as the first code cell of every root-level notebook.
The EXTRAS list in each cell is computed from the notebook's real imports (see scan_imports.py),
so re-running this after changes keeps the cells in sync. Safe to re-run.

Usage (from the repo root, Python 3.10+):  python tools/add_setup_cell.py [repo_root] [--dry-run]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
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
    dry = "--dry-run" in sys.argv
    root = Path(args[0] if args else ".")
    results, _ = si.scan(root)

    for name, (ext, _missing) in results.items():
        path = root / name
        raw = path.read_text(encoding="utf-8")
        # Preserve the file's existing JSON formatting to keep git diffs small.
        second = raw.split("\n", 2)[1] if raw.count("\n") > 1 else ""
        indent = len(second) - len(second.lstrip()) or 1
        ascii_escapes = "\\u" in raw
        nb = json.loads(raw)
        cells = nb["cells"]

        source = setup_source(ext).splitlines(keepends=True)
        existing = [c for c in cells if TAG in c.get("metadata", {}).get("tags", [])]
        if existing:
            existing[0]["source"] = source
        else:
            cell = {"cell_type": "code", "execution_count": None,
                    "metadata": {"tags": [TAG]}, "outputs": [], "source": source}
            cells.insert(1 if cells and cells[0]["cell_type"] == "markdown" else 0, cell)

        out = json.dumps(nb, indent=indent, ensure_ascii=ascii_escapes)
        if raw.endswith("\n"):
            out += "\n"
        if out != raw:
            print(f"{'would update' if dry else 'updated'}: {name}  (extras: {sorted(ext - si.COLAB_HAS) or 'none'})")
            if not dry:
                path.write_text(out, encoding="utf-8")


if __name__ == "__main__":
    main()
