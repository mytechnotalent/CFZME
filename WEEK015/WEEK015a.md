# Week 15a: Every Line and Every Step in LLDB

This is the second notebook of [Week 15](WEEK015.md), *Finishing the Rooms: Mouldings, Beams, Crates and a Proof Against Z-Fighting*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will watch the viewer pick its file, count the 194 boxes Blender made, pull one box's corners out of memory and work out which line of Python built it, and read a material's colour as three bytes.

---

## The source code

The code of the week is in four files you write: the Blender script `build_rooms.py` and the viewer's `game.h`, `game.c` and `main.c`. `player.h` and `player.c` are unchanged copies of the engine's player module.

*(The comment blocks and docstrings are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `build_rooms.py`

```python
#!/usr/bin/env python3

from __future__ import annotations

import sys
from pathlib import Path

import bpy

HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402

OUT: Path = HERE / "out"
IMG: Path = HERE / "img"
FLOOR_Y: float = -0.28125
REACH: float = 12.0
LIGHT: float = 0.45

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

FIGURES: tuple[tuple[int, int, tuple[float, float, float], tuple[float, float, float], float], ...] = (
    (1, 1, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (2, 2, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (3, 3, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (4, 4, (-1.5, 2.6, 0.5), (2.2, 0.5, -4.0), 24.0),
    (5, 4, (-9.0, 11.0, 9.0), (0.0, 0.5, 0.0), 30.0),
)


def plain(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def plain_materials() -> dict[str, bpy.types.Material]:
    return {key: plain(key, rgb) for key, rgb in COLORS.items()}


def build_stage(stage: int, mat: dict[str, bpy.types.Material]) -> None:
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
    for r, (cx, cz) in enumerate(bl.ROOMS):
        for side in "NSEW":
            for name, y, proud, key in bl.MOULDINGS:
                bl.moulding(f"R{r}{name}", cx, cz, side, y, proud, mat[key])


def export(path: Path) -> None:
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=False)
    print(f"wrote {path}")


def show_failure(mat: dict[str, bpy.types.Material]) -> None:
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
    hidden = 0
    for name, lo, hi in bl.BOXES:
        if name == "Ceiling" or lo[2] >= 5.5 or hi[0] <= -5.5:
            bpy.data.objects[name].hide_render = True
            hidden += 1
    return hidden


def dim_lights() -> None:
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
    build_stage(stage, mat)
    print(f"figure {number}: stage {stage}, {cut_away()} boxes hidden")
    br.studio((0.0, 0.0, 0.0), FLOOR_Y, REACH)
    dim_lights()
    br.add_camera(eye, target)
    bpy.context.scene.camera.data.lens = lens
    br.render(str(IMG / f"WEEK015-FIG{number:02d}.png"))


def main() -> None:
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
```

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

#define GAME_MODEL "out/rooms.glb"

typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model model;    // The model file being walked round.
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
    InitWindow(1600, 900, "C From Zero - Week 15: The Finished Rooms");
    SetTargetFPS(60);
    DisableCursor();
}

static void game_reset(Game *game)
{
    player_init(&game->player);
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

static void game_hud(Game *game)
{
    Vector3 p = game->player.position;
    DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);
    DrawText(TextFormat("x %.2f   z %.2f", p.x, p.z), 20, 44, 18, GRAY);
}

static void game_draw(Game *game)
{
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(game, camera);
    game_hud(game);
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

### `build_rooms.py`

- `#!/usr/bin/env python3` says which program runs this file.
- `from __future__ import annotations` lets the type hints use newer forms on any Python 3.
- `import sys` brings in Python's own settings, such as its search path.
- `from pathlib import Path` brings in `Path`, a tidy way to build file paths.
- `import bpy` brings in Blender as a Python module.
- `HERE: Path = Path(__file__).resolve().parent` finds the folder this script is in: `WEEK015`.
- `sys.path.insert(0, str(HERE.parent / "engine"))` adds the `engine` folder to the front of the places Python looks for modules.
- `import book_render as br` loads the figure studio and calls it `br`.
- `import build_level as bl` loads the level builder and calls it `bl`. Importing it defines its functions and builds nothing.
- `OUT: Path = HERE / "out"` is the folder for models.
- `IMG: Path = HERE / "img"` is the folder for figures.
- `FLOOR_Y: float = -0.28125` is the height of the studio backdrop, just under the level's floor slab.
- `REACH: float = 12.0` tells the studio how big the thing it lights is.
- `LIGHT: float = 0.45` is the fraction of the studio's light to keep.
- `COLORS: dict[...] = {` starts a dictionary of flat colours.
- `"floor": (0.30, 0.31, 0.33),` and the seven lines after it give red, green and blue for each of the eight keys the engine's functions look up: `floor`, `wall`, `wainscot`, `trim`, `ceiling`, `lamp`, `crate` and `stone`.
- `}` ends the dictionary.
- `FIGURES: tuple[...] = (` starts a table with one row for each figure.
- `(1, 1, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),` is Figure 1: build stage 1, the camera's place, the point it looks at, and an 18 mm lens.
- The next two rows are Figures 2 and 3: the same camera, at stages 2 and 3.
- `(4, 4, (-1.5, 2.6, 0.5), (2.2, 0.5, -4.0), 24.0),` is Figure 4: stage 4, close to a crate stack and the pedestal.
- `(5, 4, (-9.0, 11.0, 9.0), (0.0, 0.5, 0.0), 30.0),` is Figure 5: stage 4, from 11 m up.
- `)` ends the table.
- `def plain(name, rgb) -> bpy.types.Material:` starts a function that makes one flat-coloured material.
- `mat = bpy.data.materials.new(name)` creates the material.
- `mat.use_nodes = True` gives it Blender's standard shading nodes.
- `bsdf = mat.node_tree.nodes["Principled BSDF"]` takes hold of the node that describes the surface.
- `bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)` sets its colour, fully solid.
- `bsdf.inputs["Roughness"].default_value = 0.6` makes it dull, not shiny.
- `return mat` hands the material back.
- `def plain_materials() -> dict[...]:` starts a function that makes all eight.
- `return {key: plain(key, rgb) for key, rgb in COLORS.items()}` builds a dictionary with the same keys as `COLORS`, each holding a plain material.
- `def build_stage(stage, mat) -> None:` starts a function that builds the level up to one stage.
- `bl.clear_scene()` deletes everything and empties the lists `BOXES` and `SOLIDS`.
- `bl.build_shell(mat)` lays the one floor and the one ceiling.
- `bl.build_walls(mat)` raises the seven walls.
- `for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):` walks the four doorways.
- `bl.casing(i, cx, cz, along_x, mat["trim"])` frames each one.
- `if stage == 2:` is true only for Figure 2.
- `mouldings_only(mat)` adds the mouldings and nothing else.
- `if stage >= 3:` is true for stages 3 and 4.
- `for r, (cx, cz) in enumerate(bl.ROOMS):` walks the four rooms.
- `bl.room_finish(r, cx, cz, mat)` gives each its mouldings, pilasters, beams and lamp.
- `if stage >= 4:` is true for stage 4.
- `bl.build_furniture(mat)` adds the crate stacks, the pedestals and the exit pillar's solid.
- `def mouldings_only(mat) -> None:` starts the helper for Figure 2.
- `for r, (cx, cz) in enumerate(bl.ROOMS):` walks the four rooms.
- `for side in "NSEW":` walks the four sides of a room.
- `for name, y, proud, key in bl.MOULDINGS:` walks the four rows of the moulding table.
- `bl.moulding(f"R{r}{name}", cx, cz, side, y, proud, mat[key])` runs one moulding along one side.
- `def export(path) -> None:` starts this week's own export function.
- `bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=False)` writes the scene to one binary file with Y kept as up.
- `print(f"wrote {path}")` says where it went.
- `def show_failure(mat) -> None:` starts the function that fails on purpose.
- `bl.clear_scene()` starts from nothing.
- `bl.slab("Floor", ...)` adds a small floor, with its top at y = 0.
- `bl.slab("CrateA", (0.0, 1.0), (0.0, 1.0), (0.0, 1.0), mat["crate"])` adds a 1 m crate.
- `bl.slab("CrateB", (0.5, 1.5), (0.0, 1.0), (0.0, 1.0), mat["stone"])` adds a second one, pushed half a meter into the first.
- `try:` starts a block whose errors will be caught.
- `bl.check_coplanar()` runs the check, which raises `SystemExit`.
- `except SystemExit as stop:` catches that error and names it `stop`.
- `print(f"caught on purpose: {stop}")` prints its message.
- `export(OUT / "zfight.glb")` saves the bad pair.
- `def cut_away() -> int:` starts the function that opens the room for the camera.
- `hidden = 0` starts a count.
- `for name, lo, hi in bl.BOXES:` walks every box built.
- `if name == "Ceiling" or lo[2] >= 5.5 or hi[0] <= -5.5:` picks the ceiling, and anything lying wholly along room A's +Z wall or its -X wall.
- `bpy.data.objects[name].hide_render = True` leaves that object out of the render.
- `hidden += 1` counts it.
- `return hidden` hands back the count.
- `def dim_lights() -> None:` starts the function that turns the studio down.
- `for light in bpy.data.lights:` walks every light.
- `light.energy *= LIGHT` multiplies its power by 0.45.
- `def figure(number, stage, eye, target, lens, mat) -> None:` starts the function that makes one picture.
- `build_stage(stage, mat)` builds the level to that stage.
- `print(f"figure {number}: stage {stage}, {cut_away()} boxes hidden")` opens the room and reports the count.
- `br.studio((0.0, 0.0, 0.0), FLOOR_Y, REACH)` adds the backdrop and three lights.
- `dim_lights()` turns them down.
- `br.add_camera(eye, target)` places and aims the camera, with Y as up.
- `bpy.context.scene.camera.data.lens = lens` sets its lens.
- `br.render(str(IMG / f"WEEK015-FIG{number:02d}.png"))` renders the picture to a file.
- `def main() -> None:` starts the function that does the five jobs.
- `OUT.mkdir(parents=True, exist_ok=True)` makes the `out` folder if it is not there.
- `IMG.mkdir(parents=True, exist_ok=True)` does the same for `img`.
- `mat = plain_materials()` makes the eight materials.
- `show_failure(mat)` runs the failing case.
- `build_stage(4, mat)` builds the finished rooms.
- `bl.check_coplanar()` proves them free of z-fighting, or stops the script.
- `bl.print_solids()` prints the collision table as C.
- `export(OUT / "rooms.glb")` writes the model.
- `for number, stage, eye, target, lens in FIGURES:` walks the figure table.
- `figure(number, stage, eye, target, lens, mat)` renders each figure.
- `if __name__ == "__main__":` is true when the file is run as a script.
- `main()` starts it all.

### `game.h`

- `#ifndef GAME_H` asks whether this header has been read already.
- `#define GAME_H` marks it as read.
- `#include <raylib.h>` brings in raylib's types and functions.
- `#include "player.h"` brings in the `Player` struct and its functions.
- `#define GAME_MODEL "out/rooms.glb"` names the file to load when none is given.
- `typedef struct Game {` starts the struct that holds the whole program's state.
- `Player player;` is where the player stands and the way they face.
- `Model model;` is the loaded model file.
- `} Game;` ends the struct and names the type `Game`.
- `const char *game_model_path(int argc, char *argv[]);` declares the function that picks the file.
- `void game_start(Game *game, const char *path);` declares the function that opens the window and loads the model.
- `void game_run(Game *game);` declares the function that runs the loop.
- `void game_stop(Game *game);` declares the function that cleans up.
- `#endif` ends the header guard.

### `game.c`

- `#include "game.h"` brings in everything above.
- `const char *game_model_path(int argc, char *argv[])` starts the function that picks the file.
- `if (argc > 1) return argv[1];` returns the first word after the program's name, if there is one.
- `return GAME_MODEL;` otherwise returns the default.
- `static void game_open_window(void)` starts a function only this file can call.
- `SetConfigFlags(FLAG_MSAA_4X_HINT);` asks for smoothed edges.
- `InitWindow(1600, 900, "C From Zero - Week 15: The Finished Rooms");` opens the window.
- `SetTargetFPS(60);` holds the loop to sixty frames a second.
- `DisableCursor();` hides the mouse arrow and keeps the mouse in the window.
- `static void game_reset(Game *game)` starts the function that puts things back to the start.
- `player_init(&game->player);` puts the player at (0, 1.7, 0), facing -Z.
- `static void game_move(Game *game, float dt)` starts the function that moves the player.
- `player_turn(&game->player, dt);` aims with the mouse or the arrow keys.
- `player_walk(&game->player, dt);` walks with W, A, S and D.
- `static void game_update(Game *game, float dt)` starts the function that advances one frame.
- `game_move(game, dt);` is all there is to advance this week.
- `static void game_draw_world(Game *game, Camera3D camera)` starts the function that draws the 3D scene.
- `BeginMode3D(camera);` switches to 3D drawing through the camera.
- `DrawModel(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);` draws every mesh as filled triangles, at the origin, at full size, in its own colours.
- `DrawModelWires(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, BLACK);` draws the edges of the same triangles as black lines.
- `EndMode3D();` goes back to flat drawing.
- `static void game_hud(Game *game)` starts the function that draws the text.
- `Vector3 p = game->player.position;` copies the player's place into a short name.
- `DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);` draws the reminder of the keys.
- `DrawText(TextFormat("x %.2f   z %.2f", p.x, p.z), 20, 44, 18, GRAY);` draws where the player stands, to two decimals.
- `static void game_draw(Game *game)` starts the function that draws one frame.
- `Camera3D camera = player_camera(&game->player);` builds the camera from the player.
- `BeginDrawing();` starts the frame.
- `ClearBackground((Color){ 8, 10, 14, 255 });` wipes the picture, and the depth buffer, for a fresh frame.
- `game_draw_world(game, camera);` draws the 3D scene.
- `game_hud(game);` draws the text on top.
- `EndDrawing();` shows the frame.
- `static void game_frame(Game *game)` starts the function that runs one frame.
- `game_update(game, GetFrameTime());` advances by the time the last frame took.
- `game_draw(game);` draws.
- `void game_start(Game *game, const char *path)` starts the public start function.
- `game_open_window();` opens the window first, because loading needs the graphics card.
- `game->model = LoadModel(path);` loads the `.glb` file.
- `game_reset(game);` puts the player at the start.
- `void game_run(Game *game)` starts the public loop function.
- `while (!WindowShouldClose()) {` repeats until Esc or the close button.
- `game_frame(game);` runs one frame.
- `}` ends the loop.
- `void game_stop(Game *game)` starts the public clean-up function.
- `UnloadModel(game->model);` frees the model.
- `CloseWindow();` closes the window.

### `main.c`

- `#include "game.h"` brings in the game.
- `int main(int argc, char *argv[])` starts the program, taking the command line.
- `Game game;` makes the one game.
- `game_start(&game, game_model_path(argc, argv));` picks the file, then starts the game with it.
- `game_run(&game);` runs until the window closes.
- `game_stop(&game);` cleans up.
- `return 0;` says the program ended well.

---

## How to open the program in LLDB

The viewer opens a window and takes hold of the mouse. That is awkward under a debugger: when the program stops at a breakpoint, the window freezes with your mouse inside it. So debug a **copy** that keeps its window hidden.

Make the copy beside `WEEK015`, so that `../lib` still points at raylib. From the `WEEK015` folder, after running `build_rooms.py`:

```
mkdir ../WEEK015dbg
cp *.c *.h ../WEEK015dbg/
cp -r out ../WEEK015dbg/
cd ../WEEK015dbg
```

In the copy's `game.c`, change two lines of `game_open_window`:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 15: The Finished Rooms");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The program still runs every frame; you just do not see it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c player.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o viewer
lldb ./viewer
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out, and the start of the program's folder path is cut to `...`. Delete the `WEEK015dbg` folder when you are done.

---

## Every step

**1. Stop on the first line of `main` that does anything.**

```
(lldb) breakpoint set --file main.c --line 22
Breakpoint 1: where = viewer`main + 32 at main.c:22:39, address = 0x0000000100001028
(lldb) run out/rooms.glb
Process 55859 launched: '.../WEEK015dbg/viewer' (arm64)
Process 55859 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001028 viewer`main(argc=2, argv=0x000000016fdfec90) at main.c:22:39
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

Whatever you type after `run` becomes the program's command line. The little `^` under line 22 points at `game_model_path`: the inner call, which runs first.

**2. Read the command line.**

```
(lldb) frame variable argc
(int) argc = 2
(lldb) p argv[1]
(char *) 0x000000016fdfef78 "out/rooms.glb"
```

Two words: the program itself, and the file name you gave to `run`.

> **Stop and predict:** `argc` is 2. Which of the two `return` lines in `game_model_path` will run?

**3. Step into `game_model_path`.** `step` goes **into** a function call; `next` would step over it.

```
(lldb) step
Process 55859 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100001070 viewer`game_model_path(argc=2, argv=0x000000016fdfec90) at game.c:15:9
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
(int) argc = 2
(char **) argv = 0x000000016fdfec90
```

You are now inside `game.c`. `argv` has the same address it had in `main`: the same array was handed in, not a copy of it.

**4. Let the function finish and read what it returned.**

```
(lldb) finish
Process 55859 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (const char *) $0 = 0x000000016fdfef78 "out/rooms.glb"

       frame #0: 0x0000000100001034 viewer`main(argc=2, argv=0x000000016fdfec90) at main.c:22:23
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
Process 55859 exited with status = 9 (0x00000009) killed
```

`Return value:` shows the string, and its address, `0x000000016fdfef78`, is the address of `argv[1]` from step 2. The function returned the very same string. Back in `main`, the `^` has moved left to `game_start`: the inner call is done and the outer one is next. `kill` ends this run.

**5. Now run with no file name.** Set a breakpoint on the function by name, and type `run` with nothing after it:

```
(lldb) breakpoint set --name game_model_path
Breakpoint 1: where = viewer`game_model_path + 12 at game.c:15:9, address = 0x0000000100001070
(lldb) run
Process 55867 launched: '.../WEEK015dbg/viewer' (arm64)
Process 55867 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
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
(lldb) frame variable argc
(int) argc = 1
```

One word this time: only the program.

**6. Step over the `if`.**

```
(lldb) next
Process 55867 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100001090 viewer`game_model_path(argc=1, argv=0x000000016fdfeca0) at game.c:16:5
   13  	const char *game_model_path(int argc, char *argv[])
   14  	{
   15  	    if (argc > 1) return argv[1];
-> 16  	    return GAME_MODEL;
    	    ^
   17  	}
   18  	
   19  	/**
Target 0: (viewer) stopped.
```

`1 > 1` is false, so the `return argv[1]` did not run, and the arrow fell through to line 16.

**7. Finish, and compare the address.**

```
(lldb) finish
Process 55867 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (const char *) $0 = 0x000000010009cd20 "out/rooms.glb"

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
Process 55867 exited with status = 9 (0x00000009) killed
```

The same text, `"out/rooms.glb"`, but look at the address: `0x000000010009cd20`. In step 4 it was `0x000000016fdfef78`. That one was a word of the command line. This one begins `0x00000001000...`, like the addresses of your functions: it is the text of `GAME_MODEL`, stored inside the program itself. Two different strings in two different places, that happen to say the same thing.

**8. Stop at the first frame.** Start again, with a breakpoint in the loop:

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = viewer`game_frame + 16 at game.c:112:17, address = 0x00000001000011a4
(lldb) run out/rooms.glb
Process 56411 launched: '.../WEEK015dbg/viewer' (arm64)
```

raylib prints its loading log, and then:

```
Process 56411 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000011a4 viewer`game_frame(game=0x000000016fdfe540) at game.c:112:17
   109 	 */
   110 	static void game_frame(Game *game)
   111 	{
-> 112 	    game_update(game, GetFrameTime());
    	                ^
   113 	    game_draw(game);
   114 	}
   115 	
Target 0: (viewer) stopped.
```

The model is loaded and the player is at the start. No frame has been drawn yet.

**9. Ask how the program got here.** `bt` is short for backtrace:

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x00000001000011a4 viewer`game_frame(game=0x000000016fdfe540) at game.c:112:17
     frame #1: 0x0000000100001184 viewer`game_run(game=0x000000016fdfe540) at game.c:126:9
     frame #2: 0x000000010000104c viewer`main(argc=2, argv=0x000000016fdfec90) at main.c:23:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom. macOS started `main`. `main`, at line 23, called `game_run`. `game_run`, at line 126, called `game_frame`. `game_start` is not in the list: it ran and returned already. Every frame has the same `game=0x000000016fdfe540`: one `Game`, passed down by pointer.

> **Stop and predict:** `check_coplanar` printed `194 boxes`. What will `meshCount` be? And `COLORS` has 8 keys. What will `materialCount` be?

**10. Count what Blender made.**

```
(lldb) p game->model.meshCount
(int) 194
(lldb) p game->model.materialCount
(int) 9
```

194 meshes: one for each box, exactly the number the proof counted. And 9 materials, not 8: raylib puts one plain white material of its own at position 0, and yours follow at 1 to 8.

**11. Where is the player?**

```
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
```

The middle of room A, with the eye 1.7 m up. (The `1.70000005` is the nearest `float` to 1.7.)

**12. How big is one box, in triangles?**

```
(lldb) p game->model.meshes[0].vertexCount
(int) 24
(lldb) p game->model.meshes[0].triangleCount
(int) 12
```

A box has 6 faces. Each face is 2 triangles: 12. Each face has 4 corners of its own: 24. A box has only 8 corner points, but each is stored three times, once for each of the three faces that meet there, because each face needs its own facing direction at that corner.

**13. Pull one box's corners out of memory.** A mesh keeps its corners as a long row of floats: x, y, z, x, y, z. A `Vector3` is three floats, so the same memory can be read as a row of 24 `Vector3` values. The `(Vector3 *)` is a **cast**: it tells LLDB to treat the pointer as pointing to `Vector3`s. `parray 24` prints 24 of them:

```
(lldb) parray 24 (Vector3 *)game->model.meshes[0].vertices
(Vector3 *) $0 = 0x000000778ad957c0 {
  [0] = (x = 5.875, y = 2.875, z = -1.125)
  [1] = (x = 5.875, y = 2.875, z = -1.125)
  [2] = (x = 5.875, y = 2.875, z = -1.125)
  [3] = (x = 5.875, y = 2.875, z = 1.125)
  [4] = (x = 5.875, y = 2.875, z = 1.125)
  [5] = (x = 5.875, y = 2.875, z = 1.125)
  [6] = (x = 5.875, y = 3.25, z = -1.125)
  [7] = (x = 5.875, y = 3.25, z = -1.125)
  [8] = (x = 5.875, y = 3.25, z = -1.125)
  [9] = (x = 5.875, y = 3.25, z = 1.125)
  [10] = (x = 5.875, y = 3.25, z = 1.125)
  [11] = (x = 5.875, y = 3.25, z = 1.125)
  [12] = (x = 6.625, y = 2.875, z = -1.125)
  [13] = (x = 6.625, y = 2.875, z = -1.125)
  [14] = (x = 6.625, y = 2.875, z = -1.125)
  [15] = (x = 6.625, y = 2.875, z = 1.125)
  [16] = (x = 6.625, y = 2.875, z = 1.125)
  [17] = (x = 6.625, y = 2.875, z = 1.125)
  [18] = (x = 6.625, y = 3.25, z = -1.125)
  [19] = (x = 6.625, y = 3.25, z = -1.125)
  [20] = (x = 6.625, y = 3.25, z = -1.125)
  [21] = (x = 6.625, y = 3.25, z = 1.125)
  [22] = (x = 6.625, y = 3.25, z = 1.125)
  [23] = (x = 6.625, y = 3.25, z = 1.125)
}
```

There are the threes: each corner appears three times in a row. Now be a detective. Only two values appear on each axis, and they are the box's low and high corners:

| Axis | Low | High |
| ---- | --- | ---- |
| X | 5.875 | 6.625 |
| Y | 2.875 | 3.25 |
| Z | -1.125 | 1.125 |

Which box is that? It is centered on x = 6.25, z = 0: the doorway between rooms A and D. It is 0.75 m through, from 5.875 to 6.625: the wall's 0.5 m plus 0.125 proud on each face. It spans z from -1.125 to 1.125, between the posts. And it runs from y = 2.875 to 3.25. It is the **header** of doorway 0's casing, `Case0Head`, from Week 14. Every number is a binary fraction, and every one arrived in C exactly as Python wrote it.

**14. Find a box from this week.** Mesh 100:

```
(lldb) parray 24 (Vector3 *)game->model.meshes[100].vertices
(Vector3 *) $1 = 0x000000778af3d540 {
  [0] = (x = -0.5, y = 3.875, z = -13)
  [1] = (x = -0.5, y = 3.875, z = -13)
  [2] = (x = -0.5, y = 3.875, z = -13)
  [3] = (x = -0.5, y = 3.875, z = -12)
  [4] = (x = -0.5, y = 3.875, z = -12)
  [5] = (x = -0.5, y = 3.875, z = -12)
  [6] = (x = -0.5, y = 4, z = -13)
  [7] = (x = -0.5, y = 4, z = -13)
  [8] = (x = -0.5, y = 4, z = -13)
  [9] = (x = -0.5, y = 4, z = -12)
  [10] = (x = -0.5, y = 4, z = -12)
  [11] = (x = -0.5, y = 4, z = -12)
  [12] = (x = 0.5, y = 3.875, z = -13)
  [13] = (x = 0.5, y = 3.875, z = -13)
  [14] = (x = 0.5, y = 3.875, z = -13)
  [15] = (x = 0.5, y = 3.875, z = -12)
  [16] = (x = 0.5, y = 3.875, z = -12)
  [17] = (x = 0.5, y = 3.875, z = -12)
  [18] = (x = 0.5, y = 4, z = -13)
  [19] = (x = 0.5, y = 4, z = -13)
  [20] = (x = 0.5, y = 4, z = -13)
  [21] = (x = 0.5, y = 4, z = -12)
  [22] = (x = 0.5, y = 4, z = -12)
  [23] = (x = 0.5, y = 4, z = -12)
}
```

> **Stop and predict:** x from -0.5 to 0.5, z from -13 to -12, y from 3.875 to 4. Which line of `room_finish` made this box, and for which room?

A 1 m square, centered on (0, -12.5), hanging from 3.875 to the ceiling. That is the last line of `room_finish`, the lamp panel, for room B: `R1Lamp`. Its top is at y = 4, the plane it shares with its rim, under the cover of the ceiling.

**15. Which material does each of those two boxes wear?** A model keeps a small array, `meshMaterial`, with one number for each mesh: the position of its material.

```
(lldb) p game->model.meshMaterial[0]
(int) 1
(lldb) p game->model.meshMaterial[100]
(int) 7
```

The casing header wears material 1. The lamp wears material 7.

**16. Read those two colours.** A raylib `Color` is four bytes: red, green, blue and alpha, each from 0 to 255. `p/u` prints them as plain numbers:

```
(lldb) p/u game->model.materials[1].maps[0].color
(Color)  (r = 30, g = 33, b = 38, a = 255)
(lldb) p/u game->model.materials[7].maps[0].color
(Color)  (r = 255, g = 244, b = 209, a = 255)
```

Go back to `COLORS` in `build_rooms.py`. `"trim"` is (0.12, 0.13, 0.15). Multiply by 255: 30.6, 33.15, 38.25. Cut off the fractions: **30, 33, 38**. `"lamp"` is (1.00, 0.96, 0.82): 255, 244.8, 209.1, which gives **255, 244, 209**. The colours you typed in Python are sitting in the C program's memory. `maps[0]` is the material's first map, its base colour.

**17. Move the player by hand.** `expr` runs a line of C in the stopped program:

```
(lldb) expr game->player.position.z = -4.0f
(float) $2 = -4
(lldb) expr game->player.yaw = 1.5f
(float) $3 = 1.5
```

The player is now 4 m forward, turned 1.5 radians to the right. Where is "forward" now? LLDB can call your functions:

```
(lldb) p player_forward(&game->player)
(Vector3)  (x = 0.997494995, y = 0, z = -0.070737198)
```

Almost exactly +X: the player is looking at room A's east wall, the one with the doorway to room D.

**18. Let half a second of frames go by.** Tell breakpoint 1 to ignore its next 30 hits:

```
(lldb) breakpoint modify --ignore-count 30 1
(lldb) continue
Process 56411 resuming
Process 56411 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000011a4 viewer`game_frame(game=0x000000016fdfe540) at game.c:112:17
   109 	 */
   110 	static void game_frame(Game *game)
   111 	{
-> 112 	    game_update(game, GetFrameTime());
    	                ^
   113 	    game_draw(game);
   114 	}
   115 	
Target 0: (viewer) stopped.
```

**19. Did anything move?**

```
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = -4)
(lldb) p (float)GetFrameTime()
(float) 0.0182025004
```

No. Thirty frames ran, `player_walk` was called thirty times, and the player is exactly where you put them, because no key was held down. A game loop that is given no input changes nothing. The last frame took 0.018 s, close to the 1/60 s (0.0167 s) that `SetTargetFPS(60)` asked for. The `(float)` cast is needed because LLDB has no debug information for raylib's own functions and must be told what `GetFrameTime` returns.

**20. End the run.**

```
(lldb) kill
Process 56411 exited with status = 9 (0x00000009) killed
```

**21. One last look: the bad crates.** Run the same copy on the failing file, with the same breakpoint:

```
(lldb) run out/zfight.glb
```

It stops at `game_frame`, line 112, just as in step 8. Then:

```
(lldb) p game->model.meshCount
(int) 3
```

Type `kill` to end the run.

Three meshes: the floor and two crates. The viewer has no idea two of them are fighting. It will draw whatever it is given. The only thing that knows is `check_coplanar`, back in Python, before the file is ever written. That is why the check lives in the build and not in the game.

---

Next: [Week 16](../WEEK016/WEEK016.md).
