#!/usr/bin/env python3
"""Build a week's slide deck from its ``deck.json``.

Every slide is drawn as an SVG in the book's neon palette, and the slides are
then bound into ``WEEKNNN/WEEKNNN-SLIDES.pdf`` with ``rsvg-convert``::

    python3 tools/make_slides.py WEEK001

A deck is ``{"slides": [...]}``. A slide with ``"type": "title"`` has a
``title`` and a ``subtitle``; any other slide has a ``heading``, a list of
``bullets`` and, if wanted, a list of ``code`` lines.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

#: The size of a slide in pixels.
W: int = 1200
H: int = 800
#: The book's palette.
BG: str = "#0a0e14"
CYAN: str = "#19e3ff"
AMBER: str = "#ffe14b"
GREEN: str = "#2fff8a"
MAGENTA: str = "#ff2e8b"
FG: str = "#e8ecff"
DIM: str = "#6b7bb0"
#: The font every slide is set in.
MONO: str = "'Courier New',monospace"


def esc(text: str) -> str:
    """Make a string safe to place inside SVG text.

    Args:
        text: The raw text.

    Returns:
        The text with the three XML special characters escaped.
    """
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x: float, y: float, size: int, fill: str, body: str, extra: str = "") -> str:
    """Draw one line of text, keeping its leading spaces.

    Args:
        x: The left edge (or the anchor point) in pixels.
        y: The baseline in pixels.
        size: The font size in pixels.
        fill: The text color.
        body: The raw text to show.
        extra: Any further SVG attributes, such as ``text-anchor``.

    Returns:
        The SVG ``text`` element.
    """
    return (
        f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{fill}" '
        f'xml:space="preserve" {extra}>{esc(body)}</text>'
    )


def frame(week: int, index: int, total: int) -> list[str]:
    """Draw what every slide shares: background, border and footer.

    Args:
        week: The week number shown in the footer.
        index: This slide's number, counting from one.
        total: How many slides the deck has.

    Returns:
        The SVG elements, in drawing order.
    """
    return [
        f'<rect width="{W}" height="{H}" fill="{BG}"/>',
        f'<rect x="18" y="18" width="{W - 36}" height="{H - 36}" fill="none" stroke="{CYAN}" '
        'stroke-width="3" opacity="0.5"/>',
        text(40, H - 34, 22, DIM, f"Week {week} \u00b7 C from Zero (Mac Edition)"),
        text(W - 40, H - 34, 22, DIM, f"{index}/{total}", 'text-anchor="end"'),
    ]


def title_slide(slide: dict, week: int, index: int, total: int) -> list[str]:
    """Draw a deck's opening slide.

    Args:
        slide: The slide's entry from the deck, with a title and a subtitle.
        week: The week number.
        index: This slide's number, counting from one.
        total: How many slides the deck has.

    Returns:
        The SVG elements, in drawing order.
    """
    middle = 'text-anchor="middle"'
    return frame(week, index, total) + [
        f'<rect x="120" y="300" width="{W - 240}" height="5" fill="{CYAN}"/>',
        text(W / 2, 280, 92, AMBER, slide["title"], middle + ' font-weight="bold"'),
        text(W / 2, 380, 40, FG, slide.get("subtitle", ""), middle),
        text(W / 2, 470, 28, GREEN, "> a step-by-step C course for the Mac_", middle),
    ]


def code_box(lines: list[str], top: int) -> list[str]:
    """Draw a slide's code lines inside a bordered box.

    Args:
        lines: The lines of code, indentation included.
        top: The top edge of the box in pixels.

    Returns:
        The SVG elements, in drawing order.
    """
    height = len(lines) * 38 + 40
    box = f'<rect x="90" y="{top}" width="{W - 180}" height="{height}" rx="10" fill="#060910" '
    out = [box + f'stroke="{GREEN}" stroke-width="2"/>']
    return out + [text(120, top + 48 + 38 * i, 30, GREEN, line) for i, line in enumerate(lines)]


def content_slide(slide: dict, week: int, index: int, total: int) -> list[str]:
    """Draw a slide with a heading, bullets and perhaps some code.

    Args:
        slide: The slide's entry from the deck.
        week: The week number.
        index: This slide's number, counting from one.
        total: How many slides the deck has.

    Returns:
        The SVG elements, in drawing order.
    """
    out = frame(week, index, total)
    out.append(text(70, 120, 52, CYAN, slide["heading"], 'font-weight="bold"'))
    out.append(f'<rect x="70" y="140" width="520" height="4" fill="{MAGENTA}"/>')
    y = 230
    for bullet in slide.get("bullets", []):
        out.append(f'<circle cx="92" cy="{y - 12}" r="7" fill="{AMBER}"/>')
        out.append(text(120, y, 34, FG, bullet))
        y += 64
    return out + (code_box(slide["code"], y + 6) if slide.get("code") else [])


def build(week_dir: Path) -> None:
    """Write every slide of one week as an SVG and bind them into a PDF.

    Args:
        week_dir: The week's folder, holding ``deck.json``.

    Returns:
        None.
    """
    week = int("".join(c for c in week_dir.name if c.isdigit()))
    slides = json.loads((week_dir / "deck.json").read_text())["slides"]
    out_dir = week_dir / "slides"
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("*.svg"):
        old.unlink()
    paths: list[str] = []
    for i, slide in enumerate(slides):
        draw = title_slide if slide.get("type") == "title" else content_slide
        body = "".join(draw(slide, week, i + 1, len(slides)))
        head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
        path = out_dir / f"{week_dir.name}-IMG{i:02d}.svg"
        path.write_text(head + body + "</svg>")
        paths.append(str(path))
    pdf = week_dir / f"{week_dir.name}-SLIDES.pdf"
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf), *paths], check=True)
    print(f"wrote {len(paths)} slides and {pdf}")


def main() -> None:
    """Build the deck of the week named on the command line.

    Returns:
        None.
    """
    if len(sys.argv) != 2:
        sys.exit("usage: python3 tools/make_slides.py WEEKNNN")
    build(Path(__file__).resolve().parent.parent / sys.argv[1])


if __name__ == "__main__":
    main()
