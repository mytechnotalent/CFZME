# Week 30a: Every Line and Every Step in LLDB

This is the second notebook of [Week 30](WEEK030.md), *The Whole Machine: A Guided Tour of the Finished Engine*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will stop at each stage of one frame, read the whole chain of calls from deep inside the engine, watch `health` change, pick up a piece, and win the game, all from the debugger.

---

## Review from Week 29

Week 29 added the last state to the game. Keep these in mind, because the steps below watch each of them change.

| Field of `Game` | Starts at | Changed by | When |
| --------------- | --------- | ---------- | ---- |
| `health` | 100 | `game_hurt` | Each frame a living drone is within 1.75 m: less `22 * dt` |
| `lost` | 0 | `game_hurt` | Set to 1 when `health` reaches 0 |
| `score` | 0 | `game_kill_drone` | Plus 100 for each drone destroyed |
| `god` | 0 | `game_cheat` | Set to 1 after G, O, D are pressed in order |
| `cheat_len` | 0 | `game_cheat` | Counts the letters of the cheat typed so far |

The HUD shows them: `game_hud_status` draws the health bar (2 pixels a point), the score and the `GOD` tag, and `game_hud_lost` draws **GAME OVER**.

---

## The source code

The code of this week is the finished game's hub: `engine/game.h`, `engine/game.c` and `engine/main.c`. The other nine modules are unchanged from the weeks that taught them.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "door.h"
#include "drone.h"
#include "effects.h"
#include "item.h"
#include "player.h"
#include "sfx.h"
#include "weapon.h"

#define HEALTH_MAX 100

typedef struct Game {
    Player player;            // Where the player is and the way they face.
    Door doors[DOOR_MAX];     // The sliding doors in the doorways.
    int door_count;           // How many doors are in use.
    Item items[ITEM_MAX];     // The inventory pieces to gather.
    int item_count;           // How many pieces are in use.
    Drone drones[DRONE_MAX];  // The hunter drones chasing the player.
    int drone_count;          // How many drones are in use.
    Weapon weapon;            // The shotgun's fire and flash timers.
    Blast blasts[BLAST_MAX];  // The fire blasts from destroyed drones.
    Model door_model;         // The textured sliding blast-door leaf.
    Model item_model;         // The textured inventory gear.
    Model exit_model;         // The textured exit pillar, tinted by state.
    Model drone;              // The textured hunter-drone body.
    Model rotor;              // The textured rotor, drawn on each motor.
    Model gun;                // The textured first-person shotgun.
    Sfx sfx;                  // The sound effects.
    int won;                  // One once the exit has been reached.
    int lost;                 // One once the player's health runs out.
    float health;             // The player's health, from HEALTH_MAX down.
    int score;                // Points earned for destroying drones.
    int god;                  // One once the GOD cheat makes the player safe.
    int cheat_len;            // How many letters of "GOD" have been typed.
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

#define HURT_RATE 22.0f

#define DRONE_SCORE 100

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Final Game");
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
    game->lost = 0;
    game->health = (float)HEALTH_MAX;
    game->score = 0;
    game->god = 0;
    game->cheat_len = 0;
    game->step_walked = 0.0f;
}

static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    drones_init(game->drones, &game->drone_count);
    weapon_init(&game->weapon);
    blasts_init(game->blasts);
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

static void game_kill_drone(Game *game, int i)
{
    blast_spawn(game->blasts, game->drones[i].pos);
    PlaySound(game->sfx.explosion);
    game->score += DRONE_SCORE;
}

static void game_fire(Game *game)
{
    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
    weapon_shoot(&game->weapon);
    PlaySound(game->sfx.shotgun);
    Vector3 aim = player_forward(&game->player);
    int hit = drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,
                           game->player.position, aim);
    if (hit >= 0) game_kill_drone(game, hit);
}

static void game_hurt(Game *game, float dt)
{
    if (game->god) return;
    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
    game->health -= HURT_RATE * dt;
    if (game->health > 0.0f) return;
    game->health = 0.0f;
    game->lost = 1;
}

static void game_cheat(Game *game)
{
    const int keys[3] = { KEY_G, KEY_O, KEY_D };
    if (!IsKeyPressed(keys[game->cheat_len])) return;
    game->cheat_len++;
    if (game->cheat_len < 3) return;
    game->god = 1;
    game->cheat_len = 0;
}

static void game_combat(Game *game, float dt)
{
    weapon_tick(&game->weapon, dt);
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
    blasts_update(game->blasts, dt);
    game_hurt(game, dt);
    game_fire(game);
}

static void game_update(Game *game, float dt)
{
    game_cheat(game);
    if (game->won || game->lost) return;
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
    blasts_draw(game->blasts);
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
    if (!game->won && !game->lost) game_draw_viewmodel(game);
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
    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
}

static void game_hud_status(Game *game)
{
    DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });
    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
    DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
    if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });
}

static void game_hud_lost(void)
{
    const char *text = "GAME OVER";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 220, 70, 60, 255 });
}

static void game_hud_end(Game *game)
{
    if (game->won) game_hud_win();
    if (game->lost) game_hud_lost();
    if (!game->won && !game->lost) game_hud_play(game);
}

static void game_crosshair(void)
{
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
    Color c = (Color){ 240, 240, 240, 230 };
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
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
    float reach = 0.42f - game->weapon.cooldown * 0.06f;
    Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));
    p = Vector3Add(p, Vector3Scale(r, 0.16f));
    return Vector3Add(p, Vector3Scale(u, -0.22f));
}

static void game_gun_flash(Vector3 tip)
{
    // The core first: the see-through glow drawn after it blends over it.
    DrawSphere(tip, 0.05f, (Color){ 255, 245, 200, 255 });
    DrawSphere(tip, 0.09f, (Color){ 255, 180, 60, 150 });
}

static void game_draw_gun(Game *game)
{
    Vector3 f = player_forward(&game->player);
    Vector3 p = game_gun_pos(game, f);
    game_gun_place(&game->gun, f, p);
    DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);
    if (game->weapon.muzzle > 0.0f) game_gun_flash(Vector3Add(p, Vector3Scale(f, 0.74f)));
}

static void game_hud(Game *game)
{
    game_hud_status(game);
    if (!game->won && !game->lost) game_crosshair();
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
- **`#include <raylib.h>`** Brings in the `Model` type.
- **`#include "door.h"`** Brings in `Door` and `DOOR_MAX`.
- **`#include "drone.h"`** Brings in `Drone` and `DRONE_MAX`.
- **`#include "effects.h"`** Brings in `Blast` and `BLAST_MAX`.
- **`#include "item.h"`** Brings in `Item` and `ITEM_MAX`.
- **`#include "player.h"`** Brings in `Player`.
- **`#include "sfx.h"`** Brings in `Sfx`.
- **`#include "weapon.h"`** Brings in `Weapon`.
- **`#define HEALTH_MAX 100`** The health the player starts with.
- **`typedef struct Game {`** Begins the one type that holds the whole game.
- **`Player player;`** The player: a position, a yaw and a pitch.
- **`Door doors[DOOR_MAX];`** Room for eight doors.
- **`int door_count;`** How many doors are in use: 4.
- **`Item items[ITEM_MAX];`** Room for eight pieces.
- **`int item_count;`** How many pieces are in use: 3.
- **`Drone drones[DRONE_MAX];`** Room for eight drones.
- **`int drone_count;`** How many drones are in use: 8.
- **`Weapon weapon;`** The shotgun's two timers.
- **`Blast blasts[BLAST_MAX];`** The pool of eight fire blasts.
- **`Model door_model;`** The door model, drawn four times.
- **`Model item_model;`** The gear model, drawn for each untaken piece.
- **`Model exit_model;`** The exit pillar model.
- **`Model drone;`** The drone body model, drawn for each living drone.
- **`Model rotor;`** The rotor model, drawn four times for each drone.
- **`Model gun;`** The shotgun model.
- **`Sfx sfx;`** The seven sounds.
- **`int won;`** 1 once the exit has been used with every piece.
- **`int lost;`** 1 once health has run out.
- **`float health;`** The player's health, from 100 down to 0.
- **`int score;`** The points so far.
- **`int god;`** 1 once the cheat is on.
- **`int cheat_len;`** How many letters of G, O, D have been typed.
- **`float step_walked;`** Meters walked since the last footstep sound.
- **`} Game;`** Ends the type and names it `Game`.
- **`void game_start(Game *game);`** Declares the function that opens and loads everything.
- **`void game_run(Game *game);`** Declares the function that runs frames until the window closes.
- **`void game_stop(Game *game);`** Declares the function that unloads and closes.

### `game.c`

**The top of the file**

- **`#include "game.h"`** The file's own header, first.
- **`#include "world.h"`** For `world_load`, `world_draw`, `world_collide`, `world_unload` and `world_textured_shader`.
- **`#include <raymath.h>`** For the vector functions such as `Vector3Distance`.
- **`#include <rlgl.h>`** For the depth clear before the gun is drawn.
- **`static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };`** Where the exit pillar stands, private to this file and never changed.
- **`#define FRAME_MAX 0.05f`** The longest step of time, in seconds, one frame may move the game.
- **`#define EXIT_RANGE 2.6f`** How near the player must be to use the exit.
- **`#define STEP_STRIDE 1.8f`** Meters walked between footstep sounds.
- **`#define HURT_RATE 22.0f`** Health lost each second while a drone touches.
- **`#define DRONE_SCORE 100`** Points for one drone.

**`game_open_window`**

- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Final Game");`** Opens the window.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`DisableCursor();`** Hides the pointer and keeps it in the window for mouse look.

**`game_crisp_tex`**

- **`if (t->id == 0) return;`** No texture in this slot: leave.
- **`GenTextureMipmaps(t);`** Makes smaller copies of the texture for distance.
- **`SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);`** Picks the sharpest filtering for slanted views.

**`game_crisp`**

- **`for (int i = 0; i < model.materialCount; i++) {`** For every material of the model.
- **`for (int m = 0; m < 12; m++)`** For each of its 12 texture slots.
- **`game_crisp_tex(&model.materials[i].maps[m].texture);`** Sharpen that slot's texture.

**`game_prop_model`**

- **`Model model = LoadModel(path);`** Reads the `.glb` file.
- **`game_crisp(model);`** Sharpens all its textures.
- **`world_mute_metal(model);`** Black metalness for every material that is not metal, before the shader goes on.
- **`for (int i = 0; i < model.materialCount; i++)`** For every material.
- **`model.materials[i].shader = world_textured_shader();`** Give it the level's shader.
- **`return model;`** Hands the finished model back.

**`game_make_models`**

- **`game->door_model = game_prop_model("assets/door.glb");`** Loads the door.
- **`game->item_model = game_prop_model("assets/item.glb");`** Loads the gear.
- **`game->exit_model = game_prop_model("assets/exit.glb");`** Loads the exit pillar.
- **`game->drone = game_prop_model("assets/drone.glb");`** Loads the drone body.
- **`game->rotor = game_prop_model("assets/rotor.glb");`** Loads the rotor.
- **`game->gun = game_prop_model("assets/gun.glb");`** Loads the shotgun.

**`game_reset_state`**

- **`game->won = 0;`** Not won.
- **`game->lost = 0;`** Not lost.
- **`game->health = (float)HEALTH_MAX;`** Full health, as a float.
- **`game->score = 0;`** No points.
- **`game->god = 0;`** The cheat is off.
- **`game->cheat_len = 0;`** No letters of the cheat typed.
- **`game->step_walked = 0.0f;`** No distance walked toward the next footstep.

**`game_reset`**

- **`player_init(&game->player);`** Puts the player at the start.
- **`doors_init(game->doors, &game->door_count);`** Fills the doors and their count.
- **`items_init(game->items, &game->item_count);`** Fills the pieces and their count.
- **`drones_init(game->drones, &game->drone_count);`** Fills the drones and their count.
- **`weapon_init(&game->weapon);`** Zeroes the gun's timers.
- **`blasts_init(game->blasts);`** Frees every blast slot.
- **`game_reset_state(game);`** Resets the flags, health, score and cheat.

**`game_footsteps`**

- **`game->step_walked += moved;`** Adds this frame's distance to the running total.
- **`if (game->step_walked < STEP_STRIDE) return;`** Not a full stride yet: leave.
- **`game->step_walked = 0.0f;`** A full stride: start counting again.
- **`PlaySound(game->sfx.step);`** Play one footstep.

**`game_move`**

- **`Vector3 was = game->player.position;`** Remembers the position before moving.
- **`player_turn(&game->player, dt);`** Aims the player.
- **`player_walk(&game->player, dt);`** Moves the player.
- **`world_collide(&game->player.position, PLAYER_RADIUS);`** Pushes the player out of walls and crates.
- **`doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);`** Pushes the player out of shut doors.
- **`doors_update(game->doors, game->door_count, dt);`** Slides every door one step.
- **`game_footsteps(game, Vector3Distance(was, game->player.position));`** Counts the distance really covered toward the next footstep.

**`game_try_exit`**

- **`if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;`** Too far from the exit: leave.
- **`if (items_taken(game->items, game->item_count) < game->item_count) {`** Are any pieces still missing?
- **`PlaySound(game->sfx.locked);`** If so, play the "locked" buzz.
- **`return;`** And leave.
- **`game->won = 1;`** Every piece is held: the game is won.
- **`PlaySound(game->sfx.win);`** Play the fanfare.

**`game_use`**

- **`if (!IsKeyPressed(KEY_E)) return;`** E did not go down this frame: leave.
- **`if (door_toggle_near(game->doors, game->door_count, game->player.position)) {`** Toggle the nearest door in reach. Was there one?
- **`PlaySound(game->sfx.door);`** If so, play the door sound.
- **`return;`** And leave: the E press is used up.
- **`game_try_exit(game);`** No door in reach: try the exit.

**`game_pickups`**

- **`if (items_collect(game->items, game->item_count, game->player.position)) {`** Collect a piece in reach. Was one just taken?
- **`PlaySound(game->sfx.pickup);`** If so, play the chime.

**`game_kill_drone`**

- **`blast_spawn(game->blasts, game->drones[i].pos);`** Start a fire blast where drone `i` is.
- **`PlaySound(game->sfx.explosion);`** Play the boom.
- **`game->score += DRONE_SCORE;`** Add 100 points.

**`game_fire`**

- **`if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;`** No click this frame, or the gun is still cooling: leave.
- **`weapon_shoot(&game->weapon);`** Start the cooldown and the flash.
- **`PlaySound(game->sfx.shotgun);`** Play the shot.
- **`Vector3 aim = player_forward(&game->player);`** The direction the player looks.
- **`int hit = drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,`** The index of the nearest drone in the aim cone that no wall or shut door hides, or -1.
- **`game->player.position, aim);`** The rest of that call: where the shot starts and which way it goes.
- **`if (hit >= 0) game_kill_drone(game, hit);`** If one was hit, give it its blast, boom and points.

**`game_hurt`**

- **`if (game->god) return;`** God mode: no damage.
- **`if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;`** No drone is touching: leave.
- **`game->health -= HURT_RATE * dt;`** Take away 22 health a second, scaled by the frame's length.
- **`if (game->health > 0.0f) return;`** Still alive: leave.
- **`game->health = 0.0f;`** Pin health at exactly zero.
- **`game->lost = 1;`** The game is lost.

**`game_cheat`**

- **`const int keys[3] = { KEY_G, KEY_O, KEY_D };`** The cheat as three key codes.
- **`if (!IsKeyPressed(keys[game->cheat_len])) return;`** The next expected key was not pressed: leave.
- **`game->cheat_len++;`** Count the letter.
- **`if (game->cheat_len < 3) return;`** Not all three yet: leave.
- **`game->god = 1;`** All three: god mode on.
- **`game->cheat_len = 0;`** Start the count again, so the array is never read past its end.

**`game_combat`**

- **`weapon_tick(&game->weapon, dt);`** Count the gun's timers down.
- **`drones_update(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, dt);`** Fly every living drone at the player and keep it out of walls and shut doors.
- **`blasts_update(game->blasts, dt);`** Age the fire blasts.
- **`game_hurt(game, dt);`** Drain health if a drone is touching.
- **`game_fire(game);`** Fire if the button was clicked.

**`game_update`**

- **`game_cheat(game);`** Watch for the cheat, in every state.
- **`if (game->won || game->lost) return;`** The game is over: change nothing more.
- **`game_move(game, dt);`** Move the player and the doors.
- **`game_use(game);`** Handle the E key.
- **`game_pickups(game);`** Collect a piece in reach.
- **`game_combat(game, dt);`** Run the fight.

**`game_draw_door`**

- **`float angle = door.along_x ? 0.0f : 90.0f;`** No turn for an along-X door, a quarter turn for the others.
- **`DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the door model at the slab's position, turned by `angle` about Y, full size, untinted.

**`game_draw_doors`**

- **`for (int i = 0; i < game->door_count; i++) {`** For every door.
- **`game_draw_door(game, game->doors[i]);`** Draw it.

**`game_draw_item`**

- **`DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 }, (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the gear at the piece's position, turned about Y by 60 degrees for each second the program has run.

**`game_draw_items`**

- **`for (int i = 0; i < game->item_count; i++) {`** For every piece.
- **`if (!game->items[i].taken) game_draw_item(game, game->items[i]);`** Draw it if it has not been taken.

**`game_draw_exit`**

- **`int open = items_taken(game->items, game->item_count) >= game->item_count;`** 1 if every piece has been taken.
- **`Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };`** Green if open, red if not.
- **`DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, color);`** Draws the pillar at its spot, unturned, tinted with that colour.

**`game_draw_rotor`**

- **`Vector3 at = { drone.pos.x + sx * DRONE_MOTOR_OFF, drone.pos.y + DRONE_ROTOR_Y, drone.pos.z + sz * DRONE_MOTOR_OFF };`** The place of one motor: out along X and Z by the signs given, and a little up.
- **`DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, drone.spin * sx * sz, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the rotor there, turned by the spin angle, backward on two of the four corners.

**`game_draw_drone`**

- **`DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the drone's body at its position.
- **`for (int i = 0; i < 4; i++)`** For each of the four corners.
- **`game_draw_rotor(game, drone, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);`** Draw that corner's rotor; the two low bits of `i` pick the signs.

**`game_draw_drones`**

- **`for (int i = 0; i < game->drone_count; i++) {`** For every drone.
- **`if (game->drones[i].alive) game_draw_drone(game, game->drones[i]);`** Draw it if it is alive.

**`game_draw_combat`**

- **`game_draw_drones(game);`** The drones.
- **`blasts_draw(game->blasts);`** Then the see-through fire, over them.

**The forward declaration**

- **`static void game_draw_gun(Game *game);`** Tells the compiler that `game_draw_gun` exists further down, so the next function may call it.

**`game_draw_viewmodel`**

- **`rlDrawRenderBatchActive();`** Sends what is queued so far, so the scene is finished.
- **`rlColorMask(false, false, false, false);`** Stops the card writing colour.
- **`rlClearScreenBuffers();`** Clears; with colour off, only the depth goes.
- **`rlColorMask(true, true, true, true);`** Colour on again.
- **`game_draw_gun(game);`** Draws the gun, which no wall can now hide.

**`game_draw_world`**

- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`world_draw(camera);`** Draws the level.
- **`game_draw_doors(game);`** Draws the doors.
- **`game_draw_items(game);`** Draws the untaken pieces.
- **`game_draw_exit(game);`** Draws the exit pillar.
- **`game_draw_combat(game);`** Draws the drones and the blasts.
- **`if (!game->won && !game->lost) game_draw_viewmodel(game);`** Draws the gun, while the game is still being played.
- **`EndMode3D();`** Ends 3D drawing.

**`game_hud_win`**

- **`const char *text = "YOU WIN";`** The message.
- **`int width = MeasureText(text, 80);`** Its width in pixels at size 80.
- **`DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 46, 255, 138, 255 });`** Draws it centered, in green.

**`game_hud_play`**

- **`int have = items_taken(game->items, game->item_count);`** Pieces taken so far.
- **`int left = drones_alive(game->drones, game->drone_count);`** Drones still flying.
- **`DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);`** Draws the two counts at the top left.
- **`DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);`** Draws the controls hint under them.

**`game_hud_status`**

- **`DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });`** The dark background of the health bar.
- **`DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });`** The red bar, 2 pixels wide for each point of health.
- **`DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);`** The score.
- **`if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });`** A yellow tag while god mode is on.

**`game_hud_lost`**

- **`const char *text = "GAME OVER";`** The message.
- **`int width = MeasureText(text, 80);`** Its width in pixels at size 80.
- **`DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 220, 70, 60, 255 });`** Draws it centered, in red.

**`game_hud_end`**

- **`if (game->won) game_hud_win();`** Won: the win message.
- **`if (game->lost) game_hud_lost();`** Lost: the game-over message.
- **`if (!game->won && !game->lost) game_hud_play(game);`** Neither: the playing HUD.

**`game_crosshair`**

- **`int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;`** The center of the screen.
- **`Color c = (Color){ 240, 240, 240, 230 };`** A near-white, slightly see-through.
- **`DrawLine(cx - 13, cy, cx - 5, cy, c);`** The left arm.
- **`DrawLine(cx + 5, cy, cx + 13, cy, c);`** The right arm.
- **`DrawLine(cx, cy - 13, cx, cy - 5, c);`** The top arm.
- **`DrawLine(cx, cy + 5, cx, cy + 13, c);`** The bottom arm.
- **`DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);`** The dot in the middle.

**`game_gun_place`**

- **`Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));`** The camera's right: forward crossed with straight-up, scaled to length 1.
- **`Vector3 u = Vector3CrossProduct(r, f);`** The camera's up: right crossed with forward.
- **`float s = 0.85f;`** The gun's scale.
- **`Matrix m = { r.x * s, u.x * s, -f.x * s, p.x, r.y * s, u.y * s, -f.y * s, p.y, r.z * s, u.z * s, -f.z * s, p.z, 0.0f, 0.0f, 0.0f, 1.0f };`** A matrix whose columns are right, up, backward and the position: it turns, scales and places the gun.
- **`gun->transform = m;`** Stores the matrix in the model for the next draw.

**`game_gun_pos`**

- **`Camera3D cam = player_camera(&game->player);`** The camera, for the eye position.
- **`Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));`** The camera's right.
- **`Vector3 u = Vector3CrossProduct(r, f);`** The camera's up.
- **`float reach = 0.42f - game->weapon.cooldown * 0.06f;`** How far forward to hold the gun; shorter just after a shot.
- **`Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));`** From the eye, forward by `reach`.
- **`p = Vector3Add(p, Vector3Scale(r, 0.16f));`** Then 0.16 m to the right.
- **`return Vector3Add(p, Vector3Scale(u, -0.22f));`** Then 0.22 m down.

**`game_gun_flash`**

- **`DrawSphere(tip, 0.05f, (Color){ 255, 245, 200, 255 });`** The pale core, drawn first.
- **`DrawSphere(tip, 0.09f, (Color){ 255, 180, 60, 150 });`** A see-through orange glow over it.

**`game_draw_gun`**

- **`Vector3 f = player_forward(&game->player);`** The direction the player looks.
- **`Vector3 p = game_gun_pos(game, f);`** Where to hang the gun.
- **`game_gun_place(&game->gun, f, p);`** Sets the gun's matrix.
- **`DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);`** Draws the gun; the matrix holds its place and size.
- **`if (game->weapon.muzzle > 0.0f) game_gun_flash(Vector3Add(p, Vector3Scale(f, 0.74f)));`** While the flash timer runs, draw the flash 0.74 m further forward.

**`game_hud`**

- **`game_hud_status(game);`** The health bar and score, always.
- **`if (!game->won && !game->lost) game_crosshair();`** The crosshair, while playing.
- **`game_hud_end(game);`** The right message, or the playing HUD.

**`game_draw`**

- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near black.
- **`game_draw_world(game, camera);`** The 3D scene.
- **`game_hud(game);`** The flat overlay.
- **`EndDrawing();`** Shows the frame and waits out the rest of its time.

**`game_dt`**

- **`float dt = GetFrameTime();`** The seconds the last frame took.
- **`return dt > FRAME_MAX ? FRAME_MAX : dt;`** That number, or 0.05 if it is bigger.

**`game_frame`**

- **`game_update(game, game_dt());`** Updates with the seconds the last frame took, at most 0.05.
- **`game_draw(game);`** Draws.

**`game_start`**

- **`game_open_window();`** The window first; nothing loads without it.
- **`world_load();`** The shader, the level and the lightmap.
- **`sfx_load(&game->sfx);`** The audio device and the seven sounds.
- **`game_make_models(game);`** The six props, which borrow the level's shader.
- **`game_reset(game);`** Every piece of state to its start.

**`game_run`**

- **`while (!WindowShouldClose()) {`** Until Esc is pressed or the window is closed.
- **`game_frame(game);`** Run one frame.

**`game_drop_models`**

- **`UnloadModel(game->door_model);`** Gives the door model back.
- **`UnloadModel(game->item_model);`** The gear.
- **`UnloadModel(game->exit_model);`** The exit pillar.
- **`UnloadModel(game->drone);`** The drone body.
- **`UnloadModel(game->rotor);`** The rotor.
- **`UnloadModel(game->gun);`** The shotgun.

**`game_stop`**

- **`game_drop_models(game);`** Unloads the six models.
- **`sfx_unload(&game->sfx);`** Unloads the sounds and closes the audio device.
- **`world_unload();`** Unloads the level, the lightmap and the shader.
- **`CloseWindow();`** Closes the window, last.

### `main.c`

- **`#include "game.h"`** For the `Game` type and the three public functions.
- **`int main(void)`** Where the program starts.
- **`Game game;`** The one variable that holds the whole game.
- **`game_start(&game);`** Opens and loads everything.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Unloads and closes.
- **`return 0;`** Ends the program with success.

### The build files and the tool

This week's `Makefile`, `build.sh` and `module_map.py` are walked line by line in Part 9 of the [notebook](WEEK030.md). In one line each: the `Makefile` runs `make` in `../engine`; `build.sh` runs `../engine/build.sh`; `module_map.py` reads the engine's source and prints its module map.

---

## How to open the program in LLDB

A game that grabs the mouse is awkward to debug. When it stops at a breakpoint its window freezes, still holding the pointer. So make a **debug copy** of the engine that keeps its window hidden, leaves the mouse alone and plays no sound. You are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the engine to a folder beside it, so that `../lib` still leads to the same place:

```
cp -R engine enginedbg
cd enginedbg
```

Make three small changes in the copy. Keep the line count the same, so LLDB's line numbers match the real files.

In `game.c`, in `game_open_window`, change the first and the last line:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Final Game");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

In `sfx.c`, in `sfx_load`, add a call on the end of the first line:

```c
    InitAudioDevice(); SetMasterVolume(0.0f);
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. `SetMasterVolume(0.0f)` turns the volume of every sound to zero. The game still runs every frame and still "plays" every sound; you just do not see or hear it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o engine
lldb ./engine
```

Every piece of output below is real. It was captured from exactly such a copy. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `enginedbg` folder when you are done.

> **Watch out:** a hidden window gets no keys and no mouse. So wherever the game would need your hands, the steps below use the debugger instead: they move the player by writing to `game->player.position`, and they call the engine's own functions with `p` and `expr`.

---

## Every step

### A. The game before its first frame

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = engine`game_frame + 16 at game.c:633:17, address = 0x00000001000012d8
(lldb) run
```

raylib prints its loading log, and then:

```
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000012d8 engine`game_frame(game=0x000000016fdfde68) at game.c:633:17
   630 	 */
   631 	static void game_frame(Game *game)
   632 	{
-> 633 	    game_update(game, game_dt());
    	                ^
   634 	    game_draw(game);
   635 	}
   636 	
Target 0: (engine) stopped.
```

Line 633 of `game.c` is the first line of `game_frame`. Everything is loaded and `game_reset` has run. No frame has been updated or drawn yet.

**2. How big is the whole game?**

```
(lldb) p sizeof(Game)
(unsigned long) 1904
```

1,904 bytes. Every door, piece, drone, model handle, sound handle, flag and counter of the game fits in less than two thousand bytes. (The models' meshes and textures live elsewhere, in memory raylib asked for; the struct holds only the handles to them.)

**3. Look at what `game_reset` made.**

```
(lldb) frame variable game->player
(Player) game->player = {
  position = (x = 0, y = 1.70000005, z = 0)
  yaw = 0
  pitch = 0
}
(lldb) p game->health
(float) 100
(lldb) p game->score
(int) 0
(lldb) p game->door_count
(int) 4
(lldb) p game->item_count
(int) 3
(lldb) p game->drone_count
(int) 8
(lldb) p game->doors[2]
(Door) {
  center = (x = 0, y = 0, z = -6.25)
  along_x = 1
  open = 0
  target = 0
}
(lldb) p game->items[0]
(Item) {
  pos = (x = 0, y = 1.25, z = -3)
  taken = 0
}
(lldb) p game->drones[0]
(Drone) {
  pos = (x = -3, y = 1.39999998, z = -5)
  spin = 0
  alive = 1
  slide = (x = 1.36091251E-35, y = 2.80259693E-45, z = 0)
  dodge = 0
}
(lldb) p game->weapon
(Weapon)  (cooldown = 0, muzzle = 0)
```

Each value comes from one `_init` function:

| Value | Set by |
| ----- | ------ |
| The player at (0, 1.7, 0), `yaw` 0, `pitch` 0 | `player_init` |
| `health` 100, `score` 0 | `game_reset_state` |
| `door_count` 4, and door 2 shut at (0, 0, -6.25) | `doors_init` |
| `item_count` 3, and piece 0 untaken at (0, 1.25, -3) | `items_init` |
| `drone_count` 8, and drone 0 alive at (-3, 1.4, -5) | `drones_init` |
| The gun's timers at 0 | `weapon_init` |

Each drone also has `slide` and `dodge`. `drones_init` sets `dodge` to 0 and leaves `slide` with whatever bytes were in that memory, which is why it prints as a tiny meaningless number. It is read only while `dodge` is above 0, and `drone_notice` sets the two together.

The player's Y prints as `1.70000005` and the drone's as `1.39999998`. A `float` cannot hold 1.7 or 1.4 exactly, so it holds the nearest value it can.

**4. Look at what `game_start` loaded.**

```
(lldb) p game->sfx.step.frameCount
(unsigned int) 15434
(lldb) p game->door_model.meshCount
(int) 3
(lldb) p game->drone.meshCount
(int) 30
```

The footstep sound is 15,434 samples long: at 44,100 samples a second, that is 0.35 seconds. The door model has 3 meshes and the drone body has 30, the same counts raylib printed in its loading log.

### B. One frame, stage by stage

**5. Let the first frame go by.**

```
(lldb) continue
UNSUPPORTED (log once): POSSIBLE ISSUE: unit 4 GLD_TEXTURE_INDEX_2D is unloadable and bound to sampler type (Float) - using zero texture because texture unloadable
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000012d8 engine`game_frame(game=0x000000016fdfde68) at game.c:633:17
   630 	 */
   631 	static void game_frame(Game *game)
   632 	{
-> 633 	    game_update(game, game_dt());
    	                ^
   634 	    game_draw(game);
   635 	}
   636 	
Target 0: (engine) stopped.
```

`continue` ran one whole frame and stopped at `game_frame` again. The line that begins `UNSUPPORTED` comes from the Mac's graphics driver the first time a prop is drawn. The shader has a slot for the lightmap picture and the props have no lightmap; the shader only reads that picture for the level, so nothing is wrong.

The first frame is not a good one to study, because its `dt` is 0: no frame came before it. So the tour below is of frame 2.

**6. Set a breakpoint on every stage.** `--one-shot true` makes a breakpoint that deletes itself the first time it is hit, so each of these stops once and then gets out of the way.

```
(lldb) breakpoint set --name game_update --one-shot true
Breakpoint 2: where = engine`game_update + 20 at game.c:293:16, address = 0x0000000100001668
(lldb) breakpoint set --name game_move --one-shot true
Breakpoint 3: where = engine`game_move + 20 at game.c:157:19, address = 0x0000000100001898
(lldb) breakpoint set --name box_push --one-shot true
Breakpoint 4: where = engine`box_push + 36 at box.c:63:20, address = 0x0000000100004cdc
(lldb) breakpoint set --name game_use --one-shot true
Breakpoint 5: where = engine`game_use + 16 at game.c:189:10, address = 0x000000010000195c
(lldb) breakpoint set --name game_pickups --one-shot true
Breakpoint 6: where = engine`game_pickups + 16 at game.c:204:23, address = 0x00000001000019e8
(lldb) breakpoint set --name game_combat --one-shot true
Breakpoint 7: where = engine`game_combat + 20 at game.c:277:18, address = 0x0000000100001a58
(lldb) breakpoint set --name drone_chase --one-shot true
Breakpoint 8: where = engine`drone_chase + 32 at drone.c:71:33, address = 0x0000000100005544
(lldb) breakpoint set --name game_hurt --one-shot true
Breakpoint 9: where = engine`game_hurt + 20 at game.c:246:9, address = 0x0000000100001c4c
(lldb) breakpoint set --name game_fire --one-shot true
Breakpoint 10: where = engine`game_fire + 16 at game.c:229:10, address = 0x0000000100001cf8
(lldb) breakpoint set --name game_draw --one-shot true
Breakpoint 11: where = engine`game_draw + 16 at game.c:607:38, address = 0x000000010000173c
(lldb) breakpoint set --name game_draw_door --one-shot true
Breakpoint 12: where = engine`game_draw_door + 28 at game.c:309:24, address = 0x0000000100002238
(lldb) breakpoint set --name game_draw_gun --one-shot true
Breakpoint 13: where = engine`game_draw_gun + 16 at game.c:581:33, address = 0x0000000100002758
(lldb) breakpoint set --name game_hud_play --one-shot true
Breakpoint 14: where = engine`game_hud_play + 16 at game.c:471:28, address = 0x0000000100003118
```

The file and line LLDB prints for each one is a small map of `game.c` by itself.

**7. Stage 1: `game_update`.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 2
       frame #0: 0x0000000100001668 engine`game_update(game=0x000000016fdfde68, dt=0.0500000007) at game.c:293:16
   290 	 */
   291 	static void game_update(Game *game, float dt)
   292 	{
-> 293 	    game_cheat(game);
    	               ^
   294 	    if (game->won || game->lost) return;
   295 	    game_move(game, dt);
   296 	    game_use(game);
Target 0: (engine) stopped.
(lldb) frame variable dt
(float) dt = 0.0500000007
```

Look at `dt`: exactly 0.05 seconds, which prints as `0.0500000007`. That is `FRAME_MAX`. The first frame really took longer than that, because the first time anything is drawn the graphics card must be sent every texture of the game. `game_dt` cut it down, so that nothing jumps.

**8. Stage 2: `game_move`.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 3
       frame #0: 0x0000000100001898 engine`game_move(game=0x000000016fdfde68, dt=0.0500000007) at game.c:157:19
   154 	 */
   155 	static void game_move(Game *game, float dt)
   156 	{
-> 157 	    Vector3 was = game->player.position;
    	                  ^
   158 	    player_turn(&game->player, dt);
   159 	    player_walk(&game->player, dt);
   160 	    world_collide(&game->player.position, PLAYER_RADIUS);
Target 0: (engine) stopped.
```

**9. Deep inside: `box_push`, and the whole chain of calls.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 4
       frame #0: 0x0000000100004cdc engine`box_push(box=(min_x = -6.5, min_z = 6, max_x = 19, max_z = 6.5), pos=0x000000016fdfde68, radius=0.349999994) at box.c:63:20
   60  	
   61  	void box_push(Box box, Vector3 *pos, float radius)
   62  	{
-> 63  	    float lx = box.min_x - radius, hx = box.max_x + radius;
    	                   ^
   64  	    float lz = box.min_z - radius, hz = box.max_z + radius;
   65  	    if (pos->x <= lx || pos->x >= hx || pos->z <= lz || pos->z >= hz) {
   66  	        return;
Target 0: (engine) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 4
   * frame #0: 0x0000000100004cdc engine`box_push(box=(min_x = -6.5, min_z = 6, max_x = 19, max_z = 6.5), pos=0x000000016fdfde68, radius=0.349999994) at box.c:63:20
     frame #1: 0x0000000100003710 engine`world_collide(pos=0x000000016fdfde68, radius=0.349999994) at world.c:210:9
     frame #2: 0x00000001000018dc engine`game_move(game=0x000000016fdfde68, dt=0.0500000007) at game.c:160:5
     frame #3: 0x00000001000016a0 engine`game_update(game=0x000000016fdfde68, dt=0.0500000007) at game.c:295:5
     frame #4: 0x00000001000012ec engine`game_frame(game=0x000000016fdfde68) at game.c:633:5
     frame #5: 0x00000001000012b8 engine`game_run(game=0x000000016fdfde68) at game.c:649:9
     frame #6: 0x0000000100001038 engine`main at main.c:22:5
     frame #7: 0x0000000198774f90 dyld`start + 6652
(lldb) frame variable
(Box) box = (min_x = -6.5, min_z = 6, max_x = 19, max_z = 6.5)
(Vector3 *) pos = 0x000000016fdfde68
(float) radius = 0.349999994
(float) lx = 1.38566171E+29
(float) hx = 0
(float) lz = 0
(float) hz = 1
```

`bt` is short for **backtrace**: the list of functions that are in the middle of running right now, innermost first. Read it from the bottom up and it is one branch of the call tree from the notebook:

```
   main  ->  game_run  ->  game_frame  ->  game_update  ->  game_move
         ->  world_collide  ->  box_push
```

Seven functions deep, and every name says what it is doing. `frame #7`, `dyld start`, is macOS itself, which called `main`.

`box` is the first row of `WORLD_BOXES`: the outer wall on the near side. `pos` is `0x000000016fdfde68`, which is the very same address as `game` in every frame above it. The player is the first field of the `Game` struct and the position is the first field of the player, so all three start at the same byte.

The four locals `lx`, `hx`, `lz`, `hz` hold junk (`1.38566171E+29` and the like). The breakpoint stopped before line 63 ran, so they have not been given values yet. A local variable in C is not zero until you set it.

**10. Stages 3 and 4: `game_use` and `game_pickups`.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 5
       frame #0: 0x000000010000195c engine`game_use(game=0x000000016fdfde68) at game.c:189:10
   186 	 */
   187 	static void game_use(Game *game)
   188 	{
-> 189 	    if (!IsKeyPressed(KEY_E)) return;
    	         ^
   190 	    if (door_toggle_near(game->doors, game->door_count, game->player.position)) {
   191 	        PlaySound(game->sfx.door);
   192 	        return;
Target 0: (engine) stopped.
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 6
       frame #0: 0x00000001000019e8 engine`game_pickups(game=0x000000016fdfde68) at game.c:204:23
   201 	 */
   202 	static void game_pickups(Game *game)
   203 	{
-> 204 	    if (items_collect(game->items, game->item_count, game->player.position)) {
    	                      ^
   205 	        PlaySound(game->sfx.pickup);
   206 	    }
   207 	}
Target 0: (engine) stopped.
```

**11. Stage 5: `game_combat`.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 7
       frame #0: 0x0000000100001a58 engine`game_combat(game=0x000000016fdfde68, dt=0.0500000007) at game.c:277:18
   274 	 */
   275 	static void game_combat(Game *game, float dt)
   276 	{
-> 277 	    weapon_tick(&game->weapon, dt);
    	                 ^
   278 	    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
   279 	                  game->player.position, dt);
   280 	    blasts_update(game->blasts, dt);
Target 0: (engine) stopped.
```

**12. Deep inside again: `drone_chase`.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 8
       frame #0: 0x0000000100005544 engine`drone_chase(drone=0x000000016fdfdfc4, target=(x = 0, y = 1.70000005, z = 0), dt=0.0500000007) at drone.c:71:33
   68  	 */
   69  	static void drone_chase(Drone *drone, Vector3 target, float dt)
   70  	{
-> 71  	    Vector3 way = drone_heading(drone, target, dt);
    	                                ^
   72  	    drone->pos.x += way.x * DRONE_SPEED * dt;
   73  	    drone->pos.z += way.z * DRONE_SPEED * dt;
   74  	    drone->pos.y = DRONE_FLY_Y + 0.0625f * sinf(drone->spin * DEG2RAD * 0.125f);
Target 0: (engine) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 8
   * frame #0: 0x0000000100005544 engine`drone_chase(drone=0x000000016fdfdfc4, target=(x = 0, y = 1.70000005, z = 0), dt=0.0500000007) at drone.c:71:33
     frame #1: 0x00000001000050b8 engine`drone_fly(drone=0x000000016fdfdfc4, doors=0x000000016fdfde7c, door_count=4, target=(x = 0, y = 1.70000005, z = 0), dt=0.0500000007) at drone.c:107:5
     frame #2: 0x0000000100005040 engine`drones_update(drones=0x000000016fdfdfc4, count=8, doors=0x000000016fdfde7c, door_count=4, target=(x = 0, y = 1.70000005, z = 0), dt=0.0500000007) at drone.c:161:30
     frame #3: 0x0000000100001aa0 engine`game_combat(game=0x000000016fdfde68, dt=0.0500000007) at game.c:278:5
     frame #4: 0x00000001000016bc engine`game_update(game=0x000000016fdfde68, dt=0.0500000007) at game.c:298:5
     frame #5: 0x00000001000012ec engine`game_frame(game=0x000000016fdfde68) at game.c:633:5
     frame #6: 0x00000001000012b8 engine`game_run(game=0x000000016fdfde68) at game.c:649:9
     frame #7: 0x0000000100001038 engine`main at main.c:22:5
     frame #8: 0x0000000198774f90 dyld`start + 6652
(lldb) frame variable target dt
(Vector3) target = (x = 0, y = 1.70000005, z = 0)
(float) dt = 0.0500000007
(lldb) p *drone
(Drone) {
  pos = (x = -3, y = 1.39999998, z = -5)
  spin = 0
  alive = 1
  slide = (x = 1.36091251E-35, y = 2.80259693E-45, z = 0)
  dodge = 0
}
```

This backtrace is a different branch of the same tree:

```
   main  ->  game_run  ->  game_frame  ->  game_update  ->  game_combat
         ->  drones_update  ->  drone_fly  ->  drone_chase
```

The top four frames are the same as in step 9. Only the last four differ. `drones` in `drones_update` is `0x000000016fdfdfc4`, a little way above `game` at `0x000000016fdfde68`: the drones array is inside the `Game` struct.

**13. Let `drone_chase` finish, and look at the drone again.**

```
(lldb) finish
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x00000001000050b8 engine`drone_fly(drone=0x000000016fdfdfc4, doors=0x000000016fdfde7c, door_count=4, target=(x = 0, y = 1.70000005, z = 0), dt=0.0500000007) at drone.c:108:22
   105 	{
   106 	    Vector3 was = drone->pos;
   107 	    drone_chase(drone, target, dt);
-> 108 	    Vector3 wanted = drone->pos;
    	                     ^
   109 	    world_collide(&drone->pos, DRONE_RADIUS);
   110 	    doors_collide(doors, door_count, &drone->pos, DRONE_RADIUS);
   111 	    drone_notice(drone, Vector3Subtract(wanted, was), wanted);
Target 0: (engine) stopped.
(lldb) p *drone
(Drone) {
  pos = (x = -2.96655774, y = 1.39999998, z = -4.94426298)
  spin = 0
  alive = 1
  slide = (x = 1.36091251E-35, y = 2.80259693E-45, z = 0)
  dodge = 0
}
```

`finish` runs to the end of `drone_chase` and stops back in its caller, `drone_fly`, before the walls have had their say. In one frame the drone went from (-3, -5) to (-2.967, -4.944). That is 6.5 cm, which is 1.3 m a second times the 0.05 seconds of `dt`. In a normal frame it moves about 2 centimeters.

**14. Stage 6: `game_hurt`, stepped.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 9
       frame #0: 0x0000000100001c4c engine`game_hurt(game=0x000000016fdfde68, dt=0.0500000007) at game.c:246:9
   243 	 */
   244 	static void game_hurt(Game *game, float dt)
   245 	{
-> 246 	    if (game->god) return;
    	        ^
   247 	    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
   248 	    game->health -= HURT_RATE * dt;
   249 	    if (game->health > 0.0f) return;
Target 0: (engine) stopped.
(lldb) next
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100001c60 engine`game_hurt(game=0x000000016fdfde68, dt=0.0500000007) at game.c:247:22
   244 	static void game_hurt(Game *game, float dt)
   245 	{
   246 	    if (game->god) return;
-> 247 	    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
    	                     ^
   248 	    game->health -= HURT_RATE * dt;
   249 	    if (game->health > 0.0f) return;
   250 	    game->health = 0.0f;
Target 0: (engine) stopped.
(lldb) next
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100001cdc engine`game_hurt(game=0x000000016fdfde68, dt=0.0500000007) at game.c:252:1
   249 	    if (game->health > 0.0f) return;
   250 	    game->health = 0.0f;
   251 	    game->lost = 1;
-> 252 	}
    	^
   253 	
   254 	/**
   255 	 * @brief Watch for G, O, D typed in order to switch on god mode.
Target 0: (engine) stopped.
```

`next` runs one line. From line 246 it went to 247: `god` is 0. From 247 it jumped straight to 252, the closing brace: `drones_touch` returned -1, so the function left on its second guard. No health was lost.

**15. Stage 7: `game_fire`, stepped.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 10
       frame #0: 0x0000000100001cf8 engine`game_fire(game=0x000000016fdfde68) at game.c:229:10
   226 	 */
   227 	static void game_fire(Game *game)
   228 	{
-> 229 	    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
    	         ^
   230 	    weapon_shoot(&game->weapon);
   231 	    PlaySound(game->sfx.shotgun);
   232 	    Vector3 aim = player_forward(&game->player);
Target 0: (engine) stopped.
(lldb) next
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100001dc0 engine`game_fire(game=0x000000016fdfde68) at game.c:236:1
   233 	    int hit = drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,
   234 	                           game->player.position, aim);
   235 	    if (hit >= 0) game_kill_drone(game, hit);
-> 236 	}
    	^
   237 	
   238 	/**
   239 	 * @brief Drain health while a drone touches the player; zero health loses.
Target 0: (engine) stopped.
```

One `next` from line 229 lands on line 236, the closing brace. No button was clicked, so the first line returned.

**16. Stage 8: `game_draw`.** The update half is over. Now the draw half.

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 11
       frame #0: 0x000000010000173c engine`game_draw(game=0x000000016fdfde68) at game.c:607:38
   604 	 */
   605 	static void game_draw(Game *game)
   606 	{
-> 607 	    Camera3D camera = player_camera(&game->player);
    	                                     ^
   608 	    BeginDrawing();
   609 	    ClearBackground((Color){ 8, 10, 14, 255 });
   610 	    game_draw_world(game, camera);
Target 0: (engine) stopped.
```

**17. Deep inside the draw: `game_draw_door`.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 12
       frame #0: 0x0000000100002238 engine`game_draw_door(game=0x000000016fdfde68, door=Door @ 0x000000016fdfdc90) at game.c:309:24
   306 	 */
   307 	static void game_draw_door(Game *game, Door door)
   308 	{
-> 309 	    float angle = door.along_x ? 0.0f : 90.0f;
    	                       ^
   310 	    DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle,
   311 	                (Vector3){ 1, 1, 1 }, WHITE);
   312 	}
Target 0: (engine) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 12
   * frame #0: 0x0000000100002238 engine`game_draw_door(game=0x000000016fdfde68, door=Door @ 0x000000016fdfdc90) at game.c:309:24
     frame #1: 0x0000000100001fb4 engine`game_draw_doors(game=0x000000016fdfde68) at game.c:322:9
     frame #2: 0x0000000100001ea8 engine`game_draw_world(game=0x000000016fdfde68, camera=Camera3D @ 0x000000016fdfdd94) at game.c:444:5
     frame #3: 0x00000001000017a8 engine`game_draw(game=0x000000016fdfde68) at game.c:610:5
     frame #4: 0x00000001000012f4 engine`game_frame(game=0x000000016fdfde68) at game.c:634:5
     frame #5: 0x00000001000012b8 engine`game_run(game=0x000000016fdfde68) at game.c:649:9
     frame #6: 0x0000000100001038 engine`main at main.c:22:5
     frame #7: 0x0000000198774f90 dyld`start + 6652
(lldb) frame variable door
(Door) door = {
  center = (x = 6.25, y = 0, z = 0)
  along_x = 0
  open = 0
  target = 0
}
```

Compare frames 3 and 4 with the earlier backtraces. Those went through `game_update`, called from `game.c:633`. This one goes through `game_draw`, called from `game.c:634`: the second line of `game_frame`. The door is door 0, at (6.25, 0, 0), with `along_x` 0, so it will be drawn turned 90 degrees.

**18. The gun: `game_draw_gun`.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 13
       frame #0: 0x0000000100002758 engine`game_draw_gun(game=0x000000016fdfde68) at game.c:581:33
   578 	 */
   579 	static void game_draw_gun(Game *game)
   580 	{
-> 581 	    Vector3 f = player_forward(&game->player);
    	                                ^
   582 	    Vector3 p = game_gun_pos(game, f);
   583 	    game_gun_place(&game->gun, f, p);
   584 	    DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);
Target 0: (engine) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 13
   * frame #0: 0x0000000100002758 engine`game_draw_gun(game=0x000000016fdfde68) at game.c:581:33
     frame #1: 0x0000000100002210 engine`game_draw_viewmodel(game=0x000000016fdfde68) at game.c:431:5
     frame #2: 0x0000000100001ee8 engine`game_draw_world(game=0x000000016fdfde68, camera=Camera3D @ 0x000000016fdfdd94) at game.c:448:36
     frame #3: 0x00000001000017a8 engine`game_draw(game=0x000000016fdfde68) at game.c:610:5
     frame #4: 0x00000001000012f4 engine`game_frame(game=0x000000016fdfde68) at game.c:634:5
     frame #5: 0x00000001000012b8 engine`game_run(game=0x000000016fdfde68) at game.c:649:9
     frame #6: 0x0000000100001038 engine`main at main.c:22:5
     frame #7: 0x0000000198774f90 dyld`start + 6652
```

Frame 2 is `game_draw_world` at line 448, the line that tests `!game->won && !game->lost` before drawing the viewmodel.

**19. The HUD: `game_hud_play`.**

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 14
       frame #0: 0x0000000100003118 engine`game_hud_play(game=0x000000016fdfde68) at game.c:471:28
   468 	 */
   469 	static void game_hud_play(Game *game)
   470 	{
-> 471 	    int have = items_taken(game->items, game->item_count);
    	                           ^
   472 	    int left = drones_alive(game->drones, game->drone_count);
   473 	    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
   474 	    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
Target 0: (engine) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 14
   * frame #0: 0x0000000100003118 engine`game_hud_play(game=0x000000016fdfde68) at game.c:471:28
     frame #1: 0x0000000100002fa4 engine`game_hud_end(game=0x000000016fdfde68) at game.c:510:36
     frame #2: 0x0000000100001f44 engine`game_hud(game=0x000000016fdfde68) at game.c:597:5
     frame #3: 0x00000001000017b0 engine`game_draw(game=0x000000016fdfde68) at game.c:611:5
     frame #4: 0x00000001000012f4 engine`game_frame(game=0x000000016fdfde68) at game.c:634:5
     frame #5: 0x00000001000012b8 engine`game_run(game=0x000000016fdfde68) at game.c:649:9
     frame #6: 0x0000000100001038 engine`main at main.c:22:5
     frame #7: 0x0000000198774f90 dyld`start + 6652
```

`game_hud_end` is at line 510, its third line: not won and not lost, so the playing HUD is drawn. That is the last stage. You have now stopped in every part of one frame.

### C. Watching `health` change

**20. Back at `game_frame`, set the scene.** Move the player to stand in front of the door to room B, and toggle that door, as if you had walked there and pressed E.

```
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000012d8 engine`game_frame(game=0x000000016fdfde68) at game.c:633:17
   630 	 */
   631 	static void game_frame(Game *game)
   632 	{
-> 633 	    game_update(game, game_dt());
    	                ^
   634 	    game_draw(game);
   635 	}
   636 	
Target 0: (engine) stopped.
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
(lldb) expr game->player.position = (Vector3){ 0.0f, 1.7f, -4.6f }
(Vector3) $0 = (x = 0, y = 1.70000005, z = -4.5999999)
(lldb) p door_toggle_near(game->doors, game->door_count, game->player.position)
(int) 1
(lldb) p game->doors[2]
(Door) {
  center = (x = 0, y = 0, z = -6.25)
  along_x = 1
  open = 0
  target = 1
}
```

`door_toggle_near` returned 1: a door was in reach and was toggled. Door 2's `target` is now 1 and its `open` is still 0. Pressing E never moves a door. It only says where the door should go.

**21. Set a watchpoint on `health`.** A **watchpoint** stops the program when a variable's value **changes**, wherever in the code that happens.

```
(lldb) watchpoint set variable game->health
Watchpoint created: Watchpoint 1: addr = 0x16fdfe5c0 size = 4 state = enabled type = m
    watchpoint spec = 'game->health'
    watchpoint resources:
       #0: addr = 0x16fdfe5c0 size = 4
Watchpoint 1 hit:
    
new value: 100
(lldb) breakpoint disable 1
1 breakpoints disabled.
```

Breakpoint 1 is switched off so the program is free to run for many frames.

**22. Run until something changes `health`.**

```
(lldb) continue

Watchpoint 1 hit:
old value: 100
new value: 99.6277389
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = watchpoint 1
       frame #0: 0x0000000100001ca8 engine`game_hurt(game=0x000000016fdfde68, dt=0.0169209577) at game.c:249:9
   246 	    if (game->god) return;
   247 	    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
   248 	    game->health -= HURT_RATE * dt;
-> 249 	    if (game->health > 0.0f) return;
    	        ^
   250 	    game->health = 0.0f;
   251 	    game->lost = 1;
   252 	}
Target 0: (engine) stopped.
```

It stopped in `game_hurt`, on the line just after `game->health -= HURT_RATE * dt;`. LLDB shows both values: 100 before, 99.6277389 after. You did not have to know which function changes `health`. The watchpoint found it.

**23. Who called it?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = watchpoint 1
   * frame #0: 0x0000000100001ca8 engine`game_hurt(game=0x000000016fdfde68, dt=0.0169209577) at game.c:249:9
     frame #1: 0x0000000100001abc engine`game_combat(game=0x000000016fdfde68, dt=0.0169209577) at game.c:281:5
     frame #2: 0x00000001000016bc engine`game_update(game=0x000000016fdfde68, dt=0.0169209577) at game.c:298:5
     frame #3: 0x00000001000012ec engine`game_frame(game=0x000000016fdfde68) at game.c:633:5
     frame #4: 0x00000001000012b8 engine`game_run(game=0x000000016fdfde68) at game.c:649:9
     frame #5: 0x0000000100001038 engine`main at main.c:22:5
     frame #6: 0x0000000198774f90 dyld`start + 6652
(lldb) frame variable dt
(float) dt = 0.0169209577
```

A third branch of the tree: `main` → `game_run` → `game_frame` → `game_update` → `game_combat` → `game_hurt`. And `dt` is back to a normal frame: 0.0169 seconds. Check the arithmetic: 22 × 0.0169209577 = 0.372261, and 100 less that is 99.627739.

**24. The whole state of this frame.** These are the values used in Part 7 of the notebook.

```
(lldb) p game->health
(float) 99.6277389
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = -4.5999999)
(lldb) p game->doors[2]
(Door) {
  center = (x = 0, y = 0, z = -6.25)
  along_x = 1
  open = 0.982859134
  target = 1
}
(lldb) p game->drones[0]
(Drone) {
  pos = (x = -1.70492649, y = 1.39802158, z = -4.79785252)
  spin = 1478.87805
  alive = 1
  slide = (x = 1.36091251E-35, y = 2.80259693E-45, z = 0)
  dodge = 0
}
(lldb) p game->drones[1]
(Drone) {
  pos = (x = 1.70492649, y = 1.39802158, z = -4.79785252)
  spin = 1478.87805
  alive = 1
  slide = (x = 1.40129846E-45, y = -3.19867951E-24, z = 1.40129846E-45)
  dodge = 0
}
(lldb) p drones_touch(game->drones, game->drone_count, game->player.position)
(int) 0
(lldb) p game->drones[2]
(Drone) {
  pos = (x = -2.53276372, y = 1.39802158, z = -11.2498779)
  spin = 1478.87805
  alive = 1
  slide = (x = 0, y = 0, z = 0)
  dodge = 0
}
(lldb) p game->drones[6]
(Drone) {
  pos = (x = 11.1772728, y = 1.39802158, z = -3.14840603)
  spin = 1478.87805
  alive = 1
  slide = (x = 1.35936738E-35, y = 2.80259693E-45, z = 0)
  dodge = 0
}
(lldb) p game->items[0]
(Item) {
  pos = (x = 0, y = 1.25, z = -3)
  taken = 0
}
(lldb) p game->step_walked
(float) 0
(lldb) p game->weapon
(Weapon)  (cooldown = 0, muzzle = 0)
(lldb) p (int)GetFPS()
(int) 59
(lldb) p (float)GetFrameTime()
(float) 0.0169209577
```

- The player is where you put it.
- Door 2 is 98.3% open.
- Drones 0 and 1 are mirror images, at x = -1.705 and x = +1.705, flying in from their two corners.
- `drones_touch` returns 0: drone 0 is the first one within 1.75 m.
- Drone 2, from room B, is on its way to the doorway you opened.
- Drone 6, in room D, is flying toward a wall it cannot pass.
- `GetFPS` and `GetFrameTime` are raylib functions with no debug information, so LLDB must be told their return types with a cast.

**25. Twice more.**

```
(lldb) continue

Watchpoint 1 hit:
old value: 99.6277389
new value: 98.5277404
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = watchpoint 1
       frame #0: 0x0000000100001ca8 engine`game_hurt(game=0x000000016fdfde68, dt=0.0500000007) at game.c:249:9
   246 	    if (game->god) return;
   247 	    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
   248 	    game->health -= HURT_RATE * dt;
-> 249 	    if (game->health > 0.0f) return;
    	        ^
   250 	    game->health = 0.0f;
   251 	    game->lost = 1;
   252 	}
Target 0: (engine) stopped.
(lldb) continue

Watchpoint 1 hit:
old value: 98.5277404
new value: 98.1488876
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = watchpoint 1
       frame #0: 0x0000000100001ca8 engine`game_hurt(game=0x000000016fdfde68, dt=0.0172207505) at game.c:249:9
   246 	    if (game->god) return;
   247 	    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
   248 	    game->health -= HURT_RATE * dt;
-> 249 	    if (game->health > 0.0f) return;
    	        ^
   250 	    game->health = 0.0f;
   251 	    game->lost = 1;
   252 	}
Target 0: (engine) stopped.
```

Each `continue` runs to the next change: 99.628 to 98.528, then to 98.149. The first of those steps is bigger because that frame's `dt` was the full 0.05: the program had been held still at the breakpoint, and `game_dt` cut the long wait down.

**26. Switch on god mode by hand, and run 60 frames.**

```
(lldb) watchpoint delete 1
1 watchpoints deleted.
(lldb) expr game->god = 1
(int) $1 = 1
(lldb) breakpoint enable 1
1 breakpoints enabled.
(lldb) breakpoint modify -i 59 1
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000012d8 engine`game_frame(game=0x000000016fdfde68) at game.c:633:17
   630 	 */
   631 	static void game_frame(Game *game)
   632 	{
-> 633 	    game_update(game, game_dt());
    	                ^
   634 	    game_draw(game);
   635 	}
   636 	
Target 0: (engine) stopped.
(lldb) p game->health
(float) 98.1488876
(lldb) p game->god
(int) 1
(lldb) p game->doors[2].open
(float) 0.999882757
(lldb) p game->drones[2]
(Drone) {
  pos = (x = -1.98281181, y = 1.43646598, z = -9.80595684)
  spin = 3190.38135
  alive = 1
  slide = (x = 0, y = 0, z = 0)
  dodge = 0
}
(lldb) p game->drones[3]
(Drone) {
  pos = (x = 1.98281181, y = 1.43646598, z = -9.80595684)
  spin = 3190.38135
  alive = 1
  slide = (x = 0, y = 2.48063459E-39, z = 2.48063459E-39)
  dodge = 0
}
```

`breakpoint modify -i 59 1` tells breakpoint 1 to ignore its next 59 hits, so `continue` runs 60 frames. `health` is still 98.1488876: `game_hurt` now returns on its first line. Meanwhile door 2 has all but finished opening, and drones 2 and 3, mirror images again, have come from the middle of room B to z = -9.81, on their way toward the doorway.

### D. Picking up a piece, and winning

**27. Step up to piece 0.**

```
(lldb) expr game->player.position = (Vector3){ 0.0f, 1.7f, -4.0f }
(Vector3) $2 = (x = 0, y = 1.70000005, z = -4)
(lldb) breakpoint set --name game_pickups --one-shot true
Breakpoint 15: where = engine`game_pickups + 16 at game.c:204:23, address = 0x00000001000019e8
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 15
       frame #0: 0x00000001000019e8 engine`game_pickups(game=0x000000016fdfde68) at game.c:204:23
   201 	 */
   202 	static void game_pickups(Game *game)
   203 	{
-> 204 	    if (items_collect(game->items, game->item_count, game->player.position)) {
    	                      ^
   205 	        PlaySound(game->sfx.pickup);
   206 	    }
   207 	}
Target 0: (engine) stopped.
(lldb) finish
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x00000001000016b0 engine`game_update(game=0x000000016fdfde68, dt=0.0172411259) at game.c:298:17
   295 	    game_move(game, dt);
   296 	    game_use(game);
   297 	    game_pickups(game);
-> 298 	    game_combat(game, dt);
    	                ^
   299 	}
   300 	
   301 	/**
Target 0: (engine) stopped.
(lldb) p game->items[0]
(Item) {
  pos = (x = 0, y = 1.25, z = -3)
  taken = 1
}
(lldb) p items_taken(game->items, game->item_count)
(int) 1
```

The player was moved to 1.1 m from the piece. One call of `game_pickups` later, `taken` is 1 and `items_taken` counts 1. No key was needed.

**28. Take the other two, walk to the exit, and press E.** All by hand:

```
(lldb) expr game->items[1].taken = 1
(int) $3 = 1
(lldb) expr game->items[2].taken = 1
(int) $4 = 1
(lldb) expr game->player.position = (Vector3){ 12.5f, 1.7f, -10.5f }
(Vector3) $5 = (x = 12.5, y = 1.70000005, z = -10.5)
(lldb) expr game_try_exit(game)
(lldb) p game->won
(int) 1
```

`game_try_exit` was called directly, as `game_use` would have called it. The player was 2 m from the pillar with all three pieces, so it set `won`.

**29. What does a frame do now?**

```
(lldb) breakpoint set --name game_update --one-shot true
Breakpoint 16: where = engine`game_update + 20 at game.c:293:16, address = 0x0000000100001668
(lldb) continue
Process 81431 resuming
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000012d8 engine`game_frame(game=0x000000016fdfde68) at game.c:633:17
   630 	 */
   631 	static void game_frame(Game *game)
   632 	{
-> 633 	    game_update(game, game_dt());
    	                ^
   634 	    game_draw(game);
   635 	}
   636 	
Target 0: (engine) stopped.
(lldb) next
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = one-shot breakpoint 16
       frame #0: 0x0000000100001668 engine`game_update(game=0x000000016fdfde68, dt=0.0500000007) at game.c:293:16
   290 	 */
   291 	static void game_update(Game *game, float dt)
   292 	{
-> 293 	    game_cheat(game);
    	               ^
   294 	    if (game->won || game->lost) return;
   295 	    game_move(game, dt);
   296 	    game_use(game);
Target 0: (engine) stopped.
(lldb) next
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100001670 engine`game_update(game=0x000000016fdfde68, dt=0.0500000007) at game.c:294:9
   291 	static void game_update(Game *game, float dt)
   292 	{
   293 	    game_cheat(game);
-> 294 	    if (game->won || game->lost) return;
    	        ^
   295 	    game_move(game, dt);
   296 	    game_use(game);
   297 	    game_pickups(game);
Target 0: (engine) stopped.
(lldb) next
Process 81431 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000016c0 engine`game_update(game=0x000000016fdfde68, dt=0.0500000007) at game.c:299:1
   296 	    game_use(game);
   297 	    game_pickups(game);
   298 	    game_combat(game, dt);
-> 299 	}
    	^
   300 	
   301 	/**
   302 	 * @brief Draw one door as a sliding slab, turned to lie in its wall.
Target 0: (engine) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
   * frame #0: 0x00000001000016c0 engine`game_update(game=0x000000016fdfde68, dt=0.0500000007) at game.c:299:1
     frame #1: 0x00000001000012ec engine`game_frame(game=0x000000016fdfde68) at game.c:633:5
     frame #2: 0x00000001000012b8 engine`game_run(game=0x000000016fdfde68) at game.c:649:9
     frame #3: 0x0000000100001038 engine`main at main.c:22:5
     frame #4: 0x0000000198774f90 dyld`start + 6652
```

`game_update` ran line 293 (`game_cheat`), then line 294, and from there went straight to line 299, the closing brace. The four calls on lines 295 to 298 never ran. The backtrace is as short as it can be. The game is frozen, and `game_draw` will go on drawing **YOU WIN** over it until you quit.

**30. Stop.**

```
(lldb) kill
Process 81431 exited with status = 9 (0x00000009) killed
```

---

Next: [Week 31](../WEEK031/WEEK031.md).
