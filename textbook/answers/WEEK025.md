## Week 25

### Review answers

1. `pos` (where the drone is), `spin` (how far its rotors have turned, in degrees), `alive` (1 while it flies), `slide` (which way to slide round something) and `dodge` (seconds of sliding left). There is no speed because every drone flies at the same speed, so it is the `#define` `DRONE_SPEED`. `slide` is used only while `dodge` is above 0. The rest of the time the drone works its direction out fresh every frame.
2. Subtract the **drone's** position from the **player's**: target minus self. That gives the arrow from the drone to the player. The other way round gives the arrow pointing away, and the drone would flee.
3. Normalizing makes the arrow's length exactly 1, so only the direction is left. Then `DRONE_SPEED * dt` sets the length of the step. Without it a far-away drone would take a huge step and a near one a tiny step, and a drone 5.8 m away would land on the player in one frame.
4. A drone advances only while it is more than `DRONE_STANDOFF`, 1.5 m, from the player along the floor. Without the rule the drone would fly on until it sat on top of the player, and its model would swallow the first-person camera so that the screen filled with drone.
5. The drone moves in steps of about 0.0217 m. On its last moving frame it is a little more than 1.5 m away, so it takes one more whole step, and that step lands it just inside 1.5 m. Then the test fails and it stops. It can stop anywhere from 1.478 m to 1.5 m. In the measured run it stopped at 1.493 m.
6. The line `drone->pos.y = DRONE_FLY_Y + 0.0625f * sinf(drone->spin * DEG2RAD * 0.125f);`. `sinf` of an angle that keeps growing swings between -1 and +1; it is scaled to ±0.0625 m and added to 1.4 m. All eight bob in step because the angle comes from `spin`, and every drone starts with `spin` at 0 and adds the same amount each frame.
7. No. In `drone_fly`, `world_collide(&drone->pos, DRONE_RADIUS)` pushes each drone out of walls, crates, pedestals and the exit pillar, and `doors_collide(doors, door_count, &drone->pos, DRONE_RADIUS)` pushes it out of every door less than half open. They are the same two calls that hold the player out, with a radius of 0.75 m.
8. `drone_notice` compares where the drone tried to go with where the collisions left it. If the dot product of the push and the step (both of length 1) is below `DRONE_HEAD_ON`, the push was straight back. The drone then picks the direction along the face that leans toward the player, and flies it. It stops sliding as soon as `drone_clear` finds nothing 0.3 m ahead toward the player, or after 3 seconds of sliding. It still cannot plan a route: with no pathfinding, you see some drones going to and fro beside a crate, and others waiting at shut doors.
9. It is the angle the rotor is drawn at. `sx * sz` is +1 for the two motors at opposite corners (-,-) and (+,+), and -1 for the other two. So two rotors are drawn at `+spin` and two at `-spin`: neighbouring rotors turn opposite ways, as on a real quadcopter.
10. It gives `sx`, from the ones bit of `i`: -1 for `i` = 0, +1 for `i` = 1, -1 for `i` = 2, +1 for `i` = 3. (`(i & 2) ? 1.0f : -1.0f` gives `sz` from the twos bit: -1, -1, +1, +1.)

### Your Turn: worked solutions

**1. Easy: faster drones.** In `drone.h`:

```c
#define DRONE_SPEED 3.0f
```

At 3.0 m/s the drones reach you in under two seconds, but you walk at 4.0 m/s, so you can still pull away: the gap grows by 1 m every second you walk. At `5.0f` the drones are faster than you. Wherever you walk, the gap shrinks by 1 m a second until they are at their standoff again. The only thing that still stops them is a shut door or a wall. The rule to remember: an enemy you are meant to be able to escape must be slower than `PLAYER_SPEED`.

**2. Easy: bring back the bug.** In `drone.h`:

```c
#define DRONE_STANDOFF 0.0f
```

The test `Vector3Length(to) > 0.0f` is now true almost always, so the drones never hold. They fly on until they are at your own x and z, a little below your eye. The two drones of room A arrive together and sit inside each other, and their hulls, booms and rotors fill the view from very close. They also jitter: each frame a drone steps 0.02 m toward a target it is already nearly on top of, overshoots, and steps back. You can no longer see the room properly. That is what the standoff rule prevents.

**3. Medium: a slower, deeper bob.** The size of the bob is the number in front of `sinf`: change `0.0625f` to `0.25f`. The time for one bob comes from the last number. `spin` grows 1440 degrees a second, and one bob needs 360 degrees of sine. For one bob in 4 seconds the sine's angle must grow 90 degrees a second, and 90 / 1440 = 0.0625:

```c
    drone->pos.y = DRONE_FLY_Y + 0.25f * sinf(drone->spin * DEG2RAD * 0.0625f);
```

The drone now swings between 1.15 m and 1.65 m, and at the top of each swing it is almost level with your eye.

**4. Medium: "DRONE CLOSE".** In `game.c`, above `game_hud_play`:

```c
/**
 * @brief Warn in red while a drone is close enough to touch the player.
 * @param game The game to read the drones and the player from.
 * @return Nothing.
 */
static void game_hud_warn(Game *game)
{
    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
    DrawText("DRONE CLOSE", 20, 80, 24, (Color){ 220, 70, 60, 255 });
}
```

and one more line at the end of `game_hud_play`:

```c
    game_hud_warn(game);
```

The test is `< 0`, not "is it zero", because `drones_touch` returns an **index**, and index 0 is a real drone. Standing still at the start, the warning appears when drones 0 and 1 arrive, about three and a half seconds in. `game_hud_play` now has five lines, still within eight.

**5. Medium: out of step.** In `drones_init`:

```c
        drones[i].spin = (float)i * 360.0f;
```

The bob's angle is `spin * 0.125`, so each drone starts 45 degrees further round the sine than the one before it, and eight drones are spread evenly over one whole bob. Starting at a multiple of 360 has a nice side effect: a rotor that has turned a whole number of times looks exactly as it did at 0, so the rotors themselves start as before.

**6. Hard: drones that keep apart.** In `drone.c`, above `drones_init`:

```c
/** How far apart two drones try to stay, in meters. */
#define DRONE_SPACE 1.5f

/**
 * @brief Push one drone straight away from another that is too close.
 * @param drone The drone to move.
 * @param other The drone to keep clear of.
 * @return Nothing.
 */
static void drone_shove(Drone *drone, const Drone *other)
{
    Vector3 away = { drone->pos.x - other->pos.x, 0.0f, drone->pos.z - other->pos.z };
    float dist = sqrtf(away.x * away.x + away.z * away.z);
    if (dist >= DRONE_SPACE || dist < 0.001f) return;
    drone->pos.x += away.x / dist * (DRONE_SPACE - dist);
    drone->pos.z += away.z / dist * (DRONE_SPACE - dist);
}

/**
 * @brief Keep one drone clear of every other living drone.
 * @param drones The drones.
 * @param count How many drones there are.
 * @param i The index of the drone to move.
 * @return Nothing.
 */
static void drone_spread(Drone drones[], int count, int i)
{
    for (int j = 0; j < count; j++) {
        if (j != i && drones[j].alive) drone_shove(&drones[i], &drones[j]);
    }
}
```

and in `drones_update` the loop gets braces and one more line, before the drone flies:

```c
    for (int i = 0; i < count; i++) {
        if (!drones[i].alive) continue;
        drone_spread(drones, count, i);
        drone_fly(&drones[i], doors, door_count, target, dt);
    }
```

`away` is self minus other: the arrow pointing **away** from the other drone, the opposite of a chase. It is normalized by dividing by `dist`, and the step is `DRONE_SPACE - dist`, exactly the amount the two overlap. `j != i` stops a drone from being compared with itself. The test `dist < 0.001f` guards the division: two drones at the very same point have no "away" direction, so they are left alone that frame. The call goes before `drone_fly`, so that a drone shoved into a wall is put back outside it by `world_collide` in the same frame. The function is now six lines.

**7. Game: a drone that faces you.** Above `game_draw_rotor`:

```c
/**
 * @brief Give the angle, in degrees, that turns a drone to face the player.
 * @param game The game to read the player from.
 * @param drone The drone to turn.
 * @return The angle about Y, in degrees.
 */
static float game_drone_angle(Game *game, Drone drone)
{
    float x = game->player.position.x - drone.pos.x;
    float z = game->player.position.z - drone.pos.z;
    return atan2f(x, z) * RAD2DEG;
}
```

and in `game_draw_drone` the body is drawn with that angle in place of `0.0f`:

```c
    DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, game_drone_angle(game, drone),
                (Vector3){ 1, 1, 1 }, WHITE);
```

The arrow is target minus self again. `atan2f(x, z)` is the angle that turns the model's own +Z side toward the player.

Now the rotors. `game_draw_rotor` still puts them at `sx * DRONE_MOTOR_OFF` along the **world's** X and Z. The body has turned and the motors have turned with it, but the rotors have not. So the four rotors stay in a square that never turns, while the motors swing round underneath them. They only line up when the angle is a multiple of 90 degrees. The rest of the time the rotors hang in the air beside the motors.

To fix it, turn each rotor's offset by the same angle before adding it to the drone's position. With `a` the angle in radians and (`ox`, `oz`) the offset:

```
   x = ox * cosf(a) + oz * sinf(a)
   z = oz * cosf(a) - ox * sinf(a)
```

There is one more cost. A drone that turns can point a boom straight at a wall. A rotor tip is then 0.4375 × 1.414 + 0.28125 = 0.90 m from the center, which is more than `DRONE_RADIUS`, 0.75. The blades would poke into the wall. The fixed heading of the finished game is what lets 0.75 be enough.
