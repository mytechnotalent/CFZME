# Week 26a: Every Line and Every Step in LLDB

This is the second notebook of [Week 26](WEEK026.md), *The Shotgun: A Model in Your Hands*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will stop on the first frame, watch the gun's point `p` being built one step at a time, read the 16 numbers of its matrix, turn the player's head by hand and see the gun follow, and catch the colour mask being shut and opened again.

---

## The source code

The new code of the week is in two files, `game.h` and `game.c`. `main.c` changed only its comments. `box`, `world`, `player`, `door`, `item`, `sfx` and `drone` are unchanged from Week 25.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "door.h"
#include "drone.h"
#include "item.h"
#include "player.h"
#include "sfx.h"

typedef struct Game {
    Player player;            // Where the player is and the way they face.
    Door doors[DOOR_MAX];     // The sliding doors in the doorways.
    int door_count;           // How many doors are in use.
    Item items[ITEM_MAX];     // The inventory pieces to gather.
    int item_count;           // How many pieces are in use.
    Drone drones[DRONE_MAX];  // The hunter drones chasing the player.
    int drone_count;          // How many drones are in use.
    Model door_model;         // The textured sliding blast-door leaf.
    Model item_model;         // The textured inventory gear.
    Model exit_model;         // The textured exit pillar, tinted by state.
    Model drone;              // The textured hunter-drone body.
    Model rotor;              // The textured rotor, drawn on each motor.
    Model gun;                // The textured first-person shotgun.
    Sfx sfx;                  // The sound effects.
    int won;                  // One once the exit has been reached.
    float step_walked;        // Distance walked since the last footstep sound.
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
#include <rlgl.h>

static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };

#define FRAME_MAX 0.05f

#define EXIT_RANGE 2.6f

#define STEP_STRIDE 1.8f

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 26: The Shotgun");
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
    game->drone = game_prop_model("assets/drone.glb");
    game->rotor = game_prop_model("assets/rotor.glb");
    game->gun = game_prop_model("assets/gun.glb");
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
    drones_init(game->drones, &game->drone_count);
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

static void game_combat(Game *game, float dt)
{
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
}

static void game_update(Game *game, float dt)
{
    if (game->won) return;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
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

static void game_draw_rotor(Game *game, Drone drone, float sx, float sz)
{
    Vector3 at = { drone.pos.x + sx * DRONE_MOTOR_OFF, drone.pos.y + DRONE_ROTOR_Y,
                   drone.pos.z + sz * DRONE_MOTOR_OFF };
    DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, drone.spin * sx * sz,
                (Vector3){ 1, 1, 1 }, WHITE);
}

static void game_draw_drone(Game *game, Drone drone)
{
    DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);
    for (int i = 0; i < 4; i++)
        game_draw_rotor(game, drone, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);
}

static void game_draw_drones(Game *game)
{
    for (int i = 0; i < game->drone_count; i++) {
        if (game->drones[i].alive) game_draw_drone(game, game->drones[i]);
    }
}

static void game_draw_combat(Game *game)
{
    game_draw_drones(game);
}

static void game_draw_gun(Game *game);

static void game_draw_viewmodel(Game *game)
{
    rlDrawRenderBatchActive();
    rlColorMask(false, false, false, false);
    rlClearScreenBuffers();  // colour is masked, so only the depth is cleared
    rlColorMask(true, true, true, true);
    game_draw_gun(game);
}

static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    game_draw_items(game);
    game_draw_exit(game);
    game_draw_combat(game);
    if (!game->won) game_draw_viewmodel(game);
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
    int left = drones_alive(game->drones, game->drone_count);
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);
}

static void game_hud_end(Game *game)
{
    if (game->won) game_hud_win();
    if (!game->won) game_hud_play(game);
}

static void game_gun_place(Model *gun, Vector3 f, Vector3 p)
{
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
    float s = 0.85f;
    Matrix m = { r.x * s, u.x * s, -f.x * s, p.x, r.y * s, u.y * s, -f.y * s, p.y,
                 r.z * s, u.z * s, -f.z * s, p.z, 0.0f, 0.0f, 0.0f, 1.0f };
    gun->transform = m;
}

static Vector3 game_gun_pos(Game *game, Vector3 f)
{
    Camera3D cam = player_camera(&game->player);
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
    float reach = 0.42f;
    Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));
    p = Vector3Add(p, Vector3Scale(r, 0.16f));
    return Vector3Add(p, Vector3Scale(u, -0.22f));
}

static void game_draw_gun(Game *game)
{
    Vector3 f = player_forward(&game->player);
    Vector3 p = game_gun_pos(game, f);
    game_gun_place(&game->gun, f, p);
    DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);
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

static float game_dt(void)
{
    float dt = GetFrameTime();
    return dt > FRAME_MAX ? FRAME_MAX : dt;
}

static void game_frame(Game *game)
{
    game_update(game, game_dt());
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
    UnloadModel(game->drone);
    UnloadModel(game->rotor);
    UnloadModel(game->gun);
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

### `game.h`

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif`** The header guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in `Model`.
- **`#include "door.h"`, `"drone.h"`, `"item.h"`, `"player.h"`, `"sfx.h"`** The struct holds all five types.
- **`typedef struct Game {`** Begins the type that holds the whole game.
- **`Player player;`** The player: position, yaw and pitch. The gun is placed from these.
- **`Door doors[DOOR_MAX];` and `int door_count;`** The doors and how many are in use.
- **`Item items[ITEM_MAX];` and `int item_count;`** The pieces and how many are in use.
- **`Drone drones[DRONE_MAX];` and `int drone_count;`** The drones and how many are in use.
- **`Model door_model;`, `Model item_model;`, `Model exit_model;`** The door, the gear and the exit pillar.
- **`Model drone;` and `Model rotor;`** The drone body and one rotor.
- **`Model gun;`** New. The shotgun, with the `transform` matrix the game rewrites every frame.
- **`Sfx sfx;`** The sounds.
- **`int won;`** 1 once the exit has been reached. The gun is drawn only while it is 0.
- **`float step_walked;`** The distance walked since the last footstep sound.
- **`} Game;`** Ends the type and names it `Game`.
- **The three declarations** `game_start`, `game_run` and `game_stop`.

### `game.c`

- **`#include "game.h"` and `#include "world.h"`** The file's own header, then the level's.
- **`#include <raymath.h>`** For the vector functions: `Vector3Distance`, `Vector3Add`, `Vector3Scale`, `Vector3Normalize`, `Vector3CrossProduct`.
- **`#include <rlgl.h>`** New. For `rlDrawRenderBatchActive`, `rlColorMask` and `rlClearScreenBuffers`.
- **`static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };`** Where the exit pillar stands.
- **`#define FRAME_MAX 0.05f`** The longest step one frame may take, in seconds.
- **`#define EXIT_RANGE 2.6f`** How near you must be to use the exit.
- **`#define STEP_STRIDE 1.8f`** How far you walk between footstep sounds.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 26: The Shotgun");`** Opens the window.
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
- **`world_mute_metal(model);`** Gives each non-metal material a black metalness picture.
- **`return model;`** Hands the finished model back.
- **`game->door_model = game_prop_model("assets/door.glb");`** Loads the door.
- **`game->item_model = game_prop_model("assets/item.glb");`** Loads the gear.
- **`game->exit_model = game_prop_model("assets/exit.glb");`** Loads the exit pillar.
- **`game->drone = game_prop_model("assets/drone.glb");`** Loads the drone body.
- **`game->rotor = game_prop_model("assets/rotor.glb");`** Loads the rotor.
- **`game->gun = game_prop_model("assets/gun.glb");`** New. Loads the shotgun.
- **`game->won = 0;` and `game->step_walked = 0.0f;`** Not won yet, and no distance walked.
- **`player_init(&game->player);`** Puts the player at the start.
- **`doors_init(game->doors, &game->door_count);`** Fills the doors and their count.
- **`items_init(game->items, &game->item_count);`** Fills the pieces and their count.
- **`drones_init(game->drones, &game->drone_count);`** Fills the drones and their count.
- **`game_reset_state(game);`** Clears the win flag and the step count.
- **`game->step_walked += moved;`** Adds this frame's distance to the running total.
- **`if (game->step_walked < STEP_STRIDE) return;`** Not a full stride yet: leave.
- **`game->step_walked = 0.0f;` and `PlaySound(game->sfx.step);`** Start the count again and play a footstep.
- **`Vector3 was = game->player.position;`** Remembers where the player was.
- **`player_turn(&game->player, dt);` and `player_walk(&game->player, dt);`** Aims and moves the player.
- **`world_collide(&game->player.position, PLAYER_RADIUS);`** Pushes the player out of walls.
- **`doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);`** Pushes the player out of shut doors.
- **`doors_update(game->doors, game->door_count, dt);`** Slides every door one step.
- **`game_footsteps(game, Vector3Distance(was, game->player.position));`** Counts the distance really moved.
- **`if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;`** Too far from the exit: leave.
- **`if (items_taken(game->items, game->item_count) < game->item_count) {`** Some pieces are still missing.
- **`PlaySound(game->sfx.locked);` and `return;`** Buzz, and leave.
- **`game->won = 1;` and `PlaySound(game->sfx.win);`** Otherwise the game is won.
- **`if (!IsKeyPressed(KEY_E)) return;`** E did not go down this frame: leave.
- **`if (door_toggle_near(game->doors, game->door_count, game->player.position)) {`** If a door in reach was toggled.
- **`PlaySound(game->sfx.door);` and `return;`** Play the door sound and stop there.
- **`game_try_exit(game);`** Otherwise try the exit.
- **`if (items_collect(game->items, game->item_count, game->player.position)) {`** If a piece was just collected.
- **`PlaySound(game->sfx.pickup);`** Play the pickup sound.
- **`drones_update(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, dt);`** Flies every living drone a step toward the player.
- **`if (game->won) return;`** A won game stands still.
- **`game_move(game, dt);`, `game_use(game);`, `game_pickups(game);`, `game_combat(game, dt);`** The update half of a frame.
- **`float angle = door.along_x ? 0.0f : 90.0f;`** No turn for an along-X door, a quarter turn for the others.
- **`DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle, (Vector3){ 1, 1, 1 }, WHITE);`** Draws one door slab.
- **`for ... game_draw_door(game, game->doors[i]);`** Draws every door.
- **`DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 }, (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws one gear, turning 60 degrees a second.
- **`if (!game->items[i].taken) game_draw_item(game, game->items[i]);`** Draws every piece not yet collected.
- **`int open = items_taken(game->items, game->item_count) >= game->item_count;`** 1 once every piece is held.
- **`Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };`** Green if open, red if not.
- **`DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, color);`** Draws the exit pillar in that tint.
- **`Vector3 at = { drone.pos.x + sx * DRONE_MOTOR_OFF, drone.pos.y + DRONE_ROTOR_Y, drone.pos.z + sz * DRONE_MOTOR_OFF };`** Where one motor's rotor goes.
- **`DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, drone.spin * sx * sz, (Vector3){ 1, 1, 1 }, WHITE);`** Draws that rotor, turned by the drone's spin.
- **`DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the drone's body.
- **`for (int i = 0; i < 4; i++) game_draw_rotor(game, drone, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);`** Draws a rotor on each of the four motors.
- **`if (game->drones[i].alive) game_draw_drone(game, game->drones[i]);`** Draws every living drone.
- **`game_draw_drones(game);`** The draw half of combat.
- **`static void game_draw_gun(Game *game);`** New. A forward declaration: promises the compiler that `game_draw_gun` exists further down.
- **`static void game_draw_viewmodel(Game *game)`** New. Begins the function that draws the gun on top of the world.
- **`rlDrawRenderBatchActive();`** Draws everything raylib has saved up, while the world's depths are still there.
- **`rlColorMask(false, false, false, false);`** Shuts the colour mask: no pixel's colour can change.
- **`rlClearScreenBuffers();`** Clears the buffers. With the colours masked, only the depths are erased.
- **`rlColorMask(true, true, true, true);`** Opens the mask again.
- **`game_draw_gun(game);`** Draws the gun over the finished picture, with the depth test on.
- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`world_draw(camera);`** Draws the level.
- **`game_draw_doors(game);`, `game_draw_items(game);`, `game_draw_exit(game);`, `game_draw_combat(game);`** Draws the props and the drones.
- **`if (!game->won) game_draw_viewmodel(game);`** New. While the game is not won, draws the gun, last.
- **`EndMode3D();`** Ends 3D drawing.
- **`const char *text = "YOU WIN";`** The win message.
- **`int width = MeasureText(text, 80);`** How wide it is at 80 pixels tall.
- **`DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 46, 255, 138, 255 });`** Draws it centered, in green.
- **`int have = items_taken(game->items, game->item_count);`** The pieces held.
- **`int left = drones_alive(game->drones, game->drone_count);`** The drones still flying.
- **`DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);`** The status line.
- **`DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);`** The hint line.
- **`if (game->won) game_hud_win();` and `if (!game->won) game_hud_play(game);`** The win message, or the playing HUD.
- **`static void game_gun_place(Model *gun, Vector3 f, Vector3 p)`** New. Begins the function that turns and moves the gun model.
- **`Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));`** The right arrow: forward crossed with straight up, made length 1.
- **`Vector3 u = Vector3CrossProduct(r, f);`** The up arrow: right crossed with forward.
- **`float s = 0.85f;`** The scale: 85% of the size the gun was built.
- **`Matrix m = { r.x * s, u.x * s, -f.x * s, p.x, ...`** The first two rows of the matrix: the x parts and the y parts of right, up, back and the point.
- **`r.z * s, u.z * s, -f.z * s, p.z, 0.0f, 0.0f, 0.0f, 1.0f };`** The third row, the z parts, and the last row, which is always 0, 0, 0, 1.
- **`gun->transform = m;`** Stores the matrix in the model.
- **`static Vector3 game_gun_pos(Game *game, Vector3 f)`** New. Begins the function that works out where the gun hangs.
- **`Camera3D cam = player_camera(&game->player);`** The camera for this frame; its position is the eye.
- **`Vector3 r = ...;` and `Vector3 u = ...;`** The same right and up arrows again.
- **`float reach = 0.42f;`** How far in front of the eye the gun hangs.
- **`Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));`** The eye plus 0.42 m forward.
- **`p = Vector3Add(p, Vector3Scale(r, 0.16f));`** Plus 0.16 m to the right.
- **`return Vector3Add(p, Vector3Scale(u, -0.22f));`** Plus 0.22 m down. Hands the point back.
- **`static void game_draw_gun(Game *game)`** New. Begins the body the forward declaration promised.
- **`Vector3 f = player_forward(&game->player);`** The way the player is looking.
- **`Vector3 p = game_gun_pos(game, f);`** Where to hang the gun.
- **`game_gun_place(&game->gun, f, p);`** Turns and moves the model, by address so the real model changes.
- **`DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);`** Draws the gun, adding no move, no scale and no tint of its own.
- **`game_hud_end(game);`** The whole HUD.
- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near black.
- **`game_draw_world(game, camera);` and `game_hud(game);`** The 3D scene, gun included, then the text.
- **`EndDrawing();`** Shows the frame.
- **`float dt = GetFrameTime();`** In `game_dt`. The seconds since the last frame.
- **`return dt > FRAME_MAX ? FRAME_MAX : dt;`** The same, but never more than 0.05.
- **`game_update(game, game_dt());`** Updates with the capped step.
- **`game_draw(game);`** Draws.
- **`game_open_window(); world_load(); sfx_load(&game->sfx); game_make_models(game); game_reset(game);`** Start-up, in the order that works: window, level, sounds, models, reset.
- **`while (!WindowShouldClose()) { game_frame(game); }`** The game loop.
- **`UnloadModel(game->door_model);` ... `UnloadModel(game->rotor);`** Gives five models back.
- **`UnloadModel(game->gun);`** New. Gives the gun back.
- **`game_drop_models(game); sfx_unload(&game->sfx); world_unload(); CloseWindow();`** Shut-down, in reverse order.

### `main.c`

- **`#include "game.h"`** Brings in `Game` and raylib.
- **`Game game;`** The one variable that holds the whole game.
- **`ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));`** Steps from the program's folder into `../engine`, where the assets and shaders are.
- **`game_start(&game);`** Opens and loads everything.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Unloads and closes.
- **`return 0;`** Ends the program with success.

---

## How to open the program in LLDB

A game that grabs the mouse is awkward to debug. When it stops at a breakpoint its window freezes, still holding the pointer. So, as in Week 20a, make a **debug copy** of the week that keeps its window hidden, leaves the mouse alone and stays silent. You are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the week to a folder beside it, so that `../engine` and `../lib` still lead to the same places:

```
cp -R WEEK026 WEEK026dbg
cd WEEK026dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 26: The Shotgun");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

And change one line of `game_start`, again without adding a line. The comma lets two calls share one statement:

```c
    sfx_load(&game->sfx), SetMasterVolume(0.0f);
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. `SetMasterVolume(0.0f)` turns the sound right down. The game still runs every frame; you just do not see or hear it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o gun
lldb ./gun
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out. After every `next`, `step`, `continue` and `finish`, LLDB also prints where it stopped and a few lines of source. Those printouts are shown the first time and then left out, so that only the commands and the values remain. Delete the `WEEK026dbg` folder when you are done.

---

## Every step

**1. Stop where the gun is drawn.**

```
(lldb) breakpoint set --name game_draw_gun
Breakpoint 1: where = gun`game_draw_gun + 16 at game.c:450:33, address = 0x000000010000235c
(lldb) run
```

raylib prints its loading log, and then:

```
Process 77854 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x000000010000235c gun`game_draw_gun(game=0x000000016fdfdef8) at game.c:450:33
   447 	 */
   448 	static void game_draw_gun(Game *game)
   449 	{
-> 450 	    Vector3 f = player_forward(&game->player);
    	                                ^
   451 	    Vector3 p = game_gun_pos(game, f);
   452 	    game_gun_place(&game->gun, f, p);
   453 	    DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);
Target 0: (gun) stopped.
```

This is the very first frame. The level, the doors, the pieces and the drones of this frame have already been drawn. The gun is about to be.

**2. Where is the player, and which way are they looking?**

```
(lldb) p game->player
(Player) {
  position = (x = 0, y = 1.70000005, z = 0)
  yaw = 0
  pitch = 0
}
```

The middle of room A, eye 1.7 m up, facing straight up the map and looking level. This is the first placement of Part 6 of the notebook.

**3. How many meshes did the gun load?**

```
(lldb) p game->gun.meshCount
(int) 7
```

Seven boxes in Blender, seven meshes here.

**4. Get the forward arrow.**

```
(lldb) next
(lldb) frame variable f
(Vector3) f = (x = 0, y = 0, z = -1)
```

(0, 0, -1): toward negative Z, as worked out by hand.

> **Stop and predict:** the next line calls `game_gun_pos`. It will take three steps from the eye: 0.42 forward, 0.16 right, 0.22 down. Write down the `p` you expect after each step.

**5. Step into `game_gun_pos`.** `step` goes **into** a call where `next` would step over it:

```
(lldb) step
Process 77854 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x000000010000243c gun`game_gun_pos(game=0x000000016fdfdef8, f=(x = 0, y = 0, z = -1)) at game.c:434:35
   431 	 */
   432 	static Vector3 game_gun_pos(Game *game, Vector3 f)
   433 	{
-> 434 	    Camera3D cam = player_camera(&game->player);
    	                                  ^
   435 	    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
   436 	    Vector3 u = Vector3CrossProduct(r, f);
   437 	    float reach = 0.42f;
Target 0: (gun) stopped.
```

LLDB shows the argument `f` in the frame line: the arrow was handed in by value.

**6. Build the right and up arrows.** Three `next` commands run the camera line and the two cross products:

```
(lldb) next
(lldb) next
(lldb) next
(lldb) frame variable r u
(Vector3) r = (x = 1, y = -0, z = 0)
(Vector3) u = (x = 0, y = 1, z = 0)
```

Right is +X and up is +Y, as in the notebook. The `-0` is not a mistake. The y part of `r` is `f.z * 0 - f.x * 0`, which here is `-1 * 0 - 0 * 0`. A `float` keeps the sign of a zero, and minus one times zero is minus zero. It is still zero.

**7. The reach.**

```
(lldb) next
(lldb) frame variable reach
(float) reach = 0.419999987
```

0.42 cannot be stored exactly in a `float`. 0.419999987 is the nearest value there is.

**8. Take the three steps, one line at a time.**

```
(lldb) next
(lldb) frame variable p
(Vector3) p = (x = 0, y = 1.70000005, z = -0.419999987)
(lldb) next
(lldb) frame variable p
(Vector3) p = (x = 0.159999996, y = 1.70000005, z = -0.419999987)
(lldb) finish
Return value: (Vector3) $0 = (x = 0.159999996, y = 1.48000002, z = -0.419999987)
```

| After | `p` | What changed |
| ----- | --- | ------------ |
| The forward step | (0, 1.7, -0.42) | z went from 0 to -0.42 |
| The right step | (0.16, 1.7, -0.42) | x went from 0 to 0.16 |
| The down step (the `return`) | (0.16, 1.48, -0.42) | y went from 1.7 to 1.48 |

Each step changed exactly one number, because on this frame forward, right and up lie along the world's own axes. `finish` ran to the end of the function and printed what it returned: the point (0.16, 1.48, -0.42) from the notebook.

**9. Back in `game_draw_gun`, with `p` stored.**

```
(lldb) next
(lldb) frame variable p
(Vector3) p = (x = 0.159999996, y = 1.48000002, z = -0.419999987)
```

**10. Step into `game_gun_place` and run it up to the matrix.**

```
(lldb) step
(lldb) next
(lldb) next
(lldb) next
(lldb) next
(lldb) frame variable r u s
(Vector3) r = (x = 1, y = -0, z = 0)
(Vector3) u = (x = 0, y = 1, z = 0)
(float) s = 0.850000023
```

The same `r` and `u` as before, worked out a second time, and the scale `s`.

**11. How did the program get here?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
   * frame #0: 0x000000010000272c gun`game_gun_place(gun=0x000000016fdfe420, f=(x = 0, y = 0, z = -1), p=(x = 0.159999996, y = 1.48000002, z = -0.419999987)) at game.c:422:20
     frame #1: 0x00000001000023b4 gun`game_draw_gun(game=0x000000016fdfdef8) at game.c:452:5
     frame #2: 0x0000000100001e14 gun`game_draw_viewmodel(game=0x000000016fdfdef8) at game.c:352:5
     frame #3: 0x0000000100001b28 gun`game_draw_world(game=0x000000016fdfdef8, camera=Camera3D @ 0x000000016fdfde24) at game.c:369:21
     frame #4: 0x0000000100001704 gun`game_draw(game=0x000000016fdfdef8) at game.c:476:5
     frame #5: 0x0000000100001298 gun`game_frame(game=0x000000016fdfdef8) at game.c:500:5
     frame #6: 0x000000010000125c gun`game_run(game=0x000000016fdfdef8) at game.c:515:9
     frame #7: 0x00000001000029c8 gun`main at main.c:22:5
     frame #8: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom up: `main`, `game_run`, `game_frame`, `game_draw`, `game_draw_world`, `game_draw_viewmodel`, `game_draw_gun`, `game_gun_place`. The gun is drawn from the **draw** half of the frame, and nothing from the update half is in the list. Frame #3 is at `game.c:369`, the `if (!game->won)` line. Frame #2 is at line 352, the last line of `game_draw_viewmodel`, after the depths have been cleared. And notice `gun=0x000000016fdfe420`: an address inside the `Game` that lives at `0x000000016fdfdef8`. `game_gun_place` was handed the real model, not a copy.

**12. Let the function finish, and read the matrix.**

```
(lldb) finish
(lldb) p game->gun.transform
(Matrix)  (m0 = 0.850000023, m4 = 0, m8 = -0, m12 = 0.159999996, m1 = -0, m5 = 0.850000023, m9 = -0, m13 = 1.48000002, m2 = 0, m6 = 0, m10 = 0.850000023, m14 = -0.419999987, m3 = 0, m7 = 0, m11 = 0, m15 = 1)
```

LLDB prints the fields in the order the struct declares them, which is row by row. Lay them out as a grid:

```
              col 1    col 2    col 3    col 4

   row x   |  0.85      0       -0       0.16  |     m0  m4  m8   m12
   row y   | -0         0.85    -0       1.48  |     m1  m5  m9   m13
   row z   |  0         0        0.85   -0.42  |     m2  m6  m10  m14
   row 4   |  0         0        0       1     |     m3  m7  m11  m15
```

It is the grid from Part 7 of the notebook. Column 1 is `r` times 0.85. Column 2 is `u` times 0.85. Column 3 is `-f` times 0.85: `-(0, 0, -1)` is (0, 0, 1), so `m10` is **plus** 0.85. Column 4 is `p`. No turning, only a shrink and a move.

**13. In what order will the seven meshes be drawn?** A model keeps, for each mesh, the number of the material it uses:

```
(lldb) parray 7 game->gun.meshMaterial
(int *) $1 = 0x00000075d8d78660 {
  [0] = 1
  [1] = 2
  [2] = 2
  [3] = 3
  [4] = 1
  [5] = 2
  [6] = 3
}
(lldb) p game->gun.materialCount
(int) 4
```

`parray 7` prints seven items of an array. Four materials: number 0 is raylib's own default, 1 is `body`, 2 is `wood` and 3 is `trim`. Now read the pattern body, wood, wood, trim, body, wood, trim against the gun's parts in alphabetical order:

| Mesh | Material | Part |
| ---- | -------- | ---- |
| 0 | 1 `body` | Barrel |
| 1 | 2 `wood` | Forend |
| 2 | 2 `wood` | Grip |
| 3 | 3 `trim` | Guard |
| 4 | 1 `body` | Receiver |
| 5 | 2 `wood` | Stock |
| 6 | 3 `trim` | Tube |

It fits. The tube is mesh 6, drawn after the receiver, mesh 4. Yet in Figure 11 of the notebook the receiver covers the back end of the tube. The order of drawing does not decide what you see. The depth test does, pixel by pixel, and it is on while the gun is drawn.

**14. Turn the player's head, by hand.** Turn right by 0.5 radians and look up by 0.3. `expr` changes a variable in the running program:

```
(lldb) expr game->player.yaw = 0.5f
(float) $2 = 0.5
(lldb) expr game->player.pitch = 0.3f
(float) $3 = 0.300000012
(lldb) continue
```

`continue` runs on. The rest of this frame is drawn, the next frame is updated, and the program stops at breakpoint 1 again, in the next frame's `game_draw_gun`. No mouse moved in the hidden window, so the yaw and pitch you set are still there.

**15. The new forward arrow and the new point.**

```
(lldb) next
(lldb) frame variable f
(Vector3) f = (x = 0.45801273, y = 0.295520216, z = -0.838386654)
(lldb) next
(lldb) frame variable p
(Vector3) p = (x = 0.363948137, y = 1.61394441, z = -0.332469851)
```

These are the second placement of Part 6 of the notebook, which gave f = (0.4580, 0.2955, -0.8384) and p = (0.3639, 1.6139, -0.3325) by hand. This time all three numbers of `p` differ from the eye's, because forward, right and up no longer lie along the world's axes.

**16. How far is the gun from the eye now?** LLDB can call a raylib function for you. It needs to be told the return type, so put `(float)` in front:

```
(lldb) p (float)Vector3Distance(p, game->player.position)
(float) 0.500399828
```

Half a meter, as the Pythagorean sum in the notebook said: the square root of 0.2504.

**17. The new matrix.**

```
(lldb) next
(lldb) p game->gun.transform
(Matrix)  (m0 = 0.745945215, m4 = -0.120427966, m8 = -0.389310837, m12 = 0.363948137, m1 = -0, m5 = 0.812036097, m9 = -0.251192182, m13 = 1.61394441, m2 = 0.407511741, m6 = 0.220441908, m10 = 0.712628662, m14 = -0.332469851, m3 = 0, m7 = 0, m11 = 0, m15 = 1)
```

As a grid:

```
              col 1     col 2     col 3     col 4

   row x   |  0.7459   -0.1204   -0.3893    0.3639  |
   row y   | -0         0.8120   -0.2512    1.6139  |
   row z   |  0.4075    0.2204    0.7126   -0.3325  |
   row 4   |  0         0         0         1       |
```

Now the matrix turns the gun. Check each column against the notebook:

| Column | Should be | By hand | LLDB |
| ------ | --------- | ------- | ---- |
| 1 | `r` × 0.85 | (0.8776, 0, 0.4794) × 0.85 = (0.7459, 0, 0.4075) | (0.7459, -0, 0.4075) |
| 2 | `u` × 0.85 | (-0.1417, 0.9553, 0.2593) × 0.85 = (-0.1204, 0.8120, 0.2204) | (-0.1204, 0.8120, 0.2204) |
| 3 | `-f` × 0.85 | (-0.4580, -0.2955, 0.8384) × 0.85 = (-0.3893, -0.2512, 0.7126) | (-0.3893, -0.2512, 0.7126) |
| 4 | `p` | (0.3639, 1.6139, -0.3325) | (0.3639, 1.6139, -0.3325) |

Every column agrees. Sixteen numbers, and each one means something you can name.

**18. Turn a quarter turn to the right, and look level again.**

```
(lldb) expr game->player.yaw = 1.5707964f
(float) $4 = 1.57079637
(lldb) expr game->player.pitch = 0.0f
(float) $5 = 0
(lldb) continue
(lldb) next
(lldb) next
(lldb) next
(lldb) frame variable f p
(Vector3) f = (x = 1, y = 0, z = 4.37113883E-8)
(Vector3) p = (x = 0.419999987, y = 1.48000002, z = 0.160000011)
(lldb) p (float)Vector3Distance(p, game->player.position)
(float) 0.500399828
```

1.5707964 is a quarter turn in radians (half of pi). Now you face +X. Compare `p` with step 8:

| Facing | `p` |
| ------ | --- |
| Up the map (-Z) | (0.16, 1.48, -0.42) |
| Right (+X) | (0.42, 1.48, 0.16) |

The 0.42 has moved from z to x, because forward is now +X. The 0.16 has moved from x to z, because your right hand is now down the map. The height has not changed. The distance is the same 0.500399828 for the third time. The gun swung round you like a hand on a clock.

The `4.37113883E-8` is 0.0000000437: the cosine of a quarter turn should be exactly 0, but a `float` cannot hold pi exactly, so a tiny crumb is left over. It moves the gun by less than a twenty-millionth of a meter.

**19. Catch the colour mask being shut.** Breakpoints work on raylib's own functions too, even though raylib was built without the debugger's line numbers:

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name rlColorMask
Breakpoint 2: where = gun`rlColorMask, address = 0x00000001000165b8
(lldb) continue
Process 77854 resuming
Process 77854 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000165b8 gun`rlColorMask
gun`rlColorMask:
->  0x1000165b8 <+0>: adrp   x8, 259
    0x1000165bc <+4>: ldr    x4, [x8, #0x9f8]
    0x1000165c0 <+8>: br     x4

gun`rlSetCullFace:
    0x1000165c4 <+0>: cmp    w0, #0x1
Target 0: (gun) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x00000001000165b8 gun`rlColorMask
     frame #1: 0x0000000100001df0 gun`game_draw_viewmodel(game=0x000000016fdfdef8) at game.c:349:5
     frame #2: 0x0000000100001b28 gun`game_draw_world(game=0x000000016fdfdef8, camera=Camera3D @ 0x000000016fdfde24) at game.c:369:21
     frame #3: 0x0000000100001704 gun`game_draw(game=0x000000016fdfdef8) at game.c:476:5
     frame #4: 0x0000000100001298 gun`game_frame(game=0x000000016fdfdef8) at game.c:500:5
     frame #5: 0x000000010000125c gun`game_run(game=0x000000016fdfdef8) at game.c:515:9
     frame #6: 0x00000001000029c8 gun`main at main.c:22:5
     frame #7: 0x0000000198774f90 dyld`start + 6652
(lldb) register read w0 w1 w2 w3
      w0 = 0x00000000
      w1 = 0x00000000
      w2 = 0x00000000
      w3 = 0x00000000
```

There is no source to show for raylib, so LLDB shows the machine instructions. You do not need to read them.

The backtrace shows who asked: `game_draw_viewmodel`, at `game.c:349`, called from `game_draw_world` at line 369.

`register read` shows the arguments. On this machine the first four arguments of a call travel in the registers `w0`, `w1`, `w2` and `w3`, so these are red, green, blue and alpha. All four are 0, which is `false`: the mask is shut.

Run on to the next call. (The lines showing where it stopped are left out; they are the same as before.)

```
(lldb) continue
(lldb) register read w0 w1 w2 w3
      w0 = 0x00000001
      w1 = 0x00000001
      w2 = 0x00000001
      w3 = 0x00000001
```

Now all four are 1, `true`. This is the second call, which opens the mask again. Between the two stops the game cleared the buffers with the colours protected, so only the depths were erased. It happens once a frame, just before the gun.

**20. Stop the game and leave.**

```
(lldb) kill
Process 77854 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the game at once, and its hidden window with it.

You watched a point being built from an eye and three arrows, one step to a line. You read a matrix and named every number in it. You turned your head with `expr` and saw the gun stay half a meter away three times running. A gun in your hands is one sum and sixteen numbers, worked out again every frame.

---

Next: [Week 27](../WEEK027/WEEK027.md).
