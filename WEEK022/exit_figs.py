#!/usr/bin/env python3
r"""Render the step-by-step figures of the exit pillar for Week 22.

The week builds the exit pillar from seven boxes: a square column, a base, a
cap, and one small status panel on each of the four sides. This script builds
the pillar in three stages in plain clay colours and renders a figure after
each stage, then builds the real pillar with ``build_exit`` from the engine,
with its rounded edges and steel textures, and renders that too. The modelling
helpers come straight from ``engine/build_level.py`` and
``engine/build_props.py``, so the figures always match the game.

Run it headless, with no Blender window, from the ``WEEK022`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python exit_figs.py

It writes ``WEEK022-FIG01.png`` through ``WEEK022-FIG04.png`` into ``img/``.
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

#: Where the pillar figures are written.
OUT: Path = HERE / "img"
#: How far back the studio pulls its camera, roughly the pillar's size in meters.
REACH: float = 2.9
#: The height of the studio floor, at the bottom face of the pillar's base.
FLOOR_Y: float = -1.5
#: Where the figure camera stands: off one corner, so two sides are in view.
CAMERA_AT: tuple[float, float, float] = (3.4, 0.9, -4.8)
#: The camera's focal length in millimeters; shorter sees more of the scene.
CAMERA_LENS: float = 35.0

#: One box as name, center, size and clay colour.
Step = tuple[str, tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]

#: The clay colours: light steel for the column, dark steel for the trim.
LIGHT: tuple[float, float, float] = (0.62, 0.64, 0.68)
DARK: tuple[float, float, float] = (0.30, 0.31, 0.34)

#: The boxes of the pillar in three stages; a figure is rendered after each
#: stage. The centers and sizes are the same numbers ``build_exit`` uses.
STAGES: tuple[tuple[Step, ...], ...] = (
    (("Column", (0.0, 0.0, 0.0), (1.0, 2.5, 1.0), LIGHT),),
    (
        ("Base", (0.0, -1.375, 0.0), (1.25, 0.25, 1.25), DARK),
        ("Cap", (0.0, 1.375, 0.0), (1.25, 0.25, 1.25), DARK),
    ),
    (
        ("PanelX-1.0", (-0.53125, 0.0, 0.0), (0.0625, 1.0, 0.5), DARK),
        ("PanelZ-1.0", (0.0, 0.0, -0.53125), (0.5, 1.0, 0.0625), DARK),
        ("PanelX1.0", (0.53125, 0.0, 0.0), (0.0625, 1.0, 0.5), DARK),
        ("PanelZ1.0", (0.0, 0.0, 0.53125), (0.5, 1.0, 0.0625), DARK),
    ),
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
    """Place the figure camera, aimed at the pillar's center with Y as up.

    The studio's own camera stands further back than these figures need, so
    they use this closer camera instead.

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
    br.render(str(OUT / f"WEEK022-FIG{number:02d}.png"))


def add_stage(stage: tuple[Step, ...]) -> None:
    """Add every clay box of one stage to the scene.

    Args:
        stage: The boxes of the stage, as rows of the ``STAGES`` table.

    Returns:
        None.
    """
    for name, center, size, rgb in stage:
        bl.add_box(name, center, size, clay(f"Clay{name}", rgb))


def build_clay_pillar() -> None:
    """Build the pillar one clay stage at a time, rendering after each stage.

    Returns:
        None.
    """
    fresh_studio()
    for number, stage in enumerate(STAGES, start=1):
        add_stage(stage)
        shot(number)
    bl.check_coplanar()


def build_real_pillar() -> None:
    """Build the finished pillar as the engine does, then render it.

    Returns:
        None.
    """
    fresh_studio()
    bp.build_exit(bp.prop_materials())
    bl.bevel_all()
    bl.uv_all()
    shot(len(STAGES) + 1)


def main() -> None:
    """Render every pillar figure of the week.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    build_clay_pillar()
    build_real_pillar()


if __name__ == "__main__":
    main()
