# Week 19: Solid Walls: Boxes, Circles and Collision

***

**LEGAL DISCLAIMER:**
The information, tools, and code provided in this repository and course are strictly for educational, research, and defensive purposes only.

You are explicitly prohibited from using any materials contained herein to access, test, modify, or exploit any device, network, or system that you do not own 100% or for which you do not have explicit, documented, and legally binding authorization to interact with.

By using this repository and course, you acknowledge and agree that:

1. Any illegal, unauthorized, or malicious use of this information is solely your responsibility.
2. The author(s) and contributor(s) of this repository and course shall not be held liable for any damages, legal repercussions, criminal charges, or unauthorized actions resulting from the use, misuse, or abuse of the contents herein.
3. You will comply with all applicable local, state, national, and international laws regarding cybersecurity and computer fraud.

**IF YOU DO NOT AGREE WITH THESE TERMS, DO NOT USE THIS REPOSITORY AND COURSE.**

***

## What You'll Learn This Week

By the end of this tutorial, you will be able to:

- Explain why a game does not collide with the picture it draws, and what it collides with instead
- Describe the player as a **circle** and a wall as an **axis-aligned box**, both seen from above
- Work out by hand, with real numbers, where `box_push` moves a player who has stepped into a wall
- Read every line of `box.h` and `box.c`, including the case where the player's center is inside the box
- Read the table of 31 boxes in `world.c`, find any wall, crate or pedestal in it, and say how Blender printed it
- Explain why the player **slides** along a wall with no extra code
- Put one new line into `game_move` and say why it must come after the walk, not before
- Name two things this simple collision gets wrong, and how you would fix each

This week belongs to **Chapter 19: Collision** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 18

Last week the level you built in Blender appeared in your C program, textured and lit.

- `world_load` does four jobs in order: it loads the shader from `shaders/level.vs` and `shaders/level.fs`, it makes a small black picture, it loads the model `assets/level.glb`, and it loads the baked light `assets/lightmap.png`. `world_mute_metal` puts the black picture on every material that is not a metal.
- A **shader** is a program for the graphics card. The vertex shader places each corner of each triangle. The fragment shader colours each pixel.
- C talks to the shader through **uniforms**. `world_draw` sends the camera's position to the uniform `viewPos` every frame, then calls `DrawModel`.
- `main.c` starts with `ChangeDirectory`, so the program finds `assets/` and `shaders/` in the `engine` folder.
- The game loop is `game_update` then `game_draw`, sixty times a second.

One thing was left broken on purpose. Here is the frame from last week:

```
   +------------------------- one frame --------------------------+
   |  UPDATE                                                      |
   |    player_turn                  aim with the mouse           |
   |    player_walk                  move with W, A, S, D         |
   |    (world_collide)              NOT YET                      |
   |  DRAW                                                        |
   |    world_draw                   the level                    |
   |    game_hud                     the hint text                |
   +--------------------------------------------------------------+
```

You could walk at a wall and pass straight through it. The level was a picture and nothing more. This week one line of C fills in the `NOT YET`, and the walls become solid.

---

## Part 1: Why Not Collide with the Picture?

### What is collision?

**Collision** is the part of a game that stops two things from being in the same place. A game does it in two steps:

| Step | Its name | The question it answers |
| ---- | -------- | ----------------------- |
| 1 | **Collision detection** | Is the player inside something solid right now? |
| 2 | **Collision response** | If so, where should the player be instead? |

This week's code does both steps in thirteen lines of C.

### What is the picture made of?

The level you see is a **mesh**: a long list of triangles. The graphics card is very good at drawing triangles. That does not make triangles a good thing to bump into.

How many triangles? The level model was measured for this chapter by adding up the triangle count of its meshes in a test copy of the program:

```
TRIS 18866
```

The level is 18,866 triangles. Most of them are things you could never walk into: the rounded edges of the trim, the ceiling beams, the lamp panels, the crown moulding four meters up.

> **Stop and predict:** to stop the player with the mesh, the game would have to test the player against the triangles. How many tests is that in one second, at 60 frames a second?

18,866 × 60 = 1,131,960 tests a second, each one a piece of 3D geometry with square roots in it. And the answer would be worse, not better. A triangle test would catch your foot on a baseboard that sticks out 3 cm, and it would let you get stuck on the rounded corner of a crate.

### What does the game collide with instead?

It keeps a second, secret copy of the level. This copy is not for drawing. It is made of **31 rectangles** on the floor.

| | The picture | The collision copy |
| --- | --- | --- |
| Made of | 18,866 triangles | 31 boxes |
| Stored as | `assets/level.glb`, 25 MB | 31 rows of 4 `float`s: 496 bytes |
| Used by | `world_draw` | `world_collide` |
| Seen by the player | Yes | Never |
| Needs to be | Beautiful | Fast and forgiving |

The two copies only have to **agree**: where the picture shows a wall, the collision copy has a box. Since both were made by the same Blender script from the same numbers, they always do. You will see exactly how in Part 5.

```
     what you see                      what the game feels

   +------------------+              +------------------+
   | plaster, trim,   |              |                  |
   | beams, lamps,    |              |  ##########  ##  |
   | marble, rivets,  |              |  #        #  ##  |
   | 18,866 triangles |              |  #  []    #      |
   |                  |              |  ##########      |
   +------------------+              +------------------+
      for your eyes                    for your feet
```

> **Look deeper:** almost every 3D game works this way. The thing you see and the thing you collide with are two different models, and the collision one is far simpler. Game makers call it the **collision geometry**.

---

## Part 2: The World from Above

### Why look from above?

The player in this game never jumps, climbs or falls. The floor is flat. So the player's height never changes, and the only question is where they stand on the floor. That is a 2D question. Look straight down on the level, as if you were a bird above it with the ceiling taken off:

```
                 -Z  (forward at the start)
                  ^
                  |
                  |
     -X  <--------+-------->  +X  (your right at the start)
                  |
                  |
                  v
                 +Z

     Y points up, out of the page, straight at you.
     It plays no part in collision.
```

The flat sheet you are looking at is called the **XZ plane**. Every number in this chapter is an X or a Z, in meters.

### What is the player, from above?

A **circle**. The center of the circle is the player's position. The **radius** is the distance from the center of a circle to its edge. It is set in `player.h`:

```c
/** How wide the player is, for staying clear of walls, in meters. */
#define PLAYER_RADIUS 0.35f
```

A radius of 0.35 m makes a circle 0.7 m across: about the width of a person's shoulders.

```
              . - ~ - .
           .'           '.
          /               \
         |        o--------|   radius = 0.35 m
          \    center     /
           '.           .'
              ' - ~ - '

          <---- 0.7 m ---->
```

> **Watch out:** the camera sits at the **center** of the circle. Without a radius, the camera could go right up to a wall's surface, and you would see through the wall into the next room, because a wall that touches your eye cannot be drawn. The radius keeps your eye 0.35 m back.

### What is a wall, from above?

A rectangle. And not just any rectangle: one whose sides run exactly along the X and Z axes, never at a slant. That kind of rectangle is called an **axis-aligned box**. (Programmers shorten "axis-aligned bounding box" to **AABB**.)

An axis-aligned box needs only four numbers:

```
          min_x                 max_x
            |                     |
            v                     v
   min_z -> +---------------------+
            |                     |
            |      solid box      |
            |                     |
   max_z -> +---------------------+
```

| Number | Meaning |
| ------ | ------- |
| `min_x` | The smaller X: the box's left edge on the map |
| `min_z` | The smaller Z: the edge further "up" the map |
| `max_x` | The larger X: the right edge |
| `max_z` | The larger Z: the edge nearer the bottom of the map |

A slanted rectangle would need more numbers and much harder sums. Every wall in your level runs along X or along Z, because you built it that way in Week 14. That choice is paying off now.

### What does the code do about height?

Nothing at all, and you should know that plainly. A `Box` has no bottom and no top. To the collision code, every box is an endless pillar that runs from below the floor to above the ceiling.

| Object | How tall it looks | How tall it is to the collision code |
| ------ | ----------------- | ------------------------------------ |
| A wall | 4 m | Endless |
| A crate stack | 1.5 m | Endless |
| A pedestal | 0.75 m | Endless |
| The wall above a doorway | Starts 3 m up | Not there at all |

The pedestal comes up to your knee. You could step over it in real life. In the game it stops you like a wall, because its box has no height to step over. And the piece of wall above each doorway has **no box at all**: it is over your head, so it is simply left out of the table. For a player who cannot jump, this is exactly right, and it costs nothing.

---

## Part 3: The One Trick: Grow the Box, Shrink the Player

### The hard question and the easy question

Here is the question the game must answer for every box, every frame:

> Is any part of a **circle** inside a **rectangle**?

That is awkward. Here is a much easier question:

> Is a **point** inside a **rectangle**?

A point is inside a rectangle when its X is between the two X edges **and** its Z is between the two Z edges. Four comparisons. You could have written that in Week 4.

The trick of the week turns the hard question into the easy one. Make the box **bigger** by the radius on every side. Then treat the player as a single point: the center.

```
      the real question                    the same question, made easy

                                        lx                          hx
                                         |                          |
                                    lz - +- - - - - - - - - - - - - +
        +---------------+                :    +---------------+     :
        |   solid box   |                :    |   solid box   |     :
        +---------------+                :    +---------------+     :
              ( o )                 hz - +- - - - - -o- - - - - - - +
          a circle that                       a POINT that is
          overlaps the box                    inside the GROWN box
```

The dashed rectangle is the **grown box**. Its edges have short names in the code:

| Name | Formula | Meaning |
| ---- | ------- | ------- |
| `lx` | `min_x - radius` | The **l**ow X edge of the grown box |
| `hx` | `max_x + radius` | The **h**igh X edge of the grown box |
| `lz` | `min_z - radius` | The low Z edge of the grown box |
| `hz` | `max_z + radius` | The high Z edge of the grown box |

The grown box is the **keep-out zone** for the player's center. If the center stays outside the dashed line, the circle stays outside the solid box.

### Detection: four comparisons

The center is **outside** the grown box if it is past any one of the four edges:

```
   pos->x <= lx      left of the zone
   pos->x >= hx      right of the zone
   pos->z <= lz      above the zone (on the map)
   pos->z >= hz      below the zone (on the map)
```

If any one of those is true, there is no collision and nothing to do. Only if **all four are false** is the center inside.

### Response: out by the shortest way

Now the center is inside the keep-out zone, and it must be put outside. There are four edges it could be moved to. Which one?

The nearest. The player only stepped a few centimeters into the zone this frame, so the nearest edge is the one they came in through.

```
        lx                                  hx
         +- - - - - - - - - - - - - - - - - +   lz
         :                                  :
         :<------- far ------->o<-- near -->:      px = the SMALLER of the two
         :                     ^            :
         :                     | near       :      pz = the SMALLER of the two
         :                     v            :
         +- - - - - - - - - - - - - - - - - +   hz
```

The code works out two numbers:

| Name | What it is |
| ---- | ---------- |
| `px` | How far the center is from the **nearer** of the two X edges |
| `pz` | How far the center is from the **nearer** of the two Z edges |

Each is a **penetration depth**: how deep the center has gone in, measured along one axis. The smaller one wins. If `px` is smaller, the center's X is set to the nearer X edge and its Z is **left alone**. If not, its Z is set to the nearer Z edge and its X is left alone.

Remember that last sentence. Only **one** of the two coordinates is ever changed. Part 7 shows that this is where sliding comes from.

### Worked example 1: walking straight into a wall

The left outer wall of the level is this row of the table:

```c
    { -6.5f, -18.5f, -6.0f, 6.0f },     // outer wall, left side
```

So `min_x` = -6.5, `min_z` = -18.5, `max_x` = -6.0, `max_z` = 6.0. It is half a meter thick in X and 24.5 m long in Z.

The player has walked left and this frame's step has put the center at x = -5.666666, z = 2.0. (These are real numbers from a run you will see in Part 7.)

**Step 1: grow the box by 0.35.**

| Edge | Sum | Value |
| ---- | --- | ----- |
| `lx` | -6.5 - 0.35 | -6.85 |
| `hx` | -6.0 + 0.35 | -5.65 |
| `lz` | -18.5 - 0.35 | -18.85 |
| `hz` | 6.0 + 0.35 | 6.35 |

**Step 2: is the center outside?**

| Test | With numbers | True? |
| ---- | ------------ | ----- |
| `pos->x <= lx` | -5.666666 <= -6.85 | No |
| `pos->x >= hx` | -5.666666 >= -5.65 | No |
| `pos->z <= lz` | 2.0 <= -18.85 | No |
| `pos->z >= hz` | 2.0 >= 6.35 | No |

All four are false. The center is inside the keep-out zone.

**Step 3: the two depths.**

| Depth | The two distances | The smaller |
| ----- | ----------------- | ----------- |
| `px` | to `lx`: -5.666666 - (-6.85) = 1.183334. To `hx`: -5.65 - (-5.666666) = 0.016666 | 0.016666 |
| `pz` | to `lz`: 2.0 - (-18.85) = 20.85. To `hz`: 6.35 - 2.0 = 4.35 | 4.35 |

**Step 4: push.** `px` (0.016666) is smaller than `pz` (4.35), so X is changed. The nearer X edge is `hx`. So x becomes -5.65. Z stays 2.0.

```
     x = -6.85   -6.5      -6.0  -5.65
         :         +---------+     :
         :         |         |     :
         :         |  wall   |   o<:   before: x = -5.666666  (1.7 cm inside)
         :         |         |     o   after:  x = -5.65      (on the edge)
         :         |         |     :
         :         +---------+     :
                             <0.35>
```

The player was 1.7 cm inside the zone and was moved 1.7 cm back. The center is now exactly 0.35 m from the wall's face, so the edge of the circle just touches the wall.

### Worked example 2: clipping the corner of the pedestal

The pedestal in room A is this row:

```c
    { -0.5f, -3.5f, 0.5f, -2.5f },             // pedestal, room A
```

Grown by 0.35 it runs from `lx` = -0.85 to `hx` = 0.85 in X, and from `lz` = -3.85 to `hz` = -2.15 in Z.

Put the center at x = 0.8, z = -2.25. That is near the bottom right corner of the zone.

| Depth | The two distances | The smaller |
| ----- | ----------------- | ----------- |
| `px` | to `lx`: 0.8 - (-0.85) = 1.65. To `hx`: 0.85 - 0.8 = 0.05 | 0.05 |
| `pz` | to `lz`: -2.25 - (-3.85) = 1.60. To `hz`: -2.15 - (-2.25) = 0.10 | 0.10 |

`px` (0.05) is smaller than `pz` (0.10). So X is changed, to the nearer edge `hx`. The center moves to (0.85, -2.25).

```
      x = -0.85   -0.5          0.5   0.85
     z     +- - - - - - - - - - - - - - +   -3.85
           :    +-----------------+     :   -3.5
           :    |                 |     :
           :    |    pedestal     |     :
           :    |                 |     :
           :    +-----------------+     :   -2.5
           :                         o->o   -2.25   pushed 0.05 to the right
           +- - - - - - - - - - - - - - +   -2.15
```

It was 5 cm from the right edge and 10 cm from the bottom edge, so it left by the right edge. In Week 19a you will run this exact case in LLDB and read `px = 0.0500000119` and `pz = 0.0999999046` off the screen.

### Worked example 3: the center is inside the box itself

What if the center is not just in the dashed zone but deep inside the **solid** box? The player cannot walk there, but a bug could put them there, or a later week could place them there by mistake.

Put the center at the very middle of the pedestal: x = 0, z = -3.0.

| Depth | The two distances | The smaller |
| ----- | ----------------- | ----------- |
| `px` | to `lx`: 0.85. To `hx`: 0.85 | 0.85 |
| `pz` | to `lz`: 0.85. To `hz`: 0.85 | 0.85 |

Nothing special happens. The same code runs. The two depths are a tie, and the code's test is `px < pz`, which is false for a tie, so **Z** is changed. The two Z distances are also a tie, and that test is a `<` too, so the **high** edge wins: z becomes `hz` = -2.15. The center pops out at (0, -2.15), on the side of the pedestal that faces the middle of the room.

> **Look deeper:** when you run this in LLDB, the tie is not quite a tie. The computer cannot store 0.35 exactly, so it reads `px = 0.850000023` and `pz = 0.849999904`. `pz` is smaller by about a ten-millionth of a meter. The result is the same: Z is changed.

This is a strength of the grow-the-box method. There is no special case for "center inside". Wherever the center is in the zone, the code finds the nearest edge and puts it there.

### What happens at a corner? An honest note

`box.h` says the player is a circle. Look closely at the grown box, though. Its corners are **square**.

```
     what a true circle would give              what the grown box gives

          . - - - - - - - .                      +- - - - - - - - -+
        .'  +-----------+  '.                    :  +-----------+  :
        :   |    box    |   :                    :  |    box    |  :
        '.  +-----------+  .'                    :  +-----------+  :
          ' - - - - - - - '                      +- - - - - - - - -+
        rounded corners                          square corners
```

Along a flat wall there is no difference at all: both keep the center exactly 0.35 m away. They differ only near a corner. In worked example 2 the center was at (0.8, -2.25). The pedestal's nearest corner is at (0.5, -2.5). The distance between them is the square root of (0.3 × 0.3 + 0.25 × 0.25), which is 0.39 m. That is more than 0.35. A true circle would **not** be touching the pedestal there. The grown box pushed it anyway.

So, to be exact: this game treats the player as a circle along every flat face, and as a **square** 0.7 m wide at corners. You lose a sliver of floor at each corner, at most 0.145 m measured on the diagonal. In return the whole response is comparisons and one assignment, with no square root and no division.

### The other way: the closest point

There is a second well-known method that gives a true circle. You should know it, because you will meet it in other games.

To **clamp** a value is to force it between a low limit and a high limit: a value below the low limit becomes the low limit, a value above the high limit becomes the high limit, and anything between is left alone.

1. Clamp the center's X between `min_x` and `max_x`. Clamp its Z between `min_z` and `max_z`. The result is the **closest point** of the box to the center.
2. Measure the distance from the center to that closest point.
3. If the distance is less than the radius, slide the center straight away from the closest point until the distance **is** the radius.

Try it by hand on the pedestal, with the center at (0.7, -2.3):

| Step | Sum | Result |
| ---- | --- | ------ |
| Clamp X | 0.7 is above `max_x` 0.5 | 0.5 |
| Clamp Z | -2.3 is above `max_z` -2.5 | -2.5 |
| Closest point | | (0.5, -2.5): the corner |
| Distance | square root of (0.2 × 0.2 + 0.2 × 0.2) | 0.2828 |
| Less than 0.35? | | Yes: push |
| New center | the corner, plus 0.35 along the same diagonal | (0.7475, -2.2525) |

The grown-box method, given the same center, has `px` = 0.15 and `pz` = 0.15, a tie, and moves it to (0.7, -2.15). Both answers are outside the pedestal. The closest-point answer is the gentler one.

| | Grow the box (this game) | Closest point |
| --- | --- | --- |
| Shape at corners | Square | Round |
| Arithmetic | Subtract and compare | Subtract, multiply, square root, divide |
| Center exactly inside the box | Handled by the same code | Distance is 0: needs its own case, or it divides by zero |
| Lines of C | 13 | About the same, plus the special case |

The game uses the first. One of this week's Hard exercises asks you to write the second, and its worked solution is at the end of the book.

---

## Part 4: `box.h` and `box.c`

These two files were already in your folder last week, because `world.c` needs them to build. Last week you were told to wait. Now read every line.

### `box.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: box.h
 * Desc: A flat, axis-aligned box on the floor, and the one job it does:
 *       push a walking circle back out of itself.
 * Created: 2026-12-30
 */

#ifndef BOX_H
#define BOX_H

#include <raylib.h>

/** @brief A rectangle on the floor, given by its low and high X and Z. */
typedef struct Box {
    float min_x;  // The smaller X edge, in meters.
    float min_z;  // The smaller Z edge, in meters.
    float max_x;  // The larger X edge, in meters.
    float max_z;  // The larger Z edge, in meters.
} Box;

/**
 * @brief Push a circle out of the box, the short way, if it is inside.
 * @param box The solid box to stay out of.
 * @param pos The circle center; its X and Z are moved, its Y left alone.
 * @param radius How far the circle reaches, in meters.
 * @return Nothing.
 */
void box_push(Box box, Vector3 *pos, float radius);

#endif /* BOX_H */
```

### Breaking Down `box.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: box.h
 * Desc: A flat, axis-aligned box on the floor, and the one job it does:
 *       push a walking circle back out of itself.
 * Created: 2026-12-30
 */

```

The file header that every file in this book carries. The `Desc` lines are the whole module in one sentence: a box, and one job.

```c
#ifndef BOX_H
#define BOX_H
```

The header guard from Week 3. The first time this file is included, `BOX_H` is not defined, so the file is read and `BOX_H` becomes defined. A second include finds `BOX_H` defined and skips everything down to `#endif`. Without the guard, a file that included both `world.h` and `door.h` next week would get the `Box` struct twice, and the compiler would stop with "redefinition of 'Box'".

```c
#include <raylib.h>
```

This brings in one thing the file needs: the type `Vector3`, three `float`s named `x`, `y` and `z`. The player's position is a `Vector3`, and `box_push` takes a pointer to one.

```c
/** @brief A rectangle on the floor, given by its low and high X and Z. */
typedef struct Box {
```

The comment is the struct's one-line description. `typedef struct Box { ... } Box;` is the pattern from Week 7: it makes a struct and gives it the short type name `Box`, so you can write `Box b;` and not `struct Box b;`.

```c
    float min_x;  // The smaller X edge, in meters.
    float min_z;  // The smaller Z edge, in meters.
    float max_x;  // The larger X edge, in meters.
    float max_z;  // The larger Z edge, in meters.
} Box;
```

The four numbers from Part 2. The **order** matters: low X, low Z, high X, high Z. Every row of the table in `world.c` is written in this order, with no names, so the first number of a row lands in `min_x`, the second in `min_z`, and so on. If the struct's fields were ever reordered, every wall in the level would move. Notice there is no `min_y` and no `max_y`. That is the "no height" of Part 2, written in C.

A `float` is 4 bytes, so one `Box` is 16 bytes.

```c
/**
 * @brief Push a circle out of the box, the short way, if it is inside.
 * @param box The solid box to stay out of.
 * @param pos The circle center; its X and Z are moved, its Y left alone.
 * @param radius How far the circle reaches, in meters.
 * @return Nothing.
 */
void box_push(Box box, Vector3 *pos, float radius);
```

The declaration of the module's one public function, and its comment. Read the three parameters carefully, because how each is passed tells you what the function may do with it:

| Parameter | Passed how | Why |
| --------- | ---------- | --- |
| `Box box` | By value: a 16-byte copy | The function only reads the box. A copy is cheap and cannot harm the table. |
| `Vector3 *pos` | By pointer | The function must **change** the player's real position, so it needs the address, as in Week 8. |
| `float radius` | By value | Just a number to read. |

The function returns `void`. Its result is not a returned value. Its result is the change it makes through `pos`. A change like that, made through a pointer and not handed back, is called a **side effect**.

```c
#endif /* BOX_H */
```

The end of the header guard. The comment says which `#ifndef` it closes.

### `box.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: box.c
 * Desc: A flat, axis-aligned box on the floor, and the one job it does:
 *       push a walking circle back out of itself.
 * Created: 2026-12-30
 */

#include "box.h"

#include <math.h>

/**
 * @brief Move the point to the nearer edge of the grown box.
 * @param pos The point to move; its X and Z may change.
 * @param lx The low X edge of the grown box.
 * @param hx The high X edge of the grown box.
 * @param lz The low Z edge of the grown box.
 * @param hz The high Z edge of the grown box.
 * @return Nothing.
 */
static void box_resolve(Vector3 *pos, float lx, float hx, float lz, float hz)
{
    float px = fminf(pos->x - lx, hx - pos->x);
    float pz = fminf(pos->z - lz, hz - pos->z);
    if (px < pz) {
        pos->x = (pos->x - lx < hx - pos->x) ? lx : hx;
    }
    else {
        pos->z = (pos->z - lz < hz - pos->z) ? lz : hz;
    }
}

void box_push(Box box, Vector3 *pos, float radius)
{
    float lx = box.min_x - radius, hx = box.max_x + radius;
    float lz = box.min_z - radius, hz = box.max_z + radius;
    if (pos->x <= lx || pos->x >= hx || pos->z <= lz || pos->z >= hz) {
        return;
    }
    box_resolve(pos, lx, hx, lz, hz);
}
```

The file has two functions. `box_push` is step 1, detection. `box_resolve` is step 2, response. `box_resolve` is written first because C must see a function before it is called. Read them in the order they **run**: `box_push` first.

### Breaking Down `box.c`

```c
#include "box.h"

#include <math.h>
```

The file's own header first, then a blank line, then the system header. `math.h` is needed for one function, `fminf`. `fminf(a, b)` returns the smaller of two `float` values: `fminf(3.0f, 1.5f)` is 1.5. (The `f` on the end of the name means "the `float` version". There is also `fmin` for `double`.)

**`box_push`, line by line**

```c
void box_push(Box box, Vector3 *pos, float radius)
{
```

The public function. It has no `static`, so other files can call it, and its comment is in the header.

```c
    float lx = box.min_x - radius, hx = box.max_x + radius;
```

This one line declares **two** variables. A comma between them lets you declare several variables of the same type in one statement. `lx` is the low X edge of the grown box: the box's own low edge, moved out by the radius. `hx` is the high X edge, moved out the other way. For the left outer wall and a radius of 0.35 these are -6.85 and -5.65.

```c
    float lz = box.min_z - radius, hz = box.max_z + radius;
```

The same for Z. After these two lines the function has the four edges of the keep-out zone, and it never looks at `box` or `radius` again.

```c
    if (pos->x <= lx || pos->x >= hx || pos->z <= lz || pos->z >= hz) {
        return;
    }
```

Detection. `pos->x` is the arrow from Week 8: "the `x` of the thing `pos` points to". `||` means "or". So the line reads: if the center is left of the zone, **or** right of it, **or** above it, **or** below it, then return at once. A `return;` with no value simply ends a `void` function early.

Two details here are worth a minute each.

First, C stops testing an `||` chain at the first true part. This is called **short-circuit evaluation**. For most boxes the very first or second comparison is true, and the function is finished after one or two comparisons. The player is in one room; nearly all 31 boxes are nowhere near.

Second, look at the `<=` and `>=`. A center that is **exactly on** an edge counts as outside. That matters more than it looks. When `box_resolve` moves the center, it puts it exactly on an edge. On the next frame, if the player has not moved, `pos->x >= hx` is true at once and nothing happens. If the tests were `<` and `>`, a center sitting on the edge would count as inside, and it would be "pushed" again every frame for no reason.

```c
    box_resolve(pos, lx, hx, lz, hz);
}
```

The center is inside. Hand the pointer and the four edges to the helper that moves it. `pos` is already a pointer, so it is passed as it is, with no `&`.

Without the early `return`, this line would run for every box, and the player would be flung to the edge of the first box in the table: the far outer wall. The `if` is what makes the push happen only when it should.

**`box_resolve`, line by line**

```c
static void box_resolve(Vector3 *pos, float lx, float hx, float lz, float hz)
{
```

`static` makes this function private to `box.c`. No other file can call it, and that is right: it must only ever be called when the center is known to be inside the zone. `box_push` guarantees that. A stranger calling it directly could not.

```c
    float px = fminf(pos->x - lx, hx - pos->x);
```

`pos->x - lx` is how far the center is from the low X edge. `hx - pos->x` is how far it is from the high X edge. Because the center is inside, both are positive. `fminf` keeps the smaller. That is `px`, the depth along X.

```c
    float pz = fminf(pos->z - lz, hz - pos->z);
```

The same along Z: the distance to the nearer of the two Z edges.

```c
    if (px < pz) {
```

Which way out is shorter? If the X depth is smaller, leave along X. If the two are exactly equal, this test is false, and the `else` runs: a tie goes to Z.

```c
        pos->x = (pos->x - lx < hx - pos->x) ? lx : hx;
    }
```

This line uses the **conditional operator**, `test ? a : b`. It gives `a` if the test is true and `b` if it is false. It is an `if` and `else` squeezed into one expression, for when all you want is to pick one of two values.

The test asks the same question `fminf` just answered, but this time the code needs to know **which** edge was nearer, not how near. If the low edge is nearer, the center's X becomes `lx`. If not, it becomes `hx`. The parentheses are not required by C; they are there so your eye can find the test.

Notice what this line does **not** touch: `pos->z`. And `pos->y`, the eye height, is never mentioned anywhere in the file.

```c
    else {
        pos->z = (pos->z - lz < hz - pos->z) ? lz : hz;
    }
}
```

The mirror image for Z. The center's Z becomes the nearer Z edge, and X is left alone. The `else` is on its own line after the closing brace because that is the house style of this book.

> **Try it:** cover the page and write `box_resolve` from memory. It is five ideas: depth in X, depth in Z, compare, set X to the nearer edge, or set Z to the nearer edge.

### The whole of it in one picture

```
   box_push(box, pos, radius)
        |
        v
   grow the box:  lx, hx, lz, hz
        |
        v
   is the center outside the grown box?  ---- yes ---->  return (nothing to do)
        |
        no
        v
   box_resolve(pos, lx, hx, lz, hz)
        |
        v
   px = depth along X          pz = depth along Z
        |
        v
   px < pz ?  ---- yes ---->  pos->x = nearer X edge   (z untouched)
        |
        no  ---------------->  pos->z = nearer Z edge   (x untouched)
```

---

## Part 5: The 31 Boxes

### Where is the table?

At the top of `world.c`, the file you met last week. `world.c` is unchanged, and its loading and drawing halves are not printed again here. This is the part of it that last week skipped:

```c
#include "world.h"

#include "box.h"

/** The solid walls, crates and plinths, as printed by build_level.py. */
static const Box WORLD_BOXES[] = {
    { -6.5f, 6.0f, 19.0f, 6.5f },       // outer wall, near side
    { -6.5f, -19.0f, 19.0f, -18.5f },   // outer wall, far side
    { -6.5f, -18.5f, -6.0f, 6.0f },     // outer wall, left side
    { 18.5f, -18.5f, 19.0f, 6.0f },     // outer wall, right side
    { 6.0f, -18.5f, 6.5f, -13.625f },   // inner wall between B and C
    { 6.0f, -11.375f, 6.5f, -1.125f },  // inner wall, middle run
    { 6.0f, 1.125f, 6.5f, 6.0f },       // inner wall between A and D
    { -6.0f, -6.5f, -1.125f, -6.0f },   // inner wall between A and B
    { 1.125f, -6.5f, 6.0f, -6.0f },     // inner wall between A and B
    { 6.5f, -6.5f, 11.375f, -6.0f },    // inner wall between D and C
    { 13.625f, -6.5f, 18.5f, -6.0f },   // inner wall between D and C
    { -5.0f, -5.0f, -4.0f, -4.0f },     // crates, room A
    { -5.0f, 4.0f, -4.0f, 5.0f },
    { 4.0f, -5.0f, 5.0f, -4.0f },
    { 4.0f, 4.0f, 5.0f, 5.0f },
    { -5.0f, -17.5f, -4.0f, -16.5f },  // crates, room B
    { -5.0f, -8.5f, -4.0f, -7.5f },
    { 4.0f, -17.5f, 5.0f, -16.5f },
    { 4.0f, -8.5f, 5.0f, -7.5f },
    { 7.5f, -17.5f, 8.5f, -16.5f },  // crates, room C
    { 7.5f, -8.5f, 8.5f, -7.5f },
    { 16.5f, -17.5f, 17.5f, -16.5f },
    { 16.5f, -8.5f, 17.5f, -7.5f },
    { 7.5f, -5.0f, 8.5f, -4.0f },  // crates, room D
    { 7.5f, 4.0f, 8.5f, 5.0f },
    { 16.5f, -5.0f, 17.5f, -4.0f },
    { 16.5f, 4.0f, 17.5f, 5.0f },
    { -0.5f, -3.5f, 0.5f, -2.5f },             // pedestal, room A
    { -0.5f, -13.0f, 0.5f, -12.0f },           // pedestal, room B
    { 12.0f, -0.5f, 13.0f, 0.5f },             // pedestal, room D
    { 11.875f, -13.125f, 13.125f, -11.875f },  // exit pillar, room C
};

/** How many solid boxes the level holds. */
static const int WORLD_BOX_COUNT = sizeof(WORLD_BOXES) / sizeof(WORLD_BOXES[0]);
```

### Breaking Down the Table

```c
#include "box.h"
```

`world.c` includes `box.h` so that it knows the type `Box` and the function `box_push`. The include is in the `.c` file and not in `world.h`, because nothing in `world.h` mentions a `Box`. A file should include only what it uses.

```c
/** The solid walls, crates and plinths, as printed by build_level.py. */
static const Box WORLD_BOXES[] = {
```

Four words, each doing a job:

| Word | What it does |
| ---- | ------------ |
| `static` | Only `world.c` can see the table. The game cannot reach in and change a wall. |
| `const` | Nothing may change it, ever. The walls do not move. |
| `Box` | Each element is one `Box`. |
| `WORLD_BOXES[]` | An array. The empty `[]` tells the compiler to count the rows itself. |

A **plinth** is another word for a pedestal: a low block that something stands on.

```c
    { -6.5f, 6.0f, 19.0f, 6.5f },       // outer wall, near side
```

One row is one `Box`. The four numbers fill the four fields in order: `min_x` = -6.5, `min_z` = 6.0, `max_x` = 19.0, `max_z` = 6.5. The `f` on each number makes it a `float`. This box is 25.5 m long in X and 0.5 m thick in Z: the wall behind you when the game starts.

The comments were aligned by the formatter, which is why they sit in ragged columns. They do not affect the program.

```c
static const int WORLD_BOX_COUNT = sizeof(WORLD_BOXES) / sizeof(WORLD_BOXES[0]);
```

`sizeof(WORLD_BOXES)` is the size of the whole table in bytes: 496. `sizeof(WORLD_BOXES[0])` is the size of one row: 16. And 496 / 16 = 31. The count is worked out by the compiler from the table itself, so the two can never disagree. Add a row and the count becomes 32 with no other change.

### The 31 rows, sorted

| Rows (index) | How many | What they are |
| ------------ | -------- | ------------- |
| 0 to 3 | 4 | The four outer walls, each one whole piece |
| 4 to 6 | 3 | The inner wall that runs along Z at x = 6.0 to 6.5, cut by two doorways into three pieces |
| 7 and 8 | 2 | The inner wall along X between rooms A and B, cut by one doorway into two pieces |
| 9 and 10 | 2 | The inner wall along X between rooms D and C, cut by one doorway into two pieces |
| 11 to 26 | 16 | Crate stacks: four in each of the four rooms |
| 27 to 29 | 3 | The pedestals in rooms A, B and D |
| 30 | 1 | The exit pillar in room C |
| | **31** | |

In an array the first row has index 0, as in Week 6. So "row 27" is the 28th row: the pedestal in room A.

### The floor plan

Here is the whole table drawn from above. Each character is half a meter wide and each line is one meter deep, so it is a sketch, not a scale drawing. `#` is a wall box, `cc` a crate stack, `pp` a pedestal and `XX` the exit pillar.

```
          x = -6.5       0          6.25         12.5         19
               |         |           |            |            |
   z = -19 --  ###################################################
               #                        #                        #
               #  cc                cc  #  cc                cc  #
               #                        #                        #
               #         Room B         #         Room C         #
               #                        #                        #
   z = -12.5   #           pp                       XX           #
               #                                                 #
               #                        #                        #
               #                        #                        #
               #                        #                        #
               #  cc                cc  #  cc                cc  #
   z = -6.25   ###########    #####################    ###########
               #                        #                        #
               #  cc                cc  #  cc                cc  #
               #                        #                        #
               #           pp           #                        #
               #                        #         Room D         #
               #         Room A                                  #
   z = 0       #           o                        pp           #
               #                        #                        #
               #                        #                        #
               #                        #                        #
               #  cc                cc  #  cc                cc  #
               #                        #                        #
   z = 6.5 --  ###################################################

               o = where the player starts, at (0, 0), facing up the page
```

Find three things on it:

- The four **gaps** in the inner walls. Those are the doorways. There is no box in a gap, so the player's center can pass.
- The `pp` straight above the `o`. That is row 27, the pedestal in room A. Walk forward from the start and it is the first thing you hit.
- The outer ring of `#`. It has no gaps. There is no way out of the level.

### How a wall is split around a doorway

Look at rows 7 and 8, the wall between rooms A and B:

```c
    { -6.0f, -6.5f, -1.125f, -6.0f },   // inner wall between A and B
    { 1.125f, -6.5f, 6.0f, -6.0f },     // inner wall between A and B
```

Both have the same Z edges, -6.5 and -6.0: they are two pieces of one wall. The first runs in X from -6.0 to -1.125. The second runs from 1.125 to 6.0. Between them is a gap from -1.125 to 1.125: the doorway, centered on x = 0.

```
   x = -6.0                -1.125        1.125                 6.0
        +---------------------+            +--------------------+   z = -6.5
        |        row 7        |    gap     |       row 8        |
        +---------------------+            +--------------------+   z = -6.0
                              <-- 2.25 m -->
```

The gap is 2.25 m wide. But in Week 14 you cut the doorway 2.5 m wide. Where did the other quarter of a meter go?

Into the frame. You gave each doorway a casing, and each casing post wraps 0.125 m into the hole. A post is solid. So the solid part on each side reaches 0.125 m further in than the bare wall does, and the opening you can really walk through is 2.5 - 2 × 0.125 = 2.25 m. Half of that is the **clear half-width**: 1.125 m. It is the 1.125 you see in the table eight times.

> **Stop and predict:** the gap is 2.25 m wide and the player is 0.7 m wide. How much room does the player's **center** have, side to side, in a doorway?

Grow each wall piece by 0.35 m and the gap for the center shrinks from both sides: 2.25 - 2 × 0.35 = 1.55 m. The center can be anywhere from x = -0.775 to x = 0.775. You will see 0.775 turn up in a real run in Part 7.

### How Blender wrote the table

Nobody typed those 31 rows by hand. The comment above the table says so: "as printed by build_level.py". The Blender script that builds the walls **also** writes down a rectangle for each one. Here is every piece of `engine/build_level.py` that takes part.

**The list**

```python
#: Every solid the player collides with, as name, min x, min z, max x, max z.
SOLIDS: list[tuple[str, float, float, float, float]] = []
```

`SOLIDS` is a Python **list**: a row of values that can grow. It starts empty, `[]`. The part after the colon is a type hint. It says each item will be a **tuple**, a fixed group of values, holding one string and four floats. The line that starts `#:` is a comment that describes the variable.

**The function that adds to it**

```python
def solid(name: str, x: tuple[float, float], z: tuple[float, float]) -> None:
    """Record a floor rectangle the player and drones cannot enter.

    Args:
        name: A comment for the box in world.c.
        x: The low and high X of the rectangle.
        z: The low and high Z of the rectangle.

    Returns:
        None.
    """
    SOLIDS.append((name, x[0], z[0], x[1], z[1]))
```

| Line | What it does |
| ---- | ------------ |
| `def solid(name: str, x: ..., z: ...) -> None:` | Starts a function with three parameters: a name, a pair of X values and a pair of Z values. `-> None` says it returns nothing. |
| The `"""..."""` block | The docstring: the function's description. Python does not run it. |
| `SOLIDS.append((name, x[0], z[0], x[1], z[1]))` | Adds one tuple to the end of the list. `x[0]` is the low X and `x[1]` the high X. |

Look at the order inside the tuple: name, low X, low Z, high X, high Z. After the name, that is exactly the order of the fields in the C struct `Box`. The Python and the C were written to match.

This function builds nothing in Blender. It makes no mesh. It only writes a note: "there is something solid here".

**The function that splits a wall**

```python
def spans(a: float, b: float, gaps: tuple[float, ...], half: float) -> list[tuple[float, float]]:
    """Split the line from a to b into solid parts, leaving each gap open.

    Args:
        a: The low end of the line, in meters.
        b: The high end of the line, in meters.
        gaps: The center of each gap to leave open.
        half: Half the width of every gap.

    Returns:
        The solid sub-spans as low, high pairs, sorted along the line.
    """
    edges = [a, b]
    for g in gaps:
        edges += [g - half, g + half]
    edges.sort()
    return [(edges[i], edges[i + 1]) for i in range(0, len(edges) - 1, 2)]
```

A **span** is a stretch of a line, from one point to another. This function takes a whole wall and hands back the solid stretches between its doorways.

| Line | What it does |
| ---- | ------------ |
| `edges = [a, b]` | Start a list with the two ends of the wall. |
| `for g in gaps:` | For the center of each doorway... |
| `edges += [g - half, g + half]` | ...add the doorway's two sides to the list. |
| `edges.sort()` | Put the whole list in order, smallest first. |
| `return [(edges[i], edges[i + 1]) for i in range(0, len(edges) - 1, 2)]` | Pair them up two at a time: the 1st with the 2nd, the 3rd with the 4th, and so on. |

The last line is a **list comprehension**: a compact way to build a list with a loop inside square brackets. `range(0, len(edges) - 1, 2)` counts 0, 2, 4, ... in steps of two.

Work it through for the long inner wall, the one with two doorways. It is called with `a` = -18.5, `b` = 6.0, `gaps` = (0.0, -12.5) and `half` = 1.125:

| Step | `edges` |
| ---- | ------- |
| Start | [-18.5, 6.0] |
| After the gap at 0.0 | [-18.5, 6.0, -1.125, 1.125] |
| After the gap at -12.5 | [-18.5, 6.0, -1.125, 1.125, -13.625, -11.375] |
| After `sort()` | [-18.5, -13.625, -11.375, -1.125, 1.125, 6.0] |
| Paired | (-18.5, -13.625), (-11.375, -1.125), (1.125, 6.0) |

Three solid stretches. Now look at rows 4, 5 and 6 of the C table. Their Z values are -18.5 to -13.625, -11.375 to -1.125, and 1.125 to 6.0. The same six numbers.

Why does sorting and pairing work? Walk along the wall from the low end. You pass: start of wall, start of a gap, end of that gap, start of the next gap, end of that gap, end of wall. Solid stretches lie between the 1st and 2nd points, the 3rd and 4th, the 5th and 6th.

**The lines in `wall` that record the solids**

The function `wall` raises one wall in Blender. You read its drawing part in Week 14. These are the lines of it that matter this week:

```python
    clear = DOOR_W / 2.0 - CASE_LAP
```

```python
    for s in spans(run[0], run[1], doors, clear):
        x, z = (s, fixed) if along_x else (fixed, s)
        solid(name, x, z)
```

| Line | What it does |
| ---- | ------------ |
| `clear = DOOR_W / 2.0 - CASE_LAP` | 2.5 / 2 - 0.125 = 1.125. The clear half-width, with the casing post counted as solid. |
| `for s in spans(run[0], run[1], doors, clear):` | Split the wall's length into solid stretches, leaving a gap of `clear` each side of each doorway. `s` is one stretch: a (low, high) pair. |
| `x, z = (s, fixed) if along_x else (fixed, s)` | `fixed` is the wall's thickness as a (low, high) pair. If the wall runs along X, the stretch is its X and the thickness is its Z. If it runs along Z, the other way round. |
| `solid(name, x, z)` | Record the rectangle. |

`a if test else b` is Python's own conditional operator. It does the job that `test ? a : b` does in C.

> **Watch out:** `wall` calls `spans` **twice**. Once with `DOOR_W / 2.0`, which is 1.25, to cut the hole in the wall you **see**. Once with `clear`, 1.125, for the rectangle you **feel**. The visible wall stops 1.25 m from the doorway's center. The solid box stops 1.125 m from it, so that it covers the casing post as well. This is the collision copy agreeing with the picture, not copying it.

**The seven walls**

```python
    lo, hi = -HALF, PITCH + HALF
    far, near = -PITCH - HALF, HALF
    wall("OuterNear", (near, near + WALL_T), (lo - WALL_T, hi + WALL_T), True, mat)
    wall("OuterFar", (far - WALL_T, far), (lo - WALL_T, hi + WALL_T), True, mat)
    wall("OuterLeft", (lo - WALL_T, lo), (far, near), False, mat)
    wall("OuterRight", (hi, hi + WALL_T), (far, near), False, mat)
    wall("InnerV", (HALF, HALF + WALL_T), (far, near), False, mat, (0.0, -PITCH))
    wall("InnerHL", (-HALF - WALL_T, -HALF), (lo, HALF), True, mat, (0.0,))
    wall("InnerHR", (-HALF - WALL_T, -HALF), (HALF + WALL_T, hi), True, mat, (PITCH,))
```

This is the body of `build_walls`. `HALF` is 6.0 (half a room), `PITCH` is 12.5 (one room plus one wall) and `WALL_T` is 0.5 (the wall thickness). So `lo` = -6.0, `hi` = 18.5, `far` = -18.5 and `near` = 6.0.

Each call gives a name, the wall's thickness as a pair, its length as a pair, whether it runs along X, the materials, and last the centers of its doorways if it has any.

| Call | Doorways | Solid pieces | Rows of the C table |
| ---- | -------- | ------------ | ------------------- |
| `OuterNear` | none | 1 | 0 |
| `OuterFar` | none | 1 | 1 |
| `OuterLeft` | none | 1 | 2 |
| `OuterRight` | none | 1 | 3 |
| `InnerV` | at z = 0.0 and z = -12.5 | 3 | 4, 5, 6 |
| `InnerHL` | at x = 0.0 | 2 | 7, 8 |
| `InnerHR` | at x = 12.5 | 2 | 9, 10 |
| | | **11** | |

Check the first one by hand. `OuterNear` has thickness (6.0, 6.5), length (-6.5, 19.0), and runs along X. With no doorways, `spans` returns the whole length as one stretch. So x = (-6.5, 19.0) and z = (6.0, 6.5), and `solid` records (-6.5, 6.0, 19.0, 6.5). That is row 0.

**The crates, the pedestals and the pillar**

A crate stack is built by `crate_stack`. Its last line is:

```python
    solid("crate", (x - 0.5, x + 0.5), (z - 0.5, z + 0.5))
```

A square one meter on a side, centered on the stack. The stack is a big crate with a small crate on top, but the small one sits inside the big one's outline, so one square covers both.

`build_furniture` places them:

```python
    for r, (cx, cz) in enumerate(ROOMS):
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                crate_stack(f"R{r}Crate{sx}{sz}", cx + sx * 4.5, cz + sz * 4.5, mat["crate"])
    for i, (x, z) in enumerate(PEDESTALS):
        pedestal(f"Pedestal{i}", x, z, mat)
    solid("exit pillar", (PITCH - 0.625, PITCH + 0.625), (-PITCH - 0.625, -PITCH + 0.625))
```

| Line | What it does |
| ---- | ------------ |
| `for r, (cx, cz) in enumerate(ROOMS):` | For each of the four rooms. `enumerate` hands out a counter `r` along with each room's center (`cx`, `cz`). |
| `for sx in (-1.0, 1.0):` | For the left side and the right side of the room. |
| `for sz in (-1.0, 1.0):` | For the far side and the near side. |
| `crate_stack(..., cx + sx * 4.5, cz + sz * 4.5, ...)` | Put a stack 4.5 m from the room's center in each direction. 4 rooms × 2 × 2 = 16 stacks. |
| `for i, (x, z) in enumerate(PEDESTALS):` | For each of the three pedestal places: (0, -3), (0, -12.5) and (12.5, 0). |
| `pedestal(f"Pedestal{i}", x, z, mat)` | Build it. The last line of `pedestal` is `solid("pedestal", (x - 0.5, x + 0.5), (z - 0.5, z + 0.5))`: another one-meter square. |
| `solid("exit pillar", ...)` | One more square, 1.25 m on a side, centered on room C at (12.5, -12.5). |

The exit pillar's line is different from the others: it records a solid but builds **nothing**. The pillar is a separate model that a later week loads and draws. Its place in the collision copy is reserved now, so you will bump into an invisible square in the middle of room C this week. That is not a bug. It is a wall waiting for its picture.

Room A's first crate: `cx` = 0, `cz` = 0, `sx` = -1, `sz` = -1. Center (-4.5, -4.5). Square from -5.0 to -4.0 on both axes. Row 11 of the table is `{ -5.0f, -5.0f, -4.0f, -4.0f }`.

11 wall pieces + 16 crates + 3 pedestals + 1 pillar = 31.

**The function that prints the table**

```python
def print_solids() -> None:
    """Print the collision boxes as the C table world.c holds.

    Returns:
        None.
    """
    for name, x0, z0, x1, z1 in SOLIDS:
        print(f"    {{ {x0}f, {z0}f, {x1}f, {z1}f }},  // {name}")
```

| Line | What it does |
| ---- | ------------ |
| `for name, x0, z0, x1, z1 in SOLIDS:` | Walk the list. Each tuple is unpacked into five variables at once. |
| `print(f"...")` | Print one line of text. |

The string is an **f-string**: text with an `f` in front, in which `{x0}` is replaced by the value of `x0`. That raises a problem, because the line must also print real curly braces for C. Inside an f-string a doubled brace, `{{`, prints one real `{`. Read the string piece by piece:

| Piece | What it prints |
| ----- | -------------- |
| four spaces | The indent of a row in the C table |
| `{{ ` | `{ ` |
| `{x0}f, ` | The low X, then the letter `f`, a comma and a space: `-6.5f, ` |
| `{z0}f, {x1}f, {z1}f ` | The other three numbers the same way |
| `}},` | `},` |
| `  // {name}` | A C comment with the wall's name |

Python is writing C. This is called **code generation**: one program printing the source code of another.

### Run it yourself

The full `build_level.py` takes minutes, because it also bakes the lightmap. To see only the table, this week's folder has a small script, `solids.py`, that runs just the two builders that record solids and then calls the real `print_solids`:

```python
#!/usr/bin/env python3
r"""Print the level's collision boxes, the table that world.c holds.

Week 19 teaches collision. The solid boxes the player bumps into are not typed
by hand: ``engine/build_level.py`` records one floor rectangle for every wall
piece, crate stack, pedestal and the exit pillar as it builds them, and
``print_solids`` prints them as rows of C. This script imports that module,
runs only the two builders that record solids (the walls and the furniture),
and prints the table. It skips the trim, the lightmap bake and the export, so
it runs in a second or two and writes no file at all.

Run it headless, with no Blender window, from the ``WEEK019`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python solids.py
"""

from __future__ import annotations

import sys
from pathlib import Path

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import build_level as bl  # noqa: E402 (needs the path line above first)


def main() -> None:
    """Build the walls and the furniture, then print their solid boxes.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = bl.build_materials()
    bl.build_walls(mat)
    bl.build_furniture(mat)
    print(f"solids: {len(bl.SOLIDS)}")
    bl.print_solids()


if __name__ == "__main__":
    main()
```

### Breaking Down `solids.py`

| Lines | What they do |
| ----- | ------------ |
| `#!/usr/bin/env python3` | The shebang: says the file is a Python 3 script. |
| The `r"""..."""` block | The module docstring: what the script is for and how to run it. The `r` in front lets it hold a backslash as plain text. |
| `from __future__ import annotations` | Lets the type hints be written in the modern style on any Python 3. |
| `import sys` and `from pathlib import Path` | `sys` holds the list of folders Python searches for modules. `Path` is a tidy way to work with folder names. |
| `HERE: Path = Path(__file__).resolve().parent` | The folder this script is in: `WEEK019`. |
| `sys.path.insert(0, str(HERE.parent / "engine"))` | Puts `../engine` at the front of Python's search list, so the next line can find `build_level.py`. |
| `import build_level as bl` | Loads the real level script as a module, under the short name `bl`. Its `main` does not run, because of the `if __name__` line at its own end. |
| `bl.clear_scene()` | Empties the Blender scene, and empties `SOLIDS`. |
| `mat = bl.build_materials()` | Makes the materials. The wall and crate builders need to be handed them. |
| `bl.build_walls(mat)` | Raises the seven walls. Records 11 solids. |
| `bl.build_furniture(mat)` | Places the crates and pedestals. Records 20 more. |
| `print(f"solids: {len(bl.SOLIDS)}")` | Prints how many were recorded. `len` gives the length of a list. |
| `bl.print_solids()` | The real function from the engine, quoted above. |
| `if __name__ == "__main__": main()` | Run `main` only when this file is started as a script, not when it is imported. |

From the `WEEK019` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python solids.py
```

`--background` keeps Blender's window shut. Blender prints some lines of its own, and among them:

```
solids: 31
    { -6.5f, 6.0f, 19.0f, 6.5f },  // OuterNear
    { -6.5f, -19.0f, 19.0f, -18.5f },  // OuterFar
    { -6.5f, -18.5f, -6.0f, 6.0f },  // OuterLeft
    { 18.5f, -18.5f, 19.0f, 6.0f },  // OuterRight
    { 6.0f, -18.5f, 6.5f, -13.625f },  // InnerV
    { 6.0f, -11.375f, 6.5f, -1.125f },  // InnerV
    { 6.0f, 1.125f, 6.5f, 6.0f },  // InnerV
    { -6.0f, -6.5f, -1.125f, -6.0f },  // InnerHL
    { 1.125f, -6.5f, 6.0f, -6.0f },  // InnerHL
    { 6.5f, -6.5f, 11.375f, -6.0f },  // InnerHR
    { 13.625f, -6.5f, 18.5f, -6.0f },  // InnerHR
    { -5.0f, -5.0f, -4.0f, -4.0f },  // crate
    { -5.0f, 4.0f, -4.0f, 5.0f },  // crate
    { 4.0f, -5.0f, 5.0f, -4.0f },  // crate
    { 4.0f, 4.0f, 5.0f, 5.0f },  // crate
    { -5.0f, -17.5f, -4.0f, -16.5f },  // crate
    { -5.0f, -8.5f, -4.0f, -7.5f },  // crate
    { 4.0f, -17.5f, 5.0f, -16.5f },  // crate
    { 4.0f, -8.5f, 5.0f, -7.5f },  // crate
    { 7.5f, -17.5f, 8.5f, -16.5f },  // crate
    { 7.5f, -8.5f, 8.5f, -7.5f },  // crate
    { 16.5f, -17.5f, 17.5f, -16.5f },  // crate
    { 16.5f, -8.5f, 17.5f, -7.5f },  // crate
    { 7.5f, -5.0f, 8.5f, -4.0f },  // crate
    { 7.5f, 4.0f, 8.5f, 5.0f },  // crate
    { 16.5f, -5.0f, 17.5f, -4.0f },  // crate
    { 16.5f, 4.0f, 17.5f, 5.0f },  // crate
    { -0.5f, -3.5f, 0.5f, -2.5f },  // pedestal
    { -0.5f, -13.0f, 0.5f, -12.0f },  // pedestal
    { 12.0f, -0.5f, 13.0f, 0.5f },  // pedestal
    { 11.875f, -13.125f, 13.125f, -11.875f },  // exit pillar
```

> **Stop and predict:** compare this with the table in `world.c`. Are the numbers the same? Is anything different?

All 124 numbers are the same, in the same order. Only the comments differ. Blender prints each wall's script name, such as `InnerV`. In `world.c` those were rewritten by hand into plain words, such as "inner wall between B and C", and the formatter lined them up. Comments are for people; the compiler never sees them.

> **Look deeper:** this is why the level's sizes are all halves, quarters and eighths of a meter. A number like 1.125 is stored exactly in a `float`. Python prints it as `1.125`, C reads it back as exactly 1.125, and the solid box ends precisely where the casing post does. A number like 1.1 cannot be stored exactly, and the two copies of the level would disagree by a hair.

---

## Part 6: `world_collide`: One Loop

The table needs one function to use it. It is declared in `world.h`:

```c
/**
 * @brief Push the player out of every solid wall and crate.
 * @param pos The player position to keep clear; X and Z may change.
 * @param radius How wide the player is, in meters.
 * @return Nothing.
 */
void world_collide(Vector3 *pos, float radius);
```

and defined in `world.c`:

```c
void world_collide(Vector3 *pos, float radius)
{
    for (int i = 0; i < WORLD_BOX_COUNT; i++) {
        box_push(WORLD_BOXES[i], pos, radius);
    }
}
```

### Breaking Down `world_collide`

```c
void world_collide(Vector3 *pos, float radius)
{
```

It takes the same last two parameters as `box_push`: a pointer to the position, and a radius. It does not take a box. It knows the boxes already; they are in its own file.

```c
    for (int i = 0; i < WORLD_BOX_COUNT; i++) {
```

The counting loop from Week 5. `i` runs from 0 to 30: once for each row.

```c
        box_push(WORLD_BOXES[i], pos, radius);
    }
}
```

Push the player out of box `i`. `WORLD_BOXES[i]` is copied into `box_push`'s parameter `box`: 16 bytes. `pos` is passed straight on. It is already a pointer, so every one of the 31 calls works on the **same** real position.

That last point matters. The boxes are not tested against where the player was at the start of the loop. Each box sees the position as the boxes before it left it. If box 0 moves the player, box 1 tests the moved player.

### How much work is this?

31 calls a frame, 60 frames a second: 1,860 calls a second. Almost every call ends at its first or second comparison. Compare that with the 1,131,960 triangle tests of Part 1. A modern Mac does not notice 1,860 comparisons.

> **Look deeper:** a game with ten thousand boxes could not afford to test every one. It would first sort the boxes into a grid and test only the ones near the player. With 31 boxes, the simple loop is the right answer. Do not build a clever thing where a plain thing will do.

### What happens in a corner?

In a corner of a room the player can be inside **two** keep-out zones at once: one wall's and the other's. The loop handles it with no extra code, because each box fixes one coordinate.

Put the center at (-5.9, 5.9), deep in the near-left corner of room A.

| Box | Its grown edge that matters | What `box_push` does | Position after |
| --- | --------------------------- | -------------------- | -------------- |
| Row 0, the near outer wall | `lz` = 6.0 - 0.35 = 5.65 | `pz` = 0.25 is the smaller depth: z becomes 5.65 | (-5.9, 5.65) |
| Row 1, the far outer wall | | Outside: nothing | (-5.9, 5.65) |
| Row 2, the left outer wall | `hx` = -6.0 + 0.35 = -5.65 | `px` = 0.25 is the smaller depth: x becomes -5.65 | (-5.65, 5.65) |
| Rows 3 to 30 | | Outside: nothing | (-5.65, 5.65) |

Two boxes, two pushes, one clean corner. In Week 19a you will set a counter on the call to `box_resolve`, run one frame from this spot, and read `hit count = 2`.

---

## Part 7: Walk First, Then Collide

### Who calls `world_collide`?

Not the player module. This surprises people, so look at the real code. Here are the two functions of `player.c` that move the player. You read them in Week 12; they are unchanged.

```c
static void player_step(Player *player, Vector3 dir, float dist)
{
    player->position.x += dir.x * dist;
    player->position.z += dir.z * dist;
}
```

```c
void player_walk(Player *player, float dt)
{
    float step = PLAYER_SPEED * dt;
    Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
    Vector3 right = player_right(player);
    if (IsKeyDown(KEY_W)) player_step(player, flat, step);
    if (IsKeyDown(KEY_S)) player_step(player, flat, -step);
    if (IsKeyDown(KEY_D)) player_step(player, right, step);
    if (IsKeyDown(KEY_A)) player_step(player, right, -step);
}
```

| Line | What it does |
| ---- | ------------ |
| `float step = PLAYER_SPEED * dt;` | How far to move this frame. `PLAYER_SPEED` is 4.0 m a second. At 60 frames a second `dt` is 1/60, so a step is 0.0667 m: under 7 cm. |
| `Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };` | The direction the player faces, flat on the floor. With `yaw` 0 it is (0, 0, -1): straight up the map. |
| `Vector3 right = player_right(player);` | The direction to the player's right. |
| The four `if` lines | For each key that is held down, move one step forward, back, right or left. |
| `player->position.x += dir.x * dist;` and the Z line | The move itself: add the direction, scaled by the distance, to X and to Z. |

Read those functions again and look for a wall. There is none. `player_walk` does not know that walls exist. It does not include `world.h`. It moves the player wherever the keys say, into a wall or through it. That is exactly what you saw last week.

This is a design choice, and a good one. The player module knows about the player. The world module knows about the walls. Neither knows about the other. The only code that knows both is the game.

### The one new line

Here is `game_move` in this week's `game.c`:

```c
static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    world_collide(&game->player.position, PLAYER_RADIUS);
}
```

The third line is new this week. It is the whole of the change.

| Line | What it does |
| ---- | ------------ |
| `player_turn(&game->player, dt);` | Aim with the mouse or the arrow keys. This changes `yaw` and `pitch` only. |
| `player_walk(&game->player, dt);` | Step. The player may now be a few centimeters inside a wall. |
| `world_collide(&game->player.position, PLAYER_RADIUS);` | Put them back outside. |

`&game->player.position` reads from the right: the `position` inside the `player` inside the thing `game` points to, and then `&` takes its address. So `world_collide` gets a pointer to the real position, and through it `box_push` and `box_resolve` change the real player.

So the method is: **move first, fix it afterwards.** For a moment in the middle of every frame near a wall, the player really is inside the wall. Nobody ever sees it, because the frame is not drawn until `game_move` has finished.

```
   start of frame         after player_walk        after world_collide        drawn
        o   | wall             o| wall                  o   | wall
            |                  :|  (center in           :   |              the player
   0.35 --> :                  :|   the zone)           :   |              sees only
            |                   |                           |              this one
```

> **Stop and predict:** what would happen if the two lines were the other way round: `world_collide` first, then `player_walk`?

The collision would fix the position left over from the last frame, and then the walk would step into the wall again. Every frame would be **drawn** with the player up to 7 cm inside the keep-out zone. You would see the view shudder against the wall, and at a corner you could see through it.

### Watching it happen: straight into a wall

The numbers in this part are real. They were printed by a test copy of this week's program with two changes: the W key is held down by code, and every frame is exactly 1/60 of a second, so the sums come out the same every time. A `printf` after `player_walk` shows where the walk put the player. Another after `world_collide` shows where the collision left them.

First, face the left outer wall of room A from 1 m away and hold W. The player starts at x = -5.0, z = 2.0, and the wall's face is at x = -6.0.

```
wall frame  8 walked x=-5.533333 z=2.000000  collided x=-5.533333 z=2.000000
wall frame  9 walked x=-5.599999 z=2.000000  collided x=-5.599999 z=2.000000
wall frame 10 walked x=-5.666666 z=2.000000  collided x=-5.650000 z=2.000000
wall frame 11 walked x=-5.716667 z=2.000000  collided x=-5.650000 z=2.000000
wall frame 12 walked x=-5.716667 z=2.000000  collided x=-5.650000 z=2.000000
wall frame 13 walked x=-5.716667 z=2.000000  collided x=-5.650000 z=2.000000
```

| Frame | What happened |
| ----- | ------------- |
| 8 and 9 | Still in open floor. The walk and the collision agree: nothing to fix. Each step is 0.066667 m. |
| 10 | The walk reached x = -5.666666. That is past the zone's edge at -5.65. The collision set x back to -5.65. This is worked example 1 from Part 3, to the digit. |
| 11 onward | Every frame is the same. The walk steps from -5.65 to -5.716667, a full 0.0667 m into the zone. The collision puts x back at -5.65. |

The player is not "stopped". W is still held and `player_walk` still moves them every frame. They are walking on the spot: one step in, one step back, sixty times a second. From outside it looks like standing still, 0.35 m from the wall.

### Watching it happen: the pedestal

Start the game and hold W without touching anything else. The player starts at (0, 0) facing the pedestal in room A, whose near face is at z = -2.5.

```
pedestal frame 31 walked x=0.000000 z=-2.066667  collided x=0.000000 z=-2.066667
pedestal frame 32 walked x=0.000000 z=-2.133334  collided x=0.000000 z=-2.133334
pedestal frame 33 walked x=0.000000 z=-2.200001  collided x=0.000000 z=-2.150000
pedestal frame 34 walked x=0.000000 z=-2.216667  collided x=0.000000 z=-2.150000
pedestal frame 35 walked x=0.000000 z=-2.216667  collided x=0.000000 z=-2.150000
```

After 33 frames, a little over half a second, the player is held at z = -2.15. That is -2.5 + 0.35: the pedestal's face plus the radius. A block that comes up to your knee has stopped you like a wall, as Part 2 said it would.

### Sliding: the gift

Now the best part of the week. Start at the same spot, x = -5.0, z = 2.0, but face the wall at a slant: half left, half forward. Hold W.

```
slide frame 12 walked x=-5.565687 z=1.434314  collided x=-5.565687 z=1.434314
slide frame 13 walked x=-5.612828 z=1.387174  collided x=-5.612828 z=1.387174
slide frame 14 walked x=-5.659968 z=1.340033  collided x=-5.650000 z=1.340033
slide frame 15 walked x=-5.697141 z=1.292893  collided x=-5.650000 z=1.292893
slide frame 16 walked x=-5.697141 z=1.245752  collided x=-5.650000 z=1.245752
slide frame 17 walked x=-5.697141 z=1.198612  collided x=-5.650000 z=1.198612
```

Look at the two columns on the right, from frame 14 on.

- **x is stuck** at -5.65. The wall holds it.
- **z keeps changing**: 1.340, 1.293, 1.246, 1.199. It drops by 0.047 every frame.

The player is **sliding** along the wall. And there is not one line of code anywhere that says "slide". Where does it come from?

From the sentence you were told to remember in Part 3: `box_resolve` changes only **one** coordinate. The walk moved the player 0.047 m in X and 0.047 m in Z. The X part went into the wall, and the push-out took it back. The Z part ran **along** the wall, and nothing took it back.

```
   one frame of a slanted walk into a wall (top view)

        wall |
             |           1 = start of the frame
             |2 . 3      2 = after player_walk: left and up the map,
             | \  :          into the keep-out zone
             |  \ :      3 = after world_collide: X put back, Z kept
             |   \:
             |    1      from 1 to 3 the player has moved
             |           straight along the wall
```

| | X | Z |
| --- | --- | --- |
| The walk wanted | -0.047 | -0.047 |
| The push-out gave back | +0.047 | 0 |
| What is left | 0 | -0.047 |

The motion **into** the wall is cancelled. The motion **along** the wall survives. That is all sliding is.

It matters more than you might think. Without it, brushing a wall at any angle would stop you dead, as if the walls were coated in glue. Every doorway would be a trap. Games that feel good to walk around in all slide, and here it fell out of thirteen lines for free.

> **Look deeper:** the slide is slower than a free walk. The player covers 0.047 m a frame along the wall, not 0.067, because the other part of each step is thrown away. Meet a wall at a steeper angle and you slide slower. Meet it head on and you do not slide at all. That is also how it feels in real life.

### Through the doorway, and not through the post

Stand in room A at (0, -5), facing the doorway to room B, and hold W. The wall between the rooms runs from z = -6.5 to z = -6.0.

```
doorway frame 15 walked x=0.000000 z=-5.999999  collided x=0.000000 z=-5.999999
doorway frame 20 walked x=0.000000 z=-6.333332  collided x=0.000000 z=-6.333332
doorway frame 25 walked x=0.000000 z=-6.666665  collided x=0.000000 z=-6.666665
doorway frame 40 walked x=0.000000 z=-7.666664  collided x=0.000000 z=-7.666664
```

The two columns agree on every line. The player walked through z = -6.0, through -6.5, and out the other side into room B, and no box ever touched them. At x = 0 they are in the gap.

Now start 0.9 m to the right, at (0.9, -5), and do the same.

```
doorpost frame  9 walked x=0.900000 z=-5.599999  collided x=0.900000 z=-5.599999
doorpost frame 10 walked x=0.900000 z=-5.666666  collided x=0.900000 z=-5.650000
doorpost frame 11 walked x=0.900000 z=-5.716667  collided x=0.900000 z=-5.650000
```

Stopped at z = -5.65. At x = 0.9 the player's center is still inside the 2.25 m opening, which reaches out to x = 1.125. But the center may only go as far as 1.125 - 0.35 = 0.775. At 0.9, the right-hand side of the circle would be inside the post.

Last, stand in the middle of the doorway at (0, -6.25) and step right with D.

```
strafe frame 11 walked x=0.733333 z=-6.250000  collided x=0.733333 z=-6.250000
strafe frame 12 walked x=0.800000 z=-6.250000  collided x=0.775000 z=-6.250000
strafe frame 13 walked x=0.841667 z=-6.250000  collided x=0.775000 z=-6.250000
```

There is the 0.775 you predicted in Part 5. To move sideways without turning is called to **strafe**.

### What this collision gets wrong

You have seen the first weakness: square corners. Here is the second, and it is more serious.

The method only works if each step is **small**. `box_resolve` assumes the nearest edge of the zone is the one the player came in through. Suppose one step were huge.

A wall is 0.5 m thick. Grown by 0.35 on each side, its keep-out zone is 1.2 m thick. The middle of the zone is 0.6 m in.

| The step into the wall | Where the center lands | What `box_resolve` does |
| ---------------------- | ---------------------- | ----------------------- |
| Under 0.6 m | In the near half of the zone | Pushes it back the way it came. Correct. |
| 0.6 m to 1.2 m | In the far half of the zone | The **far** edge is nearer. Pushes it out the **other side** of the wall. |
| Over 1.2 m | Right past the zone | Nothing. The player is through. |

Passing through a wall because one step was too long is called **tunnelling**. How long must a frame be for a 0.6 m step? 0.6 m at 4.0 m a second is 0.15 seconds. At 60 frames a second a frame is 0.0167 seconds, nine times shorter. So in normal play it cannot happen. But if the Mac freezes for a fifth of a second while you hold W against an outer wall, you could find yourself outside the level, looking at the back of it.

The fix is one line: never let `dt` be more than a small limit. It is one of this week's Hard exercises.

---

## Part 8: The Code of This Week

This week's folder holds nine C files. Six are unchanged copies from the `engine` folder:

| File | What it is | Where it was taught |
| ---- | ---------- | ------------------- |
| `box.h`, `box.c` | The box and `box_push` | This week, Part 4 |
| `world.h`, `world.c` | The level, its shader, the table and `world_collide` | Week 18, and Parts 5 and 6 of this week |
| `player.h`, `player.c` | The player, walking, turning and the camera | Week 12 |

The other three are the game itself: `game.h`, `game.c` and `main.c`. Here they are in full.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 19: the player walking the loaded
 *       level, held out of every wall, crate and pedestal, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
} Game;

/**
 * @brief Open the window, load the level, and reset.
 * @param game The game to start.
 * @return Nothing.
 */
void game_start(Game *game);

/**
 * @brief Run frames until the window is closed.
 * @param game The game to run.
 * @return Nothing.
 */
void game_run(Game *game);

/**
 * @brief Unload everything and close the window.
 * @param game The game to stop.
 * @return Nothing.
 */
void game_stop(Game *game);

#endif /* GAME_H */
```

### Breaking Down `game.h`

| Lines | What they do |
| ----- | ------------ |
| The `/* ... */` block | The file header. Its `Desc` says what the game can do by the end of this week. |
| `#ifndef GAME_H`, `#define GAME_H`, and `#endif` at the bottom | The header guard. |
| `#include <raylib.h>` | Brings in raylib's types for every file that includes `game.h`. |
| `#include "player.h"` | The struct below holds a `Player`, so the compiler must know how big a `Player` is. |
| `typedef struct Game {` | Begins the one struct that holds the whole running game. |
| `Player player;` | The player: a position, a yaw and a pitch. Still the only field. |
| `} Game;` | Ends the struct and names the type `Game`. |
| `void game_start(Game *game);` | Open the window, load the level, put the player at the start. |
| `void game_run(Game *game);` | Run frames until the window closes. |
| `void game_stop(Game *game);` | Give everything back and close the window. |

Notice what is **not** here. There is no list of walls in `Game`, and no `#include "world.h"` or `#include "box.h"`. The walls never change, so they are not part of the game's state. They live as a `const` table inside `world.c`. `Game` holds only things that change while you play. Next week it gains the doors, because a door moves.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 19: the player walking the loaded
 *       level, held out of every wall, crate and pedestal, run as one loop.
 * Created: 2026-12-30
 */

#include "game.h"

#include "world.h"

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 19: Collision");
    SetTargetFPS(60);
    DisableCursor();
}

/**
 * @brief Put the player back to the start.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    player_init(&game->player);
}

/**
 * @brief Turn and walk the player, then hold them out of the walls.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    world_collide(&game->player.position, PLAYER_RADIUS);
}

/**
 * @brief Advance the game one frame.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_update(Game *game, float dt)
{
    game_move(game, dt);
}

/**
 * @brief Draw the whole 3D scene: the level.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    EndMode3D();
}

/**
 * @brief Draw the screen overlay: the one-line controls hint.
 * @return Nothing.
 */
static void game_hud(void)
{
    DrawText("Mouse aim, WASD move", 20, 20, 18, GRAY);
}

/**
 * @brief Draw one whole frame: the 3D scene, then the screen text.
 * @param game The game to draw.
 * @return Nothing.
 */
static void game_draw(Game *game)
{
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(camera);
    game_hud();
    EndDrawing();
}

/**
 * @brief Run one frame: advance the game, then draw it.
 * @param game The game to run.
 * @return Nothing.
 */
static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}

void game_start(Game *game)
{
    game_open_window();
    world_load();
    game_reset(game);
}

void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}

void game_stop(Game *game)
{
    (void)game;
    world_unload();
    CloseWindow();
}
```

### Breaking Down `game.c`

Each function is named in bold, in the order it appears in the file.

**The includes**

```c
#include "game.h"

#include "world.h"
```

The file's own header first. It brings `player.h` and `raylib.h` with it. Then `world.h`, for `world_load`, `world_collide`, `world_draw` and `world_unload`. `game.c` does **not** include `box.h`. It never names a `Box`. It asks the world to do the colliding and does not care how.

**`game_open_window`**

| Line | What it does |
| ---- | ------------ |
| `SetConfigFlags(FLAG_MSAA_4X_HINT);` | Asks for smoothed edges. It must come before the window opens. |
| `InitWindow(1600, 900, "C From Zero - Week 19: Collision");` | Opens a window 1600 pixels wide and 900 tall, with this week's title. |
| `SetTargetFPS(60);` | Asks for 60 frames a second, so `dt` is near 1/60 and a step is near 0.067 m. Part 7 showed why small steps matter. |
| `DisableCursor();` | Hides the mouse pointer and keeps it in the window, so the mouse can aim. |

**`game_reset`**

```c
    player_init(&game->player);
```

Put the player at (0, 1.7, 0), facing up the map. That spot is in open floor in the middle of room A, outside every keep-out zone. A game must never start the player inside a wall.

**`game_move`**

```c
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    world_collide(&game->player.position, PLAYER_RADIUS);
```

The heart of the week, taken apart in Part 7: aim, step, then put the player back outside anything solid. `PLAYER_RADIUS` is the 0.35 from `player.h`. Without the third line this is last week's program, and you walk through walls.

**`game_update`**

```c
    game_move(game, dt);
```

The whole update half of a frame. A function that only calls one other function looks pointless. It is a place being kept. Next week a second line joins it, for the E key.

**`game_draw_world`**

| Line | What it does |
| ---- | ------------ |
| `BeginMode3D(camera);` | Start drawing in 3D, as seen through this camera. |
| `world_draw(camera);` | Draw the level with its shader. |
| `EndMode3D();` | Go back to flat 2D drawing. |

Notice that nothing here draws the 31 boxes. The collision copy is never shown.

**`game_hud`**

```c
    DrawText("Mouse aim, WASD move", 20, 20, 18, GRAY);
```

One line of grey help text, 20 pixels in from the left and 20 down from the top, 18 pixels tall. It is drawn after the 3D scene, so it lies on top of it. Last week's crosshair is gone on purpose: we put it away until the shooting week (Week 27).

**`game_draw`**

| Line | What it does |
| ---- | ------------ |
| `Camera3D camera = player_camera(&game->player);` | Build this frame's camera from the player's position and aim. The position is the one `world_collide` has already fixed. |
| `BeginDrawing();` | Start the frame. |
| `ClearBackground((Color){ 8, 10, 14, 255 });` | Wipe it to a very dark blue-grey. |
| `game_draw_world(camera);` | The 3D scene. |
| `game_hud();` | The text on top. |
| `EndDrawing();` | Show the finished frame, and wait so the game holds 60 frames a second. |

**`game_frame`**

```c
    game_update(game, GetFrameTime());
    game_draw(game);
```

One frame: update, then draw. `GetFrameTime` gives the seconds the last frame took. That number is the `dt` that reaches `player_walk` and sets the size of the step. The order of these two lines is why you never see the player inside a wall: all the moving and fixing is over before anything is drawn.

**`game_start`**

```c
    game_open_window();
    world_load();
    game_reset(game);
```

The window must open first, because a shader and a model can only be loaded once a window exists. Then the level. Then the player.

**`game_run`**

```c
    while (!WindowShouldClose()) {
        game_frame(game);
    }
```

The game loop from Week 10. `WindowShouldClose` becomes true when you press Esc or close the window.

**`game_stop`**

```c
    (void)game;
    world_unload();
    CloseWindow();
```

The first line is odd. `game_stop` takes a `game` parameter, but this week it has nothing of the game's to give back, so it never uses it. With `-Wextra` the compiler warns about a parameter that is never used. `(void)game;` is the usual way to answer: it mentions `game` once and throws the value away. It makes no machine code. It only tells the compiler, and the next reader, "I know, and I meant it." Next week `game_stop` unloads the door model through `game`, and this line goes.

Then the level is unloaded and the window is closed, in the reverse of the order they were made.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 19 game: step into the engine folder for the
 *       assets, open the game, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 19 game: walk the level, stopped by walls.
 * @return Zero when the program ends well.
 */
int main(void)
{
    Game game;
    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

### Breaking Down `main.c`

| Line | What it does |
| ---- | ------------ |
| `#include "game.h"` | One include is enough. It brings in `raylib.h` for the three raylib functions used below. |
| `Game game;` | The one variable that holds the whole game. It lives in `main` for the whole run. |
| `ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));` | Make `../engine`, measured from the folder the program is in, the working directory. After this, `assets/level.glb` means `engine/assets/level.glb`. Without it nothing would load. |
| `game_start(&game);` | Open and load everything. `&game` passes the address, so the functions work on this `game` and not on a copy. |
| `game_run(&game);` | Run frames until the window closes. |
| `game_stop(&game);` | Unload and close. |
| `return 0;` | Tell the shell that all went well. |

`main` has not changed in shape since last week, and it will not change again. Everything new goes into the modules.

---

## Part 9: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the game with solid walls.
#
# BRIEF:
# make        builds walk, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := walk

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week
SOURCES := main.c game.c world.c player.c box.c

# Build the program by default
all: $(PROGRAM)

# Compile and link the program with raylib and the frameworks
$(PROGRAM): $(SOURCES)
	$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@

# Remove the program that was built
clean:
	rm -f $(PROGRAM)

# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

### Breaking Down the `Makefile`

| Lines | What they do |
| ----- | ------------ |
| The `#` banner | Comments for people. `make` ignores every line that starts with `#`. |
| `PROGRAM := walk` | The name of the program to build. |
| `CC := cc` | The compiler: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on the warnings, and look for `raylib.h` in `../lib/include`. `-Wextra` is the switch that would complain about `game_stop` without its `(void)game;` line. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs. The `\` at the end of the first line joins it to the next. |
| `SOURCES := main.c game.c world.c player.c box.c` | Every C file of the week. `box.c` is the one this week is about. Leave it out and the linker stops with an undefined symbol, `_box_push`, because `world.c` calls a function nobody built. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `walk`. |
| `$(PROGRAM): $(SOURCES)` | `walk` depends on the five C files. If any is newer than `walk`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links. `$@` stands for the rule's target, `walk`. The line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says `all` and `clean` are names of jobs, not of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the game with solid walls.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, walk.
# Give the word run to start the game after it is built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of this week, where the C files live
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

# Every C file of the game as it stands this week
SOURCES="main.c game.c world.c player.c box.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o walk
echo "Built: walk"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./walk
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="..."` and `FRAMEWORKS="..."` | The same two lists as in the `Makefile`. |
| `cc -std=c17 ... -o walk` | The same compile-and-link command, written out in full. |
| `echo "Built: walk"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./walk; fi` | If you typed `./build.sh run`, start the game after building it. `${1:-}` is the first word after the script's name, or nothing if there was none. |

---

## Part 10: Build and Run It

From the `WEEK019` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o walk
```

Now run it:

```
./walk
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

raylib prints its loading log in the terminal, the same lines as last week. These are the ones that matter. The start of the folder path is different on every Mac, so it is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../CFZME/WEEK019/../engine
INFO: FILEIO: [shaders/level.vs] Text file loaded successfully
INFO: FILEIO: [shaders/level.fs] Text file loaded successfully
INFO: SHADER: [ID 6] Program shader loaded successfully
INFO: FILEIO: [assets/level.glb] File loaded successfully
INFO: MODEL: [assets/level.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 1
INFO:     > Materials count: 8 (+1 default)
INFO: FILEIO: [assets/lightmap.png] File loaded successfully
```

> **Stop and predict:** the log has a line for the shader, the model and the lightmap. Which line tells you the 31 collision boxes were loaded?

None. There is nothing to load. The table is part of the program itself: 496 bytes that the compiler placed inside `walk` when it built `world.c`. The picture of the level comes from a 25 MB file. The solid shape of the level came along inside the program.

Now walk, and test every claim of this chapter with your own hands:

1. Hold **W** and touch nothing else. After about half a second you stop. Look down with the mouse: the pedestal is at your feet.
2. Step round it and walk at the far wall. You stop a little way short of it.
3. Keep **W** held and turn the mouse a little to one side. You slide along the wall.
4. Slide into a corner. You stop, held by two walls at once.
5. Walk through the middle of a doorway. Nothing stops you.
6. Walk at the edge of a doorway. The post stops you. Turn toward the opening and you slide round it and through.
7. Walk to the middle of room C, the room diagonally across from the start. Something you cannot see stops you. That is row 30, the exit pillar, waiting for its model.
8. Try to get out of the level. You cannot.

> **Try it:** open `game.c`, put `//` in front of the `world_collide` line, and run `make` again. Walk at a wall. You are back in Week 18. Take the `//` away before you go on.

---

## Part 11: Watch It Run

These four pictures were taken from this week's program, `walk`. In each one the player had been walked into something with the real `player_walk` and stopped by the real `world_collide`, and the position was printed, so you can check it against the table.

![A plaster wall fills the left half of the view, running away to a corner with a stack of two crates and a doorway.](img/WEEK019-FIG01.png)

**Figure 1.** Pressed against the left outer wall of room A, looking along it. The player is at x = -5.65, z = 0.59. Look for:

- The wall filling the left half of the picture. It is close, but you are not inside it and you cannot see through it. The center of the circle is 0.35 m from the wall's face.
- The black rail and the grey band below it, running straight away from you. This is the wall you slid along in Part 7.
- The stack of two crates ahead, near the corner, and the framed doorway to room B on the right.

![Looking down at a wooden crate with a smaller crate on top, in a corner of the room.](img/WEEK019-FIG02.png)

**Figure 2.** Stopped by a crate stack in room A, looking down at it. The player is at x = -4.5, z = 3.65. Look for:

- The big crate at the bottom of the picture, with the smaller crate standing on it.
- The big crate's near face is at z = 4.0. The player is at 3.65, which is 4.0 - 0.35. One box, one meter square, covers both crates.
- The corner of the room behind the stack, with its dark pilaster.

![Looking down at a dark square pedestal on a checkered floor, with a doorway beyond.](img/WEEK019-FIG03.png)

**Figure 3.** The first thing you hit: the pedestal in room A, seen from z = -2.15 after holding W from the start. Look for:

- The dark square top of the pedestal at the bottom of the picture. It is 0.75 m tall and your eye is at 1.7 m, so you look down on it.
- It stops you all the same. To the collision code it has no height.
- The open doorway to room B at the top of the picture. It is an empty frame. The doors come next week.

![The view from inside a doorway: a black door post fills the right of the picture, and a room with a pedestal and crates lies beyond.](img/WEEK019-FIG04.png)

**Figure 4.** Standing in the doorway between rooms A and B, pressed against its right-hand post. The player is at x = 0.775, z = -6.25, the very spot the `strafe` run ended. Look for:

- The black shape filling the right third of the picture. That is the inside face of the casing post, 0.35 m from your eye.
- Room B beyond, with its own pedestal and crate stacks.
- A second doorway in room B's right-hand wall, leading on to room C.
- You are standing in a wall's thickness, and nothing is pushing you. A doorway is simply a place where the table has no row.

---

## Your Turn

**1. Easy: a wider player.** In `player.h`, change `PLAYER_RADIUS` from `0.35f` to `0.6f`. Rebuild and walk about. What feels different at the walls? How wide is the corridor for your center in a doorway now? Then work out, on paper, the radius at which the player could no longer pass through a doorway at all. Put the 0.35 back when you are done.

**2. Easy: read the table.** Without running anything, use the table in Part 5 to answer: where does the player's center stop when walking from the start straight to the right, toward room D? Which row stops them? Then run the game and check by walking it.

**3. Medium: a wall of your own.** Add a 32nd row to `WORLD_BOXES` in `world.c`: a box 4 m long in X and 0.5 m thick in Z, just behind the start, from x = -2 to x = 2 and from z = 1.0 to z = 1.5. Rebuild, turn round and walk into it. What do you see? What does that tell you about the picture and the collision copy? Did you have to change `WORLD_BOX_COUNT`?

**4. Medium: say when you are touching.** Add an `int touching` field to `Game`. In `game_move`, remember the position after the walk, run the collision, and set `touching` to 1 if the collision changed X or Z, and to 0 if not. In `game_hud`, draw the word `TOUCHING` under the hint line when it is 1. You will need to pass the game to `game_hud`. Keep every function to eight lines or fewer.

**5. Hard: stop the tunnelling.** Part 7 showed that a frame longer than 0.15 seconds could carry the player through a wall. Change one line of `game_frame` so that `dt` can never be more than 0.05 seconds. What is the longest step the player can now take, and why is that safe?

**6. Hard: round the corners.** Add a second public function, `box_push_round`, to `box.h` and `box.c`. It uses the closest-point method from Part 3: clamp the center to the box, measure the distance, and push straight away from the closest point. Write a small `static` helper `box_clamp`. Take care with the case where the distance is exactly 0. Then change `world_collide` to call it, and walk round the corner of a crate. Can you feel the difference?

**7. Game: let Blender write your wall.** Copy `solids.py` to `solids_mine.py`. After the `bl.build_furniture(mat)` line, add a call to `bl.solid` that records the wall from exercise 3, with the name `"my wall"`. Run the script headless. What is the last row it prints, and what does the first line of output say now? Why would this wall still be invisible in the game?

---

## Review

1. What are the two steps of collision, and which function in `box.c` does each?
2. Give two reasons the game collides with 31 boxes and not with the level's 18,866 triangles.
3. What four numbers describe an axis-aligned box, and in what order does the struct `Box` hold them?
4. A `Box` has no height. Name one thing in the level that this makes "taller" than it looks, and one thing it leaves out altogether.
5. What is the grown box, and why does growing the box let the code treat the player as a point?
6. In `box_push`, the tests use `<=` and `>=`, not `<` and `>`. Why does that matter for a player who is standing still against a wall?
7. `box_resolve` works out `px` and `pz`. What are they, and how does the function use them?
8. Why does the player slide along a wall, when no line of code mentions sliding?
9. The wall pieces beside a doorway end 1.125 m from the doorway's center, but the hole in the visible wall is 1.25 m to each side. Why are the two numbers different?
10. `player_walk` knows nothing about walls. Where is `world_collide` called, and why must it come after `player_walk`?

The answers are at the end of the book.

---

## Key Takeaways

1. A game collides with a simple, hidden copy of the level, not with the picture. Here the copy is 31 rectangles in 496 bytes.
2. Seen from above, the player is a circle and every wall is an axis-aligned box. Height plays no part.
3. Grow the box by the radius and the circle becomes a point. "Is a point in a rectangle?" is four comparisons.
4. To get out, find the depth along X and the depth along Z, and leave by the smaller one.
5. Only one coordinate is changed. The other keeps the walk's movement, and that is sliding, for free.
6. The same code handles a center deep inside a box. There is no special case.
7. Move first, fix afterwards, then draw. The player is inside a wall for part of a frame, and nobody ever sees it.
8. `world_collide` is one loop over a `const` table. `sizeof` counts the rows, so the count cannot be wrong.
9. The table was printed by the same Blender script that built the walls. One set of numbers, two copies of the level, always in step.
10. The player module does not know about walls, and the world module does not know about the player. Only the game knows both.
11. Know your method's limits: square corners, and steps that must stay small.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **AABB** | Short for axis-aligned bounding box. See axis-aligned box. |
| **Axis-aligned box** | A rectangle whose sides run exactly along the axes, never at a slant. Four numbers describe it. |
| **Circle** | Here, the player's shape seen from above: every point within one radius of the center. |
| **Clamp** | To force a value between a low limit and a high limit. |
| **Clear half-width** | Half the width of the opening you can walk through in a doorway: 1.125 m. |
| **Closest point** | The point of a box that is nearest to a given point; found by clamping. |
| **Code generation** | One program printing the source code of another. |
| **Collision** | The part of a game that stops two things from being in the same place. |
| **Collision detection** | Finding out whether something is inside something solid. |
| **Collision geometry** | The simple, hidden shapes a game collides with, kept apart from the shapes it draws. |
| **Collision response** | Deciding where to put something that was found inside something solid. |
| **Conditional operator** | `test ? a : b`. Gives `a` if the test is true, and `b` if not. |
| **f-string** | A Python string with an `f` in front, in which `{name}` is replaced by a value. |
| **Grown box** | A box made bigger by the player's radius on every side: the keep-out zone for the player's center. |
| **Keep-out zone** | The area the player's center must stay out of. |
| **List** | In Python, a row of values that can grow. |
| **List comprehension** | A compact way to build a Python list with a loop inside square brackets. |
| **Mesh** | A list of triangles that makes up a 3D shape. |
| **Penetration depth** | How far a point has gone into a zone, measured along one axis. |
| **Plinth** | A pedestal: a low block that something stands on. |
| **Radius** | The distance from the center of a circle to its edge. |
| **Short-circuit evaluation** | C stops testing an `||` chain at the first part that is true. |
| **Side effect** | A change a function makes through a pointer, not through its return value. |
| **Sliding** | Moving along a wall while pressing into it at a slant. |
| **Span** | A stretch of a line, from one point to another. |
| **Strafe** | To move sideways without turning. |
| **Tunnelling** | Passing through a wall because one step was too long. |
| **Tuple** | In Python, a fixed group of values. |
| **XZ plane** | The flat sheet of the floor, seen from above; Y is up. |

---

Next: [Week 19a — Every Line and Every Step in LLDB](WEEK019a.md).
