## Week 11

### Review answers

1. **X** points to your right, **Y** points up, and **Z** points toward you, out of the screen. One unit is one meter. Forward, into the screen, is minus Z.
2. A **point**: a place, where something is. Or a **direction**: an arrow that says which way, and how far, to go. The three floats are the same; the meaning is up to you.
3. The arrow that leads **from `a` to `b`**. The place you are going comes first. Its length is the distance between the two points.
4. A vector with a length of exactly 1. It carries a direction and nothing else. `Vector3Normalize` makes one by dividing every component by the vector's length.
5. The arrow from the camera to the target is (0 - 0, 0.5 - 4, 0 - 12) = (0, -3.5, -12). Its length is the square root of 0 × 0 + 3.5 × 3.5 + 12 × 12 = 0 + 12.25 + 144 = 156.25, and the square root of 156.25 is 12.5.
6. `DEG2RAD` is π / 180. Multiplying an angle in degrees by it gives the same angle in radians, which is what `sinf` and `cosf` expect. Without it the number of degrees is read as radians: `sinf(90.0f)` gives 0.893997 and not 1. The program still builds and runs, and the camera lands in the wrong place.
7. Because the angle is measured from the **+Z** axis, swinging toward **+X**. At an angle of 0 the camera must be straight toward you: all on Z and nothing on X. cos(0) is 1 and sin(0) is 0, so `cosf` belongs on Z and `sinf` on X. At 90 degrees they have traded places and the camera is straight to the right.
8. `position`: where the camera is. `target`: the point it looks at, which lands in the middle of the screen. `up`: which way is up for the picture. `fovy`: how wide an angle it sees from bottom to top, in degrees. `projection`: perspective (far things smaller) or orthographic (distance does not change size).
9. A perspective camera sees a pyramid-shaped piece of the world. The slice of it that fills the screen gets taller with distance. The cube's real size never changes, so a far cube takes up a smaller share of a taller slice. Twice as far away, it is drawn half as big.
10. After `EndMode3D` positions are **pixels** again, so the text stays at the same place on the screen while the camera moves. And the depth test is off, so what is drawn last lies on top: nothing in the 3D world can cover the text.

### Your Turn: worked solutions

**1. Easy: a telescope and a fisheye.** In `game_camera`:

```c
    camera.fovy = 30.0f;
```

With 30 the scene looks much **bigger**: the cubes and the ball fill the middle of the window and the edges of the grid run off both sides. The camera sees a narrower slice of the world and stretches it over the same 900 pixels. With `110.0f` the scene looks much **smaller**: the whole 16 m grid fits in the window with room to spare, and the cubes are tiny.

The HUD does not change because the camera has not **moved**. `angle`, `height` and `distance` are the same, so `game_eye` gives the same point, the same range and the same look direction. The field of view is how wide the lens is, not where it is.

**2. Easy: a new starting place.**

```c
static void game_reset(Game *game)
{
    game->angle = 45.0f;
    game->height = 6.0f;
    game->distance = 10.0f;
}
```

x = sin(45°) × 10 = 0.7071 × 10 = 7.07. y is the height, 6. z = cos(45°) × 10 = 7.07. The HUD reads `camera (7.07, 6.00, 7.07)`, and the window opens on the view of Figure 2. The range is the length of (-7.07, -5.5, -7.07): the square root of 50 + 30.25 + 50 = 130.25, which is 11.41.

**3. Medium: a fourth size.** Half of 0.25 is 0.125, another binary fraction:

```c
static void game_draw_sizes(void)
{
    game_draw_cube(1.5f, -2.0f, 1.0f, ORANGE);
    game_draw_cube(3.0f, -2.0f, 0.5f, PURPLE);
    game_draw_cube(4.0f, -2.0f, 0.25f, PINK);
    game_draw_cube(4.5f, -2.0f, 0.125f, LIME);
}
```

Its center is at a height of 0.125 / 2 = 0.0625 m. You never type that number: `game_draw_cube` works it out with `size / 2.0f`. `LIME` is one of raylib's ready-made colors; any color will do.

**4. Medium: check the circle.** Two more lines in `game_hud_camera`, which brings its body to seven lines:

```c
static void game_hud_camera(Vector3 eye)
{
    Vector3 to = Vector3Subtract(SCENE_CENTER, eye);
    Vector3 look = Vector3Normalize(to);
    Vector3 flat = { eye.x, 0.0f, eye.z };
    DrawText(TextFormat("camera (%.2f, %.2f, %.2f)", eye.x, eye.y, eye.z), 20, 68, 18, RAYWHITE);
    DrawText(TextFormat("range %.2f m", Vector3Length(to)), 20, 92, 18, RAYWHITE);
    DrawText(TextFormat("look (%.2f, %.2f, %.2f)", look.x, look.y, look.z), 20, 116, 18, RAYWHITE);
    DrawText(TextFormat("flat %.2f m", Vector3Length(flat)), 20, 140, 18, RAYWHITE);
}
```

It always matches `distance`, whatever the angle and whatever the height. `flat` is (sin × distance, 0, cos × distance). Its length is the distance times the square root of sin × sin + cos × cos, and that square root is always 1. Raising the camera changes `range`, which includes the height. It does not change `flat`, which leaves the height out.

**5. Medium: a camera that flies itself.** One more line in `game_update`, which brings its body to seven lines:

```c
static void game_update(Game *game, float dt)
{
    game->angle += game_axis(KEY_LEFT, KEY_RIGHT) * ORBIT_TURN * dt;
    game->angle += 16.0f * dt;
    game->height += game_axis(KEY_DOWN, KEY_UP) * ORBIT_LIFT * dt;
    game->distance += game_axis(KEY_Z, KEY_X) * ORBIT_ZOOM * dt;
    game->angle = game_wrap(game->angle);
    game->height = game_clamp(game->height, ORBIT_LOW, ORBIT_HIGH);
    game->distance = game_clamp(game->distance, ORBIT_NEAR, ORBIT_FAR);
}
```

With no key held the angle grows by 16 degrees a second, so one trip round takes 360 / 16 = 22.5 seconds. The two changes simply add up. Hold **Left** and the angle changes by -64 + 16 = -48 degrees a second: the camera goes backwards, a little slower than before. Hold **Right** and it is 64 + 16 = 80 degrees a second. No key makes it stand still. The new line must come before the `game_wrap` line, so the angle is still wrapped after it.

**6. Hard: switch perspective off.** In `game_camera`:

```c
    camera.fovy = 12.0f;
    camera.projection = CAMERA_ORTHOGRAPHIC;
```

Two things change. The four blue cubes are now drawn the **same size**: the far one is as big as the near one, and they overlap each other in a column up the screen. And the grid lines that run away from you are now **parallel**: the grid is a plain rectangle, as wide at the back as at the front.

The scene looks flat because an orthographic camera does not divide by depth. The piece of the world it sees is a box, not a pyramid, so its slice is the same height near and far (12 m here, from `fovy`). The shrinking of far things was your eye's main clue to distance, and it is gone. The depth buffer still works, so near things still hide far ones. Put both lines back when you are done.

**7. Game: stand in the scene.** A small helper builds the look arrow, and `game_camera` uses it:

```c
/**
 * @brief Work out the flat direction the camera faces from the angle.
 * @param game The game to read.
 * @return A vector of length one pointing where the camera looks.
 */
static Vector3 game_look(const Game *game)
{
    float turn = game->angle * DEG2RAD;
    return (Vector3){ sinf(turn), 0.0f, -cosf(turn) };
}

static Camera3D game_camera(const Game *game)
{
    Camera3D camera = { 0 };
    camera.position = (Vector3){ 0.0f, 1.7f, 6.0f };
    camera.target = Vector3Add(camera.position, game_look(game));
    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
    camera.fovy = 70.0f;
    camera.projection = CAMERA_PERSPECTIVE;
    return camera;
}
```

Put `game_look` above `game_camera`. You now stand at the edge of the scene at eye height, looking across the cubes from their own level, and Left and Right turn your head. The grid's horizon is in the middle of the window, because the look arrow has 0 on Y: you look dead level.

The minus sign is there because **forward is minus Z**. At an angle of 0, sin is 0 and cos is 1, so the arrow is (0, 0, -1): one meter straight into the screen, toward the scene. Without the minus it would be (0, 0, +1) and you would start with your back to everything.

Point + arrow = the point one meter in front of the eye. That is `camera.target = Vector3Add(player->position, look);` from the finished game's `player_camera`, and it is where Week 12 begins.

One thing is now out of date: the HUD still calls `game_eye`, so its `camera`, `range` and `look` lines describe the old orbit camera and not the one you are looking through. Up, Down, Z and X still change `height` and `distance`, but this camera no longer reads them.
