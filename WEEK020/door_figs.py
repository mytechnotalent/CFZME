#!/usr/bin/env python3
r"""Render the step-by-step figures of the blast door for Week 20.

The week builds the sliding blast door from three boxes: the slab, a raised
panel sunk into it, and a lock plate sunk into the panel. This script builds
the door one box at a time in plain clay colours and renders a figure after
each box, then builds the real door with ``build_door`` from the engine, with
its rounded edges and steel textures, and renders that too. The modelling
helpers come straight from ``engine/build_level.py`` and
``engine/build_props.py``, so the figures always match the game.

Run it headless, with no Blender window, from the ``WEEK020`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python door_figs.py

It writes ``WEEK020-FIG01.png`` through ``WEEK020-FIG04.png`` into ``img/``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402
import build_props as bp  # noqa: E402

#: Where the door figures are written.
OUT: Path = HERE / "img"
#: How far back the studio pulls its camera, roughly the door's size in meters.
REACH: float = 2.9
#: The height of the studio floor, just under the bottom edge of the door.
FLOOR_Y: float = -1.5
#: Where the figure camera stands: in front of the door, a little right and up.
CAMERA_AT: tuple[float, float, float] = (2.6, 0.7, -5.4)
#: The camera's focal length in millimeters; shorter sees more of the scene.
CAMERA_LENS: float = 35.0

#: The three boxes of the door as name, size and clay colour, in build order.
#: The sizes are the same numbers ``build_door`` uses.
STEPS: tuple[tuple[str, tuple[float, float, float], tuple[float, float, float]], ...] = (
    ("Slab", (2.5, 2.9375, 0.25), (0.62, 0.64, 0.68)),
    ("Panel", (1.75, 2.25, 0.3125), (0.30, 0.31, 0.34)),
    ("Lock", (0.25, 0.25, 0.375), (0.70, 0.16, 0.12)),
)


def clay(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
    """Make a plain matte clay material for the form-only steps.

    Args:
        name: The material's name.
        rgb: The clay colour as red, green, blue from 0 to 1.

    Returns:
        The clay material.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    return mat


def upright(at: Vector) -> Matrix:
    """Work out the turn that aims a camera at the origin with Y as up.

    A Blender camera looks down its own -Z axis, with its own Y axis as the
    top of the picture. The three columns of the matrix say where the
    camera's X, Y and Z axes point in the world.

    Args:
        at: Where the camera stands, in meters.

    Returns:
        The camera's rotation as a 3x3 matrix.
    """
    forward = (-at).normalized()
    right = forward.cross(Vector((0.0, 1.0, 0.0))).normalized()
    up = right.cross(forward)
    return Matrix((right, up, -forward)).transposed()


def add_upright_camera() -> None:
    """Place the figure camera, aimed at the door's center with Y as up.

    The studio's own camera keeps Blender's Z as up, which would show the door
    lying on its side, so the figures use this camera instead.

    Returns:
        None.
    """
    bpy.ops.object.camera_add(location=CAMERA_AT)
    cam = bpy.context.active_object
    cam.rotation_euler = upright(Vector(CAMERA_AT)).to_euler()
    cam.data.lens = CAMERA_LENS
    bpy.context.scene.camera = cam


def fresh_studio() -> None:
    """Empty the scene and set up the lights, floor and camera again.

    Returns:
        None.
    """
    bl.clear_scene()
    br.studio((0.0, 0.0, 0.0), FLOOR_Y, REACH)
    add_upright_camera()


def shot(number: int) -> None:
    """Render one numbered figure of the week.

    Args:
        number: The figure number, from 1 up.

    Returns:
        None.
    """
    br.render(str(OUT / f"WEEK020-FIG{number:02d}.png"))


def build_clay_door() -> None:
    """Build the door one clay box at a time, rendering after each box.

    Returns:
        None.
    """
    fresh_studio()
    for number, (name, size, rgb) in enumerate(STEPS, start=1):
        bl.add_box(name, (0.0, 0.0, 0.0), size, clay(f"Clay{name}", rgb))
        shot(number)
    bl.check_coplanar()


def build_real_door() -> None:
    """Build the finished door as the engine does, then render it.

    Returns:
        None.
    """
    fresh_studio()
    bp.build_door(bp.prop_materials())
    bl.bevel_all()
    bl.uv_all()
    shot(len(STEPS) + 1)


def main() -> None:
    """Render every door figure of the week.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    build_clay_door()
    build_real_door()


if __name__ == "__main__":
    main()
