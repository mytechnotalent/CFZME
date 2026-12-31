# Week 28a: Every Line and Every Step in LLDB

This is the second notebook of [Week 28](WEEK028.md), *Boom: Explosions, Object Pools and Things That Fade*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will look at the empty pool, destroy a drone without a mouse, fill all eight slots and ask for a ninth, and then follow one blast from its first frame to its last, reading its progress and its radius as they are worked out.

---

## The source code

The new code of the week is in five files. `box`, `world`, `player`, `door`, `item`, `sfx`, `drone` and `weapon` are unchanged from Week 27.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `effects.h`

```c
#ifndef EFFECTS_H
#define EFFECTS_H

#include <raylib.h>

#define BLAST_MAX 8
#define BLAST_LIFE 0.55f

typedef struct Blast {
    Vector3 pos;  // Where the blast burns, in world space.
    float life;   // Seconds of life left; zero or less means free.
} Blast;

void blasts_init(Blast blasts[]);

void blast_spawn(Blast blasts[], Vector3 pos);

void blasts_update(Blast blasts[], float dt);

void blasts_draw(const Blast blasts[]);

#endif
```

### `effects.c`

```c
#include "effects.h"

static void blast_draw(const Blast *blast)
{
    float p = 1.0f - blast->life / BLAST_LIFE;  // 0 at birth, 1 at the end
    float r = 0.35f + p * 1.0f;
    // The core first: the see-through shell drawn after it blends over it.
    DrawSphere(blast->pos, r * 0.6f, Fade((Color){ 255, 230, 120, 255 }, 1.0f - p));
    DrawSphere(blast->pos, r, Fade((Color){ 255, 140, 30, 255 }, 1.0f - p));
}

void blasts_init(Blast blasts[])
{
    for (int i = 0; i < BLAST_MAX; i++) {
        blasts[i].life = 0.0f;
    }
}

void blast_spawn(Blast blasts[], Vector3 pos)
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) continue;
        blasts[i].pos = pos;
        blasts[i].life = BLAST_LIFE;
        return;
    }
}

void blasts_update(Blast blasts[], float dt)
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) blasts[i].life -= dt;
    }
}

void blasts_draw(const Blast blasts[])
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) blast_draw(&blasts[i]);
    }
}
```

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
    InitWindow(1600, 900, "C From Zero - Week 28: Effects");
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

static void game_combat(Game *game, float dt)
{
    weapon_tick(&game->weapon, dt);
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
    blasts_update(game->blasts, dt);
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

### `effects.h`

- **`#ifndef EFFECTS_H` / `#define EFFECTS_H` / `#endif`** The header guard: the file's contents are used only once, however often it is included.
- **`#include <raylib.h>`** Brings in `Vector3`.
- **`#define BLAST_MAX 8`** The number of slots in the pool.
- **`#define BLAST_LIFE 0.55f`** How long one blast burns, in seconds.
- **`typedef struct Blast {`** Begins the type that describes one blast.
- **`Vector3 pos;`** Where the blast burns.
- **`float life;`** Seconds left. Zero or less means the slot is free.
- **`} Blast;`** Ends the type and names it `Blast`.
- **`void blasts_init(Blast blasts[]);`** Declares the function that frees every slot.
- **`void blast_spawn(Blast blasts[], Vector3 pos);`** Declares the function that starts one blast at a point.
- **`void blasts_update(Blast blasts[], float dt);`** Declares the function that ages every burning blast.
- **`void blasts_draw(const Blast blasts[]);`** Declares the function that draws every burning blast. `const`: it only reads the pool.

### `effects.c`

- **`#include "effects.h"`** The file's own header. Nothing else is needed.
- **`static void blast_draw(const Blast *blast)`** Begins the private function that draws one blast.
- **`float p = 1.0f - blast->life / BLAST_LIFE;`** The progress: 0 when the blast is new, 1 when its life is used up.
- **`float r = 0.35f + p * 1.0f;`** The radius: 0.35 m at the start, growing by 1.0 m over the life.
- **`DrawSphere(blast->pos, r * 0.6f, Fade((Color){ 255, 230, 120, 255 }, 1.0f - p));`** Draws the pale yellow core first, six tenths the size, with alpha equal to the fraction of life left.
- **`DrawSphere(blast->pos, r, Fade((Color){ 255, 140, 30, 255 }, 1.0f - p));`** Then draws the orange shell, with the same alpha. It is nearer, so it blends over the core.
- **`void blasts_init(Blast blasts[])`** Begins the function that clears the pool.
- **`for (int i = 0; i < BLAST_MAX; i++) {`** For each of the eight slots.
- **`blasts[i].life = 0.0f;`** No life: the slot is free.
- **`void blast_spawn(Blast blasts[], Vector3 pos)`** Begins the function that starts a blast.
- **`for (int i = 0; i < BLAST_MAX; i++) {`** Look at the slots in order.
- **`if (blasts[i].life > 0.0f) continue;`** This slot is busy: go on to the next.
- **`blasts[i].pos = pos;`** A free slot: store where the blast burns.
- **`blasts[i].life = BLAST_LIFE;`** Give it its full life, which also marks the slot busy.
- **`return;`** One slot is enough: leave. If the loop ends without reaching this line, nothing was spawned.
- **`void blasts_update(Blast blasts[], float dt)`** Begins the once-a-frame aging.
- **`for (int i = 0; i < BLAST_MAX; i++) {`** For each slot.
- **`if (blasts[i].life > 0.0f) blasts[i].life -= dt;`** If it is burning, take `dt` seconds off its life.
- **`void blasts_draw(const Blast blasts[])`** Begins the once-a-frame drawing.
- **`for (int i = 0; i < BLAST_MAX; i++) {`** For each slot.
- **`if (blasts[i].life > 0.0f) blast_draw(&blasts[i]);`** If it is burning, draw it, by address.

### `game.h`

- **`#include <raylib.h>`** For `Model`.
- **`#include "door.h"`, `"drone.h"`, `"item.h"`, `"player.h"`, `"sfx.h"`, `"weapon.h"`** The types of the fields below.
- **`#include "effects.h"`** New: for `Blast` and `BLAST_MAX`.
- **`Player player;`** The player.
- **`Door doors[DOOR_MAX];` and `int door_count;`** The doors and how many are in use.
- **`Item items[ITEM_MAX];` and `int item_count;`** The gears and how many there are.
- **`Drone drones[DRONE_MAX];` and `int drone_count;`** The drones and how many there are.
- **`Weapon weapon;`** The shotgun's timers.
- **`Blast blasts[BLAST_MAX];`** New: the pool of eight blasts.
- **`Model door_model;`, `item_model`, `exit_model`, `drone`, `rotor`, `gun`** The six loaded models.
- **`Sfx sfx;`** The sounds.
- **`int won;`** 1 once the exit has been reached.
- **`float step_walked;`** Distance walked since the last footstep.
- **The three declarations** `game_start`, `game_run` and `game_stop`.

### `game.c`

- **`#include "game.h"` and `#include "world.h"`** The file's own header, then the level's.
- **`#include <raymath.h>` and `#include <rlgl.h>`** Vector maths, and raylib's lower drawing layer.
- **`#define FRAME_MAX 0.05f`** The longest step one frame may take.
- **`static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };`** Where the exit stands.
- **`#define EXIT_RANGE 2.6f`** How near you must be to use the exit.
- **`#define STEP_STRIDE 1.8f`** Meters walked between footsteps.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 28: Effects");`** Opens the window.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`DisableCursor();`** Hides the pointer and keeps it in the window.
- **`if (t->id == 0) return;`** No texture in this slot: leave.
- **`GenTextureMipmaps(t);`** Makes smaller copies of the texture for distance.
- **`SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);`** Picks the sharpest filtering.
- **`for (int i = 0; i < model.materialCount; i++) {`** For every material of the model.
- **`for (int m = 0; m < 12; m++)`** For each of its 12 texture slots.
- **`game_crisp_tex(&model.materials[i].maps[m].texture);`** Sharpen that slot's texture.
- **`Model model = LoadModel(path);`** Reads the `.glb` file.
- **`game_crisp(model);`** Sharpens all its textures.
- **`model.materials[i].shader = world_textured_shader();`** Gives each material the level's shader.
- **`world_mute_metal(model);`** Keeps the non-metals from shining.
- **`return model;`** Hands the finished model back.
- **`game->door_model = game_prop_model("assets/door.glb");`** and the five lines after it: load the door, gear, exit, drone, rotor and gun.
- **`game->won = 0;`** Not won yet.
- **`game->step_walked = 0.0f;`** No distance toward the next footstep.
- **`player_init(&game->player);`** Puts the player at the start.
- **`doors_init(game->doors, &game->door_count);`** Fills the doors and their count.
- **`items_init(game->items, &game->item_count);`** Fills the gears and their count.
- **`drones_init(game->drones, &game->drone_count);`** Fills the drones and their count.
- **`weapon_init(&game->weapon);`** Clears the gun's timers.
- **`blasts_init(game->blasts);`** New: frees all eight slots of the pool.
- **`game_reset_state(game);`** Clears `won` and `step_walked`.
- **`game->step_walked += moved;`** Adds this frame's distance.
- **`if (game->step_walked < STEP_STRIDE) return;`** Not a full stride yet: leave.
- **`game->step_walked = 0.0f;`** Start counting the next stride.
- **`PlaySound(game->sfx.step);`** Play a footstep.
- **`Vector3 was = game->player.position;`** Remember where the player was.
- **`player_turn(&game->player, dt);`** Aim.
- **`player_walk(&game->player, dt);`** Move.
- **`world_collide(&game->player.position, PLAYER_RADIUS);`** Push the player out of walls.
- **`doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);`** Push the player out of shut doors.
- **`doors_update(game->doors, game->door_count, dt);`** Slide every door one step.
- **`game_footsteps(game, Vector3Distance(was, game->player.position));`** Count the distance really moved.
- **`if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;`** Too far from the exit: leave.
- **`if (items_taken(game->items, game->item_count) < game->item_count) {`** Are some gears still missing?
- **`PlaySound(game->sfx.locked);` and `return;`** Then buzz and leave.
- **`game->won = 1;`** All gears taken: the game is won.
- **`PlaySound(game->sfx.win);`** Play the win sound.
- **`if (!IsKeyPressed(KEY_E)) return;`** E did not go down this frame: leave.
- **`if (door_toggle_near(game->doors, game->door_count, game->player.position)) {`** Was a door in reach toggled?
- **`PlaySound(game->sfx.door);` and `return;`** Then play the door sound and leave.
- **`game_try_exit(game);`** No door: try the exit.
- **`if (items_collect(game->items, game->item_count, game->player.position)) {`** Was a gear collected this frame?
- **`PlaySound(game->sfx.pickup);`** Then play the pickup sound.
- **`static void game_kill_drone(Game *game, int i)`** New: begins the function for everything that follows a drone's destruction.
- **`blast_spawn(game->blasts, game->drones[i].pos);`** New: start a blast where drone `i` is.
- **`PlaySound(game->sfx.explosion);`** New: play the boom.
- **`if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;`** No click, or the gun is still cooling: leave.
- **`weapon_shoot(&game->weapon);`** Start the cooldown and the muzzle flash.
- **`PlaySound(game->sfx.shotgun);`** Play the shot.
- **`Vector3 aim = player_forward(&game->player);`** The direction of the shot.
- **`int hit = drones_shoot(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, aim);`** Changed: destroy the nearest drone in the cone and in sight, and keep its index, or -1.
- **`if (hit >= 0) game_kill_drone(game, hit);`** New: if a drone was destroyed, burst it.
- **`weapon_tick(&game->weapon, dt);`** Count the gun's timers down.
- **`drones_update(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, dt);`** Fly the drones.
- **`blasts_update(game->blasts, dt);`** New: count every burning blast down.
- **`game_fire(game);`** Fire, if asked to.
- **`if (game->won) return;`** A won game stands still.
- **`game_move(game, dt);`, `game_use(game);`, `game_pickups(game);`, `game_combat(game, dt);`** The update half of a frame.
- **`float angle = door.along_x ? 0.0f : 90.0f;`** No turn for an along-X door, a quarter turn for the others.
- **`DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the door at its slab position.
- **`for ... game_draw_door(game, game->doors[i]);`** Draws every door.
- **`DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 }, (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws a gear, turned 60 degrees for each second of game time.
- **`if (!game->items[i].taken) game_draw_item(game, game->items[i]);`** Draws each gear not yet taken.
- **`int open = items_taken(game->items, game->item_count) >= game->item_count;`** 1 if every gear is taken.
- **`Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };`** Green if open, red if not.
- **`DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, color);`** Draws the exit with that tint.
- **`Vector3 at = { drone.pos.x + sx * DRONE_MOTOR_OFF, drone.pos.y + DRONE_ROTOR_Y, drone.pos.z + sz * DRONE_MOTOR_OFF };`** Where one motor is.
- **`DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, drone.spin * sx * sz, (Vector3){ 1, 1, 1 }, WHITE);`** Draws a rotor there, turned by the drone's spin.
- **`DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the drone's body.
- **`for (int i = 0; i < 4; i++) game_draw_rotor(game, drone, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);`** Draws the four rotors, one on each corner.
- **`if (game->drones[i].alive) game_draw_drone(game, game->drones[i]);`** Draws each living drone.
- **`game_draw_drones(game);`** The solid drones first.
- **`blasts_draw(game->blasts);`** New: the see-through blasts after them.
- **`static void game_draw_gun(Game *game);`** Tells the compiler the function exists before it is used.
- **`rlDrawRenderBatchActive();`** Sends the shapes collected so far, the blasts among them.
- **`rlColorMask(false, false, false, false);`** No color is written for now.
- **`rlClearScreenBuffers();`** So this clears only the depth.
- **`rlColorMask(true, true, true, true);`** Color is written again.
- **`game_draw_gun(game);`** Draws the gun and its flash.
- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`world_draw(camera);`** The level.
- **`game_draw_doors(game);`, `game_draw_items(game);`, `game_draw_exit(game);`** Doors, gears, exit.
- **`game_draw_combat(game);`** Drones, then blasts.
- **`if (!game->won) game_draw_viewmodel(game);`** The gun, while the game is being played.
- **`EndMode3D();`** Ends 3D drawing.
- **`const char *text = "YOU WIN";`** The win message.
- **`int width = MeasureText(text, 80);`** Its width in pixels at size 80.
- **`DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 46, 255, 138, 255 });`** Draws it centered, in green.
- **`int have = items_taken(game->items, game->item_count);`** Gears taken.
- **`int left = drones_alive(game->drones, game->drone_count);`** Drones still flying.
- **`DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);`** The counts.
- **`DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);`** The hint.
- **`if (game->won) game_hud_win();`** The win message, once won.
- **`if (!game->won) game_hud_play(game);`** Otherwise the playing text.
- **`int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;`** The middle of the screen.
- **`Color c = (Color){ 240, 240, 240, 230 };`** Near-white, slightly see-through.
- **The four `DrawLine` calls and `DrawCircleV`** The four arms of the crosshair and its center dot.
- **`Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));`** The direction to the right of the aim.
- **`Vector3 u = Vector3CrossProduct(r, f);`** The direction up from the aim.
- **`float s = 0.85f;`** The gun's scale.
- **`Matrix m = { ... };`** The gun's rotation, scale and position in one matrix.
- **`gun->transform = m;`** Stores it in the model.
- **`Camera3D cam = player_camera(&game->player);`** The camera, for the eye position.
- **`float reach = 0.42f - game->weapon.cooldown * 0.06f;`** How far forward the gun hangs: less while the cooldown runs.
- **`Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));`** Forward from the eye.
- **`p = Vector3Add(p, Vector3Scale(r, 0.16f));`** A little to the right.
- **`return Vector3Add(p, Vector3Scale(u, -0.22f));`** And a little down.
- **`DrawSphere(tip, 0.05f, (Color){ 255, 245, 200, 255 });`** The solid pale core of the flash, drawn first.
- **`DrawSphere(tip, 0.09f, (Color){ 255, 180, 60, 150 });`** The orange glow around it, drawn second. Its alpha of 150 makes it see-through, so it blends over the core.
- **`Vector3 f = player_forward(&game->player);`** The aim.
- **`Vector3 p = game_gun_pos(game, f);`** Where the gun hangs.
- **`game_gun_place(&game->gun, f, p);`** Turns and places the gun.
- **`DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);`** Draws it.
- **`if (game->weapon.muzzle > 0.0f) game_gun_flash(Vector3Add(p, Vector3Scale(f, 0.74f)));`** Draws the flash at the muzzle while its timer runs.
- **`if (!game->won) game_crosshair();`** The crosshair, while playing.
- **`game_hud_end(game);`** The text.
- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near black.
- **`game_draw_world(game, camera);` and `game_hud(game);`** The 3D scene, then the overlay.
- **`EndDrawing();`** Shows the frame.
- **`float dt = GetFrameTime();`** and **`return dt > FRAME_MAX ? FRAME_MAX : dt;`** The frame's time, 0.05 s at most.
- **`game_update(game, game_dt());`** Updates with that step.
- **`game_draw(game);`** Draws.
- **`game_open_window(); world_load(); sfx_load(&game->sfx); game_make_models(game); game_reset(game);`** Start-up: window, level, sounds, models, reset.
- **`while (!WindowShouldClose()) { game_frame(game); }`** The game loop.
- **The six `UnloadModel` calls** Give the models back.
- **`game_drop_models(game); sfx_unload(&game->sfx); world_unload(); CloseWindow();`** Give everything back and close the window.

### `main.c`

- **`Game game;`** The one variable that holds the whole game, pool included.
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
cp -R WEEK028 WEEK028dbg
cd WEEK028dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 28: Effects");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The game still runs every frame; you just do not see it.

You are going to set off a lot of explosions. If you want them silent, add one line to the copy's `sfx.c`, straight after `InitAudioDevice();`:

```c
    SetMasterVolume(0.0f);
```

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o blast
lldb ./blast
```

Every piece of output below is real. It was captured from exactly such a hidden, silent copy. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK028dbg` folder when you are done.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = blast`game_frame + 16 at game.c:562:17, address = 0x0000000100002b98
(lldb) run
```

raylib prints its loading log, and then:

```
Process 76556 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100002b98 blast`game_frame(game=0x000000016fdfde60) at game.c:562:17
   559 	 */
   560 	static void game_frame(Game *game)
   561 	{
-> 562 	    game_update(game, game_dt());
    	                ^
   563 	    game_draw(game);
   564 	}
   565 	
Target 0: (blast) stopped.
```

Everything is loaded and `game_reset` has run. No frame has been drawn yet.

**2. How big is the pool?**

```
(lldb) p sizeof(Blast)
(unsigned long) 16
(lldb) p sizeof(game->blasts)
(unsigned long) 128
```

One blast is 16 bytes: four `float` values of 4 bytes each. Eight of them are 128 bytes. That memory is part of the `Game` variable in `main`. Nobody asked for it and nobody will hand it back.

**3. Look at a free slot.**

```
(lldb) p game->blasts[0]
(Blast) {
  pos = (x = 0, y = 0, z = 0)
  life = 0
}
(lldb) p game->blasts[0].life > 0.0f
(bool) false
```

`blasts_init` set `life` to 0. The second command is the pool's own test, typed by hand. `false` means "free".

**4. Where are the player and the first drone?**

```
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
(lldb) p game->drones[0]
(Drone) {
  pos = (x = -3, y = 1.39999998, z = -5)
  spin = 0
  alive = 1
  slide = (x = 9.4039548E-38, y = 1.12103877E-43, z = -3.19866847E-24)
  dodge = 0
}
(lldb) p player_forward(&game->player)
(Vector3)  (x = 0, y = 0, z = -1)
```

The player is in the middle of room A, looking straight along negative Z. Drone 0 is ahead and to the left. (`slide` holds leftover bytes. It is read only while `dodge` is above zero, and it is always written first.)

> **Stop and predict:** Week 27's cone needs a dot product above 0.95. The vector from the player to drone 0 is (-3, -0.3, -5), with a length of about 5.84. Made length one, its Z part is -5 / 5.84 = -0.856. The dot product with the aim (0, 0, -1) is 0.856. Will a shot from here hit drone 0?

**5. Fire the cone by hand.** LLDB can call your functions for you. This is the middle of `game_fire`, without the mouse:

```
(lldb) p drones_shoot(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, player_forward(&game->player))
(int) -1
```

Not drone 0: 0.856 is below 0.95. So the answer is -1, a miss. Drones 2 and 3 in room B are inside the cone, with a dot product of 0.972 each, but a wall stands in front of both, and `drones_shoot` will not shoot through a wall (Week 27).

**6. Turn to face drone 0 and fire again.**

```
(lldb) expr game->player.yaw = -0.54f
(float) $0 = -0.540000021
(lldb) p player_forward(&game->player)
(Vector3)  (x = -0.514136016, y = 0, z = -0.857708693)
(lldb) p drones_shoot(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, player_forward(&game->player))
(int) 0
(lldb) p game->drones[0].alive
(int) 0
```

A yaw of -0.54 radians turns the player about 31 degrees to the left. The aim now points almost exactly at drone 0, and `drones_shoot` returns `0`. Its `alive` is 0.

**7. Now the new function.** `game_fire` would hand that `0` to `game_kill_drone`. Do the same:

```
(lldb) expr game_kill_drone(game, 0)
(lldb) p game->blasts[0]
(Blast) {
  pos = (x = -3, y = 1.39999998, z = -5)
  life = 0.550000012
}
(lldb) p game->blasts[1].life
(float) 0
```

Slot 0 now holds a blast. Its `pos` is the drone's position, copied. Its `life` is `BLAST_LIFE`. (The `0.550000012` is the nearest `float` to 0.55.) Slot 1 was not touched: `blast_spawn` left at its `return` after filling one slot.

**8. Fill the pool.** LLDB will run a whole C loop for you. Spawn seven more blasts, one at each of the other drones:

```
(lldb) expr for (int i = 1; i < 8; i++) blast_spawn(game->blasts, game->drones[i].pos)
(lldb) frame variable game->blasts
(Blast[8]) game->blasts = {
  [0] = {
    pos = (x = -3, y = 1.39999998, z = -5)
    life = 0.550000012
  }
  [1] = {
    pos = (x = 3, y = 1.39999998, z = -5)
    life = 0.550000012
  }
  [2] = {
    pos = (x = -3, y = 1.39999998, z = -12.5)
    life = 0.550000012
  }
  [3] = {
    pos = (x = 3, y = 1.39999998, z = -12.5)
    life = 0.550000012
  }
  [4] = {
    pos = (x = 9.5, y = 1.39999998, z = -12.5)
    life = 0.550000012
  }
  [5] = {
    pos = (x = 15.5, y = 1.39999998, z = -12.5)
    life = 0.550000012
  }
  [6] = {
    pos = (x = 12.5, y = 1.39999998, z = -3)
    life = 0.550000012
  }
  [7] = {
    pos = (x = 12.5, y = 1.39999998, z = 3)
    life = 0.550000012
  }
}
```

Eight slots, eight blasts, each in the next free slot: first fit. Every slot is busy.

> **Stop and predict:** the pool is full. What will a ninth `blast_spawn` do?

**9. Ask for a ninth.** Use a position that is easy to recognize:

```
(lldb) expr blast_spawn(game->blasts, (Vector3){ 9.0f, 9.0f, 9.0f })
(lldb) p game->blasts[0].pos
(Vector3)  (x = -3, y = 1.39999998, z = -5)
(lldb) p game->blasts[7].pos
(Vector3)  (x = 12.5, y = 1.39999998, z = 3)
```

Nothing. No error and no message. The first slot and the last slot hold what they held before. The loop found every slot busy, ran out, and the function returned. The ninth blast was dropped.

**10. Free one slot in the middle and ask again.**

```
(lldb) expr game->blasts[3].life = 0.0f
(float) $1 = 0
(lldb) expr blast_spawn(game->blasts, (Vector3){ 9.0f, 9.0f, 9.0f })
(lldb) p game->blasts[3]
(Blast) {
  pos = (x = 9, y = 9, z = 9)
  life = 0.550000012
}
```

This time it landed, in slot 3: the first free slot, and the only one. The old blast's position was simply written over. That is a slot being **reused**.

**11. Clear the pool and look at what is left behind.**

```
(lldb) expr blasts_init(game->blasts)
(lldb) p game->blasts[3]
(Blast) {
  pos = (x = 9, y = 9, z = 9)
  life = 0
}
```

`life` is 0, so the slot is free. But `pos` is still (9, 9, 9). `blasts_init` does not clean it, and it does not need to: nothing ever reads the position of a slot with no life.

**12. Start one blast to follow.**

```
(lldb) expr blast_spawn(game->blasts, game->drones[0].pos)
(lldb) p game->blasts[0]
(Blast) {
  pos = (x = -3, y = 1.39999998, z = -5)
  life = 0.550000012
}
```

**13. Stop where the blast is aged.**

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name blasts_update
Breakpoint 2: where = blast`blasts_update + 12 at effects.c:46:14, address = 0x00000001000026e0
(lldb) continue
Process 76556 resuming
Process 76556 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000026e0 blast`blasts_update(blasts=0x000000016fdfe0e8, dt=0) at effects.c:46:14
   43  	
   44  	void blasts_update(Blast blasts[], float dt)
   45  	{
-> 46  	    for (int i = 0; i < BLAST_MAX; i++) {
    	             ^
   47  	        if (blasts[i].life > 0.0f) blasts[i].life -= dt;
   48  	    }
   49  	}
Target 0: (blast) stopped.
```

**14. How did you get here?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x00000001000026e0 blast`blasts_update(blasts=0x000000016fdfe0e8, dt=0) at effects.c:46:14
     frame #1: 0x0000000100003224 blast`game_combat(game=0x000000016fdfde60, dt=0) at game.c:237:5
     frame #2: 0x0000000100002f34 blast`game_update(game=0x000000016fdfde60, dt=0) at game.c:253:5
     frame #3: 0x0000000100002bac blast`game_frame(game=0x000000016fdfde60) at game.c:562:5
     frame #4: 0x0000000100002b78 blast`game_run(game=0x000000016fdfde60) at game.c:578:9
     frame #5: 0x0000000100004804 blast`main at main.c:22:5
     frame #6: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom up: `main`, `game_run`, `game_frame`, `game_update`, `game_combat`, `blasts_update`. That is the UPDATE half of the frame diagram in Part 6 of the notebook. Frame #1 is at `game.c:237`, the one line you added to `game_combat`.

**15. Take charge of time.**

```
(lldb) frame variable dt
(float) dt = 0
```

This is the first frame of the game, and the first frame always has a `dt` of 0. From now on there is a different problem. The game measures real time, and the time you spend typing at a breakpoint counts, up to the 0.05 s of `FRAME_MAX`. A blast lives for 0.55 s, so every stop would take about a tenth of it at one go, and your numbers would not match the book's.

`dt` is an ordinary variable of this function, and LLDB can change a variable. Give this frame the `dt` of a perfect 60 frames a second:

```
(lldb) expr dt = 0.0166667f
(float) $2 = 0.0166666992
(lldb) finish
```

`finish` runs to the end of `blasts_update` and stops back in `game_combat`:

```
Process 76556 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x0000000100003224 blast`game_combat(game=0x000000016fdfde60, dt=0) at game.c:238:15
   235 	    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
   236 	                  game->player.position, dt);
   237 	    blasts_update(game->blasts, dt);
-> 238 	    game_fire(game);
    	              ^
   239 	}
   240 	
   241 	/**
Target 0: (blast) stopped.
(lldb) p game->blasts[0].life
(float) 0.533333302
```

0.55 - 0.0166667 = 0.5333333. One frame of life is gone. Notice that `game_combat` still shows its own `dt=0`. You changed the copy inside `blasts_update`, and only that copy.

**16. Stop where the blast is drawn.**

```
(lldb) breakpoint set --name blast_draw
Breakpoint 3: where = blast`blast_draw + 16 at effects.c:20:22, address = 0x00000001000027d8
(lldb) continue
Process 76556 resuming
Process 76556 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x00000001000027d8 blast`blast_draw(blast=0x000000016fdfe0e8) at effects.c:20:22
   17  	 */
   18  	static void blast_draw(const Blast *blast)
   19  	{
-> 20  	    float p = 1.0f - blast->life / BLAST_LIFE;  // 0 at birth, 1 at the end
    	                     ^
   21  	    float r = 0.35f + p * 1.0f;
   22  	    // The core first: the see-through shell drawn after it blends over it.
   23  	    DrawSphere(blast->pos, r * 0.6f, Fade((Color){ 255, 230, 120, 255 }, 1.0f - p));
Target 0: (blast) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
   * frame #0: 0x00000001000027d8 blast`blast_draw(blast=0x000000016fdfe0e8) at effects.c:20:22
     frame #1: 0x00000001000027a4 blast`blasts_draw(blasts=0x000000016fdfe0e8) at effects.c:54:36
     frame #2: 0x0000000100003780 blast`game_draw_combat(game=0x000000016fdfde60) at game.c:367:5
     frame #3: 0x00000001000034bc blast`game_draw_world(game=0x000000016fdfde60, camera=Camera3D @ 0x000000016fdfdd84) at game.c:402:5
     frame #4: 0x0000000100003020 blast`game_draw(game=0x000000016fdfde60) at game.c:539:5
     frame #5: 0x0000000100002bb4 blast`game_frame(game=0x000000016fdfde60) at game.c:563:5
     frame #6: 0x0000000100002b78 blast`game_run(game=0x000000016fdfde60) at game.c:578:9
     frame #7: 0x0000000100004804 blast`main at main.c:22:5
     frame #8: 0x0000000198774f90 dyld`start + 6652
```

It is the same frame of the game, now in its DRAW half: `game_frame` is at line 563, not 562. From there down: `game_draw`, `game_draw_world`, `game_draw_combat`, `blasts_draw`, `blast_draw`. Frame #2 is at `game.c:367`, the line you added to `game_draw_combat`.

Two addresses are worth a look. `blast` in frame #0 is `0x000000016fdfe0e8`. `blasts` in frame #1 is the same `0x000000016fdfe0e8`. The address of slot 0 **is** the address of the pool. And it is the same address `blasts_update` had in step 13. There is one pool, and everybody works on it in place.

**17. Watch the progress and the radius being worked out.**

```
(lldb) frame variable
(const Blast *) blast = 0x000000016fdfe0e8
(float) p = 1.39999998
(float) r = 12.5
```

`p` and `r` are nonsense: 1.4 and 12.5. Their lines have not run yet, so they hold whatever was in that memory before. This is what an unset variable looks like. It is the same thing `blasts_init` protects the pool from.

After every `next`, `continue` and `finish`, LLDB prints where it stopped and a few lines of source. From here on those printouts are left out, and only the commands and the values are shown.

```
(lldb) next
(lldb) frame variable p
(float) p = 0.0303031206
(lldb) next
(lldb) frame variable r
(float) r = 0.380303115
(lldb) p r * 0.6f
(float) 0.228181884
(lldb) p 1.0f - p
(float) 0.969696879
```

Check them. `p` = 1 - 0.5333333 / 0.55 = 0.030303. `r` = 0.35 + 0.030303 = 0.380303 m. The inner radius is 0.228 m. The alpha is 0.9697, and 0.9697 × 255 = 247.3, which `Fade` stores as 247. These are the numbers of frame 1 in the table in Part 3 of the notebook.

**18. Jump to half way.** `continue` runs to the next stop, which is `blasts_update` on the next frame:

```
(lldb) continue
Process 76556 resuming
Process 76556 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000026e0 blast`blasts_update(blasts=0x000000016fdfe0e8, dt=0.0500000007) at effects.c:46:14
   43  	
   44  	void blasts_update(Blast blasts[], float dt)
   45  	{
-> 46  	    for (int i = 0; i < BLAST_MAX; i++) {
    	             ^
   47  	        if (blasts[i].life > 0.0f) blasts[i].life -= dt;
   48  	    }
   49  	}
Target 0: (blast) stopped.
```

Look at `dt`: **0.05 seconds**. You spent much longer than that stopped at the breakpoints, but `game_dt` holds one frame to `FRAME_MAX`. It is still three normal frames at once, so here too you take charge of it.

Do not wait 16 frames for half way. Set this frame's `dt` to 0, so nothing is taken off, and write the half-way life straight into the slot:

```
(lldb) expr dt = 0.0f
(float) $3 = 0
(lldb) expr blasts[0].life = 0.275f
(float) $4 = 0.275000006
(lldb) continue
(lldb) next
(lldb) next
(lldb) frame variable p r
(float) p = 0.5
(float) r = 0.850000023
(lldb) p r * 0.6f
(float) 0.51000005
```

The `continue` stopped in `blast_draw`, and the two `next` commands ran its first two lines. Half the life is left, so `p` is 0.5. The radius is 0.85 m, the inner radius is 0.51 m, and the alpha is 1 - 0.5 = 0.5. This is the middle row of the table you worked by hand.

**19. Jump to almost the end.**

```
(lldb) continue
(lldb) expr blasts[0].life = 0.05f
(float) $5 = 0.0500000007
(lldb) expr dt = 0.0f
(float) $6 = 0
(lldb) continue
(lldb) next
(lldb) next
(lldb) frame variable p r
(float) p = 0.909090876
(float) r = 1.2590909
```

With 0.05 s left, `p` is 0.909 and the radius is 1.259 m. The alpha is 1 - 0.909 = 0.091. These are the numbers of Figure 4: nearly full size, nearly invisible.

**20. Let it run out.** At the next `blasts_update`, leave the blast 0.01 s of life and give the frame an ordinary `dt`:

```
(lldb) continue
(lldb) expr blasts[0].life = 0.01f
(float) $7 = 0.00999999977
(lldb) expr dt = 0.0166667f
(float) $8 = 0.0166666992
(lldb) finish
(lldb) p game->blasts[0].life
(float) -0.00666669942
(lldb) p game->blasts[0].life > 0.0f
(bool) false
```

0.01 - 0.0166667 = -0.0066667. The life went straight past zero and is now **negative**. Nothing clamps it. The pool's test says `false`: the slot is free.

> **Stop and predict:** breakpoint 3 is still set on `blast_draw`. You are about to `continue`. Where will the program stop next?

**21. The blast is not drawn.**

```
(lldb) continue
Process 76556 resuming
Process 76556 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000026e0 blast`blasts_update(blasts=0x000000016fdfe0e8, dt=0.0254336242) at effects.c:46:14
   43  	
   44  	void blasts_update(Blast blasts[], float dt)
   45  	{
-> 46  	    for (int i = 0; i < BLAST_MAX; i++) {
    	             ^
   47  	        if (blasts[i].life > 0.0f) blasts[i].life -= dt;
   48  	    }
   49  	}
Target 0: (blast) stopped.
```

`breakpoint 2.1`: `blasts_update`, on the **next** frame. The program went through the whole DRAW half of the last frame without stopping at breakpoint 3. `blasts_draw` tested `life > 0.0f`, got false for all eight slots, and never called `blast_draw`. The blast is over.

**22. Reuse the slot.**

```
(lldb) expr blast_spawn(blasts, (Vector3){ 1.0f, 2.0f, 3.0f })
(lldb) p blasts[0]
(Blast) {
  pos = (x = 1, y = 2, z = 3)
  life = 0.550000012
}
(lldb) p blasts[1].life
(float) 0
```

The new blast went into slot 0, the slot the old one had just left, over the top of a `life` of -0.0067. Slot 1 is still free. This is what happens in the real game on every kill: slot 0, again and again.

**23. Stop the game and leave.**

```
(lldb) kill
Process 76556 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the game at once, and its hidden window with it.

You destroyed drones without a mouse, filled a pool and watched it refuse a ninth blast, bent time by changing `dt`, and read a fireball's size off two lines of arithmetic. An explosion is a position, a countdown, and a slot that is used again. Nothing was hidden.

---

Next: [Week 29](../WEEK029/WEEK029.md).
