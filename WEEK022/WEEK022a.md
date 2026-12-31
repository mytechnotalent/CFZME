# Week 22a: Every Line and Every Step in LLDB

This is the second notebook of [Week 22](WEEK022.md), *The Way Out: An Exit Pillar and Winning the Game*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will try the exit from across the map, try it with too few gears, walk into the solid pillar, watch its colour be chosen, press E without a keyboard, step through the one line that wins the game, and then watch the update refuse to run.

---

## The source code

The new code of the week is all in three files: `game.h`, `game.c` and `main.c`. The modules `box`, `world`, `player`, `door` and `item` are unchanged from Weeks 19, 20 and 21.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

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
    Model exit_model;      // The textured exit pillar, tinted by state.
    int won;               // One once the exit has been reached.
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

#include <raymath.h>

static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };

#define EXIT_RANGE 2.6f

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 22: The Way Out");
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
    game->exit_model = game_prop_model("assets/exit.glb");
}

static void game_reset_state(Game *game)
{
    game->won = 0;
}

static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    game_reset_state(game);
}

static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    world_collide(&game->player.position, PLAYER_RADIUS);
    doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);
    doors_update(game->doors, game->door_count, dt);
}

static void game_try_exit(Game *game)
{
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
    if (items_taken(game->items, game->item_count) < game->item_count) {
        return;
    }
    game->won = 1;
}

static void game_use(Game *game)
{
    if (!IsKeyPressed(KEY_E)) return;
    if (door_toggle_near(game->doors, game->door_count, game->player.position)) {
        return;
    }
    game_try_exit(game);
}

static void game_pickups(Game *game)
{
    items_collect(game->items, game->item_count, game->player.position);
}

static void game_update(Game *game, float dt)
{
    if (game->won) return;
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

static void game_draw_exit(Game *game)
{
    int open = items_taken(game->items, game->item_count) >= game->item_count;
    Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };
    DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f,
                (Vector3){ 1, 1, 1 }, color);
}

static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    game_draw_items(game);
    game_draw_exit(game);
    EndMode3D();
}

static void game_hud_win(void)
{
    const char *text = "YOU WIN";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80,
             (Color){ 46, 255, 138, 255 });
}

static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);
}

static void game_hud_end(Game *game)
{
    if (game->won) game_hud_win();
    if (!game->won) game_hud_play(game);
}

static void game_hud(Game *game)
{
    game_hud_end(game);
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
    UnloadModel(game->exit_model);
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

Lines that are new or changed this week are marked **(new)**.

### `game.h`

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif`** The header guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in `Model`.
- **`#include "door.h"`** Brings in `Door` and `DOOR_MAX`.
- **`#include "item.h"`** Brings in `Item` and `ITEM_MAX`.
- **`#include "player.h"`** Brings in `Player`.
- **`typedef struct Game {`** Begins the type that holds the whole game.
- **`Player player;`** Where the player is and the way they face.
- **`Door doors[DOOR_MAX];`** The game's own doors.
- **`int door_count;`** How many doors are in use: 4.
- **`Item items[ITEM_MAX];`** The game's own gears.
- **`int item_count;`** How many gears are in use: 3.
- **`Model door_model;`** The one door model, drawn four times.
- **`Model item_model;`** The one gear model, drawn up to three times.
- **`Model exit_model;`** (new) The pillar model, drawn once, in red or green.
- **`int won;`** (new) The game state: 0 while playing, 1 once the exit has been reached.
- **`} Game;`** Ends the type and names it `Game`.
- **`void game_start(Game *game);`** Declares the function that opens and loads everything.
- **`void game_run(Game *game);`** Declares the game loop.
- **`void game_stop(Game *game);`** Declares the function that unloads and closes.

### `game.c`

- **`#include "game.h"`** The file's own header, first.
- **`#include "world.h"`** For `world_load`, `world_collide`, `world_draw`, `world_textured_shader` and `world_unload`.
- **`#include <raymath.h>`** (new) For `Vector3Distance`.
- **`static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };`** (new) Where the pillar stands: the middle of room C, 1.5 m up. Private to this file, and it can never change.
- **`#define EXIT_RANGE 2.6f`** (new) How near the player must be to use the exit, in meters.
- **`static void game_open_window(void)`** Begins the function that opens the window.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 22: The Way Out");`** Opens the window, with this week's title.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`DisableCursor();`** Hides the pointer and keeps it in the window for mouse look.
- **`static void game_crisp_tex(Texture2D *t)`** Begins the function that sharpens one texture.
- **`if (t->id == 0) return;`** No texture in this slot: leave.
- **`GenTextureMipmaps(t);`** Makes smaller copies of the texture for distance.
- **`SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);`** Picks the sharpest filtering for slanted views.
- **`static void game_crisp(Model model)`** Begins the function that sharpens every texture of a model.
- **`for (int i = 0; i < model.materialCount; i++) {`** For every material of the model.
- **`for (int m = 0; m < 12; m++)`** For each of its 12 texture slots.
- **`game_crisp_tex(&model.materials[i].maps[m].texture);`** Sharpen that slot's texture.
- **`static Model game_prop_model(const char *path)`** Begins the function that loads any prop.
- **`Model model = LoadModel(path);`** Reads the `.glb` file.
- **`game_crisp(model);`** Sharpens all its textures.
- **`for (int i = 0; i < model.materialCount; i++)`** For every material.
- **`model.materials[i].shader = world_textured_shader();`** Give it the level's shader.
- **`world_mute_metal(model);`** Gives each material that is not a metal the black metalness picture (Week 18).
- **`return model;`** Hands the finished model back.
- **`static void game_make_models(Game *game)`** Begins the function that loads the props.
- **`game->door_model = game_prop_model("assets/door.glb");`** Loads the door.
- **`game->item_model = game_prop_model("assets/item.glb");`** Loads the gear.
- **`game->exit_model = game_prop_model("assets/exit.glb");`** (new) Loads the pillar.
- **`static void game_reset_state(Game *game)`** (new) Begins the function that says what a fresh game's state is.
- **`game->won = 0;`** (new) The game has not been won.
- **`static void game_reset(Game *game)`** Begins the function that puts everything back to the start.
- **`player_init(&game->player);`** Puts the player at the start.
- **`doors_init(game->doors, &game->door_count);`** Shuts the four doors.
- **`items_init(game->items, &game->item_count);`** Puts the three gears back.
- **`game_reset_state(game);`** (new) Clears the win flag.
- **`static void game_move(Game *game, float dt)`** Begins the function that moves the player.
- **`player_turn(&game->player, dt);`** Aims the player.
- **`player_walk(&game->player, dt);`** Walks the player.
- **`world_collide(&game->player.position, PLAYER_RADIUS);`** Pushes the player out of walls, crates, pedestals and the exit pillar.
- **`doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);`** Pushes the player out of shut doors.
- **`doors_update(game->doors, game->door_count, dt);`** Slides every door one step.
- **`static void game_try_exit(Game *game)`** (new) Begins the win condition.
- **`if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;`** (new) Further than 2.6 m from the exit: leave.
- **`if (items_taken(game->items, game->item_count) < game->item_count) {`** (new) Holding fewer gears than there are?
- **`return;`** (new) Then the exit is locked: leave. Week 23 adds a sound on the line above this one.
- **`}`** (new) Ends the locked case.
- **`game->won = 1;`** (new) In reach and holding everything: the game is won.
- **`static void game_use(Game *game)`** Begins the function for the E key.
- **`if (!IsKeyPressed(KEY_E)) return;`** E did not go down this frame: leave.
- **`if (door_toggle_near(game->doors, game->door_count, game->player.position)) {`** (new) Toggle the nearest door in reach, and ask: was there one?
- **`return;`** (new) There was. E has done its job: leave.
- **`}`** (new) Ends the door case.
- **`game_try_exit(game);`** (new) No door was in reach, so try the exit.
- **`static void game_pickups(Game *game)`** Begins the function that collects gears.
- **`items_collect(game->items, game->item_count, game->player.position);`** Collect a gear the player is standing on.
- **`static void game_update(Game *game, float dt)`** Begins the update half of a frame.
- **`if (game->won) return;`** (new) The game is over: change nothing.
- **`game_move(game, dt);`** Move.
- **`game_use(game);`** Use.
- **`game_pickups(game);`** Pick up.
- **`static void game_draw_door(Game *game, Door door)`** Begins the function that draws one door.
- **`float angle = door.along_x ? 0.0f : 90.0f;`** No turn for an along-X door, a quarter turn for the others.
- **`DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the door at its slab position, turned by `angle`, full size, untinted.
- **`static void game_draw_doors(Game *game)`** Begins the function that draws every door.
- **`for (int i = 0; i < game->door_count; i++) {`** For each door.
- **`game_draw_door(game, game->doors[i]);`** Draw it.
- **`static void game_draw_item(Game *game, Item item)`** Begins the function that draws one gear.
- **`DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 }, (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the gear at its position, turned 60 degrees for each second on the clock, untinted.
- **`static void game_draw_items(Game *game)`** Begins the function that draws the gears.
- **`for (int i = 0; i < game->item_count; i++) {`** For each gear.
- **`if (!game->items[i].taken) game_draw_item(game, game->items[i]);`** Draw it only if it has not been taken.
- **`static void game_draw_exit(Game *game)`** (new) Begins the function that draws the pillar.
- **`int open = items_taken(game->items, game->item_count) >= game->item_count;`** (new) 1 if the player holds every gear, else 0.
- **`Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };`** (new) Green if open, red if not.
- **`DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, color);`** (new) Draws the pillar at `EXIT_SPOT`, not turned, full size, multiplied by that colour.
- **`static void game_draw_world(Game *game, Camera3D camera)`** Begins the function that draws the 3D scene.
- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`world_draw(camera);`** Draws the level.
- **`game_draw_doors(game);`** Draws the doors.
- **`game_draw_items(game);`** Draws the gears.
- **`game_draw_exit(game);`** (new) Draws the pillar.
- **`EndMode3D();`** Ends 3D drawing.
- **`static void game_hud_win(void)`** (new) Begins the function that draws the win message.
- **`const char *text = "YOU WIN";`** (new) The message.
- **`int width = MeasureText(text, 80);`** (new) How many pixels wide it will be at size 80.
- **`DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 46, 255, 138, 255 });`** (new) Draws it centered, in bright green.
- **`static void game_hud_play(Game *game)`** Begins the function that draws the playing HUD.
- **`int have = items_taken(game->items, game->item_count);`** How many gears are held.
- **`DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);`** The count, top left.
- **`DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);`** The hint. Its last word is new.
- **`static void game_hud_end(Game *game)`** (new) Begins the function that picks the text for the state.
- **`if (game->won) game_hud_win();`** (new) Won: the big message.
- **`if (!game->won) game_hud_play(game);`** (new) Not won: the count and the hint.
- **`static void game_hud(Game *game)`** Begins the screen overlay.
- **`game_hud_end(game);`** (new) Draw the text for the state the game is in.
- **`static void game_draw(Game *game)`** Begins the draw half of a frame.
- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near black.
- **`game_draw_world(game, camera);`** The 3D scene.
- **`game_hud(game);`** The text on top.
- **`EndDrawing();`** Shows the frame.
- **`static void game_frame(Game *game)`** Begins one whole frame.
- **`game_update(game, GetFrameTime());`** Updates with the seconds since the last frame.
- **`game_draw(game);`** Draws.
- **`void game_start(Game *game)`** Begins the public start function.
- **`game_open_window();`** The window.
- **`world_load();`** The level.
- **`game_make_models(game);`** The props.
- **`game_reset(game);`** Everything to its starting value.
- **`void game_run(Game *game)`** Begins the public game loop.
- **`while (!WindowShouldClose()) {`** Until the window is closed.
- **`game_frame(game);`** Run a frame.
- **`static void game_drop_models(Game *game)`** Begins the function that gives the models back.
- **`UnloadModel(game->door_model);`** The door.
- **`UnloadModel(game->item_model);`** The gear.
- **`UnloadModel(game->exit_model);`** (new) The pillar.
- **`void game_stop(Game *game)`** Begins the public stop function.
- **`game_drop_models(game);`** The models.
- **`world_unload();`** The level.
- **`CloseWindow();`** The window.

### `main.c`

- **`#include "game.h"`** Brings in `Game` and the three game functions.
- **`int main(void)`** Begins the program.
- **`Game game;`** The one variable that holds the whole game. Not zeroed.
- **`ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));`** Steps from the program's folder into `../engine`, where the assets and shaders are.
- **`game_start(&game);`** Opens and loads everything, and resets.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Unloads and closes.
- **`return 0;`** Ends the program with success.

---

## How to open the program in LLDB

As in Week 20a, do not debug the real game: when it stops at a breakpoint its window freezes, still holding your mouse. Make a **debug copy** that keeps its window hidden and leaves the mouse alone.

From the `CFZME` folder, copy the week to a folder beside it, so that `../engine` and `../lib` still lead to the same places:

```
cp -R WEEK022 WEEK022dbg
cd WEEK022dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 22: The Way Out");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o escape
lldb ./escape
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK022dbg` folder when you are done.

> **Watch out:** the first time a program run by LLDB reads files in a folder such as Desktop or Documents, macOS may ask you whether to allow it. Click **Allow**. If the program seems to hang before the first breakpoint, look for that question behind your other windows.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = escape`game_frame + 16 at game.c:322:17, address = 0x000000010000122c
(lldb) run
```

raylib prints its loading log, and then:

```
Process 77070 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x000000010000122c escape`game_frame(game=0x000000016fdfe2e8) at game.c:322:17
   319 	 */
   320 	static void game_frame(Game *game)
   321 	{
-> 322 	    game_update(game, GetFrameTime());
    	                ^
   323 	    game_draw(game);
   324 	}
   325 	
Target 0: (escape) stopped.
```

Everything is loaded and `game_reset` has run. No frame has been drawn yet.

**2. Look at the game state.**

```
(lldb) frame variable game->won game->item_count
(int) game->won = 0
(int) game->item_count = 3
(lldb) p items_taken(game->items, game->item_count)
(int) 0
```

`won` is 0: `game_reset_state` wrote that. There are three gears and the player holds none. In the state machine, the game is in **PLAYING**.

**3. Where is the exit, and where is the player?**

```
(lldb) p EXIT_SPOT
(const Vector3)  (x = 12.5, y = 1.5, z = -12.5)
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
(lldb) p (float)Vector3Distance(game->player.position, EXIT_SPOT)
(float) 17.6788006
```

LLDB can print `EXIT_SPOT` by name because it is a real `static const`, and it says so: `const Vector3`. The player is in the middle of room A. The exit is 17.68 m away, corner to corner across the map. (The `(float)` in front of the call tells LLDB what type the function hands back. `Vector3Distance` lives in a header, and LLDB cannot always work that out for itself.)

> **Stop and predict:** `EXIT_RANGE` is 2.6. If E were pressed now and no door were in reach, what would `game_try_exit` do to `won`?

**4. Try the exit from across the map.** LLDB can call your functions for you:

```
(lldb) expr game_try_exit(game)
(lldb) p game->won
(int) 0
```

Nothing. 17.68 is more than 2.6, so the first guard clause returned at once.

**5. Go to the pillar.** Put the player 2 m in front of it, on the room A side:

```
(lldb) expr game->player.position = (Vector3){ 12.5f, 1.7f, -10.5f }
(Vector3) $0 = (x = 12.5, y = 1.70000005, z = -10.5)
(lldb) p (float)Vector3Distance(game->player.position, EXIT_SPOT)
(float) 2.00997519
```

Along the floor the player is exactly 2 m from the pillar's center. The distance is 2.00997519, a hair more than 2, because the eye is 0.2 m higher than `EXIT_SPOT`: the square root of (2 × 2 + 0.2 × 0.2) is 2.00998. It is well under 2.6. The exit is in reach.

**6. Is a door in reach from here?** This is the question `game_use` asks first:

```
(lldb) p door_toggle_near(game->doors, game->door_count, game->player.position)
(int) 0
```

0: no door in reach, and nothing was toggled. So a press of E here would fall through to `game_try_exit`.

**7. Try the exit with no gears.**

```
(lldb) expr game_try_exit(game)
(lldb) p game->won
(int) 0
```

Still 0. This time the first guard was passed and the **second** one returned: 0 gears is less than 3. The exit is locked.

**8. Walk into the pillar.** Put the player 0.175 m from the pillar's collision box, which is closer than the player's 0.35 m radius allows. Then run the world's collision by hand:

```
(lldb) expr game->player.position.z = -11.7f
(float) $1 = -11.6999998
(lldb) expr world_collide(&game->player.position, 0.35f)
(lldb) p game->player.position
(Vector3)  (x = 12.5, y = 1.70000005, z = -11.5249996)
```

`world_collide` moved the player from z = -11.7 back to z = -11.525. That is the box's near edge (-11.875) plus the radius (0.35). The pillar is solid, and the code that made it solid is the same `world_collide` you wrote in Week 19. The player is now 0.975 m from the pillar's center: as close as you can get.

**9. Stop where the pillar is drawn.**

```
(lldb) breakpoint set --name game_draw_exit
Breakpoint 2: where = escape`game_draw_exit + 16 at game.c:233:28, address = 0x000000010000197c
(lldb) continue
Process 77070 resuming
Process 77070 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x000000010000197c escape`game_draw_exit(game=0x000000016fdfe2e8) at game.c:233:28
   230 	 */
   231 	static void game_draw_exit(Game *game)
   232 	{
-> 233 	    int open = items_taken(game->items, game->item_count) >= game->item_count;
    	                           ^
   234 	    Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };
   235 	    DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f,
   236 	                (Vector3){ 1, 1, 1 }, color);
Target 0: (escape) stopped.
```

**10. Run the two lines that choose the colour.** After every `next`, `step` and `continue`, LLDB prints where it stopped and a few lines of source. From here on most of those printouts are left out, and only the commands and the values are shown.

```
(lldb) next
(lldb) next
(lldb) frame variable open color
(int) open = 0
(Color) color = (r = '\xff', g = 'F', b = '<', a = '\xff')
```

`open` is 0: zero gears is not at least three. But look at `color`. LLDB has printed letters, not numbers. Each field of a `Color` is an `unsigned char`: one byte. LLDB shows a byte as the **character** with that code. `'F'` is the character with code 70 and `'<'` is the character with code 60. `'\xff'` is hexadecimal FF, which is 255. To see plain numbers, ask for each field as an `int`:

```
(lldb) p (int)color.r
(int) 255
(lldb) p (int)color.g
(int) 70
(lldb) p (int)color.b
(int) 60
```

(255, 70, 60): the locked red. The conditional operator took its second branch.

**11. How did the program get here?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
   * frame #0: 0x00000001000019f0 escape`game_draw_exit(game=0x000000016fdfe2e8) at game.c:235:17
     frame #1: 0x0000000100001824 escape`game_draw_world(game=0x000000016fdfe2e8, camera=Camera3D @ 0x000000016fdfe214) at game.c:251:5
     frame #2: 0x00000001000015d0 escape`game_draw(game=0x000000016fdfe2e8) at game.c:310:5
     frame #3: 0x0000000100001248 escape`game_frame(game=0x000000016fdfe2e8) at game.c:323:5
     frame #4: 0x000000010000120c escape`game_run(game=0x000000016fdfe2e8) at game.c:337:9
     frame #5: 0x0000000100001054 escape`main at main.c:22:5
     frame #6: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom up: `main`, `game_run`, `game_frame`, `game_draw`, `game_draw_world`, `game_draw_exit`. This is the **draw** half of a frame. Every frame holds the same `game` address, `0x000000016fdfe2e8`: there is one `Game`, in `main`, and everyone is handed its address.

**12. Collect two gears, by hand.** Turn breakpoint 2 off for now, and set two `taken` values straight in memory:

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) expr game->items[0].taken = 1
(int) $2 = 1
(lldb) expr game->items[1].taken = 1
(int) $3 = 1
(lldb) p items_taken(game->items, game->item_count)
(int) 2
(lldb) expr game_try_exit(game)
(lldb) p game->won
(int) 0
```

Two of three. The player is standing right at the pillar, and the exit still says no. Two is less than three.

**13. Collect the third.**

```
(lldb) expr game->items[2].taken = 1
(int) $4 = 1
(lldb) p items_taken(game->items, game->item_count)
(int) 3
```

Three of three. Do not call `game_try_exit` by hand this time. Go through the real code, as a press of E would.

**14. Press E without a keyboard.** Stop in `game_use`, which runs every frame:

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name game_use
Breakpoint 3: where = escape`game_use + 16 at game.c:146:10, address = 0x000000010000167c
(lldb) continue
Process 77070 resuming
Process 77070 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x000000010000167c escape`game_use(game=0x000000016fdfe2e8) at game.c:146:10
   143 	 */
   144 	static void game_use(Game *game)
   145 	{
-> 146 	    if (!IsKeyPressed(KEY_E)) return;
    	         ^
   147 	    if (door_toggle_near(game->doors, game->door_count, game->player.position)) {
   148 	        return;
   149 	    }
Target 0: (escape) stopped.
```

The program is about to ask whether E was pressed. It was not: the window is hidden and nobody is at the keyboard. So the function is about to return. LLDB can move the program's "you are here" arrow to another line. Send it past both tests, straight to line 150:

```
(lldb) thread jump --line 150
warning: game.c:150 appears multiple times in this function, selecting the first location:
	escape`game_use + 84 at game.c:150:19
	escape`game_use + 88 at game.c:150:5
```

The warning is harmless: one line of C became more than one machine instruction, and LLDB picked the first. The program now stands at `game_try_exit(game);`, exactly where it would be if E had been pressed and no door had been in reach. You found in step 6 that no door is in reach from here, so this jump skips nothing that would have mattered.

> **Watch out:** `thread jump` skips code. Lines you jump over do not run. Use it only when you know what you are skipping, as here.

**15. Step into the win condition.**

```
(lldb) step
Process 77070 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100001728 escape`game_try_exit(game=0x000000016fdfe2e8) at game.c:132:25
   129 	 */
   130 	static void game_try_exit(Game *game)
   131 	{
-> 132 	    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
    	                        ^
   133 	    if (items_taken(game->items, game->item_count) < game->item_count) {
   134 	        return;
   135 	    }
Target 0: (escape) stopped.
```

`step` goes **into** the function that the line calls. You are at the first guard clause.

> **Stop and predict:** the player is 0.975 m from the pillar and holds 3 gears. After the next two `next` commands, which line will the arrow be on: 134 or 136?

**16. Pass both guards.** After each `next`, LLDB shows the line it stopped on. Those lines are:

```
(lldb) next
-> 133 	    if (items_taken(game->items, game->item_count) < game->item_count) {
(lldb) next
-> 136 	    game->won = 1;
(lldb) frame variable game->won
(int) game->won = 0
```

From 132 the arrow went to 133: the distance test did not return. From 133 it went to 136, **skipping line 134**, the `return` inside the braces: three is not less than three. The arrow now sits on the winning line, which has not run yet. `won` is still 0.

**17. Win the game.**

```
(lldb) next
   135 	    }
(lldb) frame variable game->won
(int) game->won = 1
```

One line, one `int`, 0 to 1. That is the whole transition from **PLAYING** to **WON**.

**18. Who called whom?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
   * frame #0: 0x00000001000017a8 escape`game_try_exit(game=0x000000016fdfe2e8) at game.c:137:1
     frame #1: 0x00000001000016c8 escape`game_use(game=0x000000016fdfe2e8) at game.c:150:5
     frame #2: 0x000000010000153c escape`game_update(game=0x000000016fdfe2e8, dt=1.63698792) at game.c:173:5
     frame #3: 0x0000000100001240 escape`game_frame(game=0x000000016fdfe2e8) at game.c:322:5
     frame #4: 0x000000010000120c escape`game_run(game=0x000000016fdfe2e8) at game.c:337:9
     frame #5: 0x0000000100001054 escape`main at main.c:22:5
     frame #6: 0x0000000198774f90 dyld`start + 6652
```

This is the **update** half of a frame: `main`, `game_run`, `game_frame`, `game_update`, `game_use`, `game_try_exit`. Compare it with the backtrace in step 11. The bottom four lines are the same. The two halves of a frame part company inside `game_frame`: line 322 for the update, line 323 for the draw. (A `dt` of 1.64 seconds is a very long frame. The game counts the time it spends stopped at a breakpoint as part of the frame, and typing the commands of steps 12 to 14 takes time.)

**19. Watch the next update refuse to run.**

```
(lldb) breakpoint disable 3
1 breakpoints disabled.
(lldb) breakpoint set --name game_update
Breakpoint 4: where = escape`game_update + 20 at game.c:171:9, address = 0x0000000100001514
(lldb) continue
Process 77070 resuming
Process 77070 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 4.1
       frame #0: 0x0000000100001514 escape`game_update(game=0x000000016fdfe2e8, dt=0.0640756637) at game.c:171:9
   168 	 */
   169 	static void game_update(Game *game, float dt)
   170 	{
-> 171 	    if (game->won) return;
    	        ^
   172 	    game_move(game, dt);
   173 	    game_use(game);
   174 	    game_pickups(game);
Target 0: (escape) stopped.
```

This is the very next frame. The arrow is on the new guard clause.

```
(lldb) next
-> 175 	}
(lldb) next
-> 323 	    game_draw(game);
```

From line 171 the arrow went straight to line 175, the closing brace. Lines 172, 173 and 174 were never touched: no move, no use, no pickups. The second `next` left the function and landed in `game_frame` on line 323, `game_draw(game);`. The update was skipped. The draw is about to run. That is the win state, seen one line at a time.

**20. See the colour chosen again.** Turn breakpoint 2 back on and run to the draw:

```
(lldb) breakpoint enable 2
1 breakpoints enabled.
(lldb) continue
(lldb) next
(lldb) next
(lldb) frame variable open
(int) open = 1
(lldb) p (int)color.r
(int) 60
(lldb) p (int)color.g
(int) 255
(lldb) p (int)color.b
(int) 150
```

`open` is 1, and the colour is (60, 255, 150): the open green. Compare step 10. The same two lines ran, on the same model, and gave the other colour, because the inventory changed. Nothing told the pillar to turn green.

| | Step 10 | Step 20 |
| --- | ------- | ------- |
| Gears held | 0 | 3 |
| `open` | 0 | 1 |
| `color` | (255, 70, 60) | (60, 255, 150) |
| What you would see | Figure 5 of the notebook | Figures 6 and 7 |

**21. Look up the stack from the draw.**

```
(lldb) up
frame #1: 0x0000000100001824 escape`game_draw_world(game=0x000000016fdfe2e8, camera=Camera3D @ 0x000000016fdfe214) at game.c:251:5
   248 	    world_draw(camera);
   249 	    game_draw_doors(game);
   250 	    game_draw_items(game);
-> 251 	    game_draw_exit(game);
    	    ^
   252 	    EndMode3D();
   253 	}
   254 	
(lldb) up
frame #2: 0x00000001000015d0 escape`game_draw(game=0x000000016fdfe2e8) at game.c:310:5
   307 	    Camera3D camera = player_camera(&game->player);
   308 	    BeginDrawing();
   309 	    ClearBackground((Color){ 8, 10, 14, 255 });
-> 310 	    game_draw_world(game, camera);
    	    ^
   311 	    game_hud(game);
   312 	    EndDrawing();
   313 	}
```

`up` moves one frame toward `main`. In `game_draw_world` the pillar is the last thing drawn before `EndMode3D`. In `game_draw` the very next line is `game_hud(game);`, which this frame will draw `YOU WIN`. The game is won, and it is still drawing.

**22. Start again.** Nothing in this week's game calls `game_reset` a second time. You can:

```
(lldb) expr game_reset(game)
(lldb) p game->won
(int) 0
(lldb) p items_taken(game->items, game->item_count)
(int) 0
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
```

`won` is 0, the gears are back, and the player is back in the middle of room A. One call took the state machine from **WON** back to **PLAYING**. That is the arrow the game itself does not have, and it is the whole answer to this week's "restart with R" exercise: the function already exists. It only needs a key.

**23. Stop the game and leave.**

```
(lldb) kill
Process 77070 exited with status = 9 (0x00000009) killed
(lldb) quit
```

**24. One more number.** The notebook said `YOU WIN` is 344 pixels wide at size 80. Here is where that came from: a second, short session with a breakpoint on `game_hud_end`.

```
(lldb) breakpoint set --name game_hud_end
(lldb) run
(lldb) p (int)MeasureText("YOU WIN", 80)
(int) 344
(lldb) p (int)GetScreenWidth()
(int) 1600
(lldb) p (int)GetScreenHeight()
(int) 900
(lldb) kill
(lldb) quit
```

The printouts of the breakpoint, the stop and the kill are left out. (1600 - 344) / 2 = 628, and 900 / 2 - 40 = 410. Those are the x and y that `game_hud_win` hands to `DrawText`.

You won a game without touching a key, by changing three `int`s and letting one line run. Then you watched a single `if` hold the whole world still. A game's ending is not magic. It is one flag, written once and read twice.

---

Next: [Week 23](../WEEK023/WEEK023.md).
