#!/usr/bin/env python3
r"""A small studio for rendering the book's Blender figures headlessly.

The modelling chapters show each object as it is built, one step at a time.
This module sets up a neutral three-light studio, a soft world and a ground
plane, points a camera at the object, and renders the current Blender scene to
a PNG with Cycles on the CPU, so the figures come out the same on any machine
with no display attached. Geometry in this project is built with Y as up, to
match the glTF the engine loads, so the camera and lights are placed that way.

It is imported by the ``book_figs_*.py`` scripts, not run on its own.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Matrix, Vector

#: How many Cycles samples each figure is rendered with.
SAMPLES: int = 64
#: The width and height of a figure in pixels.
WIDTH: int = 960
HEIGHT: int = 720


def set_world(grey: float = 0.22) -> None:
    """Fill the background with one flat, soft grey.

    Args:
        grey: The background brightness from 0 (black) to 1 (white).

    Returns:
        None.
    """
    world = bpy.data.worlds.new("Studio") if not bpy.data.worlds else bpy.data.worlds[0]
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (grey, grey, grey, 1.0)
    bg.inputs["Strength"].default_value = 1.0


def add_ground(y: float) -> None:
    """Lay a large neutral plane under the object to catch its shadow.

    Args:
        y: The height to place the floor at, in meters (Y is up).

    Returns:
        None.
    """
    bpy.ops.mesh.primitive_plane_add(size=40.0, location=(0.0, y, 0.0))
    plane = bpy.context.active_object
    plane.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    mat = bpy.data.materials.new("Ground")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.3, 0.3, 0.32, 1.0)
    plane.data.materials.append(mat)


def add_area(location: tuple[float, float, float], energy: float, size: float) -> None:
    """Add one soft area light aimed at the origin.

    Args:
        location: The light's position as x, y, z in meters.
        energy: The light's power in watts.
        size: The light's edge length in meters, for soft shadows.

    Returns:
        None.
    """
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.active_object
    light.data.energy = energy
    light.data.size = size
    track(light)


def track(obj: bpy.types.Object, target: tuple[float, float, float] = (0.0, 0.0, 0.0)) -> None:
    """Make an object always point at a target, via a Track To constraint.

    Args:
        obj: The camera or light to aim.
        target: The point to look at, as x, y, z in meters.

    Returns:
        None.
    """
    empty = bpy.data.objects.new("Aim", None)
    bpy.context.collection.objects.link(empty)
    empty.location = target
    con = obj.constraints.new("TRACK_TO")
    con.target = empty
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"


def upright(eye: Vector, target: Vector) -> Matrix:
    """Work out the rotation that aims a camera at a point with Y kept as up.

    A Track To constraint keeps Blender's Z as up, which would show this
    project's Y-up models lying on their side, so the camera is turned by hand.

    Args:
        eye: Where the camera stands.
        target: The point it looks at.

    Returns:
        The camera's rotation as a 3x3 matrix.
    """
    back = (eye - target).normalized()
    right = Vector((0.0, 1.0, 0.0)).cross(back).normalized()
    return Matrix((right, back.cross(right), back)).transposed()


def add_camera(location: tuple[float, float, float], target: tuple[float, float, float]) -> None:
    """Place the camera and aim it at a target point.

    Args:
        location: The camera position as x, y, z in meters.
        target: The point the camera looks at, as x, y, z in meters.

    Returns:
        None.
    """
    bpy.ops.object.camera_add(location=location)
    cam = bpy.context.active_object
    cam.rotation_euler = upright(Vector(location), Vector(target)).to_euler()
    bpy.context.scene.camera = cam


def studio(center: tuple[float, float, float], floor_y: float, reach: float) -> None:
    """Build the whole studio around an object: world, floor, lights, camera.

    Args:
        center: The object's center to look at, as x, y, z in meters.
        floor_y: The height of the ground plane, in meters.
        reach: How far back to pull the camera, roughly the object's size.

    Returns:
        None.
    """
    set_world()
    add_ground(floor_y)
    k = (reach / 1.3) ** 2  # keep the light on the object as it grows or shrinks
    add_area((reach, reach * 1.6, -reach), 130.0 * k, reach)
    add_area((-reach * 1.3, reach, reach * 0.8), 70.0 * k, reach)
    add_area((0.0, reach * 0.6, reach * 1.6), 45.0 * k, reach)
    add_camera((reach * 0.95, reach * 0.7, -reach * 1.25), center)


def render(path: str) -> None:
    """Render the current scene to a PNG with Cycles on the CPU.

    Args:
        path: The file path to write the PNG to.

    Returns:
        None.
    """
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = SAMPLES
    scene.render.resolution_x = WIDTH
    scene.render.resolution_y = HEIGHT
    scene.render.filepath = path
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = -0.2
    bpy.ops.render.render(write_still=True)
    print(f"rendered {path}")
