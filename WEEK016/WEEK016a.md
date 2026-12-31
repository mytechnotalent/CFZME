# Week 16a: Every Line and Every Step in LLDB

This is the second notebook of [Week 16](WEEK016.md), *Surfaces: Materials, Textures, UV Maps and Bevels*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will watch the file name travel from the command line to `LoadModel`, count the meshes and materials that Blender made, look at the pictures inside one material, read a real UV pair out of the floor and check it against `uv_box` by hand, and count what a bevel costs in triangles.

---

## The source code

The C program of the week is the `viewer`: three files of its own, plus `player.h` and `player.c`, which are unchanged copies of the engine's.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model level;    // The model loaded from the file named on the command line.
} Game;

void game_start(Game *game, const char *path);

void game_run(Game *game);

void game_stop(Game *game);

#endif /* GAME_H */
```

### `game.c`

```c
#include "game.h"

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 16: Viewer");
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
    DrawModel(game->level, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    EndMode3D();
}

static void game_hud(void)
{
    DrawText("Mouse aim, WASD move, Esc to quit", 20, 20, 18, GRAY);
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
    game->level = LoadModel(path);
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
    UnloadModel(game->level);
    CloseWindow();
}
```

### `main.c`

```c
#include "game.h"

#include <stdio.h>

static int main_usage(const char *name)
{
    printf("usage: %s model.glb\n", name);
    return 1;
}

int main(int argc, char *argv[])
{
    Game game;
    if (argc < 2) return main_usage(argv[0]);
    game_start(&game, argv[1]);
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

### The Blender side, in one screen

The file the viewer loads is made by `build_textured.py`. Its full listing is in the main notebook. The heart of it is these two functions, which call the engine's real code through `bl`:

```python
def build_geometry(mat: dict[str, bpy.types.Material]) -> None:
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
    for r, (cx, cz) in enumerate(bl.ROOMS):
        bl.room_finish(r, cx, cz, mat)
    bl.build_furniture(mat)
    bl.check_coplanar()


def build_stage(stage: str) -> None:
    bl.clear_scene()
    mat = grey_materials() if stage == "grey" else bl.build_materials()
    if stage == "color":
        color_only(mat)
    build_geometry(mat)
    if stage == "bevel":
        bl.bevel_all(bl.SQUARE)
    bl.uv_all()
```

---

## Every line in words

### `game.h`

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif`** The header guard: if the file is included twice, the second copy is skipped.
- **`#include <raylib.h>`** Brings in raylib's types; this header needs `Model`.
- **`#include "player.h"`** Brings in the `Player` struct.
- **`typedef struct Game {`** Starts the struct that holds the whole program.
- **`Player player;`** Where the player stands and the way they face.
- **`Model level;`** The loaded model: every mesh, every material, and which material each mesh uses.
- **`} Game;`** Ends the struct and names the type `Game`.
- **`void game_start(Game *game, const char *path);`** Declares the function that opens the window and loads the file at `path`.
- **`void game_run(Game *game);`** Declares the function that runs frames until the window closes.
- **`void game_stop(Game *game);`** Declares the function that unloads the model and closes the window.

### `game.c`

- **`#include "game.h"`** The file's own header, which brings raylib and the player with it.
- **`static void game_open_window(void)`** A helper only this file can see. It takes nothing and returns nothing.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks, before the window exists, for smoothed edges.
- **`InitWindow(1600, 900, "C From Zero - Week 16: Viewer");`** Opens the window, 1600 by 900, with its title.
- **`SetTargetFPS(60);`** Asks for a steady 60 frames a second.
- **`DisableCursor();`** Hides the pointer and locks it to the window, so the mouse can turn the player.
- **`static void game_reset(Game *game)`** A helper that puts things back to the start.
- **`player_init(&game->player);`** Sets the player in the middle of room A, eyes 1.7 m up, facing negative Z.
- **`static void game_move(Game *game, float dt)`** A helper that moves the player for one frame of `dt` seconds.
- **`player_turn(&game->player, dt);`** Turns the player with the mouse or the arrow keys.
- **`player_walk(&game->player, dt);`** Walks the player with W, A, S and D. Nothing stops them at a wall.
- **`static void game_update(Game *game, float dt)`** A helper for everything that changes in a frame.
- **`game_move(game, dt);`** This week, the only thing that changes is the player.
- **`static void game_draw_world(Game *game, Camera3D camera)`** A helper that draws the 3D scene through a camera.
- **`BeginMode3D(camera);`** Start drawing in 3D, seen through `camera`.
- **`DrawModel(game->level, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);`** Draw the whole model at the world's origin, at true size, with no tint. For each mesh raylib uses its material's base colour picture and the mesh's UVs.
- **`EndMode3D();`** Back to flat drawing.
- **`static void game_hud(void)`** A helper that draws the text over the scene.
- **`DrawText("Mouse aim, WASD move, Esc to quit", 20, 20, 18, GRAY);`** One grey line of help at the top left.
- **`static void game_draw(Game *game)`** A helper that draws one whole frame.
- **`Camera3D camera = player_camera(&game->player);`** Build this frame's camera from the player.
- **`BeginDrawing();`** Start the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Fill the window with near-black.
- **`game_draw_world(game, camera);`** The 3D scene.
- **`game_hud();`** The text on top.
- **`EndDrawing();`** Show the finished frame, and wait if needed to hold 60 frames a second.
- **`static void game_frame(Game *game)`** A helper that runs one frame.
- **`game_update(game, GetFrameTime());`** Move things, using the seconds since the last frame.
- **`game_draw(game);`** Draw them.
- **`void game_start(Game *game, const char *path)`** The public start function.
- **`game_open_window();`** The window first: nothing can be sent to the graphics card before it exists.
- **`game->level = LoadModel(path);`** Read the `.glb`: its meshes, positions, normals, UVs and pictures.
- **`game_reset(game);`** Put the player at the start.
- **`void game_run(Game *game)`** The public run function.
- **`while (!WindowShouldClose()) {`** As long as Esc has not been pressed and the window has not been closed...
- **`game_frame(game);`** ...run one more frame.
- **`void game_stop(Game *game)`** The public stop function.
- **`UnloadModel(game->level);`** Give back the model, with its meshes and pictures.
- **`CloseWindow();`** Close the window.

### `main.c`

- **`#include "game.h"`** The game's types and functions.
- **`#include <stdio.h>`** For `printf`.
- **`static int main_usage(const char *name)`** A helper for when no file was named. It returns an `int`.
- **`printf("usage: %s model.glb\n", name);`** Prints how to run the program, with the program's own name put in at `%s`.
- **`return 1;`** Hands back 1, the exit code for "something went wrong".
- **`int main(int argc, char *argv[])`** The program's start, taking the count of command-line words and the words themselves.
- **`Game game;`** The one variable that holds the whole program.
- **`if (argc < 2) return main_usage(argv[0]);`** With fewer than two words there is no file name: print the usage line and end with 1.
- **`game_start(&game, argv[1]);`** Open the window and load the file named by the second word.
- **`game_run(&game);`** Run frames until the window closes.
- **`game_stop(&game);`** Unload and close.
- **`return 0;`** End the program with success.

### `build_geometry` and `build_stage`

- **`bl.build_shell(mat)`** One floor slab and one ceiling slab.
- **`bl.build_walls(mat)`** The outer walls and the inner cross, cut by doorways.
- **`for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):`** For each of the four doorways, with its number...
- **`bl.casing(i, cx, cz, along_x, mat["trim"])`** ...build its casing in the trim material.
- **`for r, (cx, cz) in enumerate(bl.ROOMS):`** For each of the four rooms, with its number...
- **`bl.room_finish(r, cx, cz, mat)`** ...add the mouldings, pilasters, beams and lamp.
- **`bl.build_furniture(mat)`** The crate stacks and the pedestals.
- **`bl.check_coplanar()`** Prove that no two boxes show the same plane.
- **`bl.clear_scene()`** Empty the scene and the list of boxes.
- **`mat = grey_materials() if stage == "grey" else bl.build_materials()`** Plain grey for the first stage; the engine's eight real materials for the others.
- **`if stage == "color": color_only(mat)`** For the second stage, unplug every map but the colour.
- **`build_geometry(mat)`** Build the 194 boxes with those materials.
- **`if stage == "bevel": bl.bevel_all(bl.SQUARE)`** For the last stage, round every edge except on the floor, walls and ceiling.
- **`bl.uv_all()`** Give every face its UVs, after the bevel so the new strips get them too.

---

## How to open the program in LLDB

A program that grabs the mouse is awkward to debug. When it stops at a breakpoint its window freezes, still holding the pointer. So for debugging, make a **debug copy** of the week that keeps its window hidden and leaves the mouse alone. Nothing is lost: you are going to read numbers, not look at the picture.

First make sure `out/textured.glb` exists, by running `build_textured.py` as in the main notebook. Then, from the `CFZME` folder, copy the week to a folder beside it, so that `../lib` still leads to the same place:

```
cp -R WEEK016 WEEK016dbg
cd WEEK016dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 16: Viewer");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The program still loads the model and runs every frame; you just do not see it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it. The words after `--` are handed to the program as its command line:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c player.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o viewer
lldb -- ./viewer out/textured.glb
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out. The long start of each folder path is cut to `...`. Delete the `WEEK016dbg` folder when you are done.

---

## Every step

**1. Stop at `main`.**

```
(lldb) breakpoint set --name main
Breakpoint 1: 30 locations.
(lldb) run
Process 56832 launched: '.../CFZME/WEEK016dbg/viewer' (arm64)
Process 56832 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001020 viewer`main(argc=2, argv=0x000000016fdfec80) at main.c:35:9
   32  	int main(int argc, char *argv[])
   33  	{
   34  	    Game game;
-> 35  	    if (argc < 2) return main_usage(argv[0]);
    	        ^
   36  	    game_start(&game, argv[1]);
   37  	    game_run(&game);
   38  	    game_stop(&game);
Target 0: (viewer) stopped.
```

> **Watch out:** `30 locations`. The name `main` is not yours alone. The macOS frameworks that raylib links hold other functions with `main` in their name, and LLDB put a breakpoint on all of them. The first one hit, `breakpoint 1.1`, is the one in `main.c`. After this step, delete the breakpoint with `breakpoint delete 1`, or the others will stop you in places that have nothing to do with your code.

**2. Read the command line.**

```
(lldb) frame variable argc
(int) argc = 2
(lldb) p argv[0]
(char *) 0x000000016fdfef20 ".../CFZME/WEEK016dbg/viewer"
(lldb) p argv[1]
(char *) 0x000000016fdfef68 "out/textured.glb"
```

Two words. `argv[0]` is the program itself, and the system has filled it out to the full path. `argv[1]` is the file name, exactly as it was typed after `--`.

**3. Step over the check.**

```
(lldb) next
Process 56832 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100001044 viewer`main(argc=2, argv=0x000000016fdfec80) at main.c:36:23
   33  	{
   34  	    Game game;
   35  	    if (argc < 2) return main_usage(argv[0]);
-> 36  	    game_start(&game, argv[1]);
    	                      ^
   37  	    game_run(&game);
   38  	    game_stop(&game);
   39  	    return 0;
Target 0: (viewer) stopped.
```

`argc` is 2, and 2 is not less than 2, so the `if` did nothing and line 36 is next.

> **Stop and predict:** start the program again with **no** file name. Which function will `main` call, and what will the program's exit status be?

**4. The other road: no file name.** Quit LLDB, and open the program with nothing after its name: `lldb ./viewer`.

```
(lldb) breakpoint set --name main_usage
Breakpoint 1: where = viewer`main_usage + 16 at main.c:22:37, address = 0x0000000100001090
(lldb) run
Process 56839 launched: '.../CFZME/WEEK016dbg/viewer' (arm64)
Process 56839 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001090 viewer`main_usage(name=".../CFZME/WEEK016dbg/viewer") at main.c:22:37
   19  	 */
   20  	static int main_usage(const char *name)
   21  	{
-> 22  	    printf("usage: %s model.glb\n", name);
    	                                    ^
   23  	    return 1;
   24  	}
   25  	
Target 0: (viewer) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x0000000100001090 viewer`main_usage(name=".../CFZME/WEEK016dbg/viewer") at main.c:22:37
     frame #1: 0x000000010000103c viewer`main(argc=1, argv=0x000000016fdfeca8) at main.c:35:26
     frame #2: 0x0000000198774f90 dyld`start + 6652
```

`bt` is the **backtrace**: who called whom. Read it from the bottom. The system's `start` called `main`, with `argc=1` this time, and line 35 of `main` called `main_usage`. This name has one location only, because nothing else is called `main_usage`.

**5. Let the helper finish.**

```
(lldb) finish
usage: .../CFZME/WEEK016dbg/viewer model.glb
Process 56839 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $0 = 1

       frame #0: 0x000000010000103c viewer`main(argc=1, argv=0x000000016fdfeca8) at main.c:35:19
   32  	int main(int argc, char *argv[])
   33  	{
   34  	    Game game;
-> 35  	    if (argc < 2) return main_usage(argv[0]);
    	                  ^
   36  	    game_start(&game, argv[1]);
   37  	    game_run(&game);
   38  	    game_stop(&game);
Target 0: (viewer) stopped.
(lldb) continue
Process 56839 resuming
Process 56839 exited with status = 1 (0x00000001)
```

`finish` runs to the end of the current function. The usage line was printed, and LLDB shows the `Return value` of 1. `main` hands that same 1 back to the system: `exited with status = 1`. No window was ever opened, because `game_start` was never reached.

**6. Back to the real run: stop where the model is loaded.** Quit, and open the program with its file name again: `lldb -- ./viewer out/textured.glb`.

```
(lldb) breakpoint set --name game_start
Breakpoint 1: where = viewer`game_start + 20 at game.c:108:5, address = 0x00000001000010cc
(lldb) run
Process 42639 launched: '.../CFZME/WEEK016dbg/viewer' (arm64)
Process 42639 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000010cc viewer`game_start(game=0x000000016fdfe530, path="out/textured.glb") at game.c:108:5
   105 	
   106 	void game_start(Game *game, const char *path)
   107 	{
-> 108 	    game_open_window();
    	    ^
   109 	    game->level = LoadModel(path);
   110 	    game_reset(game);
   111 	}
Target 0: (viewer) stopped.
(lldb) frame variable path
(const char *) path = 0x000000016fdfef70 "out/textured.glb"
```

The file name has arrived. `argv[1]` in `main` is `path` here.

**7. Open the window, then load the model.** Two `next` commands step over lines 108 and 109. The second one takes a moment: it is reading 25 MB. (The stop after the first `next`, at line 109, is left out here.)

```
(lldb) next
(lldb) next
Process 42639 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000010fc viewer`game_start(game=0x000000016fdfe530, path="out/textured.glb") at game.c:110:16
   107 	{
   108 	    game_open_window();
   109 	    game->level = LoadModel(path);
-> 110 	    game_reset(game);
    	               ^
   111 	}
   112 	
   113 	void game_run(Game *game)
Target 0: (viewer) stopped.
```

Between the two, raylib printed its log, with these lines in it:

```
INFO: FILEIO: [out/textured.glb] File loaded successfully
INFO: MODEL: [out/textured.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 194
INFO:     > Materials count: 8 (+1 default)
```

**8. Count what Blender made.**

```
(lldb) frame variable game->level.meshCount game->level.materialCount
(int) game->level.meshCount = 194
(int) game->level.materialCount = 9
```

194 meshes: the 194 boxes of `coplanar check: 194 boxes`. And 9 materials: the 8 keys of `SURFACES`, plus raylib's own default material in place 0.

> **Stop and predict:** `Model` holds 194 meshes and dozens of pictures. How many bytes do you think the `Game` struct takes?

```
(lldb) p sizeof(Game)
(unsigned long) 160
(lldb) p sizeof(Model)
(unsigned long) 136
```

160 bytes. A `Model` is only 136 bytes, because it does not hold the meshes. It holds **pointers** to them, and the counts. The megabytes live elsewhere in memory and on the graphics card.

**9. Which mesh is first, and what is it made of?** A model has a list, `meshMaterial`, that gives the number of the material each mesh uses.

```
(lldb) p game->level.meshMaterial[0]
(int) 1
(lldb) p *(float(*)[12])game->level.meshes[0].vertices
(float[12])  ([0] = 5.890625, [1] = 2.890625, [2] = -1.125, [3] = 5.890625, [4] = 2.875, [5] = -1.109375, [6] = 5.875, [7] = 2.890625, [8] = -1.109375, [9] = 5.890625, [10] = 2.87957644, [11] = -1.12042356)
```

The cast `*(float(*)[12])` tells LLDB to show the pointer as an array of 12 floats: four corners, each an x, y, z. They are all near x = 5.9, y = 2.9, z = -1.1. That is not the floor. It is a corner of the casing's header over the doorway at (6.25, 0). The header's underside is at y = 2.875. The exporter wrote the objects in the order of their names, and `Case0Head` comes first in the alphabet.

Look at the first corner: x = 5.890625. The casing's face is at x = 5.875, and 5.890625 is 5.875 + 0.015625. That extra 1/64 m is `BEVEL`. You are looking at the start of a rounded edge.

**10. Look inside the trim material.** Mesh 0 uses material 1. A raylib material has a list of `maps`. Map 0 is the base colour, map 1 the metalness, map 2 the normal map and map 3 the roughness.

```
(lldb) p game->level.materials[1].maps[0].texture
(Texture2D)  (id = 3, width = 1024, height = 1024, mipmaps = 1, format = 4)
(lldb) p game->level.materials[1].maps[1].texture
(Texture2D)  (id = 5, width = 1024, height = 1024, mipmaps = 1, format = 1)
(lldb) p game->level.materials[1].maps[2].texture
(Texture2D)  (id = 6, width = 1024, height = 1024, mipmaps = 1, format = 4)
(lldb) p game->level.materials[1].maps[3].texture
(Texture2D)  (id = 4, width = 1024, height = 1024, mipmaps = 1, format = 1)
```

Four pictures, each 1024 by 1024: the "1K" of the file names. `format = 4` is raylib's number for a colour picture with red, green and blue. `format = 1` is a grey picture with one number for each texel. So the base colour and the normal map are colour pictures, and the metalness and the roughness are grey ones, just as in Figures 1 to 5 of the main notebook.

All four made it from `engine/textures/MetalPlates004/`, through Blender's nodes and the `.glb`, into your C program. And `DrawModel` only ever reads the first.

**11. The flat metalness.**

```
(lldb) p game->level.materials[1].maps[1].value
(float) 1
(lldb) p game->level.meshMaterial[17]
(int) 3
(lldb) p game->level.materials[3].maps[1].value
(float) 0
```

Beside each picture a map holds one plain `value`. Material 1, the trim, has a metalness value of 1. Mesh 17 is the floor (you will check that in the next step), it uses material 3, and that material's metalness value is 0: the `0.0` from the `floor` row of `SURFACES`, which `wire_metal` set as the socket's default because `Tiles074` has no metalness picture.

**12. The default material.**

```
(lldb) p game->level.materials[0].maps[0].texture
(Texture2D)  (id = 1, width = 1, height = 1, mipmaps = 1, format = 7)
```

Material 0 is raylib's own. Its "picture" is 1 texel wide and 1 tall: a single white dot. That is the `(+1 default)` in the log.

**13. Find the floor, and count its triangles.**

```
(lldb) p game->level.meshes[17].vertexCount
(int) 24
(lldb) p game->level.meshes[17].triangleCount
(int) 12
(lldb) p game->level.meshes[0].vertexCount
(int) 96
(lldb) p game->level.meshes[0].triangleCount
(int) 108
```

Mesh 17 is a plain box: 6 faces of 2 triangles, 12 in all, and 24 corners because each of the 6 faces has its own 4. Mesh 0, the casing header, is also "one box", but it has 108 triangles and 96 corners. That is the price of `bevel_all`: nine times the triangles. The floor's material key is in `SQUARE`, so it was skipped.

**14. Read a UV pair from the floor.**

```
(lldb) p *(float(*)[6])game->level.meshes[17].vertices
(float[6])  ([0] = -6.5, [1] = -0.25, [2] = -19, [3] = -6.5, [4] = -0.25, [5] = -19)
(lldb) p *(float(*)[6])game->level.meshes[17].normals
(float[6])  ([0] = 0, [1] = 0, [2] = -1, [3] = 0, [4] = -1, [5] = 0)
(lldb) p *(float(*)[4])game->level.meshes[17].texcoords
(float[4]) (-2.08333325, 1, -2.08333325, 7.25)
```

Six floats are two corners. Both are at the same place: x = -6.5, y = -0.25, z = -19. That is the far left bottom corner of the floor slab, which is 0.25 m thick and reaches out under the outer walls. But their normals differ. The first is (0, 0, -1): it belongs to the slab's end face, which looks along Z. The second is (0, -1, 0): it belongs to the slab's underside, which looks along Y. One corner in space, two **loops**, as the main notebook said.

`texcoords` is raylib's name for the UVs: two floats for each corner. The second corner's pair is (-2.0833, 7.25).

> **Stop and predict:** that corner is on a face that looks along Y. Which two world axes does `uv_box` use for it? Work out U from x = -6.5, a shift of 0.25 and a tile of 3.

**15. Check it against `uv_box` by hand.** LLDB can do sums:

```
(lldb) p (-6.5f + 0.25f) / 3.0f
(float) -2.08333325
```

U is (x + shift) / tile, and the answer matches the file to the last digit. Now V, from z = -19:

```
(lldb) p 1.0f - (-19.0f + 0.25f) / 3.0f
(float) 7.25
```

It matches too, but notice the `1.0f -`. `uv_box` stored V as (z + shift) / tile, which is -6.25. The file holds 7.25. Blender counts V upward from the **bottom** of a picture. The glTF file format counts it downward from the **top**. So the exporter writes 1 - V for every corner. The texture lands in the same place either way; it is the same point of the picture, measured from the other edge.

> **Look deeper:** the first corner's pair is (-2.0833, 1). That one is on the face that looks along Z, so `uv_box` used x and y: U = (-6.5 + 0.25) / 3 again, and V = (-0.25 + 0.25) / 3 = 0, which the exporter turned into 1 - 0 = 1.

**16. What else is in the mesh?**

```
(lldb) p game->level.meshes[0].tangents
(float *) 0x0000007b6af74600
(lldb) p game->level.meshes[0].texcoords2
(float *) 0x0000000000000000
```

`tangents` is a real address: the tangents asked for with `export_tangents=True` are there, waiting for the shader of Week 18. `texcoords2` is all zeros, the **null pointer**: there is no second UV map. Next week's lightmap will need one.

**17. Stop inside the drawing, and see who called it.**

```
(lldb) breakpoint set --name game_draw_world
Breakpoint 2: where = viewer`game_draw_world + 36 at game.c:66:5, address = 0x0000000100001330
(lldb) continue
Process 42639 resuming
Process 42639 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100001330 viewer`game_draw_world(game=0x000000016fdfe530, camera=Camera3D @ 0x000000016fdfe464) at game.c:66:5
   63  	 */
   64  	static void game_draw_world(Game *game, Camera3D camera)
   65  	{
-> 66  	    BeginMode3D(camera);
    	    ^
   67  	    DrawModel(game->level, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
   68  	    EndMode3D();
   69  	}
Target 0: (viewer) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x0000000100001330 viewer`game_draw_world(game=0x000000016fdfe530, camera=Camera3D @ 0x000000016fdfe464) at game.c:66:5
     frame #1: 0x00000001000012c0 viewer`game_draw(game=0x000000016fdfe530) at game.c:90:5
     frame #2: 0x00000001000011cc viewer`game_frame(game=0x000000016fdfe530) at game.c:103:5
     frame #3: 0x0000000100001190 viewer`game_run(game=0x000000016fdfe530) at game.c:116:9
     frame #4: 0x0000000100001060 viewer`main(argc=2, argv=0x000000016fdfec88) at main.c:37:5
     frame #5: 0x0000000198774f90 dyld`start + 6652
```

Five of your functions, each waiting for the one above it: `main` called `game_run`, which called `game_frame`, which called `game_draw`, which called `game_draw_world`. Every frame of the program is this same stack. The value of `game` is the same address, `0x000000016fdfe530`, in every frame: one `Game`, passed down by pointer.

**18. Where is the camera?**

```
(lldb) frame variable camera
(Camera3D) camera = {
  position = (x = 0, y = 1.70000005, z = 0)
  target = (x = 0, y = 1.70000005, z = -1)
  up = (x = 0, y = 1, z = 0)
  fovy = 70
  projection = 0
}
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
```

At the player's eye: the middle of room A, 1.7 m up. (The `1.70000005` is the nearest `float` to 1.7.) The target is one meter ahead along negative Z. This is the view of Figure 14 in the main notebook.

**19. End the session.**

```
(lldb) kill
Process 42639 exited with status = 9 (0x00000009) killed
```

`kill` stops the program at once, so the hidden window is gone too. Type `quit` to leave LLDB, and delete the `WEEK016dbg` folder.

### What the debugger showed

| You asked | LLDB answered | What it means |
| --------- | ------------- | ------------- |
| `argv[1]`, then `path` | `"out/textured.glb"` both times | The file name travels from the command line to `LoadModel`. |
| `meshCount`, `materialCount` | 194 and 9 | One mesh for each box; eight surfaces plus raylib's default. |
| `sizeof(Game)` | 160 | A `Model` holds pointers and counts, not the data itself. |
| The four `maps[...].texture` of the trim | Four 1024 by 1024 pictures | All four PBR maps are in the file and in memory. |
| `triangleCount` of meshes 17 and 0 | 12 and 108 | The floor was left square. A bevelled box costs nine times the triangles. |
| The floor's `texcoords` | (-2.0833, 7.25) | Exactly (x + 0.25) / 3, and 1 minus (z + 0.25) / 3. |
| `texcoords2` | `0x0000000000000000` | No second UV map yet. |

Everything the Blender script made is in your C program's memory. One of the four maps reaches the screen. The level has surfaces now. It has no light.

---

Next: [Week 17](../WEEK017/WEEK017.md).
