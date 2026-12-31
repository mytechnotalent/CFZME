## Week 31

### Review answers

1. **Copy** the engine once, **change** one thing, **build** it with no warnings, **play** it, **measure** a number, then **keep** the change (commit) or **undo** it (restore). Step 2 says "one thing" so that when something breaks, or the game feels different, there is only one change that can be the cause.
2. `git status` lists the files that changed since the last commit. `git diff` shows the lines that changed inside them. `git commit` saves a snapshot of the files that `git add` put on the list, with a message. `git restore FILE` throws away your changes to a file and puts it back the way the last commit had it.
3. A line starting with `-` was in the old file and has been taken away. A line starting with `+` is in the new file and has been added. A changed line shows as one of each.
4. The red bar was drawn `2.0f * health` pixels wide, on a dark background 204 pixels wide. The `2.0f` secretly meant "200 pixels divided by 100 health", so it was only right while `HEALTH_MAX` was 100. At 200 health the bar was 400 pixels wide and ran across the score. The fix is to draw `200.0f * game->health / HEALTH_MAX` pixels: the fraction of health left, times the width of the bar.
5. `drones_init` counts the rows of the table and writes that many drones into the array it is given. The array in `Game` has room for only `DRONE_MAX`, which is 8. C does not check, so the ninth drone is written into the memory after the array, and the first thing there is `drone_count`. The bits of the new row's X, 12.5, read as an `int`, are a number over a billion. The loop then runs on with that as its limit, writing through memory until it reaches memory the program does not own, and macOS stops it with a bus error.
6. `player_walk` already had seven lines, and the test for Shift would have made it nine, which breaks the eight-line rule. Working out the speed is also a job of its own, so it gets its own name. It is not in `player.h` because it is `static`: only `player.c` calls it, and a header is for the functions other files may call.
7. A field in `Game` to keep the value; a start value in `game_reset_state` (or in `game_start`, if it must live through a reset); a line in the update that changes it; and a line in a HUD function that draws it.
8. Once the game is won, lost or paused, `game_update` returns early and the line is never reached. So the clock stops by itself, with no extra code.
9. The clock adds up the `dt` that `game_dt` gives, and `game_dt` holds it to `FRAME_MAX`, 0.05 seconds. The second frame's `GetFrameTime()` includes all of the loading, but only a twentieth of a second of it gets through.
10. `game_reset_state` runs every time the player presses R, and the best time must live through that. `game_start` runs once. It still has to be set somewhere, because `Game game;` in `main` is a local variable and C does not clear it.
11. A paused game returns at that line. If `game_pause` came after it, the P key would never be read while paused, and the game could not be started again.
12. On the screen, y grows downward. Something further ahead must be higher up the radar, which means a smaller y.

### Your Turn: worked solutions

**1. Easy: a faster sprint.** In `player.h`:

```c
#define PLAYER_SPRINT 2.5f
```

`make` builds nothing. Its rule lists only the `.c` files, and no `.c` file is newer than the program. Run `make clean` and then `make` (or use `./build.sh`, which always rebuilds). You now run at 4.0 times 2.5, which is 10 meters each second. That is 0.167 m a frame, still far less than a wall's thickness, so the walls still hold.

**2. Easy: whole seconds.** In `game_hud_time`, change `%.1f` to `%.0f`:

```c
    DrawText(TextFormat("Time: %.0f", game->played), 20, 114, 22, RAYWHITE);
```

The `1` and the `0` say how many digits follow the decimal point. With 0, the point goes too. The number is rounded, not cut: 67.4 shows as `67` and 59.96 shows as `60`.

**3. Medium: name the door's number.** In `door.h`, after `DOOR_RANGE`:

```c
/** How fast a door eases toward its target; bigger is quicker. */
#define DOOR_RATE 4.0f
```

In `door_step`, in `door.c`:

```c
    door->open += (goal - door->open) * fminf(1.0f, dt * DOOR_RATE);
```

Build and play: the doors move exactly as before. Commit it:

```
git add .
git commit -m "Name the door rate; no change in behaviour"
```

With `DOOR_RATE` at `2.0f` a door can be walked through after 0.35 seconds, where it was 0.18, and looks fully open after 2.27 seconds, where it was 1.12. Whether you like it is your call. Remember that a slower door also holds the drones back for longer.

**4. Medium: ten drones.** In `drone.h`:

```c
#define DRONE_MAX 10
```

In `drone.c`, at the end of `DRONE_START`:

```c
    { 12.5f, DRONE_FLY_Y, -9.5f },   // room C, guarding the exit
    { 12.5f, DRONE_FLY_Y, -15.5f },  // room C, mirrored behind it
```

The HUD says `Pieces: 0 / 3   Drones: 10`. The highest score is 10 times 100, which is 1000. Do both changes before you build. With the rows and without the new `DRONE_MAX`, the program crashes while loading, as Part 3 shows.

**5. Medium: no shooting on the run.** The test for Shift moves into a public function, so that `game.c` can ask it too. In `player.h`:

```c
/**
 * @brief Ask whether a Shift key is held, so the player is sprinting.
 * @return One while sprinting, else zero.
 */
int player_sprinting(void);
```

In `player.c`, above `player_pace`, which now uses it:

```c
int player_sprinting(void)
{
    return IsKeyDown(KEY_LEFT_SHIFT) || IsKeyDown(KEY_RIGHT_SHIFT);
}

/**
 * @brief Give the player's speed this frame: faster while Shift is held.
 * @return The speed, in meters each second.
 */
static float player_pace(void)
{
    return player_sprinting() ? PLAYER_SPEED * PLAYER_SPRINT : PLAYER_SPEED;
}
```

In `game_fire`, in `game.c`, one new first line:

```c
    if (player_sprinting()) return;
    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
```

`game_fire` goes from seven lines to eight, so it is now full. `player_pace` shrinks from two lines to one. There is still only one place in the program that knows which keys mean "sprint". This builds with no warnings and passes `check_standard.py`.

**6. Hard: gears on the radar.** In `game.c`, above `game_radar`:

```c
/**
 * @brief Mark every piece still to be collected on the radar, in gold.
 * @param game The game to read the player and the pieces from.
 * @param middle The middle of the radar on the screen.
 * @return Nothing.
 */
static void game_radar_items(Game *game, Vector2 middle)
{
    for (int i = 0; i < game->item_count; i++) {
        if (!game->items[i].taken) game_radar_blip(&game->player, game->items[i].pos, middle, GOLD);
    }
}
```

In `game_radar`, one new line after the white dot:

```c
    game_radar_items(game, middle);
```

`game_radar` goes from six lines to seven. The call comes before the drone loop on purpose: what is drawn later is drawn on top, and a drone matters more than a gear. `!game->items[i].taken` is the same test `game_draw_items` makes, so a piece leaves the radar the moment it leaves the room. This builds with no warnings and passes `check_standard.py`.

**7. Game: minutes and seconds.** In `game_hud_time`:

```c
static void game_hud_time(Game *game)
{
    int min = (int)(game->played / 60.0f);
    float sec = game->played - 60.0f * (float)min;
    DrawText(TextFormat("Time: %d:%04.1f", min, sec), 20, 114, 22, RAYWHITE);
}
```

`(int)` cuts off the part after the decimal point, so 67.4 divided by 60 gives 1 whole minute. Taking 60 away for each minute leaves 7.4 seconds. In `%04.1f`, the `.1` asks for one decimal, the `4` asks for at least four characters in all (`07.4` is four), and the `0` says to fill the gap with zeros, not spaces. Tested values: 7.4 shows as `0:07.4`, 67.4 as `1:07.4`, and 600 as `10:00.0`.

One flaw is left for you: 59.96 shows as `0:60.0`, because the seconds are rounded for display after the minutes were worked out. To cure it, round the time to tenths first, and split it into minutes and seconds afterwards.
