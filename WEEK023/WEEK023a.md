# Week 23a: Every Line and Every Step in LLDB

This is the second notebook of [Week 23](WEEK023.md), *Sound: Footsteps, Doors and a Win Fanfare*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will look inside a loaded `Sound`, walk two meters without a keyboard and catch the footstep, stop the game inside `PlaySound` to see who called it, hear the exit refuse you, and win, all without listening to a single sound.

---

## The source code

The code of the week is in five files. `box`, `world`, `player`, `door` and `item` are unchanged from Week 22.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `sfx.h`

```c
#ifndef SFX_H
#define SFX_H

#include <raylib.h>

typedef struct Sfx {
    Sound pickup;     // A piece of inventory is collected.
    Sound door;       // A door slides open or shut.
    Sound locked;     // The exit is tried before the inventory is full.
    Sound step;       // A footstep while the player walks.
    Sound win;        // The level is won.
    Sound shotgun;    // The shotgun fires.
    Sound explosion;  // A drone bursts into fire.
} Sfx;

void sfx_load(Sfx *sfx);

void sfx_unload(Sfx *sfx);

#endif 
```

### `sfx.c`

```c
#include "sfx.h"

void sfx_load(Sfx *sfx)
{
    InitAudioDevice();
    sfx->pickup = LoadSound("assets/sounds/pickup.wav");
    sfx->door = LoadSound("assets/sounds/door.wav");
    sfx->locked = LoadSound("assets/sounds/locked.wav");
    sfx->step = LoadSound("assets/sounds/step.wav");
    sfx->win = LoadSound("assets/sounds/win.wav");
    sfx->shotgun = LoadSound("assets/sounds/shotgun.wav");
    sfx->explosion = LoadSound("assets/sounds/explosion.wav");
}

void sfx_unload(Sfx *sfx)
{
    UnloadSound(sfx->pickup);
    UnloadSound(sfx->door);
    UnloadSound(sfx->locked);
    UnloadSound(sfx->step);
    UnloadSound(sfx->win);
    UnloadSound(sfx->shotgun);
    UnloadSound(sfx->explosion);
    CloseAudioDevice();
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
#include "sfx.h"

typedef struct Game {
    Player player;         // Where the player is and the way they face.
    Door doors[DOOR_MAX];  // The sliding doors in the doorways.
    int door_count;        // How many doors are in use.
    Item items[ITEM_MAX];  // The inventory pieces to gather.
    int item_count;        // How many pieces are in use.
    Model door_model;      // The textured sliding blast-door leaf.
    Model item_model;      // The textured inventory gear.
    Model exit_model;      // The textured exit pillar, tinted by state.
    Sfx sfx;               // The sound effects.
    int won;               // One once the exit has been reached.
    float step_walked;     // Distance walked since the last footstep sound.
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

#define STEP_STRIDE 1.8f

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 23: Sound");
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
    game->step_walked = 0.0f;
}

static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    game_reset_state(game);
}

static void game_footsteps(Game *game, float moved)
{
    game->step_walked += moved;
    if (game->step_walked < STEP_STRIDE) return;
    game->step_walked = 0.0f;
    PlaySound(game->sfx.step);
}

static void game_move(Game *game, float dt)
{
    Vector3 was = game->player.position;
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    world_collide(&game->player.position, PLAYER_RADIUS);
    doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);
    doors_update(game->doors, game->door_count, dt);
    game_footsteps(game, Vector3Distance(was, game->player.position));
}

static void game_try_exit(Game *game)
{
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
    if (items_taken(game->items, game->item_count) < game->item_count) {
        PlaySound(game->sfx.locked);
        return;
    }
    game->won = 1;
    PlaySound(game->sfx.win);
}

static void game_use(Game *game)
{
    if (!IsKeyPressed(KEY_E)) return;
    if (door_toggle_near(game->doors, game->door_count, game->player.position)) {
        PlaySound(game->sfx.door);
        return;
    }
    game_try_exit(game);
}

static void game_pickups(Game *game)
{
    if (items_collect(game->items, game->item_count, game->player.position)) {
        PlaySound(game->sfx.pickup);
    }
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
    sfx_load(&game->sfx);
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
    sfx_unload(&game->sfx);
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

Lines that are new this week are marked **(new)**.

### `sfx.h`

- **`#ifndef SFX_H` / `#define SFX_H` / `#endif`** The header guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in the `Sound` type.
- **`typedef struct Sfx {`** Begins the type that holds every sound of the game.
- **`Sound pickup;`** The sound for collecting a piece.
- **`Sound door;`** The sound for a door that starts to slide.
- **`Sound locked;`** The sound for trying the exit too early.
- **`Sound step;`** The sound of one footstep.
- **`Sound win;`** The sound for winning.
- **`Sound shotgun;`** The shotgun's sound. Loaded, and not played until Week 27.
- **`Sound explosion;`** The explosion's sound. Loaded, and not played until Week 28.
- **`} Sfx;`** Ends the type and names it `Sfx`.
- **`void sfx_load(Sfx *sfx);`** Tells other files that `sfx_load` exists and takes a pointer to the set of sounds to fill.
- **`void sfx_unload(Sfx *sfx);`** Tells other files that `sfx_unload` exists and takes a pointer to the set of sounds to free.

### `sfx.c`

- **`#include "sfx.h"`** The file's own header, first.
- **`void sfx_load(Sfx *sfx)`** Begins the function that gets sound ready.
- **`InitAudioDevice();`** Opens the Mac's sound output. It must come before any `LoadSound`.
- **`sfx->pickup = LoadSound("assets/sounds/pickup.wav");`** Reads `pickup.wav` into memory and keeps the `Sound` in the `pickup` field.
- **`sfx->door = LoadSound("assets/sounds/door.wav");`** The same for the door.
- **`sfx->locked = LoadSound("assets/sounds/locked.wav");`** The same for the locked buzz.
- **`sfx->step = LoadSound("assets/sounds/step.wav");`** The same for the footstep.
- **`sfx->win = LoadSound("assets/sounds/win.wav");`** The same for the fanfare.
- **`sfx->shotgun = LoadSound("assets/sounds/shotgun.wav");`** The same for the shotgun, which waits for Week 27.
- **`sfx->explosion = LoadSound("assets/sounds/explosion.wav");`** The same for the explosion, which waits for Week 28.
- **`void sfx_unload(Sfx *sfx)`** Begins the function that gives everything back.
- **The seven `UnloadSound(sfx->...);` lines** Free the memory of each sound, in the order they were loaded.
- **`CloseAudioDevice();`** Closes the sound output, last, after every sound that used it is gone.

### `game.h`

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif`** The header guard.
- **`#include <raylib.h>`** For `Model`.
- **`#include "door.h"`** For `Door` and `DOOR_MAX`.
- **`#include "item.h"`** For `Item` and `ITEM_MAX`.
- **`#include "player.h"`** For `Player`.
- **`#include "sfx.h"`** **(new)** For `Sfx`.
- **`typedef struct Game {`** Begins the type that holds the whole game.
- **`Player player;`** The player.
- **`Door doors[DOOR_MAX];`** Room for eight doors.
- **`int door_count;`** How many doors are in use: four.
- **`Item items[ITEM_MAX];`** Room for eight pieces.
- **`int item_count;`** How many pieces are in use: three.
- **`Model door_model;`** The door's shape and textures.
- **`Model item_model;`** The gear's shape and textures.
- **`Model exit_model;`** The exit pillar's shape and textures.
- **`Sfx sfx;`** **(new)** All seven sounds.
- **`int won;`** 1 once the exit has been reached.
- **`float step_walked;`** **(new)** Meters walked since the last footstep sound.
- **`} Game;`** Ends the type and names it `Game`.
- **The three declarations** `game_start`, `game_run` and `game_stop`: begin, loop, end.

### `game.c`

- **`#include "game.h"`** The file's own header, first.
- **`#include "world.h"`** For `world_load`, `world_draw`, `world_collide`, `world_textured_shader` and `world_unload`.
- **`#include <raymath.h>`** For `Vector3Distance`.
- **`static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };`** Where the exit pillar stands.
- **`#define EXIT_RANGE 2.6f`** How near you must be to use the exit.
- **`#define STEP_STRIDE 1.8f`** **(new)** How many meters lie between two footstep sounds.
- **`static void game_open_window(void)`** Begins the function that opens the window.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 23: Sound");`** Opens the window with this week's title.
- **`SetTargetFPS(60);`** Asks for sixty frames a second.
- **`DisableCursor();`** Hides the pointer and keeps it in the window.
- **`static void game_crisp_tex(Texture2D *t)`** Begins the function that sharpens one texture.
- **`if (t->id == 0) return;`** No texture in this slot: leave.
- **`GenTextureMipmaps(t);`** Makes smaller copies for use at a distance.
- **`SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);`** Picks the best blending between them.
- **`static void game_crisp(Model model)`** Begins the function that sharpens every texture of a model.
- **`for (int i = 0; i < model.materialCount; i++) {`** For every material.
- **`for (int m = 0; m < 12; m++)`** For each of its 12 texture slots.
- **`game_crisp_tex(&model.materials[i].maps[m].texture);`** Sharpen that slot's texture.
- **`static Model game_prop_model(const char *path)`** Begins the function that loads one prop.
- **`Model model = LoadModel(path);`** Reads the `.glb` file.
- **`game_crisp(model);`** Sharpens its textures.
- **`for ... model.materials[i].shader = world_textured_shader();`** Gives every material the level's shader.
- **`world_mute_metal(model);`** Gives each material that is not a metal the black metalness picture (Week 18).
- **`return model;`** Hands the model back.
- **`static void game_make_models(Game *game)`** Begins the function that loads the three props.
- **`game->door_model = game_prop_model("assets/door.glb");`** The door.
- **`game->item_model = game_prop_model("assets/item.glb");`** The gear.
- **`game->exit_model = game_prop_model("assets/exit.glb");`** The exit pillar.
- **`static void game_reset_state(Game *game)`** Begins the function that resets the game's own values.
- **`game->won = 0;`** Not won.
- **`game->step_walked = 0.0f;`** **(new)** No distance walked yet.
- **`static void game_reset(Game *game)`** Begins the function that puts everything back to the start.
- **`player_init(&game->player);`** The player to the middle of room A.
- **`doors_init(game->doors, &game->door_count);`** The four doors, shut.
- **`items_init(game->items, &game->item_count);`** The three pieces, not taken.
- **`game_reset_state(game);`** Then the win flag and the step counter.
- **`static void game_footsteps(Game *game, float moved)`** **(new)** Begins the function that turns distance into footsteps.
- **`game->step_walked += moved;`** **(new)** Adds this frame's distance to the total.
- **`if (game->step_walked < STEP_STRIDE) return;`** **(new)** Less than a stride so far: leave.
- **`game->step_walked = 0.0f;`** **(new)** A full stride: start the count again.
- **`PlaySound(game->sfx.step);`** **(new)** Play one footstep.
- **`static void game_move(Game *game, float dt)`** Begins the function that moves the player for one frame.
- **`Vector3 was = game->player.position;`** **(new)** Remembers where the player is before moving.
- **`player_turn(&game->player, dt);`** Aims with the mouse and arrow keys.
- **`player_walk(&game->player, dt);`** Walks with W, A, S and D.
- **`world_collide(&game->player.position, PLAYER_RADIUS);`** Pushes the player out of walls, crates and pedestals.
- **`doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);`** Pushes the player out of shut doors.
- **`doors_update(game->doors, game->door_count, dt);`** Slides every door one step.
- **`game_footsteps(game, Vector3Distance(was, game->player.position));`** **(new)** Measures how far the player really moved and hands it to the footstep counter.
- **`static void game_try_exit(Game *game)`** Begins the function that tests the exit.
- **`if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;`** Too far from the pillar: leave, silently.
- **`if (items_taken(game->items, game->item_count) < game->item_count) {`** Are pieces still missing?
- **`PlaySound(game->sfx.locked);`** **(new)** Then buzz.
- **`return;`** And leave without winning.
- **`game->won = 1;`** In reach, with every piece: the game is won.
- **`PlaySound(game->sfx.win);`** **(new)** Play the fanfare.
- **`static void game_use(Game *game)`** Begins the function for the E key.
- **`if (!IsKeyPressed(KEY_E)) return;`** E did not go down this frame: leave.
- **`if (door_toggle_near(game->doors, game->door_count, game->player.position)) {`** Toggle the nearest door in reach. Was there one?
- **`PlaySound(game->sfx.door);`** **(new)** Then play the door sound.
- **`return;`** And leave: the key press is used up.
- **`game_try_exit(game);`** No door: try the exit.
- **`static void game_pickups(Game *game)`** Begins the function that collects pieces.
- **`if (items_collect(game->items, game->item_count, game->player.position)) {`** **(new `if`)** Collect a piece in reach. Was one collected this frame?
- **`PlaySound(game->sfx.pickup);`** **(new)** Then play the pickup sound.
- **`static void game_update(Game *game, float dt)`** Begins the update half of a frame.
- **`if (game->won) return;`** A won game stands still.
- **`game_move(game, dt);`** Move.
- **`game_use(game);`** Handle E.
- **`game_pickups(game);`** Collect.
- **`static void game_draw_door(Game *game, Door door)`** Begins the function that draws one door.
- **`float angle = door.along_x ? 0.0f : 90.0f;`** A quarter turn for a door whose wall runs along Z.
- **`DrawModelEx(game->door_model, door_slab_pos(door), ...);`** Draws the door model at its slid position, at that angle.
- **`static void game_draw_doors(Game *game)`** Begins the function that draws every door.
- **`for ... game_draw_door(game, game->doors[i]);`** One draw for each of the four doors.
- **`static void game_draw_item(Game *game, Item item)`** Begins the function that draws one piece.
- **`DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 }, (float)GetTime() * 60.0f, ...);`** Draws the gear at the piece's position, turned 60 degrees for every second that has passed.
- **`static void game_draw_items(Game *game)`** Begins the function that draws the pieces.
- **`if (!game->items[i].taken) game_draw_item(game, game->items[i]);`** Draw only the pieces not yet taken.
- **`static void game_draw_exit(Game *game)`** Begins the function that draws the exit pillar.
- **`int open = items_taken(game->items, game->item_count) >= game->item_count;`** 1 if every piece is held.
- **`Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };`** Green if open, red if not.
- **`DrawModelEx(game->exit_model, EXIT_SPOT, ..., color);`** Draws the pillar tinted with that color.
- **`static void game_draw_world(Game *game, Camera3D camera)`** Begins the 3D half of the drawing.
- **`BeginMode3D(camera);`** Start drawing in 3D.
- **`world_draw(camera);`** The level.
- **`game_draw_doors(game);`** The doors.
- **`game_draw_items(game);`** The pieces.
- **`game_draw_exit(game);`** The exit.
- **`EndMode3D();`** Stop drawing in 3D.
- **`static void game_hud_win(void)`** Begins the function that draws the win message.
- **`const char *text = "YOU WIN";`** The message.
- **`int width = MeasureText(text, 80);`** Its width in pixels at size 80.
- **`DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, ...);`** Draws it centered, in green.
- **`static void game_hud_play(Game *game)`** Begins the function that draws the playing HUD.
- **`int have = items_taken(game->items, game->item_count);`** How many pieces are held.
- **`DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);`** The counter.
- **`DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);`** The hint.
- **`static void game_hud_end(Game *game)`** Begins the function that picks which HUD to draw.
- **`if (game->won) game_hud_win();`** Won: the win message.
- **`if (!game->won) game_hud_play(game);`** Not won: the playing HUD.
- **`static void game_hud(Game *game)`** Begins the screen overlay.
- **`game_hud_end(game);`** This week it is only that choice.
- **`static void game_draw(Game *game)`** Begins the draw half of a frame.
- **`Camera3D camera = player_camera(&game->player);`** The camera at the player's eye.
- **`BeginDrawing();`** Start the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipe it to near black.
- **`game_draw_world(game, camera);`** The 3D scene.
- **`game_hud(game);`** The text on top.
- **`EndDrawing();`** Show the frame.
- **`static void game_frame(Game *game)`** Begins one whole frame.
- **`game_update(game, GetFrameTime());`** Update, with the seconds since the last frame.
- **`game_draw(game);`** Then draw.
- **`void game_start(Game *game)`** Begins the function that starts the game.
- **`game_open_window();`** The window, first.
- **`world_load();`** The level and its shader.
- **`sfx_load(&game->sfx);`** **(new)** The audio device and the seven sounds.
- **`game_make_models(game);`** The three props.
- **`game_reset(game);`** Everything to its starting value.
- **`void game_run(Game *game)`** Begins the game loop.
- **`while (!WindowShouldClose()) {`** Until the window is closed or Esc is pressed.
- **`game_frame(game);`** Run one frame.
- **`static void game_drop_models(Game *game)`** Begins the function that frees the props.
- **The three `UnloadModel(...);` lines** Free the door, the gear and the exit pillar.
- **`void game_stop(Game *game)`** Begins the function that ends the game.
- **`game_drop_models(game);`** The props.
- **`sfx_unload(&game->sfx);`** **(new)** The seven sounds and the audio device.
- **`world_unload();`** The level.
- **`CloseWindow();`** The window, last.

### `main.c`

- **`#include "game.h"`** Everything `main` needs.
- **`int main(void)`** Where the program begins.
- **`Game game;`** The one variable that holds the whole game.
- **`ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));`** Makes `engine` the working directory, so `assets/sounds/step.wav` is found.
- **`game_start(&game);`** Open and load everything.
- **`game_run(&game);`** Run frames until the window closes.
- **`game_stop(&game);`** Unload and close everything.
- **`return 0;`** All went well.

---

## How to open the program in LLDB

As in Week 20, make a **debug copy** of the week that keeps its window hidden and leaves the mouse alone. From the `CFZME` folder, copy the week to a folder beside it, so that `../engine` and `../lib` still lead to the same places:

```
cp -R WEEK023 WEEK023dbg
cd WEEK023dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 23: Sound");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

There is one more thing to think about this week. A debugger stops your program in the middle of things, and a sound that is cut off and restarted over and over is not pleasant. So make the copy silent. In `game_start`, put a second statement **on the same line** as `sfx_load`, so that no line numbers move:

```c
    sfx_load(&game->sfx); SetMasterVolume(0.0f);
```

`SetMasterVolume` sets the volume of everything raylib plays, from 0.0 (silent) to 1.0 (full). It must come after `sfx_load`, because there is no device to turn down until `InitAudioDevice` has run. With the volume at zero the game still plays every sound, in every way that the code can see. You just cannot hear it. That is exactly what you want here: you are going to **prove** that sounds play, by reading numbers.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o sound
lldb ./sound
```

Every piece of output below is real. It was captured from exactly such a hidden, silent copy. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK023dbg` folder when you are done.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = sound`game_frame + 16 at game.c:347:17, address = 0x0000000100001240
(lldb) run
```

raylib prints its loading log, with the audio lines you read in Part 9 of the notebook, and then:

```
Process 77110 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001240 sound`game_frame(game=0x000000016fdfe1d0) at game.c:347:17
   344 	 */
   345 	static void game_frame(Game *game)
   346 	{
-> 347 	    game_update(game, GetFrameTime());
    	                ^
   348 	    game_draw(game);
   349 	}
   350 	
Target 0: (sound) stopped.
```

`game_start` has finished. The device is open, the sounds are loaded, and no frame has run.

**2. Is the audio device ready?** raylib has a function that answers that, and LLDB can call it:

```
(lldb) p (bool)IsAudioDeviceReady()
(bool) true
```

Why the `(bool)` in front? Your own files were built with `-g`, so LLDB knows all about your functions. The raylib library was not, so LLDB knows the **name** `IsAudioDeviceReady` but not what kind of value it returns. The `(bool)` tells it. You will need this for every raylib function you call from LLDB.

**3. Look inside a loaded sound.**

```
(lldb) p game->sfx.step
(Sound) {
  stream = (buffer = 0x00000001007a56d0, processor = 0x0000000000000000, sampleRate = 44100, sampleSize = 32, channels = 2)
  frameCount = 15434
}
```

Here is the `Sound` struct from Part 3 of the notebook, filled in.

| Field | Value | What it tells you |
| ----- | ----- | ----------------- |
| `buffer` | An address | Where raylib keeps the samples in memory. Yours will differ. |
| `sampleRate` | 44100 | Samples a second. |
| `sampleSize` | 32 | Bits a sample. |
| `channels` | 2 | Stereo. |
| `frameCount` | 15434 | The number of samples you counted with `afinfo`. |

> **Stop and predict:** `step.wav` is 16-bit mono. Why does this say 32 bits and 2 channels?

Because raylib converted the sound to the device's format as it loaded it. The log said the device wants `32-bit IEEE Floating Point` and `Channels: 2`. The file on disk is still 16-bit mono. The copy in memory is ready to hand straight to the speakers. The count stayed at 15,434 because the rate did not change: both are 44,100 Hz.

**4. Are the other sounds there?**

```
(lldb) p game->sfx.win.frameCount
(unsigned int) 112113
(lldb) p game->sfx.shotgun.frameCount
(unsigned int) 38587
(lldb) p (bool)IsSoundValid(game->sfx.explosion)
(bool) true
```

112,113 and 38,587 are the sample counts your Python table printed for `win` and `shotgun`. `IsSoundValid` is raylib's check that a sound has real data. The shotgun and the explosion are loaded and valid. They are simply never played this week.

**5. The footstep counter starts at zero.**

```
(lldb) p game->step_walked
(float) 0
```

That is the line `game->step_walked = 0.0f;` in `game_reset_state`.

**6. Stop inside `game_footsteps`.** First let half a second of frames go by, so that `dt` is an ordinary frame's worth. Then swap breakpoint 1 for one on `game_footsteps`. (The first `continue` stops at `game_frame` again. That printout is left out.)

```
(lldb) breakpoint modify --ignore-count 30 1
(lldb) continue
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name game_footsteps
Breakpoint 2: where = sound`game_footsteps + 20 at game.c:122:26, address = 0x00000001000017e8
(lldb) continue
Process 77110 resuming
Process 77110 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000017e8 sound`game_footsteps(game=0x000000016fdfe1d0, moved=0) at game.c:122:26
   119 	 */
   120 	static void game_footsteps(Game *game, float moved)
   121 	{
-> 122 	    game->step_walked += moved;
    	                         ^
   123 	    if (game->step_walked < STEP_STRIDE) return;
   124 	    game->step_walked = 0.0f;
   125 	    PlaySound(game->sfx.step);
Target 0: (sound) stopped.
```

**7. Look at the arguments and at how you got here.**

```
(lldb) frame variable
(Game *) game = 0x000000016fdfe1d0
(float) moved = 0
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x00000001000017e8 sound`game_footsteps(game=0x000000016fdfe1d0, moved=0) at game.c:122:26
     frame #1: 0x00000001000016d0 sound`game_move(game=0x000000016fdfe1d0, dt=0.0171850007) at game.c:142:5
     frame #2: 0x0000000100001560 sound`game_update(game=0x000000016fdfe1d0, dt=0.0171850007) at game.c:197:5
     frame #3: 0x0000000100001254 sound`game_frame(game=0x000000016fdfe1d0) at game.c:347:5
     frame #4: 0x0000000100001220 sound`game_run(game=0x000000016fdfe1d0) at game.c:363:9
     frame #5: 0x0000000100001054 sound`main at main.c:22:5
     frame #6: 0x0000000198774f90 dyld`start + 6652
```

`moved` is 0. Nobody is pressing W in a hidden window, so the player stood still this frame, and `Vector3Distance(was, position)` came to nothing. The backtrace is the frame diagram of Part 5, read from the bottom up: `main`, `game_run`, `game_frame`, `game_update`, `game_move`, `game_footsteps`. Notice that `game_footsteps` is called on **every** frame, moving or not. Most of the time it has nothing to add.

**8. Walk one meter, by hand.** You cannot press W, but you can change what the function was told. `expr` can assign to a variable:

```
(lldb) expr moved = 1.0f
(float) $0 = 1
(lldb) next
```

After every `next` and `continue`, LLDB prints where it stopped and a few lines of source. From here on those printouts are left out unless they show something new, and only the commands and the values are shown.

```
(lldb) frame variable game->step_walked
(float) game->step_walked = 1
```

Line 122 ran: 0 + 1 = 1. One meter on the counter.

> **Stop and predict:** the next line is `if (game->step_walked < STEP_STRIDE) return;`. The counter is 1.0 and the stride is 1.8. Which line will LLDB stop on after one more `next`: 123, or somewhere else?

```
(lldb) next
Process 77110 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100001850 sound`game_footsteps(game=0x000000016fdfe1d0, moved=1) at game.c:126:1
   123 	    if (game->step_walked < STEP_STRIDE) return;
   124 	    game->step_walked = 0.0f;
   125 	    PlaySound(game->sfx.step);
-> 126 	}
    	^
   127 	
   128 	/**
   129 	 * @brief Turn and walk the player, then hold them out of walls and doors.
Target 0: (sound) stopped.
```

Line 126, the closing brace. The `return` jumped straight over lines 124 and 125. One meter is less than a stride, so there is no footstep. Check it:

```
(lldb) p (bool)IsSoundPlaying(game->sfx.step)
(bool) false
```

`IsSoundPlaying` is raylib's answer to "is this sound playing right now?". This is how you listen with a debugger.

**9. Walk a second meter.** `continue` runs to the next frame's call of `game_footsteps`. Do the same again:

```
(lldb) continue
(lldb) expr moved = 1.0f
(float) $1 = 1
(lldb) next
(lldb) frame variable game->step_walked
(float) game->step_walked = 2
```

The counter kept its 1.0 from the frame before, and now holds 2.0. That is more than 1.8.

```
(lldb) next
Process 77110 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100001820 sound`game_footsteps(game=0x000000016fdfe1d0, moved=1) at game.c:124:5
   121 	{
   122 	    game->step_walked += moved;
   123 	    if (game->step_walked < STEP_STRIDE) return;
-> 124 	    game->step_walked = 0.0f;
    	    ^
   125 	    PlaySound(game->sfx.step);
   126 	}
   127 	
Target 0: (sound) stopped.
```

This time the `if` let you through to line 124. Two more `next`s run the reset and the `PlaySound`:

```
(lldb) next
(lldb) frame variable game->step_walked
(float) game->step_walked = 0
(lldb) next
(lldb) p (bool)IsSoundPlaying(game->sfx.step)
(bool) true
```

The counter is back to 0, and the footstep is playing. You walked two meters and took one step, with no keyboard and no speakers.

| Call | `moved` | `step_walked` after line 122 | Reached line 125? | Playing? |
| ---- | ------- | ---------------------------- | ----------------- | -------- |
| First | 1.0 | 1.0 | No: returned at 122 | false |
| Second | 1.0 | 2.0 | Yes | true |

**10. Wait half a second.** Go back to breakpoint 1 and let 30 frames pass:

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) breakpoint enable 1
1 breakpoints enabled.
(lldb) breakpoint modify --ignore-count 30 1
(lldb) continue
(lldb) p (bool)IsSoundPlaying(game->sfx.step)
(bool) false
(lldb) p game->step_walked
(float) 0
```

Thirty frames are half a second. The footstep is 0.35 seconds long, so it has finished by itself. Nobody stopped it. A sound ends when its samples run out. And the counter is still 0: thirty frames of standing still added thirty zeros.

**11. Press E far from any door.**

```
(lldb) p door_toggle_near(game->doors, game->door_count, game->player.position)
(int) 0
(lldb) p (bool)IsSoundPlaying(game->sfx.door)
(bool) false
```

The player is in the middle of room A. `door_toggle_near` found no door in reach and returned 0. In `game_use`, that 0 is why the `if` is skipped, and the `PlaySound(game->sfx.door)` inside it with it. No door moved, so no door sound.

**12. Catch a sound as it is played.** Put the player 1.3 m along the floor from the first piece, just inside its 1.4 m reach, and set a breakpoint on `PlaySound` itself:

```
(lldb) p game->items[0]
(Item) {
  pos = (x = 0, y = 1.25, z = -3)
  taken = 0
}
(lldb) expr game->player.position.z = -1.7f
(float) $2 = -1.70000005
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name PlaySound
Breakpoint 3: 2 locations.
(lldb) continue
Process 77110 resuming
Process 77110 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x00000001000907b0 sound`PlaySound
sound`PlaySound:
->  0x1000907b0 <+0>: ldr    x0, [x0]
    0x1000907b4 <+4>: b      0x10008f618               ; PlayAudioBuffer
sound`PauseSound:
    0x1000907b8 <+0>: ldr    x0, [x0]
    0x1000907bc <+4>: b      0x10008f6c4               ; PauseAudioBuffer
Target 0: (sound) stopped.
```

You are now stopped **inside raylib**. There is no C source to show, because the library was built without `-g`. So LLDB shows the machine instructions instead. You can even read them: `PlaySound` is two instructions long. It fetches the sound's `buffer` and jumps to a function called `PlayAudioBuffer`.

**13. Who called it?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
   * frame #0: 0x00000001000907b0 sound`PlaySound
     frame #1: 0x00000001000017c4 sound`game_pickups(game=0x000000016fdfe1d0) at game.c:184:9
     frame #2: 0x0000000100001570 sound`game_update(game=0x000000016fdfe1d0, dt=0.017200917) at game.c:199:5
     frame #3: 0x0000000100001254 sound`game_frame(game=0x000000016fdfe1d0) at game.c:347:5
     frame #4: 0x0000000100001220 sound`game_run(game=0x000000016fdfe1d0) at game.c:363:9
     frame #5: 0x0000000100001054 sound`main at main.c:22:5
     frame #6: 0x0000000198774f90 dyld`start + 6652
```

`game_pickups`, at line 184 of `game.c`. A breakpoint on `PlaySound` is the best sound-debugging tool there is. Whenever a game makes a sound you did not expect, this tells you which line asked for it.

**14. Go up one frame, back into your own code.**

```
(lldb) up
frame #1: 0x00000001000017c4 sound`game_pickups(game=0x000000016fdfe1d0) at game.c:184:9
   181 	static void game_pickups(Game *game)
   182 	{
   183 	    if (items_collect(game->items, game->item_count, game->player.position)) {
-> 184 	        PlaySound(game->sfx.pickup);
    	        ^
   185 	    }
   186 	}
   187 	
(lldb) frame variable game->items[0]
(Item) game->items[0] = {
  pos = (x = 0, y = 1.25, z = -3)
  taken = 1
}
```

The arrow is on the `PlaySound(game->sfx.pickup)` line, inside the `if`. And `taken` has gone from 0 to 1. `items_collect` marked the piece, returned 1, and the `if` let the sound through. On the next frame `items_collect` will return 0, and this line will not be reached again for this piece.

**15. Try the exit from the wrong place.** Go back to stopping once a frame, and check the inventory:

```
(lldb) breakpoint disable 3
1 breakpoints disabled.
(lldb) breakpoint enable 1
1 breakpoints enabled.
(lldb) continue
(lldb) p items_taken(game->items, game->item_count)
(int) 1
```

One piece of three. Now call `game_try_exit` by hand, as if E had been pressed with no door in reach:

```
(lldb) expr game_try_exit(game)
(lldb) p (bool)IsSoundPlaying(game->sfx.locked)
(bool) false
```

Nothing. The player is still in room A, far from the pillar, so the first line of `game_try_exit` returned. No buzz in an empty room.

**16. Try the exit from the right place, with pieces missing.** Put the player 2.1 m from the pillar and try again:

```
(lldb) expr game->player.position = (Vector3){ 10.4f, 1.7f, -12.5f }
(Vector3) $3 = (x = 10.3999996, y = 1.70000005, z = -12.5)
(lldb) expr game_try_exit(game)
(lldb) p (bool)IsSoundPlaying(game->sfx.locked)
(bool) true
(lldb) p game->won
(int) 0
```

The locked buzz is playing, and `won` is still 0. In reach, one piece of three: the second `if` played the sound and returned before the line that sets `won`.

**17. Take the other two pieces and try once more.**

```
(lldb) expr game->items[1].taken = 1
(int) $4 = 1
(lldb) expr game->items[2].taken = 1
(int) $5 = 1
(lldb) expr game_try_exit(game)
(lldb) p game->won
(int) 1
(lldb) p (bool)IsSoundPlaying(game->sfx.win)
(bool) true
```

`won` is 1 and the fanfare is playing. The same function, called three times, gave three different results:

| Call | In reach? | Pieces | Sound | `won` |
| ---- | --------- | ------ | ----- | ----- |
| Step 15 | No | 1 of 3 | None | 0 |
| Step 16 | Yes | 1 of 3 | `locked` | 0 |
| Step 17 | Yes | 3 of 3 | `win` | 1 |

**18. The fanfare plays on while the game stands still.** Let one second of frames pass:

```
(lldb) breakpoint modify --ignore-count 60 1
(lldb) continue
(lldb) p (bool)IsSoundPlaying(game->sfx.win)
(bool) true
```

Sixty frames later the fanfare is still going. `game_update` has returned at its first line on every one of those frames, because `won` is 1. The world is frozen, and the sound is not. `PlaySound` only **started** it.

**19. And it ends by itself.** Two more seconds:

```
(lldb) breakpoint modify --ignore-count 120 1
(lldb) continue
(lldb) p (bool)IsSoundPlaying(game->sfx.win)
(bool) false
```

Three seconds have now passed since the fanfare began, and `win.wav` is 2.542 seconds long. It has played to its last sample and stopped.

**20. Stop the game and leave.**

```
(lldb) kill
Process 77110 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the game at once, and its hidden window with it.

You took a step by adding two numbers, caught a sound in the act with a breakpoint, and won the game by typing. Every sound this week is one `PlaySound` call behind one `if`, and you watched each `if` make up its mind. Nothing was hidden.

---

Next: [Week 24](../WEEK024/WEEK024.md).
