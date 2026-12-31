# Week 10a: Every Line and Every Step in LLDB

This is the second notebook of [Week 10](WEEK010.md), *A Window and the Game Loop: Meet raylib*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will see the garbage in a struct before it is filled, catch the first frame with a delta time of zero, press the Right arrow without a keyboard, throw the square out of the window and watch the clamp bring it back, and read a color as four bytes.

---

## The source code

The program is three C files: `game.h`, `game.c` and `main.c`.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#define GAME_WIDTH 1600
#define GAME_HEIGHT 900
#define SQUARE_SIZE 80
#define SQUARE_SPEED 400.0f

typedef struct Game {
    float x;     // The square's left edge, in pixels from the window's left.
    float y;     // The square's top edge, in pixels from the window's top.
    int pink;    // One while the square is pink, zero while it is cyan.
    int frames;  // How many frames have been run so far.
} Game;

void game_start(Game *game);

void game_run(Game *game);

void game_stop(Game *game);

#endif
```

### `game.c`

```c
#include "game.h"

#include <stdio.h>

static const Color GAME_BG = { 10, 14, 20, 255 };

static const Color GAME_CYAN = { 25, 227, 255, 255 };

static const Color GAME_PINK = { 255, 46, 139, 255 };

static const Color GAME_GREEN = { 47, 255, 138, 255 };

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(GAME_WIDTH, GAME_HEIGHT, "C From Zero - Week 10: A Window");
    SetTargetFPS(60);
}

static void game_reset(Game *game)
{
    game->x = (GAME_WIDTH - SQUARE_SIZE) / 2.0f;
    game->y = (GAME_HEIGHT - SQUARE_SIZE) / 2.0f;
    game->pink = 0;
    game->frames = 0;
}

static float game_axis(int back_a, int back_b, int on_a, int on_b)
{
    float axis = 0.0f;
    if (IsKeyDown(back_a) || IsKeyDown(back_b)) axis -= 1.0f;
    if (IsKeyDown(on_a) || IsKeyDown(on_b)) axis += 1.0f;
    return axis;
}

static float game_clamp(float value, float low, float high)
{
    if (value < low) return low;
    if (value > high) return high;
    return value;
}

static void game_move(Game *game, float dt)
{
    float step = SQUARE_SPEED * dt;
    game->x += game_axis(KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D) * step;
    game->y += game_axis(KEY_UP, KEY_W, KEY_DOWN, KEY_S) * step;
    game->x = game_clamp(game->x, 0.0f, GAME_WIDTH - SQUARE_SIZE);
    game->y = game_clamp(game->y, 0.0f, GAME_HEIGHT - SQUARE_SIZE);
}

static void game_use(Game *game)
{
    if (!IsKeyPressed(KEY_SPACE)) return;
    game->pink = !game->pink;
}

static void game_update(Game *game, float dt)
{
    game_move(game, dt);
    game_use(game);
    game->frames++;
}

static void game_draw_square(Game *game)
{
    Color color = GAME_CYAN;
    if (game->pink) color = GAME_PINK;
    DrawRectangle((int)game->x, (int)game->y, SQUARE_SIZE, SQUARE_SIZE, color);
}

static void game_hud(Game *game)
{
    DrawText("Arrows or WASD move, Space changes color, Esc quits", 20, 20, 20, GAME_GREEN);
    DrawText(TextFormat("x: %.0f  y: %.0f  frame: %d", game->x, game->y, game->frames),
             20, 50, 20, GAME_GREEN);
    DrawFPS(20, 80);
}

static void game_draw(Game *game)
{
    BeginDrawing();
    ClearBackground(GAME_BG);
    game_draw_square(game);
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
    CloseWindow();
    printf("Frames run: %d\n", game->frames);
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

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif`** The include guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in every raylib declaration, the `Color` struct and the key names.
- **`#define GAME_WIDTH 1600`** The width of the window in pixels.
- **`#define GAME_HEIGHT 900`** The height of the window in pixels.
- **`#define SQUARE_SIZE 80`** The length of each side of the square in pixels.
- **`#define SQUARE_SPEED 400.0f`** The speed of the square in pixels per second, as a `float`.
- **`typedef struct Game {`** Begins the type that holds the whole game.
- **`float x;`** The square's left edge, in pixels from the left of the window.
- **`float y;`** The square's top edge, in pixels from the top of the window.
- **`int pink;`** A flag: 1 while the square is pink, 0 while it is cyan.
- **`int frames;`** How many frames have been run.
- **`} Game;`** Ends the type and names it `Game`.
- **`void game_start(Game *game);`** Declares the function that opens the window and sets the starting values.
- **`void game_run(Game *game);`** Declares the function that holds the game loop.
- **`void game_stop(Game *game);`** Declares the function that closes the window.

### `game.c`

- **`#include "game.h"`** The file's own header, first.
- **`#include <stdio.h>`** For the one `printf` in `game_stop`.
- **`static const Color GAME_BG = { 10, 14, 20, 255 };`** A private constant color: the dark background.
- **`static const Color GAME_CYAN = { 25, 227, 255, 255 };`** The square's first color.
- **`static const Color GAME_PINK = { 255, 46, 139, 255 };`** The square's second color.
- **`static const Color GAME_GREEN = { 47, 255, 138, 255 };`** The color of the text.
- **`static void game_open_window(void)`** Begins the private function that opens the window.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window exists.
- **`InitWindow(GAME_WIDTH, GAME_HEIGHT, "C From Zero - Week 10: A Window");`** Opens a 1600 by 900 window with that title.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`static void game_reset(Game *game)`** Begins the function that sets the starting values.
- **`game->x = (GAME_WIDTH - SQUARE_SIZE) / 2.0f;`** Puts the square's left edge at 760, which centers it across.
- **`game->y = (GAME_HEIGHT - SQUARE_SIZE) / 2.0f;`** Puts its top edge at 410, which centers it down.
- **`game->pink = 0;`** Starts cyan.
- **`game->frames = 0;`** Starts the frame counter at zero.
- **`static float game_axis(int back_a, int back_b, int on_a, int on_b)`** Begins the function that turns four keys into one direction.
- **`float axis = 0.0f;`** Starts with no direction.
- **`if (IsKeyDown(back_a) || IsKeyDown(back_b)) axis -= 1.0f;`** If either negative key is held, take 1 away.
- **`if (IsKeyDown(on_a) || IsKeyDown(on_b)) axis += 1.0f;`** If either positive key is held, add 1.
- **`return axis;`** Hands back -1, 0 or +1.
- **`static float game_clamp(float value, float low, float high)`** Begins the function that holds a value between two limits.
- **`if (value < low) return low;`** Too small: hand back the low limit.
- **`if (value > high) return high;`** Too big: hand back the high limit.
- **`return value;`** In range: hand it back unchanged.
- **`static void game_move(Game *game, float dt)`** Begins the function that moves the square.
- **`float step = SQUARE_SPEED * dt;`** How far the square may move this frame: speed times time.
- **`game->x += game_axis(KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D) * step;`** Moves left or right by one step, or not at all.
- **`game->y += game_axis(KEY_UP, KEY_W, KEY_DOWN, KEY_S) * step;`** Moves up or down by one step, or not at all.
- **`game->x = game_clamp(game->x, 0.0f, GAME_WIDTH - SQUARE_SIZE);`** Holds `x` between 0 and 1520.
- **`game->y = game_clamp(game->y, 0.0f, GAME_HEIGHT - SQUARE_SIZE);`** Holds `y` between 0 and 820.
- **`static void game_use(Game *game)`** Begins the function that handles the Space bar.
- **`if (!IsKeyPressed(KEY_SPACE)) return;`** Space did not go down on this frame: leave.
- **`game->pink = !game->pink;`** Flips the flag: 0 becomes 1, and 1 becomes 0.
- **`static void game_update(Game *game, float dt)`** Begins the update half of a frame.
- **`game_move(game, dt);`** Moves the square.
- **`game_use(game);`** Checks for the color swap.
- **`game->frames++;`** Counts the frame.
- **`static void game_draw_square(Game *game)`** Begins the function that draws the square.
- **`Color color = GAME_CYAN;`** Supposes cyan.
- **`if (game->pink) color = GAME_PINK;`** If the flag is set, chooses pink.
- **`DrawRectangle((int)game->x, (int)game->y, SQUARE_SIZE, SQUARE_SIZE, color);`** Draws an 80 by 80 rectangle with its top-left corner at (`x`, `y`), cut to whole pixels.
- **`static void game_hud(Game *game)`** Begins the function that draws the text.
- **`DrawText("Arrows or WASD move, Space changes color, Esc quits", 20, 20, 20, GAME_GREEN);`** Draws the controls at (20, 20), 20 pixels tall, in green.
- **`DrawText(TextFormat("x: %.0f  y: %.0f  frame: %d", game->x, game->y, game->frames), 20, 50, 20, GAME_GREEN);`** Builds a line from three values and draws it at (20, 50).
- **`DrawFPS(20, 80);`** Draws the measured frame rate at (20, 80).
- **`static void game_draw(Game *game)`** Begins the draw half of a frame.
- **`BeginDrawing();`** Starts a frame.
- **`ClearBackground(GAME_BG);`** Wipes the window to the background color.
- **`game_draw_square(game);`** Draws the square.
- **`game_hud(game);`** Draws the text on top.
- **`EndDrawing();`** Shows the frame, and waits if it was quick.
- **`static void game_frame(Game *game)`** Begins the function that runs one frame.
- **`game_update(game, GetFrameTime());`** Updates, with the seconds since the last frame as `dt`.
- **`game_draw(game);`** Draws.
- **`void game_start(Game *game)`** Begins the public function that starts the game.
- **`game_open_window();`** Opens the window.
- **`game_reset(game);`** Sets the starting values.
- **`void game_run(Game *game)`** Begins the public function that holds the loop.
- **`while (!WindowShouldClose()) {`** While the user has not asked to close the window.
- **`game_frame(game);`** Run one more frame.
- **`void game_stop(Game *game)`** Begins the public function that ends the game.
- **`CloseWindow();`** Closes the window.
- **`printf("Frames run: %d\n", game->frames);`** Prints the frame count in the Terminal.

### `main.c`

- **`#include "game.h"`** Brings in the `Game` type and the three public functions.
- **`int main(void)`** Where the program starts.
- **`Game game;`** The one variable that holds the whole game. It has no values yet.
- **`game_start(&game);`** Opens the window and fills in the values, by address.
- **`game_run(&game);`** Runs frames until the window is closed.
- **`game_stop(&game);`** Closes the window and prints the count.
- **`return 0;`** Ends the program with success.

---

## How to open the program in LLDB

Until now you ran LLDB on programs that print in the Terminal. A program with a window is a little different. When it stops at a breakpoint, its window freezes on the screen, and it gets in your way. So for debugging you make a **debug copy** of the week whose window stays hidden. You lose nothing: you are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the week to a folder beside it, so that `../lib` still leads to the same place:

```
cp -R WEEK010 WEEK010dbg
cd WEEK010dbg
```

In the copy's `game.c`, change one line of `game_open_window`. Do not add or remove a line, so that LLDB's line numbers still match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The program still runs every frame. You just do not see it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o window
lldb ./window
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's `INFO:` lines, and a few lines of chatter from macOS, are left out. Your addresses, your process number and your times will differ. Delete the `WEEK010dbg` folder when you are done.

---

## Every step

**1. Stop on the first line of `main`.**

> **Watch out:** in earlier weeks you typed `breakpoint set --name main`. Try that here and LLDB answers `Breakpoint 1: 30 locations.` Your program is now linked with the Mac's frameworks, and they hold many things named `main` of their own. So this week, name the file and the line.

```
(lldb) breakpoint set --file main.c --line 20
Breakpoint 1: where = window`main + 32 at main.c:20:5, address = 0x0000000100001028
(lldb) run
Process 39628 launched: '.../CFZME/WEEK010dbg/window' (arm64)
Process 39628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001028 window`main at main.c:20:5
   17  	int main(void)
   18  	{
   19  	    Game game;
-> 20  	    game_start(&game);
    	    ^
   21  	    game_run(&game);
   22  	    game_stop(&game);
   23  	    return 0;
Target 0: (window) stopped.
```

`main` has made its `Game` variable and is about to call `game_start`.

**2. Look at the game before it is started.**

```
(lldb) frame variable game
(Game) game = (x = 1.40129846E-45, y = 1.35892657E-35, pink = 2, frames = 93356248)
(lldb) p sizeof(game)
(unsigned long) 16
```

Garbage. `x` is a number so small that it has 44 zeros after the point, `pink` is 2, and the frame counter says 93 million. Nobody put those values there. `Game game;` only sets aside 16 bytes, and you are reading whatever was in that memory before. Your garbage will be different. This is why `game_reset` exists.

The size is 16 because the struct is two `float` values and two `int` values, at 4 bytes each.

**3. Stop in `game_reset`, and see how you got there.**

```
(lldb) breakpoint set --name game_reset
Breakpoint 2: where = window`game_reset + 8 at game.c:45:5, address = 0x00000001000010b0
(lldb) continue
Process 39628 resuming
Process 39628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000010b0 window`game_reset(game=0x000000016fdfe5fc) at game.c:45:5
   42  	 */
   43  	static void game_reset(Game *game)
   44  	{
-> 45  	    game->x = (GAME_WIDTH - SQUARE_SIZE) / 2.0f;
    	    ^
   46  	    game->y = (GAME_HEIGHT - SQUARE_SIZE) / 2.0f;
   47  	    game->pink = 0;
   48  	    game->frames = 0;
Target 0: (window) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x00000001000010b0 window`game_reset(game=0x000000016fdfe5fc) at game.c:45:5
     frame #1: 0x0000000100001068 window`game_start(game=0x000000016fdfe5fc) at game.c:173:5
     frame #2: 0x000000010000102c window`main at main.c:20:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

Read the backtrace from the bottom up: `main` called `game_start`, and `game_start` called `game_reset`. There is no frame for `game_open_window`, because it has already finished and returned. By now the hidden window exists.

**4. Run the four lines of `game_reset`.** After every `next`, `step`, `continue` and `finish`, LLDB prints where it stopped and a few lines of source. From here on, most of those printouts are left out, and only the commands and the values are shown.

```
(lldb) next
(lldb) next
(lldb) next
(lldb) next
(lldb) frame variable *game
(Game) *game = (x = 760, y = 410, pink = 0, frames = 0)
```

The garbage is gone. `x` is (1600 - 80) ÷ 2 = 760 and `y` is (900 - 80) ÷ 2 = 410: the square is centered.

**5. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 3: where = window`game_frame + 16 at game.c:166:17, address = 0x0000000100001130
(lldb) continue
Process 39628 resuming
Process 39628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x0000000100001130 window`game_frame(game=0x000000016fdfe5fc) at game.c:166:17
   163 	 */
   164 	static void game_frame(Game *game)
   165 	{
-> 166 	    game_update(game, GetFrameTime());
    	                ^
   167 	    game_draw(game);
   168 	}
   169 	
Target 0: (window) stopped.
(lldb) frame variable game->frames
(int) game->frames = 0
```

This is the body of the game loop. No frame has run yet, so the counter is 0.

> **Stop and predict:** `game_frame` is about to call `GetFrameTime()`. No frame has come before this one. What will it return?

**6. Ask raylib for the frame time.**

```
(lldb) p GetFrameTime()
         ˄
         ╰─ error: 'GetFrameTime' has unknown return type; cast the call to its declared return type
note: Expression evaluation in pure C not supported. Ran expression as 'ISO C++'.
(lldb) p (float)GetFrameTime()
(float) 0
```

The first try fails, and the error is worth reading. `GetFrameTime` lives in `libraylib.a`, which was built **without** `-g`. LLDB can find the function, but it has no notes that say what type it returns. So you must tell it, with a cast: `(float)`. You will do this for every raylib function you call from LLDB.

The second try gives 0. There is no "last frame" yet, so no time has gone by.

**7. Step into the update.** `step` goes **into** a function, where `next` steps over it.

```
(lldb) step
Process 39628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x00000001000011a8 window`game_update(game=0x000000016fdfe5fc, dt=0) at game.c:115:15
   112 	 */
   113 	static void game_update(Game *game, float dt)
   114 	{
-> 115 	    game_move(game, dt);
    	              ^
   116 	    game_use(game);
   117 	    game->frames++;
   118 	}
Target 0: (window) stopped.
(lldb) frame variable dt
(float) dt = 0
```

You are inside `game_update`, and its `dt` is the 0 that `GetFrameTime` returned. On this frame the square can move 400 × 0 = 0 pixels, whatever keys are held.

**8. Let two seconds of frames go by.** Tell breakpoint 3 to ignore its next 120 hits:

```
(lldb) breakpoint modify --ignore-count 120 3
(lldb) continue
(lldb) frame variable game->frames
(int) game->frames = 121
```

The loop has gone round 121 times.

**9. Read the frame time again.**

```
(lldb) p (float)GetFrameTime()
(float) 0.0179953743
(lldb) p 1.0f / (float)GetFrameTime()
(float) 55.5698357
(lldb) p (int)GetFPS()
(int) 56
```

`dt` is now 0.018 seconds: 18 milliseconds. One divided by that is 55.6, so the game is running at about 56 frames a second, and raylib's own `GetFPS` agrees. The target was 60, which would be a `dt` of 0.0167. A hidden window under a debugger runs a little slow. Because every move is multiplied by `dt`, that does not change how far the square goes in a second.

**10. Stop in `game_move`.**

```
(lldb) breakpoint set --name game_move
Breakpoint 4: where = window`game_move + 20 at game.c:89:33, address = 0x0000000100001238
(lldb) continue
Process 39628 resuming
Process 39628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 4.1
       frame #0: 0x0000000100001238 window`game_move(game=0x000000016fdfe5fc, dt=0.0179953743) at game.c:89:33
   86  	 */
   87  	static void game_move(Game *game, float dt)
   88  	{
-> 89  	    float step = SQUARE_SPEED * dt;
    	                                ^
   90  	    game->x += game_axis(KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D) * step;
   91  	    game->y += game_axis(KEY_UP, KEY_W, KEY_DOWN, KEY_S) * step;
   92  	    game->x = game_clamp(game->x, 0.0f, GAME_WIDTH - SQUARE_SIZE);
Target 0: (window) stopped.
(lldb) frame variable
(Game *) game = 0x000000016fdfe5fc
(float) dt = 0.0179953743
(float) step = 1.35892657E-35
```

`dt` arrived here from `game_frame`, by way of `game_update`. `step` is garbage, because its line has not run yet.

**11. Work out the step.**

```
(lldb) next
(lldb) frame variable step
(float) step = 7.19814968
```

400 × 0.0179953743 = 7.198. On this frame the square may move just over 7 pixels.

**12. Ask about the keyboard.** The key names of `raylib.h` are not in the program's debug notes, so use their numbers. Right is 262, Left is 263, A is 65 and D is 68.

```
(lldb) p (bool)IsKeyDown(262)
(bool) false
(lldb) p game_axis(263, 65, 262, 68)
(float) 0
```

The Right arrow is not down. Nobody is at the keyboard of a hidden window. And `game_axis` for the left-right pair gives 0: no direction.

**13. Run the x line, with no key held.**

```
(lldb) next
(lldb) frame variable game->x
(float) game->x = 760
```

Still 760. The line added 0 × 7.198, which is 0.

**14. Press the Right arrow by hand.** You cannot press a key, but you can do what the line would have done if `game_axis` had returned 1:

```
(lldb) expr game->x += 1.0f * step
(float) $0 = 767.19812
```

760 + 1 × 7.198 = 767.198. That is one frame of holding the Right arrow.

**15. Finish the function.**

```
(lldb) next
(lldb) next
(lldb) next
(lldb) frame variable *game
(Game) *game = (x = 767.19812, y = 410, pink = 0, frames = 121)
```

The two clamp lines ran and changed nothing, because 767.198 is between 0 and 1520. Only `x` moved.

**16. Try the clamp yourself.** LLDB can call your own functions with any values you like. No cast is needed here: your code was built with `-g`, so LLDB knows `game_clamp` returns a `float`.

```
(lldb) p game_clamp(1700.0f, 0.0f, 1520.0f)
(float) 1520
(lldb) p game_clamp(-25.0f, 0.0f, 1520.0f)
(float) 0
(lldb) p game_clamp(800.0f, 0.0f, 1520.0f)
(float) 800
```

Too big gives the high limit. Too small gives the low limit. In range comes back unchanged. That is the table from Part 6 of the notebook.

**17. Throw the square out of the window.**

```
(lldb) expr game->x = 5000.0f
(float) $1 = 5000
(lldb) expr game->y = -300.0f
(float) $2 = -300
```

The square is now 5000 pixels to the right and 300 pixels above the top of the window.

**18. Catch the clamp at work.**

```
(lldb) breakpoint disable 3
1 breakpoints disabled.
(lldb) breakpoint disable 4
1 breakpoints disabled.
(lldb) breakpoint set --name game_clamp
Breakpoint 5: where = window`game_clamp + 16 at game.c:76:9, address = 0x00000001000013e4
(lldb) continue
Process 39628 resuming
Process 39628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 5.1
       frame #0: 0x00000001000013e4 window`game_clamp(value=5000, low=0, high=1520) at game.c:76:9
   73  	 */
   74  	static float game_clamp(float value, float low, float high)
   75  	{
-> 76  	    if (value < low) return low;
    	        ^
   77  	    if (value > high) return high;
   78  	    return value;
   79  	}
Target 0: (window) stopped.
(lldb) frame variable
(float) value = 5000
(float) low = 0
(float) high = 1520
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 5.1
   * frame #0: 0x00000001000013e4 window`game_clamp(value=5000, low=0, high=1520) at game.c:76:9
     frame #1: 0x00000001000012b8 window`game_move(game=0x000000016fdfe5fc, dt=1.08251703) at game.c:92:15
     frame #2: 0x00000001000011b4 window`game_update(game=0x000000016fdfe5fc, dt=1.08251703) at game.c:115:5
     frame #3: 0x0000000100001144 window`game_frame(game=0x000000016fdfe5fc) at game.c:166:5
     frame #4: 0x0000000100001110 window`game_run(game=0x000000016fdfe5fc) at game.c:179:9
     frame #5: 0x0000000100001034 window`main at main.c:21:5
     frame #6: 0x0000000198774f90 dyld`start + 6652
```

The next frame began, `game_move` ran, and its third line called `game_clamp` with `value` 5000 and `high` 1520. The backtrace is the whole call diagram of the notebook, from the bottom up: `main`, `game_run`, `game_frame`, `game_update`, `game_move`, `game_clamp`.

Look at `dt` in that backtrace: 1.08 seconds. That is not a slow Mac. It is the time **you** spent stopped in the debugger, typing. raylib measures real time, so it counted.

> **Look deeper:** a `dt` of 1.08 gives a step of 400 × 1.08 = 433 pixels in one frame. In a real game a long pause like that can throw a player through a wall. It is one more reason to clamp. Week 20's sliding door limits its own step for exactly this case.

**19. See what the clamp hands back.** `finish` runs to the end of the function and shows its return value:

```
(lldb) finish
Return value: (float) $3 = 1520
```

5000 came in. 1520 went out.

**20. And the y clamp.**

```
(lldb) continue
(lldb) frame variable
(float) value = -300
(float) low = 0
(float) high = 820
(lldb) finish
Return value: (float) $4 = 0
```

This time `value` is -300 and `high` is 820. The first `if` is true, so the low limit, 0, is returned.

**21. Stop in `game_use`.**

```
(lldb) breakpoint disable 5
1 breakpoints disabled.
(lldb) breakpoint set --name game_use
Breakpoint 6: where = window`game_use + 16 at game.c:103:10, address = 0x00000001000012fc
(lldb) continue
Process 39628 resuming
Process 39628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 6.1
       frame #0: 0x00000001000012fc window`game_use(game=0x000000016fdfe5fc) at game.c:103:10
   100 	 */
   101 	static void game_use(Game *game)
   102 	{
-> 103 	    if (!IsKeyPressed(KEY_SPACE)) return;
    	         ^
   104 	    game->pink = !game->pink;
   105 	}
   106 	
Target 0: (window) stopped.
(lldb) frame variable *game
(Game) *game = (x = 1520, y = 0, pink = 0, frames = 122)
```

`x` is 1520 and `y` is 0: the top-right corner. The square is back in view.

**22. Take the early return.** Space is key number 32.

```
(lldb) p (bool)IsKeyPressed(32)
(bool) false
(lldb) next
Process 39628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000132c window`game_use(game=0x000000016fdfe5fc) at game.c:105:1
   102 	{
   103 	    if (!IsKeyPressed(KEY_SPACE)) return;
   104 	    game->pink = !game->pink;
-> 105 	}
    	^
   106 	
   107 	/**
   108 	 * @brief Advance the game one frame.
Target 0: (window) stopped.
```

Space was not pressed. So `next` went from line 103 straight to the closing brace on line 105. Line 104, which flips the flag, was skipped. That is the early return.

**23. Press Space by hand.**

```
(lldb) next
(lldb) frame variable game->pink
(int) game->pink = 0
(lldb) expr game->pink = !game->pink
(int) $5 = 1
```

The flag was 0. You ran the skipped line yourself, and it is 1.

**24. Watch the color being chosen.**

```
(lldb) breakpoint disable 6
1 breakpoints disabled.
(lldb) breakpoint set --name game_draw_square
Breakpoint 7: where = window`game_draw_square + 16 at game.c:127:11, address = 0x000000010000144c
(lldb) continue
Process 39628 resuming
Process 39628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 7.1
       frame #0: 0x000000010000144c window`game_draw_square(game=0x000000016fdfe5fc) at game.c:127:11
   124 	 */
   125 	static void game_draw_square(Game *game)
   126 	{
-> 127 	    Color color = GAME_CYAN;
    	          ^
   128 	    if (game->pink) color = GAME_PINK;
   129 	    DrawRectangle((int)game->x, (int)game->y, SQUARE_SIZE, SQUARE_SIZE, color);
   130 	}
Target 0: (window) stopped.
(lldb) next
(lldb) frame variable color
(Color) color = (r = '\x19', g = '\xe3', b = '\xff', a = '\xff')
```

Line 127 has run, so `color` is a copy of `GAME_CYAN`. But it does not look like numbers. The four fields are `unsigned char`, and LLDB shows a `char` as a character. `'\x19'` is the byte written in hexadecimal: 19 in base 16 is 1 × 16 + 9 = 25.

**25. Ask for the bytes as numbers.** `--format u` means "show as unsigned whole numbers":

```
(lldb) frame variable --format u color
(Color) color = (r = 25, g = 227, b = 255, a = 255)
```

25, 227, 255, 255: the cyan of the notebook's table.

**26. Run the `if`.**

```
(lldb) next
(lldb) frame variable --format u color
(Color) color = (r = 255, g = 46, b = 139, a = 255)
(lldb) p sizeof(Color)
(unsigned long) 4
```

The flag is 1, so the `if` replaced the color. 255, 46, 139, 255 is the pink. And a `Color` is 4 bytes, one for each field.

**27. See the cast.**

```
(lldb) p (int)game->x
(int) 1520
```

`x` is the `float` 1520, and `(int)` hands `DrawRectangle` the whole number 1520.

**28. Ask the loop's own question.**

```
(lldb) p (bool)WindowShouldClose()
(bool) false
```

False. Nobody has pressed Esc or clicked the close button, so the loop would go round again.

**29. Stop the program and leave.**

```
(lldb) kill
Process 39628 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the program at once, and its hidden window with it. Because the program was killed, `game_stop` never ran, and no `Frames run:` line was printed.

You read a struct full of garbage and watched four lines fix it. You saw a `dt` of zero, a `dt` of 18 milliseconds and a `dt` of a whole second. You moved a square one frame to the right and watched a three-line function pull it back from 5000 to 1520. A window, a loop and a struct of four numbers: nothing was hidden.

---

Next: [Week 11](../WEEK011/WEEK011.md).
