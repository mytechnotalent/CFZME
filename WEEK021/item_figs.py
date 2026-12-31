#!/usr/bin/env python3
r"""Render the step-by-step figures of the gear piece for Week 21.

The week builds the piece the player collects: a gear made of a flat rim, a
thicker hub through its middle and eight square teeth round its edge. This
script builds the gear one stage at a time in plain clay colours and renders a
figure after each stage, then builds the real gear with ``build_item`` from the
engine, with its rounded edges and gold texture, and renders that too. A last
figure stands the real gear over a clay pedestal built by the level's own
``pedestal`` function, at the height the game draws it. The modelling helpers
come straight from ``engine/build_level.py`` and ``engine/build_props.py``, so
the figures always match the game.

Run it headless, with no Blender window, from the ``WEEK021`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python item_figs.py

It writes ``WEEK021-FIG01.png`` through ``WEEK021-FIG05.png`` into ``img/``.
"""

from __future__ import annotations

import math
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

#: Where the gear figures are written.
OUT: Path = HERE / "img"
#: The camera's focal length in millimeters; shorter sees more of the scene.
CAMERA_LENS: float = 35.0

#: The close studio for the gear alone: the point to look at, the floor
#: height, how far the lights stand back, and where the camera stands.
GEAR_AIM: tuple[float, float, float] = (0.0, 0.0, 0.0)
GEAR_FLOOR: float = -0.4
GEAR_REACH: float = 0.8
GEAR_CAMERA: tuple[float, float, float] = (0.7, 0.35, -1.3)

#: The wider studio for the gear over its pedestal.
STAND_AIM: tuple[float, float, float] = (0.0, 0.8, 0.0)
STAND_FLOOR: float = 0.0
STAND_REACH: float = 1.9
STAND_CAMERA: tuple[float, float, float] = (1.6, 1.5, -3.2)

#: How high the game draws a piece, in meters: the Y of every ITEM_START row.
ITEM_Y: float = 1.25

#: The clay colours of the rim and teeth, and of the hub, as red, green, blue.
CLAY_GOLD: tuple[float, float, float] = (0.78, 0.60, 0.22)
CLAY_DARK: tuple[float, float, float] = (0.30, 0.31, 0.34)
CLAY_STONE: tuple[float, float, float] = (0.62, 0.62, 0.60)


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


def upright(at: Vector, aim: Vector) -> Matrix:
    """Work out the turn that aims a camera at a point with Y as up.

    A Blender camera looks down its own -Z axis, with its own Y axis as the
    top of the picture. The three columns of the matrix say where the
    camera's X, Y and Z axes point in the world.

    Args:
        at: Where the camera stands, in meters.
        aim: The point the camera looks at, in meters.

    Returns:
        The camera's rotation as a 3x3 matrix.
    """
    forward = (aim - at).normalized()
    right = forward.cross(Vector((0.0, 1.0, 0.0))).normalized()
    up = right.cross(forward)
    return Matrix((right, up, -forward)).transposed()


def add_upright_camera(at: tuple[float, float, float], aim: tuple[float, float, float]) -> None:
    """Place the figure camera, aimed at a point with Y as up.

    The studio's own camera keeps Blender's Z as up, which would show the gear
    lying on its side, so the figures use this camera instead.

    Args:
        at: Where the camera stands, as x, y, z in meters.
        aim: The point the camera looks at, as x, y, z in meters.

    Returns:
        None.
    """
    bpy.ops.object.camera_add(location=at)
    cam = bpy.context.active_object
    cam.rotation_euler = upright(Vector(at), Vector(aim)).to_euler()
    cam.data.lens = CAMERA_LENS
    bpy.context.scene.camera = cam


def fresh_studio(
    aim: tuple[float, float, float],
    floor_y: float,
    reach: float,
    camera_at: tuple[float, float, float],
) -> None:
    """Empty the scene and set up the lights, floor and camera again.

    Args:
        aim: The point the lights and the camera look at.
        floor_y: The height of the studio floor, in meters.
        reach: How far back the studio lights stand, roughly the object's size.
        camera_at: Where the figure camera stands.

    Returns:
        None.
    """
    bl.clear_scene()
    br.studio(aim, floor_y, reach)
    add_upright_camera(camera_at, aim)


def shot(number: int) -> None:
    """Render one numbered figure of the week.

    Args:
        number: The figure number, from 1 up.

    Returns:
        None.
    """
    br.render(str(OUT / f"WEEK021-FIG{number:02d}.png"))


def clay_teeth(material: bpy.types.Material) -> None:
    """Add the eight clay teeth, with the same numbers ``build_item`` uses.

    Args:
        material: The clay material for the teeth.

    Returns:
        None.
    """
    for i in range(8):
        a = i / 8.0 * math.tau
        bl.add_box(f"Tooth{i}", (0.3 * math.cos(a), 0.3 * math.sin(a), 0.0), (0.1, 0.1, 0.12), material)


def build_clay_gear() -> None:
    """Build the gear one clay stage at a time, rendering after each stage.

    Returns:
        None.
    """
    fresh_studio(GEAR_AIM, GEAR_FLOOR, GEAR_REACH, GEAR_CAMERA)
    gold = clay("ClayGold", CLAY_GOLD)
    bp.add_cyl("GearRim", (0.0, 0.0, 0.0), 0.26, 0.1, gold, vertical=False)
    shot(1)
    bp.add_cyl("GearHub", (0.0, 0.0, 0.0), 0.1, 0.16, clay("ClayDark", CLAY_DARK), vertical=False)
    shot(2)
    clay_teeth(gold)
    shot(3)


def build_real_gear() -> None:
    """Build the finished gear as the engine does, then render it.

    Returns:
        None.
    """
    fresh_studio(GEAR_AIM, GEAR_FLOOR, GEAR_REACH, GEAR_CAMERA)
    bp.build_item(bp.prop_materials())
    bl.bevel_all()
    bl.uv_all()
    shot(4)


def build_gear_on_pedestal() -> None:
    """Stand the real gear over a clay pedestal, at the height the game uses.

    The gear is built and finished first, then every part of it is lifted to
    ``ITEM_Y``. The pedestal is added after the bevel so its clay boxes keep
    the level's own sizes.

    Returns:
        None.
    """
    fresh_studio(STAND_AIM, STAND_FLOOR, STAND_REACH, STAND_CAMERA)
    bp.build_item(bp.prop_materials())
    bl.bevel_all()
    bl.uv_all()
    for obj in [o for o in bpy.data.objects if o.name.startswith(("Gear", "Tooth"))]:
        obj.location.y += ITEM_Y
    stone = clay("ClayStone", CLAY_STONE)
    bl.pedestal("Pedestal", 0.0, 0.0, {"trim": clay("ClayTrim", CLAY_DARK), "stone": stone})
    shot(5)


def main() -> None:
    """Render every gear figure of the week.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    build_clay_gear()
    build_real_gear()
    build_gear_on_pedestal()


if __name__ == "__main__":
    main()
