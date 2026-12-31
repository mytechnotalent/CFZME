## Week 12

### Review answers

1. The three parts of the `position` (x, y and z), the `yaw` and the `pitch`. Five `float` values, 20 bytes.
2. The player faces **-Z**, and the player's right is **+X**. `player_forward` gives (0, 0, -1) and `player_right` gives (1, 0, 0).
3. Forward is (sin 90°, 0, -cos 90°) = **(1, 0, 0)**. Right is (cos 90°, 0, sin 90°) = **(0, 0, 1)**.
4. At a quarter turn (1.571 radians) the player would look exactly along +Y, which is also the camera's `up`. The camera could no longer tell which way is sideways. Past a quarter turn `cos(pitch)` goes negative and the flat part of the forward vector points behind the player, so the view would flip. A real neck cannot do it either. 1.3 radians (about 74.5 degrees) stays safely short.
5. The mouse delta is already a **distance** for this one frame: a long frame gives a bigger delta by itself. A key gives only "held" or "not held", so the code needs a speed, and a speed must be multiplied by the frame's time to give this frame's amount.
6. On a screen Y grows downward. Pushing the mouse away from you, to look up, gives a **negative** Y delta. Subtracting a negative number makes the pitch bigger, which is "look up".
7. `player_forward` includes the pitch. Its flat part is shrunk by `cos(pitch)`, so walking along it would be slower the more you look up or down. `flat` uses only the yaw, so it always has a length of 1 on the floor.
8. About **5.66 meters**, not 4. Each key takes its own full step, one along `flat` and one along `right`. The two are at right angles, so the real distance is the step times the square root of 2 (1.414). The engine does not normalize the move.
9. It captures the mouse: it hides the pointer and holds it in the window, so the mouse can keep moving in any direction. Without it the pointer would be visible and would stop at the edge of the screen, and then the delta would be 0 and you could turn no further that way.
10. Exactly **1 meter**, because the forward vector has a length of 1. The distance does not matter. The camera only uses the target to find the direction to look in.

### Your Turn: worked solutions

**1. Easy: a faster walk.** In `player.h`:

```c
#define PLAYER_SPEED 8.0f
```

The red cube's center is 8 m away, so you reach it in about 1 second, where it took about 2. (Its near face is 7 m away: a little less than a second.)

**2. Easy: a heavier mouse.** In `player.h`:

```c
#define PLAYER_MOUSE 0.001f
```

The view turns **less**: 100 pixels now give 0.1 radians (about 5.7 degrees), where they gave 0.25 radians (about 14.3 degrees). A full turn now needs about 6283 pixels of mouse movement, where it needed about 2513. Which is better is your choice. Most games let the player set it.

**3. Easy: a fifth landmark.** Three changes in `game.c`: the count, a new row of `MARK_SPOTS`, and a new row of `MARK_COLORS`.

```c
#define MARK_COUNT 5
```

```c
    { 8.0f, 1.0f, -8.0f },  // orange: ahead and to the right
```

```c
    { 255, 161, 0, 255 },  // orange
```

The cube is the same distance along +X as along -Z, so it is halfway between the two: at a yaw of **45 degrees**. If you change the count but forget a row, that row's values are all zero: a cube at (0, 0, 0), or a cube that is invisible because its alpha is 0.

**4. Medium: show the pitch.**

```c
static void game_hud_play(Game *game)
{
    Vector3 at = game->player.position;
    float yaw = game->player.yaw * RAD2DEG;
    float pitch = game->player.pitch * RAD2DEG;
    DrawText(TextFormat("X: %.1f   Z: %.1f   Yaw: %.0f deg   Pitch: %.0f deg", at.x, at.z, yaw, pitch), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, Esc to quit", 20, 54, 18, GRAY);
}
```

Looking up as far as you can, it stops at **74**. The limit is 1.3 radians, which is 74.48 degrees, and `%.0f` rounds that to 74. Looking down it stops at -74.

**5. Medium: a yaw that wraps.** Add `#include <math.h>` under `#include "game.h"` (after a blank line), and a small helper above `game_hud_play`:

```c
/**
 * @brief Fold any angle into the range from 0 up to 360 degrees.
 * @param degrees The angle to fold, in degrees.
 * @return The same direction as an angle from 0 up to 360.
 */
static float game_wrap_degrees(float degrees)
{
    float turn = fmodf(degrees, 360.0f);
    if (turn < 0.0f) turn += 360.0f;
    return turn;
}
```

Then, in `game_hud_play`:

```c
    float yaw = game_wrap_degrees(game->player.yaw * RAD2DEG);
```

`fmodf(765, 360)` is 45. `fmodf(-45, 360)` is -45, which is why the `if` adds 360 to give 315. `player.yaw` itself is not touched, so nothing else in the game changes. (A yaw of 359.6 will still show as `360`, because `%.0f` rounds.)

**6. Hard: fair diagonals.** In a copy of the folder, add one helper above `player_walk` in `player.c` and replace the body of `player_walk`:

```c
/**
 * @brief Read a pair of opposite keys as one number.
 * @param plus The key that counts as plus one.
 * @param minus The key that counts as minus one.
 * @return Plus one, minus one, or zero if both or neither are held.
 */
static float player_axis(int plus, int minus)
{
    return (float)IsKeyDown(plus) - (float)IsKeyDown(minus);
}

void player_walk(Player *player, float dt)
{
    Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
    Vector3 move = Vector3Scale(flat, player_axis(KEY_W, KEY_S));
    move = Vector3Add(move, Vector3Scale(player_right(player), player_axis(KEY_D, KEY_A)));
    if (Vector3Length(move) > 0.0f) player_step(player, Vector3Normalize(move), PLAYER_SPEED * dt);
}
```

`IsKeyDown` gives true or false, which become 1.0 or 0.0 as a `float`. So `player_axis(KEY_W, KEY_S)` is +1 for W, -1 for S and 0 for both or neither. `move` is the sum of the two scaled arrows. With W and D it is `flat` plus `right`, which has a length of 1.414. `Vector3Normalize` shrinks it to a length of 1, and the single `player_step` then moves exactly one step along it. The test for a length above zero matters: with no key held, `move` is (0, 0, 0), and an arrow of no length has no direction to keep.

**7. Game: a look-at test.** Add `#include <raymath.h>` under `#include "game.h"` (after a blank line). Add a test function, give `game_crosshair` a colour parameter, and choose the colour in `game_hud`:

```c
/**
 * @brief Say whether the player is looking almost straight at a spot.
 * @param game The game to read the player from.
 * @param spot The place to test.
 * @return One if the look is within about eight degrees of the spot, else zero.
 */
static int game_aims_at(Game *game, Vector3 spot)
{
    Vector3 to = Vector3Normalize(Vector3Subtract(spot, game->player.position));
    return Vector3DotProduct(to, player_forward(&game->player)) > 0.99f;
}
```

```c
static void game_crosshair(Color c)
{
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
}
```

```c
static void game_hud(Game *game)
{
    Color c = (Color){ 240, 240, 240, 230 };
    if (game_aims_at(game, MARK_SPOTS[0])) c = RED;
    game_crosshair(c);
    game_hud_play(game);
}
```

`Vector3Subtract(spot, position)` is the arrow from the eye to the cube's center, and `Vector3Normalize` makes its length 1. The **dot product** of two unit vectors is 1 when they point the same way, 0 when they are at right angles, and -1 when they are opposite. A value above 0.99 means the two are less than about 8 degrees apart. At the start the crosshair is already red: you face the red cube. A test like this is how the finished game decides whether a shot hits a drone.
