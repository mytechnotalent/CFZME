## Week 10

### Review answers

1. A **header** (`lib/include/raylib.h`), which holds the declaration of every function and is read by the **compiler**, and an **archive** (`lib/libraylib.a`), which holds the compiled code of every function and is read by the **linker**.
2. It adds the folder `../lib/include` to the list of places where the compiler looks for headers, so that `#include <raylib.h>` can be found. Without it the **compiler** stops with `fatal error: 'raylib.h' file not found`.
3. A function was declared and called, but its code was never given to the linker. The **linker** (`ld`) says it. This week it happens if `../lib/libraylib.a` or a needed framework is left off the command.
4. A framework is a library that is part of macOS. Your code never calls `Cocoa`, but raylib's code does: it asks `Cocoa` for the window and for the keyboard events. raylib's code is copied into your program, so your program needs what raylib needs.
5. A frame is one still picture of the game. Every frame the game does **input** (what is the player doing?), then **update** (change the numbers), then **draw** (show the numbers).
6. The user clicking the window's close button, or pressing the Esc key.
7. `dt` is delta time: the seconds that went by since the last frame. At 60 frames a second it is about 0.0167 seconds, which is 16.7 milliseconds.
8. It moves the square 5 pixels per **frame**, so the speed depends on the frame rate: 150 pixels a second at 30 FPS and 600 at 120 FPS. The right way is a speed in pixels per second times `dt`: `game->x += SQUARE_SPEED * dt;`.
9. At the top-left corner. `x` grows to the right and `y` grows **downward**.
10. Because `x` is the square's **left** edge. When the left edge is at 1520, the right edge is at 1520 + 80 = 1600, which is the edge of the window. At `x` = 1600 the whole square would be outside.
11. `IsKeyDown` is true on every frame for as long as the key is held. `IsKeyPressed` is true only on the one frame when the key goes down. `IsKeyDown` moves the square, because the move must go on for the whole hold. `IsKeyPressed` swaps the color, because one tap must give one swap.
12. Because the square moves a fraction of a pixel each frame: 6.67 pixels at 60 FPS. An `int` would throw the fraction away every frame, and the speed would be wrong. The position is kept exact as a `float` and is cut to whole pixels only when it is drawn.

### Your Turn: worked solutions

**1. Easy: a faster square.** In `game.h`:

```c
#define SQUARE_SPEED 800.0f
```

The left edge of the square travels 1600 - 80 = 1520 pixels. At 800 pixels per second that takes 1520 ÷ 800 = 1.9 seconds, half of the 3.8 seconds it took before. Nothing else in the program had to change, because every move is `SQUARE_SPEED * dt`.

**2. Easy: your own color.** In `game.c`:

```c
static const Color GAME_CYAN = { 255, 225, 75, 255 };
```

Full red and nearly full green make yellow, and the little bit of blue makes it a warm yellow, like amber. The name `GAME_CYAN` is now a lie, so a careful programmer would rename it, for example to `GAME_SQUARE`, in the two places it is used. The title is the string in `game_open_window`:

```c
    InitWindow(GAME_WIDTH, GAME_HEIGHT, "Ada's First Window");
```

**3. Medium: show the delta time.** One more line in `game_hud`:

```c
static void game_hud(Game *game)
{
    DrawText("Arrows or WASD move, Space changes color, Esc quits", 20, 20, 20, GAME_GREEN);
    DrawText(TextFormat("x: %.0f  y: %.0f  frame: %d", game->x, game->y, game->frames),
             20, 50, 20, GAME_GREEN);
    DrawFPS(20, 80);
    DrawText(TextFormat("dt: %.1f ms", GetFrameTime() * 1000.0f), 20, 110, 20, GAME_GREEN);
}
```

`GetFrameTime()` is in seconds, and there are 1000 milliseconds in a second, so it is multiplied by `1000.0f`. `%.1f` shows one digit after the point. At 60 FPS the line reads about `dt: 16.7 ms`. Calling `GetFrameTime()` a second time in the same frame is safe: it returns the same value all through one frame.

**4. Medium: a reset key.**

```c
static void game_use(Game *game)
{
    if (IsKeyPressed(KEY_SPACE)) game->pink = !game->pink;
    if (IsKeyPressed(KEY_R)) game_reset(game);
}
```

The early return had to go, because there are now two keys to check, and leaving early for one would skip the other. `IsKeyPressed` is right for both: a reset should happen once per tap. With `IsKeyDown`, the reset would run on every frame of the hold. It would still look almost right, but the frame counter would be stuck at 1 until you let go. `game_reset` is written above `game_use` in the file, so the compiler has already seen it.

**5. Medium: break it three ways.**

*No `ClearBackground`.* The compiler warns, because nothing uses the background color any more:

```
game.c:16:20: warning: unused variable 'GAME_BG' [-Wunused-const-variable]
   16 | static const Color GAME_BG = { 10, 14, 20, 255 };
      |                    ^~~~~~~
```

The program still builds. On the author's Mac the window is then pure black, not the dark blue, and nothing is ever wiped. Hold the Right arrow and the square leaves a solid bar of cyan behind it, from where it started to where it is now. The second and third lines of text turn into unreadable blocks, because every frame's numbers are drawn on top of the last frame's. The first line of text stays readable, because it is the same every frame. This is what "every frame is a new picture from nothing" protects you from.

*`IsKeyDown` in `game_use`.* While Space is held, the flag flips on **every** frame: sixty times a second. The square flickers between cyan and pink, and which color it has when you let go is luck.

*`SetTargetFPS(30)`.* The square crosses the window in the same 3.8 seconds. Each frame's `dt` is now about 0.0333, so each step is 400 × 0.0333 = 13.3 pixels: half as many steps, each twice as long. The motion looks less smooth, and the third line of text reads about `30 FPS`, but the speed is the same. That is the whole point of `dt`.

**6. Hard: fix the slant.** A new helper works out the step, and `game_move` asks for each direction once:

```c
/**
 * @brief Work out how far the square may move this frame.
 * @param ax The left and right direction: minus one, zero or plus one.
 * @param ay The up and down direction: minus one, zero or plus one.
 * @param dt The seconds since the last frame.
 * @return The step in pixels, made shorter when moving on a slant.
 */
static float game_step(float ax, float ay, float dt)
{
    float step = SQUARE_SPEED * dt;
    if (ax != 0.0f && ay != 0.0f) step *= 0.7071f;
    return step;
}

/**
 * @brief Move the square with the arrow keys or WASD, then hold it in the window.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_move(Game *game, float dt)
{
    float ax = game_axis(KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D);
    float ay = game_axis(KEY_UP, KEY_W, KEY_DOWN, KEY_S);
    float step = game_step(ax, ay, dt);
    game->x = game_clamp(game->x + ax * step, 0.0f, GAME_WIDTH - SQUARE_SIZE);
    game->y = game_clamp(game->y + ay * step, 0.0f, GAME_HEIGHT - SQUARE_SIZE);
}
```

`game_step` must be written above `game_move`. When both directions are in use, each one's step is 6.67 × 0.7071 = 4.71 pixels. The slanted distance is then the square root of (4.71 × 4.71 + 4.71 × 4.71) = 6.67 pixels: the same as along a straight line. `game_move` is five lines and `game_step` is three, so the eight-line rule holds.

**7. Game: a square that moves by itself.** In `game.h`, two new fields:

```c
typedef struct Game {
    float x;     // The square's left edge, in pixels from the window's left.
    float y;     // The square's top edge, in pixels from the window's top.
    float vx;    // How fast the square moves across, in pixels per second.
    float vy;    // How fast the square moves down, in pixels per second.
    int pink;    // One while the square is pink, zero while it is cyan.
    int frames;  // How many frames have been run so far.
} Game;
```

In `game.c`, two new lines in `game_reset`:

```c
    game->vx = 300.0f;
    game->vy = 200.0f;
```

a new function above `game_use`:

```c
/**
 * @brief Move the square by its own speed and turn it round at the edges.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_bounce(Game *game, float dt)
{
    game->x += game->vx * dt;
    game->y += game->vy * dt;
    if (game->x < 0.0f || game->x > GAME_WIDTH - SQUARE_SIZE) game->vx = -game->vx;
    if (game->y < 0.0f || game->y > GAME_HEIGHT - SQUARE_SIZE) game->vy = -game->vy;
    game->x = game_clamp(game->x, 0.0f, GAME_WIDTH - SQUARE_SIZE);
    game->y = game_clamp(game->y, 0.0f, GAME_HEIGHT - SQUARE_SIZE);
}
```

and one new call in `game_update`:

```c
static void game_update(Game *game, float dt)
{
    game_move(game, dt);
    game_bounce(game, dt);
    game_use(game);
    game->frames++;
}
```

The square starts moving right and down. When it passes an edge, its speed on that axis changes sign, so it heads back the other way, and the clamp puts it exactly on the edge so that it cannot get stuck outside. The speed is multiplied by `dt`, because it is a change over time. The sign flip is not, because it happens once. The arrow keys still work: they push the square while it drifts. `game_reset` is now six lines and `game_bounce` is six, both inside the rule.
