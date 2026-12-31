# Week 27a: Every Line and Every Step in LLDB

This is the second notebook of [Week 27](WEEK027.md), *Pull the Trigger: Cooldowns, an Aim Cone and the Dot Product*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will read the dot product of a miss, a near miss and a hit straight out of the running game, watch a wall and a shut door protect a drone, prove that the nearest drone dies when two are in sight, pull the trigger without a mouse, and watch the two timers count down one frame at a time.

---

## The source code

The new code of the week is `weapon.h` and `weapon.c`, the shooting functions of `drone.c`, one new function each in `box.c`, `world.c` and `door.c` (with their declarations), and the changes in `game.h` and `game.c`. `player`, `item` and `sfx` are unchanged.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `weapon.h`

```c
#ifndef WEAPON_H
#define WEAPON_H

#define WEAPON_COOLDOWN 0.55f
#define WEAPON_MUZZLE 0.06f

typedef struct Weapon {
    float cooldown;  // Seconds left before the gun can fire again.
    float muzzle;    // Seconds left of the muzzle flash.
} Weapon;

void weapon_init(Weapon *weapon);

void weapon_tick(Weapon *weapon, float dt);

int weapon_ready(const Weapon *weapon);

void weapon_shoot(Weapon *weapon);

#endif 
```

### `weapon.c`

```c
#include "weapon.h"

static float weapon_lower(float timer, float dt)
{
    timer -= dt;
    return timer < 0.0f ? 0.0f : timer;
}

void weapon_init(Weapon *weapon)
{
    weapon->cooldown = 0.0f;
    weapon->muzzle = 0.0f;
}

void weapon_tick(Weapon *weapon, float dt)
{
    weapon->cooldown = weapon_lower(weapon->cooldown, dt);
    weapon->muzzle = weapon_lower(weapon->muzzle, dt);
}

int weapon_ready(const Weapon *weapon)
{
    return weapon->cooldown <= 0.0f;
}

void weapon_shoot(Weapon *weapon)
{
    weapon->cooldown = WEAPON_COOLDOWN;
    weapon->muzzle = WEAPON_MUZZLE;
}
```

### `box.c`, `world.c` and `door.c`: the new parts

```c
static int box_clip(float start, float step, float lo, float hi, float *enter, float *leave)
{
    float a = (lo - start) / step, b = (hi - start) / step;
    *enter = fmaxf(*enter, fminf(a, b));
    *leave = fminf(*leave, fmaxf(a, b));
    return *enter <= *leave;
}

int box_crosses(Box box, Vector3 from, Vector3 to)
{
    float enter = 0.0f, leave = 1.0f;
    return box_clip(from.x, to.x - from.x, box.min_x, box.max_x, &enter, &leave) &&
           box_clip(from.z, to.z - from.z, box.min_z, box.max_z, &enter, &leave);
}

#define WORLD_WALL_COUNT 11

int world_blocks(Vector3 from, Vector3 to)
{
    for (int i = 0; i < WORLD_WALL_COUNT; i++) {
        if (box_crosses(WORLD_BOXES[i], from, to)) return 1;
    }
    return 0;
}

int doors_block(const Door doors[], int count, Vector3 from, Vector3 to)
{
    for (int i = 0; i < count; i++) {
        if (doors[i].open < 0.5f && box_crosses(door_box(doors[i]), from, to)) return 1;
    }
    return 0;
}
```

### `drone.h` and `drone.c`: the parts used this week

```c
#define DRONE_SHOOT_RANGE 16.0f
#define DRONE_SHOOT_DOT 0.95f

static int drone_in_cone(const Drone *drone, Vector3 from, Vector3 aim)
{
    Vector3 to = Vector3Subtract(drone->pos, from);
    float dist = Vector3Length(to);
    if (dist > DRONE_SHOOT_RANGE || dist < 0.001f) return 0;
    return Vector3DotProduct(Vector3Scale(to, 1.0f / dist), aim) > DRONE_SHOOT_DOT;
}

static int drone_in_sight(const Drone *drone, const Door doors[], int door_count, Vector3 from,
                          Vector3 aim)
{
    if (!drone->alive || !drone_in_cone(drone, from, aim)) return 0;
    return !world_blocks(from, drone->pos) && !doors_block(doors, door_count, from, drone->pos);
}

int drones_shoot(Drone drones[], int count, const Door doors[], int door_count, Vector3 from,
                 Vector3 aim)
{
    int best = -1;
    for (int i = 0; i < count; i++) {
        if (!drone_in_sight(&drones[i], doors, door_count, from, aim)) continue;
        if (best < 0 || Vector3Distance(from, drones[i].pos) < Vector3Distance(from, drones[best].pos))
            best = i;
    }
    if (best >= 0) drones[best].alive = 0;
    return best;
}
```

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
#include "weapon.h"

typedef struct Game {
    Player player;            // Where the player is and the way they face.
    Door doors[DOOR_MAX];     // The sliding doors in the doorways.
    int door_count;           // How many doors are in use.
    Item items[ITEM_MAX];     // The inventory pieces to gather.
    int item_count;           // How many pieces are in use.
    Drone drones[DRONE_MAX];  // The hunter drones chasing the player.
    int drone_count;          // How many drones are in use.
    Weapon weapon;            // The shotgun's fire and flash timers.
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
    InitWindow(1600, 900, "C From Zero - Week 27: Shooting");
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
    weapon_init(&game->weapon);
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

static void game_fire(Game *game)
{
    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
    weapon_shoot(&game->weapon);
    PlaySound(game->sfx.shotgun);
    Vector3 aim = player_forward(&game->player);
    drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,
                 game->player.position, aim);
}

static void game_combat(Game *game, float dt)
{
    weapon_tick(&game->weapon, dt);
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
    game_fire(game);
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
    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
}

static void game_hud_end(Game *game)
{
    if (game->won) game_hud_win();
    if (!game->won) game_hud_play(game);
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
    if (!game->won) game_crosshair();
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

### `weapon.h`

- **`#ifndef WEAPON_H` / `#define WEAPON_H` / `#endif`** The header guard. A second include of this file is skipped.
- **`#define WEAPON_COOLDOWN 0.55f`** The seconds that must pass between two shots.
- **`#define WEAPON_MUZZLE 0.06f`** The seconds the muzzle flash is shown.
- **`typedef struct Weapon {`** Begins the type that describes the shotgun.
- **`float cooldown;`** Seconds left before the gun may fire again.
- **`float muzzle;`** Seconds left of the flash.
- **`} Weapon;`** Ends the type and names it `Weapon`.
- **`void weapon_init(Weapon *weapon);`** Declares the function that zeroes both timers.
- **`void weapon_tick(Weapon *weapon, float dt);`** Declares the function that lowers both timers each frame.
- **`int weapon_ready(const Weapon *weapon);`** Declares the question "may it fire?". `const`: it only reads.
- **`void weapon_shoot(Weapon *weapon);`** Declares the function that starts both timers.

### `weapon.c`

- **`#include "weapon.h"`** The file's own header. No other header is needed.
- **`static float weapon_lower(float timer, float dt)`** Begins the private helper that counts one timer down.
- **`timer -= dt;`** Subtracts the frame's time from the helper's own copy of the timer.
- **`return timer < 0.0f ? 0.0f : timer;`** Hands back 0 if the timer went below zero, else the lowered timer.
- **`void weapon_init(Weapon *weapon)`** Begins the function that makes the gun ready.
- **`weapon->cooldown = 0.0f;`** No wait: the gun may fire.
- **`weapon->muzzle = 0.0f;`** No flash showing.
- **`void weapon_tick(Weapon *weapon, float dt)`** Begins the once-a-frame countdown.
- **`weapon->cooldown = weapon_lower(weapon->cooldown, dt);`** Lowers the cooldown and stores it back.
- **`weapon->muzzle = weapon_lower(weapon->muzzle, dt);`** Lowers the flash timer and stores it back.
- **`int weapon_ready(const Weapon *weapon)`** Begins the question "may it fire?".
- **`return weapon->cooldown <= 0.0f;`** 1 if the cooldown has run out, else 0.
- **`void weapon_shoot(Weapon *weapon)`** Begins the function that fires.
- **`weapon->cooldown = WEAPON_COOLDOWN;`** Starts the 0.55 second wait.
- **`weapon->muzzle = WEAPON_MUZZLE;`** Starts the 0.06 second flash.

### `box.c`, `world.c` and `door.c`: the new parts

- **`static int box_clip(float start, float step, float lo, float hi, float *enter, float *leave)`** Begins the helper that cuts a line down to the part between two edges on one axis.
- **`float a = (lo - start) / step, b = (hi - start) / step;`** The fractions of the line where it reaches each edge.
- **`*enter = fmaxf(*enter, fminf(a, b));`** Where it gets in: the later of the old value and this axis's.
- **`*leave = fminf(*leave, fmaxf(a, b));`** Where it gets out: the earlier of the two.
- **`return *enter <= *leave;`** 1 while something is left.
- **`int box_crosses(Box box, Vector3 from, Vector3 to)`** Begins the test of a line against a box on the floor.
- **`float enter = 0.0f, leave = 1.0f;`** The whole line, from one end to the other.
- **`return box_clip(from.x, ...) && box_clip(from.z, ...);`** Cut by x, then by z; 1 only if something is left after both.
- **`#define WORLD_WALL_COUNT 11`** The first 11 boxes of the level are walls.
- **`int world_blocks(Vector3 from, Vector3 to)`** Begins the question "is a wall in the way?".
- **`for (int i = 0; i < WORLD_WALL_COUNT; i++) {`** For every wall, not the crates.
- **`if (box_crosses(WORLD_BOXES[i], from, to)) return 1;`** One wall on the line is enough.
- **`return 0;`** No wall.
- **`int doors_block(const Door doors[], int count, Vector3 from, Vector3 to)`** Begins the question "is a shut door in the way?".
- **`for (int i = 0; i < count; i++) {`** For every door.
- **`if (doors[i].open < 0.5f && box_crosses(door_box(doors[i]), from, to)) return 1;`** A door less than half open, with the line through its box, stops the shot.
- **`return 0;`** No door in the way.

### `drone.h` and `drone.c`: the parts used this week

- **`#define DRONE_SHOOT_RANGE 16.0f`** The shotgun reaches 16 m.
- **`#define DRONE_SHOOT_DOT 0.95f`** The smallest dot product that counts as a hit: about 18.2 degrees.
- **`static int drone_in_cone(const Drone *drone, Vector3 from, Vector3 aim)`** Begins the cone test for one drone.
- **`Vector3 to = Vector3Subtract(drone->pos, from);`** The arrow from the eye to the drone.
- **`float dist = Vector3Length(to);`** Its length: the distance to the drone.
- **`if (dist > DRONE_SHOOT_RANGE || dist < 0.001f) return 0;`** Too far, or so close that dividing by `dist` would be unsafe: not a hit.
- **`return Vector3DotProduct(Vector3Scale(to, 1.0f / dist), aim) > DRONE_SHOOT_DOT;`** Normalizes `to`, takes its dot product with the aim, and returns 1 if that is above 0.95.
- **`static int drone_in_sight(const Drone *drone, const Door doors[], int door_count, Vector3 from, Vector3 aim)`** Begins the full test: can a shot reach this drone?
- **`if (!drone->alive || !drone_in_cone(drone, from, aim)) return 0;`** Destroyed or not aimed at: no.
- **`return !world_blocks(from, drone->pos) && !doors_block(doors, door_count, from, drone->pos);`** Yes only if neither a wall nor a shut door is on the line.
- **`int drones_shoot(Drone drones[], int count, const Door doors[], int door_count, Vector3 from, Vector3 aim)`** Begins the function that fires at the whole array.
- **`int best = -1;`** No drone found yet.
- **`for (int i = 0; i < count; i++) {`** For every drone.
- **`if (!drone_in_sight(&drones[i], doors, door_count, from, aim)) continue;`** Skip one the shot cannot reach.
- **`if (best < 0 || Vector3Distance(from, drones[i].pos) < Vector3Distance(from, drones[best].pos))`** The first found, or nearer than the best?
- **`best = i;`** Remember it.
- **`if (best >= 0) drones[best].alive = 0;`** Destroy the nearest one.
- **`return best;`** Its index, or -1.

### `game.h`

- **`#include <raylib.h>`** For the `Model` type.
- **`#include "door.h"`, `"drone.h"`, `"item.h"`, `"player.h"`, `"sfx.h"`** The types the struct holds.
- **`#include "weapon.h"`** New. Brings in `Weapon`.
- **`Player player;`** The player.
- **`Door doors[DOOR_MAX];` and `int door_count;`** The doors and how many are in use.
- **`Item items[ITEM_MAX];` and `int item_count;`** The pieces and how many are in use.
- **`Drone drones[DRONE_MAX];` and `int drone_count;`** The drones and how many are in use.
- **`Weapon weapon;`** New. The shotgun's two timers.
- **`Model door_model;`, `item_model;`, `exit_model;`, `drone;`, `rotor;`, `gun;`** The six loaded models.
- **`Sfx sfx;`** The sounds.
- **`int won;`** 1 once the exit has been reached.
- **`float step_walked;`** Meters walked since the last footstep sound.
- **The three declarations** `game_start`, `game_run` and `game_stop`.

### `game.c`

- **`#include "game.h"` and `#include "world.h"`** The file's own header, then the level's.
- **`#include <raymath.h>` and `#include <rlgl.h>`** The vector functions, and the low-level drawing switches.
- **`static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };`** Where the exit pillar stands.
- **`#define FRAME_MAX 0.05f`** The longest step one frame may take, in seconds.
- **`#define EXIT_RANGE 2.6f`** How near the player must be to use the exit.
- **`#define STEP_STRIDE 1.8f`** Meters walked between footstep sounds.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 27: Shooting");`** Opens the window.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`DisableCursor();`** Hides the pointer and keeps it in the window.
- **`if (t->id == 0) return;`** No texture in this slot: leave.
- **`GenTextureMipmaps(t);`** Makes smaller copies of the texture for distance.
- **`SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);`** Picks the sharpest filtering.
- **`for (int i = 0; i < model.materialCount; i++) {` / `for (int m = 0; m < 12; m++)`** For every material, for each of its 12 texture slots.
- **`game_crisp_tex(&model.materials[i].maps[m].texture);`** Sharpen that slot.
- **`Model model = LoadModel(path);`** Reads the `.glb` file.
- **`game_crisp(model);`** Sharpens all its textures.
- **`model.materials[i].shader = world_textured_shader();`** Gives each material the level's shader.
- **`world_mute_metal(model);`** Keeps the non-metals from shining.
- **`return model;`** Hands the model back.
- **`game->door_model = game_prop_model("assets/door.glb");`** and the five lines after it. Load the door, gear, exit, drone, rotor and gun.
- **`game->won = 0;`** Not won yet.
- **`game->step_walked = 0.0f;`** No distance walked yet.
- **`player_init(&game->player);`** Puts the player at the start.
- **`doors_init(game->doors, &game->door_count);`** Fills the doors.
- **`items_init(game->items, &game->item_count);`** Fills the pieces.
- **`drones_init(game->drones, &game->drone_count);`** Fills the drones.
- **`weapon_init(&game->weapon);`** New. Zeroes the gun's two timers.
- **`game_reset_state(game);`** Clears the win flag and the step count.
- **`game->step_walked += moved;`** Adds this frame's distance.
- **`if (game->step_walked < STEP_STRIDE) return;`** Not a full stride yet: leave.
- **`game->step_walked = 0.0f;`** Start the next stride.
- **`PlaySound(game->sfx.step);`** A footstep.
- **`Vector3 was = game->player.position;`** Remembers where the player was.
- **`player_turn(&game->player, dt);` and `player_walk(&game->player, dt);`** Aim and move.
- **`world_collide(&game->player.position, PLAYER_RADIUS);`** Pushes the player out of walls.
- **`doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);`** Pushes the player out of shut doors.
- **`doors_update(game->doors, game->door_count, dt);`** Slides every door one step.
- **`game_footsteps(game, Vector3Distance(was, game->player.position));`** Counts the distance really moved.
- **`if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;`** Too far from the exit: leave.
- **`if (items_taken(game->items, game->item_count) < game->item_count) {`** Not every piece taken?
- **`PlaySound(game->sfx.locked);` and `return;`** Then buzz and leave.
- **`game->won = 1;` and `PlaySound(game->sfx.win);`** Otherwise the game is won.
- **`if (!IsKeyPressed(KEY_E)) return;`** E did not go down this frame: leave.
- **`if (door_toggle_near(game->doors, game->door_count, game->player.position)) {`** Was a door in reach toggled?
- **`PlaySound(game->sfx.door);` and `return;`** Then play the door sound and leave.
- **`game_try_exit(game);`** Otherwise try the exit.
- **`if (items_collect(game->items, game->item_count, game->player.position)) {`** Was a piece just collected?
- **`PlaySound(game->sfx.pickup);`** Then play the pickup sound.
- **`if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;`** New. No click this frame, or the gun is still cooling down: leave.
- **`weapon_shoot(&game->weapon);`** New. Start the cooldown and the flash.
- **`PlaySound(game->sfx.shotgun);`** New. The bang.
- **`Vector3 aim = player_forward(&game->player);`** New. The unit vector of where the player aims.
- **`drones_shoot(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, aim);`** New. Destroy the nearest drone in the cone and in sight, if there is one.
- **`weapon_tick(&game->weapon, dt);`** New. Lower the gun's timers.
- **`drones_update(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, dt);`** Fly the drones.
- **`game_fire(game);`** New. Fire if asked and able.
- **`if (game->won) return;`** A won game no longer updates.
- **`game_move(game, dt); game_use(game); game_pickups(game); game_combat(game, dt);`** The update half of a frame.
- **`float angle = door.along_x ? 0.0f : 90.0f;`** No turn for an along-X door, a quarter turn for the others.
- **`DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle, (Vector3){ 1, 1, 1 }, WHITE);`** Draws one door.
- **`for ... game_draw_door(game, game->doors[i]);`** Draws every door.
- **`DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 }, (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws one gear, spinning 60 degrees a second.
- **`if (!game->items[i].taken) game_draw_item(game, game->items[i]);`** Draws each piece not yet taken.
- **`int open = items_taken(game->items, game->item_count) >= game->item_count;`** 1 if every piece is taken.
- **`Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };`** Green if open, red if not.
- **`DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, color);`** Draws the exit pillar in that tint.
- **`Vector3 at = { drone.pos.x + sx * DRONE_MOTOR_OFF, drone.pos.y + DRONE_ROTOR_Y, drone.pos.z + sz * DRONE_MOTOR_OFF };`** Where one rotor sits on its motor.
- **`DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, drone.spin * sx * sz, (Vector3){ 1, 1, 1 }, WHITE);`** Draws that rotor, turned by the drone's spin.
- **`DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws a drone's body.
- **`for (int i = 0; i < 4; i++) game_draw_rotor(game, drone, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);`** Draws its four rotors, one at each corner.
- **`if (game->drones[i].alive) game_draw_drone(game, game->drones[i]);`** Draws each living drone. A destroyed one is skipped.
- **`game_draw_drones(game);`** The action part of the 3D scene.
- **`static void game_draw_gun(Game *game);`** Tells the compiler that `game_draw_gun` exists further down.
- **`rlDrawRenderBatchActive();`** Sends everything drawn so far to the graphics card.
- **`rlColorMask(false, false, false, false);`** No colour is written for now.
- **`rlClearScreenBuffers();`** So this clears only the depth.
- **`rlColorMask(true, true, true, true);`** Colour is written again.
- **`game_draw_gun(game);`** Draws the gun, and the flash if it is on.
- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`world_draw(camera); game_draw_doors(game); game_draw_items(game); game_draw_exit(game); game_draw_combat(game);`** The level and everything in it.
- **`if (!game->won) game_draw_viewmodel(game);`** The gun, while the game is being played.
- **`EndMode3D();`** Ends 3D drawing.
- **`const char *text = "YOU WIN";`** The win message.
- **`int width = MeasureText(text, 80);`** Its width in pixels at size 80.
- **`DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 46, 255, 138, 255 });`** Draws it centered, in green.
- **`int have = items_taken(game->items, game->item_count);`** Pieces taken.
- **`int left = drones_alive(game->drones, game->drone_count);`** Drones still alive.
- **`DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);`** The count line.
- **`DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);`** The help line, with "click to shoot" new.
- **`if (game->won) game_hud_win();` and `if (!game->won) game_hud_play(game);`** One or the other.
- **`int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;`** New. The center pixel of the screen.
- **`Color c = (Color){ 240, 240, 240, 230 };`** New. Nearly white, slightly see-through.
- **`DrawLine(cx - 13, cy, cx - 5, cy, c);`** New. The left stroke.
- **`DrawLine(cx + 5, cy, cx + 13, cy, c);`** New. The right stroke.
- **`DrawLine(cx, cy - 13, cx, cy - 5, c);`** New. The upper stroke.
- **`DrawLine(cx, cy + 5, cx, cy + 13, c);`** New. The lower stroke.
- **`DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);`** New. The center dot.
- **`Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));`** The direction to the right of the aim.
- **`Vector3 u = Vector3CrossProduct(r, f);`** The direction up from the aim.
- **`float s = 0.85f;`** The gun's scale.
- **`Matrix m = { ... };`** The transform: right, up and backward directions scaled by `s`, and the point `p`.
- **`gun->transform = m;`** Stores it in the model.
- **`Camera3D cam = player_camera(&game->player);`** The camera, for the eye position.
- **`float reach = 0.42f - game->weapon.cooldown * 0.06f;`** Changed. How far forward the gun hangs: less while the cooldown runs.
- **`Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));`** From the eye, `reach` meters forward.
- **`p = Vector3Add(p, Vector3Scale(r, 0.16f));`** Then 0.16 m right.
- **`return Vector3Add(p, Vector3Scale(u, -0.22f));`** Then 0.22 m down.
- **`DrawSphere(tip, 0.05f, (Color){ 255, 245, 200, 255 });`** New. The solid pale core of the flash, drawn first.
- **`DrawSphere(tip, 0.09f, (Color){ 255, 180, 60, 150 });`** New. The orange glow around it, drawn second. Its alpha of 150 makes it see-through, so it blends over the core.
- **`Vector3 f = player_forward(&game->player);`** Where the player aims.
- **`Vector3 p = game_gun_pos(game, f);`** Where the gun hangs.
- **`game_gun_place(&game->gun, f, p);`** Sets the gun's transform.
- **`DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);`** Draws the gun.
- **`if (game->weapon.muzzle > 0.0f) game_gun_flash(Vector3Add(p, Vector3Scale(f, 0.74f)));`** New. While the flash timer runs, draw the flash 0.74 m ahead of `p`.
- **`if (!game->won) game_crosshair();`** New. The crosshair, while playing.
- **`game_hud_end(game);`** The win message or the playing HUD.
- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame.
- **`BeginDrawing();` / `ClearBackground((Color){ 8, 10, 14, 255 });`** Starts the frame and wipes it.
- **`game_draw_world(game, camera);` and `game_hud(game);`** The 3D scene, then the overlay.
- **`EndDrawing();`** Shows the frame.
- **`float dt = GetFrameTime();`** The seconds the last frame took.
- **`return dt > FRAME_MAX ? FRAME_MAX : dt;`** Never more than 0.05.
- **`game_update(game, game_dt());` and `game_draw(game);`** One frame: update, then draw.
- **`game_open_window(); world_load(); sfx_load(&game->sfx); game_make_models(game); game_reset(game);`** Start-up, in the order that works.
- **`while (!WindowShouldClose()) { game_frame(game); }`** The game loop.
- **`UnloadModel(...)`, six times** Gives the six models back.
- **`game_drop_models(game); sfx_unload(&game->sfx); world_unload(); CloseWindow();`** Shut-down, in reverse.

### `main.c`

- **`Game game;`** The one variable that holds the whole game.
- **`ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));`** Steps into `../engine`, where the assets and shaders are.
- **`game_start(&game);`** Opens and loads everything.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Unloads and closes.
- **`return 0;`** Ends the program with success.

---

## How to open the program in LLDB

As in Week 20a, make a **debug copy** that keeps its window hidden and leaves the mouse alone. From the `CFZME` folder:

```
cp -R WEEK027 WEEK027dbg
cd WEEK027dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 27: Shooting");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

Build the copy with `-g` and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o shoot
lldb ./shoot
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out. You will hear nothing: the bang is played by `game_fire`, and in this session you call the gun's functions yourself. Delete the `WEEK027dbg` folder when you are done.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = shoot`game_frame + 16 at game.c:546:17, address = 0x000000010000285c
(lldb) run
```

raylib prints its loading log, and then:

```
Process 75167 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x000000010000285c shoot`game_frame(game=0x000000016fdfdee0) at game.c:546:17
   543 	 */
   544 	static void game_frame(Game *game)
   545 	{
-> 546 	    game_update(game, game_dt());
    	                ^
   547 	    game_draw(game);
   548 	}
   549 	
Target 0: (shoot) stopped.
```

Everything is loaded and `game_reset` has run. No frame has been updated or drawn, so every drone is exactly where `drones_init` put it.

**2. Look at what `weapon_init` made.**

```
(lldb) p game->weapon
(Weapon)  (cooldown = 0, muzzle = 0)
(lldb) p weapon_ready(&game->weapon)
(int) 1
```

Both timers at zero. The gun is ready and no flash is showing.

**3. Where are you, where do you aim, and where is drone 1?**

```
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
(lldb) p player_forward(&game->player)
(Vector3)  (x = 0, y = 0, z = -1)
(lldb) p game->drones[1]
(Drone) {
  pos = (x = 3, y = 1.39999998, z = -5)
  spin = 0
  alive = 1
  slide = (x = 2.80259693E-45, y = 1.38578713E+29, z = 1.40129846E-45)
  dodge = 0
}
```

These are the numbers of Part 5 of the notebook: the eye at (0, 1.7, 0), the aim straight along negative Z, and drone 1 at (3, 1.4, -5). (`1.70000005` and `1.39999998` are the nearest `float` values to 1.7 and 1.4.)

`slide` holds strange numbers. `drones_init` sets `dodge` to 0 but leaves `slide` alone, so it still has whatever bytes were in that memory. That is safe: `slide` is read only while `dodge` is above zero, and it is always written before `dodge` is raised.

> **Stop and predict:** by hand you got a dot product of 0.8564 for this aim. What will `drone_in_cone` return?

**4. The miss.** LLDB can call your functions, even the `static` ones:

```
(lldb) p drone_in_cone(&game->drones[1], game->player.position, player_forward(&game->player))
(int) 0
```

0: not in the cone. Now ask for the dot product itself. raymath's functions are small helpers that LLDB knows only by name, so you must tell it what type each one returns with a cast, such as `(Vector3)` or `(float)`:

```
(lldb) p (float)Vector3DotProduct((Vector3)Vector3Normalize((Vector3)Vector3Subtract(game->drones[1].pos, game->player.position)), player_forward(&game->player))
(float) 0.856360256
```

0.8564, as you worked out with a pencil. It is not above 0.95.

**5. The near miss.** Turn the player 0.2 radians to the right by writing to the yaw, and ask again:

```
(lldb) expr game->player.yaw = 0.2f
(float) $0 = 0.200000003
(lldb) p player_forward(&game->player)
(Vector3)  (x = 0.198669329, y = 0, z = -0.980066597)
(lldb) p (float)Vector3DotProduct((Vector3)Vector3Normalize((Vector3)Vector3Subtract(game->drones[1].pos, game->player.position)), player_forward(&game->player))
(float) 0.941369593
(lldb) p drone_in_cone(&game->drones[1], game->player.position, player_forward(&game->player))
(int) 0
```

The aim is now (0.1987, 0, -0.9801) and the dot product is 0.9414. That is less than one hundredth short of 0.95, and it is still a 0.

**6. The hit.**

```
(lldb) expr game->player.yaw = 0.5f
(float) $1 = 0.5
(lldb) p player_forward(&game->player)
(Vector3)  (x = 0.47942555, y = 0, z = -0.87758255)
(lldb) p (float)Vector3DotProduct((Vector3)Vector3Normalize((Vector3)Vector3Subtract(game->drones[1].pos, game->player.position)), player_forward(&game->player))
(float) 0.997863411
(lldb) p drone_in_cone(&game->drones[1], game->player.position, player_forward(&game->player))
(int) 1
```

0.9979 is above 0.95, and the function returns 1.

| Yaw | Dot product by hand | Dot product in LLDB | `drone_in_cone` |
| --- | ------------------- | ------------------- | --------------- |
| 0 | 0.8564 | 0.856360256 | 0 |
| 0.2 | 0.9414 | 0.941369593 | 0 |
| 0.5 | 0.9979 | 0.997863411 | 1 |

**7. The wall.** Face straight ahead again and test drone 2, which is in room B:

```
(lldb) expr game->player.yaw = 0.0f
(float) $2 = 0
(lldb) p game->drones[2]
(Drone) {
  pos = (x = -3, y = 1.39999998, z = -12.5)
  spin = 0
  alive = 1
  slide = (x = 0, y = 0, z = 1.38576598E+29)
  dodge = 0
}
(lldb) p (float)Vector3Distance(game->drones[2].pos, game->player.position)
(float) 12.8584604
(lldb) p (float)Vector3DotProduct((Vector3)Vector3Normalize((Vector3)Vector3Subtract(game->drones[2].pos, game->player.position)), player_forward(&game->player))
(float) 0.972122609
(lldb) p drone_in_cone(&game->drones[2], game->player.position, player_forward(&game->player))
(int) 1
(lldb) p drone_in_sight(&game->drones[2], game->doors, game->door_count, game->player.position, player_forward(&game->player))
(int) 0
(lldb) p world_blocks(game->player.position, game->drones[2].pos)
(int) 1
(lldb) p doors_block(game->doors, game->door_count, game->player.position, game->drones[2].pos)
(int) 0
```

12.86 m away, which is inside 16 m, with a dot product of 0.9721: `drone_in_cone` says 1. But `drone_in_sight` says 0, because `world_blocks` found a wall. The door is not on this line at all. Which wall is it? It is box number 7:

```
(lldb) p WORLD_BOXES[7]
(const Box)  (min_x = -6, min_z = -6.5, max_x = -1.125, max_z = -6)
(lldb) p box_crosses(WORLD_BOXES[7], game->player.position, game->drones[2].pos)
(int) 1
```

**8. The slab test, one axis at a time.** Make two LLDB variables of your own, names that start with `$`, and hand their addresses to `box_clip`. First the x axis: the line starts at 0 and goes -3, and the wall runs from -6 to -1.125:

```
(lldb) expr float $enter = 0.0f
(lldb) expr float $leave = 1.0f
(lldb) p box_clip(0.0f, -3.0f, -6.0f, -1.125f, &$enter, &$leave)
(int) 1
(lldb) p $enter
(float) 0.375
(lldb) p $leave
(float) 1
```

Now the z axis, on what is left: start 0, step -12.5, edges -6.5 and -6:

```
(lldb) p box_clip(0.0f, -12.5f, -6.5f, -6.0f, &$enter, &$leave)
(int) 1
(lldb) p $enter
(float) 0.479999989
(lldb) p $leave
(float) 0.519999981
```

0.375 and 1, then 0.48 and 0.52: the numbers of Part 6. Something is left, so the line goes through the wall. The other wall between A and B is box 8:

```
(lldb) p box_crosses(WORLD_BOXES[8], game->player.position, game->drones[2].pos)
(int) 0
```

**9. A shut door.** No drone stands straight behind a door at the start, so move drone 2 there, to the middle of room B:

```
(lldb) expr game->drones[2].pos = (Vector3){ 0.0f, 1.4f, -12.5f }
(Vector3) $3 = (x = 0, y = 1.39999998, z = -12.5)
(lldb) p world_blocks(game->player.position, game->drones[2].pos)
(int) 0
(lldb) p game->doors[2]
(Door) {
  center = (x = 0, y = 0, z = -6.25)
  along_x = 1
  open = 0
  target = 0
}
(lldb) p doors_block(game->doors, game->door_count, game->player.position, game->drones[2].pos)
(int) 1
(lldb) p drone_in_sight(&game->drones[2], game->doors, game->door_count, game->player.position, player_forward(&game->player))
(int) 0
```

No wall: the line runs through the doorway. But door 2 has `open = 0`, so it is solid and the drone is safe. Open it by hand, look again, then put everything back:

```
(lldb) expr game->doors[2].open = 1.0f
(float) $4 = 1
(lldb) p drone_in_sight(&game->drones[2], game->doors, game->door_count, game->player.position, player_forward(&game->player))
(int) 1
(lldb) expr game->doors[2].open = 0.0f
(float) $5 = 0
(lldb) expr game->drones[2].pos = (Vector3){ -3.0f, 1.4f, -12.5f }
(Vector3) $6 = (x = -3, y = 1.39999998, z = -12.5)
```

**10. Stand somewhere else.** Put the player in room B at (5, 1.7, -12.5), facing along negative X. Drones 2 and 3 are then both straight ahead, one behind the other:

```
(lldb) expr game->player.position = (Vector3){ 5.0f, 1.7f, -12.5f }
(Vector3) $7 = (x = 5, y = 1.70000005, z = -12.5)
(lldb) expr game->player.yaw = -1.5707964f
(float) $8 = -1.57079637
(lldb) p player_forward(&game->player)
(Vector3)  (x = -1, y = 0, z = 4.37113883E-8)
(lldb) p (float)Vector3Distance(game->drones[2].pos, game->player.position)
(float) 8.00562286
(lldb) p (float)Vector3Distance(game->drones[3].pos, game->player.position)
(float) 2.02237487
(lldb) p drone_in_sight(&game->drones[2], game->doors, game->door_count, game->player.position, player_forward(&game->player))
(int) 1
(lldb) p drone_in_sight(&game->drones[3], game->doors, game->door_count, game->player.position, player_forward(&game->player))
(int) 1
```

-1.5707964 is a quarter turn to the left, in radians. The aim is (-1, 0, 0). (The `4.37113883E-8` is 0.00000004: as close to zero as a `float` gets here.) Drone 3 is 2.02 m in front of you. Drone 2 is 8.01 m away, behind it. Both are in sight.

> **Stop and predict:** you fire. Drone 2 comes first in the array. Drone 3 is nearer. Which one does `drones_shoot` destroy?

**11. Fire the test, three times.**

```
(lldb) p drones_shoot(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, player_forward(&game->player))
(int) 3
(lldb) p game->drones[3]
(Drone) {
  pos = (x = 3, y = 1.39999998, z = -12.5)
  spin = 0
  alive = 0
  slide = (x = 2.80259693E-45, y = 3.3743267E-42, z = 1.40129846E-45)
  dodge = 0
}
(lldb) p drones_alive(game->drones, game->drone_count)
(int) 7
```

It returned 3: the **near** drone, although 2 comes before it in the array. Its `alive` is now 0, and nothing else about it changed. Seven drones are left. Fire again, and once more:

```
(lldb) p drones_shoot(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, player_forward(&game->player))
(int) 2
(lldb) p drones_shoot(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, player_forward(&game->player))
(int) -1
(lldb) p drones_alive(game->drones, game->drone_count)
(int) 6
```

The second shot found drone 2, because drone 3 now fails the `!drone->alive` test. The third shot found nothing and returned -1. One shot, one drone, nearest first.

Notice that calling `drones_shoot` by hand started no cooldown and played no sound. Those belong to `game_fire`. The modules really are separate.

**12. Go back to the start and let half a second go by.** The first frame of a game has a `dt` of 0. Tell breakpoint 1 to ignore its next 30 hits:

```
(lldb) expr game->player.position = (Vector3){ 0.0f, 1.7f, 0.0f }
(Vector3) $9 = (x = 0, y = 1.70000005, z = 0)
(lldb) expr game->player.yaw = 0.0f
(float) $10 = 0
(lldb) breakpoint modify --ignore-count 30 1
(lldb) continue
Process 75167 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
```

**13. Pull the trigger, by hand.**

```
(lldb) expr weapon_shoot(&game->weapon)
(lldb) p game->weapon
(Weapon)  (cooldown = 0.550000012, muzzle = 0.0599999987)
(lldb) p weapon_ready(&game->weapon)
(int) 0
```

Both timers are set: 0.55 and 0.06. `weapon_ready` now says 0. If you clicked the mouse at this moment, the first line of `game_fire` would return at once.

**14. Stop in the tick.**

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name weapon_tick
Breakpoint 2: where = shoot`weapon_tick + 20 at weapon.c:33:37, address = 0x0000000100004c28
(lldb) continue
Process 75167 resuming
Process 75167 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100004c28 shoot`weapon_tick(weapon=0x000000016fdfe160, dt=0.0172529574) at weapon.c:33:37
   30  	
   31  	void weapon_tick(Weapon *weapon, float dt)
   32  	{
-> 33  	    weapon->cooldown = weapon_lower(weapon->cooldown, dt);
    	                                    ^
   34  	    weapon->muzzle = weapon_lower(weapon->muzzle, dt);
   35  	}
   36  	
Target 0: (shoot) stopped.
(lldb) frame variable
(Weapon *) weapon = 0x000000016fdfe160
(float) dt = 0.0172529574
(lldb) p *weapon
(Weapon)  (cooldown = 0.550000012, muzzle = 0.0599999987)
```

`dt` is 0.0173 seconds: one frame. `*weapon` follows the pointer to the real timers inside the `Game`.

**15. Step into the countdown.** `step` goes **into** the function on the current line:

```
(lldb) step
Process 75167 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100004c70 shoot`weapon_lower(timer=0.550000012, dt=0.0172529574) at weapon.c:21:14
   18  	 */
   19  	static float weapon_lower(float timer, float dt)
   20  	{
-> 21  	    timer -= dt;
    	             ^
   22  	    return timer < 0.0f ? 0.0f : timer;
   23  	}
   24  	
Target 0: (shoot) stopped.
(lldb) frame variable
(float) timer = 0.550000012
(float) dt = 0.0172529574
(lldb) next
(lldb) frame variable timer
(float) timer = 0.53274703
(lldb) finish
Return value: (float) $11 = 0.53274703
```

(From here on, the "Process stopped" printouts after `next`, `finish` and `continue` are left out, and only the commands and the values are shown.)

0.550000012 - 0.0172529574 = 0.53274703. It is not below zero, so the clamp let it through, and `finish` shows the same number coming back as the return value.

**16. The second timer, and how you got here.**

```
(lldb) next
(lldb) p *weapon
(Weapon)  (cooldown = 0.53274703, muzzle = 0.0599999987)
(lldb) step
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
   * frame #0: 0x0000000100004c70 shoot`weapon_lower(timer=0.0599999987, dt=0.0172529574) at weapon.c:21:14
     frame #1: 0x0000000100004c50 shoot`weapon_tick(weapon=0x000000016fdfe160, dt=0.0172529574) at weapon.c:34:22
     frame #2: 0x0000000100002ea0 shoot`game_combat(game=0x000000016fdfdee0, dt=0.0172529574) at game.c:220:5
     frame #3: 0x0000000100002bf8 shoot`game_update(game=0x000000016fdfdee0, dt=0.0172529574) at game.c:238:5
     frame #4: 0x0000000100002870 shoot`game_frame(game=0x000000016fdfdee0) at game.c:546:5
     frame #5: 0x000000010000283c shoot`game_run(game=0x000000016fdfdee0) at game.c:562:9
     frame #6: 0x0000000100004440 shoot`main at main.c:22:5
     frame #7: 0x0000000198774f90 dyld`start + 6652
```

The cooldown has been stored back: 0.533. The muzzle timer is still 0.06, because its line has not finished. You are inside `weapon_lower` for the second time, now with `timer=0.0599999987`. The same small helper serves both timers.

Read the backtrace from the bottom up: `main`, `game_run`, `game_frame`, `game_update`, `game_combat`, `weapon_tick`, `weapon_lower`. That is the frame diagram of Part 8. One `dt` is handed down through four calls.

```
(lldb) finish
Return value: (float) $12 = 0.0427470431
(lldb) next
(lldb) p *weapon
(Weapon)  (cooldown = 0.53274703, muzzle = 0.0427470431)
```

One frame gone. Both timers are lower by the same 0.0173.

**17. Watch four more frames.** `continue` runs to the next frame's `weapon_tick`. `finish` runs to its end and stops in `game_combat`, where `game` is in view:

```
(lldb) continue
(lldb) finish
(lldb) p game->weapon
(Weapon)  (cooldown = 0.482747018, muzzle = 0)
(lldb) continue
(lldb) finish
(lldb) p game->weapon
(Weapon)  (cooldown = 0.461429983, muzzle = 0)
(lldb) continue
(lldb) finish
(lldb) p game->weapon
(Weapon)  (cooldown = 0.44107756, muzzle = 0)
(lldb) continue
(lldb) finish
(lldb) p game->weapon
(Weapon)  (cooldown = 0.420385778, muzzle = 0)
```

The `dt` of each frame is in the stop lines that are left out here. For these four frames it was 0.0500, 0.0213, 0.0204 and 0.0207.

| Frame | `dt` | `cooldown` after | `muzzle` after |
| ----- | ---- | ---------------- | -------------- |
| 1 | 0.0173 | 0.5327 | 0.0427 |
| 2 | 0.0500 | 0.4827 | 0 |
| 3 | 0.0213 | 0.4614 | 0 |
| 4 | 0.0204 | 0.4411 | 0 |
| 5 | 0.0207 | 0.4204 | 0 |

Look at frame 2. You spent a long time stopped in steps 15 and 16, and the game would count all of it as part of the frame. `game_dt` holds it to 0.05 (Week 25). The muzzle timer still went from 0.0427 to 0.0427 - 0.05 = -0.0073, and the clamp caught it: it reads exactly `0`, not a negative number. In the game at full speed the flash lasts four frames, as the table in Part 2 of the notebook shows.

Check frame 3 yourself: 0.482747018 - 0.0213170424 = 0.461430.

**18. See the recoil.** Stop in `game_gun_pos`, on the line just after `reach` is worked out:

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) breakpoint set --file game.c --line 471
Breakpoint 3: where = shoot`game_gun_pos + 208 at game.c:471:58, address = 0x0000000100003b74
(lldb) continue
Process 75167 resuming
Process 75167 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x0000000100003b74 shoot`game_gun_pos(game=0x000000016fdfdee0, f=(x = 0, y = 0, z = -1)) at game.c:471:58
   468 	    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
   469 	    Vector3 u = Vector3CrossProduct(r, f);
   470 	    float reach = 0.42f - game->weapon.cooldown * 0.06f;
-> 471 	    Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));
    	                                                         ^
   472 	    p = Vector3Add(p, Vector3Scale(r, 0.16f));
   473 	    return Vector3Add(p, Vector3Scale(u, -0.22f));
   474 	}
Target 0: (shoot) stopped.
(lldb) frame variable reach
(float) reach = 0.394776851
(lldb) p game->weapon.cooldown
(float) 0.420385778
(lldb) p 0.42f - game->weapon.cooldown * 0.06f
(float) 0.394776851
```

This is the draw half of frame 5. The cooldown is 0.4204, so `reach` is 0.42 - 0.4204 × 0.06 = 0.3948 m. The gun is being drawn 2.5 cm closer to the eye than its resting 0.42 m, and it is on its way forward. The last line shows LLDB doing the same sum as the code, with the same answer.

**19. Wait for the cooldown to end.** Switch back to the frame breakpoint and skip 40 frames:

```
(lldb) breakpoint disable 3
1 breakpoints disabled.
(lldb) breakpoint enable 1
1 breakpoints enabled.
(lldb) breakpoint modify --ignore-count 40 1
(lldb) continue
Process 75167 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
(lldb) p game->weapon
(Weapon)  (cooldown = 0, muzzle = 0)
(lldb) p weapon_ready(&game->weapon)
(int) 1
```

Both timers are back at exactly 0, not at some small negative number, and the gun is ready. The whole life of one shot has gone by: set, count down, clamp, ready.

**20. Stop the game and leave.**

```
(lldb) kill
Process 75167 exited with status = 9 (0x00000009) killed
(lldb) quit
```

You measured a miss, a near miss and a hit with one number each. You watched a wall and a shut door stop a shot, and saw exactly how. You fired a shotgun with no mouse and watched two `float` values run out. A shot is a dot product, two cuts for every box, and a search for the nearest. Nothing was hidden.

---

Next: [Week 28](../WEEK028/WEEK028.md).
