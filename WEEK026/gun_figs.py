#!/usr/bin/env python3
r"""Render the step-by-step figures of the shotgun for Week 26.

The week builds the pump shotgun from seven boxes: the receiver, the barrel,
the magazine tube, the wooden forend, the trigger guard, the grip and the
stock. This script builds the gun one box at a time in plain clay colours and
renders a figure after each stage, then builds the real gun with ``build_gun``
from the engine, with its steel and wood textures, and renders it twice: once
with the fine 1/256 m bevel the game uses and once with the standard 1/64 m
bevel, so the two can be compared. The modelling helpers come straight from
``engine/build_level.py`` and ``engine/build_props.py``, so the figures always
match the game.

Run it headless, with no Blender window, from the ``WEEK026`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python gun_figs.py

It writes ``WEEK026-FIG01.png`` through ``WEEK026-FIG08.png`` into ``img/``.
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

#: Where the gun figures are written.
OUT: Path = HERE / "img"
#: How far out the studio sets its lights, roughly the gun's size in meters.
REACH: float = 1.0
#: The height of the studio floor, a little under the bottom of the grip.
FLOOR_Y: float = -0.3125
#: Where the figure camera stands: beside the gun, a little above and behind.
CAMERA_AT: tuple[float, float, float] = (1.25, 0.5, 0.375)
#: The point the figure camera looks at: the middle of the gun's length.
CAMERA_TO: tuple[float, float, float] = (0.0, -0.03125, -0.15625)
#: The camera's focal length in millimeters; shorter sees more of the scene.
CAMERA_LENS: float = 35.0
#: The fine bevel the game's gun is built with: 1/256 of a meter.
FINE_BEVEL: float = 0.00390625

#: The clay colours of the three materials, as red, green, blue from 0 to 1.
STEEL: tuple[float, float, float] = (0.45, 0.47, 0.52)
DARK: tuple[float, float, float] = (0.22, 0.23, 0.26)
WOOD: tuple[float, float, float] = (0.55, 0.34, 0.18)

#: The seven boxes of the gun in build order: name, center, size, clay colour,
#: and whether a figure is rendered after the box. The centers and sizes are
#: the same numbers ``build_gun`` uses.
STEPS: tuple[tuple[str, tuple[float, float, float], tuple[float, float, float], tuple[float, float, float], bool], ...] = (
    ("Receiver", (0.0, 0.0, 0.0), (0.09, 0.12, 0.26), STEEL, True),
    ("Barrel", (0.0, 0.035, -0.45), (0.045, 0.05, 0.62), STEEL, True),
    ("Tube", (0.0, -0.025, -0.42), (0.04, 0.04, 0.55), DARK, True),
    ("Forend", (0.0, -0.02, -0.22), (0.075, 0.06, 0.16), WOOD, True),
    ("Guard", (0.0, -0.08, 0.02), (0.05, 0.03, 0.1), DARK, False),
    ("Grip", (0.0, -0.11, 0.11), (0.055, 0.13, 0.08), WOOD, True),
    ("Stock", (0.0, -0.04, 0.3), (0.06, 0.1, 0.3), WOOD, True),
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


def upright(at: Vector, to: Vector) -> Matrix:
    """Work out the turn that aims a camera at a point with Y as up.

    A Blender camera looks down its own -Z axis, with its own Y axis as the
    top of the picture. The three columns of the matrix say where the
    camera's X, Y and Z axes point in the world. This is the same right, up,
    back recipe the game uses to hang the gun off the player's eye.

    Args:
        at: Where the camera stands, in meters.
        to: The point the camera looks at, in meters.

    Returns:
        The camera's rotation as a 3x3 matrix.
    """
    forward = (to - at).normalized()
    right = forward.cross(Vector((0.0, 1.0, 0.0))).normalized()
    up = right.cross(forward)
    return Matrix((right, up, -forward)).transposed()


def add_upright_camera() -> None:
    """Place the figure camera, aimed at the middle of the gun with Y as up.

    The studio's own camera is set for larger props, so the figures use this
    closer camera instead.

    Returns:
        None.
    """
    bpy.ops.object.camera_add(location=CAMERA_AT)
    cam = bpy.context.active_object
    cam.rotation_euler = upright(Vector(CAMERA_AT), Vector(CAMERA_TO)).to_euler()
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
    br.render(str(OUT / f"WEEK026-FIG{number:02d}.png"))


def build_clay_gun() -> int:
    """Build the gun one clay box at a time, rendering after each stage.

    Returns:
        The number of figures rendered.
    """
    fresh_studio()
    number = 0
    for name, center, size, rgb, render in STEPS:
        bl.add_box(name, center, size, clay(f"Clay{name}", rgb))
        if render:
            number += 1
            shot(number)
    bl.check_coplanar()
    return number


def build_real_gun(number: int, bevel: float) -> None:
    """Build the finished gun as the engine does, then render it.

    Args:
        number: The figure number to write.
        bevel: How wide to round the gun's edges, in meters.

    Returns:
        None.
    """
    fresh_studio()
    bp.build_gun(bp.prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    shot(number)


def main() -> None:
    """Render every gun figure of the week.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    done = build_clay_gun()
    build_real_gun(done + 1, FINE_BEVEL)
    build_real_gun(done + 2, bl.BEVEL)


if __name__ == "__main__":
    main()
