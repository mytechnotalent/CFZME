#!/usr/bin/env python3
"""Print a map of the finished engine, read from its real source files.

For every module (a ``.c`` file and the ``.h`` file of the same name) the map
shows how many lines each file holds, how many functions the ``.c`` file
defines, how many of those are private (``static``), the longest function body
in non-blank lines, and which of the engine's own headers the module includes.
A second table lists each module's functions by name, and a last line gives the
totals. Nothing is written: the script only reads.

Run it from the week's folder; it finds the engine next door::

    python3 module_map.py

Or point it at any folder of C files::

    python3 module_map.py ../engine
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

#: The folder read when no folder is given: the engine beside this week.
DEFAULT_DIR: Path = Path(__file__).resolve().parent.parent / "engine"
#: The pattern of a line that includes one of the engine's own headers.
OWN_INCLUDE: re.Pattern[str] = re.compile(r'^#include "([a-z_]+\.h)"')
#: The pattern of a line that includes a system or library header.
SYS_INCLUDE: re.Pattern[str] = re.compile(r"^#include <([a-z_.]+)>")


@dataclass
class Module:
    """The facts of one module, gathered from its ``.c`` and ``.h`` files.

    Attributes:
        name: The module's name, such as ``door``.
        c_lines: How many lines the ``.c`` file holds.
        h_lines: How many lines the ``.h`` file holds; zero if there is none.
        funcs: One tuple per function: name, body lines, is-static.
        uses: The engine headers the module includes, its own left out.
        system: The system and library headers the module includes.
    """

    name: str
    c_lines: int
    h_lines: int
    funcs: list[tuple[str, int, bool]]
    uses: list[str]
    system: list[str]


def read_lines(path: Path) -> list[str]:
    """Read a file as a list of lines, or an empty list if it is missing.

    Args:
        path: The file to read.

    Returns:
        The lines of the file without their line endings.
    """
    if not path.exists():
        return []
    return path.read_text().split("\n")[:-1]


def includes(lines: list[str], pattern: re.Pattern[str]) -> list[str]:
    """List the headers a file includes that match a pattern, in file order.

    Args:
        lines: The lines of one C file.
        pattern: Either OWN_INCLUDE or SYS_INCLUDE.

    Returns:
        The header names, such as ``door.h`` or ``raylib.h``.
    """
    found = [pattern.match(line) for line in lines]
    return [m.group(1) for m in found if m]


def signature_start(lines: list[str], brace: int) -> int:
    """Find the line where a function's signature starts.

    A signature may be wrapped over two lines, so the search walks up from the
    opening brace to the line that holds the ``(`` of the parameter list.

    Args:
        lines: The lines of one C file.
        brace: The index of the function's opening ``{`` line.

    Returns:
        The index of the first line of the signature.
    """
    k = brace - 1
    while k > 0 and "(" not in lines[k]:
        k -= 1
    return k


def functions(lines: list[str]) -> list[tuple[str, int, bool]]:
    """List every function defined in a C file.

    The house style puts a function's braces alone in column one, so a line
    that is exactly ``{`` opens a body and the next line that is exactly ``}``
    closes it. Tables such as ``DOOR_START[] = {`` do not match.

    Args:
        lines: The lines of one C file.

    Returns:
        One tuple per function: its name, the number of non-blank lines in its
        body, and whether it is ``static``.
    """
    out: list[tuple[str, int, bool]] = []
    for i, line in enumerate(lines):
        if line != "{":
            continue
        end = lines.index("}", i)
        k = signature_start(lines, i)
        name = lines[k].split("(")[0].split()[-1].lstrip("*")
        body = [text for text in lines[i + 1 : end] if text.strip()]
        out.append((name, len(body), lines[k].startswith("static")))
    return out


def module_row(source: Path) -> Module:
    """Gather the facts of one module from its ``.c`` and ``.h`` files.

    Args:
        source: The module's ``.c`` file.

    Returns:
        The module's name, line counts, functions and includes.
    """
    c_lines = read_lines(source)
    h_lines = read_lines(source.with_suffix(".h"))
    own = includes(c_lines + h_lines, OWN_INCLUDE)
    uses = sorted({name for name in own if name != source.stem + ".h"})
    system = sorted(set(includes(c_lines + h_lines, SYS_INCLUDE)))
    return Module(source.stem, len(c_lines), len(h_lines), functions(c_lines), uses, system)


def print_table(rows: list[Module]) -> None:
    """Print one line of counts for each module.

    Args:
        rows: The modules, as made by module_row.

    Returns:
        None.
    """
    print(f"{'module':<9}{'.c':>5}{'.h':>5}{'funcs':>7}{'static':>8}{'longest':>9}  includes")
    for row in rows:
        private = sum(1 for f in row.funcs if f[2])
        longest = max(f[1] for f in row.funcs)
        uses = " ".join(row.uses) or "-"
        print(f"{row.name:<9}{row.c_lines:>5}{row.h_lines:>5}{len(row.funcs):>7}{private:>8}{longest:>9}  {uses}")


def print_system(rows: list[Module]) -> None:
    """Print the system and library headers each module includes.

    Args:
        rows: The modules, as made by module_row.

    Returns:
        None.
    """
    print()
    print("system and library headers")
    for row in rows:
        print(f"  {row.name:<9}{' '.join(row.system) or '-'}")


def print_functions(rows: list[Module]) -> None:
    """Print every function of every module with its body length.

    Args:
        rows: The modules, as made by module_row.

    Returns:
        None.
    """
    print()
    print("functions (name: body lines; * marks a public one)")
    for row in rows:
        names = ", ".join(f"{'' if f[2] else '*'}{f[0]}:{f[1]}" for f in row.funcs)
        print(f"  {row.name}: {names}")


def print_totals(rows: list[Module]) -> None:
    """Print the totals over every module.

    Args:
        rows: The modules, as made by module_row.

    Returns:
        None.
    """
    funcs = [f for row in rows for f in row.funcs]
    c_total = sum(row.c_lines for row in rows)
    h_total = sum(row.h_lines for row in rows)
    lengths = sorted(f[1] for f in funcs)
    print()
    print(f"total: {len(rows)} .c files, {c_total} lines of .c, {h_total} lines of .h, {c_total + h_total} in all")
    print(f"functions: {len(funcs)}, of which {sum(1 for f in funcs if f[2])} static")
    print(f"body lines: longest {lengths[-1]}, median {lengths[len(lengths) // 2]}, sum {sum(lengths)}")
    print(f"bodies of exactly 8 lines: {lengths.count(8)}; bodies over 8 lines: {sum(1 for n in lengths if n > 8)}")


def main() -> None:
    """Read the folder named on the command line and print its module map.

    Returns:
        None.
    """
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DIR
    rows = [module_row(source) for source in sorted(folder.glob("*.c"))]
    print_table(rows)
    print_system(rows)
    print_functions(rows)
    print_totals(rows)


if __name__ == "__main__":
    main()
