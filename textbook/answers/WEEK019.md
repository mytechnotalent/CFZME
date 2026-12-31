## Week 19

### Review answers

1. **Collision detection** (is the player inside something solid?) and **collision response** (where should they be instead?). `box_push` does the detection: it grows the box and tests the center against its four edges. `box_resolve` does the response: it moves the center to the nearest edge.
2. Speed: 31 boxes at 60 frames a second is 1,860 cheap tests a second, where 18,866 triangles would be over a million harder ones. And feel: most of the triangles are trim, beams and rounded edges that nobody should catch a foot on. A few plain rectangles are faster **and** nicer to walk against. (A third good answer: 31 rows fit in 496 bytes inside the program.)
3. The low X edge, the low Z edge, the high X edge and the high Z edge. The struct holds them in that order: `min_x`, `min_z`, `max_x`, `max_z`. Every row of `WORLD_BOXES` relies on that order.
4. A pedestal (0.75 m tall) or a crate stack (1.5 m) stops the player as if it reached the ceiling. The piece of wall above each doorway, which starts 3 m up, is left out of the table altogether.
5. The grown box is the solid box made bigger by the player's radius on every side. If the center is outside the grown box, every point of the circle is outside the solid box along its flat faces. So the code can forget the circle and test one point, which takes four comparisons.
6. `box_resolve` leaves the center **exactly on** an edge of the grown box. With `<=` and `>=`, a center on an edge counts as outside, so on the next frame `box_push` returns at once. With `<` and `>` the same center would count as inside, and the code would "resolve" it again every frame for nothing.
7. `px` is the distance from the center to the nearer of the two X edges of the grown box, and `pz` is the distance to the nearer of the two Z edges. They are the depths along each axis. If `px` is smaller, the function sets X to the nearer X edge; if not (and on a tie), it sets Z to the nearer Z edge. Only one of the two is changed.
8. Because `box_resolve` changes only one coordinate. A slanted step has a part into the wall and a part along it. The push-out takes back the part into the wall. Nothing takes back the part along it, so the player keeps moving along the wall.
9. The visible wall is cut 1.25 m each side of the doorway's center: the rough opening. The casing post then wraps 0.125 m into that opening, and a post is solid. So the solid box reaches to 1.25 - 0.125 = 1.125 m from the center, covering the post as well as the wall.
10. In `game_move`, in `game.c`, on the line after `player_walk`. The walk moves the player with no thought for walls, so the collision must run **after** it to put the player back outside. If it ran before, each frame would be drawn with the player up to one step inside the keep-out zone.

### Your Turn: worked solutions

**1. Easy: a wider player.** In `player.h`:

```c
#define PLAYER_RADIUS 0.6f
```

You stop further from every wall: 0.6 m from its face, not 0.35 m. The corridor for the center in a doorway is the 2.25 m opening less the radius on each side: 2.25 - 2 × 0.6 = 1.05 m, down from 1.55 m. You have to aim at doorways more carefully. You also can no longer squeeze between a crate stack and the wall behind it: that gap is 1 m, and you are now 1.2 m wide. The doorway closes completely when twice the radius reaches 2.25 m, so at a radius of 1.125 m: the clear half-width. At that radius the two grown wall pieces touch, and there is no gap left for the center.

**2. Easy: read the table.** The player starts at (0, 0) and walks toward +X, so z stays 0. Look for boxes whose Z range, grown by 0.35, contains 0 and that lie to the right.

- The inner wall at x = 6.0 to 6.5 has three pieces (rows 4, 5 and 6). None of them covers z = 0: row 5 ends at z = -1.125 and row 6 starts at z = 1.125. That is the doorway between rooms A and D, and the player walks through it.
- Row 29, the pedestal in room D, is `{ 12.0f, -0.5f, 13.0f, 0.5f }`. Its Z range covers 0. Its low X edge is 12.0, so the grown edge is 12.0 - 0.35 = 11.65.

The center stops at x = 11.65, held by row 29. Walking it confirms that: you pass through the doorway and stop at the pedestal in the next room.

**3. Medium: a wall of your own.** Add one row at the end of the table in `world.c`:

```c
    { 11.875f, -13.125f, 13.125f, -11.875f },  // exit pillar, room C
    { -2.0f, 1.0f, 2.0f, 1.5f },               // my wall, room A
};
```

Turn round at the start and walk. You stop at z = 1.0 - 0.35 = 0.65, held by nothing you can see. The floor and the far wall look exactly as before. That is the lesson: the picture and the collision copy are two separate things, and changing one does not change the other. `WORLD_BOX_COUNT` did not need touching. `sizeof(WORLD_BOXES)` is now 512, and 512 / 16 = 32.

**4. Medium: say when you are touching.** In `game.h`:

```c
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    int touching;   // One if a wall pushed the player this frame.
} Game;
```

In `game.c`, three functions change:

```c
static void game_reset(Game *game)
{
    player_init(&game->player);
    game->touching = 0;
}
```

```c
static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    Vector3 walked = game->player.position;
    world_collide(&game->player.position, PLAYER_RADIUS);
    game->touching = walked.x != game->player.position.x || walked.z != game->player.position.z;
}
```

```c
/**
 * @brief Draw the screen overlay: the controls hint, and a note at a wall.
 * @param game The game to read the touching flag from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    DrawText("Mouse aim, WASD move", 20, 20, 18, GRAY);
    if (game->touching) DrawText("TOUCHING", 20, 44, 18, RAYWHITE);
}
```

and in `game_draw` the call becomes `game_hud(game);`. `walked` is a copy of the position as the walk left it. If the collision moved X or Z, the two differ and `touching` is 1. Notice when the word shows: only while you are **pressing into** a wall. Stand still beside a wall and it goes out, because a center on the edge counts as outside and nothing is pushed.

**5. Hard: stop the tunnelling.** In `game.c`, add `#include <math.h>` under `#include "world.h"` (after a blank line, as it is a system header), and change one line of `game_frame`:

```c
static void game_frame(Game *game)
{
    game_update(game, fminf(GetFrameTime(), 0.05f));
    game_draw(game);
}
```

`fminf` hands on the smaller of the real frame time and 0.05 seconds. The longest step is now 4.0 × 0.05 = 0.2 m. To be pushed out of the wrong side of a wall, the center must land past the middle of its keep-out zone, which is 0.6 m in. A 0.2 m step cannot reach that, so the push always sends the player back the way they came. The cost is honest: during a long freeze the game runs in slow motion for a moment, which is far better than a player standing outside the level.

**6. Hard: round the corners.** In `box.h`, above the `#endif`:

```c
/**
 * @brief Push a true circle out of the box, rounding the corners.
 * @param box The solid box to stay out of.
 * @param pos The circle center; its X and Z are moved, its Y left alone.
 * @param radius How far the circle reaches, in meters.
 * @return Nothing.
 */
void box_push_round(Box box, Vector3 *pos, float radius);
```

At the end of `box.c`:

```c
/**
 * @brief Hold a value between a low and a high limit.
 * @param v The value to hold.
 * @param lo The lowest value allowed.
 * @param hi The highest value allowed.
 * @return The value, moved to the nearer limit if it was outside.
 */
static float box_clamp(float v, float lo, float hi)
{
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

void box_push_round(Box box, Vector3 *pos, float radius)
{
    float qx = box_clamp(pos->x, box.min_x, box.max_x);
    float qz = box_clamp(pos->z, box.min_z, box.max_z);
    float dx = pos->x - qx, dz = pos->z - qz;
    float d = sqrtf(dx * dx + dz * dz);
    if (d == 0.0f) box_push(box, pos, radius);
    if (d == 0.0f || d >= radius) return;
    pos->x = qx + dx / d * radius;
    pos->z = qz + dz / d * radius;
}
```

and in `world_collide` the call becomes `box_push_round(WORLD_BOXES[i], pos, radius);`.

(`qx`, `qz`) is the closest point of the box to the center. (`dx`, `dz`) points from that closest point to the center, and `d` is its length. If `d` is the radius or more, the circle is clear. Otherwise the center is placed one radius from the closest point, along that same direction: `dx / d` and `dz / d` are the direction with length 1.

The case `d == 0.0f` is the one to take care with. It means the center is **inside the solid box**, so the closest point is the center itself, and `dx / d` would divide by zero. There is no direction to push along. The fifth line hands that case to the old `box_push`, which always knows a way out, and the sixth line then returns.

Tested on the pedestal `{ -0.5f, -3.5f, 0.5f, -2.5f }` with a radius of 0.35: a center at (0.7, -2.3) moves to (0.747487, -2.252513), as Part 3 worked out by hand, and a center at (0, -3), the middle of the box, moves to (0, -2.15).

In play the difference is small but real: you can cut closer round the corner of a crate, and you roll round it smoothly where before you ran along a square edge. Along flat walls nothing changes at all.

**7. Game: let Blender write your wall.** In `solids_mine.py`, `main` becomes:

```python
    bl.clear_scene()
    mat = bl.build_materials()
    bl.build_walls(mat)
    bl.build_furniture(mat)
    bl.solid("my wall", (-2.0, 2.0), (1.0, 1.5))
    print(f"solids: {len(bl.SOLIDS)}")
    bl.print_solids()
```

Run it:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python solids_mine.py
```

The first line of the table's output is now

```
solids: 32
```

and the last row is

```
    { -2.0f, 1.0f, 2.0f, 1.5f },  // my wall
```

That is the same row you typed by hand in exercise 3, written for you. It would still be invisible in the game, for two reasons. `solid` only adds a tuple to a list; it makes no mesh, so there is nothing for Blender to draw or export. And this script never exports a model at all. To get a wall you can see **and** feel, the level script would have to build a box with `slab` and record the same rectangle with `solid`, which is exactly what `wall` and `crate_stack` do.
