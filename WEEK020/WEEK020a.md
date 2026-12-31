# Week 20a: Every Line and Every Step in LLDB

This is the second notebook of [Week 20](WEEK020.md), *Doors: A Sliding Blast Door You Open with E*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will reach for a door that is too far away, walk into a shut door and get pushed back, toggle it, and watch `open` climb from 0 to 1 one frame at a time.

---

## The source code

The new code of the week is in five files. `box`, `world` and `player` are unchanged from Week 19.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `door.h`

```c
#ifndef DOOR_H
#define DOOR_H

#include <raylib.h>

#include "box.h"

#define DOOR_MAX 8
#define DOOR_W 2.5f
#define DOOR_HEIGHT 3.0f
#define DOOR_SLAB_Y 1.5f
#define DOOR_RANGE 2.6f

typedef struct Door {
    Vector3 center;  // The middle of the doorway, on the floor.
    int along_x;     // One if the door slides along X, else along Z.
    float open;      // Zero when shut, one when fully open.
    int target;      // One while opening, zero while closing.
} Door;

void doors_init(Door doors[], int *count);

int door_toggle_near(Door doors[], int count, Vector3 player);

void doors_update(Door doors[], int count, float dt);

void doors_collide(Door doors[], int count, Vector3 *pos, float radius);

Vector3 door_slab_pos(Door door);

#endif
```

### `door.c`

```c
#include "door.h"

#include <raymath.h>
#include <math.h>

static const Door DOOR_START[] = {
    { { 6.25f, 0.0f, 0.0f }, 0, 0.0f, 0 },    // between rooms A and D
    { { 6.25f, 0.0f, -12.5f }, 0, 0.0f, 0 },  // between rooms B and C
    { { 0.0f, 0.0f, -6.25f }, 1, 0.0f, 0 },   // between rooms A and B
    { { 12.5f, 0.0f, -6.25f }, 1, 0.0f, 0 },  // between rooms D and C
};

static Box door_box(Door door)
{
    float ax = door.along_x ? DOOR_W / 2.0f : 0.25f;
    float az = door.along_x ? 0.25f : DOOR_W / 2.0f;
    Box box = { door.center.x - ax, door.center.z - az,
                door.center.x + ax, door.center.z + az };
    return box;
}

static void door_weigh(Door doors[], int i, Vector3 player, int *best,
                       float *best_dist)
{
    float d = Vector3Distance(doors[i].center, player);
    if (d < *best_dist) {
        *best_dist = d;
        *best = i;
    }
}

static int door_nearest(Door doors[], int count, Vector3 player)
{
    int best = -1;
    float best_dist = DOOR_RANGE;
    for (int i = 0; i < count; i++) {
        door_weigh(doors, i, player, &best, &best_dist);
    }
    return best;
}

static void door_step(Door *door, float dt)
{
    float goal = (float)door->target;
    door->open += (goal - door->open) * fminf(1.0f, dt * 4.0f);
}

void doors_init(Door doors[], int *count)
{
    *count = (int)(sizeof(DOOR_START) / sizeof(DOOR_START[0]));
    for (int i = 0; i < *count; i++) {
        doors[i] = DOOR_START[i];
    }
}

int door_toggle_near(Door doors[], int count, Vector3 player)
{
    int n = door_nearest(doors, count, player);
    if (n < 0) return 0;
    doors[n].target = doors[n].target ? 0 : 1;
    return 1;
}

void doors_update(Door doors[], int count, float dt)
{
    for (int i = 0; i < count; i++) {
        door_step(&doors[i], dt);
    }
}

void doors_collide(Door doors[], int count, Vector3 *pos, float radius)
{
    for (int i = 0; i < count; i++) {
        if (doors[i].open < 0.5f) box_push(door_box(doors[i]), pos, radius);
    }
}

Vector3 door_slab_pos(Door door)
{
    float slide = door.open * DOOR_W;
    float dx = door.along_x ? slide : 0.0f;
    float dz = door.along_x ? 0.0f : slide;
    return (Vector3){ door.center.x + dx, DOOR_SLAB_Y, door.center.z + dz };
}
```

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "door.h"
#include "player.h"

typedef struct Game {
    Player player;         // Where the player is and the way they face.
    Door doors[DOOR_MAX];  // The sliding doors in the doorways.
    int door_count;        // How many doors are in use.
    Model door_model;      // The textured sliding blast-door leaf.
} Game;

void game_start(Game *game);

void game_run(Game *game);

void game_stop(Game *game);

#endif
```

### `game.c`

```c
#include "game.h"

#include "world.h"

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 20: Doors");
    SetTargetFPS(60);
    DisableCursor();
}

static void game_crisp_tex(Texture2D *t)
{
    if (t->id == 0) return;
    GenTextureMipmaps(t);
    SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);
}

static void game_crisp(Model model)
{
    for (int i = 0; i < model.materialCount; i++) {
        for (int m = 0; m < 12; m++)
            game_crisp_tex(&model.materials[i].maps[m].texture);
    }
}

static Model game_prop_model(const char *path)
{
    Model model = LoadModel(path);
    game_crisp(model);
    for (int i = 0; i < model.materialCount; i++)
        model.materials[i].shader = world_textured_shader();
    world_mute_metal(model);
    return model;
}

static void game_make_models(Game *game)
{
    game->door_model = game_prop_model("assets/door.glb");
}

static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
}

static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    world_collide(&game->player.position, PLAYER_RADIUS);
    doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);
    doors_update(game->doors, game->door_count, dt);
}

static void game_use(Game *game)
{
    if (!IsKeyPressed(KEY_E)) return;
    door_toggle_near(game->doors, game->door_count, game->player.position);
}

static void game_update(Game *game, float dt)
{
    game_move(game, dt);
    game_use(game);
}

static void game_draw_door(Game *game, Door door)
{
    float angle = door.along_x ? 0.0f : 90.0f;
    DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle,
                (Vector3){ 1, 1, 1 }, WHITE);
}

static void game_draw_doors(Game *game)
{
    for (int i = 0; i < game->door_count; i++) {
        game_draw_door(game, game->doors[i]);
    }
}

static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    EndMode3D();
}

static void game_hud(void)
{
    DrawText("Mouse aim, WASD move, E for doors", 20, 20, 18, GRAY);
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

void game_start(Game *game)
{
    game_open_window();
    world_load();
    game_make_models(game);
    game_reset(game);
}

void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}

static void game_drop_models(Game *game)
{
    UnloadModel(game->door_model);
}

void game_stop(Game *game)
{
    game_drop_models(game);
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

### `door.h`

- **`#ifndef DOOR_H` / `#define DOOR_H` / `#endif`** The header guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in `Vector3`.
- **`#include "box.h"`** Brings in `Box`, the floor rectangle from Week 19.
- **`#define DOOR_MAX 8`** The most doors the game has room for.
- **`#define DOOR_W 2.5f`** How wide a door is, and so how far it slides.
- **`#define DOOR_HEIGHT 3.0f`** How tall the doorway is. Not read by this week's code.
- **`#define DOOR_SLAB_Y 1.5f`** The height of the slab's center above the floor.
- **`#define DOOR_RANGE 2.6f`** How near the player must be to use a door.
- **`typedef struct Door {`** Begins the type that describes one door.
- **`Vector3 center;`** The middle of the doorway, on the floor.
- **`int along_x;`** 1 if the door slides along X, 0 if along Z.
- **`float open;`** How open the door is now, from 0.0 to 1.0.
- **`int target;`** Where the door is heading: 0 for shut, 1 for open.
- **`} Door;`** Ends the type and names it `Door`.
- **The five declarations** Tell other files that `doors_init`, `door_toggle_near`, `doors_update`, `doors_collide` and `door_slab_pos` exist and how to call them.

### `door.c`

- **`#include "door.h"`** The file's own header, first.
- **`#include <raymath.h>`** For `Vector3Distance`.
- **`#include <math.h>`** For `fminf`.
- **`static const Door DOOR_START[] = {`** Begins a table, private to this file, that can never change.
- **The four rows** One door each: center, `along_x`, `open` 0.0, `target` 0. Two slide along Z, two along X.
- **`static Box door_box(Door door)`** Begins the function that gives a shut door's floor box.
- **`float ax = door.along_x ? DOOR_W / 2.0f : 0.25f;`** Half the box's X size: 1.25 if the door lies along X, else 0.25.
- **`float az = door.along_x ? 0.25f : DOOR_W / 2.0f;`** Half the box's Z size: the other way round.
- **`Box box = { ... };`** The box from the center less the half sizes to the center plus the half sizes.
- **`return box;`** Hands the box back.
- **`static void door_weigh(...)`** Begins the function that compares one door with the best so far.
- **`float d = Vector3Distance(doors[i].center, player);`** The straight-line distance from door `i` to the player.
- **`if (d < *best_dist) {`** Is this door closer than the best so far?
- **`*best_dist = d;`** If so, it is the new best distance.
- **`*best = i;`** And its index is the new best index.
- **`static int door_nearest(...)`** Begins the search for the nearest door in reach.
- **`int best = -1;`** No door found yet.
- **`float best_dist = DOOR_RANGE;`** A door must beat the reach to count.
- **`for (int i = 0; i < count; i++) {`** For every door.
- **`door_weigh(doors, i, player, &best, &best_dist);`** Weigh it, letting the helper change `best` and `best_dist`.
- **`return best;`** The winner's index, or -1.
- **`static void door_step(Door *door, float dt)`** Begins the function that slides one door for one frame.
- **`float goal = (float)door->target;`** The target as a float: 0.0 or 1.0.
- **`door->open += (goal - door->open) * fminf(1.0f, dt * 4.0f);`** Adds a fraction of the remaining gap to `open`. The fraction is `dt * 4`, never more than 1.
- **`void doors_init(Door doors[], int *count)`** Begins the function that sets the doors up.
- **`*count = (int)(sizeof(DOOR_START) / sizeof(DOOR_START[0]));`** The number of rows in the table: 4.
- **`for ... doors[i] = DOOR_START[i];`** Copies each row into the game's own array.
- **`int door_toggle_near(...)`** Begins the function the E key calls.
- **`int n = door_nearest(doors, count, player);`** Finds the nearest door in reach.
- **`if (n < 0) return 0;`** None in reach: do nothing and say so.
- **`doors[n].target = doors[n].target ? 0 : 1;`** Flips the target between 0 and 1.
- **`return 1;`** Says a door was toggled.
- **`void doors_update(...)`** Begins the once-a-frame update.
- **`for ... door_step(&doors[i], dt);`** Steps every door, by address so the real door changes.
- **`void doors_collide(...)`** Begins the collision with shut doors.
- **`if (doors[i].open < 0.5f) box_push(door_box(doors[i]), pos, radius);`** If the door is less than half open, push the player out of its box.
- **`Vector3 door_slab_pos(Door door)`** Begins the function that says where to draw the slab.
- **`float slide = door.open * DOOR_W;`** How far the slab has slid, from 0 to 2.5 m.
- **`float dx = door.along_x ? slide : 0.0f;`** The slide goes on X for an along-X door.
- **`float dz = door.along_x ? 0.0f : slide;`** Or on Z for the others.
- **`return (Vector3){ door.center.x + dx, DOOR_SLAB_Y, door.center.z + dz };`** The center, shifted by the slide, at slab height.

### `game.h`

- **`#include "door.h"` and `#include "player.h"`** The struct holds both types.
- **`Player player;`** The player.
- **`Door doors[DOOR_MAX];`** The game's own doors.
- **`int door_count;`** How many are in use.
- **`Model door_model;`** The one door model, drawn four times.
- **The three declarations** `game_start`, `game_run` and `game_stop`.

### `game.c`

- **`#include "game.h"` and `#include "world.h"`** The file's own header, then the level's.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 20: Doors");`** Opens the window.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`DisableCursor();`** Hides the pointer and keeps it in the window for mouse look.
- **`if (t->id == 0) return;`** No texture in this slot: leave.
- **`GenTextureMipmaps(t);`** Makes smaller copies of the texture for distance.
- **`SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);`** Picks the sharpest filtering for slanted views.
- **`for (int i = 0; i < model.materialCount; i++) {`** For every material of the model.
- **`for (int m = 0; m < 12; m++)`** For each of its 12 texture slots.
- **`game_crisp_tex(&model.materials[i].maps[m].texture);`** Sharpen that slot's texture.
- **`Model model = LoadModel(path);`** Reads the `.glb` file.
- **`game_crisp(model);`** Sharpens all its textures.
- **`model.materials[i].shader = world_textured_shader();`** Gives each material the level's shader.
- **`world_mute_metal(model);`** Gives each material that is not a metal the black metalness picture (Week 18).
- **`return model;`** Hands the finished model back.
- **`game->door_model = game_prop_model("assets/door.glb");`** Loads the door and keeps it.
- **`player_init(&game->player);`** Puts the player at the start.
- **`doors_init(game->doors, &game->door_count);`** Fills the doors and the count.
- **`player_turn(&game->player, dt);`** Aims the player.
- **`player_walk(&game->player, dt);`** Moves the player.
- **`world_collide(&game->player.position, PLAYER_RADIUS);`** Pushes the player out of walls.
- **`doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);`** Pushes the player out of shut doors.
- **`doors_update(game->doors, game->door_count, dt);`** Slides every door one step.
- **`if (!IsKeyPressed(KEY_E)) return;`** E did not go down this frame: leave.
- **`door_toggle_near(game->doors, game->door_count, game->player.position);`** Toggle the nearest door in reach.
- **`game_move(game, dt);` and `game_use(game);`** The update half of a frame.
- **`float angle = door.along_x ? 0.0f : 90.0f;`** No turn for an along-X door, a quarter turn for the others.
- **`DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the model at the slab's position, turned by `angle` about Y, full size, untinted.
- **`for ... game_draw_door(game, game->doors[i]);`** Draws every door.
- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`world_draw(camera);`** Draws the level.
- **`game_draw_doors(game);`** Draws the doors.
- **`EndMode3D();`** Ends 3D drawing.
- **`DrawText("Mouse aim, WASD move, E for doors", 20, 20, 18, GRAY);`** The one-line hint.
- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near black.
- **`game_draw_world(game, camera);` and `game_hud();`** The 3D scene, then the text.
- **`EndDrawing();`** Shows the frame.
- **`game_update(game, GetFrameTime());`** Updates with the seconds since the last frame.
- **`game_draw(game);`** Draws.
- **`game_open_window(); world_load(); game_make_models(game); game_reset(game);`** Start-up, in the order that works: window, level, door model, reset.
- **`while (!WindowShouldClose()) { game_frame(game); }`** The game loop.
- **`UnloadModel(game->door_model);`** Gives the door model back.
- **`world_unload();` and `CloseWindow();`** Gives the level back and closes the window.

### `main.c`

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
cp -R WEEK020 WEEK020dbg
cd WEEK020dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 20: Doors");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The game still runs every frame; you just do not see it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o doors
lldb ./doors
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK020dbg` folder when you are done.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = doors`game_frame + 16 at game.c:196:17, address = 0x00000001000011a4
(lldb) run
```

raylib prints its loading log, and then:

```
Process 77030 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000011a4 doors`game_frame(game=0x000000016fdfe488) at game.c:196:17
   193 	 */
   194 	static void game_frame(Game *game)
   195 	{
-> 196 	    game_update(game, GetFrameTime());
    	                ^
   197 	    game_draw(game);
   198 	}
   199 	
Target 0: (doors) stopped.
```

Everything is loaded and `game_reset` has run. No frame has been drawn yet.

**2. Look at what `doors_init` made.**

```
(lldb) frame variable game->door_count
(int) game->door_count = 4
(lldb) p game->doors[2]
(Door) {
  center = (x = 0, y = 0, z = -6.25)
  along_x = 1
  open = 0
  target = 0
}
```

Four doors, counted by `sizeof`. Door 2 is the third row of `DOOR_START`: the door between rooms A and B, shut, and meaning to stay shut.

**3. Where is the player?**

```
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
```

In the middle of room A, with the eye 1.7 m up. (The `1.70000005` is the nearest `float` to 1.7.) Door 2 is 6.25 m ahead.

> **Stop and predict:** `DOOR_RANGE` is 2.6. What will `door_nearest` return from here? What will `door_toggle_near` return?

**4. Reach for a door that is too far away.** LLDB can call your functions for you:

```
(lldb) p door_nearest(game->doors, game->door_count, game->player.position)
(int) -1
(lldb) p door_toggle_near(game->doors, game->door_count, game->player.position)
(int) 0
```

`-1`: no door in reach. So `door_toggle_near` took its early `return 0` and changed nothing. This is what happens when you press E in the middle of a room.

**5. Ask for the shut door's box.**

```
(lldb) p door_box(game->doors[2])
(Box)  (min_x = -1.25, min_z = -6.5, max_x = 1.25, max_z = -6)
```

2.5 m long in X and 0.5 m thick in Z: exactly the gap in the wall.

**6. Walk into the shut door.** Put the player 0.2 m in front of the box's near face, which is closer than the player's 0.35 m radius allows. Then run the collision by hand:

```
(lldb) expr game->player.position.z = -5.8f
(float) $0 = -5.80000019
(lldb) expr doors_collide(game->doors, game->door_count, &game->player.position, 0.35f)
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = -5.6500001)
```

`doors_collide` moved the player from z = -5.8 back to z = -5.65. That is the box's near face (-6.0) plus the radius (0.35). The shut door is solid.

**7. Now the door is in reach.**

```
(lldb) p door_nearest(game->doors, game->door_count, game->player.position)
(int) 2
```

Door 2, not -1. The player is 0.6 m from the door's center along the floor, well inside the reach.

**8. Let half a second of frames go by.** The first frame of a game has a `dt` of 0, and the time you spend typing at a breakpoint makes the next `dt` huge. To see ordinary frames, tell breakpoint 1 to ignore its next 30 hits:

```
(lldb) breakpoint modify --ignore-count 30 1
(lldb) continue
Process 77030 resuming
Process 77030 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
```

**9. Press E, by hand.**

```
(lldb) p door_toggle_near(game->doors, game->door_count, game->player.position)
(int) 1
(lldb) frame variable game->doors[2]
(Door) game->doors[2] = {
  center = (x = 0, y = 0, z = -6.25)
  along_x = 1
  open = 0
  target = 1
}
```

It returned 1. Look closely at the door: `target` is now 1, but `open` is still 0. Toggling only changes where the door is **heading**.

**10. Stop inside `door_step`, but only for the door that is moving.** A **condition** makes a breakpoint stop only when a test is true:

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name door_step --condition 'door->target == 1'
Breakpoint 2: where = doors`door_step + 12 at door.c:82:25, address = 0x00000001000027cc
(lldb) continue
Process 77030 resuming
Process 77030 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000027cc doors`door_step(door=0x000000016fdfe4cc, dt=0.0171703752) at door.c:82:25
   79  	 */
   80  	static void door_step(Door *door, float dt)
   81  	{
-> 82  	    float goal = (float)door->target;
    	                        ^
   83  	    door->open += (goal - door->open) * fminf(1.0f, dt * 4.0f);
   84  	}
   85  	
Target 0: (doors) stopped.
```

`door_step` runs four times a frame, once for each door. Without the condition you would stop on doors 0 and 1 first.

**11. Look at the arguments and at how you got here.**

```
(lldb) frame variable
(Door *) door = 0x000000016fdfe4cc
(float) dt = 0.0171703752
(float) goal = 0
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x00000001000027cc doors`door_step(door=0x000000016fdfe4cc, dt=0.0171703752) at door.c:82:25
     frame #1: 0x00000001000027a0 doors`doors_update(doors=0x000000016fdfe49c, count=4, dt=0.0171703752) at door.c:105:9
     frame #2: 0x0000000100001550 doors`game_move(game=0x000000016fdfe488, dt=0.0171703752) at game.c:100:5
     frame #3: 0x0000000100001434 doors`game_update(game=0x000000016fdfe488, dt=0.0171703752) at game.c:122:5
     frame #4: 0x00000001000011b8 doors`game_frame(game=0x000000016fdfe488) at game.c:196:5
     frame #5: 0x0000000100001184 doors`game_run(game=0x000000016fdfe488) at game.c:211:9
     frame #6: 0x0000000100001054 doors`main at main.c:22:5
     frame #7: 0x0000000198774f90 dyld`start + 6652
```

`dt` is 0.0172 seconds: one frame at about 60 a second. `goal` shows 0 only because its line has not run yet. The backtrace is the frame diagram from Part 7 of the notebook, read from the bottom up: `main`, `game_run`, `game_frame`, `game_update`, `game_move`, `doors_update`, `door_step`. And the same `dt` is handed down through four calls.

**12. Run the two lines of the animation.** After every `next`, `continue` and `finish`, LLDB prints where it stopped and a few lines of source. From here on those printouts are left out, and only the commands and the values are shown.

```
(lldb) next
(lldb) frame variable goal
(float) goal = 1
(lldb) next
(lldb) frame variable door->open
(float) door->open = 0.0686815009
```

The gap was 1 - 0 = 1. The fraction was `dt * 4` = 0.0171703752 × 4 = 0.0686815008. So `open` grew by exactly that. One frame, and the door has slid about 7% of the way.

**13. Watch three more frames.** `continue` runs to the next frame's `door_step` for this door. `finish` runs to the end of `door_step` and stops back in `doors_update`, where the door is `doors[2]`:

```
(lldb) continue
(lldb) finish
(lldb) frame variable doors[2].open
(float) doors[2].open = 0.251270056
(lldb) continue
(lldb) finish
(lldb) frame variable doors[2].open
(float) doors[2].open = 0.350076467
(lldb) continue
(lldb) finish
(lldb) frame variable doors[2].open
(float) doors[2].open = 0.442973077
```

Each `finish` also prints where it stopped. The `dt` for these three frames, read from those lines, was 0.0490, 0.0330 and 0.0357. They are longer than 0.0167 because every stop in the debugger takes time, and the game counts that time as part of the frame.

| Frame | `dt` | Fraction (`dt` × 4) | Gap before | `open` after |
| ----- | ---- | ------------------- | ---------- | ------------ |
| 1 | 0.0172 | 0.069 | 1.000 | 0.0687 |
| 2 | 0.0490 | 0.196 | 0.931 | 0.2513 |
| 3 | 0.0330 | 0.132 | 0.749 | 0.3501 |
| 4 | 0.0357 | 0.143 | 0.650 | 0.4430 |

Check one row yourself. Frame 3: 0.2513 + 0.749 × 0.132 = 0.350. The step depends on `dt`, so a slow frame moves the door further. That is how the door takes the same **time** to open on a fast Mac and on a slow one.

**14. Where is the slab drawn right now?**

```
(lldb) p door_slab_pos(doors[2])
(Vector3)  (x = 1.10743272, y = 1.5, z = -6.25)
```

x = 0.442973077 × 2.5 = 1.1074. The slab has slid 1.11 m along X. Y is `DOOR_SLAB_Y`. Z has not changed, because this door has `along_x` = 1.

**15. Skip ahead.** Let breakpoint 2 ignore its next 8 hits, which is 8 frames of this door:

```
(lldb) breakpoint modify --ignore-count 8 2
(lldb) continue
(lldb) finish
(lldb) frame variable doors[2].open
(float) doors[2].open = 0.820260763
```

These nine frames took `open` from 0.44 to 0.82, a gain of 0.38. The first four frames alone gained 0.44. The door is slowing down, just as the table in Part 6 of the notebook said it would.

**16. Skip a long way ahead.**

```
(lldb) breakpoint modify --ignore-count 150 2
(lldb) continue
(lldb) finish
(lldb) frame variable doors[2].open
(float) doors[2].open = 0.999999761
(lldb) p door_slab_pos(doors[2])
(Vector3)  (x = 2.49999952, y = 1.5, z = -6.25)
```

After 151 more frames `open` is 0.999999761. It is not exactly 1. A door that always covers a fraction of what is left never quite arrives. It does not matter: the slab is at x = 2.4999995, less than a thousandth of a millimeter from 2.5, and fully inside the wall.

**17. Walk into the open door.** Go up one frame to `game_move`, where `game` is in view, and repeat step 6:

```
(lldb) up
frame #1: 0x0000000100001550 doors`game_move(game=0x000000016fdfe488, dt=0.0248487499) at game.c:100:5
(lldb) expr game->player.position.z = -5.8f
(float) $1 = -5.80000019
(lldb) expr doors_collide(game->doors, game->door_count, &game->player.position, 0.35f)
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = -5.80000019)
```

In step 6 the same call pushed the player back to -5.65. This time z stays at -5.8. `open` is no longer less than 0.5, so `doors_collide` skipped the door. The way is clear.

**18. Stop the game and leave.**

```
(lldb) kill
Process 77030 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the game at once, and its hidden window with it.

You pressed E without a keyboard, walked without a window, and watched one `float` carry a steel door into a wall. A door is four numbers and two lines of arithmetic. Nothing was hidden.

---

Next: [Week 21](../WEEK021/WEEK021.md).
