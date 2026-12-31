#!/usr/bin/env python3
r"""Build the game's four-room level in Blender and export it to glTF.

The level is four square rooms in a two-by-two grid, joined by four cased
doorways. Each room is finished like a real interior: a checkered marble floor,
plaster walls over a dark concrete wainscot, a baseboard, a chair rail, a crown
moulding, corner pilasters, two ceiling beams and a ceiling lamp panel. Every
room is mirror-symmetric about both of its center lines.

Three rules keep the geometry exact:

* Every dimension is a binary fraction of a meter (a multiple of 1/32), so
  mirrored halves land on identical floating-point values.
* Every solid is an axis-aligned box given by its low and high corners.
* No two boxes may show the same plane to the viewer. ``check_coplanar`` proves
  this after the build and aborts the export if any pair would z-fight.

Every surface wears a PBR material built from a free, CC0 ambientCG texture
set in ``textures/``. Run it headless, with no Blender window::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_level.py

It writes ``assets/level.glb`` and prints the collision boxes for ``world.c``.
The doors, drones, pieces and exit are separate props the engine animates.
"""

from __future__ import annotations

import math
import tempfile
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

# ---------------------------------------------------------------------------
# Level dimensions: every value is a binary fraction of a meter
# ---------------------------------------------------------------------------

#: The size of one room inside its walls, in meters.
CELL: float = 12.0
#: Half of one room, from its center to a wall face.
HALF: float = CELL / 2.0
#: How thick each wall is, in meters.
WALL_T: float = 0.5
#: How tall the walls stand, in meters.
WALL_H: float = 4.0
#: The distance from one room's center to the next (room plus one wall).
PITCH: float = CELL + WALL_T
#: The width of the rough doorway cut through a wall, in meters.
DOOR_W: float = 2.5
#: The height of the rough doorway, in meters; wall continues above it.
DOOR_H: float = 3.0
#: How wide each casing post and the casing header are, in meters.
CASE_W: float = 0.375
#: How far the casing wraps into the rough opening, hiding the wall's cut edge.
CASE_LAP: float = 0.125
#: How far the casing stands proud of each wall face, in meters.
CASE_PROUD: float = 0.125
#: The size of the square pilaster in each room corner, in meters.
PILASTER: float = 0.375

#: Each doorway as x, z center and whether its wall runs along X, matching the
#: doors the engine animates in door.c.
DOORWAYS: tuple[tuple[float, float, bool], ...] = (
    (PITCH / 2.0, 0.0, False),
    (PITCH / 2.0, -PITCH, False),
    (0.0, -PITCH / 2.0, True),
    (PITCH, -PITCH / 2.0, True),
)
#: The x, z center of each room: A, B, C, D.
ROOMS: tuple[tuple[float, float], ...] = (
    (0.0, 0.0),
    (0.0, -PITCH),
    (PITCH, -PITCH),
    (PITCH, 0.0),
)
#: Where the three piece pedestals stand, as x, z.
PEDESTALS: tuple[tuple[float, float], ...] = ((0.0, -3.0), (0.0, -PITCH), (PITCH, 0.0))

# ---------------------------------------------------------------------------
# Materials from CC0 ambientCG texture sets
# ---------------------------------------------------------------------------

#: Where the ambientCG texture sets live, one folder per set.
TEX_DIR: Path = Path(__file__).resolve().parent / "textures"
#: How many meters of surface one texture tile covers, unless overridden.
TILE: float = 2.0

#: Each surface: its ambientCG set, the metalness to use when the set ships no
#: metalness map, and a tint multiplied onto the colour map.
SURFACES: dict[str, tuple[str, float, tuple[float, float, float]]] = {
    "floor": ("Tiles074", 0.0, (1.0, 1.0, 1.0)),
    "wall": ("Plaster001", 0.0, (0.74, 0.72, 0.68)),
    "wainscot": ("Concrete044C", 0.0, (0.8, 0.8, 0.84)),
    "trim": ("MetalPlates004", 1.0, (1.0, 1.0, 1.0)),
    "ceiling": ("Concrete044C", 0.0, (0.7, 0.7, 0.72)),
    "lamp": ("Plaster001", 0.0, (1.0, 0.98, 0.92)),
    "crate": ("Planks020", 0.0, (1.0, 1.0, 1.0)),
    "stone": ("Concrete044C", 0.0, (1.0, 1.0, 1.0)),
}

#: Per-material UV layout: meters per texture tile and a shift in meters. The
#: marble set holds six squares a side, so 3 m per tile gives half-meter
#: squares, and the quarter-meter shift centers a square on each room center so
#: the checker mirrors exactly about both center lines of every room.
UV_LAYOUT: dict[str, tuple[float, float]] = {"floor": (3.0, 0.25)}

#: How wide the rounded edge on every trim piece and prop is, in meters.
BEVEL: float = 0.015625
#: The shell surfaces that keep square edges, so their butt joints stay hidden.
SQUARE: tuple[str, ...] = ("floor", "wall", "ceiling")
#: The lightmap's width and height in pixels.
LIGHT_SIZE: int = 4096
#: The brightest baked light the lightmap can hold; level.fs multiplies by it.
LIGHT_RANGE: float = 4.0
#: The power of each room's ceiling lamp, in watts.
LAMP_WATTS: float = 700.0

#: Every box added so far, as name, low corner, high corner, for the checker.
BOXES: list[tuple[str, tuple[float, ...], tuple[float, ...]]] = []
#: Every solid the player collides with, as name, min x, min z, max x, max z.
SOLIDS: list[tuple[str, float, float, float, float]] = []


def tex_path(set_name: str, map_name: str) -> Path:
    """Return the path to one map image of an ambientCG set.

    Args:
        set_name: The set's folder name, such as ``Metal032``.
        map_name: The map, such as ``Color`` or ``NormalGL``.

    Returns:
        The full path to that map's 1K JPEG.
    """
    return TEX_DIR / set_name / f"{set_name}_1K-JPG_{map_name}.png"


def image_node(
    nodes: bpy.types.Nodes, path: Path, non_color: bool
) -> bpy.types.ShaderNodeTexImage:
    """Add an image-texture node for one map, in the right colour space.

    Args:
        nodes: The material's node collection to add to.
        path: The image file to load.
        non_color: True for data maps (roughness, metal, normal), which must
            not be read as sRGB colour.

    Returns:
        The new image-texture node.
    """
    node = nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(path), check_existing=True)
    if non_color:
        node.image.colorspace_settings.name = "Non-Color"
    return node


def wire_metal(
    tree: bpy.types.NodeTree,
    bsdf: bpy.types.ShaderNode,
    set_name: str,
    metallic: float,
) -> None:
    """Drive the Principled BSDF metallic from the set's map or a flat value.

    Args:
        tree: The material's node tree.
        bsdf: The Principled BSDF node to drive.
        set_name: The texture set's folder name.
        metallic: The flat metalness to use when the set has no metal map.

    Returns:
        None.
    """
    path = tex_path(set_name, "Metalness")
    if path.exists():
        node = image_node(tree.nodes, path, True)
        tree.links.new(bsdf.inputs["Metallic"], node.outputs["Color"])
    else:
        bsdf.inputs["Metallic"].default_value = metallic


def wire_normal(
    tree: bpy.types.NodeTree, bsdf: bpy.types.ShaderNode, set_name: str
) -> None:
    """Plug the set's OpenGL normal map through a Normal Map node.

    Args:
        tree: The material's node tree.
        bsdf: The Principled BSDF node to drive.
        set_name: The texture set's folder name.

    Returns:
        None.
    """
    node = image_node(tree.nodes, tex_path(set_name, "NormalGL"), True)
    nmap = tree.nodes.new("ShaderNodeNormalMap")
    tree.links.new(nmap.inputs["Color"], node.outputs["Color"])
    tree.links.new(bsdf.inputs["Normal"], nmap.outputs["Normal"])


def make_material(
    name: str, set_name: str, metallic: float
) -> bpy.types.Material:
    """Make a PBR material dressed in one ambientCG texture set.

    Args:
        name: The material's name, as it appears in the glTF.
        set_name: The texture set's folder name.
        metallic: The flat metalness for sets without a metalness map.

    Returns:
        The new material, with colour, roughness, metal and normal wired in.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    color = image_node(tree.nodes, tex_path(set_name, "Color"), False)
    tree.links.new(bsdf.inputs["Base Color"], color.outputs["Color"])
    rough = image_node(tree.nodes, tex_path(set_name, "Roughness"), True)
    tree.links.new(bsdf.inputs["Roughness"], rough.outputs["Color"])
    wire_metal(tree, bsdf, set_name, metallic)
    wire_normal(tree, bsdf, set_name)
    return mat


def tint_material(mat: bpy.types.Material, rgb: tuple[float, float, float]) -> None:
    """Tint a material by baking a colour into a copy of its colour map.

    The glTF exporter drops a multiply node between a texture and the Base
    Color input, so a node-based tint never reaches the game. Baking the tint
    into the pixels of a new image makes it part of the exported texture.

    Args:
        mat: The material to tint.
        rgb: The linear red, green, blue factor to multiply the colour map by.

    Returns:
        None.
    """
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    node = bsdf.inputs["Base Color"].links[0].from_node
    src = node.image
    px = np.empty(src.size[0] * src.size[1] * 4, dtype=np.float32)
    src.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    px[:, :3] *= np.array([c ** (1.0 / 2.2) for c in rgb], dtype=np.float32)
    out = bpy.data.images.new(f"{mat.name}_tinted", src.size[0], src.size[1])
    out.pixels.foreach_set(px.ravel())
    out.filepath_raw = str(Path(tempfile.mkdtemp()) / f"{mat.name}_tinted.png")
    out.file_format = "PNG"
    out.save()
    node.image = out


def build_materials() -> dict[str, bpy.types.Material]:
    """Make every textured material once, so all the rooms share them.

    Returns:
        A mapping from a short key to its material, one per entry in SURFACES.
    """
    mats = {}
    for key, (set_name, metal, tint) in SURFACES.items():
        mats[key] = make_material(key, set_name, metal)
        if tint != (1.0, 1.0, 1.0):
            tint_material(mats[key], tint)
    return mats


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------


def clear_scene() -> None:
    """Remove everything so the build starts from an empty world.

    Returns:
        None.
    """
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    BOXES.clear()
    SOLIDS.clear()


def add_box(
    name: str,
    location: tuple[float, float, float],
    size: tuple[float, float, float],
    material: bpy.types.Material,
) -> bpy.types.Object:
    """Add a cube, scale it to a size in meters, and give it a material.

    Args:
        name: The object's name, as it appears in the glTF.
        location: The center of the box as x, y, z in meters.
        size: The box's extent as width, height, depth in meters.
        material: The material to apply to the whole box.

    Returns:
        The new box object.
    """
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    box = bpy.context.active_object
    box.name = name
    box.data.transform(Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    box.data.materials.append(material)
    lo = tuple(location[k] - size[k] / 2.0 for k in range(3))
    hi = tuple(location[k] + size[k] / 2.0 for k in range(3))
    BOXES.append((name, lo, hi))
    return box


def slab(
    name: str,
    x: tuple[float, float],
    y: tuple[float, float],
    z: tuple[float, float],
    material: bpy.types.Material,
) -> None:
    """Add a box from its low and high edge on each axis.

    Args:
        name: The object's name.
        x: The low and high X of the box, in meters.
        y: The low and high Y (height) of the box, in meters.
        z: The low and high Z of the box, in meters.
        material: The material to apply.

    Returns:
        None.
    """
    center = ((x[0] + x[1]) / 2.0, (y[0] + y[1]) / 2.0, (z[0] + z[1]) / 2.0)
    add_box(name, center, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), material)


def solid(name: str, x: tuple[float, float], z: tuple[float, float]) -> None:
    """Record a floor rectangle the player and drones cannot enter.

    Args:
        name: A comment for the box in world.c.
        x: The low and high X of the rectangle.
        z: The low and high Z of the rectangle.

    Returns:
        None.
    """
    SOLIDS.append((name, x[0], z[0], x[1], z[1]))


def spans(a: float, b: float, gaps: tuple[float, ...], half: float) -> list[tuple[float, float]]:
    """Split the line from a to b into solid parts, leaving each gap open.

    Args:
        a: The low end of the line, in meters.
        b: The high end of the line, in meters.
        gaps: The center of each gap to leave open.
        half: Half the width of every gap.

    Returns:
        The solid sub-spans as low, high pairs, sorted along the line.
    """
    edges = [a, b]
    for g in gaps:
        edges += [g - half, g + half]
    edges.sort()
    return [(edges[i], edges[i + 1]) for i in range(0, len(edges) - 1, 2)]


# ---------------------------------------------------------------------------
# The shell: one floor, one ceiling, and the walls
# ---------------------------------------------------------------------------


def build_shell(mat: dict[str, bpy.types.Material]) -> None:
    """Lay one floor slab and one ceiling slab under and over the whole level.

    A single slab each means no floor or ceiling seam exists anywhere.

    Args:
        mat: The shared materials.

    Returns:
        None.
    """
    x = (-HALF - WALL_T, PITCH + HALF + WALL_T)
    z = (-PITCH - HALF - WALL_T, HALF + WALL_T)
    slab("Floor", x, (-0.25, 0.0), z, mat["floor"])
    slab("Ceiling", x, (WALL_H, WALL_H + 0.25), z, mat["ceiling"])


def wall(
    name: str,
    fixed: tuple[float, float],
    run: tuple[float, float],
    along_x: bool,
    mat: dict[str, bpy.types.Material],
    doors: tuple[float, ...] = (),
) -> None:
    """Raise one wall, cut by doorways, with a wall lintel over each doorway.

    Args:
        name: The base name for the wall's boxes.
        fixed: The low and high edge of the wall across its thickness.
        run: The low and high end of the wall along its length.
        along_x: True if the wall runs along X, False if along Z.
        mat: The shared materials.
        doors: The center of each doorway along the wall's length.

    Returns:
        None.
    """
    clear = DOOR_W / 2.0 - CASE_LAP
    pieces = [(s, (0.0, WALL_H)) for s in spans(run[0], run[1], doors, DOOR_W / 2.0)]
    pieces += [((d - DOOR_W / 2.0, d + DOOR_W / 2.0), (DOOR_H, WALL_H)) for d in doors]
    for i, (s, y) in enumerate(pieces):
        x, z = (s, fixed) if along_x else (fixed, s)
        slab(f"{name}{i}", x, y, z, mat["wall"])
    for s in spans(run[0], run[1], doors, clear):
        x, z = (s, fixed) if along_x else (fixed, s)
        solid(name, x, z)


def build_walls(mat: dict[str, bpy.types.Material]) -> None:
    """Raise the four outer walls and the inner cross with its four doorways.

    The two X-running outer walls span the full width; every other wall butts
    against a wall face, so no two wall boxes overlap anywhere.

    Args:
        mat: The shared materials.

    Returns:
        None.
    """
    lo, hi = -HALF, PITCH + HALF
    far, near = -PITCH - HALF, HALF
    wall("OuterNear", (near, near + WALL_T), (lo - WALL_T, hi + WALL_T), True, mat)
    wall("OuterFar", (far - WALL_T, far), (lo - WALL_T, hi + WALL_T), True, mat)
    wall("OuterLeft", (lo - WALL_T, lo), (far, near), False, mat)
    wall("OuterRight", (hi, hi + WALL_T), (far, near), False, mat)
    wall("InnerV", (HALF, HALF + WALL_T), (far, near), False, mat, (0.0, -PITCH))
    wall("InnerHL", (-HALF - WALL_T, -HALF), (lo, HALF), True, mat, (0.0,))
    wall("InnerHR", (-HALF - WALL_T, -HALF), (HALF + WALL_T, hi), True, mat, (PITCH,))


def casing(i: int, cx: float, cz: float, along_x: bool, material: bpy.types.Material) -> None:
    """Case one doorway: two posts, a header and a threshold.

    The posts and header wrap CASE_LAP into the rough opening, so the wall's
    cut edges are buried inside them instead of sharing a plane with them. The
    header fits between the posts and the threshold between them too, so the
    casing parts only ever meet face to face.

    Args:
        i: The doorway index, for unique names.
        cx: The doorway's center X.
        cz: The doorway's center Z.
        along_x: True if the doorway's wall runs along X.
        material: The casing material.

    Returns:
        None.
    """
    inner = DOOR_W / 2.0 - CASE_LAP
    outer = inner + CASE_W
    deep = WALL_T / 2.0 + CASE_PROUD
    top = DOOR_H - CASE_LAP + CASE_W
    parts = (
        ("PostL", (-outer, -inner), (0.0, top)),
        ("PostR", (inner, outer), (0.0, top)),
        ("Head", (-inner, inner), (DOOR_H - CASE_LAP, top)),
        ("Sill", (-inner, inner), (0.0, 0.0625)),
    )
    for name, u, y in parts:
        x = (cx + u[0], cx + u[1]) if along_x else (cx - deep, cx + deep)
        z = (cz - deep, cz + deep) if along_x else (cz + u[0], cz + u[1])
        slab(f"Case{i}{name}", x, y, z, material)


# ---------------------------------------------------------------------------
# Room finish: mouldings, pilasters, beams and a lamp, all mirror-symmetric
# ---------------------------------------------------------------------------

#: Each moulding as name, low and high Y, how proud it stands, and material.
MOULDINGS: tuple[tuple[str, tuple[float, float], float, str], ...] = (
    ("Base", (0.0, 0.25), 0.0625, "trim"),
    ("Wainscot", (0.25, 1.0), 0.03125, "wainscot"),
    ("Rail", (1.0, 1.125), 0.0625, "trim"),
    ("Crown", (3.75, 4.0), 0.125, "trim"),
)


def side_doors(cx: float, cz: float, side: str) -> tuple[float, ...]:
    """Find the doorways on one side of a room, as centers along that side.

    Args:
        cx: The room's center X.
        cz: The room's center Z.
        side: ``N`` (+Z), ``S`` (-Z), ``E`` (+X) or ``W`` (-X).

    Returns:
        The center of each doorway along the side's length.
    """
    step = HALF + WALL_T / 2.0
    want = {"N": (cx, cz + step, True), "S": (cx, cz - step, True),
            "E": (cx + step, cz, False), "W": (cx - step, cz, False)}[side]
    hit = [d for d in DOORWAYS if d == want]
    return tuple((d[0] if d[2] else d[1]) for d in hit)


def moulding(
    name: str,
    cx: float,
    cz: float,
    side: str,
    y: tuple[float, float],
    proud: float,
    material: bpy.types.Material,
) -> None:
    """Run one moulding along one side of a room, between the corner pilasters.

    A moulding lower than the door casing stops against the casing posts; one
    above it (the crown) runs straight across.

    Args:
        name: The base name for the moulding's boxes.
        cx: The room's center X.
        cz: The room's center Z.
        side: ``N``, ``S``, ``E`` or ``W``.
        y: The moulding's low and high Y.
        proud: How far it stands out from the wall face.
        material: The moulding material.

    Returns:
        None.
    """
    c = cx if side in "NS" else cz
    gap = DOOR_W / 2.0 - CASE_LAP + CASE_W
    doors = side_doors(cx, cz, side) if y[0] < DOOR_H else ()
    depth = {"N": (cz + HALF - proud, cz + HALF), "S": (cz - HALF, cz - HALF + proud),
             "E": (cx + HALF - proud, cx + HALF), "W": (cx - HALF, cx - HALF + proud)}[side]
    for i, s in enumerate(spans(c - HALF + PILASTER, c + HALF - PILASTER, doors, gap)):
        x, z = (s, depth) if side in "NS" else (depth, s)
        slab(f"{name}{side}{i}", x, y, z, material)


def room_finish(r: int, cx: float, cz: float, mat: dict[str, bpy.types.Material]) -> None:
    """Finish one room: mouldings, corner pilasters, ceiling beams and a lamp.

    Args:
        r: The room index, for unique names.
        cx: The room's center X.
        cz: The room's center Z.
        mat: The shared materials.

    Returns:
        None.
    """
    for side in "NSEW":
        for name, y, proud, key in MOULDINGS:
            moulding(f"R{r}{name}", cx, cz, side, y, proud, mat[key])
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            x = sorted((cx + sx * HALF, cx + sx * (HALF - PILASTER)))
            z = sorted((cz + sz * HALF, cz + sz * (HALF - PILASTER)))
            slab(f"R{r}Pilaster{sx}{sz}", tuple(x), (0.0, WALL_H), tuple(z), mat["stone"])
        slab(f"R{r}Beam{sx}", (cx + sx * 3.0 - 0.125, cx + sx * 3.0 + 0.125),
             (3.625, WALL_H), (cz - HALF, cz + HALF), mat["trim"])
    slab(f"R{r}LampRim", (cx - 0.75, cx + 0.75), (3.9375, WALL_H), (cz - 0.75, cz + 0.75), mat["trim"])
    slab(f"R{r}Lamp", (cx - 0.5, cx + 0.5), (3.875, WALL_H), (cz - 0.5, cz + 0.5), mat["lamp"])


def crate_stack(name: str, x: float, z: float, material: bpy.types.Material) -> None:
    """Stack a half-meter crate centered on a one-meter crate.

    Args:
        name: The base name for the two crates.
        x: The stack's center X.
        z: The stack's center Z.
        material: The crate material.

    Returns:
        None.
    """
    slab(name + "Big", (x - 0.5, x + 0.5), (0.0, 1.0), (z - 0.5, z + 0.5), material)
    slab(name + "Small", (x - 0.25, x + 0.25), (1.0, 1.5), (z - 0.25, z + 0.25), material)
    solid("crate", (x - 0.5, x + 0.5), (z - 0.5, z + 0.5))


def pedestal(name: str, x: float, z: float, mat: dict[str, bpy.types.Material]) -> None:
    """Build a square plinth for an inventory piece to float over.

    Args:
        name: The base name for the plinth's boxes.
        x: The plinth's center X.
        z: The plinth's center Z.
        mat: The shared materials.

    Returns:
        None.
    """
    slab(name + "Foot", (x - 0.5, x + 0.5), (0.0, 0.125), (z - 0.5, z + 0.5), mat["trim"])
    slab(name + "Shaft", (x - 0.375, x + 0.375), (0.125, 0.625), (z - 0.375, z + 0.375), mat["stone"])
    slab(name + "Cap", (x - 0.5, x + 0.5), (0.625, 0.75), (z - 0.5, z + 0.5), mat["trim"])
    solid("pedestal", (x - 0.5, x + 0.5), (z - 0.5, z + 0.5))


def build_furniture(mat: dict[str, bpy.types.Material]) -> None:
    """Put a crate stack toward every corner of every room, and the plinths.

    Four stacks per room, one in each quadrant at the same offset, keep every
    room mirror-symmetric about both of its center lines.

    Args:
        mat: The shared materials.

    Returns:
        None.
    """
    for r, (cx, cz) in enumerate(ROOMS):
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                crate_stack(f"R{r}Crate{sx}{sz}", cx + sx * 4.5, cz + sz * 4.5, mat["crate"])
    for i, (x, z) in enumerate(PEDESTALS):
        pedestal(f"Pedestal{i}", x, z, mat)
    solid("exit pillar", (PITCH - 0.625, PITCH + 0.625), (-PITCH - 0.625, -PITCH + 0.625))


# ---------------------------------------------------------------------------
# The z-fighting proof
# ---------------------------------------------------------------------------


def overlap(a_lo, a_hi, b_lo, b_hi, axis: int) -> tuple | None:
    """Return the rectangle two boxes share across the two axes other than one.

    Args:
        a_lo: The first box's low corner.
        a_hi: The first box's high corner.
        b_lo: The second box's low corner.
        b_hi: The second box's high corner.
        axis: The axis to ignore.

    Returns:
        The shared rectangle as low and high pairs, or None if it has no area.
    """
    rect = []
    for k in range(3):
        if k == axis:
            continue
        lo, hi = max(a_lo[k], b_lo[k]), min(a_hi[k], b_hi[k])
        if lo >= hi:
            return None
        rect.append((k, lo, hi))
    return tuple(rect)


def covered(rect: tuple, axis: int, plane: float, high: bool, skip: tuple[int, int]) -> bool:
    """Tell whether another box sits flush against a rectangle and hides it.

    Args:
        rect: The rectangle from ``overlap``.
        axis: The axis the rectangle faces along.
        plane: Where the rectangle sits on that axis.
        high: True if the fighting faces look toward +axis.
        skip: The indices of the two boxes that own the faces.

    Returns:
        True if one other box's opposite face covers the whole rectangle.
    """
    for i, (_, lo, hi) in enumerate(BOXES):
        if i in skip or (lo[axis] if high else hi[axis]) != plane:
            continue
        if all(lo[k] <= a and hi[k] >= b for k, a, b in rect):
            return True
    return False


def check_coplanar() -> None:
    """Abort unless no two boxes show the same plane to the viewer.

    Two faces z-fight when they lie in one plane, look the same way and overlap
    with real area. Such a pair is harmless only if a third box sits flush over
    the shared area, as the ceiling does over the wall tops.

    Returns:
        None.

    Raises:
        SystemExit: If any visible coplanar pair is found.
    """
    bad = []
    for i, (na, a_lo, a_hi) in enumerate(BOXES):
        for j in range(i + 1, len(BOXES)):
            nb, b_lo, b_hi = BOXES[j]
            for axis in range(3):
                for high, a, b in ((True, a_hi, b_hi), (False, a_lo, b_lo)):
                    rect = overlap(a_lo, a_hi, b_lo, b_hi, axis) if a[axis] == b[axis] else None
                    if rect and not covered(rect, axis, a[axis], high, (i, j)):
                        bad.append(f"{na} / {nb} axis {axis} at {a[axis]}")
    print(f"coplanar check: {len(BOXES)} boxes, {len(bad)} visible coplanar pairs")
    if bad:
        raise SystemExit("Z-FIGHT: " + "; ".join(bad[:20]))


# ---------------------------------------------------------------------------
# Rounded edges
# ---------------------------------------------------------------------------


def material_key(obj: bpy.types.Object) -> str:
    """Return the short key of an object's first material, without a suffix.

    Args:
        obj: The mesh object to ask.

    Returns:
        The material name before any ``.001`` Blender adds, or an empty string.
    """
    mats = obj.data.materials
    return mats[0].name.split(".")[0] if mats else ""


def bevel_all(skip: tuple[str, ...] = (), width: float = BEVEL) -> None:
    """Round the edges of every mesh, shade it smooth and bake that in.

    Real objects have no razor edges: a small bevel catches a highlight along
    every edge and is the difference between a toy block and a solid thing.
    Weighted normals keep the flat faces flat while the bevel shades smooth.

    Args:
        skip: Material keys whose objects keep square edges.
        width: How wide the rounded edge is, in meters.

    Returns:
        None.
    """
    todo = [o for o in bpy.data.objects if o.type == "MESH" and material_key(o) not in skip]
    for obj in todo:
        bevel = obj.modifiers.new("Bevel", "BEVEL")
        bevel.width, bevel.segments, bevel.limit_method = width, 2, "ANGLE"
        bevel.angle_limit = math.radians(40.0)
        obj.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = False
        obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in todo:
        mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
        obj.modifiers.clear()
        obj.data = mesh


# ---------------------------------------------------------------------------
# UV projection
# ---------------------------------------------------------------------------


def uv_box(obj: bpy.types.Object) -> None:
    """Give one mesh world-projected UVs at its material's tile scale.

    Each face is projected along its dominant axis onto the other two world
    axes, so every surface shows the same texel density and neighbours line up.

    Args:
        obj: The mesh object to lay out.

    Returns:
        None.
    """
    mesh = obj.data
    if obj.get("own_uv"):
        return
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uvs = mesh.uv_layers.active.data
    world = obj.matrix_world
    key = material_key(obj)
    tile, shift = UV_LAYOUT.get(key, (TILE, 0.0))
    for poly in mesh.polygons:
        axis = max(range(3), key=lambda k: abs(poly.normal[k]))
        u_ax, v_ax = (k for k in range(3) if k != axis)
        for li in poly.loop_indices:
            co = world @ mesh.vertices[mesh.loops[li].vertex_index].co
            uvs[li].uv = ((co[u_ax] + shift) / tile, (co[v_ax] + shift) / tile)


def uv_all() -> None:
    """World-project UVs onto every mesh object in the scene.

    Returns:
        None.
    """
    bpy.context.view_layer.update()
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            uv_box(obj)


# ---------------------------------------------------------------------------
# Baked lighting: one lightmap for the whole level
# ---------------------------------------------------------------------------


def join_level() -> bpy.types.Object:
    """Join every mesh into one object and drop the faces nobody can see.

    Faces outside the rooms (the shell's outer skin) or lying on the outer
    boundary and facing away are removed, so the lightmap spends no pixels on
    them.

    Returns:
        The single joined level object.
    """
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    level = bpy.context.active_object
    level.name = "Level"
    lo = (-HALF, 0.0, -PITCH - HALF)
    hi = (PITCH + HALF, WALL_H, HALF)
    bm = bmesh.new()
    bm.from_mesh(level.data)
    dead = [f for f in bm.faces if hidden_face(f, lo, hi)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(level.data)
    bm.free()
    return level


def hidden_face(face: bmesh.types.BMFace, lo: tuple, hi: tuple) -> bool:
    """Tell whether a face lies outside the rooms or on their skin facing out.

    Args:
        face: The face to test.
        lo: The low corner of the space the rooms fill.
        hi: The high corner of that space.

    Returns:
        True if no player can ever see the face.
    """
    c = face.calc_center_median()
    eps = 0.001
    for k in range(3):
        if c[k] < lo[k] - eps or c[k] > hi[k] + eps:
            return True
        if abs(c[k] - lo[k]) <= eps and face.normal[k] < -0.5:
            return True
        if abs(c[k] - hi[k]) <= eps and face.normal[k] > 0.5:
            return True
    return False


def light_uv(level: bpy.types.Object) -> None:
    """Give the level a second UV set in which no two faces overlap.

    The first set tiles the textures; this one unwraps every surface to its own
    patch of one square image, sized by its area, which a lightmap needs.

    Args:
        level: The joined level object.

    Returns:
        None.
    """
    mesh = level.data
    mesh.uv_layers["UVMap"].active_render = True
    mesh.uv_layers.active = mesh.uv_layers.new(name="Light")
    bpy.ops.object.select_all(action="DESELECT")
    level.select_set(True)
    bpy.context.view_layer.objects.active = level
    print("lightmap faces", len(mesh.polygons))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.002)
    bpy.ops.object.mode_set(mode="OBJECT")


def add_lamps() -> None:
    """Hang an area light under each room's lamp panel, for the bake only.

    A strong light shines down into the room and a weak one shines up onto the
    panel, so the panel itself bakes bright. The scene's up axis is Y.

    Returns:
        None.
    """
    for cx, cz in ROOMS:
        for name, watts, turn in (("Down", LAMP_WATTS, -1.0), ("Up", LAMP_WATTS * 0.1, 1.0)):
            data = bpy.data.lights.new(name, "AREA")
            data.energy, data.size, data.color = watts, 1.0, (1.0, 0.93, 0.82)
            lamp = bpy.data.objects.new(name, data)
            lamp.location = (cx, 3.8125, cz)
            lamp.rotation_euler = (turn * math.pi / 2.0, 0.0, 0.0)
            bpy.context.scene.collection.objects.link(lamp)


def setup_cycles() -> None:
    """Switch the scene to Cycles on the GPU, ready to bake soft light.

    Returns:
        None.
    """
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = 192
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    world = bpy.data.worlds.new("Dim")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
    scene.world = world


def bake_light(level: bpy.types.Object) -> None:
    """Bake every lamp's direct and bounced light into one lightmap image.

    The bake leaves surface colour out, so the image holds only light: soft
    shadows under the mouldings and crates, darker corners, and the colour the
    floor bounces up onto the walls. It is written to ``assets/lightmap.png``.

    Args:
        level: The joined level object, with its ``Light`` UV set active.

    Returns:
        None.
    """
    image = bpy.data.images.new("Lightmap", LIGHT_SIZE, LIGHT_SIZE, float_buffer=True)
    for mat in level.data.materials:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        mat.node_tree.nodes.active = node
    bpy.ops.object.select_all(action="DESELECT")
    level.select_set(True)
    bpy.context.view_layer.objects.active = level
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=8)
    save_light(image)


def save_light(image: bpy.types.Image) -> None:
    """Scale the baked light into the 0..1 range and save it as an 8-bit PNG.

    Args:
        image: The floating-point lightmap just baked.

    Returns:
        None.
    """
    px = np.empty(LIGHT_SIZE * LIGHT_SIZE * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    rgb = px.reshape(-1, 4)[:, :3]
    lit = rgb[rgb.max(axis=1) > 1e-5]
    print("lightmap lit texels", len(lit), "percentiles 10/50/90/99/max",
          [round(float(np.percentile(lit, q)), 4) for q in (10, 50, 90, 99, 100)])
    rgb /= LIGHT_RANGE
    image.pixels.foreach_set(px)
    image.filepath_raw = str(Path(__file__).resolve().parent / "assets" / "lightmap.png")
    image.file_format = "PNG"
    image.save()
    print(f"wrote {image.filepath_raw}")


# ---------------------------------------------------------------------------
# Assembly and export
# ---------------------------------------------------------------------------


def build() -> None:
    """Build the whole level, prove it free of z-fighting, and bake its light.

    Returns:
        None.
    """
    clear_scene()
    mat = build_materials()
    build_shell(mat)
    build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(DOORWAYS):
        casing(i, cx, cz, along_x, mat["trim"])
    for r, (cx, cz) in enumerate(ROOMS):
        room_finish(r, cx, cz, mat)
    build_furniture(mat)
    check_coplanar()
    bevel_all(SQUARE)
    uv_all()
    level = join_level()
    light_uv(level)
    add_lamps()
    setup_cycles()
    bake_light(level)


def print_solids() -> None:
    """Print the collision boxes as the C table world.c holds.

    Returns:
        None.
    """
    for name, x0, z0, x1, z1 in SOLIDS:
        print(f"    {{ {x0}f, {z0}f, {x1}f, {z1}f }},  // {name}")


def export() -> None:
    """Write the whole scene to ``assets/level.glb`` next to this script.

    Returns:
        None.
    """
    out = Path(__file__).resolve().parent / "assets" / "level.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        export_yup=False,
        export_tangents=True,
        export_normals=True,
        export_texcoords=True,
    )
    print(f"wrote {out}")


def main() -> None:
    """Build the level, print its collision boxes and export it to glTF.

    Returns:
        None.
    """
    build()
    print_solids()
    export()


if __name__ == "__main__":
    main()
