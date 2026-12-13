"""
Shared notebook IO.

Read and write notebooks while preserving their existing JSON formatting (keeps git diffs small).
"""
import json
import re
from pathlib import Path

# A real unicode escape (\uXXXX preceded by an even number of backslashes), not LaTeX like \\underline.
_UNICODE_ESCAPE = re.compile(r"(?<!\\)(?:\\\\)*\\u[0-9a-fA-F]{4}")


def load(path):
    """Return (notebook dict, formatting dict, raw text)."""
    raw = Path(path).read_text(encoding="utf-8")
    parts = raw.split("\n", 2)
    second = parts[1] if len(parts) > 1 else ""
    fmt = {
        "indent": len(second) - len(second.lstrip()) or 1,
        "ensure_ascii": bool(_UNICODE_ESCAPE.search(raw)),
        "trailing_newline": raw.endswith("\n"),
    }
    return json.loads(raw), fmt, raw


def render(nb, fmt):
    out = json.dumps(nb, indent=fmt["indent"], ensure_ascii=fmt["ensure_ascii"])
    return out + "\n" if fmt["trailing_newline"] else out


def source_text(cell):
    src = cell["source"]
    return src if isinstance(src, str) else "".join(src)


def set_source(cell, text):
    """Store text as a list of lines (the usual notebook convention)."""
    cell["source"] = text.splitlines(keepends=True)
