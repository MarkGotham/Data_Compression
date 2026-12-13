#!/usr/bin/env python3
"""
List the third-party imports each notebook needs.
This follows local `implementations/` imports transitively,
and flag what Colab would need to install to run.
It also reports syntax warnings (e.g. invalid escape sequences) with notebook and cell.

Usage (from the repo root, Python 3.10+):  python tools/scan_imports.py [repo_root] [--strict]
  --strict  exit 1 if anything fails to parse
  (e.g. invalid escape sequences) or a local module is missing (for CI).
"""
import ast
import json
import sys
import warnings
from pathlib import Path

# Assumption: verify in a fresh Colab runtime with `pip list`; the image changes over time.
# (`pylab` ships inside matplotlib.)
COLAB_HAS = {
    "numpy", "scipy", "matplotlib", "pylab", "pandas", "skimage", "cv2", "PIL", "IPython", "sklearn"
}
# import name -> pip name, where they differ
PIP_NAME = {
    "skimage": "scikit-image",
    "cv2": "opencv-python",
    "PIL": "pillow",
    "sklearn": "scikit-learn",
    "pywt": "PyWavelets"
}


def code_cells(path: Path):
    """Yield (cell_index, source) for each code cell, with %magics and !shell lines removed."""
    nb = json.loads(path.read_text(encoding="utf-8"))
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] == "code":
            lines = [ln for ln in "".join(cell["source"]).splitlines()
                     if not ln.lstrip().startswith(("%", "!"))]
            yield i, "\n".join(lines)


def scan(root: Path):
    """Return ({notebook_name: (external_imports, unresolved_local)}, [problems])."""
    impl = root / "implementations"
    local = {p.stem for p in impl.glob("*.py")} - {"__init__"}
    problems, module_cache = [], {}

    def parse(src, label):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                tree = ast.parse(src, filename=label)
            except SyntaxError as e:
                problems.append(f"{label}: SyntaxError: {e.msg} (line {e.lineno})")
                return None
        for w in caught:
            problems.append(f"{label}, line {w.lineno}: {w.message}")
        return tree

    def imports_of(tree):
        names, loc = set(), set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                mod = (node.module or "").split(".")
                if node.level > 0 or mod[0] == "implementations":
                    # `from . import x`, `from implementations import x`, `from implementations.x import y`
                    if len(mod) > 1 and mod[0] == "implementations":
                        loc.add(mod[1])
                    else:
                        loc.update(a.name for a in node.names)
                else:
                    names.add(mod[0])
        loc |= names & local  # bare `import matrix_basics`
        names -= local | {"implementations", ""}
        return {n for n in names if n not in sys.stdlib_module_names}, loc

    def module_info(mod):
        if mod not in module_cache:
            f = impl / f"{mod}.py"
            tree = parse(f.read_text(encoding="utf-8"), str(f.relative_to(root)))
            module_cache[mod] = imports_of(tree) if tree else (set(), set())
        return module_cache[mod]

    results = {}
    for nb in sorted(root.glob("*.ipynb")):
        ext, locs = set(), set()
        for i, src in code_cells(nb):
            tree = parse(src, f"{nb.name} [cell {i}]")
            if tree:
                e, l = imports_of(tree)
                ext |= e
                locs |= l
        missing, seen, stack = set(), set(), list(locs)
        while stack:
            m = stack.pop()
            if m in seen:
                continue
            seen.add(m)
            if m not in local:
                missing.add(m)
                continue
            e, l = module_info(m)
            ext |= e
            stack.extend(l)
        results[nb.name] = (ext, missing)
    return results, problems


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strict = "--strict" in sys.argv
    root = Path(args[0] if args else ".")
    results, problems = scan(root)
    print("| Notebook | Third-party imports | Install on Colab |")
    print("|---|---|---|")
    for name, (ext, missing) in results.items():
        install = sorted(PIP_NAME.get(n, n) for n in ext - COLAB_HAS)
        note = f" (unresolved local: {', '.join(sorted(missing))})" if missing else ""
        print(f"| {name} | {', '.join(sorted(ext)) or '-'} | {', '.join(install) or 'nothing'}{note} |")
        if missing:
            problems.append(f"{name}: unresolved local module(s): {', '.join(sorted(missing))}")
    if problems:
        print("\nParse warnings/errors (for escape sequences, use raw strings: r'$\\lambda$'):")
        for p in problems:
            print(f"- {p}")
    if strict and problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
