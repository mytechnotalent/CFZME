# Week 19a: Every Line and Every Step in LLDB

This is the second notebook of [Week 19](WEEK019.md), *Solid Walls: Boxes, Circles and Collision*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will count the boxes, watch a box say "not me" in three comparisons, put the player inside the pedestal by hand, and step through `box_resolve` as it works out which way is out.

---

## The source code

The new code of the week is `box.h`, `box.c`, the collision part of `world.c`, and one line of `game.c`. `player.h` and `player.c` are unchanged from Week 12.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `box.h`

```c
#ifndef BOX_H
#define BOX_H

#include <raylib.h>

typedef struct Box {
    float min_x;  // The smaller X edge, in meters.
    float min_z;  // The smaller Z edge, in meters.
    float max_x;  // The larger X edge, in meters.
    float max_z;  // The larger Z edge, in meters.
} Box;

void box_push(Box box, Vector3 *pos, float radius);

#endif /* BOX_H */
```

### `box.c`

```c
#include "box.h"

#include <math.h>

static void box_resolve(Vector3 *pos, float lx, float hx, float lz, float hz)
{
    float px = fminf(pos->x - lx, hx - pos->x);
    float pz = fminf(pos->z - lz, hz - pos->z);
    if (px < pz) {
        pos->x = (pos->x - lx < hx - pos->x) ? lx : hx;
    }
    else {
        pos->z = (pos->z - lz < hz - pos->z) ? lz : hz;
    }
}

void box_push(Box box, Vector3 *pos, float radius)
{
    float lx = box.min_x - radius, hx = box.max_x + radius;
    float lz = box.min_z - radius, hz = box.max_z + radius;
    if (pos->x <= lx || pos->x >= hx || pos->z <= lz || pos->z >= hz) {
        return;
    }
    box_resolve(pos, lx, hx, lz, hz);
}
```

### `world.c` (the collision part)

```c
#include "world.h"

#include "box.h"

static const Box WORLD_BOXES[] = {
    { -6.5f, 6.0f, 19.0f, 6.5f },       // outer wall, near side
    { -6.5f, -19.0f, 19.0f, -18.5f },   // outer wall, far side
    { -6.5f, -18.5f, -6.0f, 6.0f },     // outer wall, left side
    { 18.5f, -18.5f, 19.0f, 6.0f },     // outer wall, right side
    { 6.0f, -18.5f, 6.5f, -13.625f },   // inner wall between B and C
    { 6.0f, -11.375f, 6.5f, -1.125f },  // inner wall, middle run
    { 6.0f, 1.125f, 6.5f, 6.0f },       // inner wall between A and D
    { -6.0f, -6.5f, -1.125f, -6.0f },   // inner wall between A and B
    { 1.125f, -6.5f, 6.0f, -6.0f },     // inner wall between A and B
    { 6.5f, -6.5f, 11.375f, -6.0f },    // inner wall between D and C
    { 13.625f, -6.5f, 18.5f, -6.0f },   // inner wall between D and C
    { -5.0f, -5.0f, -4.0f, -4.0f },     // crates, room A
    { -5.0f, 4.0f, -4.0f, 5.0f },
    { 4.0f, -5.0f, 5.0f, -4.0f },
    { 4.0f, 4.0f, 5.0f, 5.0f },
    { -5.0f, -17.5f, -4.0f, -16.5f },  // crates, room B
    { -5.0f, -8.5f, -4.0f, -7.5f },
    { 4.0f, -17.5f, 5.0f, -16.5f },
    { 4.0f, -8.5f, 5.0f, -7.5f },
    { 7.5f, -17.5f, 8.5f, -16.5f },  // crates, room C
    { 7.5f, -8.5f, 8.5f, -7.5f },
    { 16.5f, -17.5f, 17.5f, -16.5f },
    { 16.5f, -8.5f, 17.5f, -7.5f },
    { 7.5f, -5.0f, 8.5f, -4.0f },  // crates, room D
    { 7.5f, 4.0f, 8.5f, 5.0f },
    { 16.5f, -5.0f, 17.5f, -4.0f },
    { 16.5f, 4.0f, 17.5f, 5.0f },
    { -0.5f, -3.5f, 0.5f, -2.5f },             // pedestal, room A
    { -0.5f, -13.0f, 0.5f, -12.0f },           // pedestal, room B
    { 12.0f, -0.5f, 13.0f, 0.5f },             // pedestal, room D
    { 11.875f, -13.125f, 13.125f, -11.875f },  // exit pillar, room C
};

static const int WORLD_BOX_COUNT = sizeof(WORLD_BOXES) / sizeof(WORLD_BOXES[0]);

void world_collide(Vector3 *pos, float radius)
{
    for (int i = 0; i < WORLD_BOX_COUNT; i++) {
        box_push(WORLD_BOXES[i], pos, radius);
    }
}
```

The rest of `world.c` loads and draws the level. It is Week 18's and is not repeated.

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

typedef struct Game {
    Player player;  // Where the player is and the way they face.
} Game;

void game_start(Game *game);

void game_run(Game *game);

void game_stop(Game *game);

#endif /* GAME_H */
```

### `game.c`

```c
#include "game.h"

#include "world.h"

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 19: Collision");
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
    world_collide(&game->player.position, PLAYER_RADIUS);
}

static void game_update(Game *game, float dt)
{
    game_move(game, dt);
}

static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    EndMode3D();
}

static void game_hud(void)
{
    DrawText("Mouse aim, WASD move", 20, 20, 18, GRAY);
}

static void game_draw(Game *game)
{
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(camera);
    game_hud();
    EndDrawing();
}

static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}

void game_start(Game *game)
{
    game_open_window();
    world_load();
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
    (void)game;
    world_unload();
    CloseWindow();
}
```

### `main.c`

```c
#include "game.h"

int main(void)
{
    Game game;
    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

---

## Every line in words

### `box.h`

- **`#ifndef BOX_H` / `#define BOX_H` / `#endif /* BOX_H */`** The header guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in `Vector3`, the type of the player's position.
- **`typedef struct Box {`** Begins the type that describes one rectangle on the floor.
- **`float min_x;`** The box's smaller X edge.
- **`float min_z;`** The box's smaller Z edge.
- **`float max_x;`** The box's larger X edge.
- **`float max_z;`** The box's larger Z edge.
- **`} Box;`** Ends the type and names it `Box`. Four floats: 16 bytes. No Y anywhere.
- **`void box_push(Box box, Vector3 *pos, float radius);`** Tells other files that `box_push` exists: it takes a box by value, a position by pointer and a radius, and returns nothing.

### `box.c`

- **`#include "box.h"`** The file's own header, first.
- **`#include <math.h>`** For `fminf`, the smaller of two floats.
- **`static void box_resolve(Vector3 *pos, float lx, float hx, float lz, float hz)`** Begins the private helper that moves a center out of a grown box. It takes the position by pointer and the four edges of the grown box.
- **`float px = fminf(pos->x - lx, hx - pos->x);`** The distance from the center to the nearer of the two X edges: the depth along X.
- **`float pz = fminf(pos->z - lz, hz - pos->z);`** The distance to the nearer of the two Z edges: the depth along Z.
- **`if (px < pz) {`** Is the way out along X the shorter one?
- **`pos->x = (pos->x - lx < hx - pos->x) ? lx : hx;`** If so, set X to whichever X edge is nearer. Z is not touched.
- **`else {`** If not, and on a tie:
- **`pos->z = (pos->z - lz < hz - pos->z) ? lz : hz;`** Set Z to whichever Z edge is nearer. X is not touched.
- **`void box_push(Box box, Vector3 *pos, float radius)`** Begins the public function.
- **`float lx = box.min_x - radius, hx = box.max_x + radius;`** The low and high X edges of the box, grown by the radius.
- **`float lz = box.min_z - radius, hz = box.max_z + radius;`** The low and high Z edges, grown the same way.
- **`if (pos->x <= lx || pos->x >= hx || pos->z <= lz || pos->z >= hz) {`** Is the center left of, right of, above or below the grown box? A center exactly on an edge counts as outside.
- **`return;`** If so, there is no collision. Leave at once.
- **`box_resolve(pos, lx, hx, lz, hz);`** The center is inside. Move it out.

### `world.c` (the collision part)

- **`#include "world.h"`** The file's own header, first.
- **`#include "box.h"`** For the type `Box` and the function `box_push`.
- **`static const Box WORLD_BOXES[] = {`** Begins a table of boxes that is private to this file and can never change. The compiler counts the rows.
- **Rows 0 to 3** The four outer walls, each one piece.
- **Rows 4 to 6** The inner wall along Z, in three pieces round its two doorways.
- **Rows 7 to 10** The two inner walls along X, each in two pieces round its doorway.
- **Rows 11 to 26** Sixteen crate stacks, four in each room, each one meter square.
- **Rows 27 to 29** The three pedestals, each one meter square.
- **Row 30** The exit pillar in room C, 1.25 m square.
- **`};`** Ends the table.
- **`static const int WORLD_BOX_COUNT = sizeof(WORLD_BOXES) / sizeof(WORLD_BOXES[0]);`** The size of the table divided by the size of one row: the number of rows.
- **`void world_collide(Vector3 *pos, float radius)`** Begins the function the game calls once a frame.
- **`for (int i = 0; i < WORLD_BOX_COUNT; i++) {`** For every row of the table.
- **`box_push(WORLD_BOXES[i], pos, radius);`** Push the player out of that box, if they are in it. Every call works on the same real position.

### `game.h`

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif /* GAME_H */`** The header guard.
- **`#include <raylib.h>`** raylib's types.
- **`#include "player.h"`** The struct holds a `Player`.
- **`typedef struct Game {`** Begins the type that holds the running game.
- **`Player player;`** The player. The only thing in the game that changes this week.
- **`} Game;`** Ends the type.
- **`void game_start(Game *game);`** Declares the function that opens and loads.
- **`void game_run(Game *game);`** Declares the function that runs the frames.
- **`void game_stop(Game *game);`** Declares the function that unloads and closes.

### `game.c`

- **`#include "game.h"`** The file's own header.
- **`#include "world.h"`** For the four `world_` functions.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 19: Collision");`** Opens the window.
- **`SetTargetFPS(60);`** Asks for 60 frames a second, which keeps each step small.
- **`DisableCursor();`** Hides the pointer and keeps it in the window for mouse look.
- **`player_init(&game->player);`** Puts the player at the start, in open floor.
- **`player_turn(&game->player, dt);`** Aims the player.
- **`player_walk(&game->player, dt);`** Steps the player, with no thought for walls.
- **`world_collide(&game->player.position, PLAYER_RADIUS);`** **New this week.** Hands the address of the position and the radius 0.35 to the world, which puts the player back outside every box.
- **`game_move(game, dt);`** The whole update half of a frame.
- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`world_draw(camera);`** Draws the level.
- **`EndMode3D();`** Ends 3D drawing.
- **`DrawText("Mouse aim, WASD move", 20, 20, 18, GRAY);`** The one-line hint.
- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame, from the corrected position.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near black.
- **`game_draw_world(camera);`** The 3D scene.
- **`game_hud();`** The text on top.
- **`EndDrawing();`** Shows the frame.
- **`game_update(game, GetFrameTime());`** Updates with the seconds since the last frame.
- **`game_draw(game);`** Draws.
- **`game_open_window();`** Start-up, step one: the window.
- **`world_load();`** Step two: the shader, the model and the lightmap.
- **`game_reset(game);`** Step three: the player.
- **`while (!WindowShouldClose()) {`** Until Esc is pressed or the window is closed:
- **`game_frame(game);`** Run one frame.
- **`(void)game;`** Says the unused parameter is unused on purpose, so the compiler does not warn.
- **`world_unload();`** Gives the level back.
- **`CloseWindow();`** Closes the window.

### `main.c`

- **`#include "game.h"`** Everything `main` needs.
- **`Game game;`** The one variable that holds the whole game.
- **`ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));`** Steps from the program's folder into `../engine`, where the assets and shaders are.
- **`game_start(&game);`** Opens and loads everything.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Unloads and closes.
- **`return 0;`** Ends the program with success.

---

## How to open the program in LLDB

A game that grabs the mouse is awkward to debug. When it stops at a breakpoint its window freezes, still holding the pointer. So for debugging, make a **debug copy** of the week that keeps its window hidden and leaves the mouse alone. Nothing is lost: you are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the week to a folder beside it, so that `../engine` and `../lib` still lead to the same places:

```
cp -R WEEK019 WEEK019dbg
cd WEEK019dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 19: Collision");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The game still runs every frame; you just do not see it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o walk
lldb ./walk
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK019dbg` folder when you are done.

> **Watch out:** when the output below was captured, a debug copy that loaded its files from a `CFZME` folder on the Desktop sat still just after `run`, with nothing printed: under the debugger, macOS held back its first read of that folder. If yours does the same, press Ctrl+C and type `kill`. Then make a folder outside `Desktop` and `Documents`, put the built `WEEK019dbg` folder in it, and beside that an `engine` folder holding copies of `engine/shaders`, `engine/assets/level.glb` and `engine/assets/lightmap.png`. Run `lldb ./walk` from the moved `WEEK019dbg`. That is how this chapter's output was made.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = walk`game_frame + 16 at game.c:104:17, address = 0x0000000100001134
(lldb) run
```

raylib prints its loading log, and then:

```
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001134 walk`game_frame(game=0x000000016fdfe5e8) at game.c:104:17
   101 	 */
   102 	static void game_frame(Game *game)
   103 	{
-> 104 	    game_update(game, GetFrameTime());
    	                ^
   105 	    game_draw(game);
   106 	}
   107 	
Target 0: (walk) stopped.
```

Everything is loaded and `game_reset` has run. No frame has been drawn yet. Note the address of the game: `0x000000016fdfe5e8`. You will see that number again.

**2. Where is the player?**

```
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
```

In the middle of room A, with the eye 1.7 m up. (The `1.70000005` is the nearest `float` to 1.7.)

**3. Count the boxes.** LLDB can read a `static` table, because the `-g` build kept its name:

```
(lldb) p WORLD_BOX_COUNT
(const int) 31
(lldb) p sizeof(WORLD_BOXES)
(unsigned long) 496
(lldb) p sizeof(WORLD_BOXES[0])
(unsigned long) 16
```

496 bytes of table, 16 bytes a row, 31 rows. Nobody typed the 31. The compiler divided.

**4. Look at two rows.**

```
(lldb) p WORLD_BOXES[27]
(const Box)  (min_x = -0.5, min_z = -3.5, max_x = 0.5, max_z = -2.5)
(lldb) p WORLD_BOXES[8]
(const Box)  (min_x = 1.125, min_z = -6.5, max_x = 6, max_z = -6)
```

Row 27 is the pedestal in room A, one meter square, three meters ahead of the player. Row 8 is the piece of wall to the right of the doorway between rooms A and B. Its `min_x` is the clear half-width, 1.125. LLDB names each field for you, so you can check the order of the struct against the order of the numbers in the table.

**5. Stop where the collision starts.**

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name world_collide
Breakpoint 2: where = walk`world_collide + 20 at world.c:206:14, address = 0x0000000100001800
(lldb) continue
Process 76502 resuming
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100001800 walk`world_collide(pos=0x000000016fdfe5e8, radius=0.349999994) at world.c:206:14
   203 	
   204 	void world_collide(Vector3 *pos, float radius)
   205 	{
-> 206 	    for (int i = 0; i < WORLD_BOX_COUNT; i++) {
    	             ^
   207 	        box_push(WORLD_BOXES[i], pos, radius);
   208 	    }
   209 	}
Target 0: (walk) stopped.
```

**6. Look at the arguments, and at how you got here.**

```
(lldb) frame variable
(Vector3 *) pos = 0x000000016fdfe5e8
(float) radius = 0.349999994
(int) i = 0
(lldb) p *pos
(Vector3)  (x = 0, y = 1.70000005, z = 0)
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x0000000100001800 walk`world_collide(pos=0x000000016fdfe5e8, radius=0.349999994) at world.c:206:14
     frame #1: 0x0000000100001270 walk`game_move(game=0x000000016fdfe5e8, dt=0) at game.c:47:5
     frame #2: 0x00000001000011a0 walk`game_update(game=0x000000016fdfe5e8, dt=0) at game.c:58:5
     frame #3: 0x0000000100001148 walk`game_frame(game=0x000000016fdfe5e8) at game.c:104:5
     frame #4: 0x0000000100001114 walk`game_run(game=0x000000016fdfe5e8) at game.c:118:9
     frame #5: 0x0000000100001050 walk`main at main.c:22:5
     frame #6: 0x0000000198774f90 dyld`start + 6652
```

Three things to read here.

- `radius` is `0.349999994`. That is the nearest `float` to 0.35. This tiny error is why some numbers below end in `...0001` or `...9999`.
- `pos` is `0x000000016fdfe5e8`: the **same address** as `game`. That is no accident. `position` is the first field of `Player`, and `player` is the first field of `Game`, so the position sits at the very start of the game. `&game->player.position` and `game` are the same place in memory, with different types.
- The backtrace, read from the bottom up, is the call chain of Part 7 of the notebook: `main`, `game_run`, `game_frame`, `game_update`, `game_move`, `world_collide`. And `dt` is 0, because this is the first frame of the game.

**7. Go into `box_push` for the first box.**

```
(lldb) breakpoint set --name box_push
Breakpoint 3: where = walk`box_push + 36 at box.c:38:20, address = 0x00000001000020cc
(lldb) continue
Process 76502 resuming
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x00000001000020cc walk`box_push(box=(min_x = -6.5, min_z = 6, max_x = 19, max_z = 6.5), pos=0x000000016fdfe5e8, radius=0.349999994) at box.c:38:20
   35  	
   36  	void box_push(Box box, Vector3 *pos, float radius)
   37  	{
-> 38  	    float lx = box.min_x - radius, hx = box.max_x + radius;
    	                   ^
   39  	    float lz = box.min_z - radius, hz = box.max_z + radius;
   40  	    if (pos->x <= lx || pos->x >= hx || pos->z <= lz || pos->z >= hz) {
   41  	        return;
Target 0: (walk) stopped.
(lldb) frame variable
(Box) box = (min_x = -6.5, min_z = 6, max_x = 19, max_z = 6.5)
(Vector3 *) pos = 0x000000016fdfe5e8
(float) radius = 0.349999994
(float) lx = 1.38584607E+29
(float) hx = 0
(float) lz = 0
(float) hz = 1
```

`box` is row 0, the near outer wall: the one behind the player. It arrived as a copy, all four fields.

Look at `lx`: `1.38584607E+29`. That is not a real edge. Lines 38 and 39 have not run yet, so `lx`, `hx`, `lz` and `hz` hold whatever was left in that memory. A variable has no meaning until it has been given a value. Your number will be different.

> **Stop and predict:** the player is at (0, 0). This wall is at z = 6.0 to 6.5. Grown by 0.35, where is its `lz`? Will the `if` on line 40 be true?

**8. Grow the box and test it.** After every `next` LLDB prints where it stopped. From here on those printouts are left out unless they show something new.

```
(lldb) next
(lldb) next
(lldb) next
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000216c walk`box_push(box=(min_x = -6.5, min_z = 6, max_x = 19, max_z = 6.5), pos=0x000000016fdfe5e8, radius=0.349999994) at box.c:41:9
   38  	    float lx = box.min_x - radius, hx = box.max_x + radius;
   39  	    float lz = box.min_z - radius, hz = box.max_z + radius;
   40  	    if (pos->x <= lx || pos->x >= hx || pos->z <= lz || pos->z >= hz) {
-> 41  	        return;
    	        ^
   42  	    }
   43  	    box_resolve(pos, lx, hx, lz, hz);
   44  	}
Target 0: (walk) stopped.
(lldb) frame variable lx hx lz hz
(float) lx = -6.8499999
(float) hx = 19.3500004
(float) lz = 5.6500001
(float) hz = 6.8499999
```

The grown box runs from x = -6.85 to 19.35 and from z = 5.65 to 6.85. The arrow is on line 41, the `return`. The `if` was true.

Which part of it? Walk the chain as C did. `pos->x <= lx` is 0 <= -6.85: false. `pos->x >= hx` is 0 >= 19.35: false. `pos->z <= lz` is 0 <= 5.65: **true**. C stopped there and never looked at the fourth part. Three comparisons, and this box is done.

**9. Step back out to the loop.**

```
(lldb) next
(lldb) next
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100001844 walk`world_collide(pos=0x000000016fdfe5e8, radius=0.349999994) at world.c:208:5
   205 	{
   206 	    for (int i = 0; i < WORLD_BOX_COUNT; i++) {
   207 	        box_push(WORLD_BOXES[i], pos, radius);
-> 208 	    }
    	    ^
   209 	}
   210 	
   211 	/**
Target 0: (walk) stopped.
(lldb) frame variable i
(int) i = 0
```

Back in `world_collide`, with `i` still 0. One box down, thirty to go.

**10. Skip to the last box of the frame.** You have stopped at `box_push` once. Tell breakpoint 3 to ignore its next 29 hits, so it stops at the 31st:

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) breakpoint modify --ignore-count 29 3
(lldb) continue
Process 76502 resuming
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
(lldb) frame variable box
(Box) box = (min_x = 11.875, min_z = -13.125, max_x = 13.125, max_z = -11.875)
(lldb) up
frame #1: 0x0000000100001844 walk`world_collide(pos=0x000000016fdfe5e8, radius=0.349999994) at world.c:207:9
   204 	void world_collide(Vector3 *pos, float radius)
   205 	{
   206 	    for (int i = 0; i < WORLD_BOX_COUNT; i++) {
-> 207 	        box_push(WORLD_BOXES[i], pos, radius);
    	        ^
   208 	    }
   209 	}
   210 	
(lldb) frame variable i
(int) i = 30
(lldb) breakpoint list 3
3: name = 'box_push', locations = 1, resolved = 1, hit count = 31
  3.1: where = walk`box_push + 36 at box.c:38:20, address = 0x00000001000020cc, resolved, hit count = 31 
```

The box is the exit pillar, the last row. `up` moves one frame up the call chain, into `world_collide`, where `i` is 30. And LLDB has been counting: `hit count = 31`. One frame, 31 calls, exactly as the loop says.

**11. Set a trap that only a real collision can spring.** `box_resolve` is called only when the center is inside a grown box. So a breakpoint there needs no condition: it stops when, and only when, something is hit.

```
(lldb) breakpoint disable 3
1 breakpoints disabled.
(lldb) breakpoint set --name box_resolve
Breakpoint 4: where = walk`box_resolve + 24 at box.c:26:22, address = 0x00000001000021b0
(lldb) breakpoint enable 2
1 breakpoints enabled.
(lldb) continue
Process 76502 resuming
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
```

The game ran on to the next frame and stopped at the start of `world_collide` again. Breakpoint 4 was not hit. The player is standing in open floor.

**12. Put the player inside the pedestal's keep-out zone, by hand.** The pedestal's near face is at z = -2.5, so its zone ends at z = -2.15. Set z to -2.2, which is 5 cm inside:

```
(lldb) p *pos
(Vector3)  (x = 0, y = 1.70000005, z = 0)
(lldb) expr pos->z = -2.2f
(float) $0 = -2.20000005
(lldb) continue
Process 76502 resuming
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 4.1
       frame #0: 0x00000001000021b0 walk`box_resolve(pos=0x000000016fdfe5e8, lx=-0.850000023, hx=0.850000023, lz=-3.8499999, hz=-2.1500001) at box.c:26:22
   23  	 */
   24  	static void box_resolve(Vector3 *pos, float lx, float hx, float lz, float hz)
   25  	{
-> 26  	    float px = fminf(pos->x - lx, hx - pos->x);
    	                     ^
   27  	    float pz = fminf(pos->z - lz, hz - pos->z);
   28  	    if (px < pz) {
   29  	        pos->x = (pos->x - lx < hx - pos->x) ? lx : hx;
Target 0: (walk) stopped.
```

The trap sprang. The four edges of the grown box are in the function's arguments: x from -0.85 to 0.85, z from -3.85 to -2.15.

**13. Who was hit, and how did the game get here?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 4.1
   * frame #0: 0x00000001000021b0 walk`box_resolve(pos=0x000000016fdfe5e8, lx=-0.850000023, hx=0.850000023, lz=-3.8499999, hz=-2.1500001) at box.c:26:22
     frame #1: 0x0000000100002188 walk`box_push(box=(min_x = -0.5, min_z = -3.5, max_x = 0.5, max_z = -2.5), pos=0x000000016fdfe5e8, radius=0.349999994) at box.c:43:5
     frame #2: 0x0000000100001844 walk`world_collide(pos=0x000000016fdfe5e8, radius=0.349999994) at world.c:207:9
     frame #3: 0x0000000100001270 walk`game_move(game=0x000000016fdfe5e8, dt=1.25062251) at game.c:47:5
     frame #4: 0x00000001000011a0 walk`game_update(game=0x000000016fdfe5e8, dt=1.25062251) at game.c:58:5
     frame #5: 0x0000000100001148 walk`game_frame(game=0x000000016fdfe5e8) at game.c:104:5
     frame #6: 0x0000000100001114 walk`game_run(game=0x000000016fdfe5e8) at game.c:118:9
     frame #7: 0x0000000100001050 walk`main at main.c:22:5
     frame #8: 0x0000000198774f90 dyld`start + 6652
```

Frame 1 shows the box: the pedestal. The same `pos` address runs through frames 0, 1 and 2, and it is the `game` address of frames 3 to 6. One position, handed down by pointer.

Now look at `dt` in frame 3: `1.25062251`. A second and a quarter, for one frame. The game counts the time you spend at a breakpoint as part of the frame. No key is held here, so `player_walk` moved nothing. But think what a `dt` of 1.25 would do with W held: a step of 4.0 × 1.25 = 5 m, ten times the thickness of a wall, so straight through it. This is the tunnelling of Part 7, and the reason one of the exercises limits `dt`.

**14. Run the two depth lines.**

```
(lldb) next
(lldb) next
(lldb) frame variable px pz
(float) px = 0.850000023
(float) pz = 0.0499999523
```

`px` is 0.85: the center is in the middle of the zone from side to side, 0.85 m from either X edge. `pz` is 0.05: it is 5 cm from the near Z edge. The short way out is along Z.

**15. Take it.**

```
(lldb) next
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100002268 walk`box_resolve(pos=0x000000016fdfe5e8, lx=-0.850000023, hx=0.850000023, lz=-3.8499999, hz=-2.1500001) at box.c:32:19
   29  	        pos->x = (pos->x - lx < hx - pos->x) ? lx : hx;
   30  	    }
   31  	    else {
-> 32  	        pos->z = (pos->z - lz < hz - pos->z) ? lz : hz;
    	                  ^
   33  	    }
   34  	}
   35  	
Target 0: (walk) stopped.
(lldb) next
(lldb) next
(lldb) p *pos
(Vector3)  (x = 0, y = 1.70000005, z = -2.1500001)
```

`px < pz` was false, so LLDB jumped past line 29 to line 32, in the `else`. After it, z is -2.15: the edge of the zone. x is still 0. y was never touched.

This is exactly where the real run in Part 7 of the notebook left the player after 33 frames of W: `collided x=0.000000 z=-2.150000`.

**16. Which row was it?** `finish` runs to the end of the current function and stops in its caller:

```
(lldb) finish
(lldb) frame variable i
(int) i = 27
(lldb) p WORLD_BOXES[i]
(const Box)  (min_x = -0.5, min_z = -3.5, max_x = 0.5, max_z = -2.5)
```

Row 27, as the table said.

**17. Worked example 2 from the notebook: the corner of the pedestal.** Put the center at (0.8, -2.25) and let the next frame run:

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) expr pos->x = 0.8f
(float) $1 = 0.800000011
(lldb) expr pos->z = -2.25f
(float) $2 = -2.25
(lldb) continue
Process 76502 resuming
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 4.1
(lldb) frame variable lx hx lz hz
(float) lx = -0.850000023
(float) hx = 0.850000023
(float) lz = -3.8499999
(float) hz = -2.1500001
(lldb) p *pos
(Vector3)  (x = 0.800000011, y = 1.70000005, z = -2.25)
(lldb) next
(lldb) next
(lldb) frame variable px pz
(float) px = 0.0500000119
(float) pz = 0.0999999046
```

The notebook worked these out by hand as 0.05 and 0.10. Here they are, with the `float` dust on them. This time `px` is the smaller.

```
(lldb) next
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100002214 walk`box_resolve(pos=0x000000016fdfe5e8, lx=-0.850000023, hx=0.850000023, lz=-3.8499999, hz=-2.1500001) at box.c:29:19
   26  	    float px = fminf(pos->x - lx, hx - pos->x);
   27  	    float pz = fminf(pos->z - lz, hz - pos->z);
   28  	    if (px < pz) {
-> 29  	        pos->x = (pos->x - lx < hx - pos->x) ? lx : hx;
    	                  ^
   30  	    }
   31  	    else {
   32  	        pos->z = (pos->z - lz < hz - pos->z) ? lz : hz;
Target 0: (walk) stopped.
(lldb) next
(lldb) p *pos
(Vector3)  (x = 0.850000023, y = 1.70000005, z = -2.25)
```

Line 29 this time, not line 32. x went from 0.8 to 0.85, the high X edge. z did not change. Compare steps 15 and 17: the same function, the same box, and it left by a different side, because a different depth was the smaller.

**18. Worked example 3: the center of the pedestal.** Put the player in the very middle of the solid box:

```
(lldb) expr pos->x = 0.0f
(float) $3 = 0
(lldb) expr pos->z = -3.0f
(float) $4 = -3
(lldb) continue
Process 76502 resuming
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 4.1
(lldb) p *pos
(Vector3)  (x = 0, y = 1.70000005, z = -3)
(lldb) next
(lldb) next
(lldb) frame variable px pz
(float) px = 0.850000023
(float) pz = 0.849999904
```

On paper this is a tie: 0.85 and 0.85. In the machine it is not quite one. `pz` is smaller by about a ten-millionth of a meter, because 0.35 cannot be stored exactly and the error lands differently on each edge.

```
(lldb) next
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100002268 walk`box_resolve(pos=0x000000016fdfe5e8, lx=-0.850000023, hx=0.850000023, lz=-3.8499999, hz=-2.1500001) at box.c:32:19
(lldb) next
(lldb) next
(lldb) p *pos
(Vector3)  (x = 0, y = 1.70000005, z = -2.1500001)
```

Line 32 again: Z. The center of a solid box was pushed out to z = -2.15, by the same lines that handled a 5 cm overlap. No special case ran, because there is none.

**19. A corner: two boxes, two pushes.** Put the player at (-5.9, 5.9), deep in the near-left corner of room A, inside two keep-out zones at once. This time do not stop inside. Put a counter on line 43 of `box.c`, the call to `box_resolve`. `--auto-continue true` makes a breakpoint count its hits without stopping:

```
(lldb) expr pos->x = -5.9f
(float) $5 = -5.9000001
(lldb) expr pos->z = 5.9f
(float) $6 = 5.9000001
(lldb) breakpoint disable 4
1 breakpoints disabled.
(lldb) breakpoint set --file box.c --line 43 --auto-continue true
Breakpoint 5: where = walk`box_push + 200 at box.c:43:17, address = 0x0000000100002170
(lldb) breakpoint enable 2
1 breakpoints enabled.
(lldb) continue
Process 76502 resuming
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
(lldb) p *pos
(Vector3)  (x = -5.9000001, y = 1.70000005, z = 5.9000001)
```

Stopped at the top of `world_collide`, before any box has been tried. The player is still in the corner.

> **Stop and predict:** after this frame's collision, where will the player be? How many of the 31 boxes will have pushed?

```
(lldb) continue
Process 76502 resuming
Process 76502 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
(lldb) p *pos
(Vector3)  (x = -5.6500001, y = 1.70000005, z = 5.6500001)
(lldb) breakpoint list 5
5: file = 'box.c', line = 43, exact_match = 0, locations = 1, resolved = 1, hit count = 2 Options: enabled auto-continue 
  5.1: where = walk`box_push + 200 at box.c:43:17, address = 0x0000000100002170, resolved, hit count = 2 
```

One whole frame went by, and the game is stopped at the start of the next one. The player is at (-5.65, 5.65): 0.35 m from each wall. And `hit count = 2`. Out of 31 boxes, two pushed: row 0 moved z, and row 2 moved x. Twenty-nine said "not me".

**20. Stop the game and leave.**

```
(lldb) kill
Process 76502 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the game at once, and its hidden window with it.

You walked into a pedestal without a keyboard and without a window, and watched thirteen lines of C decide which way was out. Subtract, compare, assign. A wall is four numbers. Nothing was hidden.

---

Next: [Week 20](../WEEK020/WEEK020.md).
