# Week 12: First Person: The Player, WASD and Mouse Look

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

- Describe a first-person player with one small `struct`: a position, a **yaw** and a **pitch**
- Turn an angle into a direction with `sinf` and `cosf`, and say which way **forward** and **right** point for any yaw
- Explain why looking up and down is held inside a limit, and write the **clamp** that holds it
- Read the mouse with `GetMouseDelta` and the keyboard with `IsKeyDown`, and say why one is multiplied by `dt` and the other is not
- Walk with W, A, S and D at the same speed on a fast Mac and a slow one
- Say honestly what happens when you hold two walk keys at once, and why
- Build a fresh `Camera3D` from the player every frame
- Draw a crosshair and a line of text on top of the 3D view

This week belongs to **Chapter 12: The player** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 11

Last week you stepped into three dimensions. You need four ideas from it today.

- A `Vector3` is three `float` values, `x`, `y` and `z`. It can mean a **place** (a point in the world) or a **direction** (an arrow).
- In this book **Y is up**. X and Z lie flat on the floor.
- `sinf` and `cosf` take an angle in **radians** and give back a number from -1 to 1. A full turn is 2π radians, which is about 6.283.
- A `Camera3D` is five fields. raylib draws the world through it between `BeginMode3D` and `EndMode3D`.

| Field of `Camera3D` | What it means |
| ------------------- | ------------- |
| `position` | Where the camera is |
| `target` | The point the camera looks at |
| `up` | Which way is up for the camera |
| `fovy` | How wide the view is, top to bottom, in degrees |
| `projection` | Perspective (far things look small) or not |

```
        top view of last week's scene

                   . - - - .
               .               .         the camera rode round a circle
             .        +---+      .       and always looked at the middle
            (C)- - - >| X |       .
             .        +---+      .       position = a point on the circle
               .               .         target   = the middle
                   ' - - - '
```

Last week you steered the camera **around** a scene with the arrow keys, always looking at the same point. This week the camera goes inside a person's head, and you look and walk wherever you like.

---

## Part 1: What a Player Is

### What is first person?

**First person** means you see the game through the eyes of the character. You never see the character's body. You only see what they would see. The camera **is** the player's eyes.

```
   THIRD PERSON (last week)                 FIRST PERSON (this week)

        camera                                   camera = the eye
          \                                         |
           \   looks at                             v  looks along
            v                                   (o)-------->
          +---+                                 /|\
          |   |  the scene                      / \   the player
          +---+
```

### What does a player need to remember?

Very little. Stand up and look around. Two questions describe you completely:

1. **Where are you?** A place: three numbers.
2. **Which way are you looking?** Two angles: how far you have turned left or right, and how far you have tipped your head up or down.

That is five numbers in all. Here they are as a box:

```
   +--------------------------- Player ---------------------------+
   |  position   (x, y, z)   where the eye is, in meters          |
   |  yaw        an angle    turned left or right, in radians     |
   |  pitch      an angle    looking up or down, in radians       |
   +--------------------------------------------------------------+
```

There is no speed, no body, no arms and no camera in the box. The camera is worked out from these five numbers, fresh, every frame. You will see that in Part 7.

### What is eye height?

**Eye height** is how far the player's eyes are above the floor. The floor is at Y = 0. This game puts the eye at Y = 1.7, which is 1.7 meters: the eye height of a tall adult.

```
   side view

   y = 1.7   (o)  <-- the eye: position.y stays here all week
             /|\
             / \
   y = 0   ---+------------------------------  the floor (the grid)
```

The player's `position` is the place of the **eye**, not of the feet. So `position.y` is always 1.7. Nothing this week changes it: there is no jumping and no stairs.

> **Stop and predict:** the landmark cubes you will draw are 2 meters tall and stand on the floor. When you look straight at one, will its top edge be above or below the middle of the screen?

Above. The middle of the screen is at your eye height, 1.7 m, and the cube's top is at 2.0 m. You will see exactly that in Figure 1.

---

## Part 2: Yaw and Pitch

### What is yaw?

**Yaw** is the angle you have turned to the left or to the right. Shake your head to say "no". That motion is yaw. Your head turns about an upright line, the Y axis.

### What is pitch?

**Pitch** is the angle you have tipped your head up or down. Nod your head to say "yes". That motion is pitch.

```
        YAW: seen from above                    PITCH: seen from the side

              -Z                                      up
               ^                                       ^     / looking up:
               |   /                                   |    /  pitch is positive
               |  / the way you face                   |   /
               | /                                     |  /
               |/  <-- yaw                             | /  <-- pitch
        -------+-------> +X                    (o)-----+-------->  level
               |                                        \
               |                                         \  looking down:
              +Z                                          \ pitch is negative
```

(There is a third angle, called roll, for tipping your head toward a shoulder. This game does not use it. Your view always stays level.)

### Which way is yaw zero?

This is a choice the programmer makes. In this game:

- **Yaw 0 faces -Z.** That is "into the screen" at the start.
- **Yaw grows as you turn right.** Seen from above, that is clockwise.

So the four main directions are:

```
                          yaw = 0
                            -Z
                             ^
                             |
     yaw = 270 deg           |            yaw = 90 deg
        -X  <----------------+---------------->  +X
                             |
                             |
                             v
                            +Z
                         yaw = 180 deg
```

### Radians again

The code keeps both angles in **radians**, because `sinf` and `cosf` want radians. A **radian** is a unit for angles, like a **degree**, only bigger: a full turn is 360 degrees, and it is 2π radians.

| Turn | Degrees | Radians | As a number |
| ---- | ------- | ------- | ----------- |
| None | 0 | 0 | 0.0 |
| An eighth | 45 | π / 4 | 0.785 |
| A quarter | 90 | π / 2 | 1.571 |
| A half | 180 | π | 3.142 |
| A whole | 360 | 2π | 6.283 |

To go from radians to degrees, multiply by 180 / π, which is about 57.3. raylib has that number ready under the name `RAD2DEG`. You will use it once this week, to show the yaw on the screen in degrees, because people read degrees more easily.

> **Try it:** the game lets you look up or down by at most 1.3 radians. Multiply 1.3 by 57.3. That is about 74.5 degrees: nearly straight up, but not quite. Part 4 says why.

---

## Part 3: From an Angle to a Direction

### The problem

An angle is one number. But to **move**, you need a direction: how much to add to X and how much to add to Z. To **look**, the camera needs a target point. So the most important job of the week is this: turn the yaw angle into an arrow.

### What is a unit vector?

A **unit vector** is an arrow whose length is exactly 1. It says "which way" and nothing else. Why length 1? Because then "walk 3 meters that way" is simply the arrow times 3. All the direction arrows this week have length 1.

### What is the forward vector?

The **forward vector** is the unit vector that points the way the player faces. Draw a circle of radius 1 on the floor around the player and look down on it from above. The tip of the forward arrow is always somewhere on that circle.

```
   top view: the circle of radius 1 around the player

                         -Z
                          ^
                  . - - - | - - - .
               .          |      /  * <-- the tip of forward
             .            |     /  .:
            .   cos(yaw)  |    /    :.
            .             |   / 1   : .
           .              |yaw/     :  .
           .              |  /      :  .
           .              | /       :  .
     ------.--------------+---------:--.-------> +X
           .              |<------->   .
            .             | sin(yaw)  .
             .            |          .
               .          |       .
                  ' - - - | - - '
                         +Z
```

The yaw is measured from the -Z line, turning toward +X. The arrow has length 1. Trigonometry gives the two sides of the triangle:

- The side along X is `sin(yaw)`.
- The side along -Z is `cos(yaw)`. Because it points toward **negative** Z, the Z part of the arrow is `-cos(yaw)`.

So, for a player who is looking level:

```
   forward = ( sin(yaw),  0,  -cos(yaw) )
```

Check it against the compass in Part 2:

| Yaw | `sin(yaw)` | `-cos(yaw)` | Forward (x, z) | Faces |
| --- | ---------- | ----------- | -------------- | ----- |
| 0 | 0 | -1 | (0, -1) | -Z |
| 45 degrees | 0.707 | -0.707 | (0.707, -0.707) | Halfway between -Z and +X |
| 90 degrees | 1 | 0 | (1, 0) | +X |
| 180 degrees | 0 | 1 | (0, 1) | +Z |
| 270 degrees | -1 | 0 | (-1, 0) | -X |

> **Look deeper:** is the 45 degree arrow really of length 1? The length of an arrow on the floor is the square root of (x × x + z × z). That is the square root of (0.707 × 0.707 + 0.707 × 0.707) = the square root of (0.5 + 0.5) = 1. It works for every angle, because sin × sin + cos × cos is always 1.

### What is the right vector?

The **right vector** is the unit vector that points to the player's right-hand side, flat on the floor. You need it to step sideways. It is the forward arrow turned a quarter turn to the right.

```
   top view, yaw = 0                     top view, yaw = 90 degrees

            forward (0, -1)
               ^
               |                              (o)------> forward (1, 0)
               |                               |
              (o)------> right (1, 0)          |
                                               v
                                             right (0, 1)
```

The formula is:

```
   right = ( cos(yaw),  0,  sin(yaw) )
```

| Yaw | Forward (x, z) | Right (x, z) |
| --- | -------------- | ------------ |
| 0 | (0, -1) | (1, 0) |
| 45 degrees | (0.707, -0.707) | (0.707, 0.707) |
| 90 degrees | (1, 0) | (0, 1) |
| 180 degrees | (0, 1) | (-1, 0) |

Look at the first row. Facing -Z, your right hand points to +X. Look at the third row. Facing +X, your right hand points to +Z. Stand up and try it with the compass from Part 2 on the floor in front of you.

There is no "back" vector and no "left" vector. Back is forward times -1. Left is right times -1. Two arrows are enough for four keys.

---

## Part 4: Looking Up and Down

### Adding pitch to the forward vector

The forward arrow in Part 3 lies flat. When you look up, the arrow must tip up too. Look at the player from the side:

```
   side view

          +Y (up)
           ^               * <-- the tip of forward (length 1)
           |             / |
           |           /   |
           |         / 1   |  sin(pitch): the part that goes UP
           |       /       |
           |     / pitch   |
          (o)--/-----------+--------->  the flat direction from Part 3
               <----------->
                cos(pitch): the part that is left for the floor
```

It is the same triangle again, stood on its side. The arrow still has length 1. Its upward part is `sin(pitch)`. What is left for the flat part is `cos(pitch)`. So the two flat numbers from Part 3 are both made smaller by `cos(pitch)`:

```
   forward = ( sin(yaw) * cos(pitch),   sin(pitch),   -cos(yaw) * cos(pitch) )
```

| Pitch | `sin(pitch)` (the Y part) | `cos(pitch)` (the flat part) | What you see |
| ----- | ------------------------- | ---------------------------- | ------------ |
| 0 | 0 | 1 | Straight ahead. The formula is the same as in Part 3. |
| 0.5 (about 29 degrees) | 0.479 | 0.878 | A little above the horizon |
| 1.3 (about 74.5 degrees) | 0.964 | 0.267 | Nearly straight up |
| -0.5 | -0.479 | 0.878 | A little down, toward the floor |

The right vector does **not** change with pitch. Tip your head back: your right hand still points the same way along the floor.

### Why is pitch held inside a limit?

Three reasons.

1. **Necks.** You cannot bend your head back until you see the room behind you upside down. A game that lets you do it feels wrong.
2. **Straight up breaks the camera.** The camera is told that "up" is +Y. If you also look exactly along +Y, the camera is being asked to look along its own up line. It can no longer work out which way is sideways, and the picture goes wrong.
3. **Past straight up, the view flips.** Beyond a quarter turn, `cos(pitch)` goes negative. The flat part of the arrow then points **behind** you. The picture would suddenly turn round.

So the game stops the pitch at 1.3 radians (about 74.5 degrees) up and the same amount down. A quarter turn would be 1.571. The limit stays safely short of it.

### What is a clamp?

To **clamp** a value is to hold it between a low limit and a high limit. If it is too big, set it to the high limit. If it is too small, set it to the low limit. If it is in between, leave it alone.

```
       -1.3                       0                       +1.3
   -----[=========================+=========================]-----
     ^             pitch is free to move in here              ^
     |                                                        |
   anything lower is set to -1.3        anything higher is set to +1.3
```

A clamp is two `if` lines. You will meet it as `player_clamp`.

> **Stop and predict:** yaw has no clamp at all. What happens to the number in `yaw` if you keep turning right, round and round?

It keeps growing: 6.28 after one full turn, 12.57 after two, and so on. That is fine. `sinf` and `cosf` repeat every 2π, so a yaw of 6.28 gives the same direction as a yaw of 0. You will see the growing number on the screen.

---

## Part 5: Turning with the Mouse and the Keys

### What is the mouse delta?

A mouse does not tell the computer where it is. It only tells it how far it has just moved. The **mouse delta** is how far the mouse moved since the last frame, in pixels, as two numbers: `x` (sideways) and `y` (up and down). "Delta" is the usual word for "a change".

raylib gives it to you with one call:

```c
Vector2 delta = GetMouseDelta();
```

A `Vector2` is like a `Vector3` with only `x` and `y`.

| You move the mouse | `delta.x` | `delta.y` |
| ------------------ | --------- | --------- |
| To the right | Positive | 0 |
| To the left | Negative | 0 |
| Away from you (up the screen) | 0 | **Negative** |
| Toward you (down the screen) | 0 | **Positive** |

> **Watch out:** on a screen, Y grows **downward**. The top row of pixels is row 0. So pushing the mouse away from you, which should look **up**, gives a **negative** `delta.y`. The code has to flip that sign. You will see a `-=` where you might expect a `+=`.

### What is sensitivity?

**Sensitivity** is how much the view turns for each pixel the mouse moves. In this game it is 0.0025 radians for each pixel.

| Mouse moves | Sum | Turn |
| ----------- | --- | ---- |
| 1 pixel | 1 × 0.0025 | 0.0025 radians (about 0.14 degrees) |
| 100 pixels | 100 × 0.0025 | 0.25 radians (about 14.3 degrees) |
| 400 pixels | 400 × 0.0025 | 1.0 radian (about 57.3 degrees) |

A bigger number makes the mouse feel fast and twitchy. A smaller one makes it feel slow and heavy.

### What does it mean to capture the mouse?

Normally the mouse moves a pointer, and the pointer stops at the edge of the screen. That is useless for looking around: you would turn right for a moment and then hit the edge.

To **capture the mouse** is to hide the pointer and hold it inside the window, so that the mouse can keep moving forever in any direction. The game then reads only the deltas. raylib does it with one call, `DisableCursor()`.

```
   NOT CAPTURED                              CAPTURED (DisableCursor)

   +----------------------+                  +----------------------+
   |                      |                  |                      |
   |                 ^    |  the pointer     |          +           |  no pointer;
   |                 |\   |  stops at the    |                      |  the mouse can
   |                      |  edge            |                      |  move without end
   +----------------------+                  +----------------------+
```

> **Watch out:** a captured mouse cannot click on anything outside the game, and you cannot see it. Press **Esc** to quit the program and get your pointer back.

### Keys are different: they need `dt`

The game also lets you turn with the four arrow keys. A key has no delta. It is only **down** or **up**. raylib tells you with `IsKeyDown(KEY_LEFT)`, which is true on every frame the key is held.

So for keys the game needs a turning **speed**: 2 radians each second. And then it needs to know how long a frame lasts. That is `dt`, the seconds since the last frame, from Week 10.

```
   turn this frame = speed × time = 2.0 × dt
```

At 60 frames a second `dt` is about 0.0167, so each frame turns 0.033 radians. Sixty of those make 2 radians: the speed that was asked for. A full turn with a key takes 6.283 / 2 = 3.14 seconds.

Here is the difference, side by side:

| Input | What raylib gives | Already "per frame"? | Multiply by `dt`? |
| ----- | ----------------- | -------------------- | ----------------- |
| Mouse | A distance moved since the last frame | Yes | **No** |
| Key | Only "held" or "not held" | No | **Yes** |

The mouse delta is already an amount for this one frame. If the frame was long, the mouse moved further during it, and the delta is bigger by itself. Multiplying it by `dt` as well would be counting the time twice.

---

## Part 6: Walking

### The four keys

Games use W, A, S and D because the left hand rests on them while the right hand holds the mouse.

```
            +---+
            | W |   forward
        +---+---+---+
        | A | S | D |
        +---+---+---+
       left back  right
```

| Key | Moves along | By |
| --- | ----------- | -- |
| W | The flat forward arrow | + one step |
| S | The flat forward arrow | - one step |
| D | The right arrow | + one step |
| A | The right arrow | - one step |

Moving sideways without turning is called a **strafe**. A and D are the strafe keys.

### How long is one step?

The player walks at 4 meters each second. One frame is `dt` seconds long. So one frame's step is:

```
   step = speed × time = 4.0 × dt
```

| Frames a second | `dt` | One step (4.0 × `dt`) | Steps a second | Meters a second |
| --------------- | ---- | --------------------- | -------------- | --------------- |
| 60 | 0.0167 | 0.0667 m | 60 | 4.0 |
| 30 | 0.0333 | 0.1333 m | 30 | 4.0 |
| 120 | 0.0083 | 0.0333 m | 120 | 4.0 |

A slow Mac takes fewer, longer steps. A fast Mac takes more, shorter steps. Both cover 4 meters in a second. A game that behaves like this is called **frame-rate independent**. Leave out the `× dt` and a Mac that runs twice as fast would walk twice as fast.

### Walking stays on the floor

Suppose you look up at the sky and press W. You should walk forward along the floor. You should not take off.

That is why walking does **not** use the full forward vector from Part 4. That arrow tips up with the pitch, and its flat part shrinks. Walking uses the **flat** arrow from Part 3, which only knows the yaw:

```
   flat = ( sin(yaw),  0,  -cos(yaw) )
```

And the function that does the moving only ever changes X and Z. The Y of the position is never touched.

```
   side view: looking up and pressing W

                 . forward (for the camera): tips up
               .
             .
          (o)--------->  flat (for the feet): stays level, full length
   --------+---------------------------------  the floor
```

### The truth about diagonals

Hold W and D together. Each key adds its own step: one step forward **and** one step to the right. The two arrows are at right angles, so the real distance moved is the long side of a right triangle:

```
                 one step right
              +----------------->*   where you end up
              ^                .
              |             .
     one step |          .    real distance
      forward |       .       = step × 1.414
              |    .
              | .
             (o)
```

By the Pythagorean theorem, that distance is the step times the square root of 2, which is about 1.414. So in this game **a diagonal is about 41% faster than a straight line**: 5.66 meters a second and not 4.

Many games fix this by adding the two arrows together first and then shrinking the sum back to length 1. Making an arrow's length 1 without changing its direction is called **normalizing** it. This engine does not do that. It takes the simple road: four `if` lines, each one a step. That keeps the walking code to eight short lines that you can read in one look. Fixing it is one of this week's exercises, and Week 12a shows you the two steps adding up in LLDB.

> **Stop and predict:** what happens if you hold W and S at the same time?

One step forward and one step back. You stay where you are.

---

## Part 7: The Camera Comes from the Player

Last week you filled in a `Camera3D` once. A first-person camera has to follow the player's head, so this week it is built again **every frame** from the five numbers in the `Player`.

```
   +-------- Player --------+                 +------------ Camera3D ------------+
   | position (x, 1.7, z)   | --------------> | position   = the player's position|
   |                        | --+             |                                   |
   | yaw    } forward       |   +-----------> | target     = position + forward   |
   | pitch  } vector        | --+             |                                   |
   +------------------------+                 | up         = (0, 1, 0)            |
                                              | fovy       = 70 degrees           |
                                              | projection = perspective          |
                                              +-----------------------------------+
```

| Field | Value | Why |
| ----- | ----- | --- |
| `position` | The player's position | The camera is the eye. |
| `target` | The position plus the forward vector | A point exactly 1 meter in front of the eye, in the direction of the look. |
| `up` | (0, 1, 0) | The head is never tipped to the side. |
| `fovy` | 70 | A wide view. The **field of view** is the angle the camera sees from the top of the picture to the bottom. |
| `projection` | `CAMERA_PERSPECTIVE` | Far things look small, as in real life. |

The target only has to be **somewhere** along the line of sight. One meter is as good as a hundred. The camera uses it to find the direction, not the distance.

Now you have every idea. The rest of the week is the code.

---

## Part 8: The Player Module

The player lives in two files, `player.h` and `player.c`. They are the real files of the finished game. Your copies in `WEEK012` are the same, byte for byte, as `engine/player.h` and `engine/player.c`, and they will not change again for the rest of the book.

### `player.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: player.h
 * Desc: The player: where they stand, the way they face, how they walk and
 *       turn, and the first-person camera built from them.
 * Created: 2026-12-30
 */

#ifndef PLAYER_H
#define PLAYER_H

#include <raylib.h>

/** The eye height of the player, in meters. */
#define PLAYER_EYE 1.7f
/** How fast the player walks, in meters each second. */
#define PLAYER_SPEED 4.0f
/** How fast the player turns with the arrow keys, in radians each second. */
#define PLAYER_TURN 2.0f
/** How far the mouse turns the player, in radians for each pixel moved. */
#define PLAYER_MOUSE 0.0025f
/** How far up or down the player can look, in radians from level. */
#define PLAYER_PITCH 1.3f
/** How wide the player is, for staying clear of walls, in meters. */
#define PLAYER_RADIUS 0.35f

/** @brief The player walking the level. */
typedef struct Player {
    Vector3 position;  // Where the player stands; the eye height is on Y.
    float yaw;         // The way the player faces left and right, in radians.
    float pitch;       // The way the player looks up and down, in radians.
} Player;

/**
 * @brief Set the player at the start of the first room, facing forward.
 * @param player The player to set.
 * @return Nothing.
 */
void player_init(Player *player);

/**
 * @brief Get the way the player faces, including the up or down look.
 * @param player The player.
 * @return A vector of length one pointing where the player aims.
 */
Vector3 player_forward(const Player *player);

/**
 * @brief Get the way to the player's right, flat on the floor.
 * @param player The player.
 * @return A vector of length one pointing right.
 */
Vector3 player_right(const Player *player);

/**
 * @brief Aim the player with the mouse, or the arrow keys, up down left right.
 * @param player The player to turn.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void player_turn(Player *player, float dt);

/**
 * @brief Walk the player with the W, A, S and D keys.
 * @param player The player to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void player_walk(Player *player, float dt);

/**
 * @brief Build the first-person camera that sees through the player.
 * @param player The player to see through.
 * @return The camera for this frame.
 */
Camera3D player_camera(const Player *player);

#endif /* PLAYER_H */
```

### Breaking Down `player.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: player.h
 * Desc: The player: where they stand, the way they face, how they walk and
 *       turn, and the first-person camera built from them.
 * Created: 2026-12-30
 */

```

The file header that every file in this book carries. The `Desc` lines say the whole job of the module in one sentence.

```c
#ifndef PLAYER_H
#define PLAYER_H
```

The header guard, with its `#endif` on the last line of the file. If two files both include `player.h`, the second copy is skipped. Without it the compiler would see `struct Player` twice and stop with an error.

```c
#include <raylib.h>
```

The header needs two raylib types: `Vector3` for the position, and `Camera3D` for what `player_camera` returns.

```c
/** The eye height of the player, in meters. */
#define PLAYER_EYE 1.7f
```

The eye is 1.7 m above the floor. The `f` makes the number a `float`. A `#define` gives a number a name, so the code can say `PLAYER_EYE` and a reader knows what the 1.7 **means**.

```c
/** How fast the player walks, in meters each second. */
#define PLAYER_SPEED 4.0f
```

The walking speed from Part 6. It is a speed, so it will be multiplied by `dt` before it is used.

```c
/** How fast the player turns with the arrow keys, in radians each second. */
#define PLAYER_TURN 2.0f
```

The turning speed for the arrow keys from Part 5. Also a speed, so also multiplied by `dt`.

```c
/** How far the mouse turns the player, in radians for each pixel moved. */
#define PLAYER_MOUSE 0.0025f
```

The mouse sensitivity from Part 5. Read its unit carefully: radians for each **pixel**, not for each second. It is never multiplied by `dt`.

```c
/** How far up or down the player can look, in radians from level. */
#define PLAYER_PITCH 1.3f
```

The pitch limit from Part 4, about 74.5 degrees.

```c
/** How wide the player is, for staying clear of walls, in meters. */
#define PLAYER_RADIUS 0.35f
```

Half the width of the player's body. Nothing uses it this week, because there are no walls yet. It is here because this is the finished file. In Week 19 the collision code reads it to keep you 0.35 m away from every wall.

```c
/** @brief The player walking the level. */
typedef struct Player {
    Vector3 position;  // Where the player stands; the eye height is on Y.
    float yaw;         // The way the player faces left and right, in radians.
    float pitch;       // The way the player looks up and down, in radians.
} Player;
```

The box from Part 1, as a struct from Week 7. `position` is a `Vector3`, so it holds three `float` values by itself. With `yaw` and `pitch` that makes five `float` values, 4 bytes each: a `Player` is 20 bytes. Every field has a comment that says what it means and, for the angles, its unit.

```c
void player_init(Player *player);
```

Each of the six declarations has its Doxygen comment above it in the file. This one sets a player to the start. It takes a **pointer** to the player, as in Week 8, because it must change the caller's real `Player` and not a copy.

```c
Vector3 player_forward(const Player *player);
Vector3 player_right(const Player *player);
```

These two hand back the arrows from Parts 3 and 4. Look at the word `const`. You met it in Week 3 as `const char *`. **`const`** in front of a pointer's type is a promise: "this function will only read through this pointer, never write". If the body tried `player->yaw = 0`, the compiler would refuse. It also tells you, the reader, something useful before you open `player.c`: calling `player_forward` can never move or turn your player.

```c
void player_turn(Player *player, float dt);
void player_walk(Player *player, float dt);
```

The two functions that change the player, so their pointers have no `const`. Both take `dt`. `player_turn` changes only the angles. `player_walk` changes only the position.

```c
Camera3D player_camera(const Player *player);
```

Builds the camera from Part 7. It only reads the player, so `const` again. It returns a whole `Camera3D` struct by value.

```c
#endif /* PLAYER_H */
```

The end of the header guard. The comment says which `#ifndef` it closes.

Notice what is **not** in the header: `player_step` and `player_clamp`. They are helpers that only `player.c` uses, so they stay private there.

### `player.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: player.c
 * Desc: The player: where they stand, the way they face, how they walk and
 *       turn, and the first-person camera built from them.
 * Created: 2026-12-30
 */

#include "player.h"

#include <raymath.h>
#include <math.h>

/**
 * @brief Move the player a distance along a flat direction.
 * @param player The player to move.
 * @param dir The flat direction to move along.
 * @param dist How far to move, in meters.
 * @return Nothing.
 */
static void player_step(Player *player, Vector3 dir, float dist)
{
    player->position.x += dir.x * dist;
    player->position.z += dir.z * dist;
}

void player_init(Player *player)
{
    player->position = (Vector3){ 0.0f, PLAYER_EYE, 0.0f };
    player->yaw = 0.0f;
    player->pitch = 0.0f;
}

Vector3 player_forward(const Player *player)
{
    float cp = cosf(player->pitch);
    return (Vector3){ sinf(player->yaw) * cp, sinf(player->pitch), -cosf(player->yaw) * cp };
}

Vector3 player_right(const Player *player)
{
    return (Vector3){ cosf(player->yaw), 0.0f, sinf(player->yaw) };
}

/**
 * @brief Hold the up-and-down look within the limit the player can crane to.
 * @param player The player to clamp.
 * @return Nothing.
 */
static void player_clamp(Player *player)
{
    if (player->pitch > PLAYER_PITCH) player->pitch = PLAYER_PITCH;
    if (player->pitch < -PLAYER_PITCH) player->pitch = -PLAYER_PITCH;
}

void player_turn(Player *player, float dt)
{
    player->yaw += GetMouseDelta().x * PLAYER_MOUSE;
    player->pitch -= GetMouseDelta().y * PLAYER_MOUSE;
    if (IsKeyDown(KEY_LEFT)) player->yaw -= PLAYER_TURN * dt;
    if (IsKeyDown(KEY_RIGHT)) player->yaw += PLAYER_TURN * dt;
    if (IsKeyDown(KEY_UP)) player->pitch += PLAYER_TURN * dt;
    if (IsKeyDown(KEY_DOWN)) player->pitch -= PLAYER_TURN * dt;
    player_clamp(player);
}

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

Camera3D player_camera(const Player *player)
{
    Vector3 look = player_forward(player);
    Camera3D camera = { 0 };
    camera.position = player->position;
    camera.target = Vector3Add(player->position, look);
    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
    camera.fovy = 70.0f;
    camera.projection = CAMERA_PERSPECTIVE;
    return camera;
}
```

### Breaking Down `player.c`

```c
#include "player.h"

#include <raymath.h>
#include <math.h>
```

The file's own header comes first, then a blank line, then the system headers. `raymath.h` is raylib's vector math; this file uses one function from it, `Vector3Add`. `math.h` is the C library's math; it gives `sinf` and `cosf`, the `float` versions of sine and cosine.

**`player_step`**

```c
static void player_step(Player *player, Vector3 dir, float dist)
{
    player->position.x += dir.x * dist;
    player->position.z += dir.z * dist;
}
```

`static` means that only this file can call the function. It is the smallest useful move: go `dist` meters along the arrow `dir`.

- The first line adds the arrow's X part, times the distance, to the player's X.
- The second line does the same for Z.
- There is no line for Y. Whatever `dir.y` is, it is ignored. This is the line that is **missing on purpose**: it is what keeps the player on the floor.

Take an example. The player is at (0, 1.7, 0). `dir` is (0, 0, -1) and `dist` is 0.5. X gains 0 × 0.5 = 0. Z gains -1 × 0.5 = -0.5. The player is now at (0, 1.7, -0.5): half a meter forward. A negative `dist` moves the other way, which is how S and A work.

**`player_init`**

```c
void player_init(Player *player)
{
    player->position = (Vector3){ 0.0f, PLAYER_EYE, 0.0f };
    player->yaw = 0.0f;
    player->pitch = 0.0f;
}
```

The first line sets all three parts of the position at once. `(Vector3){ 0.0f, PLAYER_EYE, 0.0f }` is a **compound literal**: a struct value written on the spot, with the type in round brackets and the fields in curly ones. It means "a `Vector3` with x = 0, y = 1.7, z = 0". So the player starts over the middle of the grid, with the eye 1.7 m up.

The second line sets the yaw to 0: facing -Z. The third sets the pitch to 0: looking level.

Without this function the three fields would hold whatever happened to be in that piece of memory before. The player might start a million meters away, looking at nothing.

**`player_forward`**

```c
Vector3 player_forward(const Player *player)
{
    float cp = cosf(player->pitch);
    return (Vector3){ sinf(player->yaw) * cp, sinf(player->pitch), -cosf(player->yaw) * cp };
}
```

This is the formula from Part 4, exactly.

- `cp` is `cos(pitch)`: the flat part of the arrow. It is worked out once and kept in a variable, because the next line needs it twice.
- The `return` line builds the arrow as a compound literal. Its X is `sin(yaw)` times `cp`. Its Y is `sin(pitch)`. Its Z is `-cos(yaw)` times `cp`.

When the pitch is 0, `cp` is 1 and the Y is 0, so the arrow is the flat one from Part 3. The result always has length 1.

**`player_right`**

```c
Vector3 player_right(const Player *player)
{
    return (Vector3){ cosf(player->yaw), 0.0f, sinf(player->yaw) };
}
```

The right arrow from Part 3: `(cos(yaw), 0, sin(yaw))`. The Y is always 0 and the pitch is not read at all, because "to my right" does not change when you look up.

**`player_clamp`**

```c
static void player_clamp(Player *player)
{
    if (player->pitch > PLAYER_PITCH) player->pitch = PLAYER_PITCH;
    if (player->pitch < -PLAYER_PITCH) player->pitch = -PLAYER_PITCH;
}
```

The clamp from Part 4, in two lines.

- If the pitch is above +1.3, set it to +1.3.
- If the pitch is below -1.3, set it to -1.3.

A pitch between the two passes both tests untouched. The function is `static`: it is a private helper for `player_turn`, the only place the pitch ever changes.

**`player_turn`**

```c
void player_turn(Player *player, float dt)
{
    player->yaw += GetMouseDelta().x * PLAYER_MOUSE;
    player->pitch -= GetMouseDelta().y * PLAYER_MOUSE;
```

`GetMouseDelta()` returns a `Vector2`. The `.x` straight after the call takes just the sideways part of it. That is multiplied by the sensitivity and **added** to the yaw: mouse right, positive delta, bigger yaw, turn right.

The second line takes the up-and-down part and **subtracts** it from the pitch. This is the sign flip from Part 5: pushing the mouse away gives a negative `delta.y`, and subtracting a negative number makes the pitch bigger, so you look up.

Neither line uses `dt`. The delta is already the amount for this frame. `GetMouseDelta` is called twice, which is fine: within one frame it gives the same answer every time.

```c
    if (IsKeyDown(KEY_LEFT)) player->yaw -= PLAYER_TURN * dt;
    if (IsKeyDown(KEY_RIGHT)) player->yaw += PLAYER_TURN * dt;
```

The arrow keys, for turning without a mouse. `IsKeyDown` is true for as long as the key is held. `KEY_LEFT` and `KEY_RIGHT` are raylib's names for the left and right arrow keys. The amount is the turning speed times `dt`: about 0.033 radians a frame. Left makes the yaw smaller, right makes it bigger.

```c
    if (IsKeyDown(KEY_UP)) player->pitch += PLAYER_TURN * dt;
    if (IsKeyDown(KEY_DOWN)) player->pitch -= PLAYER_TURN * dt;
```

The same for looking up and down. The up arrow makes the pitch bigger.

The mouse and the keys are not either-or. All six lines run every frame, and their changes simply add up.

```c
    player_clamp(player);
}
```

The last line. Whatever the mouse and the keys did to the pitch, hold it inside the limit **before** anyone uses it. The order matters: if the clamp came first, this frame's mouse movement could push the pitch past the limit, and the camera would be built from a bad angle.

> **Watch out:** the yaw is not clamped and not wrapped. That is on purpose, as Part 4 explained.

**`player_walk`**

```c
void player_walk(Player *player, float dt)
{
    float step = PLAYER_SPEED * dt;
```

The length of one frame's step, from Part 6: 4.0 times `dt`.

```c
    Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
```

The flat forward arrow from Part 3, built from the yaw alone. This is why the function does not call `player_forward`: that arrow shrinks along the floor when you look up, and you would walk slower while looking at the sky.

```c
    Vector3 right = player_right(player);
```

The right arrow, from the function you just read.

```c
    if (IsKeyDown(KEY_W)) player_step(player, flat, step);
    if (IsKeyDown(KEY_S)) player_step(player, flat, -step);
    if (IsKeyDown(KEY_D)) player_step(player, right, step);
    if (IsKeyDown(KEY_A)) player_step(player, right, -step);
}
```

The table from Part 6, one line for each key. W steps along `flat`. S steps along `flat` by a negative distance: backward. D steps along `right`. A steps along `right` by a negative distance: left.

These are four separate `if` lines, not an `if`/`else` chain. So more than one can run in the same frame. That is what makes a diagonal possible, and it is also what makes the diagonal 1.414 times as fast, as Part 6 showed. The code does exactly what it says: each key that is down is one step.

Notice what `player_walk` does **not** know about: walls. It takes a player and a `dt`, and nothing else. It will happily walk you through a landmark cube. In Week 19 a separate function pushes the player back out of anything solid, straight after this one has run. `player_walk` itself never changes.

**`player_camera`**

```c
Camera3D player_camera(const Player *player)
{
    Vector3 look = player_forward(player);
```

Get the full forward arrow, pitch included. The camera, unlike the feet, must tip up and down.

```c
    Camera3D camera = { 0 };
```

Make a `Camera3D` with every field set to zero. Starting from zero means no field can be left holding rubbish, even if someone forgets a line below.

```c
    camera.position = player->position;
```

The camera is at the eye.

```c
    camera.target = Vector3Add(player->position, look);
```

`Vector3Add` adds two vectors part by part and returns the sum. The position plus the forward arrow is a point 1 meter ahead of the eye, in the direction of the look.

```c
    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
```

Up is +Y. The view never rolls.

```c
    camera.fovy = 70.0f;
    camera.projection = CAMERA_PERSPECTIVE;
```

A 70 degree field of view, and perspective so that far things look small.

```c
    return camera;
}
```

Hand the finished camera back. It is a copy, returned by value. Nothing is stored. Next frame the function is called again and builds a new one.

---

## Part 9: The Game That Uses the Player

The player module can turn, walk and make a camera. It cannot open a window or draw anything. That is the job of `game.h`, `game.c` and `main.c`, the module that has grown since Week 10.

### What does one frame do now?

```
   +--------------------------- one frame ----------------------------+
   |  UPDATE                                                          |
   |    player_turn      mouse and arrow keys change yaw, pitch  NEW  |
   |    player_walk      W, A, S, D change the position          NEW  |
   |  DRAW                                                            |
   |    player_camera    build the camera from the player        NEW  |
   |    DrawGrid         the floor                                    |
   |    landmark cubes   four cubes to walk toward               NEW  |
   |    game_crosshair   a small cross in the middle             NEW  |
   |    game_hud_play    a line of text: X, Z and yaw            NEW  |
   +------------------------------------------------------------------+
```

### What is a landmark?

A **landmark** is something you can recognize from far away and use to tell where you are. An empty grid looks the same in every direction. If you turned, you could not tell how far. So this week's world has four cubes, one in each main direction, each a different colour:

```
   top view of the world (each cube is 8 m from the start)

                         -Z
                     +-------+
                     |  RED  |    (0, -8)
                     +-------+

     +--------+                     +--------+
     | YELLOW |        (o)          |  BLUE  |
     +--------+       start         +--------+
      (-8, 0)        (0, 0)           (8, 0)

                     +-------+
                     | GREEN |    (0, 8)
                     +-------+
                         +Z
```

| Cube | Center (x, y, z) | You face it at a yaw of |
| ---- | ---------------- | ----------------------- |
| Red | (0, 1, -8) | 0 |
| Blue | (8, 1, 0) | 90 degrees |
| Green | (0, 1, 8) | 180 degrees |
| Yellow | (-8, 1, 0) | 270 degrees |

Each cube is 2 m on every side. Its center is at Y = 1, so its bottom is at Y = 0, on the floor.

### What is a crosshair?

A **crosshair** is a small mark in the exact middle of the screen. It shows where you are aiming. It is flat: it is drawn on the screen after the 3D world, like text. Flat things drawn over the 3D view are together called the **HUD**, for heads-up display.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 12: a first-person player who walks
 *       an open grid with the keys and looks around with the mouse.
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
 * @brief Open the window and put the player at the start.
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
 * @brief Close the window.
 * @param game The game to stop.
 * @return Nothing.
 */
void game_stop(Game *game);

#endif /* GAME_H */
```

### Breaking Down `game.h`

| Lines | What they do |
| ----- | ------------ |
| File header, `#ifndef GAME_H`, `#define GAME_H`, `#endif` | The usual header and guard. |
| `#include <raylib.h>` | raylib's types, for every file that includes `game.h`. |
| `#include "player.h"` | **New.** The struct below holds a `Player`, so the compiler must know how big a `Player` is. |
| `typedef struct Game {` ... `} Game;` | The one struct that holds everything the running game needs. |
| `Player player;` | **New.** The player: a position, a yaw and a pitch. This week it is the only field. Every later week adds its own fields below it. |
| `void game_start(Game *game);` | Open the window and put the player at the start. |
| `void game_run(Game *game);` | Run frames until the window is closed. |
| `void game_stop(Game *game);` | Close the window. |

The three public functions are the same three as in Week 10: begin, loop, end. `main` calls only these.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 12: a first-person player who walks
 *       an open grid with the keys and looks around with the mouse.
 * Created: 2026-12-30
 */

#include "game.h"

/** How many landmark cubes stand on the grid. */
#define MARK_COUNT 4

/** How long each edge of a landmark cube is, in meters. */
#define MARK_SIZE 2.0f

/** Where each landmark cube stands, by its center. */
static const Vector3 MARK_SPOTS[MARK_COUNT] = {
    { 0.0f, 1.0f, -8.0f },  // red: straight ahead of the start
    { 8.0f, 1.0f, 0.0f },   // blue: to the right of the start
    { 0.0f, 1.0f, 8.0f },   // green: behind the start
    { -8.0f, 1.0f, 0.0f },  // yellow: to the left of the start
};

/** The color of each landmark cube: red, green, blue and alpha. */
static const Color MARK_COLORS[MARK_COUNT] = {
    { 230, 41, 55, 255 },  // red
    { 0, 121, 241, 255 },  // blue
    { 0, 228, 48, 255 },   // green
    { 253, 249, 0, 255 },  // yellow
};

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 12: The Player");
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
 * @brief Turn and walk the player.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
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
 * @brief Draw one landmark cube, solid with a dark outline.
 * @param i Which landmark to draw, from zero.
 * @return Nothing.
 */
static void game_draw_mark(int i)
{
    DrawCube(MARK_SPOTS[i], MARK_SIZE, MARK_SIZE, MARK_SIZE, MARK_COLORS[i]);
    DrawCubeWires(MARK_SPOTS[i], MARK_SIZE, MARK_SIZE, MARK_SIZE, BLACK);
}

/**
 * @brief Draw every landmark cube.
 * @return Nothing.
 */
static void game_draw_marks(void)
{
    for (int i = 0; i < MARK_COUNT; i++) {
        game_draw_mark(i);
    }
}

/**
 * @brief Draw the whole 3D scene: the floor grid, then the landmarks.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    DrawGrid(40, 1.0f);
    game_draw_marks();
    EndMode3D();
}

/**
 * @brief Draw where the player stands, the way they face, and the controls hint.
 * @param game The game to read the player from.
 * @return Nothing.
 */
static void game_hud_play(Game *game)
{
    Vector3 at = game->player.position;
    float yaw = game->player.yaw * RAD2DEG;
    DrawText(TextFormat("X: %.1f   Z: %.1f   Yaw: %.0f deg", at.x, at.z, yaw), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, Esc to quit", 20, 54, 18, GRAY);
}

/**
 * @brief Draw a clean crosshair at the center of the screen.
 * @return Nothing.
 */
static void game_crosshair(void)
{
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
    Color c = (Color){ 240, 240, 240, 230 };
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
}

/**
 * @brief Draw the screen overlay: the crosshair, then the text.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    game_crosshair();
    game_hud_play(game);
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
    game_hud(game);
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
    CloseWindow();
}
```

### Breaking Down `game.c`

Each piece is named in bold, in the order it appears in the file.

**The include**

```c
#include "game.h"
```

One include is enough. `game.h` brings in `raylib.h` and `player.h`.

**The landmark constants**

```c
#define MARK_COUNT 4
#define MARK_SIZE 2.0f
```

`MARK_COUNT` is how many landmark cubes there are. `MARK_SIZE` is the length of each edge of a cube, in meters. They are defined here and not in a header because only `game.c` needs them.

```c
static const Vector3 MARK_SPOTS[MARK_COUNT] = {
    { 0.0f, 1.0f, -8.0f },  // red: straight ahead of the start
    { 8.0f, 1.0f, 0.0f },   // blue: to the right of the start
    { 0.0f, 1.0f, 8.0f },   // green: behind the start
    { -8.0f, 1.0f, 0.0f },  // yellow: to the left of the start
};
```

An array of four `Vector3` values, as in Week 6: the center of each cube. `static` means only this file can see the array. `const` means nothing may change it. Each row is x, y, z. The Y of every row is 1.0, half the cube's height, so every cube sits on the floor.

```c
static const Color MARK_COLORS[MARK_COUNT] = {
    { 230, 41, 55, 255 },  // red
    { 0, 121, 241, 255 },  // blue
    { 0, 228, 48, 255 },   // green
    { 253, 249, 0, 255 },  // yellow
};
```

A second array with the colour of each cube. A raylib `Color` is four numbers from 0 to 255: red, green, blue and **alpha**, which is how solid the colour is. 255 is fully solid. Row 0 of this array belongs to row 0 of `MARK_SPOTS`, row 1 to row 1, and so on. Two arrays that are read with the same index are called **parallel arrays**.

**`game_open_window`**

```c
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 12: The Player");
    SetTargetFPS(60);
    DisableCursor();
}
```

| Line | What it does |
| ---- | ------------ |
| `SetConfigFlags(FLAG_MSAA_4X_HINT);` | Asks for smoother edges on the cubes and lines. It must come before the window opens. |
| `InitWindow(1600, 900, ...);` | Opens a window 1600 pixels wide and 900 tall, with this title. |
| `SetTargetFPS(60);` | Asks for 60 frames a second, so `dt` is near 1/60. |
| `DisableCursor();` | **New.** Captures the mouse, as in Part 5: hides the pointer and holds it in the window. |

Without `DisableCursor` the program still runs, but the pointer stays visible and stops at the edge of the screen, and so does your turning.

**`game_reset`**

```c
static void game_reset(Game *game)
{
    player_init(&game->player);
}
```

Put the player at the start. `game->player` is the `Player` inside the `Game`. The `&` in front takes its address, because `player_init` wants a pointer. This function is one line now. It is its own function because every later week adds a line to it: the doors, the items, the drones.

**`game_move`**

```c
static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
}
```

Turn first, then walk. The order matters. `player_walk` reads the yaw to find its arrows. If you walked first, each step would use the yaw from the frame before, and the walking would always be one frame behind the looking.

**`game_update`**

```c
static void game_update(Game *game, float dt)
{
    game_move(game, dt);
}
```

The whole update half of a frame. This week that is only moving. Later weeks add their own lines here.

**`game_draw_mark`**

```c
static void game_draw_mark(int i)
{
    DrawCube(MARK_SPOTS[i], MARK_SIZE, MARK_SIZE, MARK_SIZE, MARK_COLORS[i]);
    DrawCubeWires(MARK_SPOTS[i], MARK_SIZE, MARK_SIZE, MARK_SIZE, BLACK);
}
```

Draws landmark number `i`. `DrawCube` takes a center, then a width, a height and a length, then a colour. All three sizes are `MARK_SIZE`, so the box is a true cube. `DrawCubeWires` takes the same things and draws only the twelve edges, here in black. The edges make the corners of the cube show up. Without them a cube of one flat colour looks like a flat shape.

**`game_draw_marks`**

```c
static void game_draw_marks(void)
{
    for (int i = 0; i < MARK_COUNT; i++) {
        game_draw_mark(i);
    }
}
```

A `for` loop from Week 5 that draws all four. Add a fifth row to both arrays and change `MARK_COUNT` to 5, and a fifth cube appears.

**`game_draw_world`**

```c
static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    DrawGrid(40, 1.0f);
    game_draw_marks();
    EndMode3D();
}
```

Everything between `BeginMode3D` and `EndMode3D` is drawn in 3D through the camera it is given. `DrawGrid(40, 1.0f)` draws a grid of 40 squares by 40 squares, each 1 meter, centered on the origin and lying on the floor. So the grid runs from -20 to +20 on both X and Z. One grid square is one meter: you can count your steps. Then the four cubes are drawn.

**`game_hud_play`**

```c
static void game_hud_play(Game *game)
{
    Vector3 at = game->player.position;
    float yaw = game->player.yaw * RAD2DEG;
```

The first line copies the player's position into a short name, `at`. The second turns the yaw from radians into degrees for showing: `RAD2DEG` is 180 / π. The player's own `yaw` is not changed. Only this local copy is in degrees.

```c
    DrawText(TextFormat("X: %.1f   Z: %.1f   Yaw: %.0f deg", at.x, at.z, yaw), 20, 20, 24, RAYWHITE);
```

`TextFormat` works like `printf` from Week 2, but it hands the finished text back and does not print it. `%.1f` shows a `float` with one digit after the point. `%.0f` shows it with none. `DrawText` then draws that text 20 pixels from the left and 20 from the top, 24 pixels tall, in an off-white. Y is not shown, because it is always 1.7.

```c
    DrawText("Mouse aim, WASD move, Esc to quit", 20, 54, 18, GRAY);
}
```

A second, smaller line of help below the first: 54 pixels down, 18 pixels tall, in grey.

**`game_crosshair`**

```c
static void game_crosshair(void)
{
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
    Color c = (Color){ 240, 240, 240, 230 };
```

This function is copied unchanged from the finished game. The first line makes two variables in one statement, with a comma between them. `cx` and `cy` are the middle of the screen: 1600 / 2 = 800 and 900 / 2 = 450. The second line is the crosshair's colour: nearly white, with an alpha of 230 out of 255, so it is very slightly see-through.

```c
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
```

`DrawLine` takes a start x and y, an end x and y, and a colour. These are four short lines, each 8 pixels long, that stop 5 pixels short of the center:

```
                    (800, 437)
                        |
                        |
                    (800, 445)

   (787,450)----(795,450)   .   (805,450)----(813,450)
                         (800,450)
                    (800, 455)
                        |
                        |
                    (800, 463)
```

| Line | From | To | Which arm |
| ---- | ---- | -- | --------- |
| 1 | (787, 450) | (795, 450) | Left |
| 2 | (805, 450) | (813, 450) | Right |
| 3 | (800, 437) | (800, 445) | Top |
| 4 | (800, 455) | (800, 463) | Bottom |

The gap in the middle lets you see the thing you are aiming at.

```c
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
}
```

A dot of radius 2 pixels in the exact center. `DrawCircleV` wants its center as a `Vector2` of `float` values, so `cx` and `cy` are each cast from `int` to `float` with `(float)`, and wrapped in a compound literal.

**`game_hud`**

```c
static void game_hud(Game *game)
{
    game_crosshair();
    game_hud_play(game);
}
```

The whole overlay: the crosshair, then the text.

**`game_draw`**

```c
static void game_draw(Game *game)
{
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(camera);
    game_hud(game);
    EndDrawing();
}
```

| Line | What it does |
| ---- | ------------ |
| `Camera3D camera = player_camera(&game->player);` | **New.** Build this frame's camera from the player. Last week the camera moved by itself. Now it comes from where you are and where you look. |
| `BeginDrawing();` | Start the frame. |
| `ClearBackground((Color){ 8, 10, 14, 255 });` | Wipe the frame to a very dark blue-grey. |
| `game_draw_world(camera);` | Draw the 3D world through the camera. |
| `game_hud(game);` | Draw the flat overlay on top. It must come **after** the world, or the world would be painted over it. |
| `EndDrawing();` | Show the finished frame, and wait so that the game holds 60 frames a second. |

**`game_frame`**

```c
static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}
```

One frame: update, then draw. `GetFrameTime()` is the `dt` that travels down through `game_update` and `game_move` to `player_turn` and `player_walk`.

**`game_start`**

```c
void game_start(Game *game)
{
    game_open_window();
    game_reset(game);
}
```

Open the window, then set the player.

**`game_run`**

```c
void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}
```

The game loop from Week 10: run frames until the window's close button or the **Esc** key is pressed.

**`game_stop`**

```c
void game_stop(Game *game)
{
    (void)game;
    CloseWindow();
}
```

`CloseWindow` closes the window and lets go of the mouse. The line `(void)game;` is new. This week `game_stop` has nothing in the `Game` to clean up, so it never uses its parameter, and with `-Wextra` the compiler warns about a parameter that is never used. Writing `(void)game;` uses it in a way that does nothing. It tells the compiler, and the reader, "I know". The parameter stays because later weeks load models and sounds into the `Game`, and this is where they are given back.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 12 game: open the game, run frames until the
 *       window closes, then clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 12 game: walk and look around.
 * @return Zero when the program ends well.
 */
int main(void)
{
    Game game;
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

### Breaking Down `main.c`

```c
#include "game.h"
```

One include. `main` only needs to know the `Game` type and the three public functions.

```c
    Game game;
```

The one `Game` variable. It lives in `main` for the whole run of the program. It is not set to anything here: `game_start` fills it in.

```c
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
```

Start, run, stop, and return 0 to say that all went well. Each call passes the address of `game`, so all three work on the same one. `main` stays tiny. Everything new this week is behind these four lines.

---

## Part 10: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the first-person player on a grid.
#
# BRIEF:
# make        builds player, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := player

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week
SOURCES := main.c game.c player.c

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
| `PROGRAM := player` | The name of the program to build. |
| `CC := cc` | The compiler to use: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | The compiler's switches: use the C17 standard, turn on every warning, and look for headers such as `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs for windows, input, sound and graphics. The `\` at the end of the first line joins it to the next. |
| `SOURCES := main.c game.c player.c` | Every C file of the week. `player.c` is the new one. Leave it out and the linker will say that `player_init` is an undefined symbol. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `player`. |
| `$(PROGRAM): $(SOURCES)` | `player` depends on the three C files. If any is newer than `player`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the rule's target, `player`. This line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not names of files. |

There is no `-lm` in the command. On a Mac, `sinf` and `cosf` are in the system library that every program links with by itself.

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the first-person player on a grid.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, player.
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
SOURCES="main.c game.c player.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o player
echo "Built: player"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./player
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="main.c game.c player.c"` | The same list of C files as in the `Makefile`. |
| `FRAMEWORKS="..."` | The same list of frameworks. |
| `cc -std=c17 ... -o player` | The same compile-and-link command, written out in full. |
| `echo "Built: player"` | Prints a line so that you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./player; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 11: Build and Run It

From the `WEEK012` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c player.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o player
```

> **Stop and predict:** `game_open_window` asks for a window of 1600 by 900 and for 60 frames a second. One frame at 60 a second lasts how many milliseconds? Work it out before you run the program: 1000 divided by 60.

Now run it:

```
./player
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

raylib prints a log in the terminal as it starts. Most of it describes your Mac's graphics card and is different on every Mac. These lines are the ones that come from your code:

```
INFO: Initializing raylib 6.2
INFO: DISPLAY: Trying to enable MSAA x4
INFO:     > Screen size:  1600 x 900
INFO: TIMER: Target time per frame: 16.667 milliseconds
```

| Line | Which line of `game.c` caused it |
| ---- | -------------------------------- |
| `Trying to enable MSAA x4` | `SetConfigFlags(FLAG_MSAA_4X_HINT);` |
| `Screen size:  1600 x 900` | `InitWindow(1600, 900, ...);` |
| `Target time per frame: 16.667 milliseconds` | `SetTargetFPS(60);` and 1000 / 60 = 16.667 |

No file is loaded this week, so the log names no files. The grid, the cubes, the crosshair and the text are all drawn by code.

Now play. Do these in order, and watch the line of text at the top left:

1. **Do nothing.** You face a red cube. The text says `X: 0.0   Z: 0.0   Yaw: 0 deg`.
2. **Move the mouse to the right, slowly.** The world slides to the left and the yaw counts up. Stop when it says about 90. You are facing the blue cube.
3. **Keep going** to 180 (green), 270 (yellow) and 360. At 360 the red cube is in front of you again, and the yaw does **not** go back to 0. It keeps counting.
4. **Push the mouse away from you.** You look up. Keep pushing. The view stops before it is straight up. That is the clamp.
5. **Face the red cube and hold W.** Z counts down from 0.0 toward -8.0, about 4 each second. X stays the same.
6. **Keep holding W.** You walk straight through the cube and out of the other side. Nothing in this week's world is solid.
7. **Hold D.** You slide to the right without turning: a strafe.
8. **Try the arrow keys.** They turn you with no mouse at all.

> **Try it:** stand at the start facing the red cube and note the time. Hold W until Z reads -8.0. It takes about two seconds: 8 meters at 4 meters a second. Now go back and do it holding W and D together, then look at how far you went in the same two seconds.

---

## Part 12: Watch It Run

These four pictures are from this week's program. Each one was made by setting the player's position, yaw and pitch to fixed values, so you can check every number against the formulas.

![The start: a red cube straight ahead on a white grid, with the crosshair on the cube.](img/WEEK012-FIG01.png)

**Figure 1.** The start of the program. The player is at (0, 0) with a yaw of 0. Look for:

- The text at the top left: `X: 0.0   Z: 0.0   Yaw: 0 deg`, and the grey help line under it.
- The red cube dead ahead. Yaw 0 faces -Z, and the red cube is at Z = -8.
- The crosshair in the exact middle of the picture. It sits a little below the cube's top edge: the crosshair is at eye height, 1.7 m, and the cube is 2 m tall.
- The grid lines running away from you and closing together in the distance. That is the perspective projection at work. The grid ends 20 m away, which is why it stops a little below the height of the crosshair.

![The same view but the cube ahead is blue and the text says yaw 90 degrees.](img/WEEK012-FIG02.png)

**Figure 2.** The same spot, turned a quarter turn to the right. Look for:

- The text now says `Yaw: 90 deg`. X and Z have not changed: turning does not move you.
- The cube ahead is now **blue**. At a yaw of 90 degrees the forward arrow is (1, 0), which points along +X, and the blue cube is at X = 8.
- Everything else is the same as Figure 1. The blue cube is the same distance away as the red one was, so it is the same size on the screen.

![Seen from further back and looking slightly down: the red cube on the left and the blue cube on the right, with the crosshair on the floor between them.](img/WEEK012-FIG03.png)

**Figure 3.** The player has walked to X = -5, Z = 6, turned to a yaw of 45 degrees, and is looking a little **down** (a pitch of -0.35 radians, about 20 degrees). Look for:

- The text: `X: -5.0   Z: 6.0   Yaw: 45 deg`. The text does not show the pitch.
- Two cubes at once: red on the left and blue on the right. At 45 degrees you face halfway between -Z and +X, so the cube on -Z is to your left and the cube on +X is to your right.
- The crosshair is on the **floor**, not on the horizon. Looking down moves the whole world up the screen.
- You can see two faces of each cube, with a black edge line from `DrawCubeWires` where the two faces meet.

![Looking up: most of the picture is dark sky, with a green cube at the bottom left and a yellow cube at the bottom right.](img/WEEK012-FIG04.png)

**Figure 4.** The player is at X = 3, Z = -3 with a yaw of 225 degrees, looking **up** (a pitch of 0.5 radians, about 29 degrees). Look for:

- The text: `X: 3.0   Z: -3.0   Yaw: 225 deg`.
- The green cube at the bottom left and the yellow cube at the bottom right. A yaw of 225 degrees is halfway between 180 (green) and 270 (yellow).
- Most of the picture is empty. Looking up moves the world **down** the screen, so the grid is only a thin strip along the bottom edge and the cubes are partly cut off by it.
- The crosshair has not moved. It is always in the middle of the screen. It is the world that moves.

---

## Your Turn

**1. Easy: a faster walk.** In `player.h`, change `PLAYER_SPEED` from `4.0f` to `8.0f`. Rebuild and run. How long does it now take to reach the red cube? Put it back when you are done.

**2. Easy: a heavier mouse.** Change `PLAYER_MOUSE` from `0.0025f` to `0.001f`. Predict first: will the view turn more or less for the same hand movement? Which value do you like better?

**3. Easy: a fifth landmark.** Add a fifth cube, in any colour you like, at (8, 1, -8). You must change three things in `game.c`. At which yaw should you see it from the start? Work it out before you run.

**4. Medium: show the pitch.** Change `game_hud_play` so that the top line also shows the pitch in degrees. Then look up as far as you can. What number does it stop at?

**5. Medium: a yaw that wraps.** In `game_hud_play`, make the yaw on the screen always stay between 0 and 360, however many times the player has turned, to the left or to the right. Change only what is **shown**, not `player.yaw` itself. The function `fmodf(a, b)` from `math.h` gives the remainder of `a` divided by `b`. Be careful: for a negative `a` the remainder is negative.

**6. Hard: fair diagonals.** Change `player_walk` so that a diagonal is no faster than a straight line. Build one move vector from the keys, normalize it if its length is more than zero, and take a single step along it. `Vector3Add`, `Vector3Scale`, `Vector3Length` and `Vector3Normalize` from `raymath.h` will help. Keep every function to eight lines. (Do this in a copy of the folder. The book's `player.c` must stay the same as the engine's.)

**7. Game: a look-at test.** Draw the crosshair in red when the player is looking almost straight at the red cube, and in its normal colour otherwise. Hint: make a unit vector from the player to the cube with `Vector3Subtract` and `Vector3Normalize`. Then `Vector3DotProduct` of that and `player_forward` is close to 1 when the two arrows point the same way. Try "greater than 0.99".

---

## Review

1. Which five numbers make up a `Player`?
2. At a yaw of 0, which way does the player face, and which way is the player's right?
3. Write the flat forward vector for a yaw of 90 degrees. Then write the right vector for the same yaw.
4. Why is the pitch clamped to 1.3 radians and not allowed to reach a quarter turn?
5. `player_turn` multiplies the arrow keys by `dt` but not the mouse. Why?
6. Why does `player_turn` **subtract** the mouse's Y movement from the pitch?
7. Why does `player_walk` build its own `flat` vector and not call `player_forward`?
8. You hold W and D together for one second. About how far do you move, and why?
9. What does `DisableCursor` do, and what would playing be like without it?
10. `player_camera` sets `camera.target` to the position plus the forward vector. How far from the eye is that point, and does the distance matter?

The answers are at the end of the book.

---

## Key Takeaways

1. A first-person player is five numbers: a position, a yaw and a pitch. The camera is worked out from them every frame and is never stored.
2. Yaw 0 faces -Z, and yaw grows as you turn right. Forward on the floor is `(sin(yaw), 0, -cos(yaw))`. Right is `(cos(yaw), 0, sin(yaw))`.
3. Pitch tips the forward arrow up by `sin(pitch)` and shrinks its flat part by `cos(pitch)`. The arrow keeps a length of 1.
4. Clamp the pitch short of straight up. A clamp is two `if` lines.
5. A mouse gives a distance for this frame: do not multiply it by `dt`. A held key gives only yes or no: multiply its speed by `dt`.
6. Speed times `dt` gives one frame's step. That makes the game run the same on a fast Mac and a slow one.
7. Walk along the flat arrow and change only X and Z, so that looking up never lifts you off the floor or slows you down.
8. Read the code for what it really does. Here, two keys are two steps, so a diagonal is 1.414 times as fast.
9. `const` on a pointer parameter is a promise to read and not to write.
10. Keep modules apart. `player.c` knows nothing about windows or walls. `game.c` knows nothing about sines.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Alpha** | The fourth number of a colour: how solid it is, from 0 (invisible) to 255 (fully solid). |
| **Capture the mouse** | To hide the pointer and hold it in the window so that the mouse can move without end. |
| **Clamp** | To hold a value between a low limit and a high limit. |
| **Compound literal** | A struct value written on the spot, such as `(Vector3){ 0.0f, 1.7f, 0.0f }`. |
| **`const`** | On a pointer parameter, a promise that the function only reads through the pointer. |
| **Crosshair** | A small mark in the middle of the screen that shows where you are aiming. |
| **Degree** | A unit for angles. A full turn is 360 degrees. |
| **Eye height** | How far the player's eyes are above the floor: 1.7 m in this game. |
| **Field of view** | The angle the camera sees, here from the top of the picture to the bottom. |
| **First person** | Seeing the game through the character's own eyes. |
| **Forward vector** | The unit vector that points the way the player faces. |
| **Frame-rate independent** | Behaving the same however many frames a second the game runs at. |
| **HUD** | Heads-up display: the flat text and shapes drawn over the 3D view. |
| **Landmark** | Something you can recognize from far away and use to tell where you are. |
| **Mouse delta** | How far the mouse moved since the last frame, in pixels. |
| **Normalize** | To make a vector's length 1 without changing its direction. |
| **Parallel arrays** | Two arrays that are read with the same index, so row `i` of one belongs to row `i` of the other. |
| **Pitch** | The angle the player looks up or down. |
| **Radian** | A unit for angles. A full turn is 2π radians, about 6.283. |
| **Right vector** | The unit vector that points to the player's right, flat on the floor. |
| **Sensitivity** | How far the view turns for each pixel the mouse moves. |
| **Strafe** | To move sideways without turning. |
| **Unit vector** | A vector whose length is exactly 1. |
| **Yaw** | The angle the player has turned left or right. |

---

Next: [Week 12a — Every Line and Every Step in LLDB](WEEK012a.md).
