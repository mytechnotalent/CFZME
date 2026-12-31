#!/usr/bin/env python3
r"""Finish the four rooms in plain colours and prove them free of z-fighting.

Week 14 built the shell of the level: one floor, one ceiling, the walls and the
four cased doorways. This script adds the finish of Week 15 on top of it: the
four mouldings on every wall, the corner pilasters, the ceiling beams, the lamp
panels, the crate stacks and the pedestals. Every box is made by the real
functions of ``engine/build_level.py``, so the rooms here are the rooms of the
finished game, only without textures or baked light. Those come in Weeks 16
and 17, so every surface here wears one flat colour.

The script does five jobs, in this order:

1. Builds two crates that share three face planes, runs the z-fighting check on
   them, and prints the error the check raises. That pair is saved too.
2. Builds the finished rooms and runs the same check on them.
3. Prints the collision table the build recorded, as C code.
4. Exports the rooms to ``out/rooms.glb`` for the C viewer of this week.
5. Renders the five stage figures of the chapter into ``img/``.

Run it headless, with no Blender window, from the ``WEEK015`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_rooms.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import bpy

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402

#: Where the models of this week are written.
OUT: Path = HERE / "out"
#: Where the figures of this week are written.
IMG: Path = HERE / "img"
#: The height of the studio floor, just under the level's floor slab.
FLOOR_Y: float = -0.28125
#: How far back the studio sets its lights, roughly the size of one room.
REACH: float = 12.0
#: How much of the studio's light to keep; it is tuned for small props.
LIGHT: float = 0.45

#: One flat colour for each material key the engine's functions ask for.
COLORS: dict[str, tuple[float, float, float]] = {
    "floor": (0.30, 0.31, 0.33),
    "wall": (0.74, 0.73, 0.70),
    "wainscot": (0.42, 0.44, 0.48),
    "trim": (0.12, 0.13, 0.15),
    "ceiling": (0.55, 0.55, 0.57),
    "lamp": (1.00, 0.96, 0.82),
    "crate": (0.62, 0.45, 0.26),
    "stone": (0.56, 0.56, 0.54),
}

#: Each figure as its number, the build stage it shows, where the camera
#: stands, the point it looks at, and its lens in millimeters.
FIGURES: tuple[tuple[int, int, tuple[float, float, float], tuple[float, float, float], float], ...] = (
    (1, 1, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (2, 2, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (3, 3, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (4, 4, (-1.5, 2.6, 0.5), (2.2, 0.5, -4.0), 24.0),
    (5, 4, (-9.0, 11.0, 9.0), (0.0, 0.5, 0.0), 30.0),
)


def plain(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
    """Make a matte material of one flat colour.

    Args:
        name: The material's name, as it appears in the glTF.
        rgb: The colour as red, green, blue from 0 to 1.

    Returns:
        The new material.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def plain_materials() -> dict[str, bpy.types.Material]:
    """Make one plain material for every key the engine's functions look up.

    The engine's ``build_materials`` makes textured materials under these same
    keys. Handing over a dictionary with the same keys lets every engine
    function run unchanged, in flat colour.

    Returns:
        A mapping from each key in COLORS to its plain material.
    """
    return {key: plain(key, rgb) for key, rgb in COLORS.items()}


def build_stage(stage: int, mat: dict[str, bpy.types.Material]) -> None:
    """Build the level up to one stage of the week, from an empty scene.

    Stage 1 is the shell of Week 14. Stage 2 adds only the mouldings. Stage 3
    is the whole room finish. Stage 4 adds the furniture.

    Args:
        stage: How far to build, from 1 to 4.
        mat: The plain materials.

    Returns:
        None.
    """
    bl.clear_scene()
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
    if stage == 2:
        mouldings_only(mat)
    if stage >= 3:
        for r, (cx, cz) in enumerate(bl.ROOMS):
            bl.room_finish(r, cx, cz, mat)
    if stage >= 4:
        bl.build_furniture(mat)


def mouldings_only(mat: dict[str, bpy.types.Material]) -> None:
    """Run the four mouldings round every room and nothing else, for Figure 2.

    This is the first loop of ``room_finish``, repeated for each room.

    Args:
        mat: The plain materials.

    Returns:
        None.
    """
    for r, (cx, cz) in enumerate(bl.ROOMS):
        for side in "NSEW":
            for name, y, proud, key in bl.MOULDINGS:
                bl.moulding(f"R{r}{name}", cx, cz, side, y, proud, mat[key])


def export(path: Path) -> None:
    """Write the whole scene to one glTF binary file, keeping Y as up.

    The engine's own ``export`` always writes ``engine/assets/level.glb``, the
    finished game's level, so this week uses its own copy of that call with a
    path of its own.

    Args:
        path: The ``.glb`` file to write.

    Returns:
        None.
    """
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=False)
    print(f"wrote {path}")


def show_failure(mat: dict[str, bpy.types.Material]) -> None:
    """Build two crates pushed into each other and let the check catch them.

    Both crates stand on the floor and are one meter tall, and the second is
    pushed half a meter into the first. Their tops, fronts and backs share a
    plane where they overlap.

    Args:
        mat: The plain materials.

    Returns:
        None.
    """
    bl.clear_scene()
    bl.slab("Floor", (-2.0, 3.5), (-0.25, 0.0), (-2.5, 3.0), mat["floor"])
    bl.slab("CrateA", (0.0, 1.0), (0.0, 1.0), (0.0, 1.0), mat["crate"])
    bl.slab("CrateB", (0.5, 1.5), (0.0, 1.0), (0.0, 1.0), mat["stone"])
    try:
        bl.check_coplanar()
    except SystemExit as stop:
        print(f"caught on purpose: {stop}")
    export(OUT / "zfight.glb")


def cut_away() -> int:
    """Hide the ceiling and the two near walls of room A from the renders.

    A box is hidden if it is the ceiling, or lies wholly in the strip along
    room A's +Z wall, or wholly in the strip along its -X wall. That opens the
    room like a doll's house, so the camera can see in.

    Returns:
        How many boxes were hidden.
    """
    hidden = 0
    for name, lo, hi in bl.BOXES:
        if name == "Ceiling" or lo[2] >= 5.5 or hi[0] <= -5.5:
            bpy.data.objects[name].hide_render = True
            hidden += 1
    return hidden


def dim_lights() -> None:
    """Turn every studio light down to the fraction LIGHT of its power.

    Returns:
        None.
    """
    for light in bpy.data.lights:
        light.energy *= LIGHT


def figure(
    number: int,
    stage: int,
    eye: tuple[float, float, float],
    target: tuple[float, float, float],
    lens: float,
    mat: dict[str, bpy.types.Material],
) -> None:
    """Build one stage, open the room, and render one numbered figure.

    Args:
        number: The figure number, from 1 up.
        stage: The build stage to show, from 1 to 4.
        eye: Where the camera stands, as x, y, z in meters.
        target: The point the camera looks at.
        lens: The camera's focal length in millimeters; shorter sees more.
        mat: The plain materials.

    Returns:
        None.
    """
    build_stage(stage, mat)
    print(f"figure {number}: stage {stage}, {cut_away()} boxes hidden")
    br.studio((0.0, 0.0, 0.0), FLOOR_Y, REACH)
    dim_lights()
    br.add_camera(eye, target)
    bpy.context.scene.camera.data.lens = lens
    br.render(str(IMG / f"WEEK015-FIG{number:02d}.png"))


def main() -> None:
    """Show the failing case, build and prove the rooms, export and render.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    mat = plain_materials()
    show_failure(mat)
    build_stage(4, mat)
    bl.check_coplanar()
    bl.print_solids()
    export(OUT / "rooms.glb")
    for number, stage, eye, target, lens in FIGURES:
        figure(number, stage, eye, target, lens, mat)


if __name__ == "__main__":
    main()
