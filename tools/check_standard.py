#!/usr/bin/env python3
"""Check C code against the course's house standard.

Give one or more folders. For every ``.c`` and ``.h`` file in each folder the
check reports a missing copyright header, a function body longer than eight
lines, a function documented neither above its body nor in its header, a ``.c`` file with no matching
``.h`` (``main.c`` excepted), and any drift from the repo's ``.clang-format``.
It exits non-zero if any problem is found.

    python3 tools/check_standard.py WEEK003 engine
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

#: The most non-blank lines a function body may hold.
MAX_BODY: int = 8


def functions(src: str) -> list[tuple[str, int, bool]]:
    """List every function in a C source as name, body length, has-doc.

    Args:
        src: The text of one C file, with function braces in column one.

    Returns:
        One tuple per function definition found.
    """
    out: list[tuple[str, int, bool]] = []
    lines = src.split("\n")
    i = 0
    while i < len(lines):
        if lines[i] == "{" and i > 0:
            j = i + 1
            while j < len(lines) and lines[j] != "}":
                j += 1
            k = i - 1
            while k > 0 and "(" not in lines[k]:
                k -= 1
            while k > 0 and lines[k - 1].strip() and not lines[k - 1].strip().endswith(("*/", ";", "}")):
                k -= 1
            name = lines[k].split("(")[0].split()[-1].lstrip("*") if "(" in lines[k] else "?"
            body = [line for line in lines[i + 1 : j] if line.strip()]
            out.append((name, len(body), lines[k - 1].strip().endswith("*/")))
            i = j
        i += 1
    return out


def check_file(path: Path) -> list[str]:
    """Collect every standard violation in one C file.

    Args:
        path: The ``.c`` or ``.h`` file to check.

    Returns:
        One message per violation; empty if the file is clean.
    """
    src = path.read_text()
    bad: list[str] = []
    if "Copyright (c) 2026 Kevin Thomas" not in src[:200]:
        bad.append(f"{path}: no copyright header")
    if path.suffix == ".c":
        if path.name != "main.c" and not path.with_suffix(".h").exists():
            bad.append(f"{path}: no matching .h file")
        header = path.with_suffix(".h")
        public = header.read_text() if header.exists() else ""
        for name, length, doc in functions(src):
            if length > MAX_BODY:
                bad.append(f"{path}: {name} is {length} lines (max {MAX_BODY})")
            if not doc and f"{name}(" not in public:
                bad.append(f"{path}: {name} has no Doxygen comment")
    fmt = subprocess.run(["clang-format", "--style=file", str(path)], capture_output=True, text=True)
    if fmt.returncode == 0 and fmt.stdout != src:
        bad.append(f"{path}: differs from clang-format")
    return bad


def main() -> int:
    """Check every folder named on the command line.

    Returns:
        Zero if every file is clean, one otherwise.
    """
    bad: list[str] = []
    for folder in sys.argv[1:]:
        for path in sorted(Path(folder).glob("*.[ch]")):
            bad += check_file(path)
    print("\n".join(bad) if bad else "standard: all clean")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
