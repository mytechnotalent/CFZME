#!/usr/bin/env python3
r"""Build the textured level for Week 16 and render the week's figures.

The week dresses the grey level of Weeks 13 to 15 in real surfaces: a PBR
material for every surface, a UV layout that says where each texture lands,
and a small bevel on every trim piece and prop. This script calls the real
functions of ``engine/build_level.py`` in the same order its ``build`` does,
and stops before the lighting bake, which belongs to Week 17.

It builds the level four times, one stage richer each time, and renders the
same corner of room A after each stage. The last stage is the full one, and
that is the one it exports. It also draws the UV layout of one crate stack
over the crate's own texture, and renders one prop from
``engine/build_props.py`` as a first look at how the props are dressed.

Run it headless, with no Blender window, from the ``WEEK016`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_textured.py

It writes ``out/textured.glb`` and ``img/WEEK016-FIG06.png`` through
``img/WEEK016-FIG13.png``. It never writes into ``engine/``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
import numpy as np

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402
import build_props as bp  # noqa: E402

#: Where the figures are written.
IMG: Path = HERE / "img"
#: Where the textured level is written.
OUT: Path = HERE / "out"

#: The wide view of room A's corner: where the camera stands and looks.
WIDE: tuple[tuple[float, float, float], tuple[float, float, float]] = (
    (-1.25, 1.5, 1.0),
    (-5.25, 0.75, 5.25),
)
#: The close view of the crate stack's edge, for the bevel figures.
CLOSE: tuple[tuple[float, float, float], tuple[float, float, float]] = (
    (-3.375, 1.375, 3.5),
    (-4.0, 1.0, 4.0),
)
#: The figure lamps of room A as position, watts and size in meters.
LAMPS: tuple[tuple[tuple[float, float, float], float, float], ...] = (
    ((-2.0, 3.5, 3.0), 500.0, 1.5),
    ((-4.5, 2.5, 0.5), 200.0, 1.0),
)
#: The crate whose UV layout is drawn: the big crate in room A's corner.
UV_OBJECT: str = "R0Crate-1.01.0Big"
#: The width and height of the UV figure in pixels.
UV_SIZE: int = 1024
#: The line colour for faces that look along X, along Y and along Z.
UV_COLORS: tuple[tuple[float, float, float], ...] = (
    (1.0, 0.25, 0.2),
    (0.2, 1.0, 0.35),
    (0.3, 0.6, 1.0),
)


def figure(number: int) -> str:
    """Return the path of one numbered figure of the week.

    Args:
        number: The figure number, from 1 up.

    Returns:
        The full path of the PNG file, as text.
    """
    return str(IMG / f"WEEK016-FIG{number:02d}.png")


def grey_materials() -> dict[str, bpy.types.Material]:
    """Make one plain grey material for every surface key in ``bl.SURFACES``.

    This is the level as Week 15 left it: shape, but no surface.

    Returns:
        A mapping from each surface key to its own flat grey material.
    """
    mats = {}
    for key in bl.SURFACES:
        mats[key] = bpy.data.materials.new(key)
        mats[key].use_nodes = True
        bsdf = mats[key].node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.5
    return mats


def color_only(mats: dict[str, bpy.types.Material]) -> None:
    """Unplug every map but the colour map from a set of materials.

    Each material keeps its Base Color picture. Roughness goes back to a flat
    0.5, metalness to 0, and the normal map is disconnected, so the figure
    shows what the colour map does on its own.

    Args:
        mats: The materials to strip, as ``bl.build_materials`` made them.

    Returns:
        None.
    """
    for mat in mats.values():
        tree = mat.node_tree
        bsdf = tree.nodes["Principled BSDF"]
        for name in ("Roughness", "Metallic", "Normal"):
            for link in list(bsdf.inputs[name].links):
                tree.links.remove(link)
        bsdf.inputs["Roughness"].default_value = 0.5
        bsdf.inputs["Metallic"].default_value = 0.0


def build_geometry(mat: dict[str, bpy.types.Material]) -> None:
    """Build every box of the level, then prove it free of z-fighting.

    These are the same calls, in the same order, as the first half of
    ``build`` in ``engine/build_level.py``.

    Args:
        mat: The materials to build the boxes with.

    Returns:
        None.
    """
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
    for r, (cx, cz) in enumerate(bl.ROOMS):
        bl.room_finish(r, cx, cz, mat)
    bl.build_furniture(mat)
    bl.check_coplanar()


def build_stage(stage: str) -> None:
    """Build the level up to one stage of the week.

    Args:
        stage: ``grey`` for plain grey boxes, ``color`` for colour maps only,
            ``pbr`` for the full materials, or ``bevel`` for the full
            materials with rounded edges.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = grey_materials() if stage == "grey" else bl.build_materials()
    if stage == "color":
        color_only(mat)
    build_geometry(mat)
    if stage == "bevel":
        bl.bevel_all(bl.SQUARE)
    bl.uv_all()


def export_level() -> None:
    """Write the whole scene to ``out/textured.glb`` in this week's folder.

    The options are the same ones ``export`` in ``build_level.py`` uses. Only
    the destination is different, so the game's own level is left alone.

    Returns:
        None.
    """
    out = OUT / "textured.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        export_yup=False,
        export_tangents=True,
        export_normals=True,
        export_texcoords=True,
    )
    print(f"wrote {out}")


def add_lamp(location: tuple[float, float, float], watts: float, size: float) -> None:
    """Add one round area lamp that shines straight down, for a figure.

    A new Blender light shines along its own -Z. The scene's up is Y, so the
    lamp is tipped a quarter turn about X to make it shine along -Y.

    Args:
        location: The lamp's position as x, y, z in meters.
        watts: The lamp's power in watts.
        size: The lamp's diameter in meters; bigger gives softer shadows.

    Returns:
        None.
    """
    data = bpy.data.lights.new("FigureLamp", "AREA")
    data.shape, data.size, data.energy = "DISK", size, watts
    lamp = bpy.data.objects.new("FigureLamp", data)
    lamp.location = location
    lamp.rotation_euler = (-math.pi / 2.0, 0.0, 0.0)
    bpy.context.scene.collection.objects.link(lamp)


def light_room() -> None:
    """Light room A for the figures: a soft world and two lamps.

    Returns:
        None.
    """
    br.set_world(0.05)
    for location, watts, size in LAMPS:
        add_lamp(location, watts, size)


def shot(number: int, view: tuple[tuple[float, float, float], tuple[float, float, float]]) -> None:
    """Render one numbered figure from one of the two views.

    Args:
        number: The figure number, from 1 up.
        view: The camera position and the point it looks at.

    Returns:
        None.
    """
    br.add_camera(view[0], view[1])
    bpy.context.scene.camera.data.lens = 24.0
    br.render(figure(number))


def draw_line(
    canvas: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    rgb: tuple[float, float, float],
    dashed: bool,
) -> None:
    """Draw one straight line onto the canvas, three pixels thick.

    Args:
        canvas: The picture as rows, columns and red, green, blue, alpha.
        a: The start of the line as column, row in pixels.
        b: The end of the line as column, row in pixels.
        rgb: The line's colour.
        dashed: True to leave a gap after every dash, so a line drawn
            underneath still shows through.

    Returns:
        None.
    """
    steps = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 2
    for i, t in enumerate(np.linspace(0.0, 1.0, steps)):
        if dashed and (i // 12) % 2:
            continue
        col, row = (a + (b - a) * t).astype(int)
        lo_r, lo_c = max(row - 1, 0), max(col - 1, 0)
        canvas[lo_r : row + 2, lo_c : col + 2, :3] = rgb


def draw_uv_faces(canvas: np.ndarray, obj: bpy.types.Object) -> None:
    """Outline every face of one object in UV space on the canvas.

    The texture repeats, so each face is slid by a whole number of tiles until
    it sits inside the one picture. The line colour says which way the face
    looks: red along X, green along Y (up or down), blue along Z. The blue
    lines are dashed, because they land on top of the green ones.

    Args:
        canvas: The picture to draw on.
        obj: The mesh object whose UV layout to draw.

    Returns:
        None.
    """
    mesh = obj.data
    uvs = mesh.uv_layers.active.data
    for poly in mesh.polygons:
        axis = max(range(3), key=lambda k: abs(poly.normal[k]))
        pts = np.array([uvs[li].uv[:] for li in poly.loop_indices])
        pts = (pts - np.floor(pts.min(axis=0) + 1e-6)) * (UV_SIZE - 1)
        for i in range(len(pts)):
            draw_line(canvas, pts[i], pts[(i + 1) % len(pts)], UV_COLORS[axis], axis == 2)


def uv_figure(number: int) -> None:
    """Draw one crate's UV layout over the crate's own colour map.

    Args:
        number: The figure number to write.

    Returns:
        None.
    """
    src = bpy.data.images.load(str(bl.tex_path("Planks020", "Color")), check_existing=True)
    px = np.empty(UV_SIZE * UV_SIZE * 4, dtype=np.float32)
    src.pixels.foreach_get(px)
    canvas = px.reshape(UV_SIZE, UV_SIZE, 4)
    canvas[:, :, :3] *= 0.75
    draw_uv_faces(canvas, bpy.data.objects[UV_OBJECT])
    out = bpy.data.images.new("UVFigure", UV_SIZE, UV_SIZE)
    out.pixels.foreach_set(canvas.ravel())
    out.filepath_raw, out.file_format = figure(number), "PNG"
    out.save()
    print(f"drew {out.filepath_raw}")


def prop_figure(number: int) -> None:
    """Build the inventory gear as the engine does and render it in a studio.

    Args:
        number: The figure number to write.

    Returns:
        None.
    """
    bl.clear_scene()
    bp.build_item(bp.prop_materials())
    bl.bevel_all()
    bl.uv_all()
    br.studio((0.0, 0.0, 0.0), -0.375, 1.0)
    br.render(figure(number))


def main() -> None:
    """Build, export and render everything the week needs.

    The full stage is built first, so its materials keep their clean names
    (``floor``, not ``floor.001``) in the exported file.

    Returns:
        None.
    """
    IMG.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    build_stage("bevel")
    export_level()
    uv_figure(12)
    light_room()
    shot(9, WIDE)
    shot(11, CLOSE)
    for number, stage in ((6, "grey"), (7, "color"), (8, "pbr")):
        build_stage(stage)
        light_room()
        shot(number, WIDE)
    shot(10, CLOSE)
    prop_figure(13)


if __name__ == "__main__":
    main()
