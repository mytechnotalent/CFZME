#!/usr/bin/env python3
r"""Build the hunter drone step by step, render each step, and export it.

The week models the game's enemy, a quadcopter drone. This script builds the
whole drone with ``build_drone`` from the engine in plain clay colours, then
shows it one stage at a time by hiding the parts that a stage has not reached
yet, and renders a figure of each stage. It then builds the drone and its
rotor again with their real steel and paint, renders them from the front,
from above and from below, and exports both models. One more figure shows the
smeared texture that a turned cylinder gets when it is laid out like a box.

Every modelling function comes straight from ``engine/build_level.py`` and
``engine/build_props.py``, so the figures always match the game. Nothing is
written into the ``engine`` folder.

Run it headless, with no Blender window, from the ``WEEK024`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_drone_steps.py

It writes ``WEEK024-FIG01.png`` through ``WEEK024-FIG11.png`` into ``img/``,
and ``drone.glb`` and ``rotor.glb`` into ``out/``.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

import bpy

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402
import build_props as bp  # noqa: E402

#: Where the figures are written.
IMG: Path = HERE / "img"
#: Where this week's own copies of the two models are written.
OUT: Path = HERE / "out"
#: The height of the studio floor: the drone hovers well above it.
FLOOR_Y: float = -0.625
#: Roughly the drone's size in meters, for placing lights and cameras.
REACH: float = 1.0
#: Roughly the rotor's size in meters.
ROTOR_REACH: float = 0.5
#: The finer bevel the rotor gets, 1/256 m, the same value ``main`` uses.
ROTOR_BEVEL: float = 0.00390625

#: A camera a little above the drone, to show its top and its X of booms.
HIGH: tuple[float, float, float] = (1.375, 1.0, -1.875)
#: A camera a little below the drone, to show what hangs under the hull.
LOW: tuple[float, float, float] = (1.375, -0.25, -1.875)
#: A camera straight in front of the drone, level with it.
FRONT: tuple[float, float, float] = (0.0, 0.125, -2.25)
#: A camera almost straight above the drone.
ABOVE: tuple[float, float, float] = (0.0, 2.25, -0.25)
#: A camera under the drone, looking up at its belly.
BELOW: tuple[float, float, float] = (0.75, -1.75, -1.25)

#: A camera above and beside the rotor, close enough to fill the picture.
ROTOR_AT: tuple[float, float, float] = (0.5, 0.5, -0.75)
#: The focal length of every camera in millimeters; shorter sees more.
LENS: float = 35.0

#: The corner nearest the camera: +X and -Z, named the way ``drone_corner`` does.
NEAR: str = "C1.0-1.0"

#: The clay colour of each material key the drone uses.
CLAY: dict[str, tuple[float, float, float]] = {
    "shell": (0.62, 0.20, 0.16),
    "motor": (0.14, 0.14, 0.16),
    "gear": (0.80, 0.62, 0.22),
    "prop": (0.66, 0.68, 0.72),
}

#: Each clay stage: the name prefixes of the parts shown, and the camera.
STAGES: tuple[tuple[tuple[str, ...], tuple[float, float, float]], ...] = (
    (("Hull",), HIGH),
    (("Hull", "Lid", "Puck", "Belly"), LOW),
    (("Hull", "Lid", "Puck", "Belly", NEAR + "Boom"), HIGH),
    (("Hull", "Lid", "Puck", "Belly", NEAR), HIGH),
    (("Hull", "Lid", "Puck", "Belly", "C1.0", "C-1.0"), HIGH),
    (("Hull", "Lid", "Puck", "Belly", "C1.0", "C-1.0", "Camera", "Lens"), LOW),
)


def clay(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
    """Make a plain matte clay material for the form-only stages.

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


def clay_materials() -> dict[str, bpy.types.Material]:
    """Make one clay material for every key in ``CLAY``.

    Returns:
        A mapping from a material key to its clay material.
    """
    return {key: clay(f"Clay{key}", rgb) for key, rgb in CLAY.items()}


def meshes() -> list[bpy.types.Object]:
    """List every mesh object in the scene.

    Returns:
        The mesh objects, in no special order.
    """
    return [obj for obj in bpy.data.objects if obj.type == "MESH"]


def studio(reach: float, floor: bool) -> None:
    """Set up the grey world and the lights, with or without a floor.

    Args:
        reach: Roughly the size of the object, in meters.
        floor: True to lay the ground plane under the object.

    Returns:
        None.
    """
    br.set_world()
    if floor:
        br.add_ground(FLOOR_Y)
    k = (reach / 1.3) ** 2
    br.add_area((reach, reach * 1.6, -reach), 130.0 * k, reach)
    br.add_area((-reach * 1.3, reach, reach * 0.8), 70.0 * k, reach)
    br.add_area((0.0, -reach * 1.5, -reach * 0.5), 60.0 * k, reach)


def shot(number: int, camera_at: tuple[float, float, float]) -> None:
    """Aim a new camera at the origin and render one numbered figure.

    Args:
        number: The figure number, from 1 up.
        camera_at: Where the camera stands, as x, y, z in meters.

    Returns:
        None.
    """
    br.add_camera(camera_at, (0.0, 0.0, 0.0))
    bpy.context.scene.camera.data.lens = LENS
    br.render(str(IMG / f"WEEK024-FIG{number:02d}.png"))


def show_only(parts: list[bpy.types.Object], prefixes: tuple[str, ...]) -> None:
    """Hide every part from the render unless its name starts with a prefix.

    Args:
        parts: The drone's parts.
        prefixes: The beginnings of the names of the parts to show.

    Returns:
        None.
    """
    for part in parts:
        part.hide_render = not part.name.startswith(prefixes)


def clay_stages() -> None:
    """Build the whole drone in clay and render it one stage at a time.

    Returns:
        None.
    """
    bl.clear_scene()
    bp.build_drone(clay_materials())
    parts = meshes()
    studio(REACH, True)
    for number, (prefixes, camera_at) in enumerate(STAGES, start=1):
        show_only(parts, prefixes)
        shot(number, camera_at)


def export(name: str) -> None:
    """Write the current scene to ``out/<name>.glb`` in this week's folder.

    The options are the same ones ``export_glb`` in the engine uses. Only the
    folder differs, so the game's own files are never touched.

    Args:
        name: The model's file name without extension.

    Returns:
        None.
    """
    out = OUT / f"{name}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        export_yup=False,
        export_tangents=True,
        export_normals=True,
        export_texcoords=True,
    )
    print(f"wrote {out}")


def build(name: str, builder: Callable[[dict[str, bpy.types.Material]], None], bevel: float) -> None:
    """Build one prop the way ``build_one`` does, and export it to ``out/``.

    Args:
        name: The model's file name without extension.
        builder: The engine function that models the prop.
        bevel: How wide to round the prop's edges, in meters.

    Returns:
        None.
    """
    bl.clear_scene()
    builder(bp.prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    print(f"{name}: {len(meshes())} meshes")
    export(name)


def real_drone() -> None:
    """Build, export and render the finished drone from three sides.

    Returns:
        None.
    """
    build("drone", bp.build_drone, bl.BEVEL)
    studio(REACH, True)
    shot(7, FRONT)
    shot(8, ABOVE)
    bpy.data.objects["Plane"].hide_render = True
    shot(9, BELOW)


def real_rotor() -> None:
    """Build, export and render the finished rotor on its own.

    Returns:
        None.
    """
    build("rotor", bp.build_rotor, ROTOR_BEVEL)
    studio(ROTOR_REACH, True)
    shot(10, ROTOR_AT)


def smeared_hull() -> None:
    """Render two hulls side by side: box UVs on the left, own UVs on the right.

    Both are made by ``add_cyl``. The left one then has its ``own_uv`` mark
    taken away, so ``uv_all`` lays it out as if it were a box.

    Returns:
        None.
    """
    bl.clear_scene()
    mats = bp.prop_materials()
    wrong = bp.add_cyl("Wrong", (0.3125, 0.0, 0.0), 0.25, 0.125, mats["shell"])
    del wrong["own_uv"]
    bp.add_cyl("Right", (-0.3125, 0.0, 0.0), 0.25, 0.125, mats["shell"])
    bl.bevel_all()
    bl.uv_all()
    studio(REACH, True)
    shot(11, (0.0, 0.75, -1.25))


def main() -> None:
    """Render every figure of the week and export the two models.

    Returns:
        None.
    """
    IMG.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    clay_stages()
    real_drone()
    real_rotor()
    smeared_hull()


if __name__ == "__main__":
    main()
