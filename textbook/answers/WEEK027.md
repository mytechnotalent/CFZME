## Week 27

### Review answers

1. Something **sets** it to a starting number of seconds, and then every frame the game **subtracts** `dt` from it, stopping at zero. While it is above zero the timer is running; at zero it is done.
2. Without the clamp a timer that is left alone keeps falling: after a minute it would read about -60. `weapon_ready` would still work, but the line `float reach = 0.42f - game->weapon.cooldown * 0.06f;` in `game_gun_pos` would go wrong: a cooldown of -60 gives a `reach` of 4.02 m, and the gun would be drawn four meters in front of the player. Stopping at zero makes the timer safe to use in arithmetic.
3. How alike their directions are. It is the cosine of the angle between them. +1 means they point exactly the same way, 0 means they are square to each other (90 degrees apart), and -1 means they point exactly opposite ways.
4. 0.6 × 1 + 0.8 × 0 = **0.6**. The other pair gives 0.8 × 1 + 0.6 × 0 = 0.8. So (0.6, 0.8) and (1, 0) are **less** alike: they are 53.13 degrees apart, and the other pair is 36.87 degrees apart.
5. `acos(0.95)` is about **18.2 degrees** (18.194872...). The dot product is largest, 1, when two directions are the same, and it gets smaller as they turn apart. So a bigger threshold only lets through directions that are closer to the aim: the cone is narrower. 0.99 is about 8 degrees; 0.5 is 60 degrees.
6. The dot product is the cosine of the angle only when **both** vectors have length 1. `aim` already has length 1. `to` has a length equal to the distance to the drone. Dividing it by `dist` normalizes it. Without that, the result would be the cosine multiplied by the distance, and a far drone would pass the test from almost any direction.
7. The **nearest** one. `drones_shoot` looks at every drone and keeps in `best` the index of the closest one that passes `drone_in_sight`. It starts `best` at -1, takes the first drone found, then replaces it only with a nearer one. After the loop it destroys that one drone, and only that one.
8. A wall is in the way. `drone_in_sight` also calls `world_blocks`, which tests the line from your eye to the drone against the 11 wall boxes. The line to drone 2 passes through the wall between rooms A and B for `t` from 0.48 to 0.52, and the line to drone 3 passes through the other one. The shot fires, the sound plays, and the HUD still reads `Drones: 8`.
9. `IsMouseButtonPressed` is true on only the one frame when the button goes down, so one click is one shot and the player must click again for the next. `IsMouseButtonDown` is true on every frame the button is held, so the gun would fire again by itself each time the cooldown ran out.
10. `float reach = 0.42f - game->weapon.cooldown * 0.06f;`. On the frame of the shot the cooldown jumps to 0.55, so `reach` drops at once from 0.42 m to 0.387 m: the kick. Then the cooldown counts down steadily, so `reach` climbs steadily back, and reaches 0.42 m exactly when the cooldown reaches 0 and the gun is ready again.

### Your Turn: worked solutions

**1. Easy: a faster gun.** In `weapon.h`:

```c
#define WEAPON_COOLDOWN 0.15f
```

1 / 0.15 is about 6.7, so the gun can fire six or seven times a second, if you can click that fast. The kick is smaller because the recoil is `cooldown * 0.06`, and the cooldown now starts at 0.15 and not 0.55. The gun is pulled back 0.15 × 0.06 = 0.009 m, under a centimeter, where it was 3.3 cm. The two effects share one timer, so changing the fire rate changes the kick.

**2. Easy: a long flash.** In `weapon.h`:

```c
#define WEAPON_MUZZLE 0.5f
```

A frame is about 0.0169 seconds, and 0.5 / 0.0169 is about 29.6. The flash is drawn on the frame of the shot and on every frame until the timer reaches zero: about **30 frames**, half a second. The ball now hangs at the end of the barrel for almost the whole 0.55 second cooldown, and it looks like a lamp, not a flash. A flash should be over almost before you see it. 0.06 is a good value.

**3. Medium: a sniper's cone.** In `drone.h`:

```c
#define DRONE_SHOOT_DOT 0.999f
```

```
python3 -c "import math; print(math.degrees(math.acos(0.999)))"
```

```
2.5625587331231388
```

The cone is now about 2.6 degrees. At 10 m its radius is 10 × tan(2.5626 degrees) = 10 × 0.04475 = **0.45 m**, where with 0.95 it was 3.29 m. You must put the crosshair almost exactly on the drone's center.

**4. Medium: an automatic shotgun.** In `game_fire`:

```c
    if (!IsMouseButtonDown(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
```

Hold the button and the gun fires once every 0.55 seconds, about 1.8 times a second, for as long as you hold it. The limit is in that same line: `!weapon_ready(&game->weapon)`. The button test is now true on every frame, so the cooldown is the only thing that says "not yet".

**5. Medium: show the cooldown.** In `game_hud_play`, one more line:

```c
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    int left = drones_alive(game->drones, game->drone_count);
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
    DrawText(weapon_ready(&game->weapon) ? "READY" : "WAIT", 20, 84, 22, RAYWHITE);
}
```

The body is five lines. The conditional operator picks one of two strings. This is the reason `weapon_ready` is its own function: the HUD can ask the question without firing the gun.

**6. Hard: the drone under the crosshair.** In `drone.c`, add a helper above `drones_shoot` and rewrite `drones_shoot`:

```c
/**
 * @brief Note one drone as the best hit so far if it is closer to the crosshair.
 * @param drones The drones.
 * @param i The drone to weigh.
 * @param from Where the shot starts.
 * @param aim The unit aim direction.
 * @param best The index of the best hit so far; may be set.
 * @param best_dot The dot product of the best hit so far; may be set.
 * @return Nothing.
 */
static void drone_weigh(const Drone drones[], int i, Vector3 from, Vector3 aim, int *best,
                        float *best_dot)
{
    Vector3 to = Vector3Normalize(Vector3Subtract(drones[i].pos, from));
    float dot = Vector3DotProduct(to, aim);
    if (dot <= *best_dot) return;
    *best_dot = dot;
    *best = i;
}

int drones_shoot(Drone drones[], int count, const Door doors[], int door_count, Vector3 from,
                 Vector3 aim)
{
    int best = -1;
    float best_dot = DRONE_SHOOT_DOT;
    for (int i = 0; i < count; i++) {
        if (drone_in_sight(&drones[i], doors, door_count, from, aim))
            drone_weigh(drones, i, from, aim, &best, &best_dot);
    }
    if (best >= 0) drones[best].alive = 0;
    return best;
}
```

`drone_in_sight` still decides which drones count at all. Only the way of choosing between them changes: a bigger dot product means a smaller angle from the aim. `best_dot` starts at `DRONE_SHOOT_DOT`, and every drone that passes `drone_in_sight` has a dot product above that, so the first one always wins at the start. In the LLDB test of Week 27a, step 11, the first shot now returns **2**, the far drone, and the second returns 3. Both drones hover 0.3 m below your eye, and from 8 m away that 0.3 m is a smaller angle than from 2 m away. So the far drone is closer to the crosshair.

**7. Game: a miss that costs nothing.** The cooldown belongs to the `weapon` module, so the new function goes there. In `weapon.h`:

```c
/**
 * @brief Set the cooldown to a wait of the caller's choosing.
 * @param weapon The shotgun.
 * @param seconds The seconds to wait before the next shot.
 * @return Nothing.
 */
void weapon_wait(Weapon *weapon, float seconds);
```

In `weapon.c`:

```c
void weapon_wait(Weapon *weapon, float seconds)
{
    weapon->cooldown = seconds;
}
```

In `game.c`, a constant near the top and two changed lines at the end of `game_fire`:

```c
/** The shorter wait after a shot that hit nothing, in seconds. */
#define MISS_COOLDOWN 0.2f
```

```c
static void game_fire(Game *game)
{
    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
    weapon_shoot(&game->weapon);
    PlaySound(game->sfx.shotgun);
    Vector3 aim = player_forward(&game->player);
    int hit = drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,
                           game->player.position, aim);
    if (hit < 0) weapon_wait(&game->weapon, MISS_COOLDOWN);
}
```

`weapon_shoot` still runs first, so the flash and the sound happen on every shot. Then, if `drones_shoot` returned -1, the cooldown is replaced by the shorter one. `game.c` could have written `game->weapon.cooldown = 0.2f;` directly, and it would compile. A function in the module that owns the field is better: every place that changes the cooldown is then in `weapon.c`, where you would look for it. Notice a side effect: a miss also has a smaller kick, because the recoil reads the same timer.
