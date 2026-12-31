# Week 14a: Every Line and Every Step in LLDB

This is the second notebook of [Week 14](WEEK014.md), *Four Rooms: Floor, Ceiling, Walls and Doorways*. First the **source code**, then **every line in words**, then you **step the Python** one line at a time in Blender's own console, and then you open the C viewer in **LLDB** and find the shell's numbers inside the running program.

---

## The source code

The comment blocks (the file headers, the Doxygen comments, the Python docstrings and the `#:` notes) are left out here to keep the listings short. The full files are in the [Week 14 notebook](WEEK014.md) and in the `WEEK014` folder. `player.h` and `player.c` are unchanged copies of the engine's player module and are not repeated.

### `build_shell.py`

```python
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
GREYS: dict[str, float] = {"floor": 0.25, "ceiling": 0.4, "wall": 0.6, "trim": 0.1}
MIDDLE: tuple[float, float, float] = (bl.PITCH / 2.0, 0.0, -bl.PITCH / 2.0)
DOORWAY: tuple[float, float, float] = (bl.PITCH / 2.0, 1.5, 0.0)


def plain(name: str, grey: float) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (grey, grey, grey, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat


def plain_materials() -> dict[str, bpy.types.Material]:
    return {key: plain(key, grey) for key, grey in GREYS.items()}


def lift_ceiling() -> None:
    bpy.data.objects.remove(bpy.data.objects["Ceiling"], do_unlink=True)


def studio(
    eye: tuple[float, float, float],
    target: tuple[float, float, float],
    lens: float,
    power: float,
) -> None:
    br.studio(target, -0.5, 14.0)
    br.add_camera(eye, target)
    bpy.context.scene.camera.data.lens = lens
    for light in bpy.data.lights:
        light.energy *= power


def shot(number: int) -> None:
    br.render(str(IMG / f"WEEK014-FIG{number:02d}.png"))


def stage_floor() -> None:
    bl.clear_scene()
    bl.build_shell(plain_materials())
    lift_ceiling()
    studio((12.0, 34.0, 14.0), MIDDLE, 28.0, 0.4)
    shot(1)


def one_room(mat: dict[str, bpy.types.Material]) -> None:
    h, t = bl.HALF, bl.WALL_T
    bl.slab("Floor", (-h - t, h + t), (-0.25, 0.0), (-h - t, h + t), mat["floor"])
    bl.wall("Near", (h, h + t), (-h - t, h + t), True, mat)
    bl.wall("Far", (-h - t, -h), (-h - t, h + t), True, mat)
    bl.wall("Left", (-h - t, -h), (-h, h), False, mat)
    bl.wall("Right", (h, h + t), (-h, h), False, mat, (0.0,))


def stage_room() -> None:
    bl.clear_scene()
    one_room(plain_materials())
    studio((-9.0, 18.0, 15.0), (0.0, 1.0, 0.0), 35.0, 0.4)
    shot(2)


def stage_walls() -> None:
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    lift_ceiling()
    studio((12.0, 34.0, 14.0), MIDDLE, 28.0, 0.4)
    shot(3)


def stage_doorway() -> None:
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
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])


def report() -> None:
    far, near = -bl.PITCH - bl.HALF, bl.HALF
    print("spans InnerV:", bl.spans(far, near, (0.0, -bl.PITCH), bl.DOOR_W / 2.0))
    for name, (cx, cz) in zip("ABCD", bl.ROOMS):
        print("room", name, {side: bl.side_doors(cx, cz, side) for side in "NSEW"})
    print("boxes:", len(bl.BOXES), "solids:", len(bl.SOLIDS))
    bl.print_solids()


def export_glb(path: Path) -> None:
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=False)
    print(f"wrote {path}")


def main() -> None:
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
```

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

#define GAME_MODEL "out/shell.glb"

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
    InitWindow(1600, 900, "C From Zero - Week 14: The Level Shell");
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

### The engine functions this week calls (`engine/build_level.py`)

**The constants**

- **`CELL: float = 12.0`** One room is 12 m across inside its walls.
- **`HALF: float = CELL / 2.0`** 6 m: from a room's center to a wall face.
- **`WALL_T: float = 0.5`** Walls are half a meter thick.
- **`WALL_H: float = 4.0`** Walls are 4 m high.
- **`PITCH: float = CELL + WALL_T`** 12.5 m: from one room's center to the next.
- **`DOOR_W: float = 2.5`** The rough opening is 2.5 m wide.
- **`DOOR_H: float = 3.0`** And 3 m high.
- **`CASE_W: float = 0.375`** A casing post is 0.375 m wide.
- **`CASE_LAP: float = 0.125`** The casing covers 0.125 m of the opening's edge.
- **`CASE_PROUD: float = 0.125`** The casing stands 0.125 m out from each wall face.
- **`DOORWAYS = (...)`** Four rows: each doorway's x, z, and whether its wall runs along X.
- **`ROOMS = (...)`** Four rows: the x, z of the centers of rooms A, B, C, D.
- **`BOXES = []`** A list that gets every box built: name, low corner, high corner.
- **`SOLIDS = []`** A list that gets every rectangle the player cannot enter.

**`slab`**

- **`center = ((x[0] + x[1]) / 2.0, (y[0] + y[1]) / 2.0, (z[0] + z[1]) / 2.0)`** The middle of the low and high edge, on each axis.
- **`add_box(name, center, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), material)`** The size is high minus low on each axis; build the box.

**`solid`**

- **`SOLIDS.append((name, x[0], z[0], x[1], z[1]))`** Write down one rectangle: name, min x, min z, max x, max z.

**`spans`**

- **`edges = [a, b]`** Start a list with the two ends of the line.
- **`for g in gaps:`** For each gap's center.
- **`edges += [g - half, g + half]`** Add where that gap starts and stops.
- **`edges.sort()`** Put all the numbers in order.
- **`return [(edges[i], edges[i + 1]) for i in range(0, len(edges) - 1, 2)]`** Pair them up two by two: each pair is a solid span.

**`build_shell`**

- **`x = (-HALF - WALL_T, PITCH + HALF + WALL_T)`** The slab's X edges: -6.5 and 19.
- **`z = (-PITCH - HALF - WALL_T, HALF + WALL_T)`** Its Z edges: -19 and 6.5.
- **`slab("Floor", x, (-0.25, 0.0), z, mat["floor"])`** The floor, with its top at y = 0.
- **`slab("Ceiling", x, (WALL_H, WALL_H + 0.25), z, mat["ceiling"])`** The ceiling, with its underside at y = 4.

**`wall`**

- **`clear = DOOR_W / 2.0 - CASE_LAP`** 1.125: half the clear opening, for collision.
- **`pieces = [(s, (0.0, WALL_H)) for s in spans(run[0], run[1], doors, DOOR_W / 2.0)]`** The tall pieces: each solid span, from the floor to the top.
- **`pieces += [((d - DOOR_W / 2.0, d + DOOR_W / 2.0), (DOOR_H, WALL_H)) for d in doors]`** The lintels: over each doorway, from 3 m to 4 m.
- **`for i, (s, y) in enumerate(pieces):`** For each piece, with a counter.
- **`x, z = (s, fixed) if along_x else (fixed, s)`** The span is the x pair for a wall along X, the z pair for a wall along Z.
- **`slab(f"{name}{i}", x, y, z, mat["wall"])`** Build the piece, named with its number.
- **`for s in spans(run[0], run[1], doors, clear):`** The spans again, with the narrower gap.
- **`x, z = (s, fixed) if along_x else (fixed, s)`** The same swap.
- **`solid(name, x, z)`** Write the rectangle down for collision.

**`build_walls`**

- **`lo, hi = -HALF, PITCH + HALF`** -6 and 18.5: the limits of the rooms along X.
- **`far, near = -PITCH - HALF, HALF`** -18.5 and 6: the limits along Z.
- **`wall("OuterNear", (near, near + WALL_T), (lo - WALL_T, hi + WALL_T), True, mat)`** The near outer wall, the full width.
- **`wall("OuterFar", (far - WALL_T, far), (lo - WALL_T, hi + WALL_T), True, mat)`** The far outer wall, the full width.
- **`wall("OuterLeft", (lo - WALL_T, lo), (far, near), False, mat)`** The left outer wall, between those two.
- **`wall("OuterRight", (hi, hi + WALL_T), (far, near), False, mat)`** The right outer wall, between those two.
- **`wall("InnerV", (HALF, HALF + WALL_T), (far, near), False, mat, (0.0, -PITCH))`** The inner wall along Z, with doorways 0 and 1.
- **`wall("InnerHL", (-HALF - WALL_T, -HALF), (lo, HALF), True, mat, (0.0,))`** The left half of the inner wall along X, with doorway 2.
- **`wall("InnerHR", (-HALF - WALL_T, -HALF), (HALF + WALL_T, hi), True, mat, (PITCH,))`** The right half, with doorway 3.

**`casing`**

- **`inner = DOOR_W / 2.0 - CASE_LAP`** 1.125: center to a post's inside face.
- **`outer = inner + CASE_W`** 1.5: center to a post's outside face.
- **`deep = WALL_T / 2.0 + CASE_PROUD`** 0.375: wall middle to the casing's front.
- **`top = DOOR_H - CASE_LAP + CASE_W`** 3.25: the top of the frame.
- **`parts = (...)`** Four rows: `PostL`, `PostR`, `Head`, `Sill`, each with a pair along the wall and a pair of heights.
- **`for name, u, y in parts:`** For each part.
- **`x = (cx + u[0], cx + u[1]) if along_x else (cx - deep, cx + deep)`** Its x pair: along the wall, or across it.
- **`z = (cz - deep, cz + deep) if along_x else (cz + u[0], cz + u[1])`** Its z pair: the other of the two.
- **`slab(f"Case{i}{name}", x, y, z, material)`** Build the part.

**`side_doors`**

- **`step = HALF + WALL_T / 2.0`** 6.25: from a room's center to the middle of a wall.
- **`want = {...}[side]`** The doorway that would be on that side, as an x, z, along_x row.
- **`hit = [d for d in DOORWAYS if d == want]`** Keep the real doorway that matches it, if there is one.
- **`return tuple((d[0] if d[2] else d[1]) for d in hit)`** Its center along the side: x for a wall along X, z for a wall along Z.

### `build_shell.py`

- **`from __future__ import annotations`** Allows the short, modern type hints.
- **`import sys`**, **`from pathlib import Path`**, **`import bpy`** Python's settings, a path type, and Blender.
- **`HERE: Path = Path(__file__).resolve().parent`** The folder this script is in.
- **`sys.path.insert(0, str(HERE.parent / "engine"))`** Let Python find modules in `../engine`.
- **`import book_render as br`** The render studio, under the short name `br`.
- **`import build_level as bl`** The level builder, under the short name `bl`.
- **`OUT: Path = HERE / "out"`** Where the model goes.
- **`IMG: Path = HERE / "img"`** Where the figures go.
- **`GREYS = {...}`** A grey for each of the four material names.
- **`MIDDLE = (bl.PITCH / 2.0, 0.0, -bl.PITCH / 2.0)`** The middle of the level: (6.25, 0, -6.25).
- **`DOORWAY = (bl.PITCH / 2.0, 1.5, 0.0)`** The middle of doorway 0: (6.25, 1.5, 0).
- **`mat = bpy.data.materials.new(name)`** Make a new material.
- **`mat.use_nodes = True`** Give it the standard surface.
- **`bsdf = mat.node_tree.nodes["Principled BSDF"]`** Take hold of that surface.
- **`bsdf.inputs["Base Color"].default_value = (grey, grey, grey, 1.0)`** Colour it grey, fully solid.
- **`bsdf.inputs["Roughness"].default_value = 0.8`** Make it matt.
- **`return mat`** Hand the material back.
- **`return {key: plain(key, grey) for key, grey in GREYS.items()}`** One plain material for each name.
- **`bpy.data.objects.remove(bpy.data.objects["Ceiling"], do_unlink=True)`** Delete the ceiling slab.
- **`br.studio(target, -0.5, 14.0)`** Background, ground plane and three lights.
- **`br.add_camera(eye, target)`** A camera at `eye`, looking at `target`.
- **`bpy.context.scene.camera.data.lens = lens`** Set how wide the camera sees.
- **`for light in bpy.data.lights:`** and **`light.energy *= power`** Turn every light down by the factor.
- **`br.render(str(IMG / f"WEEK014-FIG{number:02d}.png"))`** Render the numbered figure.
- **`bl.clear_scene()`** Empty the world and both notebooks.
- **`bl.build_shell(plain_materials())`** The real floor and ceiling, in plain grey.
- **`lift_ceiling()`** Take the lid off.
- **`studio((12.0, 34.0, 14.0), MIDDLE, 28.0, 0.4)`** Camera high above, looking at the middle.
- **`shot(1)`** Figure 1.
- **`h, t = bl.HALF, bl.WALL_T`** Short names for 6 and 0.5.
- **`bl.slab("Floor", (-h - t, h + t), (-0.25, 0.0), (-h - t, h + t), mat["floor"])`** A 13 m floor for one room.
- **`bl.wall("Near", (h, h + t), (-h - t, h + t), True, mat)`** The near wall, full width.
- **`bl.wall("Far", (-h - t, -h), (-h - t, h + t), True, mat)`** The far wall, full width.
- **`bl.wall("Left", (-h - t, -h), (-h, h), False, mat)`** The left wall, between them.
- **`bl.wall("Right", (h, h + t), (-h, h), False, mat, (0.0,))`** The right wall, with a doorway at z = 0.
- **`one_room(plain_materials())`**, **`studio(...)`**, **`shot(2)`** Figure 2.
- **`mat = plain_materials()`** Keep the materials for more than one call.
- **`bl.build_shell(mat)`** and **`bl.build_walls(mat)`** The slabs and the seven walls.
- **`shot(3)`** Figure 3.
- **`studio((0.5, 2.25, 4.5), DOORWAY, 40.0, 0.6)`** Camera inside room A, looking at doorway 0.
- **`shot(4)`** Figure 4: the bare doorway.
- **`bl.casing(0, bl.DOORWAYS[0][0], bl.DOORWAYS[0][1], bl.DOORWAYS[0][2], mat["trim"])`** Case doorway 0.
- **`shot(5)`** Figure 5: the cased doorway.
- **`for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):`** For each of the four doorways.
- **`bl.casing(i, cx, cz, along_x, mat["trim"])`** Case it.
- **`far, near = -bl.PITCH - bl.HALF, bl.HALF`** The ends of `InnerV`.
- **`print("spans InnerV:", bl.spans(far, near, (0.0, -bl.PITCH), bl.DOOR_W / 2.0))`** Print its solid spans.
- **`for name, (cx, cz) in zip("ABCD", bl.ROOMS):`** For each room, with its letter.
- **`print("room", name, {side: bl.side_doors(cx, cz, side) for side in "NSEW"})`** Print the doorways on each of its sides.
- **`print("boxes:", len(bl.BOXES), "solids:", len(bl.SOLIDS))`** Print how full the two notebooks are.
- **`bl.print_solids()`** Print the collision rows as C.
- **`bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=False)`** Write the scene as one `.glb`, keeping Y up.
- **`print(f"wrote {path}")`** Say where it went.
- **`OUT.mkdir(parents=True, exist_ok=True)`** and **`IMG.mkdir(parents=True, exist_ok=True)`** Make the two folders if needed.
- **`stage_floor()`**, **`stage_room()`**, **`stage_walls()`**, **`stage_doorway()`** The five figures.
- **`build_all()`** The whole shell, ceiling on.
- **`report()`** The numbers.
- **`export_glb(OUT / "shell.glb")`** The file for the viewer.
- **`if __name__ == "__main__":`** and **`main()`** Run `main` when this file is the script.

### `game.h`

- **`#ifndef GAME_H`**, **`#define GAME_H`**, **`#endif`** The header guard.
- **`#include <raylib.h>`** and **`#include "player.h"`** The struct holds a `Model` and a `Player`.
- **`#define GAME_MODEL "out/shell.glb"`** The file to open when none is named.
- **`Player player;`** The player.
- **`Model model;`** The loaded model.
- **`const char *game_model_path(int argc, char *argv[]);`** Declares the path chooser.
- **`void game_start(Game *game, const char *path);`**, **`void game_run(Game *game);`**, **`void game_stop(Game *game);`** Declare start, run and stop.

### `game.c`

- **`#include "game.h"`** The file's own header.
- **`if (argc > 1) return argv[1];`** A word was typed after the program's name: use it.
- **`return GAME_MODEL;`** If not, use the default.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 14: The Level Shell");`** Opens the window.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`DisableCursor();`** Hides the pointer and keeps it in the window for mouse look.
- **`player_init(&game->player);`** Puts the player in the middle of room A.
- **`player_turn(&game->player, dt);`** Aims the player.
- **`player_walk(&game->player, dt);`** Moves the player. Nothing stops them.
- **`game_move(game, dt);`** The whole update, this week.
- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`DrawModel(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);`** Draws the model's faces at the origin, full size, untinted.
- **`DrawModelWires(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, BLACK);`** Draws every triangle's edges in black.
- **`EndMode3D();`** Ends 3D drawing.
- **`Vector3 p = game->player.position;`** A copy of where the player is.
- **`DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);`** The controls hint.
- **`DrawText(TextFormat("x %.2f   z %.2f", p.x, p.z), 20, 44, 18, GRAY);`** The player's x and z, to two places.
- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near black.
- **`game_draw_world(game, camera);`** and **`game_hud(game);`** The 3D scene, then the text.
- **`EndDrawing();`** Shows the frame.
- **`game_update(game, GetFrameTime());`** Updates with the seconds since the last frame.
- **`game_draw(game);`** Draws.
- **`game_open_window();`** The window first.
- **`game->model = LoadModel(path);`** Reads the `.glb` and keeps the model.
- **`game_reset(game);`** Sets the player.
- **`while (!WindowShouldClose()) { game_frame(game); }`** The game loop.
- **`UnloadModel(game->model);`** Gives the model back.
- **`CloseWindow();`** Closes the window.

### `main.c`

- **`#include "game.h"`** All `main` needs.
- **`int main(int argc, char *argv[])`** `main` takes the command line.
- **`Game game;`** The one variable that holds the whole program.
- **`game_start(&game, game_model_path(argc, argv));`** Pick the file, then open and load.
- **`game_run(&game);`** Run frames until the window closes.
- **`game_stop(&game);`** Unload and close.
- **`return 0;`** End the program with success.

---

## Stepping the Python in Blender's console

LLDB steps through C. For Python, Blender has something just as good: a **console**, where you type one line, press Return, and see at once what it made. `--python-console` opens it with no window:

```
cd WEEK014
/Applications/Blender.app/Contents/MacOS/Blender --background --python-console
```

Blender prints its Python version and then a prompt, `>>>`. Everything after a `>>>` below is a line you type. The lines under it are what the console answered. Every answer here is real. To leave, press **Ctrl+D**.

**1. Bring in the engine.**

```
>>> import sys
>>> sys.path.insert(0, "../engine")
>>> import bpy
>>> import build_level as bl
```

No answer means no error. These are the same lines as the top of `build_shell.py`, with the path typed by hand. Importing `build_level` builds nothing: its last two lines only call `main` when the file is run as the script.

**2. Ask for the constants.** In the console, a name on its own prints its value. Several names with commas between them print as a tuple.

```
>>> bl.CELL, bl.HALF, bl.WALL_T, bl.WALL_H, bl.PITCH
(12.0, 6.0, 0.5, 4.0, 12.5)
>>> bl.DOOR_W, bl.DOOR_H, bl.CASE_W, bl.CASE_LAP, bl.CASE_PROUD
(2.5, 3.0, 0.375, 0.125, 0.125)
>>> bl.ROOMS
((0.0, 0.0), (0.0, -12.5), (12.5, -12.5), (12.5, 0.0))
>>> bl.DOORWAYS
((6.25, 0.0, False), (6.25, -12.5, False), (0.0, -6.25, True), (12.5, -6.25, True))
```

`HALF` and `PITCH` were never typed as numbers, and here they are: 6.0 and 12.5. So are the 6.25s in `DOORWAYS`.

**3. See why the sizes are binary fractions.**

```
>>> 0.1 + 0.2
0.30000000000000004
>>> (0.1 + 0.2) == 0.3
False
>>> 0.125 + 0.25
0.375
>>> (0.125 + 0.25) == 0.375
True
```

Tenths do not add up exactly. Eighths and quarters do.

**4. A wall with no doorway.**

```
>>> bl.spans(-18.5, 6.0, (), 1.25)
[(-18.5, 6.0)]
```

One span: the whole wall.

> **Stop and predict:** the next five lines are the body of `spans`, typed one at a time for the wall `InnerV`, with its doorways at 0 and -12.5. What will `edges` hold before the sort, and after?

**5. Step through `spans` by hand.** You cannot put a breakpoint inside `spans` here, but you can type its lines yourself and look after each one.

```
>>> edges = [-18.5, 6.0]
>>> edges += [0.0 - 1.25, 0.0 + 1.25]
>>> edges += [-12.5 - 1.25, -12.5 + 1.25]
>>> edges
[-18.5, 6.0, -1.25, 1.25, -13.75, -11.25]
```

Six numbers, in the order they were added: the two ends, then each doorway's two edges.

```
>>> edges.sort()
>>> edges
[-18.5, -13.75, -11.25, -1.25, 1.25, 6.0]
```

Now they read along the wall.

```
>>> list(range(0, len(edges) - 1, 2))
[0, 2, 4]
>>> [(edges[i], edges[i + 1]) for i in range(0, len(edges) - 1, 2)]
[(-18.5, -13.75), (-11.25, -1.25), (1.25, 6.0)]
```

`range` gave the starting index of each pair: 0, 2 and 4. The comprehension paired each with its neighbour.

**6. Now the real function, both ways `wall` calls it.**

```
>>> bl.spans(-18.5, 6.0, (0.0, -12.5), 1.25)
[(-18.5, -13.75), (-11.25, -1.25), (1.25, 6.0)]
>>> bl.spans(-18.5, 6.0, (0.0, -12.5), 1.125)
[(-18.5, -13.625), (-11.375, -1.125), (1.125, 6.0)]
```

The first is what you built by hand. The second has the narrower gap, `clear`. Each span is 0.125 longer at every doorway end. Those are the collision spans.

**7. Lay the two slabs and read the first notebook.** The functions want a dictionary of materials. For a look at the numbers, one bare material under every name will do.

```
>>> bl.clear_scene()
>>> grey = bpy.data.materials.new("grey")
>>> mat = {"floor": grey, "ceiling": grey, "wall": grey}
>>> bl.build_shell(mat)
>>> for box in bl.BOXES: print(box)
...
('Floor', (-6.5, -0.25, -19.0), (19.0, 0.0, 6.5))
('Ceiling', (-6.5, 4.0, -19.0), (19.0, 4.25, 6.5))
```

After a `for` line the console shows `...` and waits; press Return on the empty line to run the loop. Two boxes: name, low corner, high corner. The floor's top is at y = 0 and the ceiling's underside at y = 4.

**8. Raise one wall.**

```
>>> bl.clear_scene()
>>> bl.wall("InnerV", (6.0, 6.5), (-18.5, 6.0), False, mat, (0.0, -12.5))
>>> for box in bl.BOXES: print(box)
...
('InnerV0', (6.0, 0.0, -18.5), (6.5, 4.0, -13.75))
('InnerV1', (6.0, 0.0, -11.25), (6.5, 4.0, -1.25))
('InnerV2', (6.0, 0.0, 1.25), (6.5, 4.0, 6.0))
('InnerV3', (6.0, 3.0, -1.25), (6.5, 4.0, 1.25))
('InnerV4', (6.0, 3.0, -13.75), (6.5, 4.0, -11.25))
```

`clear_scene` emptied `BOXES` first, so these five are the wall alone. Boxes 0, 1 and 2 start at y = 0: the tall pieces. Boxes 3 and 4 start at y = 3: the lintels. Look at the z of `InnerV3`: -1.25 to 1.25. It fills exactly the gap between `InnerV1` (which ends at -1.25) and `InnerV2` (which starts at 1.25).

**9. Read the second notebook.**

```
>>> for s in bl.SOLIDS: print(s)
...
('InnerV', 6.0, -18.5, 6.5, -13.625)
('InnerV', 6.0, -11.375, 6.5, -1.125)
('InnerV', 6.0, 1.125, 6.5, 6.0)
>>> bl.print_solids()
    { 6.0f, -18.5f, 6.5f, -13.625f },  // InnerV
    { 6.0f, -11.375f, 6.5f, -1.125f },  // InnerV
    { 6.0f, 1.125f, 6.5f, 6.0f },  // InnerV
```

Three records for five boxes: no lintels. And then the same three as rows of C.

**10. Case a doorway.**

```
>>> bl.clear_scene()
>>> bl.casing(0, 6.25, 0.0, False, grey)
>>> for box in bl.BOXES: print(box)
...
('Case0PostL', (5.875, 0.0, -1.5), (6.625, 3.25, -1.125))
('Case0PostR', (5.875, 0.0, 1.125), (6.625, 3.25, 1.5))
('Case0Head', (5.875, 2.875, -1.125), (6.625, 3.25, 1.125))
('Case0Sill', (5.875, 0.0, -1.125), (6.625, 0.0625, 1.125))
```

Compare with step 8. The wall's cut edges at this doorway are at z = -1.25 and z = 1.25. `PostL` runs from -1.5 to -1.125, so -1.25 is inside it. The wall's faces are at x = 6 and 6.5; the casing's are at 5.875 and 6.625, outside them. The lintel's underside is at y = 3; `Head` runs from 2.875 to 3.25, so 3 is inside it. Lap, proud, and lap again.

**11. Ask a room about its doorways.**

```
>>> bl.side_doors(0.0, 0.0, "E")
(0.0,)
>>> bl.side_doors(0.0, 0.0, "S")
(0.0,)
>>> bl.side_doors(0.0, 0.0, "W")
()
```

Room A has a doorway on its E side at z = 0, one on its S side at x = 0, and none on its W side.

**12. Build everything and count.**

```
>>> bl.clear_scene()
>>> bl.build_shell(mat)
>>> bl.build_walls(mat)
>>> len(bl.BOXES), len(bl.SOLIDS)
(17, 11)
>>> for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS): bl.casing(i, cx, cz, along_x, grey)
...
>>> len(bl.BOXES), len(bl.SOLIDS)
(33, 11)
```

Two slabs and fifteen wall boxes make 17. Sixteen casing boxes take it to 33. The solids stay at 11: a casing adds nothing to the collision list.

**13. A look ahead.** The engine has a function that tests every pair of boxes for two faces that overlap in one plane. It is the subject of next week. It already has something to say about your shell:

```
>>> bl.check_coplanar()
coplanar check: 33 boxes, 0 visible coplanar pairs
```

Thirty-three boxes, and not one pair fighting. That is what the butt joints, the lap and the proud were for.

---

## How to open the program in LLDB

A viewer that grabs the mouse is awkward to debug. When it stops at a breakpoint its window freezes, still holding the pointer. So for debugging, make a **debug copy** of the week that keeps its window hidden and leaves the mouse alone. Nothing is lost: you are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the week to a folder beside it, so that `../lib` still leads to the same place. The copy takes `out/shell.glb` with it:

```
cp -R WEEK014 WEEK014dbg
cd WEEK014dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 14: The Level Shell");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The viewer still runs every frame; you just do not see it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c player.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o viewer
lldb ./viewer
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out, and the start of each folder path is cut to `...`. Delete the `WEEK014dbg` folder when you are done.

---

## Every step

**1. Stop where the file is chosen.**

```
(lldb) breakpoint set --name game_model_path
Breakpoint 1: where = viewer`game_model_path + 12 at game.c:15:9, address = 0x0000000100001070
(lldb) run
Process 55936 launched: '.../CFZME/WEEK014dbg/viewer' (arm64)
Process 55936 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001070 viewer`game_model_path(argc=1, argv=0x000000016fdfec90) at game.c:15:9
   12  	
   13  	const char *game_model_path(int argc, char *argv[])
   14  	{
-> 15  	    if (argc > 1) return argv[1];
    	        ^
   16  	    return GAME_MODEL;
   17  	}
   18  	
Target 0: (viewer) stopped.
```

This is the first line of your own code that does any work. No window exists yet.

**2. Look at the command line.**

```
(lldb) frame variable
(int) argc = 1
(char **) argv = 0x000000016fdfec90
(lldb) p argv[0]
(char *) 0x000000016fdfef30 ".../CFZME/WEEK014dbg/viewer"
```

`run` with nothing after it started the program with no extra words. So `argc` is 1, and the one word is `argv[0]`: the program's own path. LLDB shows the type of `argv` as `char **`. That is another way of writing `char *argv[]`: a pointer to the first of a row of strings.

> **Stop and predict:** `argc` is 1. Which of the two `return` lines will run, and what string will come back?

**3. Let the function finish, and catch what it returns.**

```
(lldb) finish
Process 55936 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (const char *) $0 = 0x000000010009cd20 "out/shell.glb"

       frame #0: 0x0000000100001034 viewer`main(argc=1, argv=0x000000016fdfec90) at main.c:22:23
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

`Return value: ... "out/shell.glb"`. 1 is not greater than 1, so the function fell through to `return GAME_MODEL`. You are back in `main`, on line 22, and the little `^` sits under the inner call that has just come back. `game_start` has not been called yet.

**4. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 2: where = viewer`game_frame + 16 at game.c:112:17, address = 0x00000001000011a4
(lldb) continue
Process 55936 resuming
Process 55936 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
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

Between step 3 and here, raylib printed its loading log. The window is open (and hidden), the model is loaded, and the player is set. No frame has been drawn.

**5. Count what `LoadModel` found.**

```
(lldb) frame variable game->model.meshCount game->model.materialCount
(int) game->model.meshCount = 33
(int) game->model.materialCount = 5
```

33 meshes: one for each box in `bl.BOXES`. Five materials: your four greys, and the plain white one raylib always adds. The same two numbers that step 12 of the Python counted, now on the C side of the file.

**6. Where is the player?**

```
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
(lldb) p game->player.yaw
(float) 0
```

The middle of room A, eyes 1.7 m above the top of the floor slab. (The `1.70000005` is the nearest `float` to 1.7. One point seven is not a binary fraction.) A yaw of 0 faces negative Z.

**7. Look at one box as the graphics card has it.**

```
(lldb) p game->model.meshes[17].vertexCount
(int) 24
(lldb) p game->model.meshes[17].triangleCount
(int) 12
```

A box has 6 faces. Each face is drawn as 2 triangles, so 12 triangles. And each face keeps its own 4 corner points, so 24 points, not 8: the corner of a box is stored three times, once for each face that meets there. A **vertex** is one such stored corner point. Those 12 triangles are why `DrawModelWires` draws a slanted line across every flat face.

**8. Find the floor.** A mesh keeps its points in one long row of floats: x, y, z, x, y, z, and so on. `parray 3` prints the first three, which is the first point.

```
(lldb) parray 3 game->model.meshes[17].vertices
(float *) $1 = 0x0000007bbe8d6940 {
  [0] = -6.5
  [1] = -0.25
  [2] = -19
}
```

(-6.5, -0.25, -19). That is the low corner of `Floor`, exactly as `bl.BOXES` printed it in step 7 of the Python. Mesh 17 is the floor slab. The exporter wrote the boxes in an order of its own, so the floor is not mesh 0.

**9. Find the ceiling and a casing.**

```
(lldb) parray 3 game->model.meshes[16].vertices
(float *) $2 = 0x0000007bbe8d6800 {
  [0] = -6.5
  [1] = 4
  [2] = -19
}
(lldb) parray 3 game->model.meshes[0].vertices
(float *) $3 = 0x0000007bbe8d5400 {
  [0] = 5.875
  [1] = 2.875
  [2] = -1.125
}
```

Mesh 16 starts at (-6.5, 4, -19): the low corner of `Ceiling`. Mesh 0 starts at (5.875, 2.875, -1.125): the low corner of `Case0Head`, the header of doorway 0. Every number you typed in Python as a binary fraction has arrived in C without changing by one bit.

**10. Find the floor's grey.**

```
(lldb) p game->model.meshMaterial[17]
(int) 3
(lldb) p/d game->model.materials[3].maps[0].color
(Color)  (r = 63, g = 63, b = 63, a = -1)
```

`meshMaterial` says which material each mesh uses: the floor uses material 3. `p/d` prints the colour's four bytes as plain numbers. Red, green and blue are all 63. In `GREYS` the floor is 0.25, and 0.25 of 255 is 63.75, which the loader cut down to 63. The `a = -1` is the byte 255, fully solid, shown as a signed number.

**11. Walk into a wall, by hand.** The wall piece `InnerV2` fills x from 6 to 6.5 and z from 1.25 to 6. Put the player in the middle of it:

```
(lldb) expr game->player.position.x = 6.25f
(float) $4 = 6.25
(lldb) expr game->player.position.z = 3.0f
(float) $5 = 3
```

> **Stop and predict:** the game now runs 30 frames. Each frame calls `player_turn` and `player_walk`. Where will the player be afterwards?

**12. Let half a second go by.** Tell breakpoint 2 to ignore its next 30 hits:

```
(lldb) breakpoint modify --ignore-count 30 2
(lldb) continue
Process 55936 resuming
Process 55936 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
(lldb) p game->player.position
(Vector3)  (x = 6.25, y = 1.70000005, z = 3)
```

Still at (6.25, 3): inside solid wall. Thirty frames ran and nothing pushed the player out, because nothing in `game_move` looks at the walls. The eleven rows that `print_solids` wrote are waiting for Week 19.

**13. Which way is the player looking, from in there?**

```
(lldb) p player_forward(&game->player)
(Vector3)  (x = 0, y = 0, z = -1)
(lldb) p player_camera(&game->player)
(Camera3D) {
  position = (x = 6.25, y = 1.70000005, z = 3)
  target = (x = 6.25, y = 1.70000005, z = 2)
  up = (x = 0, y = 1, z = 0)
  fovy = 70
  projection = 0
}
```

LLDB can call your functions for you. Forward is (0, 0, -1): along the wall toward doorway 0. The camera sits at the player's position and looks at a point one meter ahead, `position` plus `forward`. `up` is +Y, the same up as in Blender, because you exported with `export_yup=False`.

**14. How did the program get here?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x00000001000011a4 viewer`game_frame(game=0x000000016fdfe540) at game.c:112:17
     frame #1: 0x0000000100001184 viewer`game_run(game=0x000000016fdfe540) at game.c:126:9
     frame #2: 0x000000010000104c viewer`main(argc=1, argv=0x000000016fdfec90) at main.c:23:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom: the system started `main`, `main` called `game_run` on line 23, and `game_run` called `game_frame` on line 126. The same address, `0x000000016fdfe540`, is handed down as `game` each time. That is the one `Game` variable in `main`.

**15. Stop the viewer.**

```
(lldb) kill
Process 55936 exited with status = 9 (0x00000009) killed
```

`kill` ends the program at once, and its hidden window with it.

**16. Start again, this time naming a file.** Words after `run` become the program's command line:

```
(lldb) run out/shell.glb
Process 55948 launched: '.../CFZME/WEEK014dbg/viewer' (arm64)
Process 55948 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001070 viewer`game_model_path(argc=2, argv=0x000000016fdfec88) at game.c:15:9
(lldb) frame variable argc
(int) argc = 2
(lldb) p argv[1]
(char *) 0x000000016fdfef7c "out/shell.glb"
```

Breakpoint 1 is still set, so you stop in `game_model_path` again. Now `argc` is 2, and `argv[1]` is the word you added.

**17. Catch the return value again.**

```
(lldb) finish
Process 55948 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (const char *) $0 = 0x000000016fdfef7c "out/shell.glb"
```

The same text as in step 3, but look at the two addresses. In step 3 the string was at `0x000000010009cd20`: inside the program itself, where the compiler stored the text of `GAME_MODEL`. Here it is at `0x000000016fdfef7c`: the very address of `argv[1]`, in the memory the system filled with your command line. Two strings that read the same, in two different places. The function returned a **pointer** each time, and never copied a letter.

**18. Leave.**

```
(lldb) kill
Process 55948 exited with status = 9 (0x00000009) killed
(lldb) quit
```

You stepped through a wall-splitting function with nothing but a console, then found the floor's corner, the ceiling's height and a casing's edge inside a running C program, to the last binary fraction. The numbers in the Python and the numbers in the C are the same numbers. Nothing was hidden.

---

Next: [Week 15](../WEEK015/WEEK015.md).
