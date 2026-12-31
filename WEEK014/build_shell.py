#!/usr/bin/env python3
r"""Build the bare shell of the level for Week 14 and render its stages.

The shell is the level with nothing in it: one floor slab, one ceiling slab,
seven walls cut by four doorways, and a casing round each doorway. This script
builds it by calling the real functions of ``engine/build_level.py``, so the
shell it makes is the one the finished game stands on. The only thing it
swaps is the look: every surface gets a plain grey material, because textures
belong to a later week.

Run it headless, with no Blender window, from the ``WEEK014`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_shell.py

It writes ``out/shell.glb`` for the viewer, renders ``WEEK014-FIG01.png``
through ``WEEK014-FIG05.png`` into ``img/``, and prints the numbers the
chapter works out by hand. It never writes into ``engine/``.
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

#: Where the shell model is written.
OUT: Path = HERE / "out"
#: Where the stage figures are written.
IMG: Path = HERE / "img"
#: How bright each plain material is, from 0 (black) to 1 (white).
GREYS: dict[str, float] = {"floor": 0.25, "ceiling": 0.4, "wall": 0.6, "trim": 0.1}
#: The middle of the whole level on the floor, as x, y, z.
MIDDLE: tuple[float, float, float] = (bl.PITCH / 2.0, 0.0, -bl.PITCH / 2.0)
#: The middle of the doorway between rooms A and D, at half its height.
DOORWAY: tuple[float, float, float] = (bl.PITCH / 2.0, 1.5, 0.0)


def plain(name: str, grey: float) -> bpy.types.Material:
    """Make one plain grey material with no texture.

    Args:
        name: The material's name, as it appears in the glTF.
        grey: The brightness from 0 (black) to 1 (white).

    Returns:
        The new material.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (grey, grey, grey, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat


def plain_materials() -> dict[str, bpy.types.Material]:
    """Make the plain materials the shell functions ask for by name.

    Returns:
        A mapping from ``floor``, ``ceiling``, ``wall`` and ``trim`` to a grey.
    """
    return {key: plain(key, grey) for key, grey in GREYS.items()}


def lift_ceiling() -> None:
    """Take the ceiling slab off, so a figure can look down into the rooms.

    Returns:
        None.
    """
    bpy.data.objects.remove(bpy.data.objects["Ceiling"], do_unlink=True)


def studio(
    eye: tuple[float, float, float],
    target: tuple[float, float, float],
    lens: float,
    power: float,
) -> None:
    """Light the scene and aim the figure camera.

    Args:
        eye: Where the camera stands, as x, y, z in meters.
        target: The point the camera looks at, as x, y, z in meters.
        lens: The focal length in millimeters; shorter sees more of the scene.
        power: A factor on the studio lights, so pale grey is not washed out.

    Returns:
        None.
    """
    br.studio(target, -0.5, 14.0)
    br.add_camera(eye, target)
    bpy.context.scene.camera.data.lens = lens
    for light in bpy.data.lights:
        light.energy *= power


def shot(number: int) -> None:
    """Render one numbered figure of the week.

    Args:
        number: The figure number, from 1 up.

    Returns:
        None.
    """
    br.render(str(IMG / f"WEEK014-FIG{number:02d}.png"))


def stage_floor() -> None:
    """Figure 1: the one floor slab, with the ceiling lifted off.

    Returns:
        None.
    """
    bl.clear_scene()
    bl.build_shell(plain_materials())
    lift_ceiling()
    studio((12.0, 34.0, 14.0), MIDDLE, 28.0, 0.4)
    shot(1)


def one_room(mat: dict[str, bpy.types.Material]) -> None:
    """Build room A alone: a floor, four walls and one doorway.

    This is the warm-up the chapter also builds by hand in the Blender window.

    Args:
        mat: The plain materials.

    Returns:
        None.
    """
    h, t = bl.HALF, bl.WALL_T
    bl.slab("Floor", (-h - t, h + t), (-0.25, 0.0), (-h - t, h + t), mat["floor"])
    bl.wall("Near", (h, h + t), (-h - t, h + t), True, mat)
    bl.wall("Far", (-h - t, -h), (-h - t, h + t), True, mat)
    bl.wall("Left", (-h - t, -h), (-h, h), False, mat)
    bl.wall("Right", (h, h + t), (-h, h), False, mat, (0.0,))


def stage_room() -> None:
    """Figure 2: one room on its own, seen from above.

    Returns:
        None.
    """
    bl.clear_scene()
    one_room(plain_materials())
    studio((-9.0, 18.0, 15.0), (0.0, 1.0, 0.0), 35.0, 0.4)
    shot(2)


def stage_walls() -> None:
    """Figure 3: the floor and all seven walls, with the ceiling lifted off.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    lift_ceiling()
    studio((12.0, 34.0, 14.0), MIDDLE, 28.0, 0.4)
    shot(3)


def stage_doorway() -> None:
    """Figures 4 and 5: one doorway close up, bare and then cased.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    lift_ceiling()
    studio((0.5, 2.25, 4.5), DOORWAY, 40.0, 0.6)
    shot(4)
    bl.casing(0, bl.DOORWAYS[0][0], bl.DOORWAYS[0][1], bl.DOORWAYS[0][2], mat["trim"])
    shot(5)


def build_all() -> None:
    """Build the whole shell: floor, ceiling, walls and the four casings.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])


def report() -> None:
    """Print the numbers the chapter works out by hand, to check them.

    Returns:
        None.
    """
    far, near = -bl.PITCH - bl.HALF, bl.HALF
    print("spans InnerV:", bl.spans(far, near, (0.0, -bl.PITCH), bl.DOOR_W / 2.0))
    for name, (cx, cz) in zip("ABCD", bl.ROOMS):
        print("room", name, {side: bl.side_doors(cx, cz, side) for side in "NSEW"})
    print("boxes:", len(bl.BOXES), "solids:", len(bl.SOLIDS))
    bl.print_solids()


def export_glb(path: Path) -> None:
    """Write the whole scene to one glTF binary file, keeping Y as up.

    The engine's own ``export`` always writes ``engine/assets/level.glb``. This
    is the same call with a path of our choosing, so the game's file is safe.

    Args:
        path: The ``.glb`` file to write.

    Returns:
        None.
    """
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=False)
    print(f"wrote {path}")


def main() -> None:
    """Render the stage figures, then build and export the whole shell.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    stage_floor()
    stage_room()
    stage_walls()
    stage_doorway()
    build_all()
    report()
    export_glb(OUT / "shell.glb")


if __name__ == "__main__":
    main()
