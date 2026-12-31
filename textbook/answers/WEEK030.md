## Week 30

### Review answers

1. A **module** is one job kept in one pair of files: a `.h` that says what the module offers and a `.c` that does the work. The engine has ten modules (`box`, `door`, `drone`, `effects`, `game`, `item`, `player`, `sfx`, `weapon`, `world`), plus `main.c`, which has no header. That is 11 `.c` files and 10 `.h` files.
2. `game` includes eight of the engine's headers; every other module includes two at most. It is the right shape because all the knowledge of how the parts fit together is then in one file. The small modules stay simple, know nothing about each other or about the `Game` struct, and can be read, tested and changed one at a time.
3. `game_move` in `game.c` does it. It calls `player_walk`, which moves the player with no idea that walls exist, and then calls `world_collide` and `doors_collide`, which push the player's position back out of anything solid. The hub joins two modules that do not know about each other.
4. One. It is the local variable `Game game;` in `main`. A local variable in C is not set to zero; it starts with whatever bytes were in that memory. So `game_start` must fill every one of the 23 fields before the first frame reads them: `sfx_load` fills `sfx`, `game_make_models` fills the six models, and `game_reset` fills the rest.
5. `game_start` runs once, `game_run` runs once, and `game_stop` runs once. Inside `game_run`, the private function `game_frame` runs about sixty times a second until the window is closed.
6. `if (game->won || game->lost) return;`, the second line of `game_update`. Everything below it changes the state of play, so returning there freezes the game. `game_cheat` is above it so that the keyboard is still watched in every state. (After a win or a loss the cheat can no longer change anything you can see.)
7. Because the collision calls may move the player back. If the distance were measured before them, walking into a wall would still count as walking, and the footstep sound would play while you stood pressed against it. Measured after, the distance is how far you really got.
8. It clears the **depth buffer**, and only that: colour writing is switched off for the clear, so the picture stays. The **depth test** then has nothing from the room to compare with, so no wall can hide the gun, while the gun's near parts still hide its far parts. Without it, the barrel would be cut off by, and seem to poke into, any wall you stood close to.
9. About 361: the level is 1, four doors of 3 meshes are 12, three gears of 10 meshes are 30, the exit is 7, eight drone bodies of 30 meshes are 240, thirty-two rotors of 2 meshes are 64, and the gun is 7. The drones cause most of them: 304 of the 361, which is 84%.
10. Any three of the limits in Part 14. For example: you cannot play again without quitting (change `game_update` in `game.c` to call `game_reset` on a key); a drone can hurt you through a wall (change `drones_touch` in `drone.c`); drones find no way to you from another room (change `drone_heading`); shots pass through crates (change `world_blocks` in `world.c`); drones pass through each other (change `drone_fly`).

### Your Turn: worked solutions

**1. Easy: run the map.** From the first block of the output:

```
module      .c   .h  funcs  static  longest  includes
drone      177  106     11       6        8  door.h world.h
game       674   75     47      44        8  door.h drone.h effects.h item.h player.h sfx.h weapon.h world.h
weapon      46   54      5       1        2  -
```

`game` has the most functions: 47. `weapon` has the shortest longest-function: 2 lines. `drone` includes `door.h` and `world.h`.

**2. Easy: map an older week.** `python3 module_map.py ../WEEK020` prints:

```
module      .c   .h  funcs  static  longest  includes
box         44   33      2       1        8  -
door       122   80      9       4        6  box.h
game       230   48     19      16        6  door.h player.h world.h
main        25    0      1       0        6  game.h
player      90   80      8       2        8  -
world      243   57     14       8        8  box.h
```

```
total: 6 .c files, 754 lines of .c, 298 lines of .h, 1052 in all
functions: 53, of which 31 static
```

In Week 20 `game.c` had 19 functions; now it has 47. The modules `item`, `sfx`, `drone`, `weapon` and `effects` did not exist yet. `player` has exactly the same counts as in the finished engine. The others that already existed (`box`, `door`, `world`) each gained a function or two later, when shots had to be stopped by walls and doors and when the props needed their metalness put right. Even so, most of the growth went into the hub.

**3. Medium: draw a call tree.**

```
drones_update
+- drone_fly                 (once for each living drone)
   +- drone_chase
   |  +- drone_heading
   |     +- drone_clear      (only while sliding)
   |        +- world_collide
   +- world_collide
   |  +- box_push            (31 times, once for each box)
   |     +- box_resolve      (only if the drone is inside the grown box)
   +- doors_collide
   |  +- door_box            (for each door less than half open)
   |  +- box_push
   |     +- box_resolve
   +- drone_notice
```

The longest chain from `main` to `box_resolve` goes through the sliding test:

```
main -> game_run -> game_frame -> game_update -> game_combat
     -> drones_update -> drone_fly -> drone_chase -> drone_heading
     -> drone_clear -> world_collide -> box_push -> box_resolve
```

That is thirteen functions deep. The chain for the player, through `game_move`, is eight deep.

**4. Medium: show the frame rate.** In the copy's `game.c`:

```c
static void game_hud_status(Game *game)
{
    DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });
    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
    DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
    DrawFPS(20, 120);
    if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });
}
```

Five lines, so the house rule still holds. A small number, close to 60, appears under the health bar. With `SetTargetFPS(30)` the number reads close to 30. The game does not run slower: the drones fly at the same 1.3 m a second and you walk at the same 4 m a second, because every movement is multiplied by `dt`, and `dt` is now twice as big. What changes is the smoothness. Turning with the mouse looks jerky, because the picture is new only 30 times a second.

**5. Medium: no touching through walls.** `world_blocks(from, to)` in `world.c` returns 1 if a wall crosses the line between two points. It is public, and `drone.c` already includes `world.h`. Change the body of `drones_touch`:

```c
int drones_touch(const Drone drones[], int count, Vector3 player)
{
    for (int i = 0; i < count; i++) {
        if (!drones[i].alive || Vector3Distance(drones[i].pos, player) >= DRONE_TOUCH) continue;
        if (!world_blocks(drones[i].pos, player)) return i;
    }
    return -1;
}
```

`continue` skips to the next drone. Only a drone that is alive and near reaches the second test, so the walls are checked as little as possible. The header does not change. Run the test of limit 4 again: with drone 2 at (-3, 1.4, -7.25), the player at (-3, 1.7, -5.65) and no other drone near, the answer is now -1. A shut door does not need the same test, because a door is 0.5 m thick like a wall, but if you want one, `doors_block` answers it; you would have to pass the doors in.

**6. Hard: play again.** `game_reset` already puts every piece of state back to its start. It only needs to be called. Add one small function above `game_update`:

```c
/**
 * @brief On the R key, start a fresh game, but only once this one is over.
 * @param game The game to restart.
 * @return Nothing.
 */
static void game_restart(Game *game)
{
    if (!game->won && !game->lost) return;
    if (IsKeyPressed(KEY_R)) game_reset(game);
}
```

and call it from `game_update`, above the line that freezes the game:

```c
static void game_update(Game *game, float dt)
{
    game_cheat(game);
    game_restart(game);
    if (game->won || game->lost) return;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
}
```

`game_update` is now 7 lines. The call must be above the `return`, or it would never run when it is needed. `game_reset` does not reload any file: the models, sounds and level stay loaded, which is why restarting is instant. To tell the player, add a line of text such as "Press R to play again" in `game_hud_win` and `game_hud_lost`; each has room for it.

**7. Game: a crowd hurts more.** Add one public function to the drone module. In `drone.h`:

```c
/**
 * @brief Count the living drones close enough to touch the player.
 * @param drones The drones.
 * @param count How many drones there are.
 * @param player The player position.
 * @return How many are touching.
 */
int drones_touching(const Drone drones[], int count, Vector3 player);
```

In `drone.c`, below `drones_touch`:

```c
int drones_touching(const Drone drones[], int count, Vector3 player)
{
    int n = 0;
    for (int i = 0; i < count; i++)
        n += drones_touch(&drones[i], 1, player) == 0;
    return n;
}
```

`&drones[i]` with a count of 1 asks `drones_touch` about one drone: the answer is 0 ("number 0 of my one drone is touching") or -1. The comparison `== 0` is 1 or 0, so adding it up counts the touches. The rule for "touching" stays written in one place. Then change `game_hurt` in `game.c`:

```c
static void game_hurt(Game *game, float dt)
{
    if (game->god) return;
    int near = drones_touching(game->drones, game->drone_count, game->player.position);
    game->health -= HURT_RATE * dt * (float)near;
    if (game->health > 0.0f) return;
    game->health = 0.0f;
    game->lost = 1;
}
```

With no drone near, `near` is 0 and nothing is taken away, so the old second guard is not needed. Two drones on you now cost 44 health a second.
