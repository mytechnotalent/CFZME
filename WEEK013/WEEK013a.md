# Week 13a: Every Line and Every Step in LLDB

This is the second notebook of [Week 13](WEEK013.md), *Meet Blender: Your First Box, by Hand and by Script*. First the **source code**, then **every line in words**, then **running the Python script** and reading an error made on purpose, then **how to open the viewer in LLDB**, and then **every step**: you will watch `argc` and `argv` choose a file, watch `LoadModel` fill an empty struct, and read the corners of your Blender boxes straight out of the C program's memory.

---

## The source code

This week has two kinds of code: the Python script that builds the model, and the C program that shows it. `player.h` and `player.c` are unchanged from Week 12 and are not repeated.

*(The comment blocks and docstrings are left out here so the code is short enough to see whole. The line numbers that Python and LLDB print later belong to the real files, comments included.)*

### `build_box.py`

```python
#!/usr/bin/env python3

from __future__ import annotations

import sys
from pathlib import Path

import bpy

HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import build_level as bl  # noqa: E402 (needs the path line above first)

OUT: Path = HERE / "out" / "box.glb"

Triple = tuple[float, float, float]

PARTS: tuple[tuple[str, Triple, Triple, Triple], ...] = (
    ("Floor", (0.0, -0.125, 0.0), (8.0, 0.25, 8.0), (0.35, 0.37, 0.40)),
    ("Crate", (0.0, 0.5, 0.0), (1.0, 1.0, 1.0), (0.80, 0.40, 0.10)),
    ("Lid", (0.0, 1.125, 0.0), (0.5, 0.25, 0.5), (0.15, 0.45, 0.80)),
)

def paint(name: str, rgb: Triple) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    return mat

def build() -> None:
    bl.clear_scene()
    for name, center, size, rgb in PARTS:
        bl.add_box(name, center, size, paint(name, rgb))

def report() -> None:
    for name, lo, hi in bl.BOXES:
        print(f"{name}: low {lo} high {hi}")

def export() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(OUT),
        export_format="GLB",
        export_yup=False,
    )
    print(f"wrote {OUT}")

def main() -> None:
    build()
    report()
    export()

if __name__ == "__main__":
    main()
```

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

#define GAME_MODEL "out/box.glb"
#define GAME_BACK 3.0f

typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model model;    // The model loaded from the glTF file.
} Game;

const char *game_model_path(int argc, char *argv[]);

void game_start(Game *game, const char *path);

void game_run(Game *game);

void game_stop(Game *game);

#endif
```

### `game.c`

```c
#include "game.h"

const char *game_model_path(int argc, char *argv[])
{
    if (argc > 1) return argv[1];
    return GAME_MODEL;
}

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 13: Model Viewer");
    SetTargetFPS(60);
    DisableCursor();
}

static void game_reset(Game *game)
{
    player_init(&game->player);
    game->player.position.z = GAME_BACK;
}

static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
}

static void game_update(Game *game, float dt)
{
    game_move(game, dt);
}

static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    DrawModel(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    DrawModelWires(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, BLACK);
    EndMode3D();
}

static void game_hud(void)
{
    DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);
}

static void game_draw(Game *game)
{
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(game, camera);
    game_hud();
    EndDrawing();
}

static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}

void game_start(Game *game, const char *path)
{
    game_open_window();
    game->model = LoadModel(path);
    game_reset(game);
}

void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}

void game_stop(Game *game)
{
    UnloadModel(game->model);
    CloseWindow();
}
```

### `main.c`

```c
#include "game.h"

int main(int argc, char *argv[])
{
    Game game;
    game_start(&game, game_model_path(argc, argv));
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

---

## Every line in words

### `build_box.py`

- **`#!/usr/bin/env python3`** Names the program that runs this file. Python reads it as a comment.
- **`from __future__ import annotations`** Tells Python to keep the type hints as plain notes.
- **`import sys`** Brings in the module about Python itself. `sys.path` is needed two lines down.
- **`from pathlib import Path`** Brings in `Path`, the type for file and folder paths.
- **`import bpy`** Brings in Blender. This line only works when Blender runs the script.
- **`HERE: Path = Path(__file__).resolve().parent`** The folder this script is in: `WEEK013`.
- **`sys.path.insert(0, str(HERE.parent / "engine"))`** Puts the `engine` folder at the front of the list of folders Python searches for imports.
- **`import build_level as bl`** Brings in the game's level builder under the short name `bl`. Its functions are defined; its own `main` does not run.
- **`OUT: Path = HERE / "out" / "box.glb"`** The path of the file to write.
- **`Triple = tuple[float, float, float]`** A short name for "a tuple of three floats".
- **`PARTS: tuple[tuple[str, Triple, Triple, Triple], ...] = (`** Begins the table of boxes: a tuple of rows.
- **`("Floor", (0.0, -0.125, 0.0), (8.0, 0.25, 8.0), (0.35, 0.37, 0.40)),`** Row 0: the floor slab's name, center, size and colour.
- **`("Crate", (0.0, 0.5, 0.0), (1.0, 1.0, 1.0), (0.80, 0.40, 0.10)),`** Row 1: the 1 m crate, standing on the ground, orange.
- **`("Lid", (0.0, 1.125, 0.0), (0.5, 0.25, 0.5), (0.15, 0.45, 0.80)),`** Row 2: the lid on top of the crate, blue.
- **`)`** Ends the table.
- **`def paint(name: str, rgb: Triple) -> bpy.types.Material:`** Begins a function that takes a name and a colour and returns a material.
- **`mat = bpy.data.materials.new(name)`** Asks Blender for a new material with that name.
- **`bsdf = mat.node_tree.nodes["Principled BSDF"]`** Gets the material's main node by its name.
- **`bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)`** Sets the surface colour: red, green, blue, and an alpha of 1 for fully solid.
- **`return mat`** Hands the material back.
- **`def build() -> None:`** Begins the function that builds the scene.
- **`bl.clear_scene()`** Calls the level builder: select everything, delete it, empty the registries.
- **`for name, center, size, rgb in PARTS:`** Loops over the table, unpacking each row into four names.
- **`bl.add_box(name, center, size, paint(name, rgb))`** Makes a material, then calls the level builder to add one box wearing it.
- **`def report() -> None:`** Begins the function that prints what was built.
- **`for name, lo, hi in bl.BOXES:`** Loops over the level builder's registry, unpacking each row into three names.
- **`print(f"{name}: low {lo} high {hi}")`** Prints one box's name and its two opposite corners.
- **`def export() -> None:`** Begins this week's own export function.
- **`OUT.parent.mkdir(parents=True, exist_ok=True)`** Makes the `out` folder if it is not there yet.
- **`bpy.ops.export_scene.gltf(`** Begins the call to Blender's glTF export operator.
- **`filepath=str(OUT),`** Where to write, as plain text.
- **`export_format="GLB",`** One packed binary file.
- **`export_yup=False,`** Do not turn the scene: Y stays Y.
- **`)`** Ends the call.
- **`print(f"wrote {OUT}")`** Says where the file went.
- **`def main() -> None:`** Begins the function that does the whole job.
- **`build()`** Builds the scene.
- **`report()`** Prints the boxes.
- **`export()`** Writes the file.
- **`if __name__ == "__main__":`** True only when this file is the one being run.
- **`main()`** Starts the job.

### `game.h`

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif`** The include guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in `Model`.
- **`#include "player.h"`** Brings in `Player`.
- **`#define GAME_MODEL "out/box.glb"`** The model file used when none is named on the command line.
- **`#define GAME_BACK 3.0f`** How far back from the middle the player starts, in meters.
- **`typedef struct Game {`** Begins the type that holds the whole viewer.
- **`Player player;`** The player from Week 12.
- **`Model model;`** The loaded model. New this week.
- **`} Game;`** Ends the type and names it `Game`.
- **`const char *game_model_path(int argc, char *argv[]);`** Declares the function that picks the file to load.
- **`void game_start(Game *game, const char *path);`** Declares start-up, which now takes the path of the model.
- **`void game_run(Game *game);`** Declares the game loop.
- **`void game_stop(Game *game);`** Declares the clean-up.

### `game.c`

- **`#include "game.h"`** This module's own header, first.
- **`const char *game_model_path(int argc, char *argv[])`** Begins the function that picks the file.
- **`if (argc > 1) return argv[1];`** If a word was typed after the program's name, hand that word back.
- **`return GAME_MODEL;`** Otherwise hand back the default path.
- **`static void game_open_window(void)`** Begins the private function that opens the window.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window exists.
- **`InitWindow(1600, 900, "C From Zero - Week 13: Model Viewer");`** Opens the window with its size and title.
- **`SetTargetFPS(60);`** Asks for sixty frames a second.
- **`DisableCursor();`** Captures the mouse for looking around.
- **`static void game_reset(Game *game)`** Begins the function that puts the player at the start.
- **`player_init(&game->player);`** Sets the player at (0, 1.7, 0), facing -Z.
- **`game->player.position.z = GAME_BACK;`** Moves the player 3 m back, out of the crate.
- **`static void game_move(Game *game, float dt)`** Begins the movement function.
- **`player_turn(&game->player, dt);`** Aims with the mouse or the arrow keys.
- **`player_walk(&game->player, dt);`** Walks with W, A, S and D.
- **`static void game_update(Game *game, float dt)`** Begins the per-frame update.
- **`game_move(game, dt);`** The only thing that changes in a frame this week.
- **`static void game_draw_world(Game *game, Camera3D camera)`** Begins the 3D drawing function.
- **`BeginMode3D(camera);`** Starts drawing in 3D through the camera.
- **`DrawModel(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);`** Draws every mesh of the model, where Blender put it, at its true size, in its own colours.
- **`DrawModelWires(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, BLACK);`** Draws the edges of every triangle again, as black lines.
- **`EndMode3D();`** Goes back to flat drawing.
- **`static void game_hud(void)`** Begins the overlay function.
- **`DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);`** Draws the hint at the top left.
- **`static void game_draw(Game *game)`** Begins the function that draws one frame.
- **`Camera3D camera = player_camera(&game->player);`** Builds this frame's camera from the player.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes the frame to a very dark blue.
- **`game_draw_world(game, camera);`** Draws the 3D scene.
- **`game_hud();`** Draws the text on top.
- **`EndDrawing();`** Shows the frame.
- **`static void game_frame(Game *game)`** Begins the function that runs one frame.
- **`game_update(game, GetFrameTime());`** Advances the game by the time the last frame took.
- **`game_draw(game);`** Draws it.
- **`void game_start(Game *game, const char *path)`** Begins start-up.
- **`game_open_window();`** The window first, because loading needs it.
- **`game->model = LoadModel(path);`** Loads the file and stores the model in the game.
- **`game_reset(game);`** Puts the player at the start.
- **`void game_run(Game *game)`** Begins the game loop.
- **`while (!WindowShouldClose()) {`** Keeps going until Esc or the close button.
- **`game_frame(game);`** One frame.
- **`void game_stop(Game *game)`** Begins the clean-up.
- **`UnloadModel(game->model);`** Gives the model back.
- **`CloseWindow();`** Closes the window.

### `main.c`

- **`#include "game.h"`** Brings in `Game` and the four `game_` functions.
- **`int main(int argc, char *argv[])`** The program's start, taking the count and the words of the command line.
- **`Game game;`** The one variable that holds the whole viewer.
- **`game_start(&game, game_model_path(argc, argv));`** Picks the file, then opens the window and loads it.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Unloads and closes.
- **`return 0;`** Ends the program with success.

### `Makefile`

- **`PROGRAM := viewer`** The name of the program to build.
- **`CC := cc`** The compiler.
- **`CFLAGS := -std=c17 -Wall -Wextra -I../lib/include`** The C rules, the warnings, and where raylib's headers are.
- **`RAYLIB := ../lib/libraylib.a`** The raylib library to link.
- **`FRAMEWORKS := -framework Cocoa ...`** The parts of macOS that raylib needs.
- **`SOURCES := main.c game.c player.c`** Every C file of the viewer.
- **`all: $(PROGRAM)`** Plain `make` builds the viewer.
- **`$(PROGRAM): $(SOURCES)`** The viewer is built from the three C files.
- **`$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@`** Compiles and links them into `viewer`.
- **`clean:` / `rm -f $(PROGRAM)`** `make clean` deletes the built program.
- **`.PHONY: all clean`** Says `all` and `clean` are jobs, not files.

### `build.sh`

- **`#!/bin/bash`** Run this script with `bash`.
- **`set -euo pipefail`** Stop at the first failed command.
- **`HERE="$(cd "$(dirname "$0")" && pwd)"`** Works out the folder the script is in.
- **`cd "$HERE"`** Moves into it, so the build and the run both happen in the week's folder.
- **`SOURCES="main.c game.c player.c"`** Every C file of the viewer.
- **`FRAMEWORKS="-framework Cocoa ..."`** The macOS frameworks raylib needs.
- **`cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o viewer`** Compiles and links.
- **`echo "Built: viewer"`** Says the build worked.
- **`if [ "${1:-}" = "run" ]; then` / `./viewer` / `fi`** Starts the viewer if the first word given to the script is `run`.

---

## Running the Python script, step by step

LLDB debugs compiled programs. A Python script is not compiled, so you watch it a different way: you run it and read what it prints. In the output below, the start of each folder path is cut to `...`, and the times at the left of some lines will be different for you.

**1. Run the script headless.** From the `WEEK013` folder, on one line:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_box.py
```

Here is everything it prints:

```
Floor: low (-4.0, -0.25, -4.0) high (4.0, 0.0, 4.0)
Crate: low (-0.5, 0.0, -0.5) high (0.5, 1.0, 0.5)
Lid: low (-0.25, 1.0, -0.25) high (0.25, 1.25, 0.25)
INFO Draco is available, use library at /Applications/Blender.app/Contents/Resources/5.2/scripts/addons_core/io_scene_gltf2/libbf_intern_draco_bridge.dylib
INFO MeshOptimizer is available, use library at /Applications/Blender.app/Contents/Resources/5.2/scripts/addons_core/io_scene_gltf2/libbf_intern_meshopt_bridge.dylib
00:32:47 | INFO: Starting glTF 2.0 export
00:32:47 | INFO: Extracting primitive: Cube.002
00:32:47 | INFO: Primitives created: 1
00:32:47 | INFO: Extracting primitive: Cube.001
00:32:47 | INFO: Primitives created: 1
00:32:47 | INFO: Extracting primitive: Cube.003
00:32:47 | INFO: Primitives created: 1
00:32:47 | INFO: Finished glTF 2.0 export in 0.008638143539428711 s

wrote .../CFZME/WEEK013/out/box.glb
Blender 5.2.3 LTS (hash e13b728c6880 built 2026-10-22 01:31:22)

Blender quit
```

**2. Match each part of the output to the function that made it.**

| Lines | Printed by | Which means |
| ----- | ---------- | ----------- |
| `Floor: ...`, `Crate: ...`, `Lid: ...` | `report` | `build` has finished: `bl.BOXES` has three rows. |
| The two `INFO ... is available` lines | Blender's exporter | It is getting ready. Nothing of yours. |
| `Starting glTF 2.0 export` to `Finished glTF 2.0 export` | Blender's exporter | `bpy.ops.export_scene.gltf(...)` is running. |
| `Extracting primitive`, three times | Blender's exporter | One for each box: three meshes go into the file. |
| `wrote ...` | `export`, its last line | The file is on the disk. |
| `Blender quit` | Blender | The script reached its end, and `--background` means there is nothing else to do. |

The order of the output is the order of `main`: `build()`, `report()`, `export()`.

**3. Read the corners.** The floor's top (`high` y = 0.0) is the crate's bottom (`low` y = 0.0). The crate's top (1.0) is the lid's bottom (1.0). On X and Z every low is minus its high. Every number is exact.

**4. A puzzle in the log.** The exporter names the meshes `Cube.002`, `Cube.001` and `Cube.003`, not `Floor`, `Crate` and `Lid`. Why?

Because a Blender object has two layers, each with a name of its own. `box.name = name` in `add_box` names the **object**. The **mesh** inside it keeps the name Blender gave it when the cube was added. Blender was asked for both names of each box, and answered:

```
[('Crate', 'Cube.002'), ('Floor', 'Cube.001'), ('Lid', 'Cube.003')]
```

The floor was added first, so its mesh is `Cube.001`. In this run the exporter took the objects in the order Crate, Floor, Lid, which is why `Cube.002` comes first in the log. Remember that order. You will see it again from inside the C program.

**5. Break it on purpose.** In `build`, change `bl.add_box` to `bl.add_bx`. Save and run the same command. The output now ends:

```
Traceback (most recent call last):
  File ".../WEEK013/build_box.py", line 108, in <module>
    main()
    ~~~~^^
  File ".../WEEK013/build_box.py", line 102, in main
    build()
    ~~~~~^^
  File ".../WEEK013/build_box.py", line 68, in build
    bl.add_bx(name, center, size, paint(name, rgb))
    ^^^^^^^^^
AttributeError: module 'build_level' has no attribute 'add_bx'. Did you mean: 'add_box'?
Blender 5.2.3 LTS (hash e13b728c6880 built 2026-10-22 01:31:22)

Blender quit
```

**6. Read it from the bottom.**

| Line | Meaning |
| ---- | ------- |
| `AttributeError: module 'build_level' has no attribute 'add_bx'.` | The kind of error and the reason. An **attribute** is anything you reach with a dot. `build_level` has no `add_bx`. |
| `Did you mean: 'add_box'?` | Python's guess at the fix. It is right. |
| `line 68, in build` | Where it happened: the newest call. The `^` marks sit under `bl.add_bx`. |
| `line 102, in main` | `build` was called from `main`. |
| `line 108, in <module>` | `main` was called from the top level of the file: the last line. |

Three things to notice. There are no `Floor:`, `Crate:` and `Lid:` lines: the script stopped inside `build`, before `report`. There is no `wrote` line: `export` never ran, so no file was written. And Blender still printed `Blender quit`: an error in your script stops the script, not Blender.

**7. Fix it.** Change `add_bx` back to `add_box`, run the script again, and check that the three corner lines and the `wrote` line are back.

---

## How to open the viewer in LLDB

A program that grabs the mouse is awkward to debug. When it stops at a breakpoint its window freezes, still holding the pointer. So for debugging, make a **debug copy** of the week that keeps its window hidden and leaves the mouse alone. Nothing is lost: you are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the week to a folder beside it, so that `../lib` still leads to the same place. The copy takes `out/box.glb` with it:

```
cp -R WEEK013 WEEK013dbg
cd WEEK013dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 13: Model Viewer");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The viewer still runs every frame; you just do not see it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c player.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o viewer
lldb ./viewer
```

Things to know before you start:

- Every piece of output below is real. It was captured from exactly such a hidden-window copy.
- raylib's long loading log, and a few lines of macOS chatter, are left out. Paths are cut to `...`.
- The process number after the word `Process`, and the long numbers that start with `0x`, will be different on your Mac.
- The parts below were recorded in separate LLDB sessions, so the breakpoint numbers start again at 1.
- Delete the `WEEK013dbg` folder when you are done.

---

## Every step, part 1: `argc` and `argv`

**1. Stop on the line of `main` that picks the file.**

```
(lldb) breakpoint set --file main.c --line 22
Breakpoint 1: where = viewer`main + 32 at main.c:22:39, address = 0x0000000100001028
```

> **Look deeper:** why not `breakpoint set --name main`, as in earlier weeks? Try it and LLDB answers `Breakpoint 1: 30 locations.` raylib is linked into your program, and it holds other things with `main` in their names. Naming the file and the line picks the one you mean.

**2. Run with nothing after the program's name.**

```
(lldb) run
Process 42578 launched: '.../WEEK013dbg/viewer' (arm64)
Process 42578 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001028 viewer`main(argc=1, argv=0x000000016fdfeca0) at main.c:22:39
   19  	int main(int argc, char *argv[])
   20  	{
   21  	    Game game;
-> 22  	    game_start(&game, game_model_path(argc, argv));
    	                                      ^
   23  	    game_run(&game);
   24  	    game_stop(&game);
   25  	    return 0;
Target 0: (viewer) stopped.
```

The program has stopped before any window exists. The first line of the frame already shows `argc=1`.

**3. Look at the command line as `main` sees it.** (These three were recorded in another session at the same breakpoint.)

```
(lldb) frame variable argc
(int) argc = 1
(lldb) p argv[0]
(char *) 0x000000016fdfef38 ".../WEEK013dbg/viewer"
(lldb) p argv[1]
(char *) 0x0000000000000000
```

One word. `argv[0]` is the program itself, by its full path. `argv[1]` is all zeros: a **null pointer**, a pointer that points at nothing. There is no second word. This is exactly why the code checks `argc` before it touches `argv[1]`.

> **Stop and predict:** `argc` is 1. Which of the two `return` lines of `game_model_path` will run?

**4. Step into `game_model_path`.**

```
(lldb) step
Process 42578 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100001070 viewer`game_model_path(argc=1, argv=0x000000016fdfeca0) at game.c:15:9
   12  	
   13  	const char *game_model_path(int argc, char *argv[])
   14  	{
-> 15  	    if (argc > 1) return argv[1];
    	        ^
   16  	    return GAME_MODEL;
   17  	}
   18  	
Target 0: (viewer) stopped.
(lldb) frame variable
(int) argc = 1
(char **) argv = 0x000000016fdfeca0
```

The two arguments were copied into the function's own parameters. `argv` has the same address as in `main`: the array was not copied, only the pointer to it. LLDB writes the type as `char **`, "a pointer to a pointer to a `char`". As a parameter, `char *argv[]` and `char **argv` mean the same thing.

**5. Let it finish and see what it returns.**

```
(lldb) finish
Process 42578 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (const char *) $0 = 0x000000010009cca0 "out/box.glb"

       frame #0: 0x0000000100001034 viewer`main(argc=1, argv=0x000000016fdfeca0) at main.c:22:23
   19  	int main(int argc, char *argv[])
   20  	{
   21  	    Game game;
-> 22  	    game_start(&game, game_model_path(argc, argv));
    	                      ^
   23  	    game_run(&game);
   24  	    game_stop(&game);
   25  	    return 0;
Target 0: (viewer) stopped.
(lldb) kill
Process 42578 exited with status = 9 (0x00000009) killed
```

`"out/box.glb"`: the default. `argc > 1` was false, so the second `return` ran. Look at the address, `0x000000010009cca0`. It starts `0x00000001000`, like the address of `main` itself. The default string is part of the program.

**6. Run again, with a word.** In LLDB, anything you type after `run` becomes the program's command line:

```
(lldb) run out/nope.glb
Process 42583 launched: '.../WEEK013dbg/viewer' (arm64)
Process 42583 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001028 viewer`main(argc=2, argv=0x000000016fdfec88) at main.c:22:39
```

`argc=2` now. (The file `out/nope.glb` does not exist. That is on purpose, for step 9.)

**7. Step in and look.**

```
(lldb) step
Process 42583 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100001070 viewer`game_model_path(argc=2, argv=0x000000016fdfec88) at game.c:15:9
   12  	
   13  	const char *game_model_path(int argc, char *argv[])
   14  	{
-> 15  	    if (argc > 1) return argv[1];
    	        ^
   16  	    return GAME_MODEL;
   17  	}
   18  	
Target 0: (viewer) stopped.
(lldb) frame variable argc argv[1]
(int) argc = 2
(char *) argv[1] = 0x000000016fdfef70 "out/nope.glb"
```

`argv[1]` is no longer null. It is the word you typed.

**8. Finish.**

```
(lldb) finish
Process 42583 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (const char *) $1 = 0x000000016fdfef70 "out/nope.glb"
```

This time the first `return` ran. Compare the two addresses: the returned pointer, `0x000000016fdfef70`, **is** `argv[1]`. The function did not copy the text. It handed back the pointer it was given. And this address starts `0x000000016f`, far from the program's own: the words of the command line live in memory that macOS set up when it started the program.

**9. Carry on to see what a missing file does.** Set a second breakpoint just after the load, and continue. (This step was recorded in a session of its own, so its process number is different.)

```
(lldb) breakpoint set --name game_reset
Breakpoint 2: where = viewer`game_reset + 16 at game.c:38:18, address = 0x0000000100001148
(lldb) continue
```

raylib prints its start-up log, which ends:

```
WARNING: FILEIO: [out/nope.glb] Failed to open file
WARNING: MESH: [out/nope.glb] Failed to load model mesh(es) data
WARNING: MATERIAL: [out/nope.glb] Failed to load model material data, default to white material
Process 40928 resuming
Process 40928 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100001148 viewer`game_reset(game=0x000000016fdfe530) at game.c:38:18
   35  	 */
   36  	static void game_reset(Game *game)
   37  	{
-> 38  	    player_init(&game->player);
    	                 ^
   39  	    game->player.position.z = GAME_BACK;
   40  	}
   41  	
Target 0: (viewer) stopped.
(lldb) p game->model.meshCount
(int) 0
(lldb) p game->model.materialCount
(int) 1
(lldb) kill
```

The program did not crash. `LoadModel` returned a `Model` with **zero meshes** and one material, the default white one. A model with nothing in it draws nothing. That is the empty dark window from Part 13 of the notebook, seen from the inside.

---

## Every step, part 2: watch `LoadModel` fill the struct

Start a fresh session with `lldb ./viewer`.

**10. Stop at the top of `game_start`.**

```
(lldb) breakpoint set --name game_start
Breakpoint 1: where = viewer`game_start + 20 at game.c:116:5, address = 0x00000001000010c0
(lldb) run
Process 41929 launched: '.../WEEK013dbg/viewer' (arm64)
Process 41929 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000010c0 viewer`game_start(game=0x000000016fdfe550, path="out/box.glb") at game.c:116:5
   113 	
   114 	void game_start(Game *game, const char *path)
   115 	{
-> 116 	    game_open_window();
    	    ^
   117 	    game->model = LoadModel(path);
   118 	    game_reset(game);
   119 	}
Target 0: (viewer) stopped.
(lldb) frame variable path
(const char *) path = 0x000000010009cca0 "out/box.glb"
```

The path chosen in `main` has arrived as the parameter `path`. It is the default, at the same address you saw in step 5.

**11. Open the window with `next`.**

```
(lldb) next
```

raylib prints its start-up log (the hidden window opens), and LLDB stops on the next line:

```
Process 41929 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000010c4 viewer`game_start(game=0x000000016fdfe550, path="out/box.glb") at game.c:117:5
   114 	void game_start(Game *game, const char *path)
   115 	{
   116 	    game_open_window();
-> 117 	    game->model = LoadModel(path);
    	    ^
   118 	    game_reset(game);
   119 	}
   120 	
Target 0: (viewer) stopped.
```

**12. Look at the model before it is loaded.**

```
(lldb) p game->model.meshCount
(int) 1
```

One mesh? Nothing has been loaded. `Game game;` in `main` set aside the memory and put nothing in it, so the field holds whatever was left there by earlier code. This is an **uninitialized** variable: one that was made but never given a value. On your Mac the number may be anything. It only happened to be 1 here.

> **Stop and predict:** the script made three boxes. After the next line runs, what will `meshCount` be? And `materialCount`?

**13. Load the model.**

```
(lldb) next
INFO: FILEIO: [out/box.glb] File loaded successfully
INFO: MODEL: [out/box.glb] Model basic data (glb) loaded successfully
INFO: VAO: [ID 2] Mesh uploaded successfully to VRAM (GPU)
INFO: VAO: [ID 3] Mesh uploaded successfully to VRAM (GPU)
INFO: VAO: [ID 4] Mesh uploaded successfully to VRAM (GPU)
Process 41929 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000010f0 viewer`game_start(game=0x000000016fdfe550, path="out/box.glb") at game.c:118:16
   115 	{
   116 	    game_open_window();
   117 	    game->model = LoadModel(path);
-> 118 	    game_reset(game);
    	               ^
   119 	}
   120 	
   121 	void game_run(Game *game)
Target 0: (viewer) stopped.
```

One `next`, one line of C, and the whole file was read and sent to the graphics card.

**14. Count what arrived.**

```
(lldb) p game->model.meshCount
(int) 3
(lldb) p game->model.materialCount
(int) 4
```

Three meshes: three boxes. Four materials: raylib's default, then your three.

**15. Look inside one mesh.**

```
(lldb) p game->model.meshes[0].vertexCount
(int) 24
(lldb) p game->model.meshes[0].triangleCount
(int) 12
```

`game->model.meshes` is a pointer to the first `Mesh`, so `meshes[0]` is the first one. 24 vertices and 12 triangles: a box, as the notebook said. 6 faces times 2 triangles is 12. 8 corners times 3 faces each is 24.

**16. Read the first vertex of each mesh.** `vertices` is a pointer to a long row of `float` values: x, y, z of the first vertex, then x, y, z of the second, and so on. The LLDB command `parray 3` prints the first three values a pointer points at:

```
(lldb) parray 3 game->model.meshes[0].vertices
(float *) $0 = 0x0000007b8f4ee6c0 {
  [0] = -0.5
  [1] = 0
  [2] = -0.5
}
(lldb) parray 3 game->model.meshes[1].vertices
(float *) $1 = 0x0000007b8f4ee800 {
  [0] = -4
  [1] = -0.25
  [2] = -4
}
(lldb) parray 3 game->model.meshes[2].vertices
(float *) $2 = 0x0000007b8f4ee940 {
  [0] = -0.25
  [1] = 1
  [2] = -0.25
}
```

Now look back at what the Python script printed:

| Mesh | First vertex in C | The script's line |
| ---- | ----------------- | ----------------- |
| 0 | (-0.5, 0, -0.5) | `Crate: low (-0.5, 0.0, -0.5)` |
| 1 | (-4, -0.25, -4) | `Floor: low (-4.0, -0.25, -4.0)` |
| 2 | (-0.25, 1, -0.25) | `Lid: low (-0.25, 1.0, -0.25)` |

They are the same numbers. A corner worked out by `add_box` in Python, inside Blender, is sitting in your C program's memory, exact to the last digit. Y is still Y. Nothing was turned, and nothing was rounded. That is `export_yup=False` and binary fractions doing their jobs.

The order is Crate, Floor, Lid: the order the exporter used, from step 4 of the Python part.

**17. Which material does each mesh wear?**

```
(lldb) p game->model.meshMaterial[0]
(int) 1
(lldb) p game->model.meshMaterial[1]
(int) 2
(lldb) p game->model.meshMaterial[2]
(int) 3
```

Mesh 0 wears material 1, mesh 1 wears material 2, mesh 2 wears material 3. Material 0, the default, is worn by nothing.

**18. Read the colours.** A raylib `Color` is four small numbers from 0 to 255. Plain `p` would show them as letters, because their type is a kind of `char`. `p/u` asks for plain whole numbers:

```
(lldb) p/u game->model.materials[1].maps[0].color
(Color)  (r = 204, g = 102, b = 25, a = 255)
(lldb) p/u game->model.materials[2].maps[0].color
(Color)  (r = 89, g = 94, b = 102, a = 255)
(lldb) p/u game->model.materials[3].maps[0].color
(Color)  (r = 38, g = 114, b = 204, a = 255)
```

Check the first against the `Crate` row of `PARTS`, whose colour is (0.80, 0.40, 0.10). Multiply each by 255:

| | Python | Times 255 | In C |
| --- | --- | --- | --- |
| Red | 0.80 | 204.0 | 204 |
| Green | 0.40 | 102.0 | 102 |
| Blue | 0.10 | 25.5 | 25 |

The orange you chose in a Python tuple is the orange in the C struct. (`maps[0]` is the material's first **map**, the slot that holds its plain colour.)

**19. Reset the player.**

```
(lldb) next
Process 41929 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000010f8 viewer`game_start(game=0x000000016fdfe550, path="out/box.glb") at game.c:119:1
   116 	    game_open_window();
   117 	    game->model = LoadModel(path);
   118 	    game_reset(game);
-> 119 	}
    	^
   120 	
   121 	void game_run(Game *game)
   122 	{
Target 0: (viewer) stopped.
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 3)
```

`player_init` set (0, 1.7, 0), and then `game_reset` changed z to 3: `GAME_BACK`.

Look at the y: `1.70000005`. The eye height 1.7 is **not** a binary fraction, so a `float` cannot hold it exactly, and LLDB shows you the nearest value it can. Compare the vertices in step 16: -0.5, -0.25, -4, 1. Not one stray digit. This is Part 5 of the notebook, seen in memory. (An eye height does not have to line up with anything, so 1.7 does no harm.)

**20. Stop in the drawing code and look at the camera.**

```
(lldb) breakpoint set --name game_draw_world
Breakpoint 2: where = viewer`game_draw_world + 36 at game.c:73:5, address = 0x0000000100001330
(lldb) continue
Process 41929 resuming
Process 41929 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100001330 viewer`game_draw_world(game=0x000000016fdfe550, camera=Camera3D @ 0x000000016fdfe484) at game.c:73:5
   70  	 */
   71  	static void game_draw_world(Game *game, Camera3D camera)
   72  	{
-> 73  	    BeginMode3D(camera);
    	    ^
   74  	    DrawModel(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
   75  	    DrawModelWires(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, BLACK);
   76  	    EndMode3D();
Target 0: (viewer) stopped.
(lldb) frame variable camera
(Camera3D) camera = {
  position = (x = 0, y = 1.70000005, z = 3)
  target = (x = 0, y = 1.70000005, z = 2)
  up = (x = 0, y = 1, z = 0)
  fovy = 70
  projection = 0
}
```

This is the first frame. The camera stands where the player stands, at z = 3. Its target is 1 m further along -Z, at z = 2: straight toward the crate at the origin. And `up` is (0, 1, 0): **Y is up**, in the camera as in the model.

**21. Ask how the program got here.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x0000000100001330 viewer`game_draw_world(game=0x000000016fdfe550, camera=Camera3D @ 0x000000016fdfe484) at game.c:73:5
     frame #1: 0x00000001000012c0 viewer`game_draw(game=0x000000016fdfe550) at game.c:98:5
     frame #2: 0x00000001000011cc viewer`game_frame(game=0x000000016fdfe550) at game.c:111:5
     frame #3: 0x0000000100001190 viewer`game_run(game=0x000000016fdfe550) at game.c:124:9
     frame #4: 0x000000010000104c viewer`main(argc=1, argv=0x000000016fdfeca0) at main.c:23:5
     frame #5: 0x0000000198774f90 dyld`start + 6652
```

The call stack: `main` called `game_run`, which called `game_frame`, which called `game_draw`, which called `game_draw_world`. Every frame carries the same `game` pointer, `0x000000016fdfe550`. One `Game`, made in `main`, passed down by its address.

Now compare this with the Python traceback in the first half of this notebook. It is the same idea, the other way up. LLDB puts the newest call at the top. Python puts it at the bottom.

**22. Stop the viewer and leave.**

```
(lldb) kill
Process 41929 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the viewer at once, and its hidden window with it.

---

## What you saw

- A Python script prints as it goes, and its output follows the order of its `main`.
- A traceback is read from the bottom: the last line is the reason, and the lines above it are the calls that led there.
- `argc` counts the words of the command line. `argv[0]` is the program. `argv[1]` is a null pointer when no word was typed.
- `game_model_path` returns the default string or the very pointer it was given. It copies no text.
- A missing file does not crash the viewer. `LoadModel` returns a model with zero meshes.
- Before `LoadModel`, the `Model` in the game holds leftovers. After it, three meshes and four materials.
- Each box is 24 vertices and 12 triangles.
- The corners that Python printed in Blender are the same numbers in C's memory, with Y still up and not one digit lost.

You built a box in one language and found it, corner for corner, in another. Nothing was hidden.

---

Next: [Week 14](../WEEK014/WEEK014.md).
