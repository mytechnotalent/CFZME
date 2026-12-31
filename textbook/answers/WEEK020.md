## Week 20

### Review answers

1. A **model** (the shape and textures, in `door.glb`), a **state** (the `Door` struct: `center`, `along_x`, `open`, `target`), and a **rule** (a shut door is solid, in `doors_collide`).
2. `open` says where the door is **now**, from 0.0 (shut) to 1.0 (fully open). `target` says where it is **heading**: 0 or 1. Pressing E changes only `target`. `door_step` then moves `open` toward `target` a little each frame.
3. So that it can slide **inside** the wall and vanish when it is open. Its thickest part, the lock plate, is 0.375 m, still less than the wall's 0.5 m. A door thicker than the wall would stick out of both wall faces as it slid.
4. **Z-fighting** is the flicker you see when two faces lie in the same plane and the graphics card cannot decide which is in front. When a box is sunk through the one below, its faces stand 1/32 m in front of the lower box's faces, so no two faces share a plane. The part that overlaps is hidden inside solid metal.
5. `best_dist` starts at `DOOR_RANGE` so that a door only counts if it is closer than the reach; a door further away can never win. `best` starts at -1 because -1 is never a real index, so it can mean "no door found".
6. It protects against a long frame. If `dt * 4` were more than 1, the door would be moved by more than the whole remaining gap and would shoot past its target. With the limit, the most a single step can do is land exactly on the target.
7. Each frame it moves a fraction of the gap that is **left**. As the gap shrinks, the same fraction of it is a smaller distance, so the steps get smaller. That is easing.
8. `IsKeyPressed` is true on only the one frame when the key goes down, so one press gives one toggle. `IsKeyDown` is true on every frame the key is held, so holding E for a moment would flip the door many times.
9. The model is built with its width along X. Two doorways are in walls that run along Z, so for those the model is turned a quarter turn about the upright Y axis. `along_x` is 0 for those doors, which gives the angle 90.
10. It makes `../engine`, measured from the folder that holds the program, the working directory. The relative paths `assets/...` and `shaders/...` are then found there. Without it the program would look for those files inside `WEEK020`, find none, and show an empty dark window.

### Your Turn: worked solutions

**1. Easy: a longer reach.** In `door.h`:

```c
#define DOOR_RANGE 4.0f
```

The distance is measured from the eye (1.7 m up) to the door's center on the floor, so the reach along the floor is the square root of (4.0 × 4.0 - 1.7 × 1.7), which is about 3.6 m. With the original 2.6 it was about 1.97 m.

**2. Easy: a slow door.** In `door_step`:

```c
    door->open += (goal - door->open) * fminf(1.0f, dt * 1.0f);
```

The door opens **slower**. The fraction of the gap covered each frame is a quarter of what it was. At 60 frames a second it is now about 0.017 a frame, and the door needs about 41 frames, two thirds of a second, to pass the halfway mark, where it used to need about 10.

**3. Medium: no walking through half-open doors.** In `doors_collide`:

```c
        if (doors[i].open < 0.9f) box_push(door_box(doors[i]), pos, radius);
```

Now the door stays solid until it is nine tenths open. If you walk at it the moment you press E, you are held at the doorway for about half a second, until the slab has almost gone. It looks more correct, because you no longer pass through a slab that is still half across the opening. It feels slower. Which is better is a choice; many games pick the quick one.

**4. Medium: start with one door open.** The door between rooms A and B is the third row:

```c
    { { 0.0f, 0.0f, -6.25f }, 1, 1.0f, 1 },   // between rooms A and B
```

Both `open` and `target` must be 1. If you set only `open` to 1.0, the target is still 0, and the door slides **shut** as soon as the game starts. If you set only `target` to 1, the door starts shut and slides open by itself.

**5. Medium: say it on the HUD.** In `door.h`:

```c
/**
 * @brief Count the doors that are open or opening.
 * @param doors The doors.
 * @param count How many doors there are.
 * @return How many doors have a target of one.
 */
int doors_open_count(Door doors[], int count);
```

In `door.c`:

```c
int doors_open_count(Door doors[], int count)
{
    int open = 0;
    for (int i = 0; i < count; i++) {
        if (doors[i].target) open++;
    }
    return open;
}
```

In `game.c`, `game_hud` takes the game, and `game_draw` passes it:

```c
/**
 * @brief Draw the screen overlay: the controls hint and the open-door count.
 * @param game The game to read the doors from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    int open = doors_open_count(game->doors, game->door_count);
    DrawText("Mouse aim, WASD move, E for doors", 20, 20, 18, GRAY);
    DrawText(TextFormat("Doors open: %d", open), 20, 44, 18, RAYWHITE);
}
```

and in `game_draw` the call becomes `game_hud(game);`. Every body is still eight lines or fewer.

**6. Hard: a door that goes up.** In `door_slab_pos`:

```c
Vector3 door_slab_pos(Door door)
{
    float rise = door.open * DOOR_HEIGHT;
    return (Vector3){ door.center.x, DOOR_SLAB_Y + rise, door.center.z };
}
```

This is also the first use of `DOOR_HEIGHT`. The slab is 2.9375 m tall, but the wall above the doorway is only 4.0 - 3.0 = 1.0 m tall. So when the door is open, about two meters of slab stick up through the ceiling. The ceiling should hide that from inside the rooms, but the door has nowhere real to go. Two honest fixes: raise the walls so there is 3 m of wall above each doorway, or split the door into an upper and a lower leaf that each travel only half the height. This is why the game's doors slide sideways: the wall beside each doorway is long enough to hold the whole slab.

**7. Game: a bigger panel.** With the panel 2.0 m wide the row is:

```python
    ("Panel", (2.0, 2.25, 0.3125), (0.30, 0.31, 0.34)),
```

The border of slab at each side shrinks from 0.375 m to 0.25 m, and the coplanar check still passes. With the panel 0.25 m thick, the same as the slab:

```python
    ("Panel", (1.75, 2.25, 0.25), (0.30, 0.31, 0.34)),
```

the panel's front and back faces lie in exactly the same planes as the slab's. The three clay figures are still rendered, because the script checks only after them. Then `check_coplanar` prints

```
coplanar check: 3 boxes, 2 visible coplanar pairs
```

and stops the script with

```
Z-FIGHT: Slab / Panel axis 2 at 0.125; Slab / Panel axis 2 at -0.125
```

Axis 2 is Z: the front faces fight at Z = 0.125 and the back faces at Z = -0.125. The fourth figure is never made. That is the check doing its job: a door that would flicker never reaches the game.
