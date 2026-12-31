# Week 21a: Every Line and Every Step in LLDB

This is the second notebook of [Week 21](WEEK021.md), *Pieces to Collect: A Gear, a Pedestal and an Inventory*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will look at the three pieces in memory, reach for one that is too far away, step through `item_grab` as it collects a piece, watch the same function refuse to collect it twice, see `game_draw_items` skip the taken piece, and read the spin angle straight off the clock.

---

## The source code

The new code of the week is in five files. `box`, `world`, `player` and `door` are unchanged from Week 20.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `item.h`

```c
#ifndef ITEM_H
#define ITEM_H

#include <raylib.h>

#define ITEM_MAX 8
#define ITEM_RANGE 1.4f

typedef struct Item {
    Vector3 pos;  // Where the piece floats, in world space.
    int taken;    // One once the player has collected it.
} Item;

void items_init(Item items[], int *count);

int items_collect(Item items[], int count, Vector3 player);

int items_taken(Item items[], int count);

#endif
```

### `item.c`

```c
#include "item.h"

#include <raymath.h>

static const Item ITEM_START[] = {
    { { 0.0f, 1.25f, -3.0f }, 0 },   // over the plinth in room A
    { { 0.0f, 1.25f, -12.5f }, 0 },  // over the plinth in room B
    { { 12.5f, 1.25f, 0.0f }, 0 },   // over the plinth in room D
};

static int item_grab(Item *item, Vector3 player)
{
    if (item->taken) return 0;
    if (Vector3Distance(item->pos, player) > ITEM_RANGE) return 0;
    item->taken = 1;
    return 1;
}

void items_init(Item items[], int *count)
{
    *count = (int)(sizeof(ITEM_START) / sizeof(ITEM_START[0]));
    for (int i = 0; i < *count; i++) {
        items[i] = ITEM_START[i];
    }
}

int items_collect(Item items[], int count, Vector3 player)
{
    for (int i = 0; i < count; i++) {
        if (item_grab(&items[i], player)) return 1;
    }
    return 0;
}

int items_taken(Item items[], int count)
{
    int taken = 0;
    for (int i = 0; i < count; i++) {
        taken += items[i].taken;
    }
    return taken;
}
```

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "door.h"
#include "item.h"
#include "player.h"

typedef struct Game {
    Player player;         // Where the player is and the way they face.
    Door doors[DOOR_MAX];  // The sliding doors in the doorways.
    int door_count;        // How many doors are in use.
    Item items[ITEM_MAX];  // The inventory pieces to gather.
    int item_count;        // How many pieces are in use.
    Model door_model;      // The textured sliding blast-door leaf.
    Model item_model;      // The textured inventory gear.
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
    InitWindow(1600, 900, "C From Zero - Week 21: Pieces");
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
    game->item_model = game_prop_model("assets/item.glb");
}

static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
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

static void game_pickups(Game *game)
{
    items_collect(game->items, game->item_count, game->player.position);
}

static void game_update(Game *game, float dt)
{
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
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

static void game_draw_item(Game *game, Item item)
{
    DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 },
                (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);
}

static void game_draw_items(Game *game)
{
    for (int i = 0; i < game->item_count; i++) {
        if (!game->items[i].taken) game_draw_item(game, game->items[i]);
    }
}

static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    game_draw_items(game);
    EndMode3D();
}

static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, E for doors", 20, 54, 18, GRAY);
}

static void game_hud(Game *game)
{
    game_hud_play(game);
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
    UnloadModel(game->item_model);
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

### `item.h`

- **`#ifndef ITEM_H` / `#define ITEM_H` / `#endif`** The header guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in `Vector3`.
- **`#define ITEM_MAX 8`** The most pieces the game has room for.
- **`#define ITEM_RANGE 1.4f`** How near the player must be to collect a piece, in meters.
- **`typedef struct Item {`** Begins the type that describes one piece.
- **`Vector3 pos;`** Where the gear floats, in the level's coordinates.
- **`int taken;`** A flag: 0 while the piece waits, 1 once it is collected.
- **`} Item;`** Ends the type and names it `Item`.
- **`void items_init(Item items[], int *count);`** Declares the function that sets the pieces up.
- **`int items_collect(Item items[], int count, Vector3 player);`** Declares the function that collects a piece in reach.
- **`int items_taken(Item items[], int count);`** Declares the function that counts the collected pieces.

### `item.c`

- **`#include "item.h"`** The file's own header, first.
- **`#include <raymath.h>`** For `Vector3Distance`.
- **`static const Item ITEM_START[] = {`** Begins the start table, private to this file, that can never change.
- **`{ { 0.0f, 1.25f, -3.0f }, 0 },`** Piece 0: over the pedestal in room A, not taken.
- **`{ { 0.0f, 1.25f, -12.5f }, 0 },`** Piece 1: over the pedestal in the middle of room B, not taken.
- **`{ { 12.5f, 1.25f, 0.0f }, 0 },`** Piece 2: over the pedestal in the middle of room D, not taken.
- **`};`** Ends the table.
- **`static int item_grab(Item *item, Vector3 player)`** Begins the function that tries to collect one piece.
- **`if (item->taken) return 0;`** Already taken: nothing to do, say so.
- **`if (Vector3Distance(item->pos, player) > ITEM_RANGE) return 0;`** More than 1.4 m away: out of reach, say so.
- **`item->taken = 1;`** Mark the real piece, through the pointer, as taken.
- **`return 1;`** Says this call collected the piece.
- **`void items_init(Item items[], int *count)`** Begins the function that sets the pieces up.
- **`*count = (int)(sizeof(ITEM_START) / sizeof(ITEM_START[0]));`** The number of rows in the table: 3.
- **`for (int i = 0; i < *count; i++) {`** For every row.
- **`items[i] = ITEM_START[i];`** Copy the row into the game's own array.
- **`int items_collect(Item items[], int count, Vector3 player)`** Begins the function the game calls every frame.
- **`for (int i = 0; i < count; i++) {`** For every piece.
- **`if (item_grab(&items[i], player)) return 1;`** Try to collect it, by address. If that worked, stop and say so.
- **`return 0;`** No piece was collected this call.
- **`int items_taken(Item items[], int count)`** Begins the function that is the inventory.
- **`int taken = 0;`** The total starts at zero.
- **`for (int i = 0; i < count; i++) {`** For every piece.
- **`taken += items[i].taken;`** Add its flag: 1 if taken, 0 if not.
- **`return taken;`** The number of pieces collected.

### `game.h`

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif`** The header guard.
- **`#include <raylib.h>`** For `Model`.
- **`#include "door.h"`** For `Door` and `DOOR_MAX`.
- **`#include "item.h"`** New. For `Item` and `ITEM_MAX`.
- **`#include "player.h"`** For `Player`.
- **`typedef struct Game {`** Begins the type that holds the whole game.
- **`Player player;`** The player.
- **`Door doors[DOOR_MAX];`** The game's own doors.
- **`int door_count;`** How many doors are in use.
- **`Item items[ITEM_MAX];`** New. The game's own pieces.
- **`int item_count;`** New. How many pieces are in use.
- **`Model door_model;`** The one door model.
- **`Model item_model;`** New. The one gear model, drawn up to three times.
- **`} Game;`** Ends the type.
- **The three declarations** `game_start`, `game_run` and `game_stop`.

### `game.c`

- **`#include "game.h"` and `#include "world.h"`** The file's own header, then the level's.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 21: Pieces");`** Opens the window.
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
- **`for (int i = 0; i < model.materialCount; i++)`** For every material of the model.
- **`model.materials[i].shader = world_textured_shader();`** Give it the level's shader.
- **`world_mute_metal(model);`** Gives each material that is not a metal the black metalness picture (Week 18).
- **`return model;`** Hands the finished model back.
- **`game->door_model = game_prop_model("assets/door.glb");`** Loads the door and keeps it.
- **`game->item_model = game_prop_model("assets/item.glb");`** New. Loads the gear and keeps it.
- **`player_init(&game->player);`** Puts the player at the start.
- **`doors_init(game->doors, &game->door_count);`** Fills the doors and their count.
- **`items_init(game->items, &game->item_count);`** New. Fills the pieces and their count.
- **`player_turn(&game->player, dt);`** Aims the player.
- **`player_walk(&game->player, dt);`** Moves the player.
- **`world_collide(&game->player.position, PLAYER_RADIUS);`** Pushes the player out of walls, crates and pedestals.
- **`doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);`** Pushes the player out of shut doors.
- **`doors_update(game->doors, game->door_count, dt);`** Slides every door one step.
- **`if (!IsKeyPressed(KEY_E)) return;`** E did not go down this frame: leave.
- **`door_toggle_near(game->doors, game->door_count, game->player.position);`** Toggle the nearest door in reach.
- **`items_collect(game->items, game->item_count, game->player.position);`** New. Collect a waiting piece if the player is within reach of one.
- **`game_move(game, dt);`** The first third of the update: move.
- **`game_use(game);`** The second third: the E key.
- **`game_pickups(game);`** New. The last third: pick up.
- **`float angle = door.along_x ? 0.0f : 90.0f;`** No turn for an along-X door, a quarter turn for the others.
- **`DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the door at its slab position, turned by `angle` about Y.
- **`for (int i = 0; i < game->door_count; i++) {` and `game_draw_door(game, game->doors[i]);`** Draws every door.
- **`DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 }, (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);`** New. Draws the gear at the piece's position, turned about Y by 60 degrees for every second the game has run, full size, untinted.
- **`for (int i = 0; i < game->item_count; i++) {`** New. For every piece.
- **`if (!game->items[i].taken) game_draw_item(game, game->items[i]);`** New. Draw it only if it has not been taken.
- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`world_draw(camera);`** Draws the level.
- **`game_draw_doors(game);`** Draws the doors.
- **`game_draw_items(game);`** New. Draws the waiting gears.
- **`EndMode3D();`** Ends 3D drawing.
- **`int have = items_taken(game->items, game->item_count);`** New. Asks the inventory how many pieces are collected.
- **`DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);`** New. Builds the text, such as `Pieces: 1 / 3`, and draws it in white at the top left, 24 pixels tall.
- **`DrawText("Mouse aim, WASD move, E for doors", 20, 54, 18, GRAY);`** The hint from last week, moved down to make room.
- **`game_hud_play(game);`** New. The whole HUD, for now, is the playing HUD.
- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near black.
- **`game_draw_world(game, camera);`** The 3D scene.
- **`game_hud(game);`** The text on top. It now takes the game.
- **`EndDrawing();`** Shows the frame.
- **`game_update(game, GetFrameTime());`** Updates with the seconds since the last frame.
- **`game_draw(game);`** Draws.
- **`game_open_window(); world_load(); game_make_models(game); game_reset(game);`** Start-up, in the order that works: window, level, models, reset.
- **`while (!WindowShouldClose()) { game_frame(game); }`** The game loop.
- **`UnloadModel(game->door_model);`** Gives the door model back.
- **`UnloadModel(game->item_model);`** New. Gives the gear model back.
- **`game_drop_models(game); world_unload(); CloseWindow();`** Gives back the models, then the level, then closes the window.

### `main.c`

- **`#include "game.h"`** The one include `main` needs.
- **`Game game;`** The one variable that holds the whole game.
- **`ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));`** Steps from the program's folder into `../engine`, where the assets and shaders are.
- **`game_start(&game);`** Opens and loads everything.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Unloads and closes.
- **`return 0;`** Ends the program with success.

---

## How to open the program in LLDB

As in Week 20a, make a **debug copy** of the week that keeps its window hidden and leaves the mouse alone. You are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the week to a folder beside it, so that `../engine` and `../lib` still lead to the same places:

```
cp -R WEEK021 WEEK021dbg
cd WEEK021dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 21: Pieces");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o pieces
lldb ./pieces
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK021dbg` folder when you are done.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = pieces`game_frame + 16 at game.c:247:17, address = 0x00000001000011f4
(lldb) run
```

raylib prints its loading log, and then:

```
Process 77042 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000011f4 pieces`game_frame(game=0x000000016fdfe378) at game.c:247:17
   244 	 */
   245 	static void game_frame(Game *game)
   246 	{
-> 247 	    game_update(game, GetFrameTime());
    	                ^
   248 	    game_draw(game);
   249 	}
   250 	
Target 0: (pieces) stopped.
```

Everything is loaded and `game_reset` has run. No frame has been drawn yet.

**2. Look at what `items_init` made.**

```
(lldb) frame variable game->item_count
(int) game->item_count = 3
(lldb) p game->items[0]
(Item) {
  pos = (x = 0, y = 1.25, z = -3)
  taken = 0
}
(lldb) p game->items[1]
(Item) {
  pos = (x = 0, y = 1.25, z = -12.5)
  taken = 0
}
(lldb) p game->items[2]
(Item) {
  pos = (x = 12.5, y = 1.25, z = 0)
  taken = 0
}
```

Three pieces, counted by `sizeof`. They are the three rows of `ITEM_START`, copied into the game's own array. All are waiting.

**3. Look past the end.** The array has room for `ITEM_MAX`, which is 8. What is in the fourth place?

```
(lldb) p game->items[3]
(Item) {
  pos = (x = -1.6455006E+34, y = 1.40129846E-45, z = 1.35936279E-35)
  taken = 2
}
```

Garbage. `items_init` filled three places and left the other five as they were, holding whatever was in that memory before. A `taken` of 2 is not even a legal flag. Your numbers here will be different from these. This is why every loop in `item.c` runs to `count` and never to `ITEM_MAX`: the count is the fence between the real pieces and the garbage.

**4. Where is the player, and what is in the inventory?**

```
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
(lldb) p items_taken(game->items, game->item_count)
(int) 0
```

In the middle of room A, with the eye 1.7 m up. LLDB called `items_taken` for you, and the sum of three zero flags is 0.

> **Stop and predict:** piece 0 is at (0, 1.25, -3). The eye is at (0, 1.7, 0). `ITEM_RANGE` is 1.4. Will `items_collect` take the piece from here?

**5. Reach for a piece that is too far away.**

```
(lldb) p (float)Vector3Distance(game->items[0].pos, game->player.position)
(float) 3.03356242
(lldb) p items_collect(game->items, game->item_count, game->player.position)
(int) 0
```

The distance is 3.03 m: three meters along the floor and 0.45 m down, and the square root of (3 × 3 + 0.45 × 0.45) is 3.03. That is more than 1.4, so `items_collect` returned 0 and changed nothing. This is what happens on almost every frame of the game.

The `(float)` in front of the call is for LLDB. `Vector3Distance` is a small function that lives inside `raymath.h`, and the debugger cannot see what type it hands back, so you tell it.

**6. Walk up to the pedestal.** Put the player where the pedestal would stop them: its near face is at z = -2.5, and the player's radius is 0.35, so z = -2.15.

```
(lldb) expr game->player.position.z = -2.15f
(float) $0 = -2.1500001
(lldb) p (float)Vector3Distance(game->items[0].pos, game->player.position)
(float) 0.961769163
```

Now the distance is 0.96 m: 0.85 m along the floor and 0.45 m down. That is inside the reach.

**7. Let the game collect it, and stop inside `item_grab`.** Breakpoint 1 has done its job, so switch it off.

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name item_grab
Breakpoint 2: where = pieces`item_grab + 28 at item.c:30:9, address = 0x0000000100002ef0
(lldb) continue
Process 77042 resuming
Process 77042 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100002ef0 pieces`item_grab(item=0x000000016fdfe450, player=(x = 0, y = 1.70000005, z = -2.1500001)) at item.c:30:9
   27  	 */
   28  	static int item_grab(Item *item, Vector3 player)
   29  	{
-> 30  	    if (item->taken) return 0;
    	        ^
   31  	    if (Vector3Distance(item->pos, player) > ITEM_RANGE) return 0;
   32  	    item->taken = 1;
   33  	    return 1;
Target 0: (pieces) stopped.
```

You did not call anything this time. The game's own first frame reached `item_grab` by itself.

**8. Look at the arguments and at how you got here.**

```
(lldb) frame variable
(Item *) item = 0x000000016fdfe450
(Vector3) player = (x = 0, y = 1.70000005, z = -2.1500001)
(lldb) p *item
(Item) {
  pos = (x = 0, y = 1.25, z = -3)
  taken = 0
}
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x0000000100002ef0 pieces`item_grab(item=0x000000016fdfe450, player=(x = 0, y = 1.70000005, z = -2.1500001)) at item.c:30:9
     frame #1: 0x0000000100002e94 pieces`items_collect(items=0x000000016fdfe450, count=3, player=(x = 0, y = 1.70000005, z = -2.1500001)) at item.c:47:13
     frame #2: 0x0000000100001670 pieces`game_pickups(game=0x000000016fdfe378) at game.c:123:5
     frame #3: 0x00000001000014c0 pieces`game_update(game=0x000000016fdfe378, dt=0) at game.c:136:5
     frame #4: 0x0000000100001208 pieces`game_frame(game=0x000000016fdfe378) at game.c:247:5
     frame #5: 0x00000001000011d4 pieces`game_run(game=0x000000016fdfe378) at game.c:262:9
     frame #6: 0x0000000100001054 pieces`main at main.c:22:5
     frame #7: 0x0000000198774f90 dyld`start + 6652
```

`item` is a pointer, and `*item` is the piece it points at: piece 0, still waiting. Look at two addresses in the backtrace. `items` in frame 1 is `0x000000016fdfe450`, and `item` in frame 0 is the same number. The address of the whole array is the address of its first piece.

The backtrace is the frame diagram from Part 7 of the notebook, read from the bottom up: `main`, `game_run`, `game_frame`, `game_update`, `game_pickups`, `items_collect`, `item_grab`. And `dt=0` in frame 3 tells you this is the very first frame of the game.

**9. Step through the two guards and the pickup.** After every `next`, LLDB prints where it stopped and a few lines of source. From here on those printouts are left out, and only the commands, the line reached and the values are shown.

```
(lldb) next
-> 31  	    if (Vector3Distance(item->pos, player) > ITEM_RANGE) return 0;
(lldb) next
-> 32  	    item->taken = 1;
(lldb) next
-> 33  	    return 1;
(lldb) frame variable item->taken
(int) item->taken = 1
```

Line 30 was the first guard: `taken` was 0, so it did not return. Line 31 was the second guard: 0.96 is not more than 1.4, so it did not return either. Line 32 set the flag. That one assignment is the pickup.

**10. Follow the 1 back up.** `finish` runs to the end of the current function and shows what it returned:

```
(lldb) finish
Return value: (int) $1 = 1
-> 47  	        if (item_grab(&items[i], player)) return 1;
(lldb) finish
Return value: (int) $2 = 1
-> 124 	}
```

`item_grab` returned 1 to `items_collect`. `items_collect` saw the 1, returned 1 itself without trying pieces 1 and 2, and you are back at the closing brace of `game_pickups`. This week that 1 is thrown away there. In Week 23 it will play a sound.

**11. Check the piece and the inventory.**

```
(lldb) p game->items[0]
(Item) {
  pos = (x = 0, y = 1.25, z = -3)
  taken = 1
}
(lldb) p items_taken(game->items, game->item_count)
(int) 1
```

The position has not changed. Only the flag has. And the inventory, asked again, now says 1. Nothing added 1 to a counter: `items_taken` simply added the flags again and got a different sum.

**12. The next frame: the piece cannot be taken twice.** The player has not moved, so they are still in reach.

```
(lldb) continue
-> 30  	    if (item->taken) return 0;
(lldb) next
-> 34  	}
(lldb) finish
Return value: (int) $3 = 0
```

This is the second frame, and `item_grab` is looking at piece 0 again. This time one `next` jumped from line 30 straight to the closing brace on line 34. The first guard fired: `taken` is 1, so the function returned 0 without measuring anything.

**13. The same frame: piece 1 is too far away.**

```
(lldb) continue
-> 30  	    if (item->taken) return 0;
(lldb) p *item
(Item) {
  pos = (x = 0, y = 1.25, z = -12.5)
  taken = 0
}
(lldb) next
-> 31  	    if (Vector3Distance(item->pos, player) > ITEM_RANGE) return 0;
(lldb) next
-> 34  	}
(lldb) finish
Return value: (int) $4 = 0
```

Because piece 0 returned 0, the loop in `items_collect` went on to piece 1. Its `taken` is 0, so it passed line 30 and reached line 31. There the second guard fired: the piece is more than ten meters away. You have now watched each of the two guards do its job.

**14. Stop in the drawing code.**

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) breakpoint set --name game_draw_item
Breakpoint 3: where = pieces`game_draw_item + 28 at game.c:172:17, address = 0x0000000100001964
(lldb) continue
Process 77042 resuming
Process 77042 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x0000000100001964 pieces`game_draw_item(game=0x000000016fdfe378, item=Item @ 0x000000016fdfe190) at game.c:172:17
   169 	 */
   170 	static void game_draw_item(Game *game, Item item)
   171 	{
-> 172 	    DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 },
    	                ^
   173 	                (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);
   174 	}
   175 	
Target 0: (pieces) stopped.
```

> **Stop and predict:** this is the first time `game_draw_item` has been called since you set the breakpoint. Which piece is it about to draw?

**15. See which pieces are drawn.**

```
(lldb) frame variable item
(Item) item = {
  pos = (x = 0, y = 1.25, z = -12.5)
  taken = 0
}
(lldb) continue
(lldb) frame variable item
(Item) item = {
  pos = (x = 12.5, y = 1.25, z = 0)
  taken = 0
}
(lldb) continue
(lldb) frame variable item
(Item) item = {
  pos = (x = 0, y = 1.25, z = -12.5)
  taken = 0
}
```

The first stop is piece **1**, not piece 0. `game_draw_items` tested piece 0, found its flag set, and never called `game_draw_item` for it. The second stop is piece 2. The third stop is piece 1 again: that is the next frame. Two draws a frame, where there were three before. The taken gear is not hidden or deleted. It is simply never drawn.

**16. Collect another piece from a distance.** Go up one frame to `game_draw_items`, where `game` is in view. LLDB can hand a function a position you make up on the spot. Use a point 0.85 m in front of the pedestal in room B:

```
(lldb) up
frame #1: 0x0000000100001804 pieces`game_draw_items(game=0x000000016fdfe378) at game.c:184:36
   181 	static void game_draw_items(Game *game)
   182 	{
   183 	    for (int i = 0; i < game->item_count; i++) {
-> 184 	        if (!game->items[i].taken) game_draw_item(game, game->items[i]);
    	                                   ^
   185 	    }
   186 	}
   187 	
(lldb) p items_collect(game->items, game->item_count, (Vector3){ 0.0f, 1.7f, -11.65f })
(int) 1
(lldb) p items_taken(game->items, game->item_count)
(int) 2
(lldb) p items_collect(game->items, game->item_count, (Vector3){ 0.0f, 1.7f, -11.65f })
(int) 0
(lldb) p game->items[1]
(Item) {
  pos = (x = 0, y = 1.25, z = -12.5)
  taken = 1
}
```

The first call returned 1 and the inventory went to 2. The very same call again returned 0: there is nothing left to take from that spot. `items_collect` does not care where the position comes from. It was the real player in step 7, and a made-up point here. That is what makes a small function with plain arguments easy to test.

**17. Stop the game.**

```
(lldb) kill
Process 77042 exited with status = 9 (0x00000009) killed
(lldb) quit
```

**18. One more short session: read the spin off the clock.** Open the debug copy again with `lldb ./pieces`. This time stop in `game_draw_item` straight away, and ask for the time and for the angle that line 173 is about to work out:

```
(lldb) breakpoint set --name game_draw_item
(lldb) run
(lldb) p ((double(*)(void))GetTime)()
(double) 1.4981185833333333
(lldb) p (float)((double(*)(void))GetTime)() * 60.0f
(float) 90.44944
```

The window has been open for 1.498 seconds, and the angle is 90.4 degrees: the gear is edge on. (The two numbers are a few thousandths of a second apart, because time went by between your two commands.)

> **Look deeper:** the odd-looking `(double(*)(void))` is for LLDB only. raylib was built without debug information, so the debugger does not know what `GetTime` returns. The cast tells it: "treat `GetTime` as a function that takes nothing and returns a `double`". Without it LLDB guesses wrong and prints nonsense. Type it exactly as shown.

**19. Let 40 frames go by and ask again.** No piece is taken in this session, so `game_draw_item` is hit three times a frame. Ignoring the next 119 hits lands you on the first piece, 40 frames later:

```
(lldb) breakpoint modify --ignore-count 119 1
(lldb) continue
(lldb) p ((double(*)(void))GetTime)()
(double) 2.3906220416666666
(lldb) p (float)((double(*)(void))GetTime)() * 60.0f
(float) 143.956833
```

| | Time | Angle |
| - | ---- | ----- |
| First stop | 1.498 s | 90.4° |
| 40 frames later | 2.391 s | 144.0° |
| Difference | 0.893 s | 53.6° |

Check it: 53.6 degrees in 0.893 seconds is 60 degrees a second, just as the `60.0f` says. The 40 frames took 0.89 seconds and not the 0.67 you would expect at 60 frames a second, because a debugger slows a program down. The gear did not care. It turned by the **time** that passed, not by the number of frames.

**20. Stop the game and leave.**

```
(lldb) kill
(lldb) quit
```

You picked up a gear without a keyboard, watched two guards each turn a pickup away, saw a taken piece go undrawn, and read a spin straight off the clock. A piece is a position and a flag. Nothing was hidden.

---

Next: [Week 22](../WEEK022/WEEK022.md).
