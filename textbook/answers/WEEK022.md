## Week 22

### Review answers

1. A **win condition** is the game's goal written as a test the computer can check. This game's has three tests, all true on the same frame: the E key was pressed (`IsKeyPressed(KEY_E)`), the player is within `EXIT_RANGE` (2.6 m) of `EXIT_SPOT`, and `items_taken` is not less than `item_count`.
2. A **flag** is a variable that holds only 0 or 1 and answers one yes-or-no question. `won` is an `int` because there is nothing between "not yet won" and "won". A `float` is for values that pass through everything in between, like a door's `open`.
3. Two boxes, **PLAYING** (`won == 0`) and **WON** (`won == 1`), with one arrow from the first to the second: E pressed at the pillar while holding 3 of 3 gears. A loop on PLAYING shows that E with fewer than 3 gears changes nothing. No arrow leaves WON. `game_reset` (through `game_reset_state`) is the arrow into PLAYING.
4. Because C does not zero a local variable. `Game game;` in `main` only sets memory aside; `game.won` holds whatever was left there. If it happened not to be 0, the game would start already won and frozen. `game_reset_state` writes the 0 so the start is certain.
5. `door_toggle_near` returns 1 if it toggled a door and 0 if no door was in reach. `game_use` puts the call inside an `if`. On a 1 it returns at once; on a 0 it goes on to `game_try_exit`.
6. Two long panels pushed through the column would cross in the middle. Both are 1.0 m tall and centered on the origin, so their top faces are both at Y = 0.5 and their bottom faces both at Y = -0.5, looking the same way and overlapping in a half-meter square. `check_coplanar` reports that as a z-fight and stops the build, even though the square is hidden inside the column. Four separate panels never overlap each other, so no pair shares a plane.
7. It is the last row of `WORLD_BOXES` in `world.c`: `{ 11.875f, -13.125f, 13.125f, -11.875f }`, a square 1.25 m on a side centered on (12.5, -12.5), the size of the pillar's base. It has been there since Week 19, put there by the `solid("exit pillar", ...)` line in `build_level.py`. `world_collide` already pushes the player out of every box in that table, so the pillar is solid with no new code.
8. A tint multiplies each channel (red, green, blue) of the surface's colour by the same channel of the tint, divided by 255. It can keep a channel or reduce it; it can never add light. On a dark surface the result is nearly black whatever the tint. On pale steel the result is a clear red or green, so the column is pale to carry the colour.
9. Drawing still happens, and Esc still closes the window. Walking and the doors sliding stop, because both are inside `game_move`, which `game_update` no longer reaches once `won` is 1.
10. `DrawText` needs the x of the text's **left edge**. To center the text you must know how wide it will be, so that half of the space left over can go on the left. `MeasureText` gives that width (344 pixels for `YOU WIN` at size 80) without drawing anything.

### Your Turn: worked solutions

**1. Easy: a longer reach.** In `game.c`:

```c
#define EXIT_RANGE 6.0f
```

The eye is only 0.2 m above `EXIT_SPOT`, so the reach along the floor is almost the whole 6.0 m. Room C is 12 m square with the pillar in its middle, so you can now win from nearly anywhere in the room. But not from the doorway. The doorways are 6.25 m from the pillar, which is just out of reach. And there is a second reason: within about 1.97 m of a doorway's center a door is in reach, and `game_use` tries the door first. Pressing E there shuts the door and never gets to `game_try_exit`.

**2. Easy: your own colours.** In `game_draw_exit`:

```c
    Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 170, 40, 255 };
```

Amber keeps the least of **blue**: 40 out of 255, about a sixth. It keeps all the red and two thirds of the green, and red plus some green makes orange-yellow.

With a locked colour of `(Color){ 255, 255, 255, 255 }` the tint is white, which keeps all of every channel. The locked pillar is drawn in its own colours: a pale blue-grey steel column with dark steel base, cap and panels, as in Figure 4. It no longer looks locked at all, which shows that the red came only from the tint.

**3. Medium: say how to leave.** A new function above `game_hud_end`:

```c
/**
 * @brief Draw the quit hint, centered under the win message.
 * @return Nothing.
 */
static void game_hud_quit(void)
{
    const char *text = "Press Esc to quit";
    int width = MeasureText(text, 24);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 + 60, 24, RAYWHITE);
}
```

and one more line in `game_hud_end`:

```c
static void game_hud_end(Game *game)
{
    if (game->won) game_hud_win();
    if (game->won) game_hud_quit();
    if (!game->won) game_hud_play(game);
}
```

The big message runs from y = 410 to y = 490. The hint starts at 900 / 2 + 60 = 510, twenty pixels below it. The width must be measured again, at the new size, because a different text at a different size has a different width.

**4. Medium: restart with R.** A new function above `game_update`:

```c
/**
 * @brief On the R key, put the whole game back to the start.
 * @param game The game to restart.
 * @return Nothing.
 */
static void game_restart(Game *game)
{
    if (IsKeyPressed(KEY_R)) game_reset(game);
}
```

and `game_update` calls it **first**:

```c
static void game_update(Game *game, float dt)
{
    game_restart(game);
    if (game->won) return;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
}
```

The call must come before the guard. If it came after `if (game->won) return;`, it would never run once the game was won, which is exactly when you most want it. `game_reset` puts the player, the doors and the gears back and, through `game_reset_state`, sets `won` to 0. The state machine now has an arrow from WON back to PLAYING, and one from PLAYING to itself.

**5. Medium: tell the player the exit is open.** A new function above `game_hud_play`:

```c
/**
 * @brief Say that the exit is open, once every piece is held.
 * @param game The game to read the inventory from.
 * @return Nothing.
 */
static void game_hud_open(Game *game)
{
    if (items_taken(game->items, game->item_count) < game->item_count) return;
    DrawText("The exit is open", 20, 80, 18, (Color){ 60, 255, 150, 255 });
}
```

and a fourth line in `game_hud_play`:

```c
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);
    game_hud_open(game);
}
```

The guard clause is the same test as in `game_try_exit`. The message is worked out fresh each frame from the inventory, like the pillar's colour, so it appears on the frame you take the third gear.

**6. Hard: time the run.** In `game.h`, a new field at the end of the struct:

```c
    float time;            // Seconds played so far in this run.
```

In `game.c`:

```c
static void game_reset_state(Game *game)
{
    game->won = 0;
    game->time = 0.0f;
}
```

```c
static void game_update(Game *game, float dt)
{
    if (game->won) return;
    game->time += dt;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
}
```

```c
/**
 * @brief Draw the time the run took, centered above the win message.
 * @param game The game to read the time from.
 * @return Nothing.
 */
static void game_hud_time(Game *game)
{
    const char *text = TextFormat("Time: %.1f s", game->time);
    int width = MeasureText(text, 32);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 100, 32, RAYWHITE);
}
```

and in `game_hud_end`, one more line: `if (game->won) game_hud_time(game);`.

The clock stops by itself because the adding line is **below** the guard. Once `won` is 1, `game_update` returns before it reaches `game->time += dt;`, so the time stays at the value it had on the winning frame. No "stop the clock" code is needed. `%.1f` prints a `float` with one digit after the point. Every body is still eight lines or fewer.

**7. Game: two crossed panels.** The third stage of the table becomes:

```python
    (
        ("PanelX", (0.0, 0.0, 0.0), (1.125, 1.0, 0.5), DARK),
        ("PanelZ", (0.0, 0.0, 0.0), (0.5, 1.0, 1.125), DARK),
    ),
```

All three clay figures are rendered, because the script checks only after them. (The copy writes into the same `img` folder, so it replaces Figures 1 to 3. Run the real `exit_figs.py` again afterwards to put them back.) The third figure looks just like the real Figure 3 from outside: each long panel sticks out 0.0625 m at both ends. Then `check_coplanar` prints

```
coplanar check: 5 boxes, 2 visible coplanar pairs
```

and stops the script with

```
Z-FIGHT: PanelX / PanelZ axis 1 at 0.5; PanelX / PanelZ axis 1 at -0.5
```

Five boxes: the column, the base, the cap and the two long panels. Axis 1 is Y. The two panels' top faces are both at Y = 0.5 and their bottom faces both at Y = -0.5, and the panels cross in the middle, so each pair of faces overlaps. The fourth figure is never made. From outside you could not see the problem, which is why an automatic check is better than looking.
