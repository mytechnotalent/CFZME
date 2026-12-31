# Week 17a: Every Line and Every Step in LLDB

This is the second notebook of [Week 17](WEEK017.md), *Light You Bake Once: Lamps, Cycles and the Lightmap*. First the **source code**, then **every line in words**, then **how to open the program**, and then **every step**: you will run the bake one function at a time, look inside the level after each one, break the join on purpose to see the bug, and read real numbers out of the finished lightmap.

One thing is different this week, and it is better to say it at once. **There is no LLDB in this notebook.** LLDB is a debugger for compiled programs: it steps through machine code that the C compiler made, using the names and line numbers that `-g` put into the program. This week's program is not compiled. It is Python text, read and run by the Python that lives inside Blender. There is no machine code of yours for LLDB to stop in. So this week you step with the tool made for the job: **Blender's Python console**. It does what LLDB does for C. You run one line, stop, and look at any value you like. LLDB comes back in Week 18, with the C code that loads the lightmap.

---

## The source code

The program of the week is one file, `bake_light.py`. It runs the real bake from `engine/build_level.py` at low quality and writes into `WEEK017/out/`.

*(The docstrings and the `#:` comment lines are left out here so the code is short enough to see whole. They are all in the real file and in [Week 17](WEEK017.md).)*

### `bake_light.py`

```python
#!/usr/bin/env python3

from __future__ import annotations

import json
import struct
import sys
import time
from pathlib import Path
from typing import Any, Callable

import bpy
import numpy as np

HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import build_level as bl  # noqa: E402 (needs the path line above first)


def numbers_after_dashes() -> list[int]:
    if "--" not in sys.argv:
        return []
    return [int(word) for word in sys.argv[sys.argv.index("--") + 1 :] if word.isdigit()]


OUT: Path = HERE / "out"
EXTRA: list[int] = numbers_after_dashes()
QUICK_SIZE: int = EXTRA[0] if len(EXTRA) > 0 else 1024
QUICK_SAMPLES: int = EXTRA[1] if len(EXTRA) > 1 else 16
REAL_SETUP: Callable[[], None] = bl.setup_cycles
STAGES: tuple[str, ...] = (
    "join_level",
    "light_uv",
    "add_lamps",
    "setup_cycles",
    "bake_light",
    "export",
)


def redirect() -> None:
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    bl.__file__ = str(OUT / "build_level.py")


def timed(name: str) -> None:
    real: Callable[..., Any] = getattr(bl, name)

    def wrapper(*args: Any) -> Any:
        start = time.perf_counter()
        result = real(*args)
        print(f"stage {name:<13}{time.perf_counter() - start:7.2f} s")
        return result

    setattr(bl, name, wrapper)


def quick_cycles() -> None:
    REAL_SETUP()
    bpy.context.scene.cycles.samples = QUICK_SAMPLES


def uv_area(mesh: bpy.types.Mesh, poly: bpy.types.MeshPolygon) -> float:
    uv = [mesh.uv_layers["Light"].data[i].uv for i in poly.loop_indices]
    pairs = zip(uv, uv[1:] + uv[:1])
    return abs(sum(a.x * b.y - b.x * a.y for a, b in pairs)) / 2.0


def report_density() -> None:
    mesh = bpy.data.objects["Level"].data
    meters = sum(poly.area for poly in mesh.polygons)
    used = sum(uv_area(mesh, poly) for poly in mesh.polygons)
    per_meter = (used * bl.LIGHT_SIZE**2 / meters) ** 0.5
    print(f"surface {meters:.1f} square meters on {100.0 * used:.1f}% of the image")
    print(f"density {per_meter:.1f} pixels per meter, {100.0 / per_meter:.1f} cm per pixel")


def report_png(path: Path) -> None:
    image = bpy.data.images.load(str(path))
    px = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    rgb = px.reshape(-1, 4)[:, :3] * bl.LIGHT_RANGE
    lit = rgb[rgb.max(axis=1) > 1e-5]
    print(f"lightmap {image.size[0]} x {image.size[1]} pixels, {path.stat().st_size} bytes")
    print(f"lit pixels {len(lit)} of {len(rgb)} ({100.0 * len(lit) / len(rgb):.1f}%)")
    print(f"light read back: median {np.median(lit):.4f}, brightest {lit.max():.4f}")


def report_glb(path: Path) -> None:
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + length])
    prims = doc["meshes"][0]["primitives"]
    print(f"level.glb {len(data)} bytes, {len(doc['meshes'])} mesh, {len(prims)} primitives")
    print("attributes", sorted(prims[0]["attributes"]))


def main() -> None:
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
```

---

## Every line in words

### `bake_light.py`: the top of the file

- **`#!/usr/bin/env python3`** The shebang. It marks the file as a Python 3 script.
- **`from __future__ import annotations`** Lets the type hints use the newest style on any Python.
- **`import json`** Brings in the reader for JSON text, used on the `.glb` file.
- **`import struct`** Brings in the tool that reads a number out of raw bytes.
- **`import sys`** Brings in the module search path and the command line.
- **`import time`** Brings in the stopwatch.
- **`from pathlib import Path`** Brings in `Path`, for file paths joined with `/`.
- **`from typing import Any, Callable`** Brings in two type hints: any type, and anything that can be called.
- **`import bpy`** Brings in Blender itself. This only works inside Blender.
- **`import numpy as np`** Brings in NumPy, the array library, under the short name `np`.
- **`HERE: Path = Path(__file__).resolve().parent`** The folder this script is in: `WEEK017`.
- **`sys.path.insert(0, str(HERE.parent / "engine"))`** Puts the `engine` folder at the front of the list of places Python looks for modules.
- **`import build_level as bl`** Loads `engine/build_level.py` as a module named `bl`. Its `main` does not run, because of the guard at its end.

### `numbers_after_dashes`

- **`def numbers_after_dashes() -> list[int]:`** Begins a function that returns a list of whole numbers.
- **`if "--" not in sys.argv:`** Asks whether the command line has a bare `--` in it.
- **`return []`** If not, no numbers were given. Hands back an empty list.
- **`return [int(word) for word in sys.argv[sys.argv.index("--") + 1 :] if word.isdigit()]`** Takes every word after the `--`, keeps the ones made only of digits, and turns each into a whole number.

### The constants

- **`OUT: Path = HERE / "out"`** The folder everything is written under.
- **`EXTRA: list[int] = numbers_after_dashes()`** The numbers from the command line, read once.
- **`QUICK_SIZE: int = EXTRA[0] if len(EXTRA) > 0 else 1024`** The lightmap's size: the first number given, or 1024.
- **`QUICK_SAMPLES: int = EXTRA[1] if len(EXTRA) > 1 else 16`** The sample count: the second number given, or 16.
- **`REAL_SETUP: Callable[[], None] = bl.setup_cycles`** A second name for the engine's own `setup_cycles`, kept before it is replaced.
- **`STAGES: tuple[str, ...] = ( ... )`** The names of the six engine functions to time.

### `redirect`

- **`def redirect() -> None:`** Begins the function that moves the output.
- **`(OUT / "assets").mkdir(parents=True, exist_ok=True)`** Makes `out/assets`, and `out` too if needed. No complaint if they exist.
- **`bl.__file__ = str(OUT / "build_level.py")`** Tells the engine module that its file is in `out`. `save_light` and `export` work out their folder from this value, so they now write to `out/assets`.

### `timed`

- **`def timed(name: str) -> None:`** Begins the function that puts a stopwatch round one engine function.
- **`real: Callable[..., Any] = getattr(bl, name)`** Fetches the engine function by its name and keeps it.
- **`def wrapper(*args: Any) -> Any:`** Begins a function inside the function. It accepts any arguments.
- **`start = time.perf_counter()`** Reads the clock.
- **`result = real(*args)`** Calls the real function with the same arguments and keeps what it returns.
- **`print(f"stage {name:<13}{time.perf_counter() - start:7.2f} s")`** Prints the name, padded to 13 characters, and the seconds that passed.
- **`return result`** Hands back what the real function returned.
- **`setattr(bl, name, wrapper)`** Stores the wrapper in the module under the original name. Calls to that name are now timed.

### `quick_cycles`

- **`def quick_cycles() -> None:`** Begins the stand-in for `setup_cycles`.
- **`REAL_SETUP()`** Calls the engine's real `setup_cycles`: Cycles, Metal, GPU, 192 samples, denoising, 8 bounces, a dark world.
- **`bpy.context.scene.cycles.samples = QUICK_SAMPLES`** Then lowers the samples to the quick value.

### `uv_area`

- **`def uv_area(mesh, poly) -> float:`** Begins a function that returns one face's area on the lightmap.
- **`uv = [mesh.uv_layers["Light"].data[i].uv for i in poly.loop_indices]`** Collects the `Light` UV of each corner of the face.
- **`pairs = zip(uv, uv[1:] + uv[:1])`** Pairs each corner with the next one round the face.
- **`return abs(sum(a.x * b.y - b.x * a.y for a, b in pairs)) / 2.0`** The shoelace formula: the area of the flat shape those corners make.

### `report_density`

- **`def report_density() -> None:`** Begins the first report.
- **`mesh = bpy.data.objects["Level"].data`** Finds the joined level by name and takes its mesh.
- **`meters = sum(poly.area for poly in mesh.polygons)`** Adds up the real area of every face, in square meters.
- **`used = sum(uv_area(mesh, poly) for poly in mesh.polygons)`** Adds up the share of the picture that every face covers.
- **`per_meter = (used * bl.LIGHT_SIZE**2 / meters) ** 0.5`** Texels covered, divided by square meters, then the square root: texels along one meter.
- **`print(f"surface ...")`** Prints the level's surface and the share of the picture in use.
- **`print(f"density ...")`** Prints texels per meter and centimeters per texel.

### `report_png`

- **`def report_png(path: Path) -> None:`** Begins the second report.
- **`image = bpy.data.images.load(str(path))`** Loads the saved lightmap back from disk.
- **`px = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)`** Makes room for four numbers per pixel.
- **`image.pixels.foreach_get(px)`** Copies the picture's numbers into that room.
- **`rgb = px.reshape(-1, 4)[:, :3] * bl.LIGHT_RANGE`** One row per pixel, the three colours only, multiplied back by 4.0.
- **`lit = rgb[rgb.max(axis=1) > 1e-5]`** Keeps the pixels that hold some light.
- **`print(f"lightmap ...")`** Prints the picture's width, height and file size.
- **`print(f"lit pixels ...")`** Prints how many pixels hold light, and the percentage.
- **`print(f"light read back: ...")`** Prints the middle value and the brightest value of the light.

### `report_glb`

- **`def report_glb(path: Path) -> None:`** Begins the third report.
- **`data = path.read_bytes()`** Reads the whole `.glb` file as raw bytes.
- **`length = struct.unpack_from("<I", data, 12)[0]`** Reads the whole number at byte 12: the length of the JSON text.
- **`doc = json.loads(data[20 : 20 + length])`** Turns the text that starts at byte 20 into Python lists and dictionaries.
- **`prims = doc["meshes"][0]["primitives"]`** Takes the pieces of the first mesh, one per material.
- **`print(f"level.glb ...")`** Prints the file size, the number of meshes and the number of pieces.
- **`print("attributes", sorted(prims[0]["attributes"]))`** Prints the kinds of data each corner carries.

### `main`

- **`def main() -> None:`** Begins the function that runs everything.
- **`print(f"quick bake: ...")`** Says which size and sample count are in use.
- **`redirect()`** Moves the output to `out/` before anything can be written.
- **`bl.LIGHT_SIZE = QUICK_SIZE`** Shrinks the lightmap.
- **`bl.setup_cycles = quick_cycles`** Swaps in the low-sample set-up.
- **`for name in STAGES:`** / **`timed(name)`** Puts a stopwatch round each of the six stages.
- **`start = time.perf_counter()`** Starts the clock for the whole run.
- **`bl.build()`** Runs the engine's real `build`: the level, the join, the unwrap, the lamps, Cycles and the bake.
- **`bl.export()`** Runs the engine's real `export`: writes `level.glb`.
- **`print(f"whole pipeline ...")`** Prints the total time.
- **`report_density()`**, **`report_png(...)`**, **`report_glb(...)`** The three reports.
- **`if __name__ == "__main__":`** / **`main()`** Runs `main` only when the file is run directly, not when it is imported. This is what lets you step through it below.

### The other three files

`light_figs.py`, the `Makefile` and `build.sh` are walked line by line in Part 11 of [Week 17](WEEK017.md). In short:

- **`light_figs.py`** builds the same rooms through `bl`, hangs the lamps with `bl.add_lamps()`, sets Cycles up with `bl.setup_cycles()`, and renders: `shot(1, 0)` with no bounces, `shot(2, 8)` with eight, and `shot(4, 8, 900, 900)` from above after deleting the `Ceiling` object.
- **`Makefile`**: `make` runs `bake_light.py -- $(SIZE) $(SAMPLES)` in a windowless Blender, `make figs` runs `light_figs.py`, and `make clean` removes `out`.
- **`build.sh`** does the same from a shell script: the bake by default, the figures if you give it the word `figs`.

---

## How to open the program

In C you build with `-g` and type `lldb ./program`. Here you start Blender with no window and ask for its Python console. From the `WEEK017` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python-console
```

`--background` keeps the window shut. `--python-console` gives you a prompt, `>>>`, where every line you type is run at once. If you type an expression, such as `2 + 3`, the console prints its value. That is your `frame variable` and your `p`.

| In LLDB (C) | In the Python console |
| ----------- | --------------------- |
| `breakpoint set` and `run` | Not needed. Nothing runs until you type it. |
| `next` | Type the next line of the program yourself. |
| `step` into a function | Type the lines of that function yourself. |
| `frame variable x`, `p x` | Type `x`. |
| `p some_function(x)` | Type `some_function(x)`. |
| `kill`, `quit` | Press **Ctrl+D**. |

Two things to know before you start. A loop needs an empty line after it to tell the console it is finished. And when a console line calls one of Blender's tools, the console prints `{'FINISHED'}`, which is what the tool returned.

Every piece of output below is real. Blender's own chatter (the glTF exporter's `INFO` lines) is left out, and the start of each path is cut to `...`.

---

## Every step

### Session 1: the bake, one function at a time

**1. Load the program without running it.**

```
>>> import sys; sys.path.insert(0, ".")
>>> import bpy
>>> import bake_light as k
>>> k.QUICK_SIZE, k.QUICK_SAMPLES
(1024, 16)
```

The first line lets Python find files in the current folder. `import bake_light as k` runs the file from top to bottom, which defines everything, but the guard at the end keeps `main` from running. There was no `--` on the command line, so the two settings took their defaults.

**2. Watch `redirect` move the output.**

```
>>> k.bl.__file__
'.../CFZME/engine/build_level.py'
>>> k.redirect()
>>> k.bl.__file__
'.../CFZME/WEEK017/out/build_level.py'
```

Before: the engine's real file. After: a path inside `out`. No such file exists, and none has to. `save_light` and `export` only take the folder part of this value.

**3. Look at the engine's three numbers, then change one.**

```
>>> k.bl.LIGHT_SIZE, k.bl.LIGHT_RANGE, k.bl.LAMP_WATTS
(4096, 4.0, 700.0)
>>> k.bl.LIGHT_SIZE = k.QUICK_SIZE
>>> k.bl.setup_cycles = k.quick_cycles
```

These are the second and third lines of `main`. The file `engine/build_level.py` on disk is not touched. Only the copy of its values in this Blender's memory changes, and it is gone when Blender quits.

**4. Build the level.** These are the first lines of the engine's `build`, typed by hand:

```
>>> bl = k.bl
>>> bl.clear_scene()
>>> mat = bl.build_materials()
>>> bl.build_shell(mat)
>>> bl.build_walls(mat)
>>> for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS): bl.casing(i, cx, cz, along_x, mat["trim"])
... 
>>> for r, (cx, cz) in enumerate(bl.ROOMS): bl.room_finish(r, cx, cz, mat)
... 
>>> bl.build_furniture(mat)
>>> bl.check_coplanar()
coplanar check: 194 boxes, 0 visible coplanar pairs
>>> bl.bevel_all(bl.SQUARE)
>>> bl.uv_all()
>>> len(bpy.data.objects)
194
>>> sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
9660
```

The level as Week 16 left it: 194 separate box objects with 9,660 faces between them. (A plain box has 6 faces. The rounded edges of the trim and the furniture add the rest.)

> **Stop and predict:** `join_level` joins these into one object and deletes the faces nobody can see. How many objects will there be afterwards? Will the face count go up, go down, or stay the same?

**5. Step over `join_level`.**

```
>>> level = bl.join_level()
>>> len(bpy.data.objects), level.name
(1, 'Level')
>>> len(level.data.polygons)
9433
>>> level.location
Vector((0.0, 0.0, 0.0))
>>> [uv.name for uv in level.data.uv_layers]
['UVMap']
```

One object, named `Level`. 9,433 faces: 227 fewer than before. Its location is (0, 0, 0), which is the mark `transform_apply` leaves: the origin is at the world's zero point. And it has one UV set, the tiling one from Week 16.

**6. Step over `light_uv`.**

```
>>> bl.light_uv(level)
lightmap faces 9433
>>> [uv.name for uv in level.data.uv_layers]
['UVMap', 'Light']
>>> level.data.uv_layers.active.name
'Light'
>>> [uv.name for uv in level.data.uv_layers if uv.active_render]
['UVMap']
```

Now there are two UV sets. `Light` is the **active** one: tools and the bake use it. `UVMap` still has **active_render**: the textures use it. These are the two flags from Part 6.

**7. Compare the two UV sets on one face.** Find the biggest face in the level and print its four corners in each set:

```
>>> floor = max(level.data.polygons, key=lambda p: p.area)
>>> floor.area, floor.normal
(650.25, Vector((0.0, 1.0, 0.0)))
>>> def span(name): return [tuple(round(c, 3) for c in level.data.uv_layers[name].data[i].uv) for i in floor.loop_indices]
... 
>>> span("UVMap")
[(-2.083, -6.25), (-2.083, 2.25), (6.417, 2.25), (6.417, -6.25)]
>>> span("Light")
[(0.347, 0.347), (0.003, 0.347), (0.003, 0.003), (0.347, 0.003)]
```

`max(..., key=lambda p: p.area)` picks the face with the largest area. A `lambda` is a tiny function with no name, written in place. The face has an area of 650.25 square meters, which is 25.5 × 25.5, and its normal points along +Y, up. It is the top of the floor slab.

In `UVMap` its corners run from -2.083 to 6.417: far outside 0 to 1, because the marble tiles. In `Light` the same four corners sit between 0.003 and 0.347: a private square in the bottom-left corner of the lightmap. Multiply 0.347 by 1024 and you get 355 pixels. Look at the bottom left of Figure 5 in Week 17: that is where the floor is.

**8. Step over `add_lamps`, and list what it made.**

```
>>> bl.add_lamps()
>>> for o in bpy.data.objects:
...     if o.type == "LIGHT": print(o.name, o.data.energy, tuple(o.location), round(o.rotation_euler.x, 4))
... 
Down 700.0 (0.0, 3.8125, 0.0) -1.5708
Down.001 700.0 (0.0, 3.8125, -12.5) -1.5708
Down.002 700.0 (12.5, 3.8125, -12.5) -1.5708
Down.003 700.0 (12.5, 3.8125, 0.0) -1.5708
Up 70.0 (0.0, 3.8125, 0.0) 1.5708
Up.001 70.0 (0.0, 3.8125, -12.5) 1.5708
Up.002 70.0 (12.5, 3.8125, -12.5) 1.5708
Up.003 70.0 (12.5, 3.8125, 0.0) 1.5708
```

Eight lamps. Four are named `Down` with 700 watts, and four are named `Up` with 70. Blender will not have two objects with one name, so it adds `.001`, `.002` and `.003`. The locations are the four room centers, A, B, C and D, all 3.8125 m up. The last column is the turn about X in radians: -1.5708 is a quarter turn one way (shining down), and 1.5708 is a quarter turn the other way (shining up).

**9. Step over `setup_cycles`, and read the settings back.**

```
>>> bl.setup_cycles()
>>> s = bpy.context.scene
>>> s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces
('CYCLES', 'GPU', 16, True, 8)
>>> [(d.name, d.type, d.use) for d in bpy.context.preferences.addons["cycles"].preferences.devices]
[('Apple M2 Max', 'CPU', True), ('Apple M2 Max (GPU - 30 cores)', 'METAL', True)]
```

`bl.setup_cycles` is `quick_cycles` now, because of step 3. So the engine's function ran and set 192 samples, and then the next line lowered it. The proof is the `16`. Everything else is the engine's: Cycles, the GPU, denoising on, 8 bounces. The second command shows the hardware list that `prefs.get_devices()` filled in, with every `use` set to `True`. Your Mac will show its own chip here.

> **Stop and predict:** the next step bakes. `save_light` prints five percentiles of the light. The lamp panels sit a few centimeters from a lamp. Will the last number, the brightest texel, be above or below `LIGHT_RANGE`, which is 4.0?

**10. Step over `bake_light`.** This is the line that takes a few seconds:

```
>>> bl.bake_light(level)
Info: Baking map saved to internal image, save it externally or pack it
lightmap lit texels 447513 percentiles 10/50/90/99/max [0.0329, 0.2409, 1.119, 4.5566, 43.7256]
wrote .../CFZME/WEEK017/out/assets/lightmap.png
```

The brightest texel holds 43.7: more than ten times the range. It will be clipped to 4.0 in the file. Half of the lit texels are below 0.2409.

**11. See the node the bake wrote through.**

```
>>> [n.name for n in level.data.materials[0].node_tree.nodes]
['Principled BSDF', 'Material Output', 'Image Texture', 'Image Texture.001', 'Image Texture.002', 'Image Texture.003', 'Normal Map', 'Image Texture.004']
>>> level.data.materials[0].node_tree.nodes.active.name
'Image Texture.004'
```

The first material has five Image Texture nodes. Four are the texture pictures of Week 16. The fifth, `Image Texture.004`, is the one `bake_light` added, and it is the **active** node. That is how the bake knew where to write.

**12. Read the file back with the program's own report.**

```
>>> k.report_png(k.OUT / "assets" / "lightmap.png")
lightmap 1024 x 1024 pixels, 2659919 bytes
lit pixels 447481 of 1048576 (42.7%)
light read back: median 0.2410, brightest 4.0001
```

The bake said the middle value was 0.2409. The file, read back from disk and multiplied by 4.0, says 0.2410. The brightest is 4.0001, not 43.7: clipped, as predicted. (The `0001` is the tiny error of storing decimals.)

**13. Read single pixels.** Load the picture into an array and look at a few places. Rows are counted from the bottom in Blender, so `1024 - 757` means "757 pixels down from the top".

```
>>> import numpy as np
>>> img = bpy.data.images.load(str(k.OUT / "assets" / "lightmap.png"))
>>> img.is_float, img.depth, img.colorspace_settings.name
(True, 96, 'sRGB')
>>> px = np.empty(1024 * 1024 * 4, dtype=np.float32)
>>> img.pixels.foreach_get(px)
>>> grid = px.reshape(1024, 1024, 4)
>>> grid[5, 5]
array([0., 0., 0., 1.], dtype=float32)
```

`grid[row, column]` is now one pixel: red, green, blue, alpha. The pixel near the bottom-left corner is black. It is in the gap outside every island.

Now five places, each multiplied by `LIGHT_RANGE` to turn it back into light. Find each one in Figure 5 of Week 17:

```
>>> grid[1024 - 757, 90, :3] * 4.0
array([4.0000963, 4.0000963, 3.7517405], dtype=float32)
>>> grid[1024 - 757, 40, :3] * 4.0
array([2.055957 , 1.8641574, 1.5974774], dtype=float32)
>>> grid[1024 - 757, 140, :3] * 4.0
array([0.13634878, 0.12800996, 0.1173752 ], dtype=float32)
>>> grid[1024 - 400, 60, :3] * 4.0
array([0.12123935, 0.09799874, 0.07791887], dtype=float32)
>>> grid[1024 - 62, 522, :3] * 4.0
array([4.0000963, 4.0000963, 4.0000963], dtype=float32)
```

| Pixel (column, row from top) | Where it is in the picture | Light (red, green, blue) | What it shows |
| ---------------------------- | -------------------------- | ------------------------ | ------------- |
| (90, 757) | The glow in the middle of a floor square | 4.00, 4.00, 3.75 | The floor right under a lamp. Red and green are clipped at the range. |
| (40, 757) | The same floor, nearer a wall | 2.06, 1.86, 1.60 | About half as bright. The pool of light is fading. |
| (140, 757) | The small dark square beside the glow | 0.14, 0.13, 0.12 | At the pedestal, where the floor is covered and shaded. About fifteen times darker than the floor at (40, 757). |
| (60, 400) | A dim brown ceiling square | 0.12, 0.10, 0.08 | The ceiling: bounced light only. |
| (522, 62) | A tiny white square near the top | 4.00, 4.00, 4.00 | The underside of a lamp panel, clipped to the very top. |

Look at the colours as well as the brightness. On the floor at (40, 757) red is 2.06 and blue is 1.60: that is the lamp's own warm colour, (1.0, 0.93, 0.82), arriving directly. On the ceiling red is 0.12 and blue is 0.08: blue is now only two thirds of red. The light on the ceiling is **warmer** than the lamp's light. It bounced off the cream floor and the plaster walls on its way up and took some of their colour with it. That is the colour of indirect light, measured.

**14. See the sRGB curve.** The numbers in step 13 were already un-curved by Blender as it loaded the file. Tell Blender to stop doing that, and look at what is really stored:

```
>>> img.colorspace_settings.name = "Non-Color"
>>> img.pixels.foreach_get(px)
>>> raw = px.reshape(1024, 1024, 4)[1024 - 757, 40, :3]
>>> raw
array([0.74450296, 0.71253526, 0.6647135 ], dtype=float32)
>>> raw * 65535
array([48791., 46696., 43562.], dtype=float32)
>>> raw ** 2.2 * 4.0
array([2.0900955, 1.8977281, 1.6287555], dtype=float32)
```

The file stores 0.7445 for red at this pixel, which is the whole number 48,791 out of 65,535 (the file has 16 bits per colour). The light there is 2.06 out of a range of 4, so you might expect about half, 0.51. It is stored as 0.74 because the sRGB curve pushes values up, to spend more of the file's steps on the dark end.

The last line is exactly what the shader does: raise to the power 2.2 and multiply by 4.0. It gives 2.09, where Blender's exact un-curving gave 2.06. The power 2.2 is a close stand-in for the true sRGB curve, about 2% out at this pixel. That is too small a difference to see in a lit room.

**15. Step over `export`, and read the file back.**

```
>>> bl.export()
wrote .../CFZME/WEEK017/out/assets/level.glb
>>> k.report_glb(k.OUT / "assets" / "level.glb")
level.glb 25263216 bytes, 1 mesh, 8 primitives
attributes ['NORMAL', 'POSITION', 'TANGENT', 'TEXCOORD_0', 'TEXCOORD_1']
```

One mesh, in eight pieces, one for each material. And every corner carries five kinds of data: its position, its normal, its tangent, and **two** sets of texture coordinates. `TEXCOORD_0` is `UVMap`. `TEXCOORD_1` is `Light`. Week 18 picks them up in C.

Press **Ctrl+D** to leave the console.

### Session 2: the join bug, caught in the act

Part 5 of Week 17 said that `join_level` must apply the level's transforms before it removes hidden faces, and that leaving this out once deleted the floor. Now do the join by hand, stop in the middle, and look.

**16. Start a new console and build the level again.**

```
>>> import sys; sys.path.insert(0, ".")
>>> import bpy, bmesh
>>> import bake_light as k
>>> bl = k.bl
>>> bl.clear_scene()
>>> mat = bl.build_materials()
>>> bl.build_shell(mat); bl.build_walls(mat)
>>> for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS): bl.casing(i, cx, cz, along_x, mat["trim"])
... 
>>> for r, (cx, cz) in enumerate(bl.ROOMS): bl.room_finish(r, cx, cz, mat)
... 
>>> bl.build_furniture(mat); bl.bevel_all(bl.SQUARE); bl.uv_all()
```

**17. Type the first lines of `join_level` yourself, and stop before `transform_apply`.**

```
>>> meshes = [o for o in bpy.data.objects if o.type == "MESH"]
>>> meshes[0].name, tuple(meshes[0].location)
('Case0Head', (6.25, 3.0625, 0.0))
>>> bpy.ops.object.select_all(action="DESELECT")
{'FINISHED'}
>>> for obj in meshes: obj.select_set(True)
... 
>>> bpy.context.view_layer.objects.active = meshes[0]
>>> bpy.ops.object.join()
{'FINISHED'}
>>> level = bpy.context.active_object
>>> tuple(level.location)
(6.25, 3.0625, 0.0)
```

The first mesh in the list is `Case0Head`, the header over doorway 0, and its origin is at (6.25, 3.0625, 0). After the join, the whole level's origin is **that same point**: three meters up, in a doorway. Every corner of the level is now stored relative to it.

**18. Ask `hidden_face` what it would delete, right now.** Set up the two corners as `join_level` does, and write a small function that counts without deleting:

```
>>> lo = (-bl.HALF, 0.0, -bl.PITCH - bl.HALF)
>>> hi = (bl.PITCH + bl.HALF, bl.WALL_H, bl.HALF)
>>> lo, hi
((-6.0, 0.0, -18.5), (18.5, 4.0, 6.0))
>>> def count():
...     bm = bmesh.new()
...     bm.from_mesh(level.data)
...     dead = [f for f in bm.faces if bl.hidden_face(f, lo, hi)]
...     tops = [f for f in bm.faces if f.calc_area() > 600.0 and f.normal.y > 0.5]
...     floor = min(tops, key=lambda f: f.calc_center_median().y)
...     print(len(bm.faces), "faces,", len(dead), "would be deleted")
...     print("floor center", tuple(round(c, 4) for c in floor.calc_center_median()), "deleted:", floor in dead)
...     bm.free()
... 
```

`count` loads the faces, lists the ones `hidden_face` calls hidden, and finds the floor's top face: of the big faces that point up, the lower one. Then it prints two lines.

> **Stop and predict:** the floor's top face is at height 0 in the world. The origin is at height 3.0625. What height is stored for the floor's center? Which of the three tests in `hidden_face` will it fail?

```
>>> count()
9660 faces, 7883 would be deleted
floor center (0.0, -3.0625, -6.25) deleted: True
```

There is the bug. The floor's center is stored as y = -3.0625. Test 1 asks whether that is below `lo[1]`, which is 0.0. It is. The floor would be deleted, along with 7,882 other faces: more than four fifths of the level.

**19. Now run the one line that fixes it, and ask again.**

```
>>> bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
{'FINISHED'}
>>> tuple(level.location)
(0.0, 0.0, 0.0)
>>> count()
9660 faces, 227 would be deleted
floor center (6.25, 0.0, -6.25) deleted: False
```

The origin is at the world's zero point. The floor's center is stored as y = 0.0, its true height. Its normal points up, so test 2 lets it pass. Only 227 faces would go: the outer skin. And 9,660 - 227 = 9,433, the `lightmap faces` number every bake prints.

Nothing about the level moved between step 18 and step 19. Only the way its numbers are **stored** changed. That is the whole bug.

### Session 3: the files, from the shell

**20. Ask macOS about the lightmap you made.** `sips` comes with macOS. From the `WEEK017` folder, after `make`:

```
sips -g pixelWidth -g pixelHeight -g bitsPerSample -g space out/assets/lightmap.png
```

```
.../CFZME/WEEK017/out/assets/lightmap.png
  pixelWidth: 1024
  pixelHeight: 1024
  bitsPerSample: 16
  space: RGB
```

1024 by 1024, as asked. Sixteen bits for each colour, which is the size Blender uses when it saves a float picture as a PNG.

**21. And about the game's lightmap.**

```
sips -g pixelWidth -g pixelHeight -g bitsPerSample ../engine/assets/lightmap.png
```

```
.../CFZME/engine/assets/lightmap.png
  pixelWidth: 4096
  pixelHeight: 4096
  bitsPerSample: 16
```

The same kind of file, four times as wide and four times as tall.

**22. Compare the sizes on disk.**

```
ls -l out/assets ../engine/assets/lightmap.png ../engine/assets/level.glb
```

Here are the sizes from that listing, in bytes:

| File | Bytes |
| ---- | ----- |
| `out/assets/lightmap.png` (1024, 16 samples) | 2,659,861 |
| `../engine/assets/lightmap.png` (4096, 192 samples) | 35,226,451 |
| `out/assets/level.glb` | 25,263,216 |
| `../engine/assets/level.glb` | 25,263,216 |

The game's lightmap has 16 times the pixels and is about 13 times the size on disk. A PNG is compressed, and smooth, clean pictures compress better than speckled ones, which is the likely reason. The size of your own quick lightmap will differ from this by a few hundred bytes from run to run, because the noise is never quite the same twice. The two `level.glb` files are the same size to the byte. The lightmap is not inside them.

**23. Count the game's own lit texels.** One last look from the Python console, at the real file. This only reads it. Start the console and import as in step 1, then:

```
>>> import numpy as np
>>> big = bpy.data.images.load(str(k.HERE.parent / "engine" / "assets" / "lightmap.png"))
>>> tuple(big.size), big.is_float
((4096, 4096), True)
>>> bp = np.empty(4096 * 4096 * 4, dtype=np.float32)
>>> big.pixels.foreach_get(bp)
>>> rgb = bp.reshape(-1, 4)[:, :3] * 4.0
>>> lit = rgb[rgb.max(axis=1) > 1e-5]
>>> len(lit), round(100.0 * len(lit) / len(rgb), 1)
(6284633, 37.5)
>>> [round(float(np.percentile(lit, q)), 4) for q in (10, 50, 90, 99, 100)]
[0.046, 0.255, 1.163, 3.9856, 4.0001]
```

The game's lightmap has 6,284,633 lit texels, 37.5% of the picture. Its middle value is 0.255. Your quick bake's was 0.241. Sixteen times fewer texels and twelve times fewer samples, and the amount of light is nearly the same. The last number is 4.0001 here, where the bake's own report had the true brightest value, because this is the file, and the file was clipped at the range.

You ran a path tracer one function at a time. You watched a mesh gain a second set of UVs, listed eight lamps, caught a real bug with the floor's own stored height, and read the warm colour of bounced light straight out of a picture. A lightmap is not magic. It is a picture of numbers, and you have read the numbers.

---

Next: [Week 18](../WEEK018/WEEK018.md).
