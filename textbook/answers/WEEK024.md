## Week 24

### Review answers

1. A **quadcopter** is a flying machine lifted by four spinning rotors, one at each corner of a square, with the body in the middle. The body of this one has 30 parts: 6 in the middle (hull, lid, puck, belly, camera ball, lens) and 6 at each of the 4 corners (boom, motor, bell, LED, leg, foot). The four rotors are a separate model.
2. `MOTOR_OFF` is how far each motor sits from the hull's center along X, and also along Z: 0.4375 m. `sx` and `sz` are each +1 or -1. The motor's X is `sx * MOTOR_OFF` and its Z is `sz * MOTOR_OFF`. The four pairs of signs give the four corners (±0.4375, ±0.4375).
3. It means building in a way that makes the symmetry certain. One function, `drone_corner`, builds a corner from two signs, and it is called four times. All four corners come from the same numbers, so they cannot differ. Placing copies by eye is never exactly right, and the eye is good at spotting a shape that is nearly but not quite symmetric.
4. A new Blender cylinder has its axis along Blender's Z. In this project Y is up. A quarter turn about X (`math.pi / 2.0` radians, 90 degrees) tips the axis from Z onto Y, so the cylinder stands up. Without it every cylinder would lie on its side.
5. `add_boom` makes a box 0.625 long lying along X, centered halfway out to the motor, and then sets `rotation_euler` to turn it 45 degrees about the upright Y axis. The sign of the turn is `-sx * sz`. Opposite corners, such as (+X, +Z) and (-X, -Z), have the same product `sx * sz`, so they get the same angle. That is right, because those two booms lie along the same diagonal line.
6. First, the game draws a whole model with one position and one turn, so the only way to spin the rotors while the body stays still is to make them a model of their own. Second, all four rotors are the same, so one `rotor.glb` can be drawn four times, the way one `door.glb` is drawn in four doorways.
7. The blade bar is only 1/64 m thick. A 1/64 m bevel on its top edge and another on its bottom edge would need 2/64 m of height, twice what the bar has. With 1/256 m, the two edges together take 1/128 m, half the thickness, and a flat strip is left between them. A bevel must be much smaller than the thinnest part it touches.
8. It sets a custom property on the object: a note that says the object already has a good UV map of its own. `uv_box` in `build_level.py` reads it with `obj.get("own_uv")` and returns at once, so the primitive's own UV map is not overwritten.
9. `uv_box` chooses which way to project from the face's normal in the object's **own** space, but takes the corner positions in **world** space. `add_cyl` turns the cylinder a quarter turn about X, so the two spaces disagree. For a flat end, the texture is laid along world Y, but every corner of that face has the same world Y. So every corner gets the same V, and one thin line of the picture is dragged across the whole face as streaks.
10. `i & 1` gives 0, 1, 0, 1: the right-hand bit of `i`. `i & 2` gives 0, 0, 2, 2: the left-hand bit, kept in its place. Zero counts as false and anything else as true, so the two tests give the sign pairs (-1, -1), (+1, -1), (-1, +1), (+1, +1): each corner exactly once.

### Your Turn: worked solutions

**1. Easy: lift the drone.** In `game.c`:

```c
static const Vector3 VIEW_SPOT = { 0.0f, 1.7f, -3.0f };
```

The drone's center is now level with your eye, so you see it edge-on. You cannot see the top of the hull at all: its top face is at 1.7 + 0.0625 = 1.7625 m, which is above your eye at 1.7 m. The lid, the puck and the tops of the bells are hidden for the same reason. What you can see is everything below the center: the belly, the camera ball, the LEDs, the legs and the feet. This is the height to check the underside from.

**2. Easy: rotors along the booms.** In `game.h`:

```c
#define VIEW_ROTOR_TURN -45.0f
```

Each bar now lies **along** its boom, pointing at the hull, where before it lay across. The angle is `VIEW_ROTOR_TURN * sx * sz`. With -45 that is `-45 * sx * sz`, the very same angle `add_boom` gives the boom, so the bar and the boom line up. With +45 the bar was a quarter turn away from that, square across the boom.

**3. Medium: a floating rotor.** In `game.h`:

```c
#define VIEW_ROTOR_Y 0.25f
```

All four rotors hang in the air above their motors, touching nothing. The rotor's center is now 0.25 above the drone's center. The hub is 0.046875 tall, so its bottom is at 0.25 - 0.0234375 = 0.2265625. The bell's top is at 0.140625. The gap is 0.2265625 - 0.140625 = 0.0859375 m, a little under 9 cm. The right value, 0.1640625, makes that gap exactly zero.

**4. Medium: count the parts.** Add `from collections import Counter` to the imports at the top of the copy, and add this function:

```python
def count_parts() -> None:
    """Print how many parts of the drone use each material.

    Returns:
        None.
    """
    bl.clear_scene()
    bp.build_drone(clay_materials())
    print("COUNT", Counter(obj.data.materials[0].name for obj in meshes()))
```

Call it from `main`. It prints:

```
COUNT Counter({'Claymotor': 15, 'Claygear': 9, 'Clayprop': 5, 'Clayshell': 1})
```

15 + 9 + 5 + 1 = 30. The black `motor` material covers half the drone: the lid, the belly, the camera ball, 4 booms, 4 legs and 4 feet. `gear` is the puck, 4 bells and 4 LEDs. `prop` is 4 motors and the lens. `shell` is the hull alone.

**5. Medium: one loop or two.** Near the top of `game.c`, under `VIEW_SPOT`:

```c
/** The two sides a corner can be on along an axis. */
static const float SIGNS[2] = { -1.0f, 1.0f };
```

And in `game_draw_drone`:

```c
static void game_draw_drone(Game *game)
{
    DrawModelEx(game->drone, VIEW_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);
    for (int x = 0; x < 2; x++) {
        for (int z = 0; z < 2; z++)
            game_draw_rotor(game, SIGNS[x], SIGNS[z]);
    }
}
```

The body is 5 lines, inside the eight-line rule. It draws the same four rotors. The two-loop version says what it means more plainly and matches the Python. The one-loop version is shorter and needs no array. Both are fine; a team picks one and uses it everywhere.

**6. Hard: longer arms.** With `MOTOR_OFF` = 0.625, `mid` is 0.3125. Measure along the diagonal from the hull's center:

| Point | Distance along the diagonal |
| ----- | --------------------------- |
| The boom's center | 0.3125 × 1.4142 = 0.4419 m |
| The boom's inner end | 0.4419 - 0.3125 = 0.1294 m |
| The boom's outer end | 0.4419 + 0.3125 = 0.7544 m |
| The motor's center | 0.625 × 1.4142 = 0.8839 m |
| The motor's nearest side | 0.8839 - 0.078125 = 0.8058 m |

The boom's outer end (0.7544) stops short of the motor's side (0.8058). There would be a gap of about 0.05 m, 5 cm, between each boom and its motor: four motors floating free of the body. The inner end (0.1294) is still inside the hull, whose radius is 0.25, so that end is fine.

The lesson is that the boom's length, 0.625, depends on `MOTOR_OFF`, but nothing in the code says so. To be safe the length should be worked out from `MOTOR_OFF`. The other number that would have to change is `VIEW_MOTOR_OFF` in `game.h`. If it stayed at 0.4375, the rotors would be drawn over the booms and not over the motors.

**7. Game: a red eye and a rotor guard.** Add these two functions to a copy of the script and call them from `main`:

```python
def red_eye() -> None:
    """Render the drone from below with a red lens.

    Returns:
        None.
    """
    bl.clear_scene()
    mats = bp.prop_materials()
    bp.build_drone(mats)
    bpy.data.objects["Lens"].data.materials[0] = mats["eye"]
    bl.bevel_all()
    bl.uv_all()
    studio(REACH, False)
    shot(20, BELOW)


def guarded_rotor() -> None:
    """Render a rotor with a guard ring round it.

    Returns:
        None.
    """
    bl.clear_scene()
    mats = bp.prop_materials()
    bp.build_rotor(mats)
    bp.add_ring("Guard", (0.0, 0.0, 0.0), 0.3125, 0.015625, mats["motor"])
    bl.bevel_all(width=ROTOR_BEVEL)
    bl.uv_all()
    studio(ROTOR_REACH, True)
    shot(21, ROTOR_AT)
```

In `red_eye`, `data.materials[0]` is the lens's first material slot. Setting it replaces the grey steel with the red painted metal of the `"eye"` key. The render from below shows a small red disc at the tip of the black camera ball. `studio` is called with `False`, so there is no floor in the way of the camera.

In `guarded_rotor`, the render shows the blade bar and its gold hub inside a thin black ring.

The blade bar is 0.5625 long, so each tip is 0.5625 ÷ 2 = 0.28125 m from the center. A ring with a smaller `major` radius would cut through the blades. With `major` = 0.3125 and `minor` = 0.015625, the inside of the tube is at 0.3125 - 0.015625 = 0.296875 m, which clears the tips by 1/64 m.
