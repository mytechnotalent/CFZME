## Week 29

### Review answers

1. **Risk**, **feedback** and a **clear end**. The risk is a drone that drains your health while it is within 1.75 m. The feedback is the health bar and the score (and the yellow `GOD` tag). The clear end is `YOU WIN` or `GAME OVER` across the screen, with the world frozen behind it.
2. `health` changes by a small fraction on every frame a drone is touching: about 0.3667 at 60 frames a second. An `int` cannot hold a fraction; it would throw it away and lose a whole point each frame. `score` changes only at an event, the death of a drone, and always by a whole number, 100, so an `int` is the natural type.
3. The drain would be 22 per **frame**, not 22 per second. At 60 frames a second a full bar would be gone in under a tenth of a second. And the damage would depend on the frame rate: a faster Mac would kill you faster.
4. The drone stops at 1.5 m, which is **inside** the 1.75 m that hurts. So a drone that has reached you keeps hurting you until you shoot it or move away. If the numbers were the other way round, with the drone stopping outside the ring that hurts, a chasing drone could never touch a player who stood still, and the drones would be harmless.
5. The last step before zero usually goes past it, leaving a negative health. Negative health has no meaning, and the health bar's fill would be asked for a negative width. Setting it to exactly `0.0f` clamps it to the limit, so the bar is simply empty.
6. The **draw** half still runs in full, except for the shotgun, the crosshair and the play text. Of the **update** half, only `game_cheat` still runs; `game_move`, `game_use`, `game_pickups` and `game_combat` do not. The line that decides it is `if (game->won || game->lost) return;` in `game_update`.
7. `(int)(2.0f * 37.5)` = `(int)75.0` = 75 pixels. The back is 204 wide because the fill starts 2 pixels in from its left edge and a full fill is 200 wide, which leaves 2 pixels on the right as well: 2 + 200 + 2 = 204. That gives a dark border all round.
8. At x = (1600 - 488) / 2 = 556. The general formula is `(screen size - text size) / 2`: the leftover space, shared equally between the two sides.
9. It holds how many letters of the cheat have been typed so far: 0, 1 or 2. It is also the index, in the `keys` array, of the key the machine is waiting for. It is set back to 0 so that the cheat could be typed again, and above all so that it stays a legal index: left at 3, the next frame would read `keys[3]`, one past the end of the array.
10. Nothing. It stays at 2. `game_cheat` only asks whether the one key it is waiting for (here D) was pressed on this frame. It never finds out that an X was pressed, so it cannot react to it. The machine simply goes on waiting for a D.
11. It changes one thing: `game_hurt` returns on its first line, so drones can no longer drain health, and so the game can no longer be lost. It also shows the yellow `GOD` tag. It does not refill health, stop the drones chasing, open doors, collect pieces, change the score or win the game for you.
12. Because `Game game;` in `main` does not give the fields any value. A local variable starts with whatever bytes were in that memory. A field that the reset misses holds rubbish on the first frame: the game might start already lost, or `cheat_len` might be a huge number used as an array index. The reset is the one place where every changing value gets its start.

### Your Turn: worked solutions

**1. Easy: tougher drones.** In `game.c`:

```c
#define HURT_RATE 50.0f
```

A full bar lasts 100 / 50 = 2 seconds of contact, where it used to last about 4.5. You now have very little time to react once a drone reaches you.

**2. Easy: richer drones.** In `game.c`:

```c
#define DRONE_SCORE 250
```

There are 8 drones, so the highest score is 8 × 250 = 2000. `DRONE_SCORE` needs no `f` because it is added to `score`, which is an `int`. An `f` would make it a `float`, and the sum would have to be converted back to an `int` for no reason.

**3. Medium: a bar that changes colour.** Add this helper above `game_hud_status` in `game.c`:

```c
/**
 * @brief Pick the health bar's color: green, then yellow, then red.
 * @param health The player's health, from 0 to HEALTH_MAX.
 * @return The color to fill the bar with.
 */
static Color game_health_color(float health)
{
    if (health > 50.0f) return (Color){ 70, 200, 90, 255 };
    if (health > 25.0f) return (Color){ 240, 200, 60, 255 };
    return (Color){ 220, 70, 60, 255 };
}
```

and use it for the fill:

```c
    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, game_health_color(game->health));
```

The tests run from the top down, so the second one is only reached when health is 50 or less. The helper is made of guards, like `game_hurt`. Now the bar warns you twice: once by its length and once by its colour.

**4. Medium: a number on the bar.** Add one line to `game_hud_status`, after the fill:

```c
    DrawText(TextFormat("%d", (int)game->health), 100, 89, 14, RAYWHITE);
```

The fill must be drawn first and the number second. Things drawn later cover things drawn earlier, so a number drawn before the fill would be painted over by the red rectangle. `(int)` is needed because `%d` expects an `int` and `health` is a `float`. With this line `game_hud_status` has five lines, still within the limit of eight.

**5. Medium: play again.** Add this function above `game_update` in `game.c`:

```c
/**
 * @brief On the R key, once the game has ended, start a fresh game.
 * @param game The game to restart.
 * @return Nothing.
 */
static void game_restart(Game *game)
{
    if (!game->won && !game->lost) return;
    if (IsKeyPressed(KEY_R)) game_reset(game);
}
```

and call it from `game_update`:

```c
    game_cheat(game);
    game_restart(game);
    if (game->won || game->lost) return;
```

The call must go **above** the `return`. Below it, the function would never be reached once the game was over, which is the only time it is meant to work. To tell the player, add a line to `game_hud_end`:

```c
    if (game->won || game->lost) DrawText("Press R to play again", 20, 20, 24, RAYWHITE);
```

It goes where the play text was, which is free once the game has ended. `game_reset` loads nothing and opens nothing; it only writes numbers. That is why a restart is three lines.

**6. Hard: a strict cheat.**

```c
static void game_cheat(Game *game)
{
    const int keys[3] = { KEY_G, KEY_O, KEY_D };
    int key = GetKeyPressed();
    if (key == 0) return;
    game->cheat_len = (key == keys[game->cheat_len]) ? game->cheat_len + 1 : 0;
    if (game->cheat_len < 3) return;
    game->god = 1;
    game->cheat_len = 0;
}
```

`GetKeyPressed` answers "which key?". If no key went down on this frame it returns 0 and the function leaves. Otherwise the conditional operator from Week 20 does the whole machine in one line: the right key moves the state on by one, and any other key sends it to 0. The trace, printed by a test copy that pressed the six keys:

| Step | Key | `cheat_len` before | Waiting for | `cheat_len` after | `god` |
| ---- | --- | ------------------ | ----------- | ----------------- | ----- |
| 1 | G | 0 | G | 1 | 0 |
| 2 | O | 1 | O | 2 | 0 |
| 3 | X | 2 | D | 0 | 0 |
| 4 | G | 0 | G | 1 | 0 |
| 5 | O | 1 | O | 2 | 0 |
| 6 | D | 2 | D | 0 | 1 |

This time the X in step 3 does send the machine back to the start, and the second G and O are needed to climb back up.

Typing it while walking: it almost never works. Every press of W, A, S, D or E is a "wrong key" and resets the state. You have to stop, take your fingers off the movement keys, and type the three letters with nothing in between. There is a second surprise: `G G O D` fails. The second G is a wrong key in state 1, so the state goes to 0, not to 1, and the O that follows is wrong too. A strict machine suits a keypad. The forgiving one in the finished game suits a cheat typed in the middle of a fight.

**7. Game: surrounded.** In `drone.h`, with the other declarations:

```c
/**
 * @brief Count the living drones close enough to touch the player.
 * @param drones The drones.
 * @param count How many drones there are.
 * @param player The player position.
 * @return The number of drones within DRONE_TOUCH of the player.
 */
int drones_touching(const Drone drones[], int count, Vector3 player);
```

In `drone.c`:

```c
int drones_touching(const Drone drones[], int count, Vector3 player)
{
    int n = 0;
    for (int i = 0; i < count; i++) {
        if (drones[i].alive && Vector3Distance(drones[i].pos, player) < DRONE_TOUCH) n++;
    }
    return n;
}
```

In `game.c`:

```c
static void game_hurt(Game *game, float dt)
{
    if (game->god) return;
    int n = drones_touching(game->drones, game->drone_count, game->player.position);
    game->health -= HURT_RATE * (float)n * dt;
    if (game->health > 0.0f) return;
    game->health = 0.0f;
    game->lost = 1;
}
```

With no drone touching, `n` is 0, nothing is taken away, and the function leaves at the next line, so the old "no drone" guard is no longer needed. Standing still at the start, the two drones of room A now drain 44 a second between them: in a test copy the game was lost on frame 331, about 5.5 seconds in, where it used to be frame 467.

Better or worse? It makes being surrounded truly dangerous, which rewards shooting drones one at a time as they arrive and punishes waiting. It also makes the game harder and less forgiving for a new player, because two drones give you only a little over two seconds. One fair answer: keep it, but lower `HURT_RATE` a little to make up for it.
