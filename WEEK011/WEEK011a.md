# Week 11a: Every Line and Every Step in LLDB

This is the second notebook of [Week 11](WEEK011.md), *Into the Third Dimension: Vectors and the 3D Camera*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will read the camera struct field by field, move the camera a quarter of the way round its circle without touching a key, and walk through `game_eye` one line at a time, watching an angle become a unit vector, then a point on the floor, then the camera's position.

---

## The source code

The code of the week is in three files.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#define ORBIT_TURN 64.0f
#define ORBIT_LIFT 4.0f
#define ORBIT_ZOOM 8.0f
#define ORBIT_LOW 0.5f
#define ORBIT_HIGH 16.0f
#define ORBIT_NEAR 2.0f
#define ORBIT_FAR 32.0f

typedef struct Game {
    float angle;     // How far round the circle the camera is, in degrees.
    float height;    // How high the camera is above the floor, in meters.
    float distance;  // How far the camera is from the middle, in meters.
} Game;

void game_start(Game *game);

void game_run(Game *game);

void game_stop(Game *game);

#endif
```

### `game.c`

```c
#include "game.h"

#include <raymath.h>
#include <math.h>

static const Vector3 SCENE_CENTER = { 0.0f, 0.5f, 0.0f };

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 11: The 3D Camera");
    SetTargetFPS(60);
}

static void game_reset(Game *game)
{
    game->angle = 0.0f;
    game->height = 4.0f;
    game->distance = 12.0f;
}

static float game_axis(int minus, int plus)
{
    float push = 0.0f;
    if (IsKeyDown(minus)) push -= 1.0f;
    if (IsKeyDown(plus)) push += 1.0f;
    return push;
}

static float game_clamp(float value, float low, float high)
{
    if (value < low) return low;
    if (value > high) return high;
    return value;
}

static float game_wrap(float angle)
{
    if (angle >= 360.0f) return angle - 360.0f;
    if (angle < 0.0f) return angle + 360.0f;
    return angle;
}

static void game_update(Game *game, float dt)
{
    game->angle += game_axis(KEY_LEFT, KEY_RIGHT) * ORBIT_TURN * dt;
    game->height += game_axis(KEY_DOWN, KEY_UP) * ORBIT_LIFT * dt;
    game->distance += game_axis(KEY_Z, KEY_X) * ORBIT_ZOOM * dt;
    game->angle = game_wrap(game->angle);
    game->height = game_clamp(game->height, ORBIT_LOW, ORBIT_HIGH);
    game->distance = game_clamp(game->distance, ORBIT_NEAR, ORBIT_FAR);
}

static Vector3 game_eye(const Game *game)
{
    float turn = game->angle * DEG2RAD;
    Vector3 ring = { sinf(turn), 0.0f, cosf(turn) };
    Vector3 flat = Vector3Scale(ring, game->distance);
    return Vector3Add(flat, (Vector3){ 0.0f, game->height, 0.0f });
}

static Camera3D game_camera(const Game *game)
{
    Camera3D camera = { 0 };
    camera.position = game_eye(game);
    camera.target = SCENE_CENTER;
    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
    camera.fovy = 70.0f;
    camera.projection = CAMERA_PERSPECTIVE;
    return camera;
}

static void game_draw_axes(void)
{
    Vector3 origin = { 0.0f, 0.0f, 0.0f };
    DrawLine3D(origin, (Vector3){ 4.0f, 0.0f, 0.0f }, RED);
    DrawLine3D(origin, (Vector3){ 0.0f, 4.0f, 0.0f }, GREEN);
    DrawLine3D(origin, (Vector3){ 0.0f, 0.0f, 4.0f }, BLUE);
}

static void game_draw_cube(float x, float z, float size, Color color)
{
    Vector3 center = { x, size / 2.0f, z };
    DrawCube(center, size, size, size, color);
    DrawCubeWires(center, size, size, size, BLACK);
}

static void game_draw_sizes(void)
{
    game_draw_cube(1.5f, -2.0f, 1.0f, ORANGE);
    game_draw_cube(3.0f, -2.0f, 0.5f, PURPLE);
    game_draw_cube(4.0f, -2.0f, 0.25f, PINK);
}

static void game_draw_row(void)
{
    for (int i = 0; i < 4; i++) {
        game_draw_cube(-3.0f, 2.0f - 2.0f * (float)i, 0.5f, SKYBLUE);
    }
}

static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    DrawGrid(16, 1.0f);
    game_draw_axes();
    game_draw_sizes();
    game_draw_row();
    DrawSphere((Vector3){ 2.0f, 0.5f, 2.0f }, 0.5f, GOLD);
    EndMode3D();
}

static void game_hud_camera(Vector3 eye)
{
    Vector3 to = Vector3Subtract(SCENE_CENTER, eye);
    Vector3 look = Vector3Normalize(to);
    DrawText(TextFormat("camera (%.2f, %.2f, %.2f)", eye.x, eye.y, eye.z), 20, 68, 18, RAYWHITE);
    DrawText(TextFormat("range %.2f m", Vector3Length(to)), 20, 92, 18, RAYWHITE);
    DrawText(TextFormat("look (%.2f, %.2f, %.2f)", look.x, look.y, look.z), 20, 116, 18, RAYWHITE);
}

static void game_hud(const Game *game)
{
    DrawText("Left/Right orbit, Up/Down height, Z/X zoom", 20, 20, 18, GRAY);
    DrawText(TextFormat("angle %.0f deg  height %.2f m  distance %.2f m", game->angle,
                        game->height, game->distance),
             20, 44, 18, RAYWHITE);
    game_hud_camera(game_eye(game));
}

static void game_draw(Game *game)
{
    Camera3D camera = game_camera(game);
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

### `game.h`

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif`** The header guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in raylib for every file that includes this one.
- **`#define ORBIT_TURN 64.0f`** How fast the camera goes round, in degrees each second.
- **`#define ORBIT_LIFT 4.0f`** How fast the camera rises and sinks, in meters each second.
- **`#define ORBIT_ZOOM 8.0f`** How fast the camera moves in and out, in meters each second.
- **`#define ORBIT_LOW 0.5f`** The least the height may be.
- **`#define ORBIT_HIGH 16.0f`** The most the height may be.
- **`#define ORBIT_NEAR 2.0f`** The least the distance may be.
- **`#define ORBIT_FAR 32.0f`** The most the distance may be.
- **`typedef struct Game {`** Begins the type that holds the whole state of the program.
- **`float angle;`** How far round the circle the camera is, in degrees.
- **`float height;`** How high the camera is above the floor, in meters.
- **`float distance;`** How far the camera is from the middle, along the floor, in meters.
- **`} Game;`** Ends the type and names it `Game`.
- **`void game_start(Game *game);`** Declares the function that opens the window and sets the camera.
- **`void game_run(Game *game);`** Declares the function that holds the game loop.
- **`void game_stop(Game *game);`** Declares the function that closes the window.

### `game.c`

- **`#include "game.h"`** The file's own header, first.
- **`#include <raymath.h>`** For `Vector3Add`, `Vector3Scale`, `Vector3Subtract`, `Vector3Length` and `Vector3Normalize`.
- **`#include <math.h>`** For `sinf` and `cosf`.
- **`static const Vector3 SCENE_CENTER = { 0.0f, 0.5f, 0.0f };`** The point the camera looks at: half a meter above the origin. Private to this file, and never changed.
- **`static void game_open_window(void)`** Begins the function that opens the window.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 11: The 3D Camera");`** Opens the window.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`static void game_reset(Game *game)`** Begins the function that sets the starting camera.
- **`game->angle = 0.0f;`** Straight in front of the scene.
- **`game->height = 4.0f;`** Four meters up.
- **`game->distance = 12.0f;`** Twelve meters out.
- **`static float game_axis(int minus, int plus)`** Begins the function that turns two keys into one number.
- **`float push = 0.0f;`** No push yet.
- **`if (IsKeyDown(minus)) push -= 1.0f;`** The minus key is held: take 1 away.
- **`if (IsKeyDown(plus)) push += 1.0f;`** The plus key is held: add 1.
- **`return push;`** Hands back -1, 0 or +1.
- **`static float game_clamp(float value, float low, float high)`** Begins the function that holds a value between two limits.
- **`if (value < low) return low;`** Too small: hand back the low limit.
- **`if (value > high) return high;`** Too big: hand back the high limit.
- **`return value;`** In range: hand it back unchanged.
- **`static float game_wrap(float angle)`** Begins the function that keeps an angle from 0 up to 360.
- **`if (angle >= 360.0f) return angle - 360.0f;`** Past a full turn: take one turn off.
- **`if (angle < 0.0f) return angle + 360.0f;`** Below zero: add one turn.
- **`return angle;`** In range: hand it back unchanged.
- **`static void game_update(Game *game, float dt)`** Begins the update half of a frame.
- **`game->angle += game_axis(KEY_LEFT, KEY_RIGHT) * ORBIT_TURN * dt;`** Left and Right change the angle by push × 64 degrees a second × the frame's seconds.
- **`game->height += game_axis(KEY_DOWN, KEY_UP) * ORBIT_LIFT * dt;`** Down and Up change the height, at 4 m a second.
- **`game->distance += game_axis(KEY_Z, KEY_X) * ORBIT_ZOOM * dt;`** Z and X change the distance, at 8 m a second.
- **`game->angle = game_wrap(game->angle);`** Puts the angle back between 0 and 360.
- **`game->height = game_clamp(game->height, ORBIT_LOW, ORBIT_HIGH);`** Holds the height between 0.5 and 16.
- **`game->distance = game_clamp(game->distance, ORBIT_NEAR, ORBIT_FAR);`** Holds the distance between 2 and 32.
- **`static Vector3 game_eye(const Game *game)`** Begins the function that works out where the camera is. `const` promises it only reads the game.
- **`float turn = game->angle * DEG2RAD;`** The angle in radians.
- **`Vector3 ring = { sinf(turn), 0.0f, cosf(turn) };`** A unit vector on the floor: the point on a circle of radius 1 at that angle.
- **`Vector3 flat = Vector3Scale(ring, game->distance);`** That vector stretched to the real distance.
- **`return Vector3Add(flat, (Vector3){ 0.0f, game->height, 0.0f });`** Plus an arrow straight up as long as the height: the camera's position.
- **`static Camera3D game_camera(const Game *game)`** Begins the function that builds the camera for one frame.
- **`Camera3D camera = { 0 };`** A new camera with every field zero.
- **`camera.position = game_eye(game);`** Where the camera is.
- **`camera.target = SCENE_CENTER;`** The point it looks at.
- **`camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };`** Up is +Y.
- **`camera.fovy = 70.0f;`** It sees 70 degrees from bottom to top.
- **`camera.projection = CAMERA_PERSPECTIVE;`** Far things are drawn smaller.
- **`return camera;`** Hands the camera back.
- **`static void game_draw_axes(void)`** Begins the function that draws the three axis lines.
- **`Vector3 origin = { 0.0f, 0.0f, 0.0f };`** Where all three lines start.
- **`DrawLine3D(origin, (Vector3){ 4.0f, 0.0f, 0.0f }, RED);`** The X axis, 4 m long, in red.
- **`DrawLine3D(origin, (Vector3){ 0.0f, 4.0f, 0.0f }, GREEN);`** The Y axis, in green.
- **`DrawLine3D(origin, (Vector3){ 0.0f, 0.0f, 4.0f }, BLUE);`** The Z axis, in blue.
- **`static void game_draw_cube(float x, float z, float size, Color color)`** Begins the function that draws one cube standing on the floor.
- **`Vector3 center = { x, size / 2.0f, z };`** The cube's center, lifted by half its size.
- **`DrawCube(center, size, size, size, color);`** The solid cube.
- **`DrawCubeWires(center, size, size, size, BLACK);`** Its edges in black.
- **`static void game_draw_sizes(void)`** Begins the function that draws three cubes of three sizes.
- **`game_draw_cube(1.5f, -2.0f, 1.0f, ORANGE);`** A 1 m cube.
- **`game_draw_cube(3.0f, -2.0f, 0.5f, PURPLE);`** A 0.5 m cube.
- **`game_draw_cube(4.0f, -2.0f, 0.25f, PINK);`** A 0.25 m cube.
- **`static void game_draw_row(void)`** Begins the function that draws four cubes of one size.
- **`for (int i = 0; i < 4; i++) {`** For `i` from 0 to 3.
- **`game_draw_cube(-3.0f, 2.0f - 2.0f * (float)i, 0.5f, SKYBLUE);`** A 0.5 m cube at x = -3 and z = 2, 0, -2 or -4.
- **`static void game_draw_world(Camera3D camera)`** Begins the function that draws the 3D scene.
- **`BeginMode3D(camera);`** Starts 3D drawing through the camera.
- **`DrawGrid(16, 1.0f);`** A floor grid, 16 squares of 1 m.
- **`game_draw_axes();`** The three axis lines.
- **`game_draw_sizes();`** The three cubes of different sizes.
- **`game_draw_row();`** The four cubes of the same size.
- **`DrawSphere((Vector3){ 2.0f, 0.5f, 2.0f }, 0.5f, GOLD);`** A gold ball of radius 0.5 m, resting on the floor.
- **`EndMode3D();`** Ends 3D drawing.
- **`static void game_hud_camera(Vector3 eye)`** Begins the function that prints three facts about the camera.
- **`Vector3 to = Vector3Subtract(SCENE_CENTER, eye);`** The arrow from the camera to its target.
- **`Vector3 look = Vector3Normalize(to);`** The same direction with a length of 1.
- **`DrawText(TextFormat("camera (%.2f, %.2f, %.2f)", eye.x, eye.y, eye.z), 20, 68, 18, RAYWHITE);`** Prints the camera's position.
- **`DrawText(TextFormat("range %.2f m", Vector3Length(to)), 20, 92, 18, RAYWHITE);`** Prints the length of the arrow: how far the target is.
- **`DrawText(TextFormat("look (%.2f, %.2f, %.2f)", look.x, look.y, look.z), 20, 116, 18, RAYWHITE);`** Prints the direction the camera faces.
- **`static void game_hud(const Game *game)`** Begins the function that draws all the screen text.
- **`DrawText("Left/Right orbit, Up/Down height, Z/X zoom", 20, 20, 18, GRAY);`** The controls hint.
- **`DrawText(TextFormat("angle %.0f deg  height %.2f m  distance %.2f m", game->angle, game->height, game->distance), 20, 44, 18, RAYWHITE);`** Prints the three stored numbers.
- **`game_hud_camera(game_eye(game));`** Works out the camera's position and prints the three facts about it.
- **`static void game_draw(Game *game)`** Begins the draw half of a frame.
- **`Camera3D camera = game_camera(game);`** The camera for this frame.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near black.
- **`game_draw_world(camera);`** The 3D scene.
- **`game_hud(game);`** The text, on top.
- **`EndDrawing();`** Shows the frame.
- **`static void game_frame(Game *game)`** Begins the function that runs one frame.
- **`game_update(game, GetFrameTime());`** Updates with the seconds since the last frame.
- **`game_draw(game);`** Draws.
- **`void game_start(Game *game)`** Begins the public start function.
- **`game_open_window();`** Opens the window.
- **`game_reset(game);`** Sets the starting camera.
- **`void game_run(Game *game)`** Begins the public run function.
- **`while (!WindowShouldClose()) {`** Until the window is closed or Esc is pressed.
- **`game_frame(game);`** Run one more frame.
- **`void game_stop(Game *game)`** Begins the public stop function.
- **`(void)game;`** Says the parameter is unused on purpose, so the compiler does not warn.
- **`CloseWindow();`** Closes the window.

### `main.c`

- **`#include "game.h"`** Brings in the `Game` type and the three public functions.
- **`int main(void)`** Begins the program.
- **`Game game;`** The one variable that holds the whole game: three floats.
- **`game_start(&game);`** Opens the window and sets the camera.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Closes the window.
- **`return 0;`** Ends the program with success.

---

## How to open the program in LLDB

A game stops dead at a breakpoint, with its window frozen on the screen. So for debugging, make a **debug copy** of the week that keeps its window hidden. Nothing is lost: you are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the week to a folder beside it, so that `../lib` still leads to the same place:

```
cp -R WEEK011 WEEK011dbg
cd WEEK011dbg
```

In the copy's `game.c`, change one line of `game_open_window`:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The game still runs every frame. You just do not see it. The change is inside one line, so the line numbers stay the same as in the real file.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o camera
lldb ./camera
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK011dbg` folder when you are done.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = camera`game_frame + 16 at game.c:242:17, address = 0x0000000100001124
(lldb) run
```

raylib prints its loading log, and then:

```
Process 40006 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001124 camera`game_frame(game=0x000000016fdfe5f0) at game.c:242:17
   239 	 */
   240 	static void game_frame(Game *game)
   241 	{
-> 242 	    game_update(game, GetFrameTime());
    	                ^
   243 	    game_draw(game);
   244 	}
   245 	
Target 0: (camera) stopped.
```

The window is open (and hidden) and `game_reset` has run. No frame has been drawn yet.

**2. Look at the whole game.**

```
(lldb) frame variable *game
(Game) *game = (angle = 0, height = 4, distance = 12)
```

`game` is a pointer, so `*game` is the struct it points at. There is the entire state of the program: three numbers, exactly as `game_reset` set them.

**3. How did you get here?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x0000000100001124 camera`game_frame(game=0x000000016fdfe5f0) at game.c:242:17
     frame #1: 0x0000000100001104 camera`game_run(game=0x000000016fdfe5f0) at game.c:255:9
     frame #2: 0x0000000100001034 camera`main at main.c:21:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom up: `main` called `game_run`, which called `game_frame`. The same address, `0x000000016fdfe5f0`, is handed down each time. It is the address of the one `Game` variable in `main`.

> **Stop and predict:** the angle is 0, the height is 4 and the distance is 12. What point will `game_eye` hand back?

**4. Ask for the camera's position.** LLDB can call your functions for you:

```
(lldb) p game_eye(game)
(Vector3)  (x = 0, y = 4, z = 12)
```

sin(0) × 12 = 0 on X. The height, 4, on Y. cos(0) × 12 = 12 on Z. It is the `camera` line of the HUD.

**5. Ask for the whole camera.**

```
(lldb) p game_camera(game)
(Camera3D) {
  position = (x = 0, y = 4, z = 12)
  target = (x = 0, y = 0.5, z = 0)
  up = (x = 0, y = 1, z = 0)
  fovy = 70
  projection = 0
}
```

All five fields of the struct, as Part 4 of the notebook listed them. `position` is what `game_eye` gave. `target` is `SCENE_CENTER`. `up` is +Y. `fovy` is 70 degrees. And `projection = 0`: raylib's `CAMERA_PERSPECTIVE` is a name for the number 0, and LLDB shows the number.

**6. Try the three small helpers.** No key is held, and nobody can press one in a hidden window:

```
(lldb) p game_axis(263, 262)
(float) 0
```

263 and 262 are the numbers behind `KEY_LEFT` and `KEY_RIGHT`. Neither is down, so the push is 0. Now the wrap, with an angle that is too big and one that is too small:

```
(lldb) p game_wrap(370.0f)
(float) 10
(lldb) p game_wrap(-10.0f)
(float) 350
```

370 degrees is the same direction as 10. -10 is the same direction as 350. And the clamp, with the distance's limits and then the height's:

```
(lldb) p game_clamp(40.0f, 2.0f, 32.0f)
(float) 32
(lldb) p game_clamp(0.1f, 0.5f, 16.0f)
(float) 0.5
```

40 is past the far limit, so it comes back as 32. 0.1 is below the low limit, so it comes back as 0.5.

**7. Move the camera a quarter turn, by hand.** `expr` can change a variable in the running program:

```
(lldb) expr game->angle = 90.0f
(float) $0 = 90
(lldb) p game_eye(game)
(Vector3)  (x = 12, y = 4, z = -5.24536631E-7)
```

At 90 degrees all of the distance is on X: the camera is straight to the right of the scene. But look at z. It should be 0, and it is `-5.24536631E-7`. The `E-7` means "move the point seven places to the left": -0.000000524. That is about half a thousandth of a millimeter.

It is not zero because a quarter turn in radians is π / 2, and π has digits that never end. A `float` can only hold the nearest value it can, so `cosf` is handed an angle a hair past a true quarter turn and gives a hair less than 0. You will never see it on the screen. But remember it: with `float` math, **nearly** zero is common and **exactly** zero is rare. Never test a computed `float` with `== 0.0f`.

**8. Set an angle that is easy to check, and stop inside `game_eye`.**

```
(lldb) expr game->angle = 45.0f
(float) $1 = 45
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name game_eye
Breakpoint 2: where = camera`game_eye + 16 at game.c:105:18, address = 0x0000000100001684
(lldb) continue
Process 40006 resuming
Process 40006 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100001684 camera`game_eye(game=0x000000016fdfe5f0) at game.c:105:18
   102 	 */
   103 	static Vector3 game_eye(const Game *game)
   104 	{
-> 105 	    float turn = game->angle * DEG2RAD;
    	                 ^
   106 	    Vector3 ring = { sinf(turn), 0.0f, cosf(turn) };
   107 	    Vector3 flat = Vector3Scale(ring, game->distance);
   108 	    return Vector3Add(flat, (Vector3){ 0.0f, game->height, 0.0f });
Target 0: (camera) stopped.
```

The arrow is on line 105. That line has **not** run yet.

**9. Look at the locals before any line has run.**

```
(lldb) frame variable
(const Game *) game = 0x000000016fdfe5f0
(float) turn = -5.24536631E-7
(Vector3) ring = (x = 0, y = 12, z = 0)
(Vector3) flat = (x = 0, y = 0, z = 4)
```

`turn`, `ring` and `flat` already hold numbers, and they are nonsense. No line of this function has run. These are leftovers: whatever the last function calls happened to leave in that piece of memory. (You can even recognize them: scraps of the 12, the 4 and the tiny z from step 7.) This is what an **uninitialized** variable looks like. Each of these three is given its real value on the line that declares it, so the junk is never used.

**10. Run line 105: degrees to radians.** After every `next`, `continue` and `finish`, LLDB prints where it stopped and a few lines of source. From here on those printouts are mostly left out, and only the commands and the values are shown.

```
(lldb) next
(lldb) frame variable turn
(float) turn = 0.785398185
```

45 × `DEG2RAD` = 0.7854. It is the "45" row of the radians table in Part 3 of the notebook: an eighth of a turn.

**11. Run line 106: the unit vector on the circle.**

```
(lldb) next
(lldb) frame variable ring
(Vector3) ring = (x = 0.707106769, y = 0, z = 0.707106769)
```

`sinf` on X and `cosf` on Z, both 0.7071, and 0 on Y because the circle lies flat. Is it really a unit vector? Check with the Pythagorean theorem:

```
(lldb) p ring.x * ring.x + ring.z * ring.z
(float) 0.99999994
```

It is 1, less six parts in a hundred million. A `float` again: as close to 1 as it can get.

**12. Run line 107: stretch it to the distance.**

```
(lldb) next
(lldb) frame variable flat
(Vector3) flat = (x = 8.48528099, y = 0, z = 8.48528099)
```

Each component is 0.7071 × 12 = 8.485. The camera's spot on the floor, before the height is added. Its length should be the distance:

```
(lldb) p (float)Vector3Length(flat)
(float) 11.999999
```

Twelve meters, give or take a `float`'s last digit.

> **Watch out:** the `(float)` in front is needed. Type `p Vector3Length(flat)` without it and LLDB answers `error: 'Vector3Length' has unknown return type; cast the call to its declared return type`. LLDB does not always know what a library function hands back, so you tell it. For your own functions, such as `game_eye`, it knows.

**13. Where are you in the frame?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
   * frame #0: 0x00000001000016f0 camera`game_eye(game=0x000000016fdfe5f0) at game.c:108:38
     frame #1: 0x0000000100001460 camera`game_camera(game=0x000000016fdfe5f0) at game.c:119:23
     frame #2: 0x0000000100001274 camera`game_draw(game=0x000000016fdfe5f0) at game.c:227:23
     frame #3: 0x0000000100001140 camera`game_frame(game=0x000000016fdfe5f0) at game.c:243:5
     frame #4: 0x0000000100001104 camera`game_run(game=0x000000016fdfe5f0) at game.c:255:9
     frame #5: 0x0000000100001034 camera`main at main.c:21:5
     frame #6: 0x0000000198774f90 dyld`start + 6652
```

From the bottom up: `main`, `game_run`, `game_frame`, `game_draw`, `game_camera`, `game_eye`. `game_frame` is now on line 243, `game_draw(game);`. The update half of this frame is over and the draw half is building its camera.

**14. Run line 108 and catch the return value.** `finish` runs to the end of the function and shows what it hands back:

```
(lldb) finish
Process 40006 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (Vector3) $2 = (x = 8.48528099, y = 4, z = 8.48528099)

       frame #0: 0x0000000100001460 camera`game_camera(game=0x000000016fdfe5f0) at game.c:119:23
   116 	static Camera3D game_camera(const Game *game)
   117 	{
   118 	    Camera3D camera = { 0 };
-> 119 	    camera.position = game_eye(game);
    	                      ^
   120 	    camera.target = SCENE_CENTER;
   121 	    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
   122 	    camera.fovy = 70.0f;
Target 0: (camera) stopped.
```

`Vector3Add` put the height on Y and left X and Z alone: (8.485, 4, 8.485). You are back in `game_camera`, on the line that is about to store that point in `camera.position`.

| Line | What ran | Value after it |
| ---- | -------- | -------------- |
| 105 | 45 × `DEG2RAD` | `turn` = 0.785398185 |
| 106 | `sinf`, `cosf` | `ring` = (0.707106769, 0, 0.707106769) |
| 107 | `Vector3Scale` by 12 | `flat` = (8.48528099, 0, 8.48528099) |
| 108 | `Vector3Add` of (0, 4, 0) | (8.48528099, 4, 8.48528099) |

**15. Stop in the HUD, where the other vector tools are.**

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) breakpoint set --name game_hud_camera
Breakpoint 3: where = camera`game_hud_camera + 36 at game.c:199:18, address = 0x0000000100001aa0
(lldb) continue
Process 40006 resuming
Process 40006 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x0000000100001aa0 camera`game_hud_camera(eye=(x = 8.48528099, y = 4, z = 8.48528099)) at game.c:199:18
   196 	 */
   197 	static void game_hud_camera(Vector3 eye)
   198 	{
-> 199 	    Vector3 to = Vector3Subtract(SCENE_CENTER, eye);
    	                 ^
   200 	    Vector3 look = Vector3Normalize(to);
   201 	    DrawText(TextFormat("camera (%.2f, %.2f, %.2f)", eye.x, eye.y, eye.z), 20, 68, 18, RAYWHITE);
   202 	    DrawText(TextFormat("range %.2f m", Vector3Length(to)), 20, 92, 18, RAYWHITE);
Target 0: (camera) stopped.
```

The stop line itself shows the argument: `eye` is the same point `game_eye` handed back in step 14. That is the second call of `game_eye` in this frame, made from `game_hud`.

**16. Run the subtract and the normalize.**

```
(lldb) next
(lldb) next
(lldb) frame variable eye to look
(Vector3) eye = (x = 8.48528099, y = 4, z = 8.48528099)
(Vector3) to = (x = -8.48528099, y = -3.5, z = -8.48528099)
(Vector3) look = (x = -0.678822517, y = -0.280000031, z = -0.678822517)
```

Check `to` by hand. It is the target (0, 0.5, 0) minus the eye: 0 - 8.485 = -8.485, then 0.5 - 4 = -3.5, then 0 - 8.485 = -8.485. Every component is negative. From this corner, the middle of the scene is to the left, below, and away.

**17. Measure both arrows.**

```
(lldb) p (float)Vector3Length(to)
(float) 12.499999
(lldb) p (float)Vector3Length(look)
(float) 1
```

The range is 12.5 m, the same as it was from straight in front. Going round the circle changes where the camera is. It does not change how far the camera is from the middle. And `look` has a length of exactly 1: it is a unit vector.

**18. Normalize one component yourself.**

```
(lldb) p to.x / 12.5f
(float) -0.678822457
```

`to.x` divided by the length is `look.x`, -0.6788. The last two digits differ from step 16 (…457 against …517). `Vector3Normalize` multiplies by one over the length, and you divided by the length. With `float` values those are not quite the same sum. Both answers are right to seven digits.

**19. Catch an ordinary frame's `dt`.** The time you spend typing at a breakpoint makes the next `dt` huge. To see normal frames, let the new breakpoint skip its first 30 hits:

```
(lldb) breakpoint disable 3
1 breakpoints disabled.
(lldb) breakpoint set --name game_update --ignore-count 30
Breakpoint 4: where = camera`game_update + 20 at game.c:90:20, address = 0x0000000100001180
(lldb) continue
Process 40006 resuming
Process 40006 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 4.1
       frame #0: 0x0000000100001180 camera`game_update(game=0x000000016fdfe5f0, dt=0.0171901658) at game.c:90:20
   87  	 */
   88  	static void game_update(Game *game, float dt)
   89  	{
-> 90  	    game->angle += game_axis(KEY_LEFT, KEY_RIGHT) * ORBIT_TURN * dt;
    	                   ^
   91  	    game->height += game_axis(KEY_DOWN, KEY_UP) * ORBIT_LIFT * dt;
   92  	    game->distance += game_axis(KEY_Z, KEY_X) * ORBIT_ZOOM * dt;
   93  	    game->angle = game_wrap(game->angle);
Target 0: (camera) stopped.
```

**20. Do the first line's sum by hand.**

```
(lldb) frame variable dt
(float) dt = 0.0171901658
(lldb) p 64.0f * dt
(float) 1.10017061
(lldb) p 1.0f / dt
(float) 58.1727943
```

`dt` is 0.0172 seconds, so this frame came at a rate of about 58 a second. If Right were held, the push would be 1 and the angle would grow by 64 × `dt` = 1.1 degrees in this one frame.

**21. Let the update run with no key held.**

```
(lldb) finish
(lldb) frame variable *game
(Game) *game = (angle = 45, height = 4, distance = 12)
```

Nothing changed. Every push was 0, so every product was 0. The angle is still the 45 you set in step 8, 30 frames ago. Your `expr` really did move the camera, and it stays where you put it until a key moves it.

**22. Stop the program and leave.**

```
(lldb) kill
Process 40006 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the program at once, and its hidden window with it.

You flew a camera without a keyboard and watched it without a window. An angle became a unit vector, the unit vector became a point on the floor, and the point was lifted to the camera's eye. Three numbers, four lines of arithmetic, and one struct of five fields. Nothing was hidden.

---

Next: [Week 12](../WEEK012/WEEK012.md).
