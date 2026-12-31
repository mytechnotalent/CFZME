#!/usr/bin/env python3
r"""Print the level's collision boxes, the table that world.c holds.

Week 19 teaches collision. The solid boxes the player bumps into are not typed
by hand: ``engine/build_level.py`` records one floor rectangle for every wall
piece, crate stack, pedestal and the exit pillar as it builds them, and
``print_solids`` prints them as rows of C. This script imports that module,
runs only the two builders that record solids (the walls and the furniture),
and prints the table. It skips the trim, the lightmap bake and the export, so
it runs in a second or two and writes no file at all.

Run it headless, with no Blender window, from the ``WEEK019`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python solids.py
"""

from __future__ import annotations

import sys
from pathlib import Path

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import build_level as bl  # noqa: E402 (needs the path line above first)


def main() -> None:
    """Build the walls and the furniture, then print their solid boxes.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = bl.build_materials()
    bl.build_walls(mat)
    bl.build_furniture(mat)
    print(f"solids: {len(bl.SOLIDS)}")
    bl.print_solids()


if __name__ == "__main__":
    main()
