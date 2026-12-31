#!/usr/bin/env python3
r"""Render the lighting figures for Week 17.

The week bakes the level's light into a lightmap. This script builds the real
four rooms with the functions of ``engine/build_level.py``, hangs the real
lamps with ``add_lamps``, and renders three pictures with Cycles: room A lit
by direct light only, the same view with bounced light added, and the whole
level from above with the ceiling lifted off, to show where the lamps hang.
It then copies the quick lightmap that ``bake_light.py`` made, if there is
one, as one more figure.

Run it headless, with no Blender window, from the ``WEEK017`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python light_figs.py

It writes ``WEEK017-FIG01.png``, ``FIG02``, ``FIG04`` and ``FIG05`` into ``img/``.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402

#: Where the figures are written.
OUT: Path = HERE / "img"
#: The quick lightmap that ``bake_light.py`` writes.
QUICK_MAP: Path = HERE / "out" / "assets" / "lightmap.png"
#: How many Cycles samples each figure takes.
SAMPLES: int = 96
#: Where the room camera stands in room A, at eye height, and where it looks.
EYE: tuple[float, float, float] = (-5.0, 1.7, 5.0)
LOOK: tuple[float, float, float] = (3.0, 1.0, -4.5)
#: The middle of the whole level on the floor, as x, y, z.
MIDDLE: tuple[float, float, float] = (bl.PITCH / 2.0, 0.0, -bl.PITCH / 2.0)


def build_rooms() -> None:
    """Build the four finished rooms and their lamps, without baking.

    These are the same calls, in the same order, as the first half of
    ``build`` in ``build_level.py``. The boxes stay separate objects.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = bl.build_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
    for r, (cx, cz) in enumerate(bl.ROOMS):
        bl.room_finish(r, cx, cz, mat)
    bl.build_furniture(mat)
    bl.bevel_all(bl.SQUARE)
    bl.uv_all()
    bl.add_lamps()
    bl.setup_cycles()


def room_camera() -> None:
    """Stand a wide-angle camera in a corner of room A, with Y as up.

    Returns:
        None.
    """
    br.add_camera(EYE, LOOK)
    bpy.context.scene.camera.data.lens = 18.0


def top_camera() -> None:
    """Hang a flat, map-like camera over the level, looking straight down.

    The picture's right is +X and its top is -Z, like the level maps in the
    book. An orthographic camera has no perspective, so walls stay straight.

    Returns:
        None.
    """
    data = bpy.data.cameras.new("Top")
    data.type, data.ortho_scale = "ORTHO", 27.0
    cam = bpy.data.objects.new("Top", data)
    cam.location = Vector(MIDDLE) + Vector((0.0, 30.0, 0.0))
    turn = Matrix(((1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, 1.0, 0.0))).transposed()
    cam.rotation_euler = turn.to_euler()
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam


def shot(number: int, bounces: int, width: int = 960, height: int = 720) -> None:
    """Render one numbered figure with a chosen number of light bounces.

    Args:
        number: The figure number, from 1 up.
        bounces: How many times a ray of light may bounce; 0 is direct only.
        width: The picture's width in pixels.
        height: The picture's height in pixels.

    Returns:
        None.
    """
    scene = bpy.context.scene
    scene.cycles.samples, scene.cycles.max_bounces = SAMPLES, bounces
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.view_settings.view_transform = "AgX"
    scene.render.filepath = str(OUT / f"WEEK017-FIG{number:02d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"rendered {scene.render.filepath}")


def main() -> None:
    """Render every lighting figure of the week.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    build_rooms()
    room_camera()
    shot(1, 0)
    shot(2, 8)
    bpy.data.objects.remove(bpy.data.objects["Ceiling"])
    top_camera()
    shot(4, 8, 900, 900)
    if QUICK_MAP.exists():
        shutil.copy(QUICK_MAP, OUT / "WEEK017-FIG05.png")


if __name__ == "__main__":
    main()
