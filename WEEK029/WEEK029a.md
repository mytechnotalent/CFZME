# Week 29a: Every Line and Every Step in LLDB

This is the second notebook of [Week 29](WEEK029.md), *Stakes: Health, Score, the HUD, Losing and a Cheat Code*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will read the game's starting values, walk the cheat's state machine through G, O, a wrong key and D, watch god mode turn a drone harmless, switch it off and take real damage, lose the game, see the update stop, and put everything back with one call.

---

## The source code

This week added no new file. All of the new code is in `game.h` and `game.c`. `main.c` and the nine modules (`box`, `world`, `player`, `door`, `item`, `sfx`, `drone`, `weapon`, `effects`) did not change.

*(The comment blocks are left out here so the code is short enough to see whole. Of `game.c`, only the functions that are new or changed this week are shown; the whole file, 655 lines, is printed in the notebook. The line numbers LLDB prints later belong to the real file, comments included.)*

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

### `game.c`: the new and changed parts

```c
#define HURT_RATE 22.0f
#define DRONE_SCORE 100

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

static void game_kill_drone(Game *game, int i)
{
    blast_spawn(game->blasts, game->drones[i].pos);
    PlaySound(game->sfx.explosion);
    game->score += DRONE_SCORE;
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

static void game_hud(Game *game)
{
    game_hud_status(game);
    if (!game->won && !game->lost) game_crosshair();
    game_hud_end(game);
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

- **`#ifndef GAME_H`, `#define GAME_H`, `#endif`** The header guard: a second include of this file is skipped.
- **`#include <raylib.h>`** Brings in `Model`.
- **The seven `#include "..."` lines** Bring in `Door`, `Drone`, `Blast`, `Item`, `Player`, `Sfx` and `Weapon`, the types the struct holds.
- **`#define HEALTH_MAX 100`** New. Full health, as a whole number.
- **`typedef struct Game {`** Begins the type that holds the whole game.
- **`Player player;`** The player's position and aim.
- **`Door doors[DOOR_MAX];` and `int door_count;`** The doors and how many are in use.
- **`Item items[ITEM_MAX];` and `int item_count;`** The pieces to gather and how many there are.
- **`Drone drones[DRONE_MAX];` and `int drone_count;`** The drones and how many there are.
- **`Weapon weapon;`** The shotgun's cooldown and flash timers.
- **`Blast blasts[BLAST_MAX];`** Last week's pool of fire blasts.
- **The six `Model` lines** The door, gear, exit, drone, rotor and gun models.
- **`Sfx sfx;`** The seven sounds.
- **`int won;`** 1 once the exit has been used with every piece held.
- **`int lost;`** New. 1 once health has reached zero.
- **`float health;`** New. The player's health, from 100 down to 0.
- **`int score;`** New. 100 points for each drone destroyed.
- **`int god;`** New. 1 once G, O, D has been typed.
- **`int cheat_len;`** New. How many letters of the cheat are in so far: 0, 1 or 2.
- **`float step_walked;`** Meters walked since the last footstep sound.
- **`} Game;`** Ends the type and names it `Game`.
- **The three declarations** `game_start`, `game_run` and `game_stop`, unchanged.

### `game.c`

- **`#define HURT_RATE 22.0f`** New. Health lost per second while a drone touches the player.
- **`#define DRONE_SCORE 100`** New. Points for one drone.
- **`static void game_reset_state(Game *game)`** Begins the function that sets the loose values to their start.
- **`game->won = 0;`** Not won.
- **`game->lost = 0;`** New. Not lost.
- **`game->health = (float)HEALTH_MAX;`** New. Full health: the `int` 100 cast to the `float` 100.0.
- **`game->score = 0;`** New. No points.
- **`game->god = 0;`** New. God mode off.
- **`game->cheat_len = 0;`** New. No cheat letters typed, so the state is a legal array index.
- **`game->step_walked = 0.0f;`** No distance walked.
- **`static void game_reset(Game *game)`** Begins the function that puts the whole game back to its start.
- **`player_init(&game->player);`** The player back to the middle of room A, looking straight ahead.
- **`doors_init(game->doors, &game->door_count);`** The four doors shut.
- **`items_init(game->items, &game->item_count);`** The pieces back, uncollected.
- **`drones_init(game->drones, &game->drone_count);`** All eight drones alive at their starting places.
- **`weapon_init(&game->weapon);`** The gun ready, no flash.
- **`blasts_init(game->blasts);`** Every place in the blast pool free.
- **`game_reset_state(game);`** Then the loose values above.
- **`static void game_kill_drone(Game *game, int i)`** Begins the function that runs once for each destroyed drone.
- **`blast_spawn(game->blasts, game->drones[i].pos);`** Light a blast where drone `i` was.
- **`PlaySound(game->sfx.explosion);`** Play the boom.
- **`game->score += DRONE_SCORE;`** New. Add 100 to the score.
- **`static void game_hurt(Game *game, float dt)`** New. Begins the function that drains health.
- **`if (game->god) return;`** God mode on: leave, no harm done.
- **`if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;`** No living drone within 1.75 m (the answer was -1): leave.
- **`game->health -= HURT_RATE * dt;`** Take away 22 a second, scaled to this frame's length.
- **`if (game->health > 0.0f) return;`** Still above zero: leave.
- **`game->health = 0.0f;`** Clamp health to exactly zero.
- **`game->lost = 1;`** The game is lost.
- **`static void game_cheat(Game *game)`** New. Begins the cheat's state machine.
- **`const int keys[3] = { KEY_G, KEY_O, KEY_D };`** The three keys of the cheat, in order.
- **`if (!IsKeyPressed(keys[game->cheat_len])) return;`** If the key this state is waiting for did not go down on this frame, leave with nothing changed.
- **`game->cheat_len++;`** The right key: move to the next state.
- **`if (game->cheat_len < 3) return;`** Word not finished: leave.
- **`game->god = 1;`** Word finished: god mode on.
- **`game->cheat_len = 0;`** Back to state 0.
- **`static void game_combat(Game *game, float dt)`** Begins the fighting part of a frame.
- **`weapon_tick(&game->weapon, dt);`** Count the gun's timers down.
- **`drones_update(...);`** Fly every living drone a step toward the player.
- **`blasts_update(game->blasts, dt);`** Age the blasts.
- **`game_hurt(game, dt);`** New. Drain health if a drone is touching, now that the drones have moved.
- **`game_fire(game);`** Shoot on a click.
- **`static void game_update(Game *game, float dt)`** Begins the update half of a frame.
- **`game_cheat(game);`** New. Check the cheat first, in every state of the game.
- **`if (game->won || game->lost) return;`** Changed. Won or lost: leave, and the world freezes.
- **`game_move(game, dt);`** Turn, walk, collide, slide doors.
- **`game_use(game);`** The E key.
- **`game_pickups(game);`** Collect a piece.
- **`game_combat(game, dt);`** Fight.
- **`static void game_draw_world(Game *game, Camera3D camera)`** Begins the 3D drawing.
- **`BeginMode3D(camera);`** Start drawing in 3D.
- **`world_draw(camera);`** The level.
- **`game_draw_doors(game);`, `game_draw_items(game);`, `game_draw_exit(game);`** The doors, the gears, the exit pillar.
- **`game_draw_combat(game);`** The drones and the blasts.
- **`if (!game->won && !game->lost) game_draw_viewmodel(game);`** Changed. The shotgun, only while still playing.
- **`EndMode3D();`** Stop drawing in 3D.
- **`static void game_hud_win(void)`** Begins the win message.
- **`const char *text = "YOU WIN";`** The message.
- **`int width = MeasureText(text, 80);`** Its width in pixels at size 80.
- **`DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 46, 255, 138, 255 });`** Draw it centered, in green.
- **`static void game_hud_play(Game *game)`** Begins the play text.
- **`int have = items_taken(game->items, game->item_count);`** Pieces collected.
- **`int left = drones_alive(game->drones, game->drone_count);`** Drones still flying.
- **`DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);`** Build the counts line from three numbers and draw it at the top left.
- **`DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);`** The controls hint under it.
- **`static void game_hud_status(Game *game)`** New. Begins the status line.
- **`DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });`** The dark back of the health bar.
- **`DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });`** The red fill, two pixels wide for each point of health.
- **`DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);`** The score, to the right of the bar.
- **`if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });`** The yellow tag, only in god mode.
- **`static void game_hud_lost(void)`** New. Begins the lose message.
- **`const char *text = "GAME OVER";`** The message.
- **`int width = MeasureText(text, 80);`** Its width in pixels at size 80.
- **`DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 220, 70, 60, 255 });`** Draw it centered, in red.
- **`static void game_hud_end(Game *game)`** Begins the function that picks the text for the state.
- **`if (game->won) game_hud_win();`** Won: the green message.
- **`if (game->lost) game_hud_lost();`** New. Lost: the red message.
- **`if (!game->won && !game->lost) game_hud_play(game);`** Changed. Still playing: the counts and the hint.
- **`static void game_crosshair(void)`** Begins the aiming mark.
- **`int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;`** The center of the screen.
- **`Color c = (Color){ 240, 240, 240, 230 };`** Near white, slightly see-through.
- **The four `DrawLine` lines** A short line left, right, above and below the center, each from 5 to 13 pixels out.
- **`DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);`** A small dot at the center.
- **`static void game_hud(Game *game)`** Begins the whole overlay.
- **`game_hud_status(game);`** New. The bar, the score and the tag, in every state.
- **`if (!game->won && !game->lost) game_crosshair();`** Changed. The crosshair, only while playing.
- **`game_hud_end(game);`** The play text or a big message.

### `main.c`

- **`#include "game.h"`** The game's header, which brings raylib with it.
- **`Game game;`** The one variable that holds the whole game. Not filled in yet.
- **`ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));`** Step from the program's folder into `../engine`, where the assets and shaders are.
- **`game_start(&game);`** Open, load, and reset: now every field has its starting value.
- **`game_run(&game);`** Run frames until the window closes.
- **`game_stop(&game);`** Unload and close.
- **`return 0;`** End the program with success.

---

## How to open the program in LLDB

As in Week 20a, do not debug the real game: it grabs the mouse, and when it stops at a breakpoint its window freezes, still holding the pointer. Make a **debug copy** that keeps its window hidden.

From the `CFZME` folder, copy the week to a folder beside it, so that `../engine` and `../lib` still lead to the same places:

```
cp -R WEEK029 WEEK029dbg
cd WEEK029dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Final Game");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o stakes
lldb ./stakes
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log and a few lines of macOS chatter are left out. After the first few stops, the listing of source lines that LLDB prints round each stop is cut down to the `frame #0` line, which names the file and line. Delete the `WEEK029dbg` folder when you are done.

There is one problem to solve first. A hidden window has no keyboard. You cannot press G. So for the cheat you will use an LLDB command you have not met: `thread jump`. It moves the program's place to a line you name, without running the lines in between. You will use it to step **over the key test**, as if the test had passed. Every line after the test then runs for real.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = stakes`game_frame + 16 at game.c:633:17, address = 0x0000000100002b98
(lldb) run
```

raylib prints its loading log, and then:

```
Process 77787 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100002b98 stakes`game_frame(game=0x000000016fdfde48) at game.c:633:17
   630 	 */
   631 	static void game_frame(Game *game)
   632 	{
-> 633 	    game_update(game, game_dt());
    	                ^
   634 	    game_draw(game);
   635 	}
   636 	
Target 0: (stakes) stopped.
```

Everything is loaded and `game_reset` has run. No frame has been updated or drawn yet.

**2. Read the six values of this week.**

```
(lldb) frame variable game->health game->score game->won game->lost game->god game->cheat_len
(float) game->health = 100
(int) game->score = 0
(int) game->won = 0
(int) game->lost = 0
(int) game->god = 0
(int) game->cheat_len = 0
```

Each one is a line of `game_reset_state`. Full health, no points, neither ending, no cheat. LLDB also shows you the types: one `float` and five `int`s.

**3. Stop inside the cheat.** Breakpoint 1 has done its job; switch it off and set one on `game_cheat`.

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --name game_cheat
Breakpoint 2: where = stakes`game_cheat + 40 at game.c:261:15, address = 0x00000001000030a8
(lldb) continue
Process 77787 resuming
Process 77787 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000030a8 stakes`game_cheat(game=0x000000016fdfde48) at game.c:261:15
   258 	 */
   259 	static void game_cheat(Game *game)
   260 	{
-> 261 	    const int keys[3] = { KEY_G, KEY_O, KEY_D };
    	              ^
   262 	    if (!IsKeyPressed(keys[game->cheat_len])) return;
   263 	    game->cheat_len++;
   264 	    if (game->cheat_len < 3) return;
Target 0: (stakes) stopped.
```

This is the first frame's call. `game_update` calls `game_cheat` before anything else.

**4. Look at the table of keys.** Step over line 261 so the array is filled, then print it.

```
(lldb) next
       frame #0: 0x00000001000030bc stakes`game_cheat(game=0x000000016fdfde48) at game.c:262:28
(lldb) frame variable keys
(const int[3]) keys = ([0] = 71, [1] = 79, [2] = 68)
(lldb) p (char)keys[game->cheat_len]
(char) 'G'
```

`KEY_G`, `KEY_O` and `KEY_D` are just the numbers 71, 79 and 68. Those are the ASCII codes of the capital letters, so casting one to `char` prints the letter. `cheat_len` is 0, so the machine is waiting for `keys[0]`: a G.

**5. A frame with no key.** Nobody is pressing G. Step over the test.

```
(lldb) next
       frame #0: 0x0000000100003118 stakes`game_cheat(game=0x000000016fdfde48) at game.c:267:1
   264 	    if (game->cheat_len < 3) return;
   265 	    game->god = 1;
   266 	    game->cheat_len = 0;
-> 267 	}
    	^
   268 	
   269 	/**
   270 	 * @brief Tick the gun, fly the drones, age the blasts, then hurt and fire.
```

From line 262 straight to line 267, the closing brace. The `return` on line 262 ran. Lines 263 to 266 were skipped. This is what `game_cheat` does on nearly every frame of the game: one test, and out.

**6. "Press" G.** Go on to the next frame's call, step to the test on line 262, and jump past it to line 263.

```
(lldb) continue
(lldb) next
       frame #0: 0x00000001000030bc stakes`game_cheat(game=0x000000016fdfde48) at game.c:262:28
(lldb) thread jump --line 263
warning: game.c:263 appears multiple times in this function, selecting the first location:
	stakes`game_cheat + 88 at game.c:263:5
	stakes`game_cheat + 92 at game.c:263:20
(lldb) next
       frame #0: 0x00000001000030e8 stakes`game_cheat(game=0x000000016fdfde48) at game.c:264:9
(lldb) frame variable game->cheat_len
(int) game->cheat_len = 1
```

The warning is harmless: line 263 is made of more than one machine instruction, and LLDB says it chose the first. After the jump, `next` ran line 263 for real, `game->cheat_len++`, and the state is 1. One more `next`:

```
(lldb) next
       frame #0: 0x0000000100003118 stakes`game_cheat(game=0x000000016fdfde48) at game.c:267:1
```

Line 264 asked "is `cheat_len` less than 3?". 1 is, so the function returned. The machine now waits in state 1.

**7. "Press" O.** The same again on the next frame. First ask what the machine is waiting for.

```
(lldb) continue
(lldb) next
(lldb) p (char)keys[game->cheat_len]
(char) 'O'
(lldb) thread jump --line 263
(lldb) next
(lldb) next
       frame #0: 0x0000000100003118 stakes`game_cheat(game=0x000000016fdfde48) at game.c:267:1
(lldb) frame variable game->cheat_len game->god
(int) game->cheat_len = 2
(int) game->god = 0
```

The same expression, `keys[game->cheat_len]`, now gives `'O'`, because the state is 1. After the step the state is 2. God mode is still off: two letters are not the word.

**8. A wrong key.** On the next frame, do **not** jump. Let the test run honestly. No D is down. As far as this function can tell, that is the same as pressing X, or W, or anything that is not a D.

```
(lldb) continue
(lldb) next
(lldb) p (char)keys[game->cheat_len]
(char) 'D'
(lldb) next
       frame #0: 0x0000000100003118 stakes`game_cheat(game=0x000000016fdfde48) at game.c:267:1
(lldb) frame variable game->cheat_len game->god
(int) game->cheat_len = 2
(int) game->god = 0
```

Straight to line 267 again. And `cheat_len` is **still 2**. Nothing went back to zero. This is row 3 of the trace table in the notebook: a frame without the right key changes nothing at all.

**9. "Press" D, one line at a time.**

```
(lldb) continue
(lldb) next
(lldb) thread jump --line 263
(lldb) next
       frame #0: 0x00000001000030e8 stakes`game_cheat(game=0x000000016fdfde48) at game.c:264:9
(lldb) frame variable game->cheat_len
(int) game->cheat_len = 3
```

For a moment the state is 3. That is not a legal index for a 3-item array, and it must not be left that way. Keep stepping:

```
(lldb) next
       frame #0: 0x0000000100003100 stakes`game_cheat(game=0x000000016fdfde48) at game.c:265:5
(lldb) next
       frame #0: 0x000000010000310c stakes`game_cheat(game=0x000000016fdfde48) at game.c:266:5
(lldb) next
       frame #0: 0x0000000100003114 stakes`game_cheat(game=0x000000016fdfde48) at game.c:267:1
(lldb) frame variable game->cheat_len game->god
(int) game->cheat_len = 0
(int) game->god = 1
```

This time line 264's test failed (3 is not less than 3), so the function went on to line 265, `game->god = 1;`, and line 266, `game->cheat_len = 0;`. God mode is on and the machine is back at the start.

**10. Watch god mode protect you.** Swap breakpoint 2 for one on `game_hurt`.

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) breakpoint set --name game_hurt
Breakpoint 3: where = stakes`game_hurt + 20 at game.c:246:9, address = 0x0000000100003460
(lldb) continue
Process 77787 resuming
Process 77787 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x0000000100003460 stakes`game_hurt(game=0x000000016fdfde48, dt=0.0212000832) at game.c:246:9
   243 	 */
   244 	static void game_hurt(Game *game, float dt)
   245 	{
-> 246 	    if (game->god) return;
    	        ^
   247 	    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
   248 	    game->health -= HURT_RATE * dt;
   249 	    if (game->health > 0.0f) return;
Target 0: (stakes) stopped.
(lldb) next
       frame #0: 0x00000001000034f0 stakes`game_hurt(game=0x000000016fdfde48, dt=0.0212000832) at game.c:252:1
```

Line 246 to line 252 in one step. With `god` at 1 the function left on its first line. It never asked where the drones were.

**11. Switch the cheat off, and bring a drone over.** The game has no way to turn god mode off, but a debugger can change any variable.

```
(lldb) expr game->god = 0
(int) $0 = 0
(lldb) p drones_touch(game->drones, game->drone_count, game->player.position)
(int) -1
```

-1: no drone is within 1.75 m yet. They have only had a few frames to fly. Rather than wait three seconds, pick drone 0 up and put it down one meter to the player's right. The player is at x = 0, z = 0.

```
(lldb) expr game->drones[0].pos.x = 1.0f
(float) $1 = 1
(lldb) expr game->drones[0].pos.z = 0.0f
(float) $2 = 0
(lldb) p drones_touch(game->drones, game->drone_count, game->player.position)
(int) 0
```

Now the answer is 0: drone number 0 is touching. Remember that 0 here is an **index**, not "false". That is why `game_hurt` tests `< 0` and not `== 0`.

**12. Take real damage.** Go to the next frame's call and step through it.

```
(lldb) continue
(lldb) frame variable dt
(float) dt = 0.0500000007
(lldb) next
       frame #0: 0x0000000100003474 stakes`game_hurt(game=0x000000016fdfde48, dt=0.0500000007) at game.c:247:22
(lldb) next
       frame #0: 0x00000001000034a4 stakes`game_hurt(game=0x000000016fdfde48, dt=0.0500000007) at game.c:248:33
(lldb) next
       frame #0: 0x00000001000034bc stakes`game_hurt(game=0x000000016fdfde48, dt=0.0500000007) at game.c:249:9
(lldb) frame variable game->health
(float) game->health = 98.9000015
(lldb) p 22.0f * dt
(float) 1.10000002
(lldb) p (int)(2.0f * game->health)
(int) 197
```

This time the function got past both guards: line 246 (god mode is off), line 247 (a drone is touching), and line 248 took the health away. 100 - 1.10000002 is 98.9, which a `float` holds as 98.9000015. The last line is the width of the health bar's fill on this frame: 197 pixels, down from 200.

> **Watch out:** `dt` here is exactly 0.05 of a second, much more than 1/60. The time you spend stopped at a breakpoint is real time, and the next frame's `GetFrameTime` counts it. `game_dt` cuts anything longer than `FRAME_MAX` down to 0.05, so however long you sat there, that is what `game_hurt` receives. A longer frame still costs more health than a short one, because the drain is multiplied by `dt`.

One more `next` shows the usual way out:

```
(lldb) next
       frame #0: 0x00000001000034f0 stakes`game_hurt(game=0x000000016fdfde48, dt=0.0500000007) at game.c:252:1
```

Line 249 to line 252: health is above zero, so the function returned before the two losing lines.

**13. Lose the game.** Waiting four seconds of frames would be dull. Step out, set health to nearly nothing, and take one more frame of damage.

```
(lldb) finish
       frame #0: 0x000000010000333c stakes`game_combat(game=0x000000016fdfde48, dt=0.0500000007) at game.c:282:15
(lldb) expr game->health = 0.2f
(float) $3 = 0.200000003
(lldb) continue
(lldb) next
(lldb) next
(lldb) next
       frame #0: 0x00000001000034bc stakes`game_hurt(game=0x000000016fdfde48, dt=0.0500000007) at game.c:249:9
(lldb) frame variable game->health
(float) game->health = -0.900000035
```

`finish` ran the rest of `game_hurt` and stopped back in its caller, `game_combat`, at line 282, where `game_fire` is about to be called. On the next frame, health went **below zero**: 0.2 less 22 × 0.05 is -0.9. Negative health. Now watch the last three lines of the function deal with it:

```
(lldb) next
       frame #0: 0x00000001000034d4 stakes`game_hurt(game=0x000000016fdfde48, dt=0.0500000007) at game.c:250:5
(lldb) next
       frame #0: 0x00000001000034e0 stakes`game_hurt(game=0x000000016fdfde48, dt=0.0500000007) at game.c:251:5
(lldb) next
       frame #0: 0x00000001000034ec stakes`game_hurt(game=0x000000016fdfde48, dt=0.0500000007) at game.c:252:1
(lldb) frame variable game->health game->lost
(float) game->health = 0
(int) game->lost = 1
(lldb) p (int)(2.0f * game->health)
(int) 0
```

Line 249's test failed, so line 250 clamped health to 0 and line 251 set `lost`. The bar's fill is 0 pixels wide. Without the clamp it would have been `(int)(2.0f * -0.9)`, a negative width.

**14. See the update stop.** Swap to a breakpoint on `game_update` and take the next frame.

```
(lldb) breakpoint disable 3
1 breakpoints disabled.
(lldb) breakpoint set --name game_update
Breakpoint 4: where = stakes`game_update + 20 at game.c:293:16, address = 0x0000000100002f28
(lldb) continue
       frame #0: 0x0000000100002f28 stakes`game_update(game=0x000000016fdfde48, dt=0.0461020842) at game.c:293:16
(lldb) next
       frame #0: 0x0000000100002f30 stakes`game_update(game=0x000000016fdfde48, dt=0.0461020842) at game.c:294:9
(lldb) next
       frame #0: 0x0000000100002f80 stakes`game_update(game=0x000000016fdfde48, dt=0.0461020842) at game.c:299:1
```

Line 293 is `game_cheat(game);`. It ran. Line 294 is `if (game->won || game->lost) return;`. From there the next stop is line 299, the closing brace. Lines 295 to 298, the move, the use, the pickups and the combat, did not run. They will not run again. That is all "game over" means to the program.

```
(lldb) bt
   * frame #0: 0x0000000100002f80 stakes`game_update(game=0x000000016fdfde48, dt=0.0461020842) at game.c:299:1
     frame #1: 0x0000000100002bac stakes`game_frame(game=0x000000016fdfde48) at game.c:633:5
     frame #2: 0x0000000100002b78 stakes`game_run(game=0x000000016fdfde48) at game.c:649:9
     frame #3: 0x0000000100004c28 stakes`main at main.c:23:5
     frame #4: 0x0000000198774f90 dyld`start + 6652
```

`bt` prints the **backtrace**: who called whom. `main` called `game_run`, which called `game_frame`, which called `game_update`. The loop is still turning. When `game_update` returns, `game_frame` goes on to line 634 and draws the frame, `GAME OVER` and all.

**15. Measure the message.** Ask raylib the questions that `game_hud_lost` asks. raylib was built without debug information, so LLDB does not know what type its functions return; you tell it with a cast.

```
(lldb) p (int)MeasureText("GAME OVER", 80)
(int) 488
(lldb) p (int)MeasureText("YOU WIN", 80)
(int) 344
(lldb) p (int)GetScreenWidth()
(int) 1600
(lldb) p (int)GetScreenHeight()
(int) 900
(lldb) p (1600 - 488) / 2
(int) 556
```

`GAME OVER` is 488 pixels wide at size 80. The screen is 1600 wide. Half the leftover is 556, so that is where the G begins. These are the numbers in the centering table of Part 5.

**16. Start again with one call.** First give the score a value worth losing. Then call the game's own reset from the debugger.

```
(lldb) expr game->score = 300
(int) $4 = 300
(lldb) expr game_reset(game)
(lldb) frame variable game->health game->score game->won game->lost game->god game->cheat_len
(float) game->health = 100
(int) game->score = 0
(int) game->won = 0
(int) game->lost = 0
(int) game->god = 0
(int) game->cheat_len = 0
(lldb) p drones_alive(game->drones, game->drone_count)
(int) 8
(lldb) p game->drones[0].pos
(Vector3)  (x = -3, y = 1.39999998, z = -5)
```

The six values are exactly those of step 2. Health is full, the score is gone, and `lost` is 0 again. All eight drones are alive, and drone 0, which you carried to x = 1 in step 11, is back at its starting place in room A. You have just restarted a lost game. The finished game never makes this call a second time. Exercise 5 of the notebook asks you to give it a key.

**17. Stop the game and leave.**

```
(lldb) kill
Process 77787 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the game at once, and its hidden window with it.

You typed a cheat without a keyboard, lost a game without playing it, and brought it back with one line. Health is a `float` that a drone makes smaller. Losing is an `int` that one function sets and four lines read. The cheat is a counter that picks a key out of a table. Nothing was hidden.

---

Next: [Week 30](../WEEK030/WEEK030.md).
