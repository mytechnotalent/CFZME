# Week 12a: Every Line and Every Step in LLDB

This is the second notebook of [Week 12](WEEK012.md), *First Person: The Player, WASD and Mouse Look*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will ask the player which way is forward at three different yaws, tip the look up, push the pitch past its limit and watch the clamp pull it back, take a step, take a diagonal step and measure it, and read the finished camera field by field.

---

## The source code

The code of the week is in five files.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `player.h`

```c
#ifndef PLAYER_H
#define PLAYER_H

#include <raylib.h>

#define PLAYER_EYE 1.7f
#define PLAYER_SPEED 4.0f
#define PLAYER_TURN 2.0f
#define PLAYER_MOUSE 0.0025f
#define PLAYER_PITCH 1.3f
#define PLAYER_RADIUS 0.35f

typedef struct Player {
    Vector3 position;  // Where the player stands; the eye height is on Y.
    float yaw;         // The way the player faces left and right, in radians.
    float pitch;       // The way the player looks up and down, in radians.
} Player;

void player_init(Player *player);

Vector3 player_forward(const Player *player);

Vector3 player_right(const Player *player);

void player_turn(Player *player, float dt);

void player_walk(Player *player, float dt);

Camera3D player_camera(const Player *player);

#endif
```

### `player.c`

```c
#include "player.h"

#include <raymath.h>
#include <math.h>

static void player_step(Player *player, Vector3 dir, float dist)
{
    player->position.x += dir.x * dist;
    player->position.z += dir.z * dist;
}

void player_init(Player *player)
{
    player->position = (Vector3){ 0.0f, PLAYER_EYE, 0.0f };
    player->yaw = 0.0f;
    player->pitch = 0.0f;
}

Vector3 player_forward(const Player *player)
{
    float cp = cosf(player->pitch);
    return (Vector3){ sinf(player->yaw) * cp, sinf(player->pitch), -cosf(player->yaw) * cp };
}

Vector3 player_right(const Player *player)
{
    return (Vector3){ cosf(player->yaw), 0.0f, sinf(player->yaw) };
}

static void player_clamp(Player *player)
{
    if (player->pitch > PLAYER_PITCH) player->pitch = PLAYER_PITCH;
    if (player->pitch < -PLAYER_PITCH) player->pitch = -PLAYER_PITCH;
}

void player_turn(Player *player, float dt)
{
    player->yaw += GetMouseDelta().x * PLAYER_MOUSE;
    player->pitch -= GetMouseDelta().y * PLAYER_MOUSE;
    if (IsKeyDown(KEY_LEFT)) player->yaw -= PLAYER_TURN * dt;
    if (IsKeyDown(KEY_RIGHT)) player->yaw += PLAYER_TURN * dt;
    if (IsKeyDown(KEY_UP)) player->pitch += PLAYER_TURN * dt;
    if (IsKeyDown(KEY_DOWN)) player->pitch -= PLAYER_TURN * dt;
    player_clamp(player);
}

void player_walk(Player *player, float dt)
{
    float step = PLAYER_SPEED * dt;
    Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
    Vector3 right = player_right(player);
    if (IsKeyDown(KEY_W)) player_step(player, flat, step);
    if (IsKeyDown(KEY_S)) player_step(player, flat, -step);
    if (IsKeyDown(KEY_D)) player_step(player, right, step);
    if (IsKeyDown(KEY_A)) player_step(player, right, -step);
}

Camera3D player_camera(const Player *player)
{
    Vector3 look = player_forward(player);
    Camera3D camera = { 0 };
    camera.position = player->position;
    camera.target = Vector3Add(player->position, look);
    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
    camera.fovy = 70.0f;
    camera.projection = CAMERA_PERSPECTIVE;
    return camera;
}
```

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

#endif
```

### `game.c`

```c
#include "game.h"

#define MARK_COUNT 4

#define MARK_SIZE 2.0f

static const Vector3 MARK_SPOTS[MARK_COUNT] = {
    { 0.0f, 1.0f, -8.0f },  // red: straight ahead of the start
    { 8.0f, 1.0f, 0.0f },   // blue: to the right of the start
    { 0.0f, 1.0f, 8.0f },   // green: behind the start
    { -8.0f, 1.0f, 0.0f },  // yellow: to the left of the start
};

static const Color MARK_COLORS[MARK_COUNT] = {
    { 230, 41, 55, 255 },  // red
    { 0, 121, 241, 255 },  // blue
    { 0, 228, 48, 255 },   // green
    { 253, 249, 0, 255 },  // yellow
};

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 12: The Player");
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
}

static void game_update(Game *game, float dt)
{
    game_move(game, dt);
}

static void game_draw_mark(int i)
{
    DrawCube(MARK_SPOTS[i], MARK_SIZE, MARK_SIZE, MARK_SIZE, MARK_COLORS[i]);
    DrawCubeWires(MARK_SPOTS[i], MARK_SIZE, MARK_SIZE, MARK_SIZE, BLACK);
}

static void game_draw_marks(void)
{
    for (int i = 0; i < MARK_COUNT; i++) {
        game_draw_mark(i);
    }
}

static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    DrawGrid(40, 1.0f);
    game_draw_marks();
    EndMode3D();
}

static void game_hud_play(Game *game)
{
    Vector3 at = game->player.position;
    float yaw = game->player.yaw * RAD2DEG;
    DrawText(TextFormat("X: %.1f   Z: %.1f   Yaw: %.0f deg", at.x, at.z, yaw), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, Esc to quit", 20, 54, 18, GRAY);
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

static void game_hud(Game *game)
{
    game_crosshair();
    game_hud_play(game);
}

static void game_draw(Game *game)
{
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(camera);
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

### `player.h`

- `#ifndef PLAYER_H` / `#define PLAYER_H` / `#endif`: the header guard. A second include of this file is skipped.
- `#include <raylib.h>`: bring in `Vector3` and `Camera3D`.
- `#define PLAYER_EYE 1.7f`: the eye is 1.7 meters above the floor.
- `#define PLAYER_SPEED 4.0f`: the player walks 4 meters each second.
- `#define PLAYER_TURN 2.0f`: the arrow keys turn the player 2 radians each second.
- `#define PLAYER_MOUSE 0.0025f`: each pixel of mouse movement turns the player 0.0025 radians.
- `#define PLAYER_PITCH 1.3f`: the player can look at most 1.3 radians up or down.
- `#define PLAYER_RADIUS 0.35f`: the player is 0.35 meters wide from the center. Not used until Week 19.
- `typedef struct Player {`: start a struct type named `Player`.
- `Vector3 position;`: where the eye is, as x, y, z.
- `float yaw;`: the left and right angle, in radians.
- `float pitch;`: the up and down angle, in radians.
- `} Player;`: end the struct, and let it be called just `Player`.
- `void player_init(Player *player);`: declare the function that sets a player to the start.
- `Vector3 player_forward(const Player *player);`: declare the function that gives the direction of the look. `const`: it only reads the player.
- `Vector3 player_right(const Player *player);`: declare the function that gives the direction to the right.
- `void player_turn(Player *player, float dt);`: declare the function that changes yaw and pitch from the mouse and arrow keys.
- `void player_walk(Player *player, float dt);`: declare the function that changes the position from W, A, S and D.
- `Camera3D player_camera(const Player *player);`: declare the function that builds a camera from the player.

### `player.c`

- `#include "player.h"`: the module's own header, first.
- `#include <raymath.h>`: raylib's vector math, for `Vector3Add`.
- `#include <math.h>`: the C math library, for `sinf` and `cosf`.
- `static void player_step(Player *player, Vector3 dir, float dist)`: a private helper that moves the player `dist` meters along `dir`.
- `player->position.x += dir.x * dist;`: add the X part of the move to the player's X.
- `player->position.z += dir.z * dist;`: add the Z part of the move to the player's Z. There is no line for Y.
- `void player_init(Player *player)`: the body of the start function.
- `player->position = (Vector3){ 0.0f, PLAYER_EYE, 0.0f };`: put the eye at x = 0, y = 1.7, z = 0.
- `player->yaw = 0.0f;`: face -Z.
- `player->pitch = 0.0f;`: look level.
- `Vector3 player_forward(const Player *player)`: the body of the forward function.
- `float cp = cosf(player->pitch);`: the cosine of the pitch: how much of the arrow stays flat.
- `return (Vector3){ sinf(player->yaw) * cp, sinf(player->pitch), -cosf(player->yaw) * cp };`: build the arrow. X is sine of yaw times `cp`. Y is sine of pitch. Z is minus cosine of yaw times `cp`.
- `Vector3 player_right(const Player *player)`: the body of the right function.
- `return (Vector3){ cosf(player->yaw), 0.0f, sinf(player->yaw) };`: build the arrow. X is cosine of yaw. Y is zero. Z is sine of yaw.
- `static void player_clamp(Player *player)`: a private helper that holds the pitch in its limit.
- `if (player->pitch > PLAYER_PITCH) player->pitch = PLAYER_PITCH;`: if the pitch is above 1.3, make it 1.3.
- `if (player->pitch < -PLAYER_PITCH) player->pitch = -PLAYER_PITCH;`: if the pitch is below -1.3, make it -1.3.
- `void player_turn(Player *player, float dt)`: the body of the turning function.
- `player->yaw += GetMouseDelta().x * PLAYER_MOUSE;`: add the mouse's sideways movement, times the sensitivity, to the yaw.
- `player->pitch -= GetMouseDelta().y * PLAYER_MOUSE;`: subtract the mouse's up-and-down movement, times the sensitivity, from the pitch.
- `if (IsKeyDown(KEY_LEFT)) player->yaw -= PLAYER_TURN * dt;`: while the left arrow is held, turn left.
- `if (IsKeyDown(KEY_RIGHT)) player->yaw += PLAYER_TURN * dt;`: while the right arrow is held, turn right.
- `if (IsKeyDown(KEY_UP)) player->pitch += PLAYER_TURN * dt;`: while the up arrow is held, look up.
- `if (IsKeyDown(KEY_DOWN)) player->pitch -= PLAYER_TURN * dt;`: while the down arrow is held, look down.
- `player_clamp(player);`: hold the pitch in its limit.
- `void player_walk(Player *player, float dt)`: the body of the walking function.
- `float step = PLAYER_SPEED * dt;`: one frame's step: speed times time.
- `Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };`: the forward arrow with no pitch in it.
- `Vector3 right = player_right(player);`: the right arrow.
- `if (IsKeyDown(KEY_W)) player_step(player, flat, step);`: while W is held, one step forward.
- `if (IsKeyDown(KEY_S)) player_step(player, flat, -step);`: while S is held, one step back.
- `if (IsKeyDown(KEY_D)) player_step(player, right, step);`: while D is held, one step right.
- `if (IsKeyDown(KEY_A)) player_step(player, right, -step);`: while A is held, one step left.
- `Camera3D player_camera(const Player *player)`: the body of the camera function.
- `Vector3 look = player_forward(player);`: the direction of the look, pitch included.
- `Camera3D camera = { 0 };`: a new camera with every field zero.
- `camera.position = player->position;`: the camera is at the eye.
- `camera.target = Vector3Add(player->position, look);`: the camera looks at a point one meter along the look.
- `camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };`: up is +Y.
- `camera.fovy = 70.0f;`: the view is 70 degrees from top to bottom.
- `camera.projection = CAMERA_PERSPECTIVE;`: far things look small.
- `return camera;`: hand the camera back.

### `game.h`

- `#ifndef GAME_H` / `#define GAME_H` / `#endif`: the header guard.
- `#include <raylib.h>`: raylib's types.
- `#include "player.h"`: the `Player` type, which the struct below holds.
- `typedef struct Game {`: start the struct that holds the whole game.
- `Player player;`: the player.
- `} Game;`: end the struct.
- `void game_start(Game *game);`: declare the function that opens the window and sets the player.
- `void game_run(Game *game);`: declare the function that runs the frames.
- `void game_stop(Game *game);`: declare the function that closes the window.

### `game.c`

- `#include "game.h"`: the module's own header.
- `#define MARK_COUNT 4`: there are four landmark cubes.
- `#define MARK_SIZE 2.0f`: each cube's edges are 2 meters long.
- `static const Vector3 MARK_SPOTS[MARK_COUNT] = {`: start a private, read-only array of four cube centers.
- `{ 0.0f, 1.0f, -8.0f },`: the red cube, 8 meters along -Z.
- `{ 8.0f, 1.0f, 0.0f },`: the blue cube, 8 meters along +X.
- `{ 0.0f, 1.0f, 8.0f },`: the green cube, 8 meters along +Z.
- `{ -8.0f, 1.0f, 0.0f },`: the yellow cube, 8 meters along -X.
- `static const Color MARK_COLORS[MARK_COUNT] = {`: start a private, read-only array of four colours.
- `{ 230, 41, 55, 255 },` to `{ 253, 249, 0, 255 },`: red, blue, green and yellow, each as red, green, blue, alpha.
- `static void game_open_window(void)`: a private helper that opens the window.
- `SetConfigFlags(FLAG_MSAA_4X_HINT);`: ask for smooth edges.
- `InitWindow(1600, 900, "C From Zero - Week 12: The Player");`: open the window.
- `SetTargetFPS(60);`: ask for 60 frames a second.
- `DisableCursor();`: capture the mouse.
- `static void game_reset(Game *game)`: a private helper that puts everything back to the start.
- `player_init(&game->player);`: set the player.
- `static void game_move(Game *game, float dt)`: a private helper that moves the player for one frame.
- `player_turn(&game->player, dt);`: turn from the mouse and arrow keys.
- `player_walk(&game->player, dt);`: walk from W, A, S and D.
- `static void game_update(Game *game, float dt)`: a private helper for the update half of a frame.
- `game_move(game, dt);`: move.
- `static void game_draw_mark(int i)`: a private helper that draws landmark `i`.
- `DrawCube(MARK_SPOTS[i], MARK_SIZE, MARK_SIZE, MARK_SIZE, MARK_COLORS[i]);`: the solid cube, in its colour.
- `DrawCubeWires(MARK_SPOTS[i], MARK_SIZE, MARK_SIZE, MARK_SIZE, BLACK);`: its twelve edges, in black.
- `static void game_draw_marks(void)`: a private helper that draws all the landmarks.
- `for (int i = 0; i < MARK_COUNT; i++) {`: count `i` from 0 to 3.
- `game_draw_mark(i);`: draw landmark `i`.
- `static void game_draw_world(Camera3D camera)`: a private helper that draws the 3D scene.
- `BeginMode3D(camera);`: start drawing in 3D through this camera.
- `DrawGrid(40, 1.0f);`: a floor grid of 40 by 40 squares, 1 meter each.
- `game_draw_marks();`: the four cubes.
- `EndMode3D();`: stop drawing in 3D.
- `static void game_hud_play(Game *game)`: a private helper that draws the text.
- `Vector3 at = game->player.position;`: a copy of the position under a short name.
- `float yaw = game->player.yaw * RAD2DEG;`: the yaw in degrees, for showing.
- `DrawText(TextFormat("X: %.1f   Z: %.1f   Yaw: %.0f deg", at.x, at.z, yaw), 20, 20, 24, RAYWHITE);`: build the text from the three numbers and draw it at the top left.
- `DrawText("Mouse aim, WASD move, Esc to quit", 20, 54, 18, GRAY);`: draw the help line under it.
- `static void game_crosshair(void)`: a private helper that draws the crosshair.
- `int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;`: the middle of the screen.
- `Color c = (Color){ 240, 240, 240, 230 };`: nearly white, very slightly see-through.
- `DrawLine(cx - 13, cy, cx - 5, cy, c);`: the left arm.
- `DrawLine(cx + 5, cy, cx + 13, cy, c);`: the right arm.
- `DrawLine(cx, cy - 13, cx, cy - 5, c);`: the top arm.
- `DrawLine(cx, cy + 5, cx, cy + 13, c);`: the bottom arm.
- `DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);`: the dot in the center.
- `static void game_hud(Game *game)`: a private helper that draws the whole overlay.
- `game_crosshair();`: the crosshair.
- `game_hud_play(game);`: the text.
- `static void game_draw(Game *game)`: a private helper that draws one frame.
- `Camera3D camera = player_camera(&game->player);`: build this frame's camera from the player.
- `BeginDrawing();`: start the frame.
- `ClearBackground((Color){ 8, 10, 14, 255 });`: wipe it to a very dark blue-grey.
- `game_draw_world(camera);`: the 3D scene.
- `game_hud(game);`: the overlay, on top.
- `EndDrawing();`: show the frame.
- `static void game_frame(Game *game)`: a private helper that runs one frame.
- `game_update(game, GetFrameTime());`: update, with the seconds since the last frame.
- `game_draw(game);`: draw.
- `void game_start(Game *game)`: the body of the start function.
- `game_open_window();`: open the window.
- `game_reset(game);`: set the player.
- `void game_run(Game *game)`: the body of the run function.
- `while (!WindowShouldClose()) {`: as long as the window has not been asked to close.
- `game_frame(game);`: run one frame.
- `void game_stop(Game *game)`: the body of the stop function.
- `(void)game;`: say that the parameter is left unused on purpose.
- `CloseWindow();`: close the window.

### `main.c`

- `#include "game.h"`: the `Game` type and its three functions.
- `int main(void)`: the program starts here.
- `Game game;`: the one game.
- `game_start(&game);`: open the window and set the player.
- `game_run(&game);`: run frames until the window closes.
- `game_stop(&game);`: close the window.
- `return 0;`: tell macOS that all went well.

---

## How to open the program in LLDB

A game that grabs the mouse is awkward to debug. When it stops at a breakpoint its window freezes, still holding the pointer. So for debugging, make a **debug copy** of the week that keeps its window hidden and leaves the mouse alone. Nothing is lost: you are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the week to a folder beside it, so that `../lib` still leads to the same place:

```
cp -R WEEK012 WEEK012dbg
cd WEEK012dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 12: The Player");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The game still runs every frame; you just do not see it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c player.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o player
lldb ./player
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long starting log, and a few lines of macOS chatter, are left out. Delete the `WEEK012dbg` folder when you are done.

A hidden window gets no mouse and no keys. That does not matter. You will move the player by writing to its fields and by calling its functions yourself, which is more exact than any hand on a mouse.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = player`game_frame + 16 at game.c:176:17, address = 0x0000000100001114
(lldb) run
```

raylib prints its log, and then:

```
Process 37012 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001114 player`game_frame(game=0x000000016fdfe5e8) at game.c:176:17
   173 	 */
   174 	static void game_frame(Game *game)
   175 	{
-> 176 	    game_update(game, GetFrameTime());
    	                ^
   177 	    game_draw(game);
   178 	}
   179 	
Target 0: (player) stopped.
```

The window is open (and hidden), and `game_reset` has run. No frame has been drawn yet.

**2. Look at what `player_init` made.**

```
(lldb) frame variable game->player
(Player) game->player = {
  position = (x = 0, y = 1.70000005, z = 0)
  yaw = 0
  pitch = 0
}
(lldb) p sizeof(Player)
(unsigned long) 20
```

The box from Part 1 of the notebook: a position and two angles. The eye is 1.7 m up. (The `1.70000005` is the nearest `float` to 1.7.) The whole player is 20 bytes: five `float` values of 4 bytes each.

**3. Is the W key down?** raylib's own code was built without names for the debugger, so LLDB must be told the type that `IsKeyDown` returns, and the key by its number. The number of `KEY_W` is 87, the code of the letter W:

```
(lldb) p (bool)IsKeyDown(87)
(bool) false
```

No. Nobody is pressing anything in a hidden window.

> **Stop and predict:** the yaw is 0 and the pitch is 0. What will `player_forward` return? What will `player_right` return? Write down three numbers for each.

**4. Ask which way is forward and which way is right.** LLDB can call your functions for you:

```
(lldb) p player_forward(&game->player)
(Vector3)  (x = 0, y = 0, z = -1)
(lldb) p player_right(&game->player)
(Vector3)  (x = 1, y = 0, z = 0)
```

Forward is -Z. Right is +X. That is the first row of both tables in Part 3.

**5. Turn a quarter turn to the right.** Write a new yaw straight into the player. A quarter turn is π / 2, about 1.5707963:

```
(lldb) expr game->player.yaw = 1.5707963f
(float) $0 = 1.57079625
(lldb) p player_forward(&game->player)
(Vector3)  (x = 1, y = 0, z = -7.54979012E-8)
(lldb) p player_right(&game->player)
(Vector3)  (x = 7.54979012E-8, y = 0, z = 1)
```

Forward is now +X: the way to the blue cube. Right is now +Z. The position did not change. Only the direction did.

Look at the odd number `-7.54979012E-8`. The `E-8` means "move the point 8 places to the left": it is -0.0000000755. The table said 0. The reason is that a `float` cannot hold π / 2 exactly. LLDB even shows you what it stored: 1.57079625, not 1.5707963. The cosine of an angle that is a hair short of a quarter turn is a hair more than 0. Over 8 meters, that error is less than a thousandth of a millimeter. Nobody will ever see it.

**6. Turn to 45 degrees.** An eighth of a turn is π / 4, about 0.7853982:

```
(lldb) expr game->player.yaw = 0.7853982f
(float) $1 = 0.785398185
(lldb) p player_forward(&game->player)
(Vector3)  (x = 0.707106769, y = 0, z = -0.707106769)
(lldb) p player_right(&game->player)
(Vector3)  (x = 0.707106769, y = 0, z = 0.707106769)
```

Halfway between -Z and +X, as the table said: 0.707 on each. Forward and right differ only in the sign of Z.

> **Stop and predict:** now the player looks up by 0.5 radians. Which of the three numbers of forward will grow, and which will shrink?

**7. Look up.**

```
(lldb) expr game->player.pitch = 0.5f
(float) $2 = 0.5
(lldb) p player_forward(&game->player)
(Vector3)  (x = 0.620544553, y = 0.47942555, z = -0.620544553)
```

Y grew from 0 to 0.479: that is `sin(0.5)`. X and Z both shrank from 0.707 to 0.621: that is 0.707 × `cos(0.5)` = 0.707 × 0.878. The arrow tipped up and kept its length of 1. Check it: 0.621 × 0.621 + 0.479 × 0.479 + 0.621 × 0.621 = 0.385 + 0.230 + 0.385 = 1.000.

**8. Push the pitch past its limit and call the clamp.** `player_clamp` is `static`, but LLDB can still call it:

```
(lldb) expr game->player.pitch = 2.0f
(float) $3 = 2
(lldb) expr player_clamp(&game->player)
(lldb) p game->player.pitch
(float) 1.29999995
```

A pitch of 2.0 is past straight up (1.571). The clamp set it to `PLAYER_PITCH`: 1.3, which the `float` stores as 1.29999995. Now the other way, with a silly number:

```
(lldb) expr game->player.pitch = -9.0f
(float) $4 = -9
(lldb) expr player_clamp(&game->player)
(lldb) p game->player.pitch
(float) -1.29999995
```

However far the mouse throws the pitch, it comes back to the limit.

**9. Put the player back to facing -Z, looking level.**

```
(lldb) expr game->player.pitch = 0.0f
(float) $5 = 0
(lldb) expr game->player.yaw = 0.0f
(float) $6 = 0
```

**10. Let half a second of frames go by.** The first frame of a game has a `dt` of 0, and the time you spend typing at a breakpoint makes the next `dt` huge. To see an ordinary frame, tell breakpoint 1 to ignore its next 30 hits:

```
(lldb) breakpoint modify --ignore-count 30 1
(lldb) continue
Process 37012 resuming
Process 37012 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
```

**11. Stop inside `player_walk`.**

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name player_walk
Breakpoint 2: where = player`player_walk + 20 at player.c:71:33, address = 0x00000001000018c8
(lldb) continue
Process 37012 resuming
Process 37012 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000018c8 player`player_walk(player=0x000000016fdfe5e8, dt=0.0181992911) at player.c:71:33
   68  	
   69  	void player_walk(Player *player, float dt)
   70  	{
-> 71  	    float step = PLAYER_SPEED * dt;
    	                                ^
   72  	    Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
   73  	    Vector3 right = player_right(player);
   74  	    if (IsKeyDown(KEY_W)) player_step(player, flat, step);
Target 0: (player) stopped.
```

`dt` is 0.0182 seconds: one frame at a little under 60 a second.

**12. How did the program get here?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x00000001000018c8 player`player_walk(player=0x000000016fdfe5e8, dt=0.0181992911) at player.c:71:33
     frame #1: 0x000000010000123c player`game_move(game=0x000000016fdfe5e8, dt=0.0181992911) at game.c:66:5
     frame #2: 0x000000010000117c player`game_update(game=0x000000016fdfe5e8, dt=0.0181992911) at game.c:77:5
     frame #3: 0x0000000100001128 player`game_frame(game=0x000000016fdfe5e8) at game.c:176:5
     frame #4: 0x00000001000010f4 player`game_run(game=0x000000016fdfe5e8) at game.c:189:9
     frame #5: 0x0000000100001034 player`main at main.c:21:5
     frame #6: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom up: `main`, `game_run`, `game_frame`, `game_update`, `game_move`, `player_walk`. The same `dt` is handed down through three calls.

Look at two addresses. In `game_move` the `game` pointer is `0x000000016fdfe5e8`. In `player_walk` the `player` pointer is `0x000000016fdfe5e8` too. They are the same, because `player` is the first field of `Game`, so the player begins at the very first byte of the game.

**13. Run the first three lines.** After every `next` and `continue`, LLDB prints where it stopped and a few lines of source. From here on those printouts are left out, and only the commands and the values are shown.

```
(lldb) next
(lldb) next
(lldb) next
(lldb) frame variable
(Player *) player = 0x000000016fdfe5e8
(float) dt = 0.0181992911
(float) step = 0.0727971643
(Vector3) flat = (x = 0, y = 0, z = -1)
(Vector3) right = (x = 1, y = 0, z = 0)
```

`step` is 4.0 × 0.0181992911 = 0.0727971643: about 7 centimeters for this frame. `flat` and `right` are the two arrows for a yaw of 0. The program now stands on line 74, the first `if`. No key is down, so by itself it would skip all four.

> **Stop and predict:** if W were down, `player_step(player, flat, step)` would run. What would the player's position be after it?

**14. Press W, by hand.** Call the very line that W would run:

```
(lldb) expr player_step(player, flat, step)
(lldb) p player->position
(Vector3)  (x = 0, y = 1.70000005, z = -0.0727971643)
```

Z went from 0 to -0.0728: one step toward the red cube. X did not change, and Y is still 1.7.

**15. Press D as well, in the same frame.**

```
(lldb) expr player_step(player, right, step)
(lldb) p player->position
(Vector3)  (x = 0.0727971643, y = 1.70000005, z = -0.0727971643)
```

Now X has moved by a full step too. This is the frame that W and D together would give. The player has gone 0.0728 forward **and** 0.0728 to the right. How far is that in a straight line? By the Pythagorean theorem it is the step times the square root of 2:

```
(lldb) p step * 1.41421356f
(float) 0.102950737
```

0.103 m in one frame, where one key alone gave 0.0728 m. This is the faster diagonal from Part 6, measured. The code did exactly what it says: two keys, two steps.

**16. Set up a view for the camera.** Put the player back at the start, turn to 45 degrees and look up by 0.5 radians:

```
(lldb) expr player->position.x = 0.0f
(float) $7 = 0
(lldb) expr player->position.z = 0.0f
(float) $8 = 0
(lldb) expr player->yaw = 0.7853982f
(float) $9 = 0.785398185
(lldb) expr player->pitch = 0.5f
(float) $10 = 0.5
```

**17. Stop inside `player_camera`.**

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) breakpoint set --name player_camera
Breakpoint 3: where = player`player_camera + 20 at player.c:82:35, address = 0x0000000100001a40
(lldb) continue
Process 37012 resuming
Process 37012 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x0000000100001a40 player`player_camera(player=0x000000016fdfe5e8) at player.c:82:35
   79  	
   80  	Camera3D player_camera(const Player *player)
   81  	{
-> 82  	    Vector3 look = player_forward(player);
    	                                  ^
   83  	    Camera3D camera = { 0 };
   84  	    camera.position = player->position;
   85  	    camera.target = Vector3Add(player->position, look);
Target 0: (player) stopped.
```

The game finished its update and has started to draw. The first thing `game_draw` does is ask for the camera.

**18. Run all seven lines that build the camera, then look at it.** Seven times `next` takes you from line 82 to line 89, the `return`:

```
(lldb) next
(lldb) next
(lldb) next
(lldb) next
(lldb) next
(lldb) next
(lldb) next
(lldb) frame variable look
(Vector3) look = (x = 0.620544553, y = 0.47942555, z = -0.620544553)
(lldb) frame variable camera
(Camera3D) camera = {
  position = (x = 0, y = 1.70000005, z = 0)
  target = (x = 0.620544553, y = 2.17942572, z = -0.620544553)
  up = (x = 0, y = 1, z = 0)
  fovy = 70
  projection = 0
}
```

| Field | Value | Where it came from |
| ----- | ----- | ------------------ |
| `look` | (0.621, 0.479, -0.621) | The same arrow as in step 7: yaw 45 degrees, pitch 0.5. |
| `position` | (0, 1.7, 0) | The player's position. |
| `target` | (0.621, 2.179, -0.621) | The position plus `look`. Check Y: 1.7 + 0.479 = 2.179. |
| `up` | (0, 1, 0) | +Y. |
| `fovy` | 70 | 70 degrees. |
| `projection` | 0 | `CAMERA_PERSPECTIVE` is the name for the number 0. |

The target is higher than the eye, so the camera looks up.

**19. Check the target against the position.**

```
(lldb) p camera.target.x - camera.position.x
(float) 0.620544553
```

The target minus the position gives back the X of `look`. The target is the eye plus one unit arrow: a point 1 meter along the line of sight.

**20. See what the text on the screen will say.**

```
(lldb) breakpoint disable 3
1 breakpoints disabled.
(lldb) breakpoint set --name game_hud_play
Breakpoint 4: where = player`game_hud_play + 16 at game.c:122:18, address = 0x0000000100001500
(lldb) continue
(lldb) next
(lldb) next
(lldb) frame variable at yaw
(Vector3) at = (x = 0, y = 1.70000005, z = 0)
(float) yaw = 45
```

The player's `yaw` is 0.785398185 radians. The local `yaw` in `game_hud_play` is that times `RAD2DEG`: 45 degrees. So the next line will draw `X: 0.0   Z: 0.0   Yaw: 45 deg`.

**21. Stop the game and leave.**

```
(lldb) kill
Process 37012 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the game at once, and its hidden window with it.

You turned without a mouse and walked without a keyboard. A first-person player is five numbers. Two short formulas turn the angles into arrows, one line takes a step, and eight lines make a camera. Nothing was hidden.

---

Next: [Week 13](../WEEK013/WEEK013.md).
