# Week 31a: Every Line and Every Step in LLDB

This is the second notebook of [Week 31](WEEK031.md), *Make It Yours: Modding the Game and Where to Go Next*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will ask the sprint function for its speed, freeze the clock with the pause flag, check the radar's arithmetic, win the game three times by hand to see the best time kept, and press R without a keyboard.

---

## The source code

The program `mod` is the finished engine with five mods. Sixteen of its files are byte for byte the engine's, and Week 30 toured them. The code of this week is in the five files that changed: `player.h`, `player.c`, `game.h`, `game.c` and `main.c`.

*(The comment blocks are left out here so the code is short enough to see whole. For `player.c` and `game.c`, only the functions that are new or changed are shown; the rest are in [the notebook](WEEK031.md), in full. The line numbers LLDB prints later belong to the real files, comments included.)*

### `player.h` (the constants)

```c
#define PLAYER_EYE 1.7f
#define PLAYER_SPEED 4.0f
#define PLAYER_SPRINT 1.75f
#define PLAYER_TURN 2.0f
#define PLAYER_MOUSE 0.0025f
#define PLAYER_PITCH 1.3f
#define PLAYER_RADIUS 0.35f
```

### `player.c` (the new and changed functions)

```c
static float player_pace(void)
{
    int sprint = IsKeyDown(KEY_LEFT_SHIFT) || IsKeyDown(KEY_RIGHT_SHIFT);
    return sprint ? PLAYER_SPEED * PLAYER_SPRINT : PLAYER_SPEED;
}

void player_walk(Player *player, float dt)
{
    float step = player_pace() * dt;
    Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
    Vector3 right = player_right(player);
    if (IsKeyDown(KEY_W)) player_step(player, flat, step);
    if (IsKeyDown(KEY_S)) player_step(player, flat, -step);
    if (IsKeyDown(KEY_D)) player_step(player, right, step);
    if (IsKeyDown(KEY_A)) player_step(player, right, -step);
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

#define HEALTH_MAX 100

typedef struct Game {
    Player player;
    Door doors[DOOR_MAX];
    int door_count;
    Item items[ITEM_MAX];
    int item_count;
    Drone drones[DRONE_MAX];
    int drone_count;
    Weapon weapon;
    Blast blasts[BLAST_MAX];
    Model door_model;
    Model item_model;
    Model exit_model;
    Model drone;
    Model rotor;
    Model gun;
    Sfx sfx;
    int won;
    int lost;
    float health;
    int score;
    int god;
    int cheat_len;
    float step_walked;
    float played;
    float best;
    int paused;
} Game;

void game_start(Game *game);
void game_run(Game *game);
void game_stop(Game *game);

#endif
```

### `game.c` (the new and changed functions)

```c
#define RADAR_RANGE 20.0f
#define RADAR_SIZE 100.0f

static void game_reset_state(Game *game)
{
    game->won = 0;
    game->lost = 0;
    game->health = (float)HEALTH_MAX;
    game->score = 0;
    game->god = 0;
    game->cheat_len = 0;
    game->step_walked = 0.0f;
    game->played = 0.0f;
}

static void game_record(Game *game)
{
    if (game->best <= 0.0f || game->played < game->best) game->best = game->played;
}

static void game_try_exit(Game *game)
{
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
    if (items_taken(game->items, game->item_count) < game->item_count) {
        PlaySound(game->sfx.locked);
        return;
    }
    game->won = 1;
    game_record(game);
    PlaySound(game->sfx.win);
}

static void game_again(Game *game)
{
    if (!game->won && !game->lost) return;
    if (IsKeyPressed(KEY_R)) game_reset(game);
}

static void game_pause(Game *game)
{
    if (game->won || game->lost) return;
    if (IsKeyPressed(KEY_P)) game->paused = !game->paused;
}

static void game_play(Game *game, float dt)
{
    game->played += dt;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
}

static void game_update(Game *game, float dt)
{
    game_cheat(game);
    game_again(game);
    game_pause(game);
    if (game->won || game->lost || game->paused) return;
    game_play(game, dt);
}

static void game_hud_line(const char *text, int y)
{
    int width = MeasureText(text, 30);
    DrawText(text, (GetScreenWidth() - width) / 2, y, 30, RAYWHITE);
}

static void game_hud_best(Game *game)
{
    int y = GetScreenHeight() / 2 + 60;
    if (game->played <= game->best) {
        game_hud_line(TextFormat("NEW BEST TIME: %.1f s", game->played), y);
        return;
    }
    game_hud_line(TextFormat("Time: %.1f s   Best: %.1f s", game->played, game->best), y);
}

static void game_hud_win(Game *game)
{
    const char *text = "YOU WIN";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80,
             (Color){ 46, 255, 138, 255 });
    game_hud_best(game);
}

static Vector2 game_radar_point(const Player *player, Vector3 spot, Vector2 middle)
{
    Vector3 to = Vector3Subtract(spot, player->position);
    Vector3 ahead = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
    float scale = RADAR_SIZE / RADAR_RANGE;
    float x = middle.x + Vector3DotProduct(to, player_right(player)) * scale;
    float y = middle.y - Vector3DotProduct(to, ahead) * scale;
    return (Vector2){ x, y };
}

static void game_radar_blip(const Player *player, Vector3 spot, Vector2 middle, Color color)
{
    Vector2 at = game_radar_point(player, spot, middle);
    if (Vector2Distance(at, middle) > RADAR_SIZE) return;
    DrawCircleV(at, 5.0f, color);
}

static void game_radar(Game *game)
{
    Vector2 middle = { GetScreenWidth() - RADAR_SIZE - 20.0f, RADAR_SIZE + 20.0f };
    DrawCircleV(middle, RADAR_SIZE, Fade(BLACK, 0.6f));
    DrawCircleV(middle, 4.0f, RAYWHITE);
    for (int i = 0; i < game->drone_count; i++) {
        if (game->drones[i].alive) game_radar_blip(&game->player, game->drones[i].pos, middle, RED);
    }
}

static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    int left = drones_alive(game->drones, game->drone_count);
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, Shift sprint, P pause, click to shoot, E for doors/exit", 20, 54,
             18, GRAY);
    game_radar(game);
}

static void game_hud_time(Game *game)
{
    DrawText(TextFormat("Time: %.1f", game->played), 20, 114, 22, RAYWHITE);
}

static void game_hud_status(Game *game)
{
    DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });
    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
    DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
    if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });
    game_hud_time(game);
}

static void game_hud_end(Game *game)
{
    if (game->won) game_hud_win(game);
    if (game->lost) game_hud_lost();
    if (!game->won && !game->lost) game_hud_play(game);
    if (game->won || game->lost) game_hud_line("Press R to play again", GetScreenHeight() / 2 + 110);
    if (game->paused) game_hud_line("PAUSED - press P to go on", GetScreenHeight() / 2 + 60);
}

void game_start(Game *game)
{
    game_open_window();
    world_load();
    sfx_load(&game->sfx);
    game_make_models(game);
    game_reset(game);
    game->best = 0.0f;
    game->paused = 0;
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

### `player.h`

- **`#define PLAYER_EYE 1.7f`** The height of the eye above the floor, in meters.
- **`#define PLAYER_SPEED 4.0f`** The walking speed, in meters each second.
- **`#define PLAYER_SPRINT 1.75f`** New. How many times faster the player moves while Shift is held.
- **`#define PLAYER_TURN 2.0f`** How fast the arrow keys turn the player, in radians each second.
- **`#define PLAYER_MOUSE 0.0025f`** How far one pixel of mouse movement turns the player.
- **`#define PLAYER_PITCH 1.3f`** How far up or down the player can look.
- **`#define PLAYER_RADIUS 0.35f`** How wide the player is, for collisions.

### `player.c`

- **`static float player_pace(void)`** Begins a private helper that takes nothing and gives back a `float`.
- **`int sprint = IsKeyDown(KEY_LEFT_SHIFT) || IsKeyDown(KEY_RIGHT_SHIFT);`** `sprint` is 1 if the left Shift key or the right Shift key is held down on this frame, and 0 if neither is.
- **`return sprint ? PLAYER_SPEED * PLAYER_SPRINT : PLAYER_SPEED;`** If `sprint` is true, gives 4.0 times 1.75, which is 7.0. If not, gives 4.0.
- **`void player_walk(Player *player, float dt)`** Begins the public function that walks the player.
- **`float step = player_pace() * dt;`** The distance to move this frame: this frame's speed times this frame's time.
- **`Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };`** The direction the player faces, flat on the floor.
- **`Vector3 right = player_right(player);`** The direction to the player's right.
- **`if (IsKeyDown(KEY_W)) player_step(player, flat, step);`** While W is held, step forward.
- **`if (IsKeyDown(KEY_S)) player_step(player, flat, -step);`** While S is held, step backward.
- **`if (IsKeyDown(KEY_D)) player_step(player, right, step);`** While D is held, step right.
- **`if (IsKeyDown(KEY_A)) player_step(player, right, -step);`** While A is held, step left.

### `game.h`

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif`** The header guard. A second include of this file is skipped.
- **`#include <raylib.h>`** Brings in `Model`.
- **`#include "door.h"`** to **`#include "weapon.h"`** Bring in the seven types that are fields of `Game`.
- **`#define HEALTH_MAX 100`** The health the player starts with.
- **`typedef struct Game {`** Begins the type that holds the whole running game.
- **`Player player;`** Where the player is and the way they face.
- **`Door doors[DOOR_MAX];`** Room for eight doors.
- **`int door_count;`** How many doors are in use: four.
- **`Item items[ITEM_MAX];`** Room for eight pieces.
- **`int item_count;`** How many pieces are in use: three.
- **`Drone drones[DRONE_MAX];`** Room for eight drones.
- **`int drone_count;`** How many drones are in use: eight. It sits in memory right after the array.
- **`Weapon weapon;`** The shotgun's two timers.
- **`Blast blasts[BLAST_MAX];`** Room for eight fire blasts.
- **`Model door_model;`** to **`Model gun;`** The six loaded models.
- **`Sfx sfx;`** The seven loaded sounds.
- **`int won;`** 1 once the exit has been used.
- **`int lost;`** 1 once the health has run out.
- **`float health;`** The player's health, from 100 down.
- **`int score;`** Points for destroyed drones.
- **`int god;`** 1 once the cheat is on.
- **`int cheat_len;`** How many letters of the cheat have been typed.
- **`float step_walked;`** Meters walked since the last footstep sound.
- **`float played;`** New. Seconds played in this run.
- **`float best;`** New. The fastest win since the program started, or 0 for none.
- **`int paused;`** New. 1 while the P key has frozen the game.
- **`} Game;`** Ends the type and names it `Game`.
- **The three declarations** Tell `main.c` that `game_start`, `game_run` and `game_stop` exist.

### `game.c`

- **`#define RADAR_RANGE 20.0f`** New. How far the radar sees, in meters.
- **`#define RADAR_SIZE 100.0f`** New. The radius of the radar on the screen, in pixels.
- **`static void game_reset_state(Game *game)`** Begins the helper that clears the game's own counters.
- **`game->won = 0;`** and **`game->lost = 0;`** The game is neither won nor lost.
- **`game->health = (float)HEALTH_MAX;`** Full health. The cast turns the whole number 100 into 100.0.
- **`game->score = 0;`** No points.
- **`game->god = 0;`** and **`game->cheat_len = 0;`** The cheat is off, and none of its letters are typed.
- **`game->step_walked = 0.0f;`** No distance walked toward the next footstep.
- **`game->played = 0.0f;`** New. The clock starts at zero.
- **`static void game_record(Game *game)`** Begins the new helper that keeps the best time.
- **`if (game->best <= 0.0f || game->played < game->best) game->best = game->played;`** If there is no best yet, or this run was faster than the best, this run's time becomes the best.
- **`static void game_try_exit(Game *game)`** Begins the helper that tries to use the exit.
- **`if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;`** Too far from the pillar: leave.
- **`if (items_taken(...) < game->item_count) {`** Not every piece is collected...
- **`PlaySound(game->sfx.locked);`** and **`return;`** ...so play the buzz and leave.
- **`game->won = 1;`** The game is won.
- **`game_record(game);`** New. Weigh this run's time against the best.
- **`PlaySound(game->sfx.win);`** Play the fanfare.
- **`static void game_again(Game *game)`** Begins the new helper that starts a fresh run.
- **`if (!game->won && !game->lost) return;`** If the game is still being played, leave.
- **`if (IsKeyPressed(KEY_R)) game_reset(game);`** If R went down on this frame, put everything back to the start.
- **`static void game_pause(Game *game)`** Begins the new helper that watches the P key.
- **`if (game->won || game->lost) return;`** On an end screen there is nothing to pause.
- **`if (IsKeyPressed(KEY_P)) game->paused = !game->paused;`** If P went down on this frame, flip `paused` from 0 to 1 or from 1 to 0.
- **`static void game_play(Game *game, float dt)`** Begins the new helper that plays one frame.
- **`game->played += dt;`** Add this frame's time to the clock.
- **`game_move(game, dt);`** Turn, walk and collide.
- **`game_use(game);`** Handle the E key.
- **`game_pickups(game);`** Collect a piece.
- **`game_combat(game, dt);`** The gun, the drones, the blasts and the damage.
- **`static void game_update(Game *game, float dt)`** Begins the function that decides what a frame does.
- **`game_cheat(game);`** Watch for the cheat letters.
- **`game_again(game);`** New. Watch for R on an end screen.
- **`game_pause(game);`** New. Watch for P.
- **`if (game->won || game->lost || game->paused) return;`** If the game is over or paused, do nothing more.
- **`game_play(game, dt);`** Otherwise play one frame.
- **`static void game_hud_line(const char *text, int y)`** Begins the new helper that centers one line of text.
- **`int width = MeasureText(text, 30);`** The width of the words in pixels, at size 30.
- **`DrawText(text, (GetScreenWidth() - width) / 2, y, 30, RAYWHITE);`** Draws them with the same gap left and right.
- **`static void game_hud_best(Game *game)`** Begins the new helper that draws the times.
- **`int y = GetScreenHeight() / 2 + 60;`** Sixty pixels below the middle of the screen.
- **`if (game->played <= game->best) {`** If this run is the best...
- **`game_hud_line(TextFormat("NEW BEST TIME: %.1f s", game->played), y);`** ...say so, with the time to one decimal...
- **`return;`** ...and leave.
- **`game_hud_line(TextFormat("Time: %.1f s   Best: %.1f s", game->played, game->best), y);`** If not, show this time and the best.
- **`static void game_hud_win(Game *game)`** Begins the win message. It now takes the game.
- **`const char *text = "YOU WIN";`** The words.
- **`int width = MeasureText(text, 80);`** Their width at size 80.
- **`DrawText(text, ..., 80, (Color){ 46, 255, 138, 255 });`** Draws them in green, centered.
- **`game_hud_best(game);`** New. Draws the time line under them.
- **`static Vector2 game_radar_point(const Player *player, Vector3 spot, Vector2 middle)`** Begins the new helper that turns a spot in the world into a point on the screen.
- **`Vector3 to = Vector3Subtract(spot, player->position);`** The arrow from the player to the spot.
- **`Vector3 ahead = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };`** The way the player faces, flat on the floor.
- **`float scale = RADAR_SIZE / RADAR_RANGE;`** Five pixels for each meter.
- **`float x = middle.x + Vector3DotProduct(to, player_right(player)) * scale;`** Right of the middle by the distance to the player's right.
- **`float y = middle.y - Vector3DotProduct(to, ahead) * scale;`** Above the middle by the distance ahead.
- **`return (Vector2){ x, y };`** Gives the point back.
- **`static void game_radar_blip(...)`** Begins the new helper that draws one dot.
- **`Vector2 at = game_radar_point(player, spot, middle);`** Where the dot goes.
- **`if (Vector2Distance(at, middle) > RADAR_SIZE) return;`** Outside the round map: draw nothing.
- **`DrawCircleV(at, 5.0f, color);`** The dot.
- **`static void game_radar(Game *game)`** Begins the new helper that draws the whole radar.
- **`Vector2 middle = { GetScreenWidth() - RADAR_SIZE - 20.0f, RADAR_SIZE + 20.0f };`** The top right corner, 20 pixels in from each edge.
- **`DrawCircleV(middle, RADAR_SIZE, Fade(BLACK, 0.6f));`** The see-through dark disc.
- **`DrawCircleV(middle, 4.0f, RAYWHITE);`** The player, in the middle.
- **`for (int i = 0; i < game->drone_count; i++) {`** Look at every drone.
- **`if (game->drones[i].alive) game_radar_blip(..., RED);`** A red dot for each one still flying.
- **`static void game_hud_play(Game *game)`** Begins the part of the HUD drawn only while playing.
- **`int have = items_taken(...);`** and **`int left = drones_alive(...);`** Count the pieces held and the drones left.
- **`DrawText(TextFormat("Pieces: %d / %d   Drones: %d", ...), 20, 20, 24, RAYWHITE);`** The top line.
- **`DrawText("Mouse aim, ...", 20, 54, 18, GRAY);`** Changed. The help line now names Shift and P.
- **`game_radar(game);`** New. The radar.
- **`static void game_hud_time(Game *game)`** Begins the new helper that draws the clock.
- **`DrawText(TextFormat("Time: %.1f", game->played), 20, 114, 22, RAYWHITE);`** Builds the text with one decimal and draws it under the health bar.
- **`static void game_hud_status(Game *game)`** Begins the part of the HUD that is always drawn.
- **`DrawRectangle(20, 86, 204, 20, ...);`** The dark background of the health bar.
- **`DrawRectangle(22, 88, (int)(2.0f * game->health), 16, ...);`** The red bar, two pixels for each point of health.
- **`DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);`** The score.
- **`if (game->god) DrawText("GOD", ...);`** The yellow tag while the cheat is on.
- **`game_hud_time(game);`** New. The clock.
- **`static void game_hud_end(Game *game)`** Begins the helper that picks the middle-of-screen message.
- **`if (game->won) game_hud_win(game);`** Changed. The win message, now handed the game.
- **`if (game->lost) game_hud_lost();`** The game-over message.
- **`if (!game->won && !game->lost) game_hud_play(game);`** The playing HUD.
- **`if (game->won || game->lost) game_hud_line("Press R to play again", ...);`** New. The hint, on both end screens.
- **`if (game->paused) game_hud_line("PAUSED - press P to go on", ...);`** New. Says why nothing moves.
- **`void game_start(Game *game)`** Begins the public start-up function.
- **`game_open_window(); world_load(); sfx_load(&game->sfx); game_make_models(game); game_reset(game);`** Start-up, in the order that works: window, level, sounds, models, reset.
- **`game->best = 0.0f;`** New. No best time yet. Set once, here, and never by a reset.
- **`game->paused = 0;`** New. The game starts running.

### `main.c`

- **`#include "game.h"`** Brings in `Game` and the three public functions.
- **`int main(void)`** Where the program starts.
- **`Game game;`** The one variable that holds the whole game.
- **`ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));`** Steps from the program's folder into `../engine`, where the assets and shaders are.
- **`game_start(&game);`** Opens and loads everything.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Unloads and closes.
- **`return 0;`** Ends the program with success.

---

## How to open the program in LLDB

A game that grabs the mouse is awkward to debug. When it stops at a breakpoint its window freezes, still holding the pointer. So, as in Week 20, make a **debug copy** that keeps its window hidden and leaves the mouse alone. You are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the week to a folder beside it, so that `../engine` and `../lib` still lead to the same places:

```
cp -R WEEK031 WEEK031dbg
cd WEEK031dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 31: Make It Yours");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The game still runs every frame.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o mod
lldb ./mod
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy, with the sound also turned off. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK031dbg` folder when you are done.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = mod`game_frame + 16 at game.c:779:17, address = 0x0000000100001314
(lldb) run
```

raylib prints its loading log, and then:

```
Process 76594 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001314 mod`game_frame(game=0x000000016fdfde70) at game.c:779:17
   776 	 */
   777 	static void game_frame(Game *game)
   778 	{
-> 779 	    game_update(game, game_dt());
    	                ^
   780 	    game_draw(game);
   781 	}
   782 	
Target 0: (mod) stopped.
```

Everything is loaded and `game_start` has finished. No frame has been drawn yet.

**2. Look at the three new fields.**

```
(lldb) frame variable game->played game->best game->paused
(float) game->played = 0
(float) game->best = 0
(int) game->paused = 0
(lldb) p sizeof(Game)
(unsigned long) 1912
```

All zero. `played` was zeroed by `game_reset_state`. `best` and `paused` were zeroed by the last two lines of `game_start`. The whole game is one variable of 1912 bytes. The three new fields are 12 of them.

**3. Let a second of frames go by.** Tell breakpoint 1 to ignore its next 60 hits:

```
(lldb) breakpoint modify --ignore-count 60 1
(lldb) continue
Process 76594 resuming
Process 76594 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001314 mod`game_frame(game=0x000000016fdfde70) at game.c:779:17
(lldb) frame variable game->played
(float) game->played = 1.07665765
```

(The source lines LLDB prints under each stop are left out from here on where they are the same as before.)

The clock is running: about a second.

**4. Ask the sprint function for the speed.** LLDB can call your functions for you:

```
(lldb) p player_pace()
(float) 4
```

4 meters a second: the walking speed. Nobody is holding Shift, because there is nobody at the keyboard of a hidden window. So `sprint` was 0 and the conditional operator gave `PLAYER_SPEED`. Ask LLDB what the other branch would give:

```
(lldb) p 4.0f * 1.75f
(float) 7
```

**5. Pause the game.** A hidden window has no keyboard, so set the flag that P would flip. Then let another second of frames go by:

```
(lldb) expr game->paused = 1
(int) $0 = 1
(lldb) breakpoint modify --ignore-count 60 1
(lldb) continue
Process 76594 resuming
Process 76594 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100001314 mod`game_frame(game=0x000000016fdfde70) at game.c:779:17
(lldb) frame variable game->played
(float) game->played = 1.07665765
```

> **Stop and predict:** 61 more frames ran. Why is the clock the same to the last digit?

`game_update` returned early on every one of them, so `game_play` was never called and nothing was added. The frames were still drawn. Now let it go again, and put everything back to the start:

```
(lldb) expr game->paused = 0
(int) $1 = 0
(lldb) expr game_reset(game)
```

**6. Check the radar's arithmetic.** You stand at (0, 0) again, facing forward. Ask where drone 0 and drone 6 land, on a radar whose middle is at (1480, 120):

```
(lldb) p game_radar_point(&game->player, game->drones[0].pos, (Vector2){ 1480.0f, 120.0f })
(Vector2)  (x = 1465, y = 95)
(lldb) p game_radar_point(&game->player, game->drones[6].pos, (Vector2){ 1480.0f, 120.0f })
(Vector2)  (x = 1542.5, y = 105)
```

Drone 0 is at (-3, -5): 3 m left is 15 pixels left, and 5 m ahead is 25 pixels up. Drone 6 is at (12.5, -3): 62.5 pixels right and 15 up.

**7. Turn a quarter turn.** 1.5707964 radians is 90 degrees:

```
(lldb) expr game->player.yaw = 1.5707964f
(float) $2 = 1.57079637
(lldb) p game_radar_point(&game->player, game->drones[6].pos, (Vector2){ 1480.0f, 120.0f })
(Vector2)  (x = 1465, y = 57.5)
(lldb) expr game->player.yaw = 0.0f
(float) $3 = 0
```

The drone has not moved. You turned. What was 12.5 m to your right is now 12.5 m ahead, so its dot is 62.5 pixels up, and 3 m to the left.

**8. Win the game, by hand.** You cannot collect three pieces in a hidden window. But `game_record` only reads two numbers. Set the clock to a time, and call it:

```
(lldb) expr game->played = 83.5f
(float) $4 = 83.5
(lldb) expr game_record(game)
(lldb) frame variable game->best
(float) game->best = 83.5
```

`best` was 0, which means "none yet". The first half of the test, `game->best <= 0.0f`, was true, so this run's 83.5 seconds became the best.

> **Stop and predict:** the next run takes 90.25 seconds. What will `best` be afterwards?

**9. A slower run.**

```
(lldb) expr game->played = 90.25f
(float) $5 = 90.25
(lldb) expr game_record(game)
(lldb) frame variable game->played game->best
(float) game->played = 90.25
(float) game->best = 83.5
(lldb) p game->played <= game->best
(bool) false
```

`best` did not move. Neither half of the test was true: there **is** a best, and 90.25 is not less than it. The last line is the test `game_hud_best` makes. It is false, so the win screen would say `Time: 90.2 s   Best: 83.5 s`.

**10. A faster run.**

```
(lldb) expr game->played = 71.0f
(float) $6 = 71
(lldb) expr game_record(game)
(lldb) frame variable game->played game->best
(float) game->played = 71
(float) game->best = 71
(lldb) p game->played <= game->best
(bool) true
```

71 is less than 83.5, so 71 is the new best. Now `played` **equals** `best`, the test is true, and the win screen would say `NEW BEST TIME: 71.0 s`. This is why `game_hud_best` uses `<=` and not `<`: after a record run the two numbers are equal.

**11. Press R, by hand.** Pretend the game was won, and call what R calls:

```
(lldb) expr game->won = 1
(int) $7 = 1
(lldb) expr game_reset(game)
(lldb) frame variable game->won game->played game->best
(int) game->won = 0
(float) game->played = 0
(float) game->best = 71
```

Three fields, three different fates. `won` went back to 0 and `played` went back to 0, because `game_reset_state` sets them. `best` is still 71, because nothing in a reset touches it. That one line you did **not** write is the whole of "remember the best time".

**12. See who draws the radar.** Set a breakpoint on the radar's arithmetic, run to it, and ask for the **backtrace**: the chain of calls that led here.

```
(lldb) breakpoint set --name game_radar_point
Breakpoint 2: where = mod`game_radar_point + 36 at game.c:557:40, address = 0x0000000100003860
(lldb) continue
Process 76594 resuming
Process 76594 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100003860 mod`game_radar_point(player=0x000000016fdfde70, spot=(x = -2.98849154, y = 1.39999998, z = -4.98081923), middle=(x = 1480, y = 120)) at game.c:557:40
   554 	 */
   555 	static Vector2 game_radar_point(const Player *player, Vector3 spot, Vector2 middle)
   556 	{
-> 557 	    Vector3 to = Vector3Subtract(spot, player->position);
    	                                       ^
   558 	    Vector3 ahead = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
   559 	    float scale = RADAR_SIZE / RADAR_RANGE;
   560 	    float x = middle.x + Vector3DotProduct(to, player_right(player)) * scale;
Target 0: (mod) stopped.
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x0000000100003860 mod`game_radar_point(player=0x000000016fdfde70, spot=(x = -2.98849154, y = 1.39999998, z = -4.98081923), middle=(x = 1480, y = 120)) at game.c:557:40
     frame #1: 0x00000001000037dc mod`game_radar_blip(player=0x000000016fdfde70, spot=(x = -2.98849154, y = 1.39999998, z = -4.98081923), middle=(x = 1480, y = 120), color=(r = '\xe6', g = ')', b = '7', a = '\xff')) at game.c:575:18
     frame #2: 0x0000000100003770 mod`game_radar(game=0x000000016fdfde70) at game.c:591:36
     frame #3: 0x00000001000034bc mod`game_hud_play(game=0x000000016fdfde70) at game.c:607:5
     frame #4: 0x0000000100003178 mod`game_hud_end(game=0x000000016fdfde70) at game.c:654:36
     frame #5: 0x000000010000210c mod`game_hud(game=0x000000016fdfde70) at game.c:743:5
     frame #6: 0x00000001000017f8 mod`game_draw(game=0x000000016fdfde70) at game.c:757:5
     frame #7: 0x0000000100001330 mod`game_frame(game=0x000000016fdfde70) at game.c:780:5
     frame #8: 0x00000001000012f4 mod`game_run(game=0x000000016fdfde70) at game.c:797:9
     frame #9: 0x0000000100001054 mod`main at main.c:23:5
     frame #10: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom up. macOS started `main`. `main` called `game_run` (line 23 of `main.c`). `game_run` called `game_frame`, which called `game_draw`, which called `game_hud`, and so on down to your new function. Nine of your functions deep, each one eight lines or fewer, and `game` is the same pointer everywhere, `0x000000016fdfde70`: there is only one game.

This is the map from Week 30, drawn by the machine. When you plan a mod and wonder "where does this get called from?", set a breakpoint and type `bt`.

**13. Stop the game and leave.**

```
(lldb) kill
Process 76594 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the game at once, and its hidden window with it.

You froze the clock with one flag, checked a radar by arithmetic, won three times without touching a key, and saw a best time live through a reset because of a line that was left out on purpose. The game is yours now. Nothing was hidden.

---

This is the end of the book. You started with one line that said your tools work, and you finish with a game you built, understand and can change.

Next: [Back to the start](../README.md).
