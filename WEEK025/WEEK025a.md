# Week 25a: Every Line and Every Step in LLDB

This is the second notebook of [Week 25](WEEK025.md), *Hunters: Drones That Fly, Chase and Keep Their Distance*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will look at the eight drones `drones_init` made, stop inside `drone_chase` and check its arithmetic with a calculator, prove the standoff rule by placing a drone on each side of it, call `drones_touch` by hand, push a drone into a wall and into a shut door, and watch one notice it is blocked and slide.

---

## The source code

The new code of the week is in five files. `box`, `world`, `player`, `door`, `item` and `sfx` are unchanged from Week 23.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `drone.h`

```c
#ifndef DRONE_H
#define DRONE_H

#include <raylib.h>

#include "door.h"

#define DRONE_MAX 8
#define DRONE_SPEED 1.3f
#define DRONE_FLY_Y 1.4f
#define DRONE_STANDOFF 1.5f
#define DRONE_TOUCH 1.75f
#define DRONE_RADIUS 0.75f
#define DRONE_DODGE_TIME 3.0f
#define DRONE_HEAD_ON -0.97f
#define DRONE_PROBE 0.3f
#define DRONE_MOTOR_OFF 0.4375f
#define DRONE_ROTOR_Y 0.1640625f
#define DRONE_ROTOR_RATE 1440.0f
#define DRONE_SHOOT_RANGE 16.0f
#define DRONE_SHOOT_DOT 0.95f

typedef struct Drone {
    Vector3 pos;    // Where the drone hovers, in world space.
    float spin;     // The rotor angle, in degrees, for drawing.
    int alive;      // One while the drone is still flying.
    Vector3 slide;  // The way to slide while going around something.
    float dodge;    // Seconds of sliding left.
} Drone;

void drones_init(Drone drones[], int *count);

void drones_update(Drone drones[], int count, Door doors[], int door_count, Vector3 target,
                   float dt);

int drones_touch(const Drone drones[], int count, Vector3 player);

int drones_shoot(Drone drones[], int count, Vector3 from, Vector3 aim);

int drones_alive(const Drone drones[], int count);

#endif
```

### `drone.c`

```c
#include "drone.h"

#include "door.h"
#include "world.h"

#include <raymath.h>

static const Vector3 DRONE_START[] = {
    { -3.0f, DRONE_FLY_Y, -5.0f },   // room A, mirrored about its center line
    { 3.0f, DRONE_FLY_Y, -5.0f },    // room A
    { -3.0f, DRONE_FLY_Y, -12.5f },  // room B
    { 3.0f, DRONE_FLY_Y, -12.5f },   // room B
    { 9.5f, DRONE_FLY_Y, -12.5f },   // room C
    { 15.5f, DRONE_FLY_Y, -12.5f },  // room C
    { 12.5f, DRONE_FLY_Y, -3.0f },   // room D
    { 12.5f, DRONE_FLY_Y, 3.0f },    // room D
};

static int drone_clear(Vector3 pos, Vector3 way)
{
    Vector3 ahead = Vector3Add(pos, Vector3Scale(Vector3Normalize(way), DRONE_PROBE));
    Vector3 held = ahead;
    world_collide(&held, DRONE_RADIUS);
    return Vector3Distance(held, ahead) < 0.001f;
}

static Vector3 drone_heading(Drone *drone, Vector3 target, float dt)
{
    Vector3 to = { target.x - drone->pos.x, 0.0f, target.z - drone->pos.z };
    if (drone->dodge > 0.0f && !drone_clear(drone->pos, to)) {
        drone->dodge -= dt;
        return drone->slide;
    }
    return Vector3Length(to) > DRONE_STANDOFF ? Vector3Normalize(to) : (Vector3){ 0 };
}

static void drone_chase(Drone *drone, Vector3 target, float dt)
{
    Vector3 way = drone_heading(drone, target, dt);
    drone->pos.x += way.x * DRONE_SPEED * dt;
    drone->pos.z += way.z * DRONE_SPEED * dt;
    drone->pos.y = DRONE_FLY_Y + 0.0625f * sinf(drone->spin * DEG2RAD * 0.125f);
}

static void drone_notice(Drone *drone, Vector3 step, Vector3 wanted)
{
    Vector3 push = Vector3Subtract(drone->pos, wanted);
    float facing = Vector3DotProduct(Vector3Normalize(push), Vector3Normalize(step));
    if (facing > DRONE_HEAD_ON) return;
    Vector3 side = Vector3Normalize((Vector3){ -push.z, 0.0f, push.x });
    drone->slide = Vector3Scale(side, Vector3DotProduct(side, step) < 0.0f ? -1.0f : 1.0f);
    drone->dodge = DRONE_DODGE_TIME;
}

static void drone_fly(Drone *drone, Door doors[], int door_count, Vector3 target, float dt)
{
    Vector3 was = drone->pos;
    drone_chase(drone, target, dt);
    Vector3 wanted = drone->pos;
    world_collide(&drone->pos, DRONE_RADIUS);
    doors_collide(doors, door_count, &drone->pos, DRONE_RADIUS);
    drone_notice(drone, Vector3Subtract(wanted, was), wanted);
    drone->spin += DRONE_ROTOR_RATE * dt;
}

static int drone_in_cone(const Drone *drone, Vector3 from, Vector3 aim)
{
    Vector3 to = Vector3Subtract(drone->pos, from);
    float dist = Vector3Length(to);
    if (dist > DRONE_SHOOT_RANGE || dist < 0.001f) return 0;
    return Vector3DotProduct(Vector3Scale(to, 1.0f / dist), aim) > DRONE_SHOOT_DOT;
}

void drones_init(Drone drones[], int *count)
{
    *count = (int)(sizeof(DRONE_START) / sizeof(DRONE_START[0]));
    for (int i = 0; i < *count; i++) {
        drones[i].pos = DRONE_START[i];
        drones[i].spin = 0.0f;
        drones[i].alive = 1;
        drones[i].dodge = 0.0f;
    }
}

void drones_update(Drone drones[], int count, Door doors[], int door_count, Vector3 target,
                   float dt)
{
    for (int i = 0; i < count; i++) {
        if (drones[i].alive) drone_fly(&drones[i], doors, door_count, target, dt);
    }
}

int drones_touch(const Drone drones[], int count, Vector3 player)
{
    for (int i = 0; i < count; i++) {
        if (drones[i].alive && Vector3Distance(drones[i].pos, player) < DRONE_TOUCH) return i;
    }
    return -1;
}

int drones_shoot(Drone drones[], int count, Vector3 from, Vector3 aim)
{
    for (int i = 0; i < count; i++) {
        if (!drones[i].alive || !drone_in_cone(&drones[i], from, aim)) continue;
        drones[i].alive = 0;
        return i;
    }
    return -1;
}

int drones_alive(const Drone drones[], int count)
{
    int n = 0;
    for (int i = 0; i < count; i++)
        n += drones[i].alive;
    return n;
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

static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };

#define FRAME_MAX 0.05f

#define EXIT_RANGE 2.6f

#define STEP_STRIDE 1.8f

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 25: Drones");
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

static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    game_draw_items(game);
    game_draw_exit(game);
    game_draw_combat(game);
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

### `drone.h`

- **`#ifndef DRONE_H` / `#define DRONE_H` / `#endif`** The header guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in `Vector3`.
- **`#include "door.h"`** Brings in `Door`, which `drones_update` takes as a parameter.
- **`#define DRONE_MAX 8`** The most drones the game has room for.
- **`#define DRONE_SPEED 1.3f`** How fast a drone flies, in meters each second.
- **`#define DRONE_FLY_Y 1.4f`** The middle of the height a drone hovers at.
- **`#define DRONE_STANDOFF 1.5f`** How close a drone comes before it stops and holds.
- **`#define DRONE_TOUCH 1.75f`** How near a drone must be to count as touching the player.
- **`#define DRONE_RADIUS 0.75f`** The drone's size as a circle, for walls and doors.
- **`#define DRONE_DODGE_TIME 3.0f`** The longest a blocked drone slides sideways, in seconds.
- **`#define DRONE_HEAD_ON -0.97f`** A push this directly against the flight means the drone is blocked.
- **`#define DRONE_PROBE 0.3f`** How far ahead a sliding drone looks for a clear way, in meters.
- **`#define DRONE_MOTOR_OFF 0.4375f`** How far each motor is from the center, along X and along Z. A measurement of the model.
- **`#define DRONE_ROTOR_Y 0.1640625f`** How high the rotors sit above the center. A measurement of the model.
- **`#define DRONE_ROTOR_RATE 1440.0f`** How fast the rotors turn, in degrees each second.
- **`#define DRONE_SHOOT_RANGE 16.0f`** How far the shotgun reaches. For Weeks 26 and 27.
- **`#define DRONE_SHOOT_DOT 0.95f`** How tight the shotgun's cone is. For Weeks 26 and 27.
- **`typedef struct Drone {`** Begins the type that describes one drone.
- **`Vector3 pos;`** Where the drone is.
- **`float spin;`** How far its rotors have turned, in degrees.
- **`int alive;`** 1 while it is flying, 0 once destroyed.
- **`Vector3 slide;`** The way to slide while going around something.
- **`float dodge;`** Seconds of sliding left.
- **`} Drone;`** Ends the type and names it `Drone`.
- **`void drones_init(Drone drones[], int *count);`** Declares the function that places the drones.
- **`void drones_update(Drone drones[], int count, Door doors[], int door_count, Vector3 target, float dt);`** Declares the once-a-frame update.
- **`int drones_touch(const Drone drones[], int count, Vector3 player);`** Declares the touch test. `const` promises it only reads the drones.
- **`int drones_shoot(Drone drones[], int count, Vector3 from, Vector3 aim);`** Declares the shotgun test, for later weeks.
- **`int drones_alive(const Drone drones[], int count);`** Declares the count of living drones.

### `drone.c`

- **`#include "drone.h"`** The file's own header, first.
- **`#include "door.h"`** For `doors_collide`.
- **`#include "world.h"`** For `world_collide`.
- **`#include <raymath.h>`** For the vector functions, and through it `sqrtf` and `sinf`.
- **`static const Vector3 DRONE_START[] = {`** Begins a table of start points, private to this file, that can never change.
- **`{ -3.0f, DRONE_FLY_Y, -5.0f },` and `{ 3.0f, DRONE_FLY_Y, -5.0f },`** Room A's pair, mirrored across x = 0.
- **`{ -3.0f, DRONE_FLY_Y, -12.5f },` and `{ 3.0f, DRONE_FLY_Y, -12.5f },`** Room B's pair, mirrored across x = 0.
- **`{ 9.5f, DRONE_FLY_Y, -12.5f },` and `{ 15.5f, DRONE_FLY_Y, -12.5f },`** Room C's pair, mirrored across x = 12.5.
- **`{ 12.5f, DRONE_FLY_Y, -3.0f },` and `{ 12.5f, DRONE_FLY_Y, 3.0f },`** Room D's pair, mirrored across z = 0.
- **`};`** Ends the table.
- **`static int drone_clear(Vector3 pos, Vector3 way)`** Begins the test for a clear way.
- **`Vector3 ahead = Vector3Add(pos, Vector3Scale(Vector3Normalize(way), DRONE_PROBE));`** The point 0.3 m from the drone in that direction.
- **`Vector3 held = ahead;`** A copy to try the walls on.
- **`world_collide(&held, DRONE_RADIUS);`** Push the copy out of walls and crates.
- **`return Vector3Distance(held, ahead) < 0.001f;`** 1 if the copy did not move: the way is clear.
- **`static Vector3 drone_heading(Drone *drone, Vector3 target, float dt)`** Begins the function that picks which way to fly.
- **`Vector3 to = { target.x - drone->pos.x, 0.0f, target.z - drone->pos.z };`** The flat arrow from the drone to the player: target minus self, with no Y.
- **`if (drone->dodge > 0.0f && !drone_clear(drone->pos, to)) {`** Is there sliding time left, and is the way to the player still blocked?
- **`drone->dodge -= dt;`** Take this frame's time off it.
- **`return drone->slide;`** Fly sideways.
- **`return Vector3Length(to) > DRONE_STANDOFF ? Vector3Normalize(to) : (Vector3){ 0 };`** Otherwise: toward the player if more than 1.5 m away, else no way at all.
- **`static void drone_chase(Drone *drone, Vector3 target, float dt)`** Begins the function that moves one drone for one frame.
- **`Vector3 way = drone_heading(drone, target, dt);`** Which way to go.
- **`drone->pos.x += way.x * DRONE_SPEED * dt;`** Step along X: the unit arrow's X part, times speed, times time.
- **`drone->pos.z += way.z * DRONE_SPEED * dt;`** Step along Z, the same way.
- **`drone->pos.y = DRONE_FLY_Y + 0.0625f * sinf(drone->spin * DEG2RAD * 0.125f);`** Sets the height: 1.4 m plus a gentle swing of up to 0.0625 m, timed by `spin`.
- **`static void drone_notice(Drone *drone, Vector3 step, Vector3 wanted)`** Begins the function that notices a head-on block.
- **`Vector3 push = Vector3Subtract(drone->pos, wanted);`** How the collisions shoved the drone: where it is, minus where it tried to be.
- **`float facing = Vector3DotProduct(Vector3Normalize(push), Vector3Normalize(step));`** How far the shove agrees with the step: -1 is straight back.
- **`if (facing > DRONE_HEAD_ON) return;`** Not head on, or no shove: nothing to do.
- **`Vector3 side = Vector3Normalize((Vector3){ -push.z, 0.0f, push.x });`** The shove turned a quarter turn: a direction along the face.
- **`drone->slide = Vector3Scale(side, Vector3DotProduct(side, step) < 0.0f ? -1.0f : 1.0f);`** Keep the one of the two directions that leans toward the player.
- **`drone->dodge = DRONE_DODGE_TIME;`** Allow up to 3 seconds of sliding.
- **`static void drone_fly(Drone *drone, Door doors[], int door_count, Vector3 target, float dt)`** Begins one drone's whole frame.
- **`Vector3 was = drone->pos;`** Where it started.
- **`drone_chase(drone, target, dt);`** Move it, or hold, and set its bob.
- **`Vector3 wanted = drone->pos;`** Where the move took it.
- **`world_collide(&drone->pos, DRONE_RADIUS);`** Push it out of walls, crates and pedestals.
- **`doors_collide(doors, door_count, &drone->pos, DRONE_RADIUS);`** Push it out of shut doors.
- **`drone_notice(drone, Vector3Subtract(wanted, was), wanted);`** Was it shoved straight back?
- **`drone->spin += DRONE_ROTOR_RATE * dt;`** Turn its rotors.
- **`static int drone_in_cone(const Drone *drone, Vector3 from, Vector3 aim)`** Begins the shotgun's aim test. For Weeks 26 and 27.
- **`Vector3 to = Vector3Subtract(drone->pos, from);`** The arrow from the gun to the drone.
- **`float dist = Vector3Length(to);`** Its length.
- **`if (dist > DRONE_SHOOT_RANGE || dist < 0.001f) return 0;`** Too far, or right on top of the gun: not hit.
- **`return Vector3DotProduct(Vector3Scale(to, 1.0f / dist), aim) > DRONE_SHOOT_DOT;`** 1 if the drone is nearly straight along the aim, else 0.
- **`void drones_init(Drone drones[], int *count)`** Begins the function that sets the drones up.
- **`*count = (int)(sizeof(DRONE_START) / sizeof(DRONE_START[0]));`** The number of rows in the table: 8.
- **`for (int i = 0; i < *count; i++) {`** For every row.
- **`drones[i].pos = DRONE_START[i];`** Put the drone on its start point.
- **`drones[i].spin = 0.0f;`** Rotors at angle zero.
- **`drones[i].alive = 1;`** Alive.
- **`drones[i].dodge = 0.0f;`** No sliding time left.
- **`void drones_update(...)`** Begins the once-a-frame update.
- **`for (int i = 0; i < count; i++) {`** For every drone.
- **`if (drones[i].alive) drone_fly(&drones[i], doors, door_count, target, dt);`** Fly each living drone; pass over the dead.
- **`int drones_touch(const Drone drones[], int count, Vector3 player)`** Begins the touch test.
- **`for (int i = 0; i < count; i++) {`** For every drone.
- **`if (drones[i].alive && Vector3Distance(drones[i].pos, player) < DRONE_TOUCH) return i;`** If it is alive and within 1.75 m, return its index at once.
- **`return -1;`** No drone is touching.
- **`int drones_shoot(...)`** Begins the shotgun test. For Weeks 26 and 27.
- **`if (!drones[i].alive || !drone_in_cone(&drones[i], from, aim)) continue;`** Skip a drone that is dead or outside the cone.
- **`drones[i].alive = 0;`** Destroy the first one that is left.
- **`return i;`** Say which one.
- **`return -1;`** Nothing was hit.
- **`int drones_alive(const Drone drones[], int count)`** Begins the count.
- **`int n = 0;`** None counted yet.
- **`for (int i = 0; i < count; i++)`** For every drone.
- **`n += drones[i].alive;`** Add 1 for a living drone and 0 for a dead one.
- **`return n;`** The total.

### `game.h`

- **`#include <raylib.h>`** For the `Model` type.
- **`#include "door.h"`, `"drone.h"`, `"item.h"`, `"player.h"`, `"sfx.h"`** The types the struct holds. `drone.h` is the new one.
- **`Player player;`** The player.
- **`Door doors[DOOR_MAX];` and `int door_count;`** The doors and how many.
- **`Item items[ITEM_MAX];` and `int item_count;`** The pieces and how many.
- **`Drone drones[DRONE_MAX];`** New. The game's own drones.
- **`int drone_count;`** New. How many are in use.
- **`Model door_model;`, `Model item_model;`, `Model exit_model;`** The earlier models.
- **`Model drone;`** New. The drone body.
- **`Model rotor;`** New. One rotor.
- **`Sfx sfx;`** The sounds.
- **`int won;`** 1 once the game is won.
- **`float step_walked;`** Distance walked since the last footstep.
- **The three declarations** `game_start`, `game_run` and `game_stop`.

### `game.c`

- **`#include "game.h"`, `#include "world.h"`, `#include <raymath.h>`** The file's own header, the level's, and the vector functions.
- **`static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };`** Where the exit pillar stands.
- **`#define FRAME_MAX 0.05f`** New. The longest step one frame may take, in seconds.
- **`#define EXIT_RANGE 2.6f`** How near you must be to use the exit.
- **`#define STEP_STRIDE 1.8f`** How far you walk between footstep sounds.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 25: Drones");`** Opens the window.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`DisableCursor();`** Hides the pointer and keeps it in the window.
- **`if (t->id == 0) return;`** No texture in this slot: leave.
- **`GenTextureMipmaps(t);`** Makes smaller copies of the texture for distance.
- **`SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);`** Picks the sharpest filtering.
- **`for (int i = 0; i < model.materialCount; i++) {` / `for (int m = 0; m < 12; m++)`** For every material, for each of its 12 texture slots.
- **`game_crisp_tex(&model.materials[i].maps[m].texture);`** Sharpen that slot's texture.
- **`Model model = LoadModel(path);`** Reads the `.glb` file.
- **`game_crisp(model);`** Sharpens all its textures.
- **`model.materials[i].shader = world_textured_shader();`** Gives each material the level's shader.
- **`world_mute_metal(model);`** Gives each non-metal material a black metalness picture.
- **`return model;`** Hands the finished model back.
- **`game->door_model = ...; game->item_model = ...; game->exit_model = ...;`** Loads the door, gear and exit models.
- **`game->drone = game_prop_model("assets/drone.glb");`** New. Loads the drone body.
- **`game->rotor = game_prop_model("assets/rotor.glb");`** New. Loads the rotor.
- **`game->won = 0;` and `game->step_walked = 0.0f;`** Not won, and no distance walked.
- **`player_init(&game->player);`** Puts the player at the start.
- **`doors_init(game->doors, &game->door_count);`** Fills the doors.
- **`items_init(game->items, &game->item_count);`** Fills the pieces.
- **`drones_init(game->drones, &game->drone_count);`** New. Fills the drones and the count.
- **`game_reset_state(game);`** Clears the win flag and the step counter.
- **`game->step_walked += moved;`** Adds this frame's distance.
- **`if (game->step_walked < STEP_STRIDE) return;`** Not a full stride yet: leave.
- **`game->step_walked = 0.0f;` and `PlaySound(game->sfx.step);`** Start the next stride and play a footstep.
- **`Vector3 was = game->player.position;`** Remembers where the player was.
- **`player_turn(&game->player, dt);` and `player_walk(&game->player, dt);`** Aims and moves the player.
- **`world_collide(&game->player.position, PLAYER_RADIUS);`** Pushes the player out of walls.
- **`doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);`** Pushes the player out of shut doors.
- **`doors_update(game->doors, game->door_count, dt);`** Slides every door one step.
- **`game_footsteps(game, Vector3Distance(was, game->player.position));`** Counts the distance really moved.
- **`if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;`** Too far from the exit: leave.
- **`if (items_taken(...) < game->item_count) { PlaySound(game->sfx.locked); return; }`** Not every piece yet: buzz and leave.
- **`game->won = 1;` and `PlaySound(game->sfx.win);`** Win, with a fanfare.
- **`if (!IsKeyPressed(KEY_E)) return;`** E did not go down this frame: leave.
- **`if (door_toggle_near(...)) { PlaySound(game->sfx.door); return; }`** A door was toggled: play its sound and leave.
- **`game_try_exit(game);`** No door in reach: try the exit.
- **`if (items_collect(...)) { PlaySound(game->sfx.pickup); }`** Collect a piece you are standing on, with a sound.
- **`drones_update(game->drones, game->drone_count, game->doors, game->door_count, game->player.position, dt);`** New. Flies every drone one step toward the player.
- **`if (game->won) return;`** Once won, nothing moves.
- **`game_move(game, dt); game_use(game); game_pickups(game);`** The update of earlier weeks.
- **`game_combat(game, dt);`** New. The drones' turn, after the player has moved.
- **`float angle = door.along_x ? 0.0f : 90.0f;` and the `DrawModelEx` after it** Draws one door, turned to lie in its wall.
- **`for ... game_draw_door(game, game->doors[i]);`** Draws every door.
- **`DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 }, (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws one piece, turning slowly.
- **`if (!game->items[i].taken) game_draw_item(game, game->items[i]);`** Draws each piece not yet collected.
- **`int open = items_taken(...) >= game->item_count;`** Is the exit open?
- **`Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };`** Green if open, red if not.
- **`DrawModelEx(game->exit_model, EXIT_SPOT, ...);`** Draws the exit pillar in that colour.
- **`Vector3 at = { drone.pos.x + sx * DRONE_MOTOR_OFF, drone.pos.y + DRONE_ROTOR_Y, drone.pos.z + sz * DRONE_MOTOR_OFF };`** New. Where one rotor goes: 0.4375 m to the chosen side on X and on Z, and 0.1640625 m up.
- **`DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, drone.spin * sx * sz, (Vector3){ 1, 1, 1 }, WHITE);`** New. Draws the rotor there, turned about Y by `spin`, forward or backward by the sign `sx * sz`.
- **`DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);`** New. Draws the body at the drone's position, never turned.
- **`for (int i = 0; i < 4; i++)`** New. For each of the four motors.
- **`game_draw_rotor(game, drone, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);`** New. The ones bit of `i` picks the X side and the twos bit picks the Z side.
- **`if (game->drones[i].alive) game_draw_drone(game, game->drones[i]);`** New. Draws each living drone.
- **`game_draw_drones(game);`** New. The whole of `game_draw_combat` for now.
- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`world_draw(camera); game_draw_doors(game); game_draw_items(game); game_draw_exit(game);`** The level and the props of earlier weeks.
- **`game_draw_combat(game);`** New. The drones.
- **`EndMode3D();`** Ends 3D drawing.
- **`const char *text = "YOU WIN";` / `int width = MeasureText(text, 80);` / `DrawText(...)`** Draws the win message, centered.
- **`int have = items_taken(game->items, game->item_count);`** How many pieces you hold.
- **`int left = drones_alive(game->drones, game->drone_count);`** New. How many drones still fly.
- **`DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);`** Changed. The top line, now with the drone count.
- **`DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);`** The hint line.
- **`if (game->won) game_hud_win();` and `if (!game->won) game_hud_play(game);`** The win message, or the playing HUD.
- **`game_hud_end(game);`** The whole of `game_hud`.
- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame.
- **`BeginDrawing();` / `ClearBackground(...);` / `game_draw_world(game, camera);` / `game_hud(game);` / `EndDrawing();`** One drawn frame: wipe, 3D scene, text, show.
- **`float dt = GetFrameTime();`** New, in `game_dt`. The seconds since the last frame.
- **`return dt > FRAME_MAX ? FRAME_MAX : dt;`** New. The same, but never more than 0.05.
- **`game_update(game, game_dt());` and `game_draw(game);`** One frame: update with the capped step, then draw.
- **`game_open_window(); world_load(); sfx_load(&game->sfx); game_make_models(game); game_reset(game);`** Start-up, in the order that works.
- **`while (!WindowShouldClose()) { game_frame(game); }`** The game loop.
- **`UnloadModel(game->door_model);` ... `UnloadModel(game->exit_model);`** Gives the earlier models back.
- **`UnloadModel(game->drone);` and `UnloadModel(game->rotor);`** New. Gives the two drone models back.
- **`game_drop_models(game); sfx_unload(&game->sfx); world_unload(); CloseWindow();`** Shut-down: models, sounds, level, window.

### `main.c`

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
cp -R WEEK025 WEEK025dbg
cd WEEK025dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 25: Drones");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

If you want silence too, put `SetMasterVolume(0);` on the end of the `sfx_load(&game->sfx);` line in `game_start`, on the same line.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o drones
lldb ./drones
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK025dbg` folder when you are done.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = drones`game_frame + 16 at game.c:430:17, address = 0x000000010000124c
(lldb) run
```

raylib prints its loading log, and then:

```
Process 81365 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x000000010000124c drones`game_frame(game=0x000000016fdfdfa0) at game.c:430:17
   427 	 */
   428 	static void game_frame(Game *game)
   429 	{
-> 430 	    game_update(game, game_dt());
    	                ^
   431 	    game_draw(game);
   432 	}
   433 	
Target 0: (drones) stopped.
```

Everything is loaded and `game_reset` has run. No frame has been drawn yet, and no drone has moved.

**2. Look at what `drones_init` made.**

```
(lldb) frame variable game->drone_count
(int) game->drone_count = 8
(lldb) p game->drones[0]
(Drone) {
  pos = (x = -3, y = 1.39999998, z = -5)
  spin = 0
  alive = 1
  slide = (x = 1.3844286E+29, y = 1.40129846E-45, z = 0)
  dodge = 0
}
(lldb) p game->drones[7]
(Drone) {
  pos = (x = 12.5, y = 1.39999998, z = 3)
  spin = 0
  alive = 1
  slide = (x = 1.40129846E-45, y = 4.20389539E-44, z = 4.06376555E-44)
  dodge = 0
}
(lldb) p sizeof(Drone)
(unsigned long) 36
```

Eight drones, counted by `sizeof`. Drone 0 is the first row of `DRONE_START` and drone 7 is the last. Both have `spin` 0, `alive` 1 and `dodge` 0, which the loop in `drones_init` set. (The `1.39999998` is the nearest `float` to 1.4.)

Now look at `slide`: rubbish such as `1.3844286E+29`. Nothing has written it yet. This is what an **uninitialized** value looks like. It does no harm, because `slide` is read only while `dodge` is above 0. Your rubbish may differ.

One drone is 36 bytes: two `Vector3`s of 12 bytes each, and three 4-byte values.

**3. Where is the player?**

```
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
```

In the middle of room A, eye at 1.7 m. Drone 0 is 3 m to the left and 5 m ahead: sqrt(34) = 5.83 m away along the floor.

> **Stop and predict:** `DRONE_TOUCH` is 1.75. What will `drones_alive` return now? What will `drones_touch` return?

**4. Count the drones, and ask whether any is touching.** LLDB can call your functions for you:

```
(lldb) p drones_alive(game->drones, game->drone_count)
(int) 8
(lldb) p drones_touch(game->drones, game->drone_count, game->player.position)
(int) -1
```

All eight are alive. `-1`: none is within 1.75 m. The nearest is almost 6 m off.

**5. Let thirty frames go by.** Tell breakpoint 1 to ignore its next 30 hits:

```
(lldb) breakpoint modify --ignore-count 30 1
(lldb) continue
Process 81365 resuming
Process 81365 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
(lldb) p game->drones[0]
(Drone) {
  pos = (x = -2.6201334, y = 1.46170354, z = -4.36689043)
  spin = 817.839478
  alive = 1
  slide = (x = 1.3844286E+29, y = 1.40129846E-45, z = 0)
  dodge = 0
}
```

`spin` tells you exactly how much game time has passed. The rotors turn 1440 degrees a second, so 817.839478 / 1440 = 0.568 seconds. The first frame has a `dt` of 0. The second carries the loading time, and `game_dt` cut it down to `FRAME_MAX`, 0.05 s. The rest are about a sixtieth each. Check it against the speed: the drone started 5.831 m away and is now 5.092 m away. It closed 0.739 m, and 0.739 / 1.3 = 0.568 seconds. The two clocks agree.

**6. Stop inside `drone_chase`.**

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name drone_chase
Breakpoint 2: where = drones`drone_chase + 32 at drone.c:71:33, address = 0x0000000100004438
(lldb) continue
Process 81365 resuming
Process 81365 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100004438 drones`drone_chase(drone=0x000000016fdfe0fc, target=(x = 0, y = 1.70000005, z = 0), dt=0.0169070009) at drone.c:71:33
   68  	 */
   69  	static void drone_chase(Drone *drone, Vector3 target, float dt)
   70  	{
-> 71  	    Vector3 way = drone_heading(drone, target, dt);
    	                                ^
   72  	    drone->pos.x += way.x * DRONE_SPEED * dt;
   73  	    drone->pos.z += way.z * DRONE_SPEED * dt;
   74  	    drone->pos.y = DRONE_FLY_Y + 0.0625f * sinf(drone->spin * DEG2RAD * 0.125f);
Target 0: (drones) stopped.
```

`drone_chase` runs eight times a frame. The loop in `drones_update` starts at `i = 0`, so the first stop is drone 0. `target` is the player's position, and `dt` is 0.0169 seconds: one frame at a little under 60 a second.

**7. Look at the arguments, and at how you got here.**

```
(lldb) frame variable
(Drone *) drone = 0x000000016fdfe0fc
(Vector3) target = (x = 0, y = 1.70000005, z = 0)
(float) dt = 0.0169070009
(Vector3) way = (x = 1.30488913E-41, y = 1.40129846E-45, z = 0)
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x0000000100004438 drones`drone_chase(drone=0x000000016fdfe0fc, target=(x = 0, y = 1.70000005, z = 0), dt=0.0169070009) at drone.c:71:33
     frame #1: 0x000000010000401c drones`drone_fly(drone=0x000000016fdfe0fc, doors=0x000000016fdfdfb4, door_count=4, target=(x = 0, y = 1.70000005, z = 0), dt=0.0169070009) at drone.c:107:5
     frame #2: 0x0000000100003fa4 drones`drones_update(drones=0x000000016fdfe0fc, count=8, doors=0x000000016fdfdfb4, door_count=4, target=(x = 0, y = 1.70000005, z = 0), dt=0.0169070009) at drone.c:145:30
     frame #3: 0x00000001000018d8 drones`game_combat(game=0x000000016fdfdfa0, dt=0.0169070009) at game.c:202:5
     frame #4: 0x00000001000015c8 drones`game_update(game=0x000000016fdfdfa0, dt=0.0169070009) at game.c:218:5
     frame #5: 0x0000000100001260 drones`game_frame(game=0x000000016fdfdfa0) at game.c:430:5
     frame #6: 0x000000010000122c drones`game_run(game=0x000000016fdfdfa0) at game.c:446:9
     frame #7: 0x00000001000024b8 drones`main at main.c:22:5
     frame #8: 0x0000000198774f90 dyld`start + 6652
```

`way` shows rubbish, because its line has not run yet. Never trust a variable above the arrow's line.

The backtrace is the frame diagram of the notebook, read from the bottom up: `main`, `game_run`, `game_frame`, `game_update`, `game_combat`, `drones_update`, `drone_fly`, `drone_chase`. Notice that `drone` in frame 0 and `drones` in frame 2 are the same address, `0x000000016fdfe0fc`. The address of drone 0 **is** the address of the array.

**8. Ask which way.** `step` goes into the call. After every `step`, `next`, `continue` and `finish`, LLDB prints where it stopped and a few lines of source. From here on those printouts are left out, and only the commands and the values are shown.

```
(lldb) step
(lldb) next
(lldb) next
(lldb) frame variable to
(Vector3) to = (x = 2.6201334, y = 0, z = 4.36689043)
(lldb) finish
Return value: (Vector3) $0 = (x = 0.514495611, y = 0, z = 0.857492983)
```

`step` put you in `drone_heading`. The first `next` ran the subtraction and the second ran the `if`, which was false: `dodge` is 0. `to` is target minus self, with a Y of 0. `finish` ran the last line and showed the answer. The arrow is 5.092 m long, more than 1.5, so it came back normalized: 0.514496² + 0.857493² = 1.000.

**9. Take the step.**

```
(lldb) next
(lldb) frame variable way
(Vector3) way = (x = 0.514495611, y = 0, z = 0.857492983)
(lldb) next
(lldb) next
(lldb) p drone->pos
(Vector3)  (x = -2.60882521, y = 1.46170354, z = -4.34804344)
```

The first `next` stored the answer in `way`. The next two ran the two step lines. Check them with a calculator:

| Quantity | Sum | Value |
| -------- | --- | ----- |
| `DRONE_SPEED * dt` | 1.3 × 0.0169070009 | 0.021979 |
| step in X | 0.514496 × 0.021979 | 0.011308 |
| step in Z | 0.857493 × 0.021979 | 0.018847 |
| new `pos.x` | -2.620133 + 0.011308 | -2.608825 |
| new `pos.z` | -4.366890 + 0.018847 | -4.348043 |

LLDB shows `-2.60882521` and `-4.34804344`. The sums match. `pos.y` has not changed yet. Its line, the bob, is the next one to run.

**10. Go back up, and run the collisions.**

```
(lldb) finish
(lldb) next
(lldb) next
(lldb) next
(lldb) frame variable *drone
(Drone) *drone = {
  pos = (x = -2.60882521, y = 1.4610815, z = -4.34804344)
  spin = 817.839478
  alive = 1
  slide = (x = 1.3844286E+29, y = 1.40129846E-45, z = 0)
  dodge = 0
}
```

`finish` ran the rest of `drone_chase` and stopped back in `drone_fly`. The three `next` commands stored `wanted`, then ran `world_collide`, then `doors_collide`. Nothing was in the way, so `x` and `z` are as they were.

**11. Was it pushed?** Step into `drone_notice`:

```
(lldb) step
(lldb) next
(lldb) next
(lldb) frame variable push facing
(Vector3) push = (x = 0, y = 0, z = 0)
(float) facing = 0
(lldb) finish
```

No push at all, so `facing` is 0. That is above -0.97, and the next line returns. This is what happens on almost every frame for almost every drone.

**12. Prove the standoff rule: a drone that is too close.** Switch the breakpoint off, so that calling the function by hand does not stop inside it, and go up one more level, to `drones_update`, where the names `drones`, `doors` and `count` live. Then put drone 0 just 1.2 m in front of the player, and run one sixtieth of a second of chase:

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) finish
(lldb) expr drones[0].pos = (Vector3){ 0.0f, 1.4f, -1.2f }
(Vector3) $1 = (x = 0, y = 1.39999998, z = -1.20000005)
(lldb) expr drone_chase(&drones[0], target, 0.0166667f)
(lldb) p drones[0].pos
(Vector3)  (x = 0, y = 1.46029258, z = -1.20000005)
```

`x` and `z` did not change at all. 1.2 is not more than 1.5, so `drone_heading` answered with all zeros. But `y` changed, from 1.4 to 1.4603. A holding drone still bobs.

Check the bob: `spin` is by now 842.19, because `drone_fly` went on to turn the rotors. Times 0.125 is 105.27 degrees. sin(105.27°) = 0.9647. Times 0.0625 is 0.0603. Add 1.4: 1.4603.

**13. Prove it the other way: a drone that is just too far.**

```
(lldb) expr drones[0].pos = (Vector3){ 0.0f, 1.4f, -1.6f }
(Vector3) $2 = (x = 0, y = 1.39999998, z = -1.60000002)
(lldb) expr drone_chase(&drones[0], target, 0.0166667f)
(lldb) p drones[0].pos
(Vector3)  (x = 0, y = 1.46029258, z = -1.57833326)
```

1.6 is more than 1.5, so this time the drone moved: from z = -1.6 to z = -1.5783. That is 0.0217 m, which is 1.3 × 0.0166667. It moved straight toward the player along Z, and `x` stayed 0, because the arrow had no X part.

A tenth of a meter either side of the line, and the drone does two different things. That is the whole standoff rule.

**14. Is it touching now?**

```
(lldb) p drones_touch(drones, count, target)
(int) 0
```

`0`. Not "no": **index** 0. Drone 0 is 1.578 m away along the floor and about a quarter of a meter below your eye, which is less than 1.75 m in a straight line. In Week 29 this answer is what costs you health.

> **Watch out:** `drones_touch` returns an index, and index 0 is a real drone. That is why "none" has to be -1 and not 0. Code that tests the answer must ask `< 0`, never "is it zero".

**15. Kill a drone by hand.**

```
(lldb) expr drones[0].alive = 0
(int) $3 = 0
(lldb) p drones_touch(drones, count, target)
(int) -1
(lldb) p drones_alive(drones, count)
(int) 7
(lldb) expr drones[0].alive = 1
(int) $4 = 1
```

With `alive` at 0, the same drone in the same place no longer touches. And `drones_alive` counts 7. You have just done by hand what the shotgun will do in Week 27.

**16. Push a drone into a wall.** Drone 2 belongs to room B. Put it at z = -6.4, which is **inside** the wall between rooms A and B (that wall runs from z = -6.5 to z = -6.0), and run the wall collision with the drone's radius:

```
(lldb) expr drones[2].pos = (Vector3){ -3.0f, 1.4f, -6.4f }
(Vector3) $5 = (x = -3, y = 1.39999998, z = -6.4000001)
(lldb) expr world_collide(&drones[2].pos, 0.75f)
(lldb) p drones[2].pos
(Vector3)  (x = -3, y = 1.39999998, z = -7.25)
```

`world_collide` moved the drone to z = -7.25. That is the wall's far face, -6.5, less the radius, 0.75. `x` was left alone, which is why a drone can slide along a wall.

**17. Push a drone into a shut door.** Now put drone 2 in the doorway itself, at x = 0. There is no wall there, only the door:

```
(lldb) expr drones[2].pos = (Vector3){ 0.0f, 1.4f, -6.9f }
(Vector3) $6 = (x = 0, y = 1.39999998, z = -6.9000001)
(lldb) expr world_collide(&drones[2].pos, 0.75f)
(lldb) p drones[2].pos
(Vector3)  (x = 0, y = 1.39999998, z = -6.9000001)
(lldb) expr doors_collide(doors, door_count, &drones[2].pos, 0.75f)
(lldb) p drones[2].pos
(Vector3)  (x = 0, y = 1.39999998, z = -7.25)
```

`world_collide` did nothing: z is still -6.9. The walls have a gap here. Then `doors_collide` pushed the drone back to -7.25. The door is shut, so its box fills the gap. This is why `drone_fly` needs the doors as well as the world.

**18. Watch a drone notice that it is blocked.** Put drone 2 flat against the wall that holds the shut door, a meter and a half left of the middle. (The height is copied from drone 1, so that the bob does not add a jump of its own to the step.) Then stop in `drone_notice`, but only for a drone in just this spot. The `--condition` is a C test that LLDB runs at every hit:

```
(lldb) expr drones[2].pos = (Vector3){ -1.5f, drones[1].pos.y, -7.25f }
(Vector3) $7 = (x = -1.5, y = 1.46170354, z = -7.25)
(lldb) breakpoint set --name drone_notice --condition 'drone->pos.z == -7.25f && drone->pos.x < 0.0f'
Breakpoint 3: where = drones`drone_notice + 40 at drone.c:87:36, address = 0x000000010000451c
(lldb) continue
(lldb) frame variable *drone step wanted
(Drone) *drone = {
  pos = (x = -1.49554694, y = 1.4610815, z = -7.25)
  spin = 817.839478
  alive = 1
  slide = (x = 0, y = 0, z = 0)
  dodge = 0
}
(Vector3) step = (x = 0.00445306301, y = -0.000622034073, z = 0.0215234756)
(Vector3) wanted = (x = -1.49554694, y = 1.4610815, z = -7.22847652)
```

It tried to go on toward you, to z = -7.2285, into the wall. It is back at -7.25. Now work out the push and compare:

```
(lldb) next
(lldb) next
(lldb) frame variable push facing
(Vector3) push = (x = 0, y = 0, z = -0.0215234756)
(float) facing = -0.97886908
```

The push is straight back along Z. `facing` is -0.979, below -0.97: blocked. (It is not exactly -1, because the step leans a little along X toward you.) Run the rest of the function:

```
(lldb) next
(lldb) next
(lldb) next
(lldb) next
(lldb) next
(lldb) frame variable drone->slide drone->dodge
(Vector3) drone->slide = (x = 1, y = 0, z = 0)
(float) drone->dodge = 3
```

`slide` is +X: along the wall, and toward the side you are on. `dodge` is 3 seconds.

**19. Watch it slide.** Back to stopping once a frame:

```
(lldb) breakpoint disable 3
1 breakpoints disabled.
(lldb) breakpoint enable 1
1 breakpoints enabled.
(lldb) continue
(lldb) p game->drones[2]
(Drone) {
  pos = (x = -1.49554694, y = 1.4610815, z = -7.25)
  spin = 842.185546
  alive = 1
  slide = (x = 1, y = 0, z = 0)
  dodge = 3
}
(lldb) breakpoint modify --ignore-count 29 1
(lldb) continue
(lldb) p game->drones[2]
(Drone) {
  pos = (x = -0.786212742, y = 1.37822986, z = -7.25)
  spin = 1627.9093
  alive = 1
  slide = (x = 1, y = 0, z = 0)
  dodge = 2.45435786
}
```

Between the last two printouts it has gone from x = -1.496 to x = -0.786, and `z` has not changed. It is flying sideways. `dodge` has counted down from 3 to 2.454, so 0.546 s have passed, and 0.546 × 1.3 = 0.709 m: just the distance it moved.

Let another sixty frames go by:

```
(lldb) breakpoint modify --ignore-count 59 1
(lldb) continue
(lldb) p game->drones[2]
(Drone) {
  pos = (x = -0.330671608, y = 1.42663717, z = -7.25)
  spin = 3106.64502
  alive = 1
  slide = (x = 1, y = 0, z = 0)
  dodge = 3
}
```

It is at x = -0.331. The doorway lets a drone's center through from x = -0.375 to 0.375, so from there on `drone_clear` found the way toward you clear, and the sliding stopped. The door is still shut, so the drone then flew at you, ran into the door, and was noticed once more: `dodge` is 3 again. But `drone_clear` does not look at doors, so those seconds are not being used. Open the door and it would fly straight through.

**20. Stop the game and leave.**

```
(lldb) kill
Process 81365 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the game at once, and its hidden window with it.

You checked a chase with a calculator, stood a drone on each side of the standoff line, switched a drone off and on, watched a wall and a door turn a drone back, and saw one change its mind and then change it back. A hunter is a few numbers and a little arithmetic. Nothing was hidden.

---

Next: [Week 26](../WEEK026/WEEK026.md).
