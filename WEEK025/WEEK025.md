# Week 25: Hunters: Drones That Fly, Chase and Keep Their Distance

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

- Describe a flying enemy in C with one small `struct`: where it is, how far its rotors have turned, and whether it is still alive
- Place eight drones in four rooms from one table of mirrored start points
- Make a drone **chase** the player with three steps: subtract, normalize, multiply by speed and time
- Explain the **standoff** rule that stops a drone 1.5 m short, and what would go wrong without it
- Make a drone bob gently in the air with `sinf`
- Make a blocked drone **slide round** what stopped it, using a dot product to notice that it was stopped
- Cap the frame step, so that one slow frame cannot fling anything through a wall
- Say honestly what these drones cannot do: they can slide round an obstacle, but they cannot plan a route
- Draw one drone body and four spinning rotors from two models, with neighbouring rotors turning opposite ways
- Count the living drones and show the number on the HUD

This week belongs to **Chapter 25: Drones in the game** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 24

Last week you built the drone in Blender. It never moved. It was two files:

| File | What is in it | Built by |
| ---- | ------------- | -------- |
| `engine/assets/drone.glb` | The body: hull, four booms, four motors, legs, a camera ball | `build_drone` |
| `engine/assets/rotor.glb` | One two-blade rotor, centered on its own spin axis | `build_rotor` |

The body is a round red hull with four **booms** (arms) that reach out in an X. Each boom ends in a motor. Here is the body from above, with the numbers that matter this week:

```
   top view of drone.glb (meters)                 -Z
                                                   ^
        motor                   motor              |
       (-0.4375, -0.4375)      (+0.4375, -0.4375)  +---> +X
              o                 o
               \               /
                \   +-----+   /        each motor sits 0.4375 m
                 \  |     |  /         from the center along X
                  \ | hull| /          AND 0.4375 m along Z
                  / |     | \
                 /  +-----+  \         the hull is 0.25 m in radius
                /             \
               /               \
              o                 o
       (-0.4375, +0.4375)      (+0.4375, +0.4375)
        motor                   motor
```

Three facts from Week 24 carry straight into this week's C:

- The motors are at ±0.4375 on X and ±0.4375 on Z. In `build_props.py` that number is `MOTOR_OFF`.
- The gold **bell** on top of each motor ends 0.140625 m above the drone's center.
- The rotor is a **separate** model. If the blades were part of the body, they could not turn without the whole drone turning.

The drone's center, the point (0, 0, 0) of the model, is the middle of the hull. When the game says "draw the drone at this position", that is the point it means.

This week the drone comes alive. Eight of them start in the four rooms, lift off, and come for you.

> **Watch out:** this week the drones chase you and crowd you, but they do **not** hurt you. Health arrives in Week 29, and the shotgun in Weeks 26 and 27. For now you can study them from very close.

---

## Part 1: What a Hunter Needs

### What is a drone, to a game?

Like the door in Week 20, a drone is a model, a state and a rule.

| Thing | What it is | Where it lives |
| ----- | ---------- | -------------- |
| Two **models** | The body and one rotor | `drone.glb`, `rotor.glb` |
| A **state** | Five values for each drone | The `Drone` struct in `drone.h` |
| A **rule** | Fly toward the player, but stop 1.5 m short; if blocked, slide round | `drone_fly` and its helpers in `drone.c` |

The models never change. Sixty times a second the rule changes the state a little, and the game draws the same two models in the new place.

### What does one drone need to remember?

```
   +-------------------------- Drone --------------------------+
   |  pos     (x, y, z)    where the drone hovers right now    |
   |  spin    degrees      how far its rotors have turned      |
   |  alive   0 or 1       1 while it is still flying          |
   |  slide   (x, y, z)    which way to slide round something  |
   |  dodge   seconds      how much sliding is left            |
   +-----------------------------------------------------------+
```

The last two are its whole memory of trouble. They are used only when something is in the way. Notice what is **not** there:

- No speed. Every drone flies at the same speed, so the speed is a `#define`, not a field.
- No direction, most of the time. The drone works out its direction fresh every frame, from where it is and where you are. Only while it is sliding round something does it remember one, in `slide`.
- No "which room am I in". The drone does not know about rooms at all.

A drone with so little memory cannot plan a route. It can only react. You will see exactly what that means in Part 6.

### What does a drone do in one frame?

```
   +--------------------- one drone, one frame ---------------------+
   |  1. drone_chase     step toward the player (unless close),     |
   |                     or slide, and set the hover height         |
   |  2. world_collide   get pushed out of walls, crates, pedestals |
   |  3. doors_collide   get pushed out of shut doors               |
   |  4. drone_notice    pushed straight back? start sliding        |
   |  5. spin += ...     turn the rotors a little                   |
   +----------------------------------------------------------------+
```

Steps 2 and 3 are the same functions that keep **you** out of the walls. A drone is pushed about as a circle on the floor, just as the player is. Only the radius is different.

---

## Part 2: Chasing with Vectors

### What is a chase?

To **chase** is to keep moving toward something that may itself be moving. The drone never works out a path. Each frame it asks one question: "which way is the player from here, right now?" Then it takes one small step that way.

You already have every tool. In Week 11 you learned that a **vector** is an arrow with a direction and a length, and in Week 12 you walked the player with one.

### Step 1: subtract to get the arrow

To get the arrow **from** the drone **to** the player, subtract the drone's position from the player's position.

```
   top view                      player (0, 0)
                                    P
                                   /^
                                  / |
                    to = P - D   /  |  to.z = 0 - (-5) = 5
                                /   |
                               /    |
                              D-----+
                  drone (-3, -5)   to.x = 0 - (-3) = 3
```

"Target minus self" is worth learning by heart. It always gives the arrow from you to the target. Get it backwards and the drone runs **away**.

Only X and Z are used. The drone's height is handled separately, so the arrow is flat on the floor.

### Step 2: measure the arrow

The arrow's length is the distance between the two, by the Pythagorean theorem:

```
   dist = sqrt(to.x * to.x + to.z * to.z)
        = sqrt(3 * 3 + 5 * 5)
        = sqrt(34)
        = 5.831 m
```

### Step 3: normalize, then scale

The arrow (3, 5) points the right way, but it is 5.831 m long. If the drone moved by the whole arrow it would land on top of you in one frame. You want only the **direction**. Dividing each part by the length gives a **unit vector**: an arrow of length exactly 1. That is **normalizing**, from Week 11.

```
   unit.x = to.x / dist = 3 / 5.831 = 0.5145
   unit.z = to.z / dist = 5 / 5.831 = 0.8575
```

Now multiply by how far the drone should travel this frame. Distance is speed times time:

```
   step = DRONE_SPEED * dt = 1.3 m/s * (1/60) s = 0.02167 m
```

That is about 2 centimeters a frame. Sixty of those make 1.3 m in a second.

### One frame by hand

Here is the whole thing for drone 0 on its very first frame, with `dt` = 1/60 second.

| Quantity | Sum | Value |
| -------- | --- | ----- |
| `to.x` | 0 - (-3) | 3 |
| `to.z` | 0 - (-5) | 5 |
| `dist` | sqrt(3 × 3 + 5 × 5) | 5.830952 |
| `to.x / dist` | 3 / 5.830952 | 0.514496 |
| `to.z / dist` | 5 / 5.830952 | 0.857493 |
| step in X | 0.514496 × 1.3 × (1/60) | 0.011147 |
| step in Z | 0.857493 × 1.3 × (1/60) | 0.018579 |
| new `pos.x` | -3 + 0.011147 | **-2.988853** |
| new `pos.z` | -5 + 0.018579 | **-4.981421** |

> **Stop and predict:** the drone moved 0.011147 m in X and 0.018579 m in Z. How far did it move in a straight line? (Hint: it is a number you have already seen.)

sqrt(0.011147² + 0.018579²) = 0.02167 m: exactly `DRONE_SPEED * dt`. That is what normalizing buys you. Whatever direction the drone flies, it covers the same distance each frame.

To check the hand sums, a test copy of this week's program printed drone 0's real position for its first frames, stepping exactly 1/60 s a frame:

```
f=0 d0=(-3.000000, 1.400000, -5.000000) spin=0.000
f=1 d0=(-2.988853, 1.400000, -4.981421) spin=24.000
f=2 d0=(-2.977705, 1.403271, -4.962842) spin=48.000
f=3 d0=(-2.966558, 1.406533, -4.944263) spin=72.000
```

Line `f=1` is the table above, to six places. The middle number, the height, begins to rise on frame 2. That is Part 4.

---

## Part 3: The Standoff Rule

### What is a standoff?

A **standoff distance** is how close something comes before it stops and holds. The drones' standoff is 1.5 m. A drone advances only while it is **farther** than that from you:

```
   top view                          the standoff circle, 1.5 m
                                          . - ~ ~ - .
                                       .'             '.
      D ------> ------> ------>  D   :        P         :
      far away: keep flying      ^    '.             .'
                                 |       ' - ~ ~ - '
                                 stops here and hovers
```

In C it is one choice, made when the drone picks the direction to fly:

```c
    return Vector3Length(to) > DRONE_STANDOFF ? Vector3Normalize(to) : (Vector3){ 0 };
```

`to` is the arrow from the drone to you. If it is longer than 1.5 m, the answer is that arrow normalized: fly that way. If not, the answer is `(Vector3){ 0 }`, an arrow with x, y and z all zero: fly no way at all. `Vector3Length` and `Vector3Normalize` do Steps 2 and 3 of Part 2 for you.

### Why stop at all?

Think about a drone with no such test. It would fly at you every frame and never stop, until it sat right on top of you. In a first-person game the player **is** the camera. So the drone's model would swallow the camera, and the screen would fill with drone. You could not see the room, and you could not see what you were meant to shoot.

The fix is not cleverer movement. It is to stop moving. One test, and the drone hangs in front of you at arm's length and a half, where you can see it and it can menace you.

### Does it really stop at 1.5 m?

Not exactly, and it is worth seeing why. The drone moves in steps of about 0.0217 m. On some frame it is a little more than 1.5 m away, so it takes one more step. That step carries it just inside. On the next frame the test fails, and it stops. So it comes to rest somewhere between 1.478 m and 1.5 m.

The same test copy printed every drone's distance from the player, along the floor, twice a second. The player stood still at the start. Here are the two drones of room A:

| Time (s) | Drone 0 distance (m) | Drone 1 distance (m) | Closed in that half second |
| -------- | -------------------- | -------------------- | -------------------------- |
| 0.0 | 5.831 | 5.831 | |
| 0.5 | 5.181 | 5.181 | 0.650 |
| 1.0 | 4.531 | 4.531 | 0.650 |
| 1.5 | 3.881 | 3.881 | 0.650 |
| 2.0 | 3.231 | 3.231 | 0.650 |
| 2.5 | 2.581 | 2.581 | 0.650 |
| 3.0 | 2.035 | 2.035 | 0.546 |
| 3.5 | 1.493 | 1.493 | 0.542 |
| 4.0 | 1.493 | 1.493 | 0 |
| 20.0 | 1.493 | 1.493 | 0 |

Read three things from the table:

1. Each half second the drone closes 0.650 m. That is 1.3 m/s × 0.5 s. The speed is steady, as the hand sum said it would be.
2. Between 2.5 s and 3.0 s it closes only 0.546 m. The drone clipped the corner of the pedestal in the middle of the room, and getting round it cost a little time. Part 6 explains.
3. From 3.5 s on, the distance is 1.493 m and never changes again. The drone has stopped, a hair inside 1.5 m, exactly as predicted.

The two drones show the same numbers because they start as mirror images of each other, and you are standing on the mirror line.

---

## Part 4: Hovering

### What is a bob?

A real quadcopter never hangs perfectly still. To **bob** is to drift gently up and down. One line gives every drone a bob:

```c
    drone->pos.y = DRONE_FLY_Y + 0.0625f * sinf(drone->spin * DEG2RAD * 0.125f);
```

You met the **sine** function in Week 11. Feed `sinf` an angle that keeps growing, and its answer swings smoothly between -1 and +1, for ever:

```
   sinf(angle)
    +1 |      .-~-.                  .-~-.
       |    .'     '.              .'     '.
     0 +---'---------'------------'---------'-----> angle
       |              '.        .'
    -1 |                '-.__.-'
       0      90     180    270    360    450 degrees
```

The line uses that swing in three steps:

| Piece | What it does |
| ----- | ------------ |
| `drone->spin * DEG2RAD * 0.125f` | An angle that keeps growing. `spin` is the rotor angle in degrees. `DEG2RAD` turns degrees into radians, which is what `sinf` wants. `0.125f` slows it down to one eighth. |
| `0.0625f * sinf(...)` | The swing, shrunk from ±1 to ±0.0625 m. That is ±1/16 m, about 6 cm. |
| `DRONE_FLY_Y + ...` | The swing, lifted to sit around the flying height of 1.4 m. |

So the drone's height moves smoothly between 1.3375 m and 1.4625 m.

How long does one bob take? `spin` grows by 1440 degrees a second. One eighth of that is 180 degrees a second. A sine needs 360 degrees for one full swing. So one bob takes 2 seconds.

> **Look deeper:** the bob reuses `spin`, the rotor angle, as its clock. That saves a fourth field in the struct. The cost is that the two are tied together: every drone starts with `spin` at 0 and adds the same amount each frame, so all eight drones bob in perfect step, like a row of dancers. One of this week's exercises fixes that.

Check frame 2 of the printout in Part 2. `spin` was 24 when the height was set. 24 × 0.125 = 3 degrees. sin(3°) = 0.052336. Times 0.0625 is 0.003271. Add 1.4 and you get 1.403271. The program printed `1.403271`.

---

## Part 5: The Drone Module

### `drone.h`

`drone.h` and `drone.c` are the finished game's drone module, with one part still in its simple form. The chasing, hovering and sliding are exactly as the game keeps them. The shotgun test `drones_shoot` is already here, with its two `#define`s, but nothing calls it yet, and Week 27 will grow it. You will read it briefly now and properly then.

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: drone.h
 * Desc: The hunter drones: small flying robots that slowly chase the player,
 *       hurt on contact, and burst when the shotgun catches them.
 * Created: 2026-12-30
 */

#ifndef DRONE_H
#define DRONE_H

#include <raylib.h>

#include "door.h"

/** The most drones the level can hold. */
#define DRONE_MAX 8
/** How fast a drone flies toward the player, in meters each second. */
#define DRONE_SPEED 1.3f
/** The height a drone hovers at, in meters. */
#define DRONE_FLY_Y 1.4f
/** How close a drone flies before it holds and hovers, in meters. */
#define DRONE_STANDOFF 1.5f
/** How near a drone must be to hurt the player, in meters. */
#define DRONE_TOUCH 1.75f
/** The drone's body radius, for pushing it out of walls and shut doors. */
#define DRONE_RADIUS 0.75f
/** The longest a blocked drone slides sideways, in seconds. */
#define DRONE_DODGE_TIME 3.0f
/** A push this directly against the flight means the drone is blocked. */
#define DRONE_HEAD_ON -0.97f
/** How far ahead a sliding drone looks for a clear way, in meters. */
#define DRONE_PROBE 0.3f
/** How far each motor sits from the drone's center along X and Z, in meters. */
#define DRONE_MOTOR_OFF 0.4375f
/** How high the rotors sit above the drone's center, in meters. */
#define DRONE_ROTOR_Y 0.1640625f
/** How fast the rotors turn, in degrees each second. */
#define DRONE_ROTOR_RATE 1440.0f
/** How far the shotgun reaches a drone, in meters. */
#define DRONE_SHOOT_RANGE 16.0f
/** How tight the shotgun cone is, as the smallest aim-to-drone dot. */
#define DRONE_SHOOT_DOT 0.95f

/** @brief One hunter drone flying the level. */
typedef struct Drone {
    Vector3 pos;    // Where the drone hovers, in world space.
    float spin;     // The rotor angle, in degrees, for drawing.
    int alive;      // One while the drone is still flying.
    Vector3 slide;  // The way to slide while going around something.
    float dodge;    // Seconds of sliding left.
} Drone;

/**
 * @brief Place the drones around the rooms and report how many.
 * @param drones The array to fill, at least DRONE_MAX long.
 * @param count Set to the number of drones placed.
 * @return Nothing.
 */
void drones_init(Drone drones[], int *count);

/**
 * @brief Fly every living drone a step toward the player and spin its rotors.
 * @param drones The drones.
 * @param count How many drones there are.
 * @param doors The doors, so a drone is blocked by a shut one.
 * @param door_count How many doors there are.
 * @param target The player position to chase.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void drones_update(Drone drones[], int count, Door doors[], int door_count, Vector3 target,
                   float dt);

/**
 * @brief Find a living drone close enough to touch the player.
 * @param drones The drones.
 * @param count How many drones there are.
 * @param player The player position.
 * @return The index of a touching drone, or -1 if none.
 */
int drones_touch(const Drone drones[], int count, Vector3 player);

/**
 * @brief Destroy the first living drone caught in the shotgun's aim cone.
 * @param drones The drones.
 * @param count How many drones there are.
 * @param from Where the shot starts, in world space.
 * @param aim The unit direction the player is aiming.
 * @return The index of the drone destroyed, or -1 if none was hit.
 */
int drones_shoot(Drone drones[], int count, Vector3 from, Vector3 aim);

/**
 * @brief Count how many drones are still flying.
 * @param drones The drones.
 * @param count How many drones there are.
 * @return The number still alive.
 */
int drones_alive(const Drone drones[], int count);

#endif /* DRONE_H */
```

### Breaking Down `drone.h`

```c
#ifndef DRONE_H
#define DRONE_H
...
#endif /* DRONE_H */
```

The header guard, as in every header. A second include of this file is skipped.

```c
#include <raylib.h>

#include "door.h"
```

`raylib.h` gives `Vector3`. `door.h` gives the `Door` type, because `drones_update` takes the doors as a parameter. A drone has to know about doors so that a shut one can stop it.

Now the fourteen `#define`s. Each is a **tuning value**: a number you can change to alter how the game feels, without touching the code that uses it. For each one, the table says what changing it does.

| `#define` | Value | What it means | Make it bigger and... |
| --------- | ----- | ------------- | --------------------- |
| `DRONE_MAX` | 8 | Room in the array for 8 drones | ...you may add rows to the start table. The table has exactly 8 rows now, so the array is full. |
| `DRONE_SPEED` | 1.3 m/s | How fast a drone flies | ...they close in sooner. You walk at 4.0 m/s (`PLAYER_SPEED`), so at 1.3 you can always walk away. Above 4.0 you never could. |
| `DRONE_FLY_Y` | 1.4 m | The middle of the hover height | ...they fly higher. Your eye is at 1.7 m, so at 1.4 you look slightly down on them. |
| `DRONE_STANDOFF` | 1.5 m | Where a drone stops and holds | ...they hang back further. Make it 0 and the drone swallows the camera. |
| `DRONE_TOUCH` | 1.75 m | How near counts as touching you | ...they "touch" from further off. It must stay **bigger** than the standoff, or a holding drone could never touch. See below. |
| `DRONE_RADIUS` | 0.75 m | The drone's size for collision | ...they stop further from walls, and at 1.3 they no longer fit through a doorway. |
| `DRONE_DODGE_TIME` | 3.0 s | The longest a blocked drone slides sideways | ...it gives up later on a wide obstacle. It can slide 1.3 m for every second. |
| `DRONE_HEAD_ON` | -0.97 | How squarely a push must oppose the flight to count as blocked | ...toward 0 (say -0.3), even a glancing touch starts a slide. It can never go below -1. Part 6 explains the number. |
| `DRONE_PROBE` | 0.3 m | How far ahead a sliding drone looks for a clear way | ...it wants more clear room toward you before it stops sliding. |
| `DRONE_MOTOR_OFF` | 0.4375 m | Where the motors are, on X and on Z | ...the rotors are drawn out past the motors, hanging in the air. It must match the model. |
| `DRONE_ROTOR_Y` | 0.1640625 m | How high the rotors sit above the center | ...the rotors float above the motor bells. It too must match the model. |
| `DRONE_ROTOR_RATE` | 1440 °/s | How fast the rotors turn | ...they spin faster, and the bob speeds up with them. |
| `DRONE_SHOOT_RANGE` | 16 m | Shotgun reach. **Weeks 26 and 27.** | Not used this week. |
| `DRONE_SHOOT_DOT` | 0.95 | Shotgun aim cone. **Weeks 26 and 27.** | Not used this week. |

Three of these deserve a closer look.

**`DRONE_MOTOR_OFF` and `DRONE_ROTOR_Y` come from Blender.** They are not choices. They are measurements of the model you built last week. `0.4375` is `MOTOR_OFF` in `build_props.py`. And the rotor height is worked out like this:

```
   side view of one motor (meters above the drone's center)

   0.1875   +-----+
            | hub |   <- the rotor's hub is 0.046875 tall, so its
   0.164    |  +  |      CENTER must be at 0.140625 + 0.046875 / 2
            |     |                      = 0.1640625
   0.140625 +=====+   <- top of the gold bell (Week 24)
            |bell |
            +-----+
            |motor|
```

The rotor model's own center is the middle of its hub. Put that center at 0.1640625 and the hub's bottom rests exactly on the bell's top. If you ever change the model, you must change these two numbers to match. Nothing checks them for you.

**`DRONE_ROTOR_RATE` is 1440 degrees a second.** A full turn is 360 degrees, so that is 4 turns a second. At 60 frames a second the rotor turns 1440 / 60 = 24 degrees between one frame and the next.

> **Look deeper:** real drone rotors turn about a hundred times a second, far too fast to see. Why not use a real speed? Because a game shows you 60 still pictures a second. A two-blade rotor looks the same after every half turn, 180 degrees. If it turned exactly 180 degrees each frame, every picture would be identical and the rotor would look **frozen**. This trap is called the **wagon-wheel effect**. At 24 degrees a frame the eye can follow the turn, and it reads as "spinning".

**`DRONE_TOUCH` is bigger than `DRONE_STANDOFF` on purpose.** A drone stops 1.5 m away. It counts as touching within 1.75 m. So a drone that has reached its standoff is always in touching range. That is the design of the whole enemy: it does not ram you, it parks beside you and (from Week 29) drains your health until you deal with it.

```c
typedef struct Drone {
    Vector3 pos;    // Where the drone hovers, in world space.
    float spin;     // The rotor angle, in degrees, for drawing.
    int alive;      // One while the drone is still flying.
    Vector3 slide;  // The way to slide while going around something.
    float dodge;    // Seconds of sliding left.
} Drone;
```

The struct from the box diagram in Part 1. `pos` is a `Vector3`: x, y and z together. `spin` is a `float` because it grows by a fractional amount every frame. `alive` is an `int` used as a yes or no, 1 or 0. Nothing sets it to 0 this week. The shotgun will. `slide` is an arrow of length 1 along the floor, and `dodge` is the number of seconds of sliding the drone still has in hand. While `dodge` is 0 or less, `slide` is not looked at.

The rest of the header declares the five public functions.

| Function | Its job in one line | Used this week? |
| -------- | ------------------- | --------------- |
| `drones_init` | Put every drone on its start point, alive, rotors at zero. | Yes |
| `drones_update` | Once a frame: chase, collide, spin, for every living drone. | Yes |
| `drones_touch` | Say which living drone, if any, is within touching range. | Explained now, called in Week 29 |
| `drones_shoot` | Destroy the first living drone in the shotgun's cone. | Weeks 26 and 27 |
| `drones_alive` | Count the drones still flying. | Yes, for the HUD |

Two of the declarations have a word you have seen before on pointers: `const`.

```c
int drones_touch(const Drone drones[], int count, Vector3 player);
int drones_alive(const Drone drones[], int count);
```

`const Drone drones[]` is a promise: "this function will only **read** the drones, never change them". The compiler holds the function to it. The other three functions have no `const`, because they do change the drones. You can tell which functions are safe just by reading the header.

### `drone.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: drone.c
 * Desc: The hunter drones: small flying robots that slowly chase the player,
 *       hurt on contact, and burst when the shotgun catches them.
 * Created: 2026-12-30
 */

#include "drone.h"

#include "door.h"
#include "world.h"

#include <raymath.h>

/** Where the drones start, two in each of the four rooms. */
static const Vector3 DRONE_START[] = {
    { -3.0f, DRONE_FLY_Y, -5.0f },   // room A, mirrored about its center line
    { 3.0f, DRONE_FLY_Y, -5.0f },    // room A
    { -3.0f, DRONE_FLY_Y, -12.5f },  // room B
    { 3.0f, DRONE_FLY_Y, -12.5f },   // room B
    { 9.5f, DRONE_FLY_Y, -12.5f },   // room C
    { 15.5f, DRONE_FLY_Y, -12.5f },  // room C
    { 12.5f, DRONE_FLY_Y, -3.0f },   // room D
    { 12.5f, DRONE_FLY_Y, 3.0f },    // room D
};

/**
 * @brief Test whether a short step along a way is free of walls and crates.
 * @param pos Where the drone is.
 * @param way The way it wants to go.
 * @return One if nothing would push it back, else zero.
 */
static int drone_clear(Vector3 pos, Vector3 way)
{
    Vector3 ahead = Vector3Add(pos, Vector3Scale(Vector3Normalize(way), DRONE_PROBE));
    Vector3 held = ahead;
    world_collide(&held, DRONE_RADIUS);
    return Vector3Distance(held, ahead) < 0.001f;
}

/**
 * @brief Pick the way to fly: at the player, or sideways while that way is
 *        still blocked.
 * @param drone The drone; its dodge time runs down.
 * @param target The player position to chase.
 * @param dt The seconds since the last frame.
 * @return A unit direction on the floor, or zero to hover.
 */
static Vector3 drone_heading(Drone *drone, Vector3 target, float dt)
{
    Vector3 to = { target.x - drone->pos.x, 0.0f, target.z - drone->pos.z };
    if (drone->dodge > 0.0f && !drone_clear(drone->pos, to)) {
        drone->dodge -= dt;
        return drone->slide;
    }
    return Vector3Length(to) > DRONE_STANDOFF ? Vector3Normalize(to) : (Vector3){ 0 };
}

/**
 * @brief Fly one drone one step and set its hovering height.
 * @param drone The drone to move.
 * @param target The player position to chase.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void drone_chase(Drone *drone, Vector3 target, float dt)
{
    Vector3 way = drone_heading(drone, target, dt);
    drone->pos.x += way.x * DRONE_SPEED * dt;
    drone->pos.z += way.z * DRONE_SPEED * dt;
    drone->pos.y = DRONE_FLY_Y + 0.0625f * sinf(drone->spin * DEG2RAD * 0.125f);
}

/**
 * @brief If something pushed the drone straight back, start sliding round it,
 *        toward whichever side the player is on.
 * @param drone The drone, already pushed clear.
 * @param step The step it tried to fly.
 * @param wanted Where that step would have taken it.
 * @return Nothing.
 */
static void drone_notice(Drone *drone, Vector3 step, Vector3 wanted)
{
    Vector3 push = Vector3Subtract(drone->pos, wanted);
    float facing = Vector3DotProduct(Vector3Normalize(push), Vector3Normalize(step));
    if (facing > DRONE_HEAD_ON) return;
    Vector3 side = Vector3Normalize((Vector3){ -push.z, 0.0f, push.x });
    drone->slide = Vector3Scale(side, Vector3DotProduct(side, step) < 0.0f ? -1.0f : 1.0f);
    drone->dodge = DRONE_DODGE_TIME;
}

/**
 * @brief Fly one drone, keep it out of walls and shut doors, spin its rotors.
 * @param drone The drone to advance.
 * @param doors The doors.
 * @param door_count How many doors there are.
 * @param target The player position to chase.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void drone_fly(Drone *drone, Door doors[], int door_count, Vector3 target, float dt)
{
    Vector3 was = drone->pos;
    drone_chase(drone, target, dt);
    Vector3 wanted = drone->pos;
    world_collide(&drone->pos, DRONE_RADIUS);
    doors_collide(doors, door_count, &drone->pos, DRONE_RADIUS);
    drone_notice(drone, Vector3Subtract(wanted, was), wanted);
    drone->spin += DRONE_ROTOR_RATE * dt;
}

/**
 * @brief Test whether a drone sits inside the shotgun's aim cone and reach.
 * @param drone The drone to test.
 * @param from Where the shot starts.
 * @param aim The unit aim direction.
 * @return One if the drone is in range and in the cone, else zero.
 */
static int drone_in_cone(const Drone *drone, Vector3 from, Vector3 aim)
{
    Vector3 to = Vector3Subtract(drone->pos, from);
    float dist = Vector3Length(to);
    if (dist > DRONE_SHOOT_RANGE || dist < 0.001f) return 0;
    return Vector3DotProduct(Vector3Scale(to, 1.0f / dist), aim) > DRONE_SHOOT_DOT;
}

void drones_init(Drone drones[], int *count)
{
    *count = (int)(sizeof(DRONE_START) / sizeof(DRONE_START[0]));
    for (int i = 0; i < *count; i++) {
        drones[i].pos = DRONE_START[i];
        drones[i].spin = 0.0f;
        drones[i].alive = 1;
        drones[i].dodge = 0.0f;
    }
}

void drones_update(Drone drones[], int count, Door doors[], int door_count, Vector3 target,
                   float dt)
{
    for (int i = 0; i < count; i++) {
        if (drones[i].alive) drone_fly(&drones[i], doors, door_count, target, dt);
    }
}

int drones_touch(const Drone drones[], int count, Vector3 player)
{
    for (int i = 0; i < count; i++) {
        if (drones[i].alive && Vector3Distance(drones[i].pos, player) < DRONE_TOUCH) return i;
    }
    return -1;
}

int drones_shoot(Drone drones[], int count, Vector3 from, Vector3 aim)
{
    for (int i = 0; i < count; i++) {
        if (!drones[i].alive || !drone_in_cone(&drones[i], from, aim)) continue;
        drones[i].alive = 0;
        return i;
    }
    return -1;
}

int drones_alive(const Drone drones[], int count)
{
    int n = 0;
    for (int i = 0; i < count; i++)
        n += drones[i].alive;
    return n;
}
```

### Breaking Down `drone.c`

```c
#include "drone.h"

#include "door.h"
#include "world.h"

#include <raymath.h>
```

The file's own header first. Then `door.h` for `doors_collide`, and `world.h` for `world_collide`. (`drone.h` already included `door.h`; the header guard makes the second include harmless, and naming it here says plainly that this file uses doors.) Last, `raymath.h` gives `Vector3Distance`, `Vector3Normalize` and the other vector functions. It also brings in the C math header, which is where `sqrtf` and `sinf` come from. `DEG2RAD` comes from raylib.

```c
static const Vector3 DRONE_START[] = {
    { -3.0f, DRONE_FLY_Y, -5.0f },   // room A, mirrored about its center line
    { 3.0f, DRONE_FLY_Y, -5.0f },    // room A
```

A table of start points, private to this file (`static`) and never changed (`const`). Each row is one `Vector3`: x, then y, then z. Every row uses `DRONE_FLY_Y` for its height, so every drone starts at 1.4 m.

The first two rows are room A's pair. They differ only in the sign of x: -3 and +3. Room A's center is x = 0, so the two drones are **mirror images** of each other across the room's center line. Both are at z = -5, near the far wall. You start at (0, 0), so they begin 5.83 m away, one to your front left and one to your front right.

```c
    { -3.0f, DRONE_FLY_Y, -12.5f },  // room B
    { 3.0f, DRONE_FLY_Y, -12.5f },   // room B
    { 9.5f, DRONE_FLY_Y, -12.5f },   // room C
    { 15.5f, DRONE_FLY_Y, -12.5f },  // room C
    { 12.5f, DRONE_FLY_Y, -3.0f },   // room D
    { 12.5f, DRONE_FLY_Y, 3.0f },    // room D
};
```

The other three rooms, two drones each. Every pair sits 3 m either side of its room's center:

| Room | Center (x, z) | Drone | Start (x, z) | Mirrored across |
| ---- | ------------- | ----- | ------------ | --------------- |
| A | (0, 0) | 0 and 1 | (-3, -5) and (3, -5) | the line x = 0 |
| B | (0, -12.5) | 2 and 3 | (-3, -12.5) and (3, -12.5) | the line x = 0 |
| C | (12.5, -12.5) | 4 and 5 | (9.5, -12.5) and (15.5, -12.5) | the line x = 12.5 |
| D | (12.5, 0) | 6 and 7 | (12.5, -3) and (12.5, 3) | the line z = 0 |

```
              x = 0             x = 6.25            x = 12.5

          +-----------------+----+-----------------+
          |                 |    |                 |
 z=-12.5  |  2    [B]    3  |    |  4    [C]    5  |
          |                 |    |                 |
          +-----------------+----+-----------------+   z = -6.25
          |  0           1  |    |        6        |
 z=0      |       you       |    |       [D]       |
          |       [A]       |    |        7        |
          +-----------------+----+-----------------+
```

In rooms B, C and D the pair stands either side of the thing in the middle of the room: a pedestal with a piece on it, or the exit pillar. They look like guards. Mirrored pairs also make the rooms look designed, not scattered.

```c
static int drone_clear(Vector3 pos, Vector3 way)
{
    Vector3 ahead = Vector3Add(pos, Vector3Scale(Vector3Normalize(way), DRONE_PROBE));
```

`drone_clear` answers a small question: "if I went a little way in this direction, would anything push me back?" `way` is made 1 m long with `Vector3Normalize`, then shortened to 0.3 m with `Vector3Scale`. Added to `pos`, that gives the point `ahead`, a short step from where the drone is.

```c
    Vector3 held = ahead;
    world_collide(&held, DRONE_RADIUS);
    return Vector3Distance(held, ahead) < 0.001f;
}
```

Try it on a copy. `held` starts as the same point, and `world_collide` pushes it out of anything it is inside. If the copy did not move (less than a millimeter), the way is clear and the answer is 1. The drone itself has not moved at all. Only walls, crates and pedestals are asked. Doors are not.

```c
static Vector3 drone_heading(Drone *drone, Vector3 target, float dt)
{
    Vector3 to = { target.x - drone->pos.x, 0.0f, target.z - drone->pos.z };
```

`drone_heading` answers one question for one drone: "which way do you want to fly this frame?" It takes a pointer, `Drone *drone`, because it may change the real drone's `dodge`. `target` is the player's position. The first line is Step 1 of Part 2: target minus self, on X and on Z. The middle value, the Y part of the arrow, is set to `0.0f`. The arrow is kept flat, so a drone never tries to climb to your eye height.

```c
    if (drone->dodge > 0.0f && !drone_clear(drone->pos, to)) {
        drone->dodge -= dt;
        return drone->slide;
    }
```

Two things must both be true. The drone has sliding time left, **and** the way toward you is still blocked. Then take this frame's seconds off `dodge` and answer with `slide`. As soon as the way is clear, the `if` is false and the drone turns toward you again. Any time it has left stays in `dodge`, and is used if the way closes again. You will meet the line that sets `dodge` in `drone_notice`.

```c
    return Vector3Length(to) > DRONE_STANDOFF ? Vector3Normalize(to) : (Vector3){ 0 };
}
```

Otherwise, the standoff rule of Part 3, written with the conditional operator from Week 20. `Vector3Length(to)` is the distance along the floor. More than 1.5 m: the unit arrow toward you. Not more: all zeros, which means hover. `(Vector3){ 0 }` sets the first field to 0, and C fills the rest with 0 too.

```c
static void drone_chase(Drone *drone, Vector3 target, float dt)
{
    Vector3 way = drone_heading(drone, target, dt);
    drone->pos.x += way.x * DRONE_SPEED * dt;
    drone->pos.z += way.z * DRONE_SPEED * dt;
```

`drone_chase` moves **one** drone for one frame. First it asks which way. Then Step 3: `way.x` is the X part of a unit arrow; times `DRONE_SPEED` makes it meters each second; times `dt` makes it meters this frame. `+=` adds that to the drone's position. When `way` is all zeros, these two lines add nothing, and the drone stays where it is.

```c
    drone->pos.y = DRONE_FLY_Y + 0.0625f * sinf(drone->spin * DEG2RAD * 0.125f);
}
```

The bob from Part 4. It runs whatever `way` was, so a drone holding at its standoff still bobs. Notice too that it uses `=`, not `+=`. The height is set fresh from `spin` every frame. It never drifts, however long the game runs.

```c
static void drone_notice(Drone *drone, Vector3 step, Vector3 wanted)
{
    Vector3 push = Vector3Subtract(drone->pos, wanted);
```

`drone_notice` runs **after** the collisions. `wanted` is where the drone tried to get to. `drone->pos` is where it was allowed to be. The difference, `push`, is the shove the walls and doors gave it. If nothing was in the way, the two are the same and `push` is all zeros. `step` is the step the drone tried to take.

```c
    float facing = Vector3DotProduct(Vector3Normalize(push), Vector3Normalize(step));
    if (facing > DRONE_HEAD_ON) return;
```

The **dot product** of two arrows is one number: `a.x * b.x + a.y * b.y + a.z * b.z`. When both arrows have length 1, it says how far they agree: +1 for the same direction, 0 for a right angle, -1 for exactly opposite. Both arrows are normalized here, so `facing` is -1 when the shove is straight back against the flight. `DRONE_HEAD_ON` is -0.97. Anything above that is not a head-on block, and the function returns at once. That includes the usual case of no shove at all: `Vector3Normalize` leaves an all-zero arrow as it is, so `facing` is 0.

```c
    Vector3 side = Vector3Normalize((Vector3){ -push.z, 0.0f, push.x });
```

The drone is blocked. Which way is sideways? Take the flat arrow `push`, (x, z), and make (-z, x). That is the same arrow turned a quarter turn, so it runs **along** the face that did the shoving. It is normalized to length 1.

```c
    drone->slide = Vector3Scale(side, Vector3DotProduct(side, step) < 0.0f ? -1.0f : 1.0f);
    drone->dodge = DRONE_DODGE_TIME;
}
```

There are two ways along a face: `side` and its opposite. The drone picks the one that leans toward where it was trying to go, which is toward you. The dot product of `side` and `step` is negative when `side` leans away, and then `Vector3Scale` by -1 turns it round. Last, `dodge` is set to 3 seconds. From the next frame `drone_heading` will answer `slide`, for as long as the way toward you stays blocked and those seconds last.

```c
static void drone_fly(Drone *drone, Door doors[], int door_count, Vector3 target, float dt)
{
    Vector3 was = drone->pos;
    drone_chase(drone, target, dt);
    Vector3 wanted = drone->pos;
```

`drone_fly` is one drone's whole frame, the diagram from Part 1. Remember where it started (`was`), move it, and remember where that move took it (`wanted`).

```c
    world_collide(&drone->pos, DRONE_RADIUS);
    doors_collide(doors, door_count, &drone->pos, DRONE_RADIUS);
```

Here is the answer to an important question: **do the drones fly through walls?** No. These two lines are the very same calls that `game_move` makes for the player. `world_collide` pushes the drone out of every wall, crate, pedestal and the exit pillar. `doors_collide` pushes it out of every door that is less than half open. The only difference is the radius: 0.75 m for a drone, where the player's is 0.35 m. The order matters, as it did for the player: move first, then correct.

```c
    drone_notice(drone, Vector3Subtract(wanted, was), wanted);
    drone->spin += DRONE_ROTOR_RATE * dt;
}
```

Now compare. `wanted - was` is the step the drone tried. `drone_notice` sees whether it was shoved straight back. Then the rotors turn: 1440 degrees a second times the seconds in this frame. At 60 frames a second that is 24 degrees. `spin` only ever grows. It is not wrapped back to 0 after a full turn, and it does not need to be: both the drawing code and `sinf` are happy with an angle of thousands of degrees.

```c
static int drone_in_cone(const Drone *drone, Vector3 from, Vector3 aim)
{
    Vector3 to = Vector3Subtract(drone->pos, from);
    float dist = Vector3Length(to);
    if (dist > DRONE_SHOOT_RANGE || dist < 0.001f) return 0;
    return Vector3DotProduct(Vector3Scale(to, 1.0f / dist), aim) > DRONE_SHOOT_DOT;
}
```

**This function belongs to Weeks 26 and 27.** Nothing calls it this week. In brief, so it is not a mystery: it asks "is this drone in front of the gun?" The first two lines are the same subtract-and-measure you just learned, this time from the gun to the drone, and in full 3D. The third line says no if the drone is beyond 16 m. The last line normalizes the arrow and compares it with the direction you are aiming, using a tool called the dot product. You will learn it with the shotgun.

```c
void drones_init(Drone drones[], int *count)
{
    *count = (int)(sizeof(DRONE_START) / sizeof(DRONE_START[0]));
```

The same trick as `doors_init`. The size of the whole table in bytes, divided by the size of one row, is the number of rows: 8. The function writes that through the pointer `count`.

```c
    for (int i = 0; i < *count; i++) {
        drones[i].pos = DRONE_START[i];
        drones[i].spin = 0.0f;
        drones[i].alive = 1;
        drones[i].dodge = 0.0f;
    }
}
```

For each row, fill one `Drone`. The table holds only positions, so the loop sets three other fields itself: rotors at angle 0, alive, and no sliding time left. `slide` is not set, and does not need to be: it is read only while `dodge` is above 0, and the only line that raises `dodge` writes `slide` first. This loop is also what brings every drone back to life when the game is reset.

```c
void drones_update(Drone drones[], int count, Door doors[], int door_count, Vector3 target,
                   float dt)
{
    for (int i = 0; i < count; i++) {
        if (drones[i].alive) drone_fly(&drones[i], doors, door_count, target, dt);
    }
}
```

The once-a-frame update. The loop visits every drone and flies each living one. `&drones[i]` is the address of drone `i`. A dead drone is passed over: it does not move, collide or spin.

```c
int drones_touch(const Drone drones[], int count, Vector3 player)
{
    for (int i = 0; i < count; i++) {
        if (drones[i].alive && Vector3Distance(drones[i].pos, player) < DRONE_TOUCH) return i;
    }
    return -1;
}
```

"Is any drone touching the player?" The loop checks each drone. `&&` means "and": the drone must be alive **and** its distance from the player must be less than 1.75 m. The first drone that passes ends the function, which returns that drone's index. If the loop finishes with no drone passing, the function returns -1, the same "none found" value that `door_nearest` used.

`Vector3Distance` measures in full 3D, from the player's eye at 1.7 m to the drone's center at about 1.4 m. A drone holding at its standoff is 1.493 m away along the floor and about 0.3 m lower, so the sloping distance is sqrt(1.493² + 0.3²) = 1.52 m. That is less than 1.75. A holding drone touches.

**This week's game does not call `drones_touch`.** In the finished game it is called from exactly one place, a function named `game_hurt`, which takes health away. Health does not exist until Week 29. You will call `drones_touch` by hand in LLDB in Week 25a, and you can put it on the HUD yourself in this week's exercises.

```c
int drones_shoot(Drone drones[], int count, Vector3 from, Vector3 aim)
{
    for (int i = 0; i < count; i++) {
        if (!drones[i].alive || !drone_in_cone(&drones[i], from, aim)) continue;
        drones[i].alive = 0;
        return i;
    }
    return -1;
}
```

**Also Weeks 26 and 27**, and not called this week. It has the same shape as `drones_touch`: walk the drones, act on the first that passes a test, or return -1. The **`continue`** statement means "skip the rest of this turn of the loop and go on to the next `i`", and `!` means "not". So a drone that is dead, or not in the cone, is passed over. The one line to notice now is `drones[i].alive = 0;`. It is the only line in the whole game that kills a drone. Until the shotgun can reach it, all eight drones live for ever.

```c
int drones_alive(const Drone drones[], int count)
{
    int n = 0;
    for (int i = 0; i < count; i++)
        n += drones[i].alive;
    return n;
}
```

Count the living. `alive` is always 1 or 0, so there is no need for an `if`: just add `alive` itself to the total. A living drone adds 1. A dead one adds 0. This week the answer is always 8.

---

## Part 6: Getting Round Things

### Sliding along a wall

A drone aims straight at you, even if a wall is in the way. What helps it first is that `box_push` pushes it back out through the **nearest face** only. Its movement along the wall is left alone. So a drone aimed at a slant **slides along** the wall.

```
   top view: a drone sliding along a wall toward a doorway

                  you
                   P
                  .                        the drone aims at you (dotted),
   ==============.====+      +========     is pushed back out of the wall
                .     | door |             each frame, and keeps only the
        D -> -> -> -> +      +             sideways part of its step
        slides this way
```

### Stopped head on

A drone aimed **squarely** at a face has no sideways part. It moves in, is pushed back, and ends the frame where it began. The same would happen for ever. This is what `drone_notice` catches, with `facing` near -1. From then on the drone flies sideways, and each frame `drone_clear` looks 0.3 m ahead toward you. When nothing is there, it turns back to you:

```
   top view: a drone that meets a pedestal head on

        1. blocked              2. slides until             3. flies at you again
                                   the way is clear

             P                        P                             P
                                                                   ^
          +-----+                  +-----+                  +-----+ /
          |     |                  |     |                  |     |/
          +-----+                  +-----+                  +-----+
             D                        D -> -> -> D'                D'
             ^ pushed back
```

So the slide is as long as the obstacle needs, up to `DRONE_DODGE_TIME`: 3 seconds, or 3.9 m.

How square is "squarely"? `facing` below -0.97 means the flight points within about 14 degrees of straight into the face. At a flatter angle than that, ordinary sliding already works.

### What it looks like over twenty seconds

The test copy that printed distances ran for 20 seconds with the player standing still at the start, and it opened the door between rooms A and B after 6 seconds. Here is where every drone was at the end. These are real positions from that run.

| Drone | Room it started in | At (x, z) after 20 s | Distance | What it did |
| ----- | ------------------ | -------------------- | -------- | ----------- |
| 0 | A | (-0.862, -1.219) | 1.493 m | Reached its standoff after 3.5 s and held. |
| 1 | A | (0.862, -1.219) | 1.493 m | The mirror image of drone 0. |
| 2 | B | (0.871, -1.210) | 1.491 m | Came through the door and reached you after about 13.5 s. |
| 3 | B | (-0.871, -1.210) | 1.491 m | The mirror image of drone 2. |
| 4 | C | (8.805, -9.481) | 12.939 m | Still working to and fro beside a stack of crates. |
| 5 | C | (7.250, -10.759) | 12.974 m | The same, against a wall of room C. |
| 6 | D | (7.250, -0.027) | 7.250 m | Pressed against the shut door between A and D. |
| 7 | D | (7.250, 0.027) | 7.250 m | The mirror image of drone 6. |

- **7.250** is a wall face at x = 6.5 plus the drone's radius, 0.75. Drones 6 and 7 are against the shut door set in that wall.
- Drones 2 and 3 waited on their side of the shut door. When it opened, the wall beside the doorway still blocked them, so they slid until the way toward you was clear. Both were through about a second after the door began to open. They crossed on the way: drone 2 started on your left and ended on your right.
- Drones 6 and 7 do not slide away from their door. `drone_clear` asks only about walls and crates, so a shut door looks clear to it, and they stay pressed against it.

### What they still do not do

| They do not... | Because... | What you see |
| -------------- | ---------- | ------------ |
| ...plan a route | A blocked drone only knows "go sideways until the way just ahead is clear, three seconds at most" | Some go to and fro in one place, like drones 4 and 5 |
| ...need to see you | Nothing tests whether a wall is between you | All eight set off the moment the game starts, from every room |
| ...open doors | Only your E key calls `door_toggle_near` | Drones wait behind a shut door until **you** open it |
| ...avoid each other | No drone is ever compared with another drone | Two drones can end up very close together |
| ...turn to face you | The body is always drawn at angle 0 | Every drone keeps the same heading for the whole game |
| ...fly over things | Collision boxes are flat rectangles with no height | A drone hovering at 1.4 m is stopped by a crate, however low the crate is |
| ...hurt you (yet) | `drones_touch` is not called until Week 29 | You can stand among them unharmed |

Finding a route round obstacles is called **pathfinding**, and these drones have none. Tuck yourself into a corner behind a stack of crates and a drone may stay on the far side of it. A simple enemy that you fully understand is better than a clever one you do not. Several of this week's exercises make the drones a little smarter.

---

## Part 7: Wiring the Drones into the Game

### Where do the drones go in a frame?

```
   +------------------------- one frame --------------------------+
   |  UPDATE                                                      |
   |    game_move        walk, collide, slide the doors, footsteps|
   |    game_use         E: a door, or the exit                   |
   |    game_pickups     collect a piece                          |
   |    game_combat      fly the drones                      NEW  |
   |  DRAW                                                        |
   |    world_draw       the level                                |
   |    game_draw_doors, game_draw_items, game_draw_exit          |
   |    game_draw_combat the drones and their rotors         NEW  |
   |    game_hud         "Pieces: 0 / 3   Drones: 8"         NEW  |
   +--------------------------------------------------------------+
```

The drones are updated **after** the player has moved. So each drone aims at where you are now, not where you were a frame ago.

The files `box`, `world`, `player`, `door`, `item` and `sfx` are in this week's folder exactly as you left them in Week 23. They are not printed again. `drone.h` and `drone.c` are new and you have just read them. The three files below tie everything together.

### What is new in `game.h` and `game.c`

Everything from Week 23 is still there. This week **adds**, and changes one call in `game_frame`. Here is every addition, so you can find it in the full listings that follow.

| File | Where | What was added |
| ---- | ----- | -------------- |
| `game.h` | The includes | `#include "drone.h"` |
| `game.h` | `struct Game` | `drones`, `drone_count`, and the two models `drone` and `rotor` |
| `game.c` | The values at the top | `#define FRAME_MAX 0.05f` |
| `game.c` | New function `game_dt`, and one changed line in `game_frame` | The capped frame step |
| `game.c` | `game_make_models` | Two lines that load `drone.glb` and `rotor.glb` |
| `game.c` | `game_reset` | One line: `drones_init` |
| `game.c` | New function `game_combat` | Calls `drones_update` |
| `game.c` | `game_update` | One line: `game_combat(game, dt);` |
| `game.c` | New functions `game_draw_rotor`, `game_draw_drone`, `game_draw_drones`, `game_draw_combat` | Draw the drones |
| `game.c` | `game_draw_world` | One line: `game_draw_combat(game);` |
| `game.c` | `game_hud_play` | One new line and one changed line, for `Drones: 8` |
| `game.c` | `game_drop_models` | Two lines that unload the two models |

### Why is `drones_touch` not called?

The rule of this book is that every week's `game.c` is a piece of the finished game's `game.c`, with nothing in it that the finished game does not have. In the finished game, `drones_touch` is called in one place only: `game_hurt`, which drains health. There is no health until Week 29. A "DRONE CLOSE" warning on the HUD would be easy to write, but the finished game has no such warning, so it would have to be torn out again later. So this week's `game.c` leaves the call out. You will add the warning yourself as an exercise, in your own copy.

### A cap on the frame step

Everything that moves is moved by speed times `dt`, the seconds since the last frame. Usually `dt` is about 1/60. Sometimes it is not. The second frame of a game counts all the time the first one took, loading included, and a computer that stalls for a moment does the same later on.

A large `dt` is a large step. A drone given 3 seconds at once would jump 3.9 m: clean over a wall half a meter thick, before `world_collide` ever saw it inside. The cure is a **cap**, a largest allowed value:

```c
static float game_dt(void)
{
    float dt = GetFrameTime();
    return dt > FRAME_MAX ? FRAME_MAX : dt;
}
```

`FRAME_MAX` is 0.05 s. A longer frame counts as 0.05 s: the game runs a little slow for that one frame, and nothing tunnels. A drone's largest step is now 1.3 × 0.05 = 0.065 m and your own is 4.0 × 0.05 = 0.2 m.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 25: the player, the doors, the
 *       inventory, the exit, the sounds and the hunter drones, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "door.h"
#include "drone.h"
#include "item.h"
#include "player.h"
#include "sfx.h"

/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;            // Where the player is and the way they face.
    Door doors[DOOR_MAX];     // The sliding doors in the doorways.
    int door_count;           // How many doors are in use.
    Item items[ITEM_MAX];     // The inventory pieces to gather.
    int item_count;           // How many pieces are in use.
    Drone drones[DRONE_MAX];  // The hunter drones chasing the player.
    int drone_count;          // How many drones are in use.
    Model door_model;         // The textured sliding blast-door leaf.
    Model item_model;         // The textured inventory gear.
    Model exit_model;         // The textured exit pillar, tinted by state.
    Model drone;              // The textured hunter-drone body.
    Model rotor;              // The textured rotor, drawn on each motor.
    Sfx sfx;                  // The sound effects.
    int won;                  // One once the exit has been reached.
    float step_walked;        // Distance walked since the last footstep sound.
} Game;

/**
 * @brief Open the window, load the level, the sounds and the props, and reset.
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
| File header, `#ifndef GAME_H`, `#define GAME_H`, `#endif` | The usual header and guard. |
| `#include <raylib.h>` | For the `Model` type. |
| `#include "door.h"`, `"item.h"`, `"player.h"`, `"sfx.h"` | The types from earlier weeks that the struct holds. |
| `#include "drone.h"` | **New.** Brings in the `Drone` type and `DRONE_MAX`. |
| `Player player;` | The player: a position, a yaw and a pitch. |
| `Door doors[DOOR_MAX];` and `int door_count;` | The four sliding doors, from Week 20. |
| `Item items[ITEM_MAX];` and `int item_count;` | The three pieces to collect, from Week 21. |
| `Drone drones[DRONE_MAX];` | **New.** Room for eight drones. This is the game's own array that `drones_init` fills. |
| `int drone_count;` | **New.** How many of the eight are in use: all eight. |
| `Model door_model;`, `Model item_model;`, `Model exit_model;` | The door, gear and exit pillar models. |
| `Model drone;` | **New.** The drone body, loaded once and drawn eight times. |
| `Model rotor;` | **New.** One rotor, loaded once and drawn thirty-two times: four for each of eight drones. |
| `Sfx sfx;` | The sound effects, from Week 23. |
| `int won;` | 1 once you have reached the exit with every piece, from Week 22. |
| `float step_walked;` | The distance walked since the last footstep sound, from Week 23. |
| `game_start`, `game_run`, `game_stop` | The three public functions. `main` calls only these. |

> **Look deeper:** eight drones, each with a body and four rotors, is 40 models drawn every frame. But only **two** models are held in memory. That is the lesson of the door, on a bigger scale: load a shape once, and draw it as many times as you like, each with its own place and angle.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 25: the player, the doors, the
 *       inventory, the exit, the sounds and the hunter drones, run as one loop.
 * Created: 2026-12-30
 */

#include "game.h"

#include "world.h"

#include <raymath.h>

/** Where the exit pillar stands, in the middle of room C. */
static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };

/** The longest step one frame may take, in seconds. */
#define FRAME_MAX 0.05f

/** How near the player must be to use the exit, in meters. */
#define EXIT_RANGE 2.6f

/** How far the player walks between footstep sounds, in meters. */
#define STEP_STRIDE 1.8f

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 25: Drones");
    SetTargetFPS(60);
    DisableCursor();
}

/**
 * @brief Add mipmaps and anisotropic filtering to one texture, if it is real.
 * @param t The texture to sharpen.
 * @return Nothing.
 */
static void game_crisp_tex(Texture2D *t)
{
    if (t->id == 0) return;
    GenTextureMipmaps(t);
    SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);
}

/**
 * @brief Give every texture of a model mipmaps and anisotropic filtering.
 * @param model The model whose material textures to sharpen at a distance.
 * @return Nothing.
 */
static void game_crisp(Model model)
{
    for (int i = 0; i < model.materialCount; i++) {
        for (int m = 0; m < 12; m++)
            game_crisp_tex(&model.materials[i].maps[m].texture);
    }
}

/**
 * @brief Load a prop model and give every material the textured PBR shader.
 * @param path The glTF file to load, such as "assets/door.glb".
 * @return The loaded, textured model.
 */
static Model game_prop_model(const char *path)
{
    Model model = LoadModel(path);
    game_crisp(model);
    for (int i = 0; i < model.materialCount; i++)
        model.materials[i].shader = world_textured_shader();
    world_mute_metal(model);
    return model;
}

/**
 * @brief Load the door, gear, exit, drone and rotor models, each fully textured.
 * @param game The game that owns the models.
 * @return Nothing.
 */
static void game_make_models(Game *game)
{
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
    game->exit_model = game_prop_model("assets/exit.glb");
    game->drone = game_prop_model("assets/drone.glb");
    game->rotor = game_prop_model("assets/rotor.glb");
}

/**
 * @brief Reset the win flag and the footstep counter for a fresh game.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset_state(Game *game)
{
    game->won = 0;
    game->step_walked = 0.0f;
}

/**
 * @brief Put the player, doors, inventory and drones back to the start.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    drones_init(game->drones, &game->drone_count);
    game_reset_state(game);
}

/**
 * @brief Count distance walked and play a footstep each full stride.
 * @param game The game whose step sound to play.
 * @param moved How far the player moved this frame, in meters.
 * @return Nothing.
 */
static void game_footsteps(Game *game, float moved)
{
    game->step_walked += moved;
    if (game->step_walked < STEP_STRIDE) return;
    game->step_walked = 0.0f;
    PlaySound(game->sfx.step);
}

/**
 * @brief Turn and walk the player, then hold them out of walls and doors.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_move(Game *game, float dt)
{
    Vector3 was = game->player.position;
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    world_collide(&game->player.position, PLAYER_RADIUS);
    doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);
    doors_update(game->doors, game->door_count, dt);
    game_footsteps(game, Vector3Distance(was, game->player.position));
}

/**
 * @brief Try the exit: win if the inventory is full, else buzz that it is shut.
 * @param game The game to test.
 * @return Nothing.
 */
static void game_try_exit(Game *game)
{
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
    if (items_taken(game->items, game->item_count) < game->item_count) {
        PlaySound(game->sfx.locked);
        return;
    }
    game->won = 1;
    PlaySound(game->sfx.win);
}

/**
 * @brief On the E key, toggle a nearby door, or else try the exit.
 * @param game The game to act on.
 * @return Nothing.
 */
static void game_use(Game *game)
{
    if (!IsKeyPressed(KEY_E)) return;
    if (door_toggle_near(game->doors, game->door_count, game->player.position)) {
        PlaySound(game->sfx.door);
        return;
    }
    game_try_exit(game);
}

/**
 * @brief Collect a piece the player is standing on, with a sound.
 * @param game The game to act on.
 * @return Nothing.
 */
static void game_pickups(Game *game)
{
    if (items_collect(game->items, game->item_count, game->player.position)) {
        PlaySound(game->sfx.pickup);
    }
}

/**
 * @brief Fly the drones a step toward the player.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_combat(Game *game, float dt)
{
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
}

/**
 * @brief Advance the game one frame while it is still being played.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_update(Game *game, float dt)
{
    if (game->won) return;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
}

/**
 * @brief Draw one door as a sliding slab, turned to lie in its wall.
 * @param game The game that owns the door model.
 * @param door The door to draw.
 * @return Nothing.
 */
static void game_draw_door(Game *game, Door door)
{
    float angle = door.along_x ? 0.0f : 90.0f;
    DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle,
                (Vector3){ 1, 1, 1 }, WHITE);
}

/**
 * @brief Draw every door.
 * @param game The game holding the doors.
 * @return Nothing.
 */
static void game_draw_doors(Game *game)
{
    for (int i = 0; i < game->door_count; i++) {
        game_draw_door(game, game->doors[i]);
    }
}

/**
 * @brief Draw one uncollected piece as the slowly spinning brass gear.
 * @param game The game that owns the gear model.
 * @param item The piece to draw.
 * @return Nothing.
 */
static void game_draw_item(Game *game, Item item)
{
    DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 },
                (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);
}

/**
 * @brief Draw every piece that has not yet been collected.
 * @param game The game holding the pieces.
 * @return Nothing.
 */
static void game_draw_items(Game *game)
{
    for (int i = 0; i < game->item_count; i++) {
        if (!game->items[i].taken) game_draw_item(game, game->items[i]);
    }
}

/**
 * @brief Draw the exit pillar: green once the inventory is full, else red.
 * @param game The game to read the inventory from.
 * @return Nothing.
 */
static void game_draw_exit(Game *game)
{
    int open = items_taken(game->items, game->item_count) >= game->item_count;
    Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };
    DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f,
                (Vector3){ 1, 1, 1 }, color);
}

/**
 * @brief Draw one spinning rotor on one of a drone's four motors.
 * @param game The game that owns the rotor model.
 * @param drone The drone the rotor belongs to.
 * @param sx Which side along X the motor sits, +1 or -1.
 * @param sz Which side along Z the motor sits, +1 or -1.
 * @return Nothing.
 */
static void game_draw_rotor(Game *game, Drone drone, float sx, float sz)
{
    Vector3 at = { drone.pos.x + sx * DRONE_MOTOR_OFF, drone.pos.y + DRONE_ROTOR_Y,
                   drone.pos.z + sz * DRONE_MOTOR_OFF };
    DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, drone.spin * sx * sz,
                (Vector3){ 1, 1, 1 }, WHITE);
}

/**
 * @brief Draw one drone: its quadcopter body and a rotor on each motor.
 * @param game The game that owns the drone and rotor models.
 * @param drone The drone to draw.
 * @return Nothing.
 */
static void game_draw_drone(Game *game, Drone drone)
{
    DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);
    for (int i = 0; i < 4; i++)
        game_draw_rotor(game, drone, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);
}

/**
 * @brief Draw every living drone.
 * @param game The game holding the drones.
 * @return Nothing.
 */
static void game_draw_drones(Game *game)
{
    for (int i = 0; i < game->drone_count; i++) {
        if (game->drones[i].alive) game_draw_drone(game, game->drones[i]);
    }
}

/**
 * @brief Draw the drones in the 3D world.
 * @param game The game to draw the action of.
 * @return Nothing.
 */
static void game_draw_combat(Game *game)
{
    game_draw_drones(game);
}

/**
 * @brief Draw the whole 3D scene: level, doors, pieces, exit and the action.
 * @param game The game to draw.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    game_draw_items(game);
    game_draw_exit(game);
    game_draw_combat(game);
    EndMode3D();
}

/**
 * @brief Draw the big win message across the middle of the screen.
 * @return Nothing.
 */
static void game_hud_win(void)
{
    const char *text = "YOU WIN";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80,
             (Color){ 46, 255, 138, 255 });
}

/**
 * @brief Draw the inventory count, the drone count and the controls hint.
 * @param game The game to read the inventory and the drones from.
 * @return Nothing.
 */
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    int left = drones_alive(game->drones, game->drone_count);
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);
}

/**
 * @brief Draw whichever of the win message or the playing HUD the state calls for.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud_end(Game *game)
{
    if (game->won) game_hud_win();
    if (!game->won) game_hud_play(game);
}

/**
 * @brief Draw the screen overlay for the state the game is in.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    game_hud_end(game);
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
    game_draw_world(game, camera);
    game_hud(game);
    EndDrawing();
}

/**
 * @brief Give the seconds since the last frame, held to FRAME_MAX at most.
 *        The second frame would otherwise count the whole loading time.
 * @return The step to advance the game by.
 */
static float game_dt(void)
{
    float dt = GetFrameTime();
    return dt > FRAME_MAX ? FRAME_MAX : dt;
}

/**
 * @brief Run one frame: advance the game, then draw it.
 * @param game The game to run.
 * @return Nothing.
 */
static void game_frame(Game *game)
{
    game_update(game, game_dt());
    game_draw(game);
}

void game_start(Game *game)
{
    game_open_window();
    world_load();
    sfx_load(&game->sfx);
    game_make_models(game);
    game_reset(game);
}

void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}

/**
 * @brief Unload every prop model the game loaded.
 * @param game The game that owns the models.
 * @return Nothing.
 */
static void game_drop_models(Game *game)
{
    UnloadModel(game->door_model);
    UnloadModel(game->item_model);
    UnloadModel(game->exit_model);
    UnloadModel(game->drone);
    UnloadModel(game->rotor);
}

void game_stop(Game *game)
{
    game_drop_models(game);
    sfx_unload(&game->sfx);
    world_unload();
    CloseWindow();
}
```

### Breaking Down `game.c`

Each function is named in bold, in the order it appears in the file. Functions that have not changed since Week 23 get a short reminder. The new ones are walked line by line.

**The includes and the values at the top**

`game.h` first, then `world.h` for the level functions, then `raymath.h` for `Vector3Distance`. `EXIT_SPOT` is where the exit pillar stands. `FRAME_MAX` is **new**: the longest step one frame may take. `EXIT_RANGE` is how near you must be to use it. `STEP_STRIDE` is how far you walk between footstep sounds. Those three are not new.

**`game_open_window`**

Unchanged, except for the window's title. `SetConfigFlags(FLAG_MSAA_4X_HINT)` asks for smooth edges. `InitWindow` opens a window 1600 by 900. `SetTargetFPS(60)` asks for 60 frames a second. `DisableCursor` hides the pointer and keeps it in the window so the mouse can aim.

**`game_crisp_tex` and `game_crisp`**

Unchanged. `game_crisp_tex` leaves at once if a texture slot is empty (`id == 0`); otherwise it makes mipmaps and chooses the sharpest filtering. `game_crisp` hands it every one of the 12 texture slots of every material of a model.

**`game_prop_model`**

```c
static Model game_prop_model(const char *path)
{
    Model model = LoadModel(path);
    game_crisp(model);
    for (int i = 0; i < model.materialCount; i++)
        model.materials[i].shader = world_textured_shader();
    world_mute_metal(model);
    return model;
}
```

Unchanged from last week, and worth a second look, because this week it earns its keep. It loads **any** prop: `LoadModel` reads the `.glb` file, `game_crisp` sharpens its textures, the loop gives every material the shader that lights the level, and `world_mute_metal` (from Week 18) gives every non-metal material a black metalness picture, so that it does not shine like metal. You wrote it for the door. Now two more models go through it without one new line. A function that takes the file name as a parameter can be used for every file.

**`game_make_models`**

```c
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
    game->exit_model = game_prop_model("assets/exit.glb");
    game->drone = game_prop_model("assets/drone.glb");
    game->rotor = game_prop_model("assets/rotor.glb");
```

The first three lines are from earlier weeks. The last two are **new**. `game->drone` gets the body you built in Week 24. `game->rotor` gets the single rotor. Both paths are relative, so they are looked up in `engine/assets`, where `main.c` has made the program stand. Leave out the rotor line and the game still runs, but `game->rotor` holds whatever happened to be in memory, and drawing it may well crash.

**`game_reset_state`**

Unchanged. Sets `won` to 0 and `step_walked` to 0.

**`game_reset`**

```c
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    drones_init(game->drones, &game->drone_count);
    game_reset_state(game);
```

One **new** line, the fourth. `game->drones` is the array to fill. `&game->drone_count` is the address of the count, so `drones_init` can write the 8 into it. Without this line `drone_count` would hold rubbish, and the loops over the drones would run a rubbish number of times.

**`game_footsteps`, `game_move`, `game_try_exit`, `game_use`, `game_pickups`**

All unchanged from Week 23. `game_move` remembers where you were, turns and walks you, pushes you out of walls and shut doors, slides the doors, and hands the distance you really moved to `game_footsteps`. `game_use` handles E: a door if one is in reach, or else the exit. `game_pickups` collects a piece you are standing on.

**`game_combat`** (new)

```c
static void game_combat(Game *game, float dt)
{
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
}
```

One call, spread over two lines because it has six arguments:

| Argument | Value | Why the drones need it |
| -------- | ----- | ---------------------- |
| `drones` | `game->drones` | The drones to move |
| `count` | `game->drone_count` | How many there are |
| `doors` | `game->doors` | So a shut door can stop a drone |
| `door_count` | `game->door_count` | How many doors there are |
| `target` | `game->player.position` | Where to fly: at you |
| `dt` | `dt` | The seconds in this frame |

Why wrap one call in a function of its own? Because `game_combat` is where the fighting will live. In the finished game this function also ticks the gun, ages the explosions, hurts the player and fires the shotgun. Each later week adds a line here. This week it has its first line.

**`game_update`**

```c
    if (game->won) return;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
```

One **new** line, the last. It comes after `game_move`, so the drones chase your newest position. Look at the first line too: once you have won, the function returns before anything else runs. So when you win, the drones stop in the air, and their rotors stop turning, because `spin` is only changed inside `drones_update`.

**`game_draw_door`, `game_draw_doors`, `game_draw_item`, `game_draw_items`, `game_draw_exit`**

All unchanged. Each pair is the same pattern: one function draws one thing with `DrawModelEx`, and a second function loops over the array and calls the first. The drones follow that pattern exactly.

**`game_draw_rotor`** (new)

```c
static void game_draw_rotor(Game *game, Drone drone, float sx, float sz)
{
    Vector3 at = { drone.pos.x + sx * DRONE_MOTOR_OFF, drone.pos.y + DRONE_ROTOR_Y,
                   drone.pos.z + sz * DRONE_MOTOR_OFF };
```

This draws **one** rotor on **one** motor. `sx` and `sz` say which motor: each is +1 or -1, a **sign**. The first statement works out where the rotor goes, starting from the drone's center:

| Part of `at` | Sum | Meaning |
| ------------ | --- | ------- |
| x | `drone.pos.x + sx * DRONE_MOTOR_OFF` | 0.4375 m to one side or the other |
| y | `drone.pos.y + DRONE_ROTOR_Y` | 0.1640625 m above the center, on top of the bell |
| z | `drone.pos.z + sz * DRONE_MOTOR_OFF` | 0.4375 m forward or back |

Multiplying by a sign is a neat way to say "the same distance, but on the side I ask for". One line covers all four motors:

| `sx` | `sz` | Rotor center, measured from the drone's center |
| ---- | ---- | ---------------------------------------------- |
| -1 | -1 | (-0.4375, 0.1640625, -0.4375) |
| +1 | -1 | (+0.4375, 0.1640625, -0.4375) |
| -1 | +1 | (-0.4375, 0.1640625, +0.4375) |
| +1 | +1 | (+0.4375, 0.1640625, +0.4375) |

Those are the four motor positions from the Week 24 diagram. Because `drone.pos.y` already includes the bob, the rotors rise and fall with the body.

```c
    DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, drone.spin * sx * sz,
                (Vector3){ 1, 1, 1 }, WHITE);
}
```

`DrawModelEx` takes the same six arguments as it did for the door: the model, the position, the axis to turn about, the angle in degrees, the scale and the tint. The axis is (0, 1, 0), the upright Y axis, so the rotor turns flat like a real one.

The angle is the clever part: `drone.spin * sx * sz`. The product `sx * sz` is itself a sign:

| `sx` | `sz` | `sx * sz` | Angle | Turns |
| ---- | ---- | --------- | ----- | ----- |
| -1 | -1 | +1 | `+spin` | one way |
| +1 | -1 | -1 | `-spin` | the other way |
| -1 | +1 | -1 | `-spin` | the other way |
| +1 | +1 | +1 | `+spin` | one way |

```
   top view: which way each rotor turns

        (-,-)  +spin           (+,-)  -spin
              \               /
               \             /
                 [  hull  ]             rotors at opposite corners
               /             \          turn the SAME way;
              /               \         neighbours turn OPPOSITE ways
        (-,+)  -spin           (+,+)  +spin
```

That is how a real quadcopter is built. A spinning rotor tries to twist the body the other way. With two rotors turning each way, the twists cancel and the drone holds its heading. Here it costs two multiplications, and it makes the drone look right.

**`game_draw_drone`** (new)

```c
static void game_draw_drone(Game *game, Drone drone)
{
    DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);
```

First the body, at the drone's position. The angle is `0.0f`. It is always 0. **The drone does not turn to face you.** It does not need to: the body is the same from all four sides, and its camera hangs underneath and points down. That fixed heading is also why a radius of 0.75 m is enough for collision. A rotor's tip reaches 0.4375 + 0.28125 = 0.71875 m from the center along X or along Z, just inside 0.75.

```c
    for (int i = 0; i < 4; i++)
        game_draw_rotor(game, drone, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);
}
```

Then the four rotors, in a loop that counts 0, 1, 2, 3. The puzzle is how one counter becomes two signs. The answer is a new operator, `&`.

`&` is the **bitwise AND** operator. It compares two numbers one **bit** at a time (a bit is one binary digit, from Week 2) and keeps a 1 only where **both** have a 1. Do not confuse it with `&&`, which works on whole true-or-false values.

Write `i` in binary. It has two bits that matter: the ones bit and the twos bit.

| `i` | In binary | `i & 1` (ones bit) | `sx` | `i & 2` (twos bit) | `sz` | Motor |
| --- | --------- | ------------------ | ---- | ------------------ | ---- | ----- |
| 0 | `00` | 0 | -1 | 0 | -1 | (-, -) |
| 1 | `01` | 1 | +1 | 0 | -1 | (+, -) |
| 2 | `10` | 0 | -1 | 2 | +1 | (-, +) |
| 3 | `11` | 1 | +1 | 2 | +1 | (+, +) |

`i & 1` picks out the ones bit, and `i & 2` picks out the twos bit. Then the conditional operator from Week 20 turns each into a sign: anything that is not zero counts as true and gives `1.0f`; zero gives `-1.0f`. (Notice that `2 & 2` is 2, not 1. It does not matter. It is not zero, so it is true.) The two bits of a counter from 0 to 3 run through every pairing of two yes-or-no choices. That is exactly the four corners.

> **Try it:** the Blender script of Week 24 visits the same four corners with two loops, one inside the other: `for sx in (-1.0, 1.0): for sz in (-1.0, 1.0):`. The C here does it with one loop and two bits. Both are correct. Which do you find easier to read?

**`game_draw_drones`** (new)

```c
    for (int i = 0; i < game->drone_count; i++) {
        if (game->drones[i].alive) game_draw_drone(game, game->drones[i]);
    }
```

Draw each drone that is alive. A dead drone is not drawn, so it vanishes. This week every drone is alive, so the `if` is always true. It is here because the finished game needs it, and because a loop over things that can die should always ask.

**`game_draw_combat`** (new)

```c
static void game_draw_combat(Game *game)
{
    game_draw_drones(game);
}
```

Like `game_combat`, a small function with room to grow. In Week 28 the explosions are drawn here too.

**`game_draw_world`**

```c
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    game_draw_items(game);
    game_draw_exit(game);
    game_draw_combat(game);
    EndMode3D();
```

One **new** line, the sixth. It sits between `BeginMode3D` and `EndMode3D`, so the drones are drawn in 3D, through the camera, like everything else in the level.

**`game_hud_win`**

Unchanged. Draws `YOU WIN` in big green letters in the middle of the screen.

**`game_hud_play`**

```c
    int have = items_taken(game->items, game->item_count);
    int left = drones_alive(game->drones, game->drone_count);
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);
```

The second line is **new**: `left` is the number of drones still flying. The third line is changed: the text now has a third `%d`, and `left` is its value. `TextFormat` works like `printf` but hands the text back. With no pieces collected the top line reads `Pieces: 0 / 3   Drones: 8`. The count stays at 8 all this week. It becomes the most watched number on the screen once you have a shotgun.

**`game_hud_end`, `game_hud`, `game_draw`**

All unchanged. `game_hud_end` draws the win message if you have won and the playing HUD if you have not. `game_draw` builds the camera, clears the screen, draws the 3D world and then the HUD.

**`game_dt`** (new)

```c
static float game_dt(void)
{
    float dt = GetFrameTime();
    return dt > FRAME_MAX ? FRAME_MAX : dt;
}
```

`GetFrameTime()` is raylib's count of seconds since the last frame. The second line hands it on, unless it is more than `FRAME_MAX`, when it hands on `FRAME_MAX` instead.

**`game_frame`** (changed)

```c
    game_update(game, game_dt());
    game_draw(game);
```

One update and one draw, as before. The only change is where `dt` comes from: `game_dt()` in place of `GetFrameTime()`. Every speed in the game is now protected by the one cap.

**`game_start` and `game_run`**

Unchanged. The order in `game_start` still matters: the window first, then the level (which makes the shader), then the sounds, then the models (which borrow the shader), then the reset.

**`game_drop_models` and `game_stop`**

```c
    UnloadModel(game->drone);
    UnloadModel(game->rotor);
```

Two **new** lines in `game_drop_models`. Whatever you load, you give back. `game_stop` itself has not changed.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 25 game: step into the engine folder for the
 *       assets, open the game, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 25 game: the drones hunt the player.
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
| `#include "game.h"` | One include. It brings in `raylib.h` and every module's header. |
| `Game game;` | The one variable that holds the whole game. It now holds eight drones and two more models. |
| `ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));` | Steps from the folder that holds the program into `../engine`, so that `assets/drone.glb` is found. Explained in full in Week 20. |
| `game_start(&game);` | Opens the window and loads everything. |
| `game_run(&game);` | Runs frames until the window closes. |
| `game_stop(&game);` | Unloads everything and closes the window. |
| `return 0;` | Ends the program with success. |

Only the comments at the top have changed since Week 23. That is the reward for keeping `main` tiny: a whole new enemy joined the game, and `main` did not notice.

---

## Part 8: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the game with hunter drones.
#
# BRIEF:
# make        builds drones, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := drones

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week
SOURCES := main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c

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
| `PROGRAM := drones` | The name of the program to build. |
| `CC := cc` | The compiler: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on every warning, and look for `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs. The `\` joins the first line to the next. |
| `SOURCES := main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c` | Every C file of the week. `drone.c` is the **new** one. Leave it out and the linker says `drones_init` is an undefined symbol. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `drones`. |
| `$(PROGRAM): $(SOURCES)` | `drones` depends on the nine C files. If any is newer, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links. `$@` stands for the target, `drones`. The line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says `all` and `clean` are names of jobs, not of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the game with hunter drones.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, drones.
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
SOURCES="main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o drones
echo "Built: drones"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./drones
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so it works from anywhere. |
| `SOURCES="..."` | The same nine C files as the `Makefile`, `drone.c` among them. |
| `FRAMEWORKS="..."` | The same macOS frameworks. |
| `cc -std=c17 ... -o drones` | The same compile-and-link command, written out in full. |
| `echo "Built: drones"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./drones; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 9: Build and Run It

From the `WEEK025` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o drones
```

Now run it:

```
./drones
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** last week you built the drone from a hull, a lid, a puck, a belly, a camera ball and a lens, plus four corners of six parts each. How many meshes will raylib say `drone.glb` holds? And how many for the rotor, which is a hub and one bar of blades?

raylib prints several hundred lines as it loads. Here are the ones about models, in order:

```
INFO: FILEIO: [assets/door.glb] File loaded successfully
INFO: MODEL: [assets/door.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 3
INFO:     > Materials count: 3 (+1 default)
INFO: FILEIO: [assets/item.glb] File loaded successfully
INFO: MODEL: [assets/item.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 10
INFO:     > Materials count: 2 (+1 default)
INFO: FILEIO: [assets/exit.glb] File loaded successfully
INFO: MODEL: [assets/exit.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 7
INFO:     > Materials count: 2 (+1 default)
INFO: FILEIO: [assets/drone.glb] File loaded successfully
INFO: MODEL: [assets/drone.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 30
INFO:     > Materials count: 4 (+1 default)
INFO: FILEIO: [assets/rotor.glb] File loaded successfully
INFO: MODEL: [assets/rotor.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 2
INFO:     > Materials count: 2 (+1 default)
```

| Line | What it proves |
| ---- | -------------- |
| The five `FILEIO` lines, in this order | `game_make_models` ran its five lines from top to bottom. |
| `[assets/drone.glb]` ... `Meshes count: 30` | 6 parts in the middle plus 4 corners × 6 parts = 30. Every part you built in Blender arrived. |
| `Materials count: 4` | The drone's four materials: red shell, dark metal, gold and brushed steel. |
| `[assets/rotor.glb]` ... `Meshes count: 2` | The hub and the blades. |

Every line says `INFO`. A line that says `WARNING` and names a file would mean the file was not found.

Now play:

1. Do not move. Look straight ahead. Two drones leave the far corners of the room and come toward you, one from each side.
2. Count slowly to four. They stop on either side of you, about a meter and a half away, and bob.
3. Look at the top left of the screen: `Pieces: 0 / 3   Drones: 8`.
4. Walk backward with **S**. They follow, slower than you. Stop, and they catch up and hold again.
5. Walk to the door ahead and press **E**. Step back and watch. Within a few seconds the two drones from room B find the doorway and come through.
6. Walk in a circle round one drone and look at its rotors from above.

---

## Part 10: Watch It Run

The first five pictures are of **this week's program**. They were taken by a test copy that keeps its window hidden, steps exactly 1/60 s a frame, and saves a picture at chosen frames. Nobody touched the keys: the player stands at the start, looking straight ahead, for all of them.

![The start of the game: two red drones hover far off, one at each side of the far wall.](img/WEEK025-FIG01.png)

**Figure 1.** Frame 0, before the first update. Look for:

- Two drones, left and right of the door, in front of the far wall. They are at their start points, (-3, -5) and (3, -5), mirror images of each other.
- Each has a red hull, dark booms, grey motors with gold tops, and thin dark rotor blades above them.
- The top line of the HUD: `Pieces: 0 / 3   Drones: 8`. You can see two drones. The other six are in the other three rooms.

![A second and a half later: the same two drones, larger and closer to the middle.](img/WEEK025-FIG02.png)

**Figure 2.** About a second and a half later. Look for:

- Both drones are bigger, and both have moved toward the middle of the picture. They are flying straight at the camera's position.
- The blades are no longer lined up as they were in Figure 1. On each drone, different rotors have turned to different angles.
- Nothing else in the room has changed. The gear on its pedestal is still waiting.

![Five seconds in: two drones fill the lower corners of the view, very close.](img/WEEK025-FIG03.png)

**Figure 3.** Five seconds in. Both drones reached their standoff at 3.5 seconds and have held ever since. Look for:

- The drones are large and close, low on each side. You are looking slightly down on them, because your eye is at 1.7 m and they hover at about 1.4 m.
- The middle of the view is still clear. You can see the door, the gear and the pedestal between them. This is the standoff rule at work: 1.493 m away, and no closer.
- Part of each drone is cut off by the edge of the screen. They are beside you as much as in front of you.

![A drone seen from above and close: a red round hull, four booms, four motors, and four two-blade rotors.](img/WEEK025-FIG04.png)

**Figure 4.** A close-up of drone 1, at the same moment. For this one picture only, the test copy lifted the camera to 2.2 m and tipped it down, so that you look onto the top of the drone. Look for:

- The four booms reaching out from the round red hull, and a motor at the end of each.
- A rotor on every motor: a small gold hub with one dark bar through it, which is the two blades.
- At any moment two opposite rotors hold one angle and the other two hold its mirror image. That is `drone.spin * sx * sz`: neighbours turn opposite ways. In this frame the two angles happen to be close, so the four bars look nearly parallel.
- A second drone at the left edge of the picture. That is drone 0, holding on your other side.

![Eight and a half seconds in: the door ahead is open, and two more drones are coming through it, between the two that are already close.](img/WEEK025-FIG05.png)

**Figure 5.** Eight and a half seconds in. At 6 seconds the test copy opened the door ahead, by setting its `target` to 1. Look for:

- The door has gone. You can see through the doorway into room B, with a ceiling lamp lit beyond.
- Behind the gear, two more drones are coming through, side by side. They are drones 2 and 3 from room B. The door was opened at 6 seconds, and they are already in room A.
- Drones 0 and 1 have not moved since Figure 3.

![The finished game: two drones close in across a room, with a shotgun in the lower right, a health bar and a score.](img/WEEK025-FIG06.png)

**Figure 6.** This last picture is from the **finished game** at the end of the book, not from this week's program. It shows where the drones are going. Look for:

- Two drones at different distances across a room, both on their way to the player.
- Things this week's program does not have: the shotgun in the lower right, the red health bar and the score under the HUD's top line, and the small crosshair in the middle of the screen (you drew one in Weeks 12 and 18, and it comes back in Week 27).
- The same top line you have now: `Pieces: 0 / 3   Drones: 8`.

---

## Your Turn

**1. Easy: faster drones.** In `drone.h`, change `DRONE_SPEED` from `1.3f` to `3.0f`. Rebuild and run. Can you still walk away from them? Now try `5.0f`. `PLAYER_SPEED` is 4.0. What has changed, and why? Put it back when you are done.

**2. Easy: take the rule away.** In `drone.h`, change `DRONE_STANDOFF` from `1.5f` to `0.0f`. Stand still and let the drones arrive. Describe what you see. Then put it back. You have now seen for yourself why the rule exists.

**3. Medium: a slower, deeper bob.** In `drone_chase`, the bob is `0.0625f * sinf(drone->spin * DEG2RAD * 0.125f)`. Change it so the drone rises and falls 0.25 m each way, and takes 4 seconds for one bob. You must change two numbers. Work out both before you type.

**4. Medium: "DRONE CLOSE".** In your own copy of `game.c`, add a function `game_hud_warn` that calls `drones_touch` and, if the answer is not -1, draws the text `DRONE CLOSE` in red under the hint line. Call it from `game_hud_play`. Remember the eight-line rule. Run it and stand still: the warning should appear after about three and a half seconds.

**5. Medium: out of step.** All eight drones bob together, because all eight start with `spin` at 0. Change one line of `drones_init` so that each drone starts with a different `spin`, and so bobs out of step with the others. (Hint: use `i`.)

**6. Hard: drones that keep apart.** Two drones can sink into the same spot. Add a `static` function `drone_spread` to `drone.c` that takes the array, the count and an index `i`, and pushes drone `i` directly away from any other living drone that is closer than 1.5 m. Call it from `drones_update`. You will need a helper to keep every function within eight lines. Use the same subtract, measure, normalize steps as Part 2, with the arrow pointing the other way.

**7. Game: a drone that faces you.** In `game_draw_drone` the body's angle is `0.0f`. Make each drone turn so the same boom always points at the player. `atan2f(x, z)` gives the angle of a flat arrow in radians; `RAD2DEG` turns radians into degrees. Then think: the rotors are placed with `sx * DRONE_MOTOR_OFF` along the world's X and Z. If the body turns and the rotors do not, where do the rotors end up? What would you have to change to fix it?

---

## Review

1. What five values does the `Drone` struct hold, and why is there no "speed" among them? When is `slide` used?
2. To get the arrow from a drone to the player, which position do you subtract from which?
3. In `drone_heading`, why is the arrow normalized before `drone_chase` multiplies it by `DRONE_SPEED * dt`?
4. What is the standoff rule, and what would you see without it?
5. The drone stops at 1.493 m, not at 1.5 m. Why?
6. What makes a drone bob, and why do all eight bob in step?
7. Do the drones fly through walls and shut doors? Name the two function calls that decide it.
8. How does a drone notice that it is blocked head on, what does it do then, and when does it stop? What can it still not do, because it has no pathfinding?
9. In `game_draw_rotor`, what does `drone.spin * sx * sz` do?
10. In `game_draw_drone`, what does `(i & 1) ? 1.0f : -1.0f` give for `i` = 0, 1, 2 and 3?

The answers are at the end of the book.

---

## Key Takeaways

1. An enemy is a model, a small state and a rule. This drone's whole state is a position, a rotor angle, an alive flag and a short memory of sliding.
2. To chase: subtract (target minus self), measure, normalize, then multiply by speed and by `dt`.
3. Normalizing makes the step the same length in every direction: speed times time.
4. A standoff rule is one test. It keeps the enemy where the player can see it.
5. `sinf` of a growing angle gives smooth back-and-forth motion. Scale it for size and add a middle value.
6. Reuse what you have. The drones are held out of walls by the same two calls that hold the player out.
7. A dot product of two unit arrows says how far they agree. Near -1 between the push and the step means "blocked".
8. Know what your code does not do. These drones collide and slide round things, but they cannot plan a route, see, open doors or avoid each other.
9. Cap the frame step, so that one slow frame cannot become one huge jump.
10. Load a model once and draw it many times. Two models make forty drawn shapes.
11. Multiplying by +1 or -1 picks a side. Multiplying two signs together gives opposite corners the same answer.
12. `&` picks single bits out of a number. The two low bits of a counter from 0 to 3 cover all four corners.
13. Numbers that describe a model, such as `DRONE_MOTOR_OFF`, must match the model. Nothing checks them for you.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Bit** | One binary digit: a 0 or a 1. |
| **Bitwise AND** | The `&` operator. Compares two numbers bit by bit and keeps a 1 only where both have a 1. |
| **Bob** | To drift gently up and down. |
| **Boom** | One of the arms that carries a motor out from a drone's hull. |
| **Chase** | To keep moving toward a target that may itself be moving. |
| **Cap** | A largest allowed value. |
| **`continue`** | A statement that skips the rest of this turn of a loop and goes on to the next. |
| **Dot product** | One number made from two arrows; for unit arrows, +1 same way, 0 right angle, -1 opposite. |
| **Mirror image** | The same thing flipped across a line, as -3 is to +3 across 0. |
| **Normalizing** | Making an arrow's length 1 without changing its direction, by dividing it by its length. |
| **Pathfinding** | Working out a route round obstacles to reach a target. These drones have none. |
| **Sign** | Whether a number is positive or negative; here, the value +1 or -1 used to pick a side. |
| **Sine** | A function that swings smoothly between -1 and +1 as its angle grows. `sinf` in C. |
| **Standoff distance** | How close something comes to its target before it stops and holds. |
| **State** | The values that describe one thing at one moment. |
| **Tuning value** | A named number you change to alter how the game feels without changing the code that uses it. |
| **Unit vector** | An arrow of length exactly 1. |
| **Vector** | An arrow with a direction and a length, stored as x, y and z. |
| **Wagon-wheel effect** | A spinning thing looking slow, frozen or backward because it is only seen in separate frames. |

---

Next: [Week 25a — Every Line and Every Step in LLDB](WEEK025a.md).
