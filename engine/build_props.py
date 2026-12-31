#!/usr/bin/env python3
r"""Model the game's props in Blender and export each to its own glTF.

Every moving object the engine draws, the hunter drone, the sliding blast door,
the inventory gear and the exit pillar, is built here from Blender primitives
and dressed in the same full PBR materials as the level: a colour map, a
roughness map, a metalness map and an OpenGL normal map from a free, CC0
ambientCG texture set. Nothing is a flat colour. The materials and their helper
functions are shared with ``build_level.py``, which is imported as a module.

Run it headless, with no Blender window::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_props.py

It writes ``assets/drone.glb``, ``assets/rotor.glb``, ``assets/door.glb``, ``assets/item.glb`` and
``assets/exit.glb`` next to this script, overwriting any earlier copies.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_level as bl  # noqa: E402 (needs the path line above first)

# ---------------------------------------------------------------------------
# Prop materials: each a full PBR set, some tinted by a constant colour
# ---------------------------------------------------------------------------

#: The ambientCG set and the tint used for each prop surface. All the sets
#: ship a metalness map.
PROP_SETS: dict[str, tuple[str, tuple[float, float, float]]] = {
    "body": ("MetalPlates004", (1.0, 1.0, 1.0)),    # the gun: dark panelled steel
    "plates": ("MetalPlates001", (1.0, 1.0, 1.0)),  # the door slab: riveted steel
    "trim": ("MetalPlates004", (1.0, 1.0, 1.0)),    # dark raised panels and caps
    "motor": ("MetalPlates004", (0.4, 0.4, 0.42)),  # near-black booms and blades
    "shell": ("PaintedMetal004", (1.0, 1.0, 1.0)),  # the drone hull: worn red paint
    "eye": ("PaintedMetal004", (1.0, 1.0, 1.0)),    # red lens, lights and lock plate
    "gear": ("Metal007", (1.0, 1.0, 1.0)),          # gold: the piece and motor bells
    "prop": ("Metal032", (1.0, 1.0, 1.0)),          # brushed steel motors
    "beacon": ("Metal032", (1.0, 1.0, 1.0)),        # the exit column the engine tints
    "wood": ("Wood062", (1.0, 1.0, 1.0)),           # the gun's furniture
}


def prop_materials() -> dict[str, bpy.types.Material]:
    """Build every prop material fresh in the current scene.

    Returns:
        A mapping from a short key to its material.
    """
    mats = {}
    for key, (set_name, tint) in PROP_SETS.items():
        mats[key] = bl.make_material(key, set_name, 1.0 if key != "wood" else 0.0)
        if tint != (1.0, 1.0, 1.0):
            bl.tint_material(mats[key], tint)
    return mats


# ---------------------------------------------------------------------------
# A cylinder primitive, to go with build_level's add_box
# ---------------------------------------------------------------------------


def add_cyl(
    name: str,
    location: tuple[float, float, float],
    radius: float,
    depth: float,
    material: bpy.types.Material,
    vertical: bool = True,
) -> bpy.types.Object:
    """Add a cylinder, aim its axis up or along Z, and give it a material.

    Args:
        name: The object's name.
        location: The cylinder's center as x, y, z in meters.
        radius: The cylinder's radius in meters.
        depth: The cylinder's length along its axis in meters.
        material: The material to apply.
        vertical: True to stand the axis up along Y, False to leave it along Z.

    Returns:
        The new cylinder object.
    """
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=location, vertices=24)
    cyl = bpy.context.active_object
    cyl.name = name
    if vertical:
        cyl.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    cyl.data.materials.append(material)
    cyl["own_uv"] = True
    return cyl


def add_ring(
    name: str,
    location: tuple[float, float, float],
    major: float,
    minor: float,
    material: bpy.types.Material,
) -> bpy.types.Object:
    """Add a horizontal ring (a torus whose axis stands up along Y).

    Args:
        name: The object's name.
        location: The ring's center as x, y, z in meters.
        major: The radius out to the middle of the ring, in meters.
        minor: The radius of the ring's tube, in meters.
        material: The material to apply.

    Returns:
        The new torus object.
    """
    bpy.ops.mesh.primitive_torus_add(
        location=location, major_radius=major, minor_radius=minor, major_segments=24, minor_segments=8
    )
    ring = bpy.context.active_object
    ring.name = name
    ring.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    ring.data.materials.append(material)
    ring["own_uv"] = True
    return ring


def add_ball(
    name: str,
    location: tuple[float, float, float],
    radius: float,
    material: bpy.types.Material,
) -> bpy.types.Object:
    """Add a smooth sphere and give it a material.

    Args:
        name: The object's name.
        location: The sphere's center as x, y, z in meters.
        radius: The sphere's radius in meters.
        material: The material to apply.

    Returns:
        The new sphere object.
    """
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=location, segments=24, ring_count=12)
    ball = bpy.context.active_object
    ball.name = name
    bpy.ops.object.shade_smooth()
    ball.data.materials.append(material)
    ball["own_uv"] = True
    return ball


# ---------------------------------------------------------------------------
# The hunter drone: a quadcopter
# ---------------------------------------------------------------------------

#: How far each motor sits from the hull's center along X and along Z.
MOTOR_OFF: float = 0.4375


def add_boom(name: str, sx: float, sz: float, material: bpy.types.Material) -> None:
    """Add one diagonal boom from the hull out to a motor.

    Args:
        name: The object's name.
        sx: +1.0 or -1.0, the boom's side along X.
        sz: +1.0 or -1.0, the boom's side along Z.
        material: The boom material.

    Returns:
        None.
    """
    mid = MOTOR_OFF / 2.0
    boom = bl.add_box(name, (sx * mid, 0.0, sz * mid), (0.625, 0.0625, 0.09375), material)
    boom.rotation_euler = (0.0, -sx * sz * math.pi / 4.0, 0.0)


def drone_corner(mats: dict[str, bpy.types.Material], sx: float, sz: float) -> None:
    """Add one boom, its motor, a landing leg and a foot at one corner.

    Args:
        mats: The prop materials.
        sx: +1.0 or -1.0, the corner's side along X.
        sz: +1.0 or -1.0, the corner's side along Z.

    Returns:
        None.
    """
    name = f"C{sx}{sz}"
    mx, mz = sx * MOTOR_OFF, sz * MOTOR_OFF
    add_boom(name + "Boom", sx, sz, mats["motor"])
    add_cyl(name + "Motor", (mx, 0.03125, mz), 0.078125, 0.15625, mats["prop"])
    add_cyl(name + "Bell", (mx, 0.125, mz), 0.0625, 0.03125, mats["gear"])
    add_cyl(name + "Leg", (mx, -0.140625, mz), 0.015625, 0.1875, mats["motor"])
    add_cyl(name + "Foot", (mx, -0.25, mz), 0.046875, 0.03125, mats["motor"])
    add_cyl(name + "Led", (mx, -0.0625, mz), 0.046875, 0.03125, mats["gear"])


def build_drone(mats: dict[str, bpy.types.Material]) -> None:
    """Build the hunter drone: a quadcopter with a camera slung under it.

    A round hull carries four diagonal booms, each ending in a motor on a
    landing leg, with a camera ball and red lens underneath. The rotors are a
    separate model the engine spins on each motor. The drone is four-fold
    symmetric about its vertical axis and every value is a multiple of 1/64 m.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    add_cyl("Hull", (0.0, 0.0, 0.0), 0.25, 0.125, mats["shell"])
    add_cyl("Lid", (0.0, 0.078125, 0.0), 0.15625, 0.03125, mats["motor"])
    add_cyl("Puck", (0.0, 0.109375, 0.0), 0.0625, 0.03125, mats["gear"])
    add_cyl("Belly", (0.0, -0.078125, 0.0), 0.125, 0.03125, mats["motor"])
    add_ball("Camera", (0.0, -0.15625, 0.0), 0.09375, mats["motor"])
    add_cyl("Lens", (0.0, -0.25, 0.0), 0.046875, 0.03125, mats["prop"])
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            drone_corner(mats, sx, sz)


def build_rotor(mats: dict[str, bpy.types.Material]) -> None:
    """Build one two-blade rotor, centered on its spin axis.

    The engine draws this four times per drone, one on each motor, and spins
    it. The two blades are one bar through the hub, so the rotor is symmetric.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    add_cyl("Hub", (0.0, 0.0, 0.0), 0.03125, 0.046875, mats["gear"])
    bl.add_box("Blades", (0.0, 0.0, 0.0), (0.5625, 0.015625, 0.0625), mats["motor"])


# ---------------------------------------------------------------------------
# The sliding blast door
# ---------------------------------------------------------------------------


def build_door(mats: dict[str, bpy.types.Material]) -> None:
    """Build the sliding blast door: one solid slab, the same on both faces.

    The slab is a single box with no seams or slots. Each face carries one
    raised panel and a small lock plate, each sunk into the layer below so no
    two faces share a plane. The door is symmetric left to right, top to
    bottom and front to back, and thinner than the wall it slides into.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    bl.add_box("Slab", (0.0, 0.0, 0.0), (2.5, 2.9375, 0.25), mats["plates"])
    bl.add_box("Panel", (0.0, 0.0, 0.0), (1.75, 2.25, 0.3125), mats["trim"])
    bl.add_box("Lock", (0.0, 0.0, 0.0), (0.25, 0.25, 0.375), mats["eye"])
    bl.check_coplanar()


# ---------------------------------------------------------------------------
# The inventory gear
# ---------------------------------------------------------------------------


def build_item(mats: dict[str, bpy.types.Material]) -> None:
    """Build the inventory piece: a brass gear that spins as it waits.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    add_cyl("GearRim", (0.0, 0.0, 0.0), 0.26, 0.1, mats["gear"], vertical=False)
    add_cyl("GearHub", (0.0, 0.0, 0.0), 0.1, 0.16, mats["trim"], vertical=False)
    for i in range(8):
        a = i / 8.0 * math.tau
        bl.add_box(f"Tooth{i}", (0.3 * math.cos(a), 0.3 * math.sin(a), 0.0), (0.1, 0.1, 0.12), mats["gear"])


# ---------------------------------------------------------------------------
# The exit pillar
# ---------------------------------------------------------------------------


def build_exit(mats: dict[str, bpy.types.Material]) -> None:
    """Build the exit pillar: a square column with a base, a cap and panels.

    The engine tints the whole pillar green or red to show whether it is open,
    so the column is light steel that the tint reads clearly on. A status panel
    on each of the four sides keeps it the same from every room corner.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    bl.add_box("Column", (0.0, 0.0, 0.0), (1.0, 2.5, 1.0), mats["beacon"])
    bl.add_box("Base", (0.0, -1.375, 0.0), (1.25, 0.25, 1.25), mats["trim"])
    bl.add_box("Cap", (0.0, 1.375, 0.0), (1.25, 0.25, 1.25), mats["trim"])
    for sign in (-1.0, 1.0):
        bl.add_box(f"PanelX{sign}", (sign * 0.53125, 0.0, 0.0), (0.0625, 1.0, 0.5), mats["trim"])
        bl.add_box(f"PanelZ{sign}", (0.0, 0.0, sign * 0.53125), (0.5, 1.0, 0.0625), mats["trim"])
    bl.check_coplanar()


# ---------------------------------------------------------------------------
# The first-person shotgun
# ---------------------------------------------------------------------------


def build_gun(mats: dict[str, bpy.types.Material]) -> None:
    """Build the pump shotgun the player holds, pointing down -Z.

    It is modelled centred near its grip, barrel reaching forward, so the engine
    can hang it off the camera. Steel barrel, tube and receiver; wood forend,
    grip and stock. Every part is textured.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    bl.add_box("Receiver", (0.0, 0.0, 0.0), (0.09, 0.12, 0.26), mats["body"])
    bl.add_box("Barrel", (0.0, 0.035, -0.45), (0.045, 0.05, 0.62), mats["body"])
    bl.add_box("Tube", (0.0, -0.025, -0.42), (0.04, 0.04, 0.55), mats["trim"])
    bl.add_box("Forend", (0.0, -0.02, -0.22), (0.075, 0.06, 0.16), mats["wood"])
    bl.add_box("Guard", (0.0, -0.08, 0.02), (0.05, 0.03, 0.1), mats["trim"])
    bl.add_box("Grip", (0.0, -0.11, 0.11), (0.055, 0.13, 0.08), mats["wood"])
    bl.add_box("Stock", (0.0, -0.04, 0.3), (0.06, 0.1, 0.3), mats["wood"])


# ---------------------------------------------------------------------------
# Build and export each prop to its own glTF
# ---------------------------------------------------------------------------


def export_glb(name: str) -> None:
    """Write the current scene to ``assets/<name>.glb`` next to this script.

    Args:
        name: The prop's file name without extension.

    Returns:
        None.
    """
    out = Path(__file__).resolve().parent / "assets" / f"{name}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        export_yup=False,
        export_tangents=True,
        export_normals=True,
        export_texcoords=True,
    )
    print(f"wrote {out}")


def build_one(name: str, builder, bevel: float = bl.BEVEL) -> None:
    """Clear the scene, build one prop, lay out its UVs and export it.

    Args:
        name: The prop's file name without extension.
        builder: The function that models the prop into the empty scene.
        bevel: How wide to round the prop's edges, in meters.

    Returns:
        None.
    """
    bl.clear_scene()
    builder(prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    export_glb(name)


def main() -> None:
    """Build and export every prop.

    Returns:
        None.
    """
    build_one("drone", build_drone)
    build_one("rotor", build_rotor, 0.00390625)
    build_one("door", build_door)
    build_one("item", build_item)
    build_one("exit", build_exit)
    build_one("gun", build_gun, 0.00390625)


if __name__ == "__main__":
    main()
