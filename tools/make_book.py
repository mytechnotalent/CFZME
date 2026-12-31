#!/usr/bin/env python3
"""Build the book PDF from the weekly notebooks with Typst.

Each week is one chapter: a title card with the goals, the notebook
(``WEEKNNN/WEEKNNN.md``), then its LLDB companion (``WEEKNNNa.md``) as "The
program, step by step". The back of the book holds one glossary and the
answers (``textbook/answers``). The look lives in ``textbook/style.typ``.

Needs pandoc, Typst and ImageMagick. Run it from anywhere::

    python3 tools/make_book.py
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from book_typst import Node, blocks, escape, inlines, parse, plain_text

#: The repo root, the book folder, the scratch folder and the finished PDF.
ROOT: Path = Path(__file__).resolve().parent.parent
BOOK: Path = ROOT / "textbook"
BUILD: Path = BOOK / "build"
PDF: Path = BOOK / "C-from-Zero-Mac-Edition.pdf"

#: Numbers of the weeks, and the first week of each part with the part's title.
WEEKS: range = range(1, 32)
PARTS: dict[int, str] = {
    1: "The language C",
    10: "A window and a world",
    13: "Building the level",
    19: "Building the game",
    30: "Making it yours",
}


def clean(text: str) -> str:
    """Remove the lines that belong to the web pages and not to the book.

    Args:
        text: One notebook's Markdown.

    Returns:
        The Markdown without its disclaimer, rules and "Next" links.
    """
    pattern = r"\n\*\*\*\n+\*\*LEGAL DISCLAIMER:\*\*.*?\n\*\*\*\n"
    text = re.sub(pattern, "\n", text, count=1, flags=re.DOTALL)
    text = re.sub(r"\n---\n+Next:.*$", "\n", text, flags=re.DOTALL)
    return re.sub(r"\nThis week belongs to \*\*.*?\n", "\n", text, count=1)


def picture_path(week: str, source: str) -> str:
    """Make a small JPEG of a picture and name it as Typst sees it.

    Args:
        week: The folder the Markdown came from, such as ``WEEK013``.
        source: The image path written in the Markdown.

    Returns:
        The path from the book folder.

    Raises:
        subprocess.CalledProcessError: If ImageMagick fails.
    """
    original = (ROOT / week / source).resolve()
    name = f"{original.parent.parent.name}-{original.stem}.jpg"
    small = BUILD / name
    if not small.exists() or small.stat().st_mtime < original.stat().st_mtime:
        cmd = ["magick", str(original), "-resize", "1400x>", "-quality", "85", str(small)]
        subprocess.run(cmd, check=True)
    return f"build/{name}"


def sections(nodes: list[Node]) -> list[tuple[str, list[Node]]]:
    """Cut a notebook into its second-level sections.

    Args:
        nodes: The blocks of a notebook.

    Returns:
        Pairs of section title and blocks. The first pair has no title.
    """
    found: list[tuple[str, list[Node]]] = [("", [])]
    for node in nodes:
        if node["t"] == "Header" and node["c"][0] == 2:
            found.append((plain_text(node["c"][2]), [node]))
        elif node["t"] != "Header" or node["c"][0] != 1:
            found[-1][1].append(node)
    return found


def title_of(nodes: list[Node]) -> tuple[str, str]:
    """Split a notebook's first heading into a title and the line below it.

    Args:
        nodes: The blocks of a notebook.

    Returns:
        The title and the line below it.
    """
    head = next(n for n in nodes if n["t"] == "Header" and n["c"][0] == 1)
    text = re.sub(r"^Week \d+:\s*", "", plain_text(head["c"][2]))
    title, _, line = text.partition(": ")
    return title, line[:1].upper() + line[1:]


def goals_of(nodes: list[Node]) -> str:
    """Write the goals of a week as the items of a Typst array.

    Args:
        nodes: The "What You'll Learn This Week" section.

    Returns:
        One bracketed item per goal.
    """
    lists = [n["c"] for n in nodes if n["t"] == "BulletList"]
    return "".join(f"[{blocks(entry)}], " for entry in lists[0]) if lists else ""


def shifted(nodes: list[Node], by: int) -> list[Node]:
    """Move every heading down.

    Args:
        nodes: Some blocks.
        by: How many levels.

    Returns:
        The blocks with deeper headings.
    """
    return [
        {"t": "Header", "c": [n["c"][0] + by, *n["c"][1:]]} if n["t"] == "Header" else n
        for n in nodes
    ]


def companion(week: str) -> str:
    """Write a week's LLDB companion as the last lesson of its chapter.

    Args:
        week: The week's folder name.

    Returns:
        Typst markup, empty if the week has no companion.
    """
    path = ROOT / week / f"{week}a.md"
    if not path.exists():
        return ""
    nodes = parse(clean(path.read_text()))
    nodes = [n for n in nodes if n["t"] != "Header" or n["c"][0] != 1]
    body = blocks(shifted(nodes, 1), lambda source: picture_path(week, source))
    return f"== The program, step by step\n\n{body}"


def chapter(number: int, glossary: dict[str, tuple[str, str]]) -> str:
    """Write one week as a chapter, and collect its glossary.

    Args:
        number: The week.
        glossary: Terms found so far; new ones are added.

    Returns:
        Typst markup.
    """
    week = f"WEEK{number:03d}"
    nodes = parse(clean((ROOT / week / f"{week}.md").read_text()))
    title, line = title_of(nodes)
    goals, body, review = "", [], []
    for name, part in sections(nodes):
        if name.startswith("What You"):
            goals = goals_of(part)
            continue
        if name == "Glossary":
            add_terms(part, glossary)
        closing = name in ("Key Takeaways", "Your Turn", "Review", "Glossary")
        (review if closing else body).extend(part)
    picture = lambda source: picture_path(week, source)  # noqa: E731
    top = f"#part-page({list(PARTS).index(number) + 1}, \"{PARTS[number]}\");\n" if number in PARTS else ""
    card = f"#chapter({number}, \"{title}\", [{escape(line)}], ({goals}));"
    mark = f"#metadata((number: {number}, title: [{escape(title)}])) <week>"
    pieces = [top + card, mark, blocks(body, picture), companion(week), blocks(review, picture)]
    return "\n\n".join(pieces)


def add_terms(nodes: list[Node], glossary: dict[str, tuple[str, str]]) -> None:
    """Add the rows of a week's glossary table to the book's glossary.

    Args:
        nodes: The glossary section.
        glossary: Terms found so far; new ones are added.

    Returns:
        None.
    """
    for table in (n["c"] for n in nodes if n["t"] == "Table"):
        for row in (row for part in table[4] for row in part[3]):
            cells = [cell[4][0]["c"] if cell[4] else [] for cell in row[1]]
            if len(cells) >= 2:
                key = plain_text(cells[0]).lower()
                glossary.setdefault(key, (inlines(cells[0]), inlines(cells[1])))


def glossary_of(glossary: dict[str, tuple[str, str]]) -> str:
    """Write the glossary as one table in order of the alphabet.

    Args:
        glossary: Every term with its meaning.

    Returns:
        Typst markup.
    """
    rows = ",\n  ".join(f"[{glossary[k][0]}], [{glossary[k][1]}]" for k in sorted(glossary))
    head = "table.header([#strong[Term];], [#strong[Meaning];])"
    fill = "fill: (x, y) => if y == 0 { pale }"
    return f'#extra("Glossary");\n\n#table(columns: (1fr, 3fr), {fill},\n  {head},\n  {rows})'


def answers() -> str:
    """Write the answers of every week.

    Returns:
        Typst markup.
    """
    out = ['#extra("Answers");']
    for number in WEEKS:
        week = f"WEEK{number:03d}"
        nodes = parse(clean((BOOK / "answers" / f"{week}.md").read_text()))
        nodes = [n for n in nodes if n["t"] != "Header" or n["c"][0] != 1]
        levels = [n["c"][0] for n in nodes if n["t"] == "Header"]
        nodes = shifted(nodes, 3 - min(levels, default=3))
        out.append(f"== Week {number}\n\n" + blocks(nodes, lambda s: picture_path(week, s)))
    return "\n\n".join(out)


def front() -> str:
    """Write the pages before the contents.

    Returns:
        Typst markup.
    """
    text = (BOOK / "front-matter.md").read_text().replace("\\newpage", "")
    nodes = parse(text)
    start = next(i for i, n in enumerate(nodes) if n["t"] == "HorizontalRule")
    return blocks(nodes[start:])


def save(name: str, body: str) -> None:
    """Write one generated Typst file.

    Args:
        name: The file name inside the build folder.
        body: Its markup.

    Returns:
        None.
    """
    head = '// Made by tools/make_book.py. Do not edit.\n#import "../style.typ": *\n\n'
    (BUILD / name).write_text(head + body + "\n")


def main() -> None:
    """Write the Typst sources and compile the PDF.

    Returns:
        None.

    Raises:
        SystemExit: If Typst fails.
    """
    BUILD.mkdir(exist_ok=True)
    for shot in sorted((BOOK / "img" / "play").glob("*.png")):
        cmd = ["magick", str(shot), "-resize", "1400x>", "-quality", "85", str(BUILD / f"{shot.stem}.jpg")]
        subprocess.run(cmd, check=True)
    glossary: dict[str, tuple[str, str]] = {}
    save("weeks.typ", "\n\n".join(chapter(number, glossary) for number in WEEKS))
    save("back.typ", glossary_of(glossary) + "\n\n" + answers())
    save("front.typ", front())
    cmd = ["typst", "compile", "--no-pdf-tags", "--root", str(ROOT)]
    cmd += ["--font-path", str(BOOK / "fonts"), str(BOOK / "book.typ"), str(PDF)]
    if subprocess.run(cmd).returncode:
        sys.exit("Typst could not make the book. See the message above.")
    print(f"wrote {PDF} ({PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
