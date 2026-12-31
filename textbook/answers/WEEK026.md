## Week 26

### Review answers

1. A **viewmodel** is a model drawn fixed to the camera: it stays at the same place on the screen whatever the player does. A drone has a place of its own in the world, kept in a `Drone` struct, and it slides across the screen when you turn. The gun has no stored place at all. Its point is worked out from the eye every frame and then forgotten.
2. `Receiver`, `Barrel`, `Tube`, `Forend`, `Guard`, `Grip` and `Stock`. The forend, the grip and the stock are wood (`Wood062`). The other four are steel (`MetalPlates004`).
3. A bevel cuts into both sides of an edge. The gun's parts are only a few centimeters across: on the 0.04 m magazine tube a 1/64 m bevel takes 0.03125 m of the face and leaves 0.00875 m, so the square bar turns into a round rod. A 1/256 m bevel takes 0.0078125 m and leaves about four fifths of the face flat. A door is 2.5 m wide, so 1/64 m is a hairline on it.
4. `own_uv` is a note on a Blender object that says "this object already has a good UV map; leave it alone". `uv_box` returns at once when it finds the note. `add_cyl`, `add_ring` and `add_ball` set it, because Blender wraps a picture round a curved shape better than a flat projection can. The gun is made only with `bl.add_box`, which does not set it, so every part of the gun gets the same straight-on projection as the walls.
5. `p = eye + 0.42 * f + 0.16 * r - 0.22 * u`: from the eye, 0.42 m forward, 0.16 m right and 0.22 m down.
6. `r` is the cross product of `f` and straight up, (0, 1, 0), which works out to `(-f.z, 0, f.x)`. When the player looks up or down, `f.x` and `f.z` shrink, so that arrow is shorter than 1. It is normalized so that "0.16 to the right" is really 0.16 m, and so that the matrix does not shrink the gun sideways.
7. Column 1 is `r` times the scale: where the model's +X goes. Column 2 is `u` times the scale: where its +Y goes. Column 3 is `-f` times the scale: where its +Z goes. Column 4 is `p`: where its origin goes. The `f` terms carry a minus sign because the gun was built pointing down **-Z**. Its +Z is its back, so +Z must point backward, along `-f`, for the barrel to point forward.
8. The gun is drawn last because the clear forgets only what was drawn before it. A wall drawn after the gun would be compared with the gun's distances and could cover it. Without the clear, any part of the gun further away than a wall in front of it would be thrown away: the muzzle is 1.07 m ahead of the eye and a wall can be 0.35 m away, so most of the gun would vanish into the wall (Figure 10).
9. `rlClearScreenBuffers` clears colours and depths together. With the colour mask shut, the colours cannot be touched, so the picture of the world stays and only the depths are erased (Figure 12 shows what happens without the mask). The depth test is left on so that the gun's own parts hide each other by distance: the receiver hides the end of the tube.
10. Next week it is `0.42f - game->weapon.cooldown * 0.06f`: after a shot the gun is pulled back toward the eye and eases forward again as the cooldown runs out. That is the kick. It is not there yet because `weapon` and its cooldown timer belong to Week 27. With no shot there is no kick, so this week the kick is taken as zero.

### Your Turn: worked solutions

**1. Easy: a left-handed gun.** In `game_gun_pos`:

```c
    p = Vector3Add(p, Vector3Scale(r, -0.16f));
```

The gun moves to the lower **left** of the screen, as far left of the middle as it was right of it. In Part 6 the origin landed 245 pixels right of the middle, at pixel 1045. Now it lands 245 pixels left, at pixel 555. The gun is not mirrored: it is the same gun, turned the same way, moved across. Only the point `p` changed, not the matrix's first three columns.

**2. Easy: a bigger gun.** In `game_gun_place`:

```c
    float s = 1.5f;
```

The scale grows the model **away from its origin**, and the origin is the middle of the receiver, which is still put at `p`. So the receiver gets fatter but its middle stays at the same pixel. The muzzle was 0.76 × 0.85 = 0.646 m in front of `p`; now it is 0.76 × 1.5 = 1.14 m in front, which is 1.56 m from the eye. The back of the stock is 0.45 × 1.5 = 0.675 m **behind** `p`, which is 0.255 m behind the eye itself, so the back of the gun is now behind you and is never drawn.

**3. Medium: show me the wood.** With

```c
    float reach = 0.7f;
```

the gun looks smaller and sits higher and further left on the screen, and a long brown block appears at the bottom, nearer to you than the steel: the **stock**. A thing that is further from the eye is drawn nearer the middle of the screen, because its 0.16 m to the right and 0.22 m down are a smaller share of a wider view. At 0.42 m the stock and the grip were just below the bottom edge; at 0.7 m they have moved up into the picture. There is no single right answer for the three numbers. Whatever you choose, the distance from the eye to `p` is the square root of the sum of the three squares.

**4. Medium: saw the gun off.**

```c
    rlColorMask(false, false, false, false);
    // rlClearScreenBuffers();
    rlColorMask(true, true, true, true);
```

Against a wall you have made Figure 10: everything past the wall's face is gone and only the back of the receiver is left. In the open, with nothing within a meter, the gun looks as it did before. The clear only matters when something in the world is nearer than some part of the gun. The gun's own parts are right either way, because the depth test is on either way.

**5. Medium: a gun that bobs.**

```c
static Vector3 game_gun_pos(Game *game, Vector3 f)
{
    Camera3D cam = player_camera(&game->player);
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
    float reach = 0.42f;
    float bob = 0.01f * sinf(game->step_walked * 3.5f);
    Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));
    p = Vector3Add(p, Vector3Scale(r, 0.16f));
    return Vector3Add(p, Vector3Scale(u, -0.22f + bob));
}
```

That is eight lines, the most the rule allows. `sinf` is declared in `math.h`, which `raymath.h` already includes. `step_walked` grows only while you move and is set back to 0 every 1.8 m, so `step_walked * 3.5` runs from 0 to 6.3, very nearly one full turn of the sine (2 × pi is 6.28). The gun rises and falls 1 cm once for each footstep. When you stand still, `step_walked` stops changing, so `bob` stops changing, and the gun holds still wherever it was.

**6. Hard: lower the gun at a wall.** In `game.c`, above `game_gun_pos`:

```c
/**
 * @brief Give how far below the eye to hang the gun: lower at a wall.
 * @param game The game holding the player.
 * @param f The camera's forward axis.
 * @return The offset along up, in meters.
 */
static float game_gun_drop(Game *game, Vector3 f)
{
    Vector3 tip = Vector3Add(game->player.position, Vector3Scale(f, 1.07f));
    Vector3 out = tip;
    world_collide(&out, 0.01f);
    return Vector3Distance(tip, out) > 0.0f ? -0.34f : -0.22f;
}
```

and the last line of `game_gun_pos` becomes

```c
    return Vector3Add(p, Vector3Scale(u, game_gun_drop(game, f)));
```

`tip` is where the muzzle is. `world_collide` moves a point only if it is inside (or within 0.01 m of) a wall, a crate or a pedestal, so a copy that moved means the muzzle is inside something. The gun then hangs 0.12 m lower. It is still drawn whole, because the depth clear is still there. It jumps down all at once; easing it down over a few frames would need a little state, such as a float in `Game`. Shut doors are not counted: they are not part of `world_collide`.

**7. Game: a front sight.** The barrel's top is at y = 0.035 + 0.025 = 0.06 and its front is at z = -0.76. A sight 0.01 m wide, 0.025 m tall and 0.02 m long, sunk 0.005 m into the barrel and set back from the muzzle:

```python
    ("Sight", (0.0, 0.0675, -0.72), (0.01, 0.025, 0.02), DARK, True),
```

Its bottom is at 0.0675 - 0.0125 = 0.055, inside the barrel, and its top is at 0.08. The script renders one more figure, and the check prints

```
coplanar check: 8 boxes, 0 visible coplanar pairs
```

Now slide it forward so its front face is level with the muzzle. Its center must be at z = -0.76 + 0.01 = -0.75:

```python
    ("Sight", (0.0, 0.0675, -0.75), (0.01, 0.025, 0.02), DARK, True),
```

The clay figures are still rendered, because the script checks only after them. Then the check prints

```
coplanar check: 8 boxes, 1 visible coplanar pairs
```

and stops the script with

```
Z-FIGHT: Barrel / Sight axis 2 at -0.76
```

Axis 2 is Z. The sight's front face and the barrel's front face now lie in the same plane, look the same way, and overlap where the sight is sunk into the barrel. The two textured figures are never made. Set a part back from an edge, or let it stick out past it, but never leave it exactly level.
