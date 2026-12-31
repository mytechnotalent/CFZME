#!/usr/bin/env python3
r"""Bake the level's lightmap at low quality, into this week's own folder.

The real bake lives in ``engine/build_level.py``. It builds the four rooms,
joins them into one mesh, gives that mesh a second UV set, hangs a lamp in
each room, and asks Cycles to work out how much light lands on every bit of
every surface. At full quality that takes minutes of GPU time and writes into
``engine/assets``.

This script runs exactly the same pipeline, with three things changed from
the outside: the lightmap is smaller, Cycles takes fewer samples, and every
file is written under ``out/`` in this week's folder. It also times each
stage and reads the finished files back, so you can see what was made.

Run it headless, with no Blender window, from the ``WEEK017`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python bake_light.py

It writes ``out/assets/lightmap.png`` and ``out/assets/level.glb``. To try
another quality, give a size and a sample count after a bare ``--``::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python bake_light.py -- 2048 32
"""

from __future__ import annotations

import json
import struct
import sys
import time
from pathlib import Path
from typing import Any, Callable

import bpy
import numpy as np

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import build_level as bl  # noqa: E402 (needs the path line above first)


def numbers_after_dashes() -> list[int]:
    """Collect the whole numbers typed after ``--`` on the command line.

    Blender stops reading its own options at a bare ``--``, so whatever
    follows is left for the script.

    Returns:
        The numbers in the order they were typed; empty if there were none.
    """
    if "--" not in sys.argv:
        return []
    return [int(word) for word in sys.argv[sys.argv.index("--") + 1 :] if word.isdigit()]


#: Where this week's files are written. Nothing goes into ``engine/``.
OUT: Path = HERE / "out"
#: The numbers given on the command line: a size, then a sample count.
EXTRA: list[int] = numbers_after_dashes()
#: The quick lightmap's width and height in pixels (the game's is 4096).
QUICK_SIZE: int = EXTRA[0] if len(EXTRA) > 0 else 1024
#: How many Cycles samples the quick bake takes (the game's bake takes 192).
QUICK_SAMPLES: int = EXTRA[1] if len(EXTRA) > 1 else 16
#: The engine's own ``setup_cycles``, kept so ``quick_cycles`` can call it.
REAL_SETUP: Callable[[], None] = bl.setup_cycles
#: The stages of the pipeline to time, in the order they run.
STAGES: tuple[str, ...] = (
    "join_level",
    "light_uv",
    "add_lamps",
    "setup_cycles",
    "bake_light",
    "export",
)


def redirect() -> None:
    """Point the engine script's output at this week's ``out`` folder.

    ``build_level.py`` finds its ``assets`` folder from ``__file__``, the path
    of its own file. Giving the module a new ``__file__`` inside ``out`` moves
    both the lightmap and the glTF there, without editing the engine.

    Returns:
        None.
    """
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    bl.__file__ = str(OUT / "build_level.py")


def timed(name: str) -> None:
    """Wrap one function of ``build_level`` so it prints how long it took.

    Args:
        name: The function's name inside the ``build_level`` module.

    Returns:
        None.
    """
    real: Callable[..., Any] = getattr(bl, name)

    def wrapper(*args: Any) -> Any:
        """Call the real function and print its running time.

        Args:
            *args: Whatever the real function takes.

        Returns:
            Whatever the real function returns.
        """
        start = time.perf_counter()
        result = real(*args)
        print(f"stage {name:<13}{time.perf_counter() - start:7.2f} s")
        return result

    setattr(bl, name, wrapper)


def quick_cycles() -> None:
    """Lower the Cycles sample count after the engine has set Cycles up.

    Returns:
        None.
    """
    REAL_SETUP()
    bpy.context.scene.cycles.samples = QUICK_SAMPLES


def uv_area(mesh: bpy.types.Mesh, poly: bpy.types.MeshPolygon) -> float:
    """Measure the area one face covers in the ``Light`` UV set.

    Args:
        mesh: The level mesh.
        poly: One face of it.

    Returns:
        The face's area in UV units, where the whole image is 1.0.
    """
    uv = [mesh.uv_layers["Light"].data[i].uv for i in poly.loop_indices]
    pairs = zip(uv, uv[1:] + uv[:1])
    return abs(sum(a.x * b.y - b.x * a.y for a, b in pairs)) / 2.0


def report_density() -> None:
    """Print how many lightmap pixels cover one meter of the level.

    Returns:
        None.
    """
    mesh = bpy.data.objects["Level"].data
    meters = sum(poly.area for poly in mesh.polygons)
    used = sum(uv_area(mesh, poly) for poly in mesh.polygons)
    per_meter = (used * bl.LIGHT_SIZE**2 / meters) ** 0.5
    print(f"surface {meters:.1f} square meters on {100.0 * used:.1f}% of the image")
    print(f"density {per_meter:.1f} pixels per meter, {100.0 / per_meter:.1f} cm per pixel")


def report_png(path: Path) -> None:
    """Read the lightmap back and print its size and the light it holds.

    Blender turns the file's numbers back into plain amounts of light as it
    loads them, so multiplying by ``LIGHT_RANGE`` gives what the bake found.

    Args:
        path: The lightmap PNG that was just written.

    Returns:
        None.
    """
    image = bpy.data.images.load(str(path))
    px = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    rgb = px.reshape(-1, 4)[:, :3] * bl.LIGHT_RANGE
    lit = rgb[rgb.max(axis=1) > 1e-5]
    print(f"lightmap {image.size[0]} x {image.size[1]} pixels, {path.stat().st_size} bytes")
    print(f"lit pixels {len(lit)} of {len(rgb)} ({100.0 * len(lit) / len(rgb):.1f}%)")
    print(f"light read back: median {np.median(lit):.4f}, brightest {lit.max():.4f}")


def report_glb(path: Path) -> None:
    """Read the glTF back and print the vertex data its mesh carries.

    A ``.glb`` file starts with a 12-byte header and then a chunk of JSON
    text that lists everything in the file.

    Args:
        path: The ``.glb`` file that was just written.

    Returns:
        None.
    """
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + length])
    prims = doc["meshes"][0]["primitives"]
    print(f"level.glb {len(data)} bytes, {len(doc['meshes'])} mesh, {len(prims)} primitives")
    print("attributes", sorted(prims[0]["attributes"]))


def main() -> None:
    """Run the real pipeline at low quality and report what it made.

    Returns:
        None.
    """
    print(f"quick bake: {QUICK_SIZE} pixels a side, {QUICK_SAMPLES} samples")
    redirect()
    bl.LIGHT_SIZE = QUICK_SIZE
    bl.setup_cycles = quick_cycles
    for name in STAGES:
        timed(name)
    start = time.perf_counter()
    bl.build()
    bl.export()
    print(f"whole pipeline     {time.perf_counter() - start:7.2f} s")
    report_density()
    report_png(OUT / "assets" / "lightmap.png")
    report_glb(OUT / "assets" / "level.glb")


if __name__ == "__main__":
    main()
