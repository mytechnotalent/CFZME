#!/usr/bin/env python3
"""Turn the Markdown of the weekly notebooks into Typst markup.

Pandoc parses each piece of Markdown into its syntax tree, and the functions
here write that tree as Typst, using the boxes defined in
``textbook/style.typ``.
"""

from __future__ import annotations

import json
import re
import subprocess
from typing import Any, Callable

#: One node of pandoc's syntax tree.
Node = dict[str, Any]

#: Fence languages that are shown as numbered code, and the style they use.
CODE_LANGS: dict[str, str] = {
    "c": "c",
    "h": "c",
    "python": "python",
    "make": "make",
    "makefile": "make",
    "glsl": "glsl",
}

#: Fence languages that are shell commands.
SHELLS: tuple[str, ...] = ("bash", "sh", "zsh", "console", "shell")

#: The start of a line the reader types in the terminal.
COMMAND: re.Pattern[str] = re.compile(
    r"^(cc |clang |make( |$)|\./|rm |lldb |cd |python3 |git |brew |xcode-select |pwd$|ls( |$)|open |mkdir |cp )"
)

#: Quote openings that get a box of their own color.
BOXES: dict[str, str] = {
    "look deeper": "gray",
    "watch out": "red",
    "warning": "red",
    "stop": "blue",
    "try": "green",
}


def parse(markdown: str) -> list[Node]:
    """Parse Markdown with pandoc.

    Args:
        markdown: The text to parse.

    Returns:
        The blocks of pandoc's syntax tree.

    Raises:
        subprocess.CalledProcessError: If pandoc fails.
    """
    cmd = ["pandoc", "-f", "gfm", "-t", "json"]
    done = subprocess.run(cmd, input=markdown, capture_output=True, text=True, check=True)
    return json.loads(done.stdout)["blocks"]


def quote(text: str) -> str:
    """Write a Python string as a Typst string literal.

    Args:
        text: Any text.

    Returns:
        The quoted and escaped literal.
    """
    text = text.replace("\\", "\\\\").replace('"', '\\"')
    return '"' + text.replace("\n", "\\n").replace("\t", "    ") + '"'


def escape(text: str) -> str:
    """Escape text so Typst reads none of it as markup.

    Args:
        text: Plain text.

    Returns:
        The text with every markup character behind a backslash.
    """
    return re.sub(r"([\\#$*_`<>@\[\]=\-+/~.:;()\"'])", r"\\\1", text)


def plain_text(inlines: list[Node]) -> str:
    """Collect the bare words of some inline nodes.

    Args:
        inlines: Inline nodes.

    Returns:
        Their text without any styling.
    """
    out: list[str] = []
    for node in inlines:
        kind, body = node["t"], node.get("c")
        if kind == "Str":
            out.append(body)
        elif kind in ("Space", "SoftBreak", "LineBreak"):
            out.append(" ")
        elif kind == "Code":
            out.append(body[1])
        elif kind in ("Emph", "Strong", "Strikeout"):
            out.append(plain_text(body))
        elif kind in ("Link", "Image", "Quoted"):
            out.append(plain_text(body[1]))
    return "".join(out)


def inline(node: Node) -> str:
    """Write one inline node.

    Args:
        node: The node.

    Returns:
        Typst markup.
    """
    kind, body = node["t"], node.get("c")
    if kind == "Str":
        return escape(body)
    if kind in ("Space", "SoftBreak"):
        return " "
    if kind == "LineBreak":
        return " \\\n"
    if kind == "Code":
        return f"#raw({quote(body[1])});"
    if kind in ("Emph", "Strong"):
        return f"#{kind.lower()}[{inlines(body)}];"
    if kind == "Link":
        url = body[2][0]
        text = inlines(body[1])
        return f"#link({quote(url)})[{text}];" if url.startswith("http") else text
    if kind == "Quoted":
        mark = '"' if body[0]["t"] == "DoubleQuote" else "'"
        return escape(mark) + inlines(body[1]) + escape(mark)
    if kind == "Image":
        return inlines(body[1])
    return ""


def inlines(nodes: list[Node]) -> str:
    """Write a run of inline nodes.

    Args:
        nodes: The nodes.

    Returns:
        Typst markup.
    """
    return "".join(inline(node) for node in nodes)


def is_command(text: str) -> bool:
    """Tell whether an unmarked block holds commands the reader types.

    Args:
        text: The block.

    Returns:
        True for a short block in which every line starts a known command.
    """
    lines = [line for line in text.split("\n") if line]
    return 0 < len(lines) <= 6 and all(COMMAND.match(line) for line in lines)


def with_prompts(text: str) -> str:
    """Put a prompt in front of every command of a shell block.

    Args:
        text: The block.

    Returns:
        The block with ``$`` before each command line.
    """
    out: list[str] = []
    continued = False
    for line in text.split("\n"):
        typed = line and not continued and not line.startswith(("#", " "))
        out.append(f"$ {line}" if typed else line)
        continued = line.endswith("\\")
    return "\n".join(out)


def code_block(body: list[Any]) -> str:
    """Write a fenced block as code, terminal or drawing.

    Args:
        body: Pandoc's ``[attributes, text]`` pair.

    Returns:
        A call of the matching style function.
    """
    lang = (body[0][1] or [""])[0].lower()
    text = body[1].rstrip("\n")
    if text.startswith("#!"):
        return f"#code({quote(text)}, {quote('sh')});"
    if lang in CODE_LANGS:
        return f"#code({quote(text)}, {quote(CODE_LANGS[lang])});"
    prompted = re.search(r"^(\$|\(lldb\)) ", text, re.MULTILINE)
    if prompted:
        return f"#terminal({quote(text)});"
    if lang in SHELLS or is_command(text):
        return f"#terminal({quote(with_prompts(text))});"
    return f"#plain({quote(text)});"


def widths(rows: list[list[str]]) -> str:
    """Choose column widths from the amount of text in each column.

    Args:
        rows: The bare text of every cell.

    Returns:
        A Typst ``columns`` value.
    """
    longest = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]
    if sum(longest) <= 62:
        return "(" + ", ".join("auto" for _ in longest) + ",)"
    cols = ["1fr" if size > 16 else "auto" for size in longest]
    if "1fr" not in cols:
        cols[longest.index(max(longest))] = "1fr"
    return "(" + ", ".join(cols) + ",)"


def table(body: list[Any]) -> str:
    """Write a table with a pale head row that repeats.

    Args:
        body: Pandoc's table contents.

    Returns:
        A Typst table.
    """
    head = body[3][1]
    rows = head + [row for part in body[4] for row in part[3]]
    cells = [[cell[4] for cell in row[1]] for row in rows]
    texts = [[plain_text(c[0]["c"]) if c else "" for c in row] for row in cells]
    drawn = [[f"[{blocks(cell)}]" for cell in row] for row in cells]
    if head:
        drawn[0] = [f"[#strong{cell};]" for cell in drawn[0]]
        drawn[0] = ["table.header(" + ", ".join(drawn[0]) + ")"]
    inner = ",\n  ".join(", ".join(row) for row in drawn)
    fill = "fill: (x, y) => if y == 0 { pale }"
    result = f"#table(columns: {widths(texts)}, {fill},\n  {inner})"
    return f"#block(breakable: false)[{result}];" if len(rows) <= 9 else result


def line_of(entry: list[Node]) -> tuple[bool, str, str] | None:
    """Split a list item that opens with a line of code or a bold label.

    Args:
        entry: The blocks of the item.

    Returns:
        Whether it opens with code, the opening and the words about it,
        or None.
    """
    if len(entry) != 1 or entry[0]["t"] not in ("Plain", "Para"):
        return None
    first, rest = entry[0]["c"][0], entry[0]["c"][1:]
    bold = first["t"] == "Strong"
    if bold and len(first["c"]) == 1:
        first = first["c"][0]
    if not rest or (first["t"] != "Code" and not bold):
        return None
    is_code = first["t"] == "Code"
    left = f"#raw({quote(first['c'][1])});" if is_code else inline(entry[0]["c"][0])
    words = re.sub(r"^(\\[:\-.]|[\u2013\u2014]| )+", "", inlines(rest))
    return is_code, left, words


def bullets(body: list[list[Node]]) -> str:
    """Write a bullet list, as a table when it explains code line by line.

    Args:
        body: One list of blocks per item.

    Returns:
        Typst markup.
    """
    pairs = [line_of(entry) for entry in body]
    if None in pairs or len(pairs) < 3 or sum(p[0] for p in pairs) * 4 < len(pairs) * 3:
        return items(body, "-")
    rows = ",\n  ".join(f"[{left}], [{words}]" for _, left, words in pairs)
    head = "table.header([#strong[The line];], [#strong[What it does];])"
    fill = "fill: (x, y) => if y == 0 { pale }"
    return f"#table(columns: (2fr, 3fr), {fill},\n  {head},\n  {rows})"


def quote_box(body: list[Node]) -> str:
    """Write a block quote as a colored box with a name.

    Args:
        body: The quoted blocks.

    Returns:
        A call of ``box-of``.
    """
    name, color = "Note", "blue"
    first = body[0] if body else {}
    if first.get("t") == "Para" and first["c"][0]["t"] == "Strong":
        label = plain_text(first["c"][0]["c"]).rstrip(":.")
        key = next((k for k in BOXES if label.lower().startswith(k)), None)
        if key or len(label) <= 24:
            name, color = label, BOXES.get(key or "", "blue")
            body = [{"t": "Para", "c": first["c"][1:]}] + body[1:]
    return f"#box-of({quote(name)}, {color})[\n{blocks(body)}\n];"


def items(entries: list[list[Node]], mark: str) -> str:
    """Write the items of a list.

    Args:
        entries: One list of blocks per item.
        mark: ``-`` for bullets, ``+`` for numbers.

    Returns:
        Typst list markup.
    """
    out: list[str] = []
    for entry in entries:
        text = blocks(entry).replace("\n", "\n  ")
        out.append(f"{mark} {text}")
    return "\n".join(out)


#: How each kind of block is written.
WRITERS: dict[str, Callable[[Any], str]] = {
    "Para": inlines,
    "Plain": inlines,
    "CodeBlock": code_block,
    "Table": table,
    "BlockQuote": quote_box,
    "BulletList": bullets,
    "OrderedList": lambda body: items(body[1], "+"),
    "Header": lambda body: "=" * min(body[0], 5) + " " + inlines(body[2]),
}


def image_of(node: Node) -> str | None:
    """Find the picture a paragraph shows, if that is all it holds.

    Args:
        node: A block.

    Returns:
        The image path, or None.
    """
    if node["t"] == "Para" and len(node["c"]) == 1 and node["c"][0]["t"] == "Image":
        return node["c"][0]["c"][2][0]
    return None


def caption_of(node: Node) -> str | None:
    """Read a paragraph that is the written caption of a figure.

    Args:
        node: A block.

    Returns:
        The caption markup, keeping the figure number the text refers to,
        or None.
    """
    if node["t"] != "Para" or node["c"][0]["t"] not in ("Strong", "Emph"):
        return None
    if not re.match(r"Figure \d+", plain_text(node["c"][0]["c"])):
        return None
    return inlines(node["c"])


def blocks(nodes: list[Node], picture: Callable[[str], str] | None = None) -> str:
    """Write a run of blocks, joining each picture with its caption.

    Args:
        nodes: The blocks.
        picture: Gives the path Typst should load for an image path.

    Returns:
        Typst markup.
    """
    out: list[str] = []
    index = 0
    while index < len(nodes):
        node = nodes[index]
        index += 1
        source = image_of(node)
        if source and picture:
            words = caption_of(nodes[index]) if index < len(nodes) else None
            index += 1 if words is not None else 0
            words = words if words is not None else inlines(node["c"][0]["c"][1])
            out.append(f"#picture({quote(picture(source))}, [{words}]);")
        elif node["t"] in WRITERS:
            out.append(WRITERS[node["t"]](node.get("c")))
    return "\n\n".join(out)
