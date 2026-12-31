#!/usr/bin/env python3
r"""Build the Week 13 scene in Blender: a crate and a lid on a floor slab.

This is the first Blender script of the book. It makes three boxes with the
real ``clear_scene`` and ``add_box`` functions of ``engine/build_level.py``,
the script that builds the game's level in the coming weeks. Every size is a
binary fraction of a meter, the scene is mirror-symmetric about the origin,
and Y is up, the same as in the game.

Run it headless, with no Blender window, from the ``WEEK013`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_box.py

It writes ``out/box.glb`` and prints the low and high corner of every box.
"""

from __future__ import annotations

import sys
from pathlib import Path

import bpy

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import build_level as bl  # noqa: E402 (needs the path line above first)

#: The glTF file this script writes.
OUT: Path = HERE / "out" / "box.glb"

#: Three numbers that belong together: x, y, z or red, green, blue.
Triple = tuple[float, float, float]

#: Each box as name, center, size and colour. Centers and sizes are in meters.
PARTS: tuple[tuple[str, Triple, Triple, Triple], ...] = (
    ("Floor", (0.0, -0.125, 0.0), (8.0, 0.25, 8.0), (0.35, 0.37, 0.40)),
    ("Crate", (0.0, 0.5, 0.0), (1.0, 1.0, 1.0), (0.80, 0.40, 0.10)),
    ("Lid", (0.0, 1.125, 0.0), (0.5, 0.25, 0.5), (0.15, 0.45, 0.80)),
)


def paint(name: str, rgb: Triple) -> bpy.types.Material:
    """Make a plain material of one flat colour.

    Args:
        name: The material's name, as it appears in the glTF.
        rgb: The colour as red, green, blue, each from 0 to 1.

    Returns:
        The new material.
    """
    mat = bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    return mat


def build() -> None:
    """Empty the scene, then add every box in PARTS.

    Returns:
        None.
    """
    bl.clear_scene()
    for name, center, size, rgb in PARTS:
        bl.add_box(name, center, size, paint(name, rgb))


def report() -> None:
    """Print the low and high corner of every box that was added.

    Returns:
        None.
    """
    for name, lo, hi in bl.BOXES:
        print(f"{name}: low {lo} high {hi}")


def export() -> None:
    """Write the whole scene to ``out/box.glb`` next to this script.

    Returns:
        None.
    """
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(OUT),
        export_format="GLB",
        export_yup=False,
    )
    print(f"wrote {OUT}")


def main() -> None:
    """Build the scene, print its boxes and export it to glTF.

    Returns:
        None.
    """
    build()
    report()
    export()


if __name__ == "__main__":
    main()
