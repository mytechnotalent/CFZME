#!/usr/bin/env python3
r"""Render the step-by-step figures of the Week 13 scene.

The week builds a tiny scene from boxes: a crate and a lid on a floor slab.
This script repeats those steps in Blender with no window and renders a
picture after each one: the 2 m cube Blender gives you, the same cube made
1 m and lifted to stand on the ground, the floor slab under it, and the lid on
top. The boxes come from ``build_box.py`` and are made by the real ``add_box``
of ``engine/build_level.py``, so the figures always match the exported model.

Run it headless, with no Blender window, from the ``WEEK013`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python box_figs.py

It writes ``WEEK013-FIG01.png`` through ``WEEK013-FIG04.png`` into ``img/``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import bpy

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path lines above first)
import build_box as bb  # noqa: E402
import build_level as bl  # noqa: E402

#: Where the figures are written.
OUT: Path = HERE / "img"
#: How far back the studio pulls its lights, roughly the scene's size in meters.
REACH: float = 3.0
#: Where the figure camera stands, and the point it looks at, in meters.
CAMERA_AT: tuple[float, float, float] = (4.0, 3.0, 5.5)
CAMERA_TO: tuple[float, float, float] = (0.0, 0.5, 0.0)

#: How much of the studio's light to keep, so the flat colours stay strong.
DIM: float = 0.4

#: The part rows of build_box.py by name, so a step can ask for one box.
PART: dict[str, tuple] = {row[0]: row for row in bb.PARTS}


def fresh_studio(floor_y: float) -> None:
    """Empty the scene and set up the lights, ground and camera again.

    Args:
        floor_y: The height of the studio's ground plane, in meters.

    Returns:
        None.
    """
    bl.clear_scene()
    br.studio((0.0, 0.5, 0.0), floor_y, REACH)
    br.add_camera(CAMERA_AT, CAMERA_TO)
    for light in bpy.data.lights:
        light.energy *= DIM


def add_part(name: str) -> None:
    """Add one named box of build_box.py to the scene.

    Args:
        name: The box's name in ``PARTS``: Floor, Crate or Lid.

    Returns:
        None.
    """
    _, center, size, rgb = PART[name]
    bl.add_box(name, center, size, bb.paint(name, rgb))


def shot(number: int) -> None:
    """Render one numbered figure of the week.

    Args:
        number: The figure number, from 1 up.

    Returns:
        None.
    """
    br.render(str(OUT / f"WEEK013-FIG{number:02d}.png"))


def default_cube() -> None:
    """Figure 1: the 2 m cube that Add > Mesh > Cube gives, on the ground.

    Returns:
        None.
    """
    fresh_studio(-1.0)
    bl.add_box("Cube", (0.0, 0.0, 0.0), (2.0, 2.0, 2.0), bb.paint("Cube", PART["Crate"][3]))
    shot(1)


def crate_alone() -> None:
    """Figure 2: the cube made 1 m and lifted so that it stands on the ground.

    Returns:
        None.
    """
    fresh_studio(0.0)
    add_part("Crate")
    shot(2)


def whole_scene() -> None:
    """Figures 3 and 4: the floor slab under the crate, then the lid on top.

    Returns:
        None.
    """
    fresh_studio(-0.25)
    add_part("Crate")
    add_part("Floor")
    shot(3)
    add_part("Lid")
    shot(4)


def main() -> None:
    """Render every figure of the week.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    default_cube()
    crate_alone()
    whole_scene()


if __name__ == "__main__":
    main()
