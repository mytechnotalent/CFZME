# Week 27: Pull the Trigger: Cooldowns, an Aim Cone and the Dot Product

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

- Stop something from happening too often with a **countdown timer**, the pattern behind every cooldown in every game
- Read and explain every line of the `weapon` module: two timers, five tiny functions
- Work out a **dot product** by hand, and say what +1, 0 and -1 mean
- Turn the number 0.95 into an angle of about 18 degrees, and see why the shotgun's reach is shaped like a **cone**
- Decide a hit with no bullet at all, using `drone_in_cone` and `drones_shoot`
- Stop a shot at a wall or a shut door by testing a straight line against a box
- Say exactly which drone is destroyed when several are in the cone (the nearest one you can see), and what the test still ignores
- Catch one mouse click with `IsMouseButtonPressed` and wire it to the gun, the sound and the drones
- Make the gun kick back and flash, with one subtraction and two spheres

This week belongs to **Chapter 27: Shooting** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 26

Last week you put the shotgun in the player's hands. It does not fire yet. It just hangs in view.

- `game_make_models` loads `assets/gun.glb` into `game->gun`.
- `game_gun_pos` finds the point to hang the gun at. It starts at the eye and goes 0.42 m forward, 0.16 m to the right and 0.22 m down.
- `game_gun_place` builds the gun's **transform**: the matrix that turns the model to point where you look, shrinks it to 0.85 of its size, and puts it at that point.
- `game_draw_gun` calls both and draws the model.
- `game_draw_viewmodel` draws the gun last. It clears only the depth first, so the barrel never pokes into a wall you are standing against, while the gun's own near parts still hide its far parts.

A **viewmodel** is a model that is drawn fixed to the camera, such as the gun you hold.

```
   side view of the eye and the gun (not to scale)

      eye o - - - - - - - - - - - - - - - - -> forward (f)
          |
          |  0.22 m down            the gun also sits
          v                         0.16 m to your right
          +====================>
          p   <--- 0.42 m forward of the eye --->
```

That gives you a gun that follows your aim. This week you pull the trigger. The number 0.42 is about to start moving.

---

## Part 1: What a Shot Needs

### What is a shot, to a game?

A real shotgun is steel, powder and a cloud of pellets. A game shot is four small questions, asked in order on the frame you click:

| Question | The answer comes from | Where it lives |
| -------- | --------------------- | -------------- |
| May the gun fire right now? | A timer called the **cooldown** | `weapon.c` |
| What did the shot hit? | The **aim cone**, then a line-of-sight test | `drone.c`, with help from `world.c`, `door.c`, `box.c` |
| What do you hear? | The shotgun sound | `sfx.shotgun`, loaded in Week 23 |
| What do you see? | The gun kicks back and a flash shows | `game.c` |

A **cooldown** is a wait that must pass before something may happen again.

### Where is the bullet?

There is none. Nothing flies across the room. On the frame you click, the game looks at where you are aiming and decides at once whether a drone was hit. A shot that lands the instant you click, with no bullet object, is called **hitscan**.

```
   A BULLET GAME                          A HITSCAN GAME (this one)

   click --> make a bullet                click --> ask one question:
             move it every frame                    "is a drone where I aim?"
             test it against things                 answer now, same frame
             remove it when it lands
```

Hitscan is less code, and for a fast gun at room distances you cannot tell the difference. The price is that you need a way to ask "is that drone where I am aiming?" using only numbers. That way is the **dot product**, and it is the big idea of this week.

### The whole week in one picture

```
   +---------------------- the frame you click ----------------------+
   |                                                                 |
   |   left button went down?  --no-->  nothing happens              |
   |            | yes                                                |
   |   cooldown at zero?       --no-->  nothing happens              |
   |            | yes                                                |
   |   weapon_shoot      start two timers: cooldown and flash        |
   |   PlaySound         the shotgun sound                           |
   |   drones_shoot      the nearest drone you can see in the cone   |
   |                     dies                                        |
   |                                                                 |
   |   then, drawing:    the gun is pulled back, the flash is drawn  |
   +-----------------------------------------------------------------+
```

---

## Part 2: Timers: How Games Say "Not Too Often"

### What is a countdown timer?

A **countdown timer** is one `float` that holds a number of seconds. Two things ever happen to it:

1. Something **sets** it to a starting value.
2. Every frame, the game **subtracts** the time that frame took, and stops at zero.

While the number is above zero, the timer is "running". When it reaches zero, the timer is "done". A kitchen timer works the same way: you wind it to 5 minutes, it ticks down, and it rings at zero.

```
   seconds
   0.55 |*
        |  *
        |    *                  cooldown: set to 0.55 on a shot,
        |      *                lowered by dt every frame
        |        *
        |          *
   0.00 +------------*********************----> time
        ^             ^
        shot          the gun may fire again
```

The time one frame took is called **dt**, short for "delta time". You have used it since Week 10 to walk at the same speed on every Mac. At 60 frames a second `dt` is about 0.0167 seconds.

### Why subtract dt, and not count frames?

You could count frames: "wait 33 frames". But a slow Mac draws fewer frames a second, so 33 frames would take longer there. Subtracting `dt` counts real **time**. The cooldown is 0.55 seconds on every machine.

### The gun's two timers

| Timer | Set to | Meaning while above zero |
| ----- | ------ | ------------------------ |
| `cooldown` | 0.55 s | The gun may not fire. |
| `muzzle` | 0.06 s | The flash is drawn at the end of the barrel. |

The **muzzle** is the open end of a gun's barrel. The **muzzle flash** is the burst of light there when it fires.

Both timers start on the same click. The flash is over almost at once. The cooldown lasts nine times as long.

### `weapon.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: weapon.h
 * Desc: The player's shotgun: its fire rate and the brief muzzle flash, kept
 *       as plain timers that the game ticks down each frame.
 * Created: 2026-12-30
 */

#ifndef WEAPON_H
#define WEAPON_H

/** The seconds that must pass between two shots. */
#define WEAPON_COOLDOWN 0.55f
/** How long the muzzle flash shows after a shot, in seconds. */
#define WEAPON_MUZZLE 0.06f

/** @brief The shotgun's two countdown timers. */
typedef struct Weapon {
    float cooldown;  // Seconds left before the gun can fire again.
    float muzzle;    // Seconds left of the muzzle flash.
} Weapon;

/**
 * @brief Set the shotgun ready to fire, with no flash showing.
 * @param weapon The shotgun to clear.
 * @return Nothing.
 */
void weapon_init(Weapon *weapon);

/**
 * @brief Count both timers down toward zero.
 * @param weapon The shotgun to tick.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void weapon_tick(Weapon *weapon, float dt);

/**
 * @brief Ask whether the shotgun has cooled down enough to fire.
 * @param weapon The shotgun.
 * @return One if it can fire, else zero.
 */
int weapon_ready(const Weapon *weapon);

/**
 * @brief Fire the shotgun: start the cooldown and the muzzle flash.
 * @param weapon The shotgun to fire.
 * @return Nothing.
 */
void weapon_shoot(Weapon *weapon);

#endif /* WEAPON_H */
```

### Breaking Down `weapon.h`

| Lines | What they do |
| ----- | ------------ |
| The `/* ... */` block at the top | The file header every file in this book carries. |
| `#ifndef WEAPON_H`, `#define WEAPON_H`, and `#endif` at the bottom | The header guard. A second include of this file is skipped. |
| `#define WEAPON_COOLDOWN 0.55f` | The seconds that must pass between two shots. The `f` makes it a `float`. |
| `#define WEAPON_MUZZLE 0.06f` | How long the flash shows, in seconds. |

Notice what is **not** here: there is no `#include`. This header uses only `float` and `int`, which are part of C itself. The gun knows nothing about raylib, drones or the screen. It is two numbers.

```c
typedef struct Weapon {
    float cooldown;  // Seconds left before the gun can fire again.
    float muzzle;    // Seconds left of the muzzle flash.
} Weapon;
```

The whole state of the shotgun. Both fields are countdown timers. Both are `float` because they pass through every value between their start and zero. There is no "ammo" field: this gun never runs out.

The rest of the header declares the four public functions:

| Function | Its job in one line |
| -------- | ------------------- |
| `weapon_init` | Set both timers to zero: ready, no flash. |
| `weapon_tick` | Lower both timers by `dt`. Called once every frame. |
| `weapon_ready` | Answer 1 if the cooldown is done, else 0. |
| `weapon_shoot` | Set both timers to their starting values. |

Look at `weapon_ready`. Its parameter is `const Weapon *weapon`. The word `const` is a promise: this function only **reads** the gun and never changes it. The other three take a plain `Weapon *`, because they do change it.

> **Look deeper:** to **tick** something is to move it forward by one small step of time, like one tick of a clock. Many game modules have a function with `tick` or `update` in its name. It is the one called every frame.

### `weapon.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: weapon.c
 * Desc: The player's shotgun: its fire rate and the brief muzzle flash, kept
 *       as plain timers that the game ticks down each frame.
 * Created: 2026-12-30
 */

#include "weapon.h"

/**
 * @brief Count one timer down toward zero without going past it.
 * @param timer The timer to lower.
 * @param dt The seconds to subtract.
 * @return The lowered timer, never below zero.
 */
static float weapon_lower(float timer, float dt)
{
    timer -= dt;
    return timer < 0.0f ? 0.0f : timer;
}

void weapon_init(Weapon *weapon)
{
    weapon->cooldown = 0.0f;
    weapon->muzzle = 0.0f;
}

void weapon_tick(Weapon *weapon, float dt)
{
    weapon->cooldown = weapon_lower(weapon->cooldown, dt);
    weapon->muzzle = weapon_lower(weapon->muzzle, dt);
}

int weapon_ready(const Weapon *weapon)
{
    return weapon->cooldown <= 0.0f;
}

void weapon_shoot(Weapon *weapon)
{
    weapon->cooldown = WEAPON_COOLDOWN;
    weapon->muzzle = WEAPON_MUZZLE;
}
```

### Breaking Down `weapon.c`

```c
#include "weapon.h"
```

The file's own header, and nothing else. No system header is needed, because the file does only arithmetic.

```c
static float weapon_lower(float timer, float dt)
{
    timer -= dt;
    return timer < 0.0f ? 0.0f : timer;
}
```

This is the countdown itself, and it is the most reused idea of the week. `static` means only this file may call it. It takes a timer's value and the frame's `dt`.

- `timer -= dt;` subtracts the frame's time. `timer` here is the function's own **copy** of the value, so the caller's timer is not touched yet.
- `return timer < 0.0f ? 0.0f : timer;` uses the conditional operator from Week 20. If the timer went below zero, hand back exactly 0. Otherwise hand back the lowered timer.

To **clamp** a value is to hold it inside a limit. This line clamps the timer at zero. Without the clamp, a timer left alone for a minute would read -60. That would still count as "done", but one day you will write `cooldown * something`, and a large negative number will throw the gun across the room. In fact this week you do exactly that multiplication, in the recoil. A timer that stops at zero is a timer you can trust in arithmetic.

```c
void weapon_init(Weapon *weapon)
{
    weapon->cooldown = 0.0f;
    weapon->muzzle = 0.0f;
}
```

Both timers start at zero. A cooldown of zero means "ready", so the very first click of the game fires. A muzzle of zero means "no flash". Without this function the two fields would hold whatever bytes were in memory, and the gun might start the game stuck in a cooldown of a million seconds.

```c
void weapon_tick(Weapon *weapon, float dt)
{
    weapon->cooldown = weapon_lower(weapon->cooldown, dt);
    weapon->muzzle = weapon_lower(weapon->muzzle, dt);
}
```

Once a frame, lower both timers. Each line reads a field, hands its value to `weapon_lower`, and stores the answer back in the same field. A timer that is already zero goes to `0 - dt`, which is below zero, and is clamped straight back to zero. So it is safe to tick a finished timer forever.

```c
int weapon_ready(const Weapon *weapon)
{
    return weapon->cooldown <= 0.0f;
}
```

A comparison in C gives 1 for true and 0 for false. So this returns 1 when the cooldown has run out. Because of the clamp, the cooldown is never below zero, and `== 0.0f` would work too. `<=` is the careful choice: it still gives the right answer if someone later removes the clamp.

```c
void weapon_shoot(Weapon *weapon)
{
    weapon->cooldown = WEAPON_COOLDOWN;
    weapon->muzzle = WEAPON_MUZZLE;
}
```

Firing the gun is two assignments. That is all a shot **is** to this module: start the wait, start the flash.

> **Watch out:** `weapon_shoot` does not check `weapon_ready`. It fires no matter what. Checking is the caller's job, and you will see `game_fire` do it. Keeping "may I?" and "do it" in two functions lets the game ask the question without firing.

### The timers on real frames

Here are the two timers on the frames after one shot. These numbers were printed by this week's program, running at its usual 60 frames a second. Frame 0 is the frame of the click.

| Frame | `dt` | `cooldown` | `muzzle` | Flash drawn? | `weapon_ready` |
| ----- | ---- | ---------- | -------- | ------------ | -------------- |
| 0 | 0.0169 | 0.5500 | 0.0600 | yes | 0 |
| 1 | 0.0169 | 0.5331 | 0.0431 | yes | 0 |
| 2 | 0.0169 | 0.5162 | 0.0262 | yes | 0 |
| 3 | 0.0169 | 0.4993 | 0.0093 | yes | 0 |
| 4 | 0.0169 | 0.4823 | 0.0000 | no | 0 |
| ... | | | | | |
| 32 | 0.0169 | 0.0099 | 0.0000 | no | 0 |
| 33 | 0.0169 | 0.0000 | 0.0000 | no | 1 |

Read three things from the table:

- The flash is drawn on **four** frames: 0, 1, 2 and 3. On frame 4 the muzzle timer would be 0.0093 - 0.0169, which is negative, so it is clamped to 0.
- The gun is ready again on frame 33. That is 0.55 / 0.0169, about 33 frames, a little over half a second.
- So the gun can fire at most about 1 / 0.55 = 1.8 times a second, however fast you click.

> **Stop and predict:** you click twice, quickly: once on frame 0 and again on frame 10. What does the second click do?

Nothing at all. On frame 10 `weapon_ready` returns 0, so the game ignores the click. The click is not saved for later either. When the cooldown ends, the gun waits for a **new** click.

---

## Part 3: The Dot Product from Zero

### What is a vector?

A **vector** is an arrow: it has a direction and a length. On paper you write an arrow as a list of numbers, one for each axis. Each number is called a **component**.

```
        y
        ^
      4 |          * (3, 4)       the arrow from (0, 0) to (3, 4)
      3 |        /                is the vector (3, 4):
      2 |      /                  3 steps along x,
      1 |    /                    4 steps along y
      0 +--/---------> x
        0  1  2  3
```

You have used `Vector3` since Week 11. It is an arrow with three components: x, y and z.

### How long is an arrow?

The **length** of a vector comes from the Pythagorean theorem. Square each component, add them, and take the square root:

```
   length of (3, 4)      =  square root of (3 x 3  +  4 x 4)
                         =  square root of 25
                         =  5

   length of (x, y, z)   =  square root of (x x x  +  y x y  +  z x z)
```

### What is a unit vector?

A **unit vector** is an arrow whose length is exactly 1. It carries a direction and nothing else. To **normalize** a vector is to divide each component by the length, which shrinks or stretches the arrow to length 1 without turning it:

```
   (3, 4) has length 5

   (3 / 5, 4 / 5)  =  (0.6, 0.8)      the same direction, length 1

   check: 0.6 x 0.6 + 0.8 x 0.8  =  0.36 + 0.64  =  1
```

The answer of `player_forward` is a unit vector. It says which way you are aiming, and its length is always 1.

### What is the dot product?

The **dot product** takes two arrows and gives back **one plain number**. The recipe is short: multiply the matching components, and add the results.

```
   a = (ax, ay)       b = (bx, by)

   a . b  =  ax x bx  +  ay x by

   in 3D there is one more term:

   a . b  =  ax x bx  +  ay x by  +  az x bz
```

That is the whole recipe. The magic is in what the number **means**. When both arrows are unit vectors, the dot product tells you **how alike their directions are**.

### Three arrows to remember

Take the unit arrow `a = (1, 0)`, pointing right. Try it against three others:

```
   SAME DIRECTION           SQUARE (90 degrees)       OPPOSITE

      a ------>                 ^ b                   b <------ ------> a
      b ------>                 |
                                +-----> a

   a = (1, 0)               a = (1, 0)                a = (1, 0)
   b = (1, 0)               b = (0, 1)                b = (-1, 0)

   1 x 1 + 0 x 0  =  1      1 x 0 + 0 x 1  =  0       1 x -1 + 0 x 0  =  -1
```

| The dot product of two unit vectors | What it means |
| ----------------------------------- | ------------- |
| +1 | They point exactly the same way. |
| Between 0 and 1 | They point roughly the same way. Closer to 1 is more alike. |
| 0 | They are square to each other: 90 degrees apart. |
| Between -1 and 0 | They point roughly away from each other. |
| -1 | They point exactly opposite ways. |

### Two worked examples in between

Now a slanted arrow. `b = (0.8, 0.6)` is a unit vector (0.64 + 0.36 = 1) that leans a little up from `a`:

```
   a = (1, 0)     b = (0.8, 0.6)

   a . b  =  1 x 0.8  +  0 x 0.6  =  0.8          quite alike
```

And `c = (0.6, 0.8)`, the unit vector from above, which leans up more:

```
   a = (1, 0)     c = (0.6, 0.8)

   a . c  =  1 x 0.6  +  0 x 0.8  =  0.6          less alike
```

The more the second arrow turns away from the first, the smaller the number. It slides smoothly from 1 down through 0 to -1.

> **Try it:** work out `b . c` yourself: (0.8, 0.6) and (0.6, 0.8). You should get 0.48 + 0.48 = 0.96. Those two arrows are only about 16 degrees apart, so the answer is close to 1.

### From the number to an angle

There is an exact rule behind "how alike". For two unit vectors:

```
   a . b  =  the cosine of the angle between them
```

The **cosine** is a function, written `cos`, that turns an angle into a number from -1 to 1. Your calculator has a `cos` key. You do not need to know how it is worked out. You only need its table:

| Angle between the arrows | Cosine = dot product |
| ------------------------ | -------------------- |
| 0 degrees | 1.000 |
| 10 degrees | 0.985 |
| 18.19 degrees | 0.950 |
| 30 degrees | 0.866 |
| 45 degrees | 0.707 |
| 60 degrees | 0.500 |
| 90 degrees | 0.000 |
| 120 degrees | -0.500 |
| 180 degrees | -1.000 |

Going the other way, from the number back to the angle, is the **arccosine**, written `acos`. In the examples above, `acos(0.8)` is 36.87 degrees and `acos(0.6)` is 53.13 degrees.

> **Watch out:** the rule only holds when **both** arrows have length 1. For longer arrows the dot product is the cosine multiplied by both lengths, and it no longer reads as "how alike". That is why the code you are about to read normalizes the arrow to the drone before it takes the dot product.

### Why is this good for a game?

Because the dot product is three multiplications and two additions. No angle is ever worked out. The game never calls `acos`. It just compares one number with another:

```
   "is the drone within 18 degrees of my aim?"

            is the same question as

   "is the dot product more than 0.95?"
```

The value a test compares against is called a **threshold**. The shotgun's threshold is 0.95.

---

## Part 4: The Aim Cone

### What does 0.95 mean?

Find the angle for real. Open Terminal and ask Python, which is already on your Mac:

```
python3 -c "import math; print(math.degrees(math.acos(0.95)))"
```

```
18.194872338766785
```

So "a dot product above 0.95" means "less than about 18.2 degrees away from where you are aiming". It does not matter whether the drone is 18 degrees to the left, to the right, above or below. All of those directions together make a **cone**: the shape of an ice-cream cone, or of the light from a torch, with its point at your eye.

```
   side view of the aim cone

                                        . '  |
                              . '            |
                    . '   18.2 degrees       |   every direction inside
   eye  o - - - - - - - - - - - - - - - - - -|   the cone has a dot
                    ' .   18.2 degrees       |   product above 0.95
                              ' .            |   with your aim
                                        ' .  |

        |<-------------- up to 16 m ----------->|
```

An **aim cone** is every direction that is close enough to your aim to count as a hit.

### How wide is the cone?

A cone gets wider the further it goes. At a distance `d`, its radius is `d` multiplied by the tangent of 18.19 degrees, which is 0.3287:

| Distance from the eye | Radius of the cone there |
| --------------------- | ------------------------ |
| 2 m | 0.66 m |
| 5 m | 1.64 m |
| 10 m | 3.29 m |
| 16 m | 5.26 m |

A room is 12 m across. At the far wall of a room the cone is a circle more than 3 m in radius. This is a forgiving gun, which suits a shotgun: real ones spread their pellets.

### The two numbers in `drone.h`

Week 25 gave you `drone.h` and `drone.c` and used only the chasing half. The shooting half was waiting. This week you read it, and you add the part that looks for walls and doors (Part 6). Here are the two constants of the cone:

```c
/** How far the shotgun reaches a drone, in meters. */
#define DRONE_SHOOT_RANGE 16.0f
/** How tight the shotgun cone is, as the smallest aim-to-drone dot. */
#define DRONE_SHOOT_DOT 0.95f
```

| Line | What it does |
| ---- | ------------ |
| `#define DRONE_SHOOT_RANGE 16.0f` | The cone is cut off 16 m from the eye. The distance a weapon reaches is its **range**. |
| `#define DRONE_SHOOT_DOT 0.95f` | The threshold. A drone counts only if the dot product is **more** than this. |

Make `DRONE_SHOOT_DOT` bigger, such as 0.99, and the cone gets **narrower** (about 8 degrees). Make it smaller, such as 0.5, and the cone gets wider (60 degrees). A bigger number means a tighter aim. That feels backwards at first, so say it once out loud.

### `drone_in_cone`

This is the hit test. It is a `static` helper in `drone.c`:

```c
static int drone_in_cone(const Drone *drone, Vector3 from, Vector3 aim)
{
    Vector3 to = Vector3Subtract(drone->pos, from);
    float dist = Vector3Length(to);
    if (dist > DRONE_SHOOT_RANGE || dist < 0.001f) return 0;
    return Vector3DotProduct(Vector3Scale(to, 1.0f / dist), aim) > DRONE_SHOOT_DOT;
}
```

### Breaking Down `drone_in_cone`

```c
static int drone_in_cone(const Drone *drone, Vector3 from, Vector3 aim)
```

It takes one drone, the point the shot starts `from` (the player's eye), and the direction of `aim`. `aim` must be a unit vector. It returns 1 for "in the cone" and 0 for "not". The drone is `const`: the test only looks.

```c
    Vector3 to = Vector3Subtract(drone->pos, from);
```

`Vector3Subtract(a, b)` gives `a - b`, one component at a time. Subtracting where you are from where the drone is gives the arrow **from you to the drone**. This is a rule worth keeping: "to minus from" is the arrow between two points.

```
        drone *
             ^
            /   to = drone - eye
           /
      eye o
```

```c
    float dist = Vector3Length(to);
```

The length of that arrow is the distance to the drone, in meters. The length is needed twice: for the range test, and to normalize.

```c
    if (dist > DRONE_SHOOT_RANGE || dist < 0.001f) return 0;
```

Two reasons to say "no" at once. The `||` means "or".

- `dist > DRONE_SHOOT_RANGE`: the drone is more than 16 m away. Out of range.
- `dist < 0.001f`: the drone is less than a millimeter from the eye. The next line divides by `dist`, and dividing by zero gives nonsense. This guard keeps that from ever happening.

```c
    return Vector3DotProduct(Vector3Scale(to, 1.0f / dist), aim) > DRONE_SHOOT_DOT;
```

Read it from the inside out:

| Piece | What it gives |
| ----- | ------------- |
| `1.0f / dist` | One divided by the distance. |
| `Vector3Scale(to, 1.0f / dist)` | `to` with every component multiplied by that. This is `to` **normalized**: a unit vector pointing at the drone. |
| `Vector3DotProduct(..., aim)` | The dot product of "direction to the drone" and "direction of aim". Both are unit vectors, so this is the cosine of the angle between them. |
| `> DRONE_SHOOT_DOT` | Is it above 0.95? The comparison gives 1 or 0, and that is what the function returns. |

Four lines. A subtraction, a length, a guard and a dot product. That is the whole hit test of the game.

The cone answers one question: **am I aiming at it?** It does not ask whether anything stands in the way. That is a second question, and Part 6 answers it.

---

## Part 5: One Shot Worked by Hand

Do the arithmetic once with real numbers. After that the code is easy.

### The setting

The game has just started. The player stands at the start, and drone 1 is at its starting place in room A:

```
   top view of room A (x to the right, z down the page)

                       z = -5      * drone 1 at (3, 1.4, -5)
                                  /
                                 /
                                /   to
                               /
                       z = 0  o  player eye at (0, 1.7, 0)
                              x = 0        x = 3
```

| Thing | x | y | z |
| ----- | - | - | - |
| The player's eye, `from` | 0 | 1.7 | 0 |
| Drone 1, `drone->pos` | 3 | 1.4 | -5 |

### Step 1: the arrow to the drone

```
   to  =  drone - from  =  (3 - 0,  1.4 - 1.7,  -5 - 0)  =  (3, -0.3, -5)
```

The -0.3 says the drone hovers 0.3 m below the height of your eye.

### Step 2: the distance

```
   dist  =  square root of (3 x 3  +  -0.3 x -0.3  +  -5 x -5)
         =  square root of (9 + 0.09 + 25)
         =  square root of 34.09
         =  5.8387
```

5.84 m is less than 16 m, so the drone is in range.

### Step 3: normalize

```
   unit  =  (3 / 5.8387,  -0.3 / 5.8387,  -5 / 5.8387)
         =  (0.5138, -0.0514, -0.8564)
```

### Step 4: the aim

`player_forward` from Week 12 turns the player's yaw and pitch into a unit vector. With the pitch at 0 (looking level) it is:

```
   aim  =  (sin(yaw), 0, -cos(yaw))
```

The yaw is in **radians**, as in Week 12. A yaw of 0 looks straight ahead, along negative z. Try three yaws:

| Yaw | In degrees | `aim` |
| --- | ---------- | ----- |
| 0 | 0 | (0, 0, -1) |
| 0.2 | 11.5 | (0.1987, 0, -0.9801) |
| 0.5 | 28.6 | (0.4794, 0, -0.8776) |

### Step 5: the dot product, three times

**Yaw 0: looking straight ahead.**

```
   unit . aim  =  0.5138 x 0  +  -0.0514 x 0  +  -0.8564 x -1
               =  0 + 0 + 0.8564
               =  0.8564
```

0.8564 is not more than 0.95. **A miss.** The drone is 31 degrees to your right.

**Yaw 0.2: turned a little to the right. The near miss.**

```
   unit . aim  =  0.5138 x 0.1987  +  -0.0514 x 0  +  -0.8564 x -0.9801
               =  0.1021 + 0 + 0.8393
               =  0.9414
```

0.9414 is not more than 0.95. **A miss, by a hair.** The drone is 19.7 degrees from your aim, and the cone ends at 18.2. One and a half degrees more and it would have counted.

**Yaw 0.5: turned almost onto the drone. The hit.**

```
   unit . aim  =  0.5138 x 0.4794  +  -0.0514 x 0  +  -0.8564 x -0.8776
               =  0.2463 + 0 + 0.7516
               =  0.9979
```

0.9979 is more than 0.95. **A hit.** The drone is 3.7 degrees from your aim.

### Check it against the program

A test copy of this week's program printed the same three dot products on its first frame, before any drone had moved:

| Yaw | Dot by hand | Dot printed by the program | In the cone? |
| --- | ----------- | -------------------------- | ------------ |
| 0 | 0.8564 | 0.8564 | no |
| 0.2 | 0.9414 | 0.9414 | no |
| 0.5 | 0.9979 | 0.9979 | yes |

Your pencil and the game agree to four decimal places.

### The same frame, all eight drones

The dot product does not care about walls. So the program can print it for every drone in the level. Here is the full printout for a yaw of 0.5, still on the first frame. The last column is the answer of the wall test you are about to meet in Part 6:

| Drone | Room | Distance | Dot | Angle from aim | In the cone? | Wall in the way? |
| ----- | ---- | -------- | --- | -------------- | ------------ | ---------------- |
| 0 | A | 5.84 m | 0.5052 | 59.7 degrees | out | no |
| 1 | A | 5.84 m | 0.9979 | 3.8 degrees | **in the cone** | no |
| 2 | B | 12.86 m | 0.7413 | 42.2 degrees | out | yes |
| 3 | B | 12.86 m | 0.9650 | 15.2 degrees | **in the cone** | yes |
| 4 | C | 15.70 m | 0.9886 | 8.7 degrees | **in the cone** | yes |
| 5 | C | 19.91 m | 0.9240 | 22.5 degrees | out | yes |
| 6 | D | 12.86 m | 0.6708 | 47.9 degrees | out | yes |
| 7 | D | 12.86 m | 0.2613 | 74.9 degrees | out | yes |

> **Stop and predict:** three drones are in the cone: 1, 3 and 4. You click once. Which drone is destroyed, and how many are left?

Drone 1, and seven are left. Drones 3 and 4 are in the cone, but they are in other rooms, behind walls. A shot cannot reach them. The next part shows how the program knows that.

---

## Part 6: Walls, Shut Doors and the Nearest Drone

### What does "can I hit it?" still need?

`drone_in_cone` reads three things: the drone's position, your position, and your aim. It never looks at the level. Stand at the start, look straight ahead at the shut door to room B, and test:

| Drone | Room | Distance | Dot | Cone says |
| ----- | ---- | -------- | --- | --------- |
| 0 | A | 5.84 m | 0.8564 | out |
| 1 | A | 5.84 m | 0.8564 | out |
| 2 | B | 12.86 m | 0.9721 | **in the cone** |
| 3 | B | 12.86 m | 0.9721 | **in the cone** |

Drones 2 and 3 are in the cone, but a wall stands between you and each of them. A shot must not destroy them. You have **line of sight** to something when nothing solid lies on the straight line between you and it. A shot needs both: the cone **and** line of sight.

### A line and a box, seen from above

The walls and doors are already boxes on the floor: `world.c` has had its list since Week 14, and `door.c` makes a box for each shut door. So the question becomes: **does the straight line from my eye to the drone pass through this box?** A straight line with two ends is called a **segment**.

Name each point of the segment by a fraction `t`: `t = 0` is you, `t = 1` is the drone, and `t = 0.5` is halfway. Here is your line to drone 2, and the wall between rooms A and B:

```
   top view (x to the right, z down the page)          t along the line

   * drone 2 at (-3, -12.5)                              1.00
    \
     \                                                    |
   +--\----------------------+              +------       |
   |   \      the wall       |   doorway    |     z = -6.5    0.52  gets out
   |    \                    |              |
   +-----\-------------------+              +------ z = -6    0.48  gets in
         :\
         : \                                               |
   x = -6       x = -1.125   o you at (0, 0)             0.00
```

The wall is the box with `x` from -6 to -1.125 and `z` from -6.5 to -6. Look at one axis at a time.

- On the **x** axis, the line is between the wall's left and right edges for one stretch of `t`.
- On the **z** axis, it is between the wall's front and back edges for another stretch of `t`.
- The line is inside the **box** only while it is inside **both** at once.

So start with the whole line, `t` from 0 to 1. Cut it down to the x stretch. Cut what is left down to the z stretch. If anything remains, the line goes through the box. The strip of floor between two opposite edges is often called a **slab**, so this is known as the **slab test**.

### The numbers, by hand

Where does the line reach an edge? Its x starts at `from.x` and changes by `step` = `to.x - from.x` over the whole line. So it reaches `x = edge` when `t = (edge - start) / step`.

**The x axis.** `start` = 0, `step` = -3 - 0 = -3, the edges are -6 and -1.125:

```
   a = (-6     - 0) / -3   =  2
   b = (-1.125 - 0) / -3   =  0.375

   inside on x for t from 0.375 to 2
   what is left of 0 .. 1:          enter = 0.375,  leave = 1
```

**The z axis.** `start` = 0, `step` = -12.5, the edges are -6.5 and -6:

```
   a = (-6.5 - 0) / -12.5  =  0.52
   b = (-6   - 0) / -12.5  =  0.48

   inside on z for t from 0.48 to 0.52
   what is left of 0.375 .. 1:      enter = 0.48,   leave = 0.52
```

0.48 is not past 0.52, so something is left. **The line goes through the wall.**

Now the other wall between A and B, the one to the right of the doorway: `x` from 1.125 to 6.

```
   a = (1.125 - 0) / -3   =  -0.375
   b = (6     - 0) / -3   =  -2

   inside on x for t from -2 to -0.375: all of it is behind you
   what is left of 0 .. 1:          enter = 0,  leave = -0.375
```

`enter` is past `leave`. Nothing is left, so the line misses this box, and there is no need to look at z at all.

### `box_clip` and `box_crosses`

`box.h` gains one public function:

```c
/**
 * @brief Test whether a straight line on the floor passes through the box.
 * @param box The box.
 * @param from One end of the line; only X and Z count.
 * @param to The other end.
 * @return One if the line goes through the box, else zero.
 */
int box_crosses(Box box, Vector3 from, Vector3 to);
```

And `box.c` gains it, with one private helper:

```c
/**
 * @brief Narrow the part of a line that lies between two edges on one axis.
 * @param start Where the line begins on this axis.
 * @param step How far the line goes on this axis.
 * @param lo The low edge.
 * @param hi The high edge.
 * @param enter The fraction of the line where it gets inside; may rise.
 * @param leave The fraction where it gets out again; may fall.
 * @return One while some of the line is still inside, else zero.
 */
static int box_clip(float start, float step, float lo, float hi, float *enter, float *leave)
{
    float a = (lo - start) / step, b = (hi - start) / step;
    *enter = fmaxf(*enter, fminf(a, b));
    *leave = fminf(*leave, fmaxf(a, b));
    return *enter <= *leave;
}

int box_crosses(Box box, Vector3 from, Vector3 to)
{
    float enter = 0.0f, leave = 1.0f;
    return box_clip(from.x, to.x - from.x, box.min_x, box.max_x, &enter, &leave) &&
           box_clip(from.z, to.z - from.z, box.min_z, box.max_z, &enter, &leave);
}
```

**Breaking it down**

| Line | What it does |
| ---- | ------------ |
| `static int box_clip(float start, float step, float lo, float hi, float *enter, float *leave)` | Cuts the line down to one axis. `enter` and `leave` are pointers, because the function must **change** the caller's two numbers. |
| `float a = (lo - start) / step, b = (hi - start) / step;` | The two fractions where the line reaches the two edges. |
| `*enter = fmaxf(*enter, fminf(a, b));` | `fminf(a, b)` is where it gets in: the smaller one, whichever way the line runs. `fmaxf` keeps the **later** of that and what we had. |
| `*leave = fminf(*leave, fmaxf(a, b));` | The same for getting out: keep the **earlier**. |
| `return *enter <= *leave;` | 1 while some of the line is still inside, else 0. |
| `int box_crosses(Box box, Vector3 from, Vector3 to)` | The public test. |
| `float enter = 0.0f, leave = 1.0f;` | Start with the whole line: from you to the drone, and no further. |
| `return box_clip(from.x, ...) && box_clip(from.z, ...);` | Cut by x, then by z. `&&` skips the z cut if the x cut already left nothing. Y is never used: this is a test on the floor plan. |

> **Watch out:** what if `step` is 0, a line that runs exactly along z? On your Mac a `float` divided by zero gives **infinity**, plus or minus, not a crash. If `start` lies between the two edges, `a` and `b` are one of each, and they cut nothing away. If it lies outside, both have the same sign, `enter` ends up past `leave`, and the answer is "miss". Both answers are right.

### `world_blocks`: which boxes stop a shot?

Not every box should. You can see over a crate, so you can shoot over it. The walls come first in `WORLD_BOXES`, eleven of them, so `world.c` gives that number a name:

```c
/** How many boxes at the front of the list are walls, too tall to shoot over. */
#define WORLD_WALL_COUNT 11

int world_blocks(Vector3 from, Vector3 to)
{
    for (int i = 0; i < WORLD_WALL_COUNT; i++) {
        if (box_crosses(WORLD_BOXES[i], from, to)) return 1;
    }
    return 0;
}
```

| Line | What it does |
| ---- | ------------ |
| `#define WORLD_WALL_COUNT 11` | The first 11 boxes are walls: 4 outer and 7 inner runs. The crates and pedestals come after them. |
| `for (int i = 0; i < WORLD_WALL_COUNT; i++) {` | Walk only the walls. |
| `if (box_crosses(WORLD_BOXES[i], from, to)) return 1;` | One wall in the way is enough. |
| `return 0;` | No wall in the way. |

`world.h` declares it so that `drone.c` can call it:

```c
/**
 * @brief Test whether a wall stands between two points.
 * @param from One point.
 * @param to The other point.
 * @return One if a wall is in the way, else zero.
 */
int world_blocks(Vector3 from, Vector3 to);
```

### `doors_block`: a shut door stops a shot too

```c
int doors_block(const Door doors[], int count, Vector3 from, Vector3 to)
{
    for (int i = 0; i < count; i++) {
        if (doors[i].open < 0.5f && box_crosses(door_box(doors[i]), from, to)) return 1;
    }
    return 0;
}
```

| Line | What it does |
| ---- | ------------ |
| `for (int i = 0; i < count; i++) {` | Walk the four doors. |
| `if (doors[i].open < 0.5f && box_crosses(door_box(doors[i]), from, to)) return 1;` | The same rule as `doors_collide`: a door less than half open is solid. If the line passes through its box, the shot is stopped. |
| `return 0;` | Every door the line meets is open enough. |

`door.h` declares it, with `const Door` because it only looks:

```c
/**
 * @brief Test whether a shut door stands between two points.
 * @param doors The doors.
 * @param count How many doors there are.
 * @param from One point.
 * @param to The other point.
 * @return One if a shut door is in the way, else zero.
 */
int doors_block(const Door doors[], int count, Vector3 from, Vector3 to);
```

So the same rule holds for feet and for shots: what you cannot walk through, you cannot shoot through, except the low things you can shoot over.

### `drone_in_sight`

`drone.c` puts the three questions together:

```c
static int drone_in_sight(const Drone *drone, const Door doors[], int door_count, Vector3 from,
                          Vector3 aim)
{
    if (!drone->alive || !drone_in_cone(drone, from, aim)) return 0;
    return !world_blocks(from, drone->pos) && !doors_block(doors, door_count, from, drone->pos);
}
```

| Line | What it does |
| ---- | ------------ |
| `static int drone_in_sight(const Drone *drone, const Door doors[], int door_count, Vector3 from, Vector3 aim)` | One drone, the doors, and the shot: where it starts and where it points. |
| `if (!drone->alive \|\| !drone_in_cone(drone, from, aim)) return 0;` | Destroyed, or not aimed at: no. These are the cheap tests, so they go first. |
| `return !world_blocks(from, drone->pos) && !doors_block(doors, door_count, from, drone->pos);` | In sight only if **no** wall **and** no shut door crosses the line from the eye to the drone. |

### `drones_shoot`: the nearest one

One shot destroys one drone. If two are in sight, it should be the one in front. Here is the declaration in `drone.h`:

```c
/**
 * @brief Destroy the nearest living drone in the aim cone that no wall or
 *        shut door hides.
 * @param drones The drones.
 * @param count How many drones there are.
 * @param doors The doors, which stop a shot while shut.
 * @param door_count How many doors there are.
 * @param from Where the shot starts, in world space.
 * @param aim The unit direction the player is aiming.
 * @return The index of the drone destroyed, or -1 if none was hit.
 */
int drones_shoot(Drone drones[], int count, const Door doors[], int door_count, Vector3 from,
                 Vector3 aim);
```

And the body in `drone.c`:

```c
int drones_shoot(Drone drones[], int count, const Door doors[], int door_count, Vector3 from,
                 Vector3 aim)
{
    int best = -1;
    for (int i = 0; i < count; i++) {
        if (!drone_in_sight(&drones[i], doors, door_count, from, aim)) continue;
        if (best < 0 || Vector3Distance(from, drones[i].pos) < Vector3Distance(from, drones[best].pos))
            best = i;
    }
    if (best >= 0) drones[best].alive = 0;
    return best;
}
```

| Line | What it does |
| ---- | ------------ |
| `int best = -1;` | The nearest drone in sight so far. -1 means "none yet", as in `door_nearest` in Week 20. |
| `for (int i = 0; i < count; i++) {` | Look at **every** drone. |
| `if (!drone_in_sight(&drones[i], doors, door_count, from, aim)) continue;` | `continue` means "go on to the next drone". |
| `if (best < 0 \|\| Vector3Distance(from, drones[i].pos) < Vector3Distance(from, drones[best].pos))` | Take this one if it is the first found, or nearer than the best so far. `best < 0` comes first, so `drones[-1]` is never read. |
| `best = i;` | Remember it. |
| `if (best >= 0) drones[best].alive = 0;` | Only after the loop: destroy the winner, if there is one. |
| `return best;` | Its index, or -1 for a miss. |

From now on `game_draw_drones` skips a destroyed drone, `drones_update` skips it, and `drones_alive` no longer counts it.

```
   top view: two drones in sight, one shot

        2                    3              you
        *                    *               o ---> aim
        |<------- 8.01 m ----|--- 2.02 m ----|

        3 is destroyed. 2 must wait for the next shot.
```

### What the test still ignores

| What the test ignores | What that means when you play |
| --------------------- | ----------------------------- |
| Crates and pedestals | You can shoot over them, even when one hides most of the drone. |
| Height | The wall test looks at the floor plan only. In this level every wall reaches the ceiling, so nothing is lost. |
| More than one drone | One shot, one drone, however many are in sight. |
| The drone's size | Only the drone's **center point** is tested. Very close up, a drone's body can fill the middle of your screen while its center is just outside the cone. In a doorway, a drone whose center is behind the wall is safe even if a rotor shows. |
| Distance inside the range | A drone at 15.9 m is hit exactly as surely as one at 2 m. A drone at 16.1 m cannot be hit at all. |

These are **choices**, and you should be able to defend them or change them. A test like this, which follows a straight line and asks what it touches, is called a **raycast**.

> **Look deeper:** walking is different from shooting. `world_collide` pushes a circle out of **all** the boxes, crates included, because you cannot walk through a crate.

---

## Part 7: The Kick and the Flash

A shot you cannot see or feel is no fun. Two small effects sell it, and both are driven by the two timers you already have.

### What is recoil?

**Recoil** is the backward kick of a gun when it fires. In this game the gun model is pulled back toward your eye at the moment of the shot, and then slides forward again.

Last week, in `game_gun_pos`, the distance from your eye to the gun was a fixed number:

```c
    float reach = 0.42f;
```

This week that one line becomes:

```c
    float reach = 0.42f - game->weapon.cooldown * 0.06f;
```

That is the whole recoil. Read what it does with the cooldown timer:

| Moment | `cooldown` | `cooldown * 0.06` | `reach` |
| ------ | ---------- | ----------------- | ------- |
| Gun at rest | 0 | 0 | 0.42 m |
| The frame of the shot | 0.55 | 0.033 | 0.387 m |
| Halfway through the cooldown | 0.275 | 0.0165 | 0.4035 m |
| Cooldown over | 0 | 0 | 0.42 m |

The gun jumps back 0.033 m, which is 3.3 cm, in one frame. Then, as the cooldown counts down, it slides forward again at a steady speed and arrives exactly as the gun becomes ready. You get a kick and a visible "reloading" motion from one subtraction and one multiplication. No new variable was needed. The timer that says **when you may fire** also says **where the gun is**.

Here is the real `reach` on real frames, printed by this week's program:

| Frame | `cooldown` | `reach` |
| ----- | ---------- | ------- |
| 0 (the shot) | 0.5500 | 0.3870 |
| 1 | 0.5331 | 0.3880 |
| 2 | 0.5162 | 0.3890 |
| 10 | 0.3807 | 0.3972 |
| 20 | 0.2125 | 0.4073 |
| 32 | 0.0099 | 0.4194 |
| 33 | 0.0000 | 0.4200 |

This is why the clamp in `weapon_lower` matters. If the cooldown were allowed to fall to -60, `reach` would be 0.42 + 3.6, and the gun would float four meters in front of you.

> **Look deeper:** `game_gun_place` did not change at all. It still builds the same matrix from the forward direction and a point. It simply receives a point that is a little closer to the eye.

### What is the flash?

While the `muzzle` timer is above zero, the game draws two small glowing balls at the end of the barrel:

```c
static void game_gun_flash(Vector3 tip)
{
    // The core first: the see-through glow drawn after it blends over it.
    DrawSphere(tip, 0.05f, (Color){ 255, 245, 200, 255 });
    DrawSphere(tip, 0.09f, (Color){ 255, 180, 60, 150 });
}
```

`DrawSphere` is a raylib function that draws a ball. It takes the center, the radius in meters, and a color.

| Line | Radius | Color (red, green, blue, alpha) | What it is |
| ---- | ------ | ------------------------------- | ---------- |
| First `DrawSphere` | 0.05 m | 255, 245, 200, 255 | A solid, pale yellow core |
| Second `DrawSphere` | 0.09 m | 255, 180, 60, 150 | A bigger, see-through orange glow at the same center |

The last number of a color is its **alpha**: how solid it is, from 0 (invisible) to 255 (nothing shows through). Drawing a see-through color over what is already on the screen mixes the two, and this is called **blending**. The new color counts for alpha / 255 of the result, and the old one for the rest.

> **Stop and predict:** the small ball is **inside** the big one. Will you see it, and what color will the middle be?

You see it. The core is drawn first, so its pale color is already on the screen when the glow is drawn. The front of the glow is nearer to your eye, so it passes the **depth test** and is blended over the core. The glow counts for 150 / 255 = 0.588 of the mix:

| Channel | Glow x 0.588 | Core x 0.412 | Middle of the flash |
| ------- | ------------ | ------------ | ------------------- |
| Red | 255 x 0.588 = 150.0 | 255 x 0.412 = 105.0 | 255 |
| Green | 180 x 0.588 = 105.9 | 245 x 0.412 = 100.9 | 207 |
| Blue | 60 x 0.588 = 35.3 | 200 x 0.412 = 82.4 | 118 |

The middle of the flash in Figure 2 measures exactly (255, 207, 118). Around the core, the same glow is blended over the room, so you see the wall or floor faintly through an orange ring.

The order matters. A ball drawn with the depth test on also writes down how far away it is. If the glow were drawn first, the core behind its front surface would fail the depth test and never be drawn.

The gun is drawn before the flash, also with the depth test on. Where the barrel is nearer than the balls, it covers them, as a real barrel would stand in front of part of its flame. A wall never hides the flash, because `game_draw_viewmodel` clears the depth of the whole scene before it draws the gun.

The flash is also not lit by the room. `DrawSphere` uses raylib's plain shader, not the level's lighting shader, so no lamp or shadow changes these colors.

### Where is the end of the barrel?

```c
    if (game->weapon.muzzle > 0.0f) game_gun_flash(Vector3Add(p, Vector3Scale(f, 0.74f)));
```

`p` is the point the gun hangs at and `f` is the forward direction. `Vector3Scale(f, 0.74f)` is an arrow 0.74 m long pointing forward. Adding it to `p` gives a point 0.74 m in front of the gun's own origin, which is where the barrel ends on screen. Because `p` is pulled back by the recoil, the flash is pulled back with the gun.

### How long does the flash last?

`WEAPON_MUZZLE` is 0.06 seconds. One frame is about 0.0167 seconds. You saw the answer in the table in Part 2: the flash is drawn on **four** frames.

> **Watch out:** the comment above `game_gun_flash` says "for one frame". That is not quite what the numbers do. At 60 frames a second, 0.06 seconds covers four drawn frames. Trust the arithmetic over the comment, here and in every program you ever read.

---

## Part 8: Wiring the Shot into the Game

### How do you read a mouse click?

raylib has the same pair of functions for the mouse that it has for keys:

| Function | True when |
| -------- | --------- |
| `IsMouseButtonPressed(button)` | Only on the **one frame** when the button goes down |
| `IsMouseButtonDown(button)` | On **every frame** the button is held |

`MOUSE_BUTTON_LEFT` names the left button. This week uses `IsMouseButtonPressed`, for the same reason Week 20 used `IsKeyPressed` for the E key: one click should be one shot.

> **Try it:** in an exercise below you will swap it for `IsMouseButtonDown`. The cooldown still limits the gun to one shot every 0.55 seconds, so holding the button gives you an automatic shotgun.

### Where does the shot go in a frame?

```
   +--------------------------- one frame ----------------------------+
   |  UPDATE                                                          |
   |    game_move          turn, walk, collide, slide doors, steps    |
   |    game_use           E: doors and the exit                      |
   |    game_pickups       collect a piece                            |
   |    game_combat                                                   |
   |      weapon_tick      lower the two timers               NEW     |
   |      drones_update    fly the drones                             |
   |      game_fire        click? ready? shoot, sound, test   NEW     |
   |  DRAW                                                            |
   |    level, doors, pieces, exit, drones                            |
   |    game_draw_viewmodel                                           |
   |      game_draw_gun    the gun, pulled back by the recoil CHANGED |
   |      game_gun_flash   two spheres while muzzle > 0       NEW     |
   |    game_crosshair     the mark in the middle             NEW     |
   |    HUD text                                                      |
   +------------------------------------------------------------------+
```

A **crosshair** is the small mark in the middle of the screen that shows where you are aiming.

The files `player`, `item` and `sfx` (each a `.h` and a `.c`) are in this week's folder exactly as you left them. `box`, `world`, `door` and `drone` gained only what you read in Part 6. `weapon.h` and `weapon.c` are new this week, and you read them in Part 2. The three files below tie everything together. In `game.c` every function that is new or changed this week is marked in the walk-through that follows it.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 27: the level, the doors, the pieces,
 *       the exit, the sounds, the drones and a shotgun that fires.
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
#include "weapon.h"

/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;            // Where the player is and the way they face.
    Door doors[DOOR_MAX];     // The sliding doors in the doorways.
    int door_count;           // How many doors are in use.
    Item items[ITEM_MAX];     // The inventory pieces to gather.
    int item_count;           // How many pieces are in use.
    Drone drones[DRONE_MAX];  // The hunter drones chasing the player.
    int drone_count;          // How many drones are in use.
    Weapon weapon;            // The shotgun's fire and flash timers.
    Model door_model;         // The textured sliding blast-door leaf.
    Model item_model;         // The textured inventory gear.
    Model exit_model;         // The textured exit pillar, tinted by state.
    Model drone;              // The textured hunter-drone body.
    Model rotor;              // The textured rotor, drawn on each motor.
    Model gun;                // The textured first-person shotgun.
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
| `#include "door.h"`, `"drone.h"`, `"item.h"`, `"player.h"`, `"sfx.h"` | The struct below holds one or more of each of these types. |
| `#include "weapon.h"` | **New.** The struct now holds a `Weapon`. |
| `Player player;` | The player: a position, a yaw and a pitch. |
| `Door doors[DOOR_MAX];` and `int door_count;` | The four sliding doors. |
| `Item items[ITEM_MAX];` and `int item_count;` | The three pieces to gather. |
| `Drone drones[DRONE_MAX];` and `int drone_count;` | The eight drones. |
| `Weapon weapon;` | **New.** The shotgun's two timers. Eight bytes: two `float` values. |
| `Model door_model;`, `item_model`, `exit_model`, `drone`, `rotor`, `gun` | The six loaded models. `gun` came last week. |
| `Sfx sfx;` | The sounds. `sfx.shotgun` has been loaded since Week 23 and is played for the first time this week. |
| `int won;` | 1 once the exit has been reached. |
| `float step_walked;` | Meters walked since the last footstep sound. |
| `game_start`, `game_run`, `game_stop` | The three public functions. `main` calls only these. |

There is one gun model and one set of timers, because there is one gun. Compare the drones: one model, but eight `Drone` structs, because there are eight drones.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 27: the level, the doors, the pieces,
 *       the exit, the sounds, the drones and a shotgun that fires.
 * Created: 2026-12-30
 */

#include "game.h"

#include "world.h"

#include <raymath.h>
#include <rlgl.h>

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
    InitWindow(1600, 900, "C From Zero - Week 27: Shooting");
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
 * @brief Load the door, gear, exit, drone, rotor and gun models, each textured.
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
    game->gun = game_prop_model("assets/gun.glb");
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
 * @brief Put the player, doors, inventory, drones and gun back to the start.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    drones_init(game->drones, &game->drone_count);
    weapon_init(&game->weapon);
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
 * @brief On a left click, fire the shotgun and destroy a drone in the cone.
 * @param game The game to fire in.
 * @return Nothing.
 */
static void game_fire(Game *game)
{
    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
    weapon_shoot(&game->weapon);
    PlaySound(game->sfx.shotgun);
    Vector3 aim = player_forward(&game->player);
    drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,
                 game->player.position, aim);
}

/**
 * @brief Tick the gun, fly the drones, then fire.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_combat(Game *game, float dt)
{
    weapon_tick(&game->weapon, dt);
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
    game_fire(game);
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

/** Hang the textured shotgun off the camera; defined below. */
static void game_draw_gun(Game *game);

/**
 * @brief Clear only the depth, then draw the shotgun over the finished scene.
 *        The gun never clips into walls, and its own near parts still hide
 *        its far parts.
 * @param game The game to read the weapon and camera from.
 * @return Nothing.
 */
static void game_draw_viewmodel(Game *game)
{
    rlDrawRenderBatchActive();
    rlColorMask(false, false, false, false);
    rlClearScreenBuffers();  // colour is masked, so only the depth is cleared
    rlColorMask(true, true, true, true);
    game_draw_gun(game);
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
    if (!game->won) game_draw_viewmodel(game);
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
    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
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
 * @brief Orient and place the gun model from the camera's forward axis.
 * @param gun The gun model whose transform to set.
 * @param f The camera's forward axis; the barrel points this way.
 * @param p Where to hang the gun, in world space.
 * @return Nothing.
 */
static void game_gun_place(Model *gun, Vector3 f, Vector3 p)
{
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
    float s = 0.85f;
    Matrix m = { r.x * s, u.x * s, -f.x * s, p.x, r.y * s, u.y * s, -f.y * s, p.y,
                 r.z * s, u.z * s, -f.z * s, p.z, 0.0f, 0.0f, 0.0f, 1.0f };
    gun->transform = m;
}

/**
 * @brief Work out where to hang the gun: forward, right and down from the eye.
 * @param game The game whose player and weapon drive the placement.
 * @param f The camera's forward axis.
 * @return The world-space point to place the gun at.
 */
static Vector3 game_gun_pos(Game *game, Vector3 f)
{
    Camera3D cam = player_camera(&game->player);
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
    float reach = 0.42f - game->weapon.cooldown * 0.06f;
    Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));
    p = Vector3Add(p, Vector3Scale(r, 0.16f));
    return Vector3Add(p, Vector3Scale(u, -0.22f));
}

/**
 * @brief Flash a bright ball at the muzzle for one frame after firing.
 * @param tip Where the end of the barrel is, in world space.
 * @return Nothing.
 */
static void game_gun_flash(Vector3 tip)
{
    // The core first: the see-through glow drawn after it blends over it.
    DrawSphere(tip, 0.05f, (Color){ 255, 245, 200, 255 });
    DrawSphere(tip, 0.09f, (Color){ 255, 180, 60, 150 });
}

/**
 * @brief Draw the first-person shotgun, hung off the camera and kicking back.
 * @param game The game whose weapon to draw.
 * @return Nothing.
 */
static void game_draw_gun(Game *game)
{
    Vector3 f = player_forward(&game->player);
    Vector3 p = game_gun_pos(game, f);
    game_gun_place(&game->gun, f, p);
    DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);
    if (game->weapon.muzzle > 0.0f) game_gun_flash(Vector3Add(p, Vector3Scale(f, 0.74f)));
}

/**
 * @brief Draw the screen overlay: the crosshair while playing, then the HUD.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    if (!game->won) game_crosshair();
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
    UnloadModel(game->gun);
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

Each function is named in bold, in the order it appears in the file. Functions that are new or changed this week say so.

**The includes and the four constants**

`game.h` first, then `world.h` for the level. `raymath.h` gives the vector functions such as `Vector3Add`. `rlgl.h` gives the low-level drawing switches the viewmodel needs. `EXIT_SPOT` is where the exit pillar stands, `FRAME_MAX` is the longest step one frame may take (0.05 seconds, from Week 25), `EXIT_RANGE` is how near you must be to use the exit, and `STEP_STRIDE` is how far you walk between footstep sounds. None of this changed this week.

**`game_open_window`**

| Line | What it does |
| ---- | ------------ |
| `SetConfigFlags(FLAG_MSAA_4X_HINT);` | Asks for smoother edges, before the window opens. |
| `InitWindow(1600, 900, "C From Zero - Week 27: Shooting");` | Opens the window. Only the title changed. |
| `SetTargetFPS(60);` | Asks for 60 frames a second, so `dt` is near 1/60. |
| `DisableCursor();` | Hides the pointer and keeps it in the window. This matters more than ever now: with the pointer free, a click could land outside the window. |

**`game_crisp_tex`, `game_crisp`, `game_prop_model`**

Unchanged since Week 20. `game_crisp_tex` leaves at once if a texture slot is empty (`id == 0`), and otherwise makes mipmaps and picks the sharpest filter. `game_crisp` hands every one of the 12 texture slots of every material to it. `game_prop_model` loads a `.glb` file, sharpens it, gives every material the level's shader, calls `world_mute_metal` so that only true metals shine (Week 19), and returns the model.

**`game_make_models`**

Six lines, six models: the door, the gear, the exit pillar, the drone body, the rotor and the gun. Unchanged since last week.

**`game_reset_state`**

Sets `won` to 0 and `step_walked` to 0. Unchanged.

**`game_reset`** (changed)

| Line | What it does |
| ---- | ------------ |
| `player_init(&game->player);` | Put the player at the start. |
| `doors_init(game->doors, &game->door_count);` | Fill the doors, all shut. |
| `items_init(game->items, &game->item_count);` | Fill the pieces, none taken. |
| `drones_init(game->drones, &game->drone_count);` | Fill the drones, all alive. |
| `weapon_init(&game->weapon);` | **New.** Zero both timers: ready to fire, no flash. |
| `game_reset_state(game);` | Clear the win flag and the step counter. |

`&game->weapon` is the address of the `Weapon` inside the `Game`, so `weapon_init` sets the real timers and not a copy. Leave this line out and the gun starts the game with two unknown numbers in it.

**`game_footsteps`**

Adds the distance moved this frame to `step_walked`. If that is still less than one stride, it leaves. Otherwise it sets the count back to 0 and plays the step sound. Unchanged.

**`game_move`**

Remembers where the player `was`, turns and walks them, pushes them out of walls and shut doors, slides the doors, and hands the distance actually moved to `game_footsteps`. Unchanged.

**`game_try_exit`**

If the player is further than `EXIT_RANGE` from the exit, it leaves. If not every piece is taken, it plays the "locked" sound and leaves. Otherwise it sets `won` to 1 and plays the win sound. Unchanged.

**`game_use`**

If E was not pressed this frame, it leaves. If a door was in reach it was toggled, so play the door sound and leave. Otherwise try the exit. Unchanged.

**`game_pickups`**

If `items_collect` took a piece this frame, play the pickup sound. Unchanged.

**`game_fire`** (new)

This is the function the whole week leads to. Five statements:

```c
    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
```

The gate. Read it as: "if the button was **not** pressed this frame, **or** the gun is **not** ready, leave now." Only when both are true does the function go on. The `||` stops as soon as it knows the answer: on a frame with no click, `weapon_ready` is not even called. That early stop has a name, **short-circuit**. This one line is where a click during the cooldown is thrown away.

```c
    weapon_shoot(&game->weapon);
```

Start the two timers. From this instant `weapon_ready` returns 0, the gun is drawn pulled back, and the flash is on.

```c
    PlaySound(game->sfx.shotgun);
```

The bang. `PlaySound` starts the sound and returns at once; it does not wait for the sound to end. The sound plays whether or not you hit anything. A gun is loud even when you miss.

```c
    Vector3 aim = player_forward(&game->player);
```

The unit vector of where you are looking, with yaw **and** pitch. So aiming up or down counts too: the cone is a true 3D cone, not a flat slice.

```c
    drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,
                 game->player.position, aim);
```

The test, one call on two lines. The doors go in as well, because a shut one stops the shot. `game->player.position` is the eye, since its Y is the eye height of 1.7 m. That becomes `from`. If a drone is in the cone and in sight, the nearest such drone has its `alive` set to 0 inside this call. The function hands back the drone's index, or -1. This week nothing needs that answer, so it is not stored, just as `game_use` ignored the answer of `door_toggle_near` in Week 20.

Notice the order: the timers and the sound come **before** the test. A missed shot still costs you the full cooldown.

> **Look deeper:** in the finished game `game_fire` keeps that index. It ends `int hit = drones_shoot(...);` and then `if (hit >= 0) game_kill_drone(game, hit);`. `game_kill_drone` is a three-line function that starts a fire blast where the drone was, plays the explosion sound and adds 100 points to the score. The blast and its sound are Week 28. The score is Week 29. This week a destroyed drone simply vanishes, and all of that work happens inside `drones_shoot`.

**`game_combat`** (changed)

| Line | What it does |
| ---- | ------------ |
| `weapon_tick(&game->weapon, dt);` | **New.** Lower the cooldown and the flash timer by this frame's time. |
| `drones_update(...)` | Fly every living drone a step toward the player. Unchanged. |
| `game_fire(game);` | **New.** Fire if there was a click and the gun is ready. |

The order is on purpose. The tick comes **first** and the shot comes **last**. So on the frame you fire, the timers are set to their full values after the tick has already run, and the frame is drawn with `cooldown` at 0.55 and `muzzle` at 0.06 exactly. That is frame 0 in the table in Part 2. If the tick came after the shot, the first drawn frame would already have lost a frame's worth of flash.

**`game_update`**

If the game is won, leave: nothing moves and the gun cannot fire. Otherwise move, use, pick up, then combat. Unchanged.

**`game_draw_door`, `game_draw_doors`, `game_draw_item`, `game_draw_items`, `game_draw_exit`**

Unchanged. Each door is drawn at its slid position, turned 90 degrees if its wall runs along Z. Each piece that is not taken is drawn as a gear that spins 60 degrees a second. The exit pillar is tinted green when every piece is taken and red when not.

**`game_draw_rotor`, `game_draw_drone`, `game_draw_drones`, `game_draw_combat`**

Unchanged. `game_draw_drones` draws a drone only `if (game->drones[i].alive)`. That `if` has been there since Week 25, and until now it was always true. This week it finally matters: the frame after `drones_shoot` sets `alive` to 0, the drone is simply not drawn.

**The line `static void game_draw_gun(Game *game);`**

A declaration with no body. `game_draw_viewmodel` calls `game_draw_gun`, but `game_draw_gun` is written further down the file. This line tells the compiler the function exists, so the call compiles. From last week.

**`game_draw_viewmodel`**

Unchanged since last week. `rlDrawRenderBatchActive()` sends everything drawn so far to the graphics card. `rlColorMask(false, false, false, false)` stops any colour from being written, `rlClearScreenBuffers()` then wipes only the depth, and `rlColorMask(true, true, true, true)` lets colour through again. The gun is drawn last, with the depth test on, over a scene that no longer has any depth to hide it.

**`game_draw_world`**

Draws the level, doors, pieces, exit and drones, then the viewmodel if the game is not won. Unchanged.

**`game_hud_win`**

Measures the text "YOU WIN" at size 80 and draws it centered in green. Unchanged.

**`game_hud_play`** (changed)

`have` is the number of pieces taken and `left` is the number of drones still alive. The first `DrawText` shows both. Until this week the drone count always read 8. Now it is your score: watch it fall. The second `DrawText` is the help line, and it gained three words: "click to shoot".

**`game_hud_end`**

Draws the win message if the game is won, and the playing HUD if not. Unchanged.

**`game_crosshair`** (back again; you last had one in Week 18)

```c
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
```

One line that makes two `int` variables, separated by a comma. `cx` and `cy` are the pixel at the center of the screen: 800 and 450 in a 1600 by 900 window.

```c
    Color c = (Color){ 240, 240, 240, 230 };
```

Nearly white. The fourth number is the **alpha**: how solid the color is, from 0 (invisible) to 255 (solid). 230 lets a little of the scene show through.

```c
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
```

`DrawLine` takes a start pixel (x, y), an end pixel (x, y) and a color. These are four short strokes: left, right, up and down. Each runs from 13 pixels out to 5 pixels out, so there is a gap in the middle.

```c
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
```

A dot of radius 2 pixels in the exact center. `DrawCircleV` wants its center as a `Vector2` of `float` values, so the two `int` values are cast with `(float)`.

```
              |
              |
        ----  .  ----        the gap keeps the target visible
              |
              |
```

The crosshair marks the **center** of the cone. The cone itself is far bigger than the mark: at 5 m it is 1.64 m in radius. You do not have to put the dot on the drone. You only have to get close.

**`game_gun_place`**

Unchanged since last week. It builds the right-hand direction `r` and the up direction `u` from the forward direction `f`, and fills the gun's transform matrix with them, scaled by 0.85, and with the point `p`.

**`game_gun_pos`** (changed)

Six lines, one of them changed:

| Line | What it does |
| ---- | ------------ |
| `Camera3D cam = player_camera(&game->player);` | The camera, for the eye's position. |
| `Vector3 r = ...` and `Vector3 u = ...` | The right-hand and up directions, as in `game_gun_place`. |
| `float reach = 0.42f - game->weapon.cooldown * 0.06f;` | **Changed.** The recoil from Part 7: up to 0.033 m closer to the eye while the cooldown runs. |
| `Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));` | Start at the eye and go `reach` meters forward. |
| `p = Vector3Add(p, Vector3Scale(r, 0.16f));` | Then 0.16 m to the right. |
| `return Vector3Add(p, Vector3Scale(u, -0.22f));` | Then 0.22 m down, and hand the point back. |

**`game_gun_flash`** (new)

The two spheres from Part 7: a solid pale yellow core with a radius of 0.05 m, then a see-through orange glow with a radius of 0.09 m, both at `tip`.

**`game_draw_gun`** (changed)

| Line | What it does |
| ---- | ------------ |
| `Vector3 f = player_forward(&game->player);` | Where you are looking. |
| `Vector3 p = game_gun_pos(game, f);` | Where the gun hangs, recoil included. |
| `game_gun_place(&game->gun, f, p);` | Set the gun's transform. |
| `DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);` | Draw it. The position is zero and the scale is 1 because the transform already holds both. |
| `if (game->weapon.muzzle > 0.0f) game_gun_flash(...);` | **New.** While the flash timer runs, draw the flash 0.74 m ahead of `p`. |

The flash is drawn after the gun, so it covers the end of the barrel.

**`game_hud`** (changed)

```c
    if (!game->won) game_crosshair();
    game_hud_end(game);
```

The crosshair is drawn only while the game is still being played. Once you have won there is nothing to aim at, and the gun is not drawn either.

**`game_draw`, `game_dt`, `game_frame`, `game_start`, `game_run`, `game_drop_models`, `game_stop`**

Unchanged. `game_draw` builds the camera, clears the screen, draws the 3D world and then the HUD. `game_dt` gives the seconds since the last frame, held to `FRAME_MAX` at most (Week 25), and `game_frame` updates with that and then draws. `game_start` opens the window, loads the level, the sounds and the models, and resets. `game_run` is the loop. `game_drop_models` and `game_stop` give everything back in reverse.

The gun needs nothing new at the start or the end. `weapon_init` is inside `game_reset`, and a `Weapon` is two plain numbers: there is nothing to load and nothing to unload.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 27 game: step into the engine folder for the
 *       assets, open the game, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 27 game: aim and fire at the drones.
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
| `#include "game.h"` | One include brings in everything `main` needs. |
| `Game game;` | The one variable that holds the whole game, the gun's timers included. |
| `ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));` | Step from the program's own folder into `../engine`, so that `assets/gun.glb` and `assets/sounds/shotgun.wav` are found. |
| `game_start(&game);` | Open and load everything. |
| `game_run(&game);` | Run frames until the window closes. |
| `game_stop(&game);` | Unload and close. |
| `return 0;` | End the program with success. |

Only the two comments changed. A whole new feature went into the game and `main` did not grow by a single line.

---

## Part 9: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the game with a shotgun that fires.
#
# BRIEF:
# make        builds shoot, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := shoot

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week
SOURCES := main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c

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
| `PROGRAM := shoot` | The name of the program to build. |
| `CC := cc` | The compiler: Clang, under its usual name. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on every warning, and look for `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs. The `\` joins the two lines into one. |
| `SOURCES := main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c` | Every C file of the week. `weapon.c` is the new one. Leave it out and the linker will say `_weapon_init` is an undefined symbol. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `shoot`. |
| `$(PROGRAM): $(SOURCES)` | `shoot` depends on the ten C files. If any is newer than `shoot`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the target, `shoot`. The line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the game with a shotgun that fires.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, shoot.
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
SOURCES="main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o shoot
echo "Built: shoot"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./shoot
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so it works from anywhere. |
| `SOURCES="..."` | The same ten files as in the `Makefile`, `weapon.c` included. |
| `FRAMEWORKS="..."` | The same list of macOS frameworks. |
| `cc -std=c17 ... -o shoot` | The same compile-and-link command, written out in full. |
| `echo "Built: shoot"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./shoot; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 10: Build and Run It

From the `WEEK027` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o shoot
```

Now run it:

```
./shoot
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** this week added a whole module, `weapon`. Which new file will the loading log name?

None. raylib prints a long log as it loads, and here are the lines that belong to the gun. The start of each folder path is different on every Mac, so it is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../CFZME/WEEK027/../engine
INFO: FILEIO: [assets/sounds/shotgun.wav] File loaded successfully
INFO: WAVE: Data loaded successfully (44100 Hz, 16 bit, 1 channels)
INFO: FILEIO: [assets/gun.glb] File loaded successfully
INFO: MODEL: [assets/gun.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 7
INFO:     > Materials count: 3 (+1 default)
```

| Line | What it proves |
| ---- | -------------- |
| `Working Directory: .../WEEK027/../engine` | The `ChangeDirectory` line in `main.c` ran first. |
| `[assets/sounds/shotgun.wav]` | The sound you will hear on each shot. It has been loaded since Week 23. |
| `[assets/gun.glb]` ... `Meshes count: 7` | The gun model from last week. |

Both files were already being loaded before this week. The `weapon` module loads nothing: it is two `float` values and some subtraction. The best features are sometimes the ones that need no files at all.

Now play:

1. Do not move. Look at the HUD: `Drones: 8`. Click once. You hear the shot and the gun kicks, but the counter still reads `Drones: 8`. Two drones in the next room are in your cone, and the wall protects them. You read how in Part 6.
2. Click as fast as you can. The gun fires about twice a second and no faster.
3. Turn right until a drone is near the crosshair. Click. It is gone, and the counter reads `Drones: 7`.
4. Aim at the ceiling above a drone and click. The gun fires, and the drone is still there. The cone is a real 3D cone.
5. Let the drones come close and clear the room. They cannot hurt you yet. That is Week 29.

---

## Part 11: Watch It Run

The first four pictures were taken from this week's own program. A test copy of it placed the aim and fired by calling the same functions `game_fire` calls, then saved the frame.

![Room A seen from the start, turned to the right. A drone hovers in the middle of the view and the shotgun is at the lower right.](img/WEEK027-FIG01.png)

**Figure 1.** Aiming at drone 1. Look for:

- The drone hovering in the middle of the picture, in front of the far wall. The crosshair is on its red body, where it is hard to see at this size.
- The HUD at the top left: `Pieces: 0 / 3   Drones: 8`, and under it the help line that now says "click to shoot".
- The shotgun at the lower right, at rest. Its `reach` is the full 0.42 m.
- The program printed a dot product of 1.0000 for this drone on this frame, at a distance of 4.97 m. Two more drones were in the cone at the same moment, both in other rooms: drone 3 at 0.9535 and drone 4 at 0.9935. A wall stands in front of each.

![The same room with the view tilted up toward the ceiling. A round flash, a pale yellow center in a see-through orange ring, sits at the end of the gun behind the tip of the barrel. The drone is still there, low in the picture.](img/WEEK027-FIG02.png)

**Figure 2.** A miss. The aim was raised by 0.36 radians, about 20 degrees, and the gun was fired. Look for:

- The flash at the end of the barrel: a pale core inside a see-through orange glow. You can see the wall through the outer ring. The tip of the barrel stands in front of the flash and covers part of it. The flash is not shaded by the room's light.
- The crosshair in the middle of the picture, on the edge of the ceiling. The drone is well below it.
- The drone is **still there**, and the HUD still reads `Drones: 8`. The program printed a dot product of 0.9359 for it, an angle of 20.6 degrees. That is outside the cone, and `drones_shoot` returned -1.
- The shot still happened: the flash is there, and the cooldown started.

![The room as in the first picture, with the flash at the end of the gun and no drone in the middle of the view.](img/WEEK027-FIG03.png)

**Figure 3.** The frame of a hit. The aim was put back on drone 1 and the gun was fired. Look for:

- The flash, exactly as in Figure 2.
- **No drone** in the middle of the picture. The drone is already gone on the very frame of the flash. The update runs before the draw: `game_fire` set `alive` to 0, and then `game_draw_drones` skipped it.
- The HUD: `Drones: 7`.
- The gun sits lower and further right in the picture than in Figure 1. That is the recoil: `reach` is 0.387 m on this frame.
- The gold gear on the pedestal has turned since Figure 1. It spins all the time.

![The same view a moment later. No flash, no drone in the middle, and the gun a little further forward.](img/WEEK027-FIG04.png)

**Figure 4.** Twelve frames later. Look for:

- The flash is gone. The `muzzle` timer read 0.0000.
- The gun has moved back up toward where it was in Figure 1, but it is not all the way there. The `cooldown` timer read 0.3500 on this frame, so `reach` was 0.42 - 0.3500 × 0.06 = 0.3990 m.
- `Drones: 7`. Nothing marks where the drone was. It just stopped being drawn. Next week it gets the explosion it deserves.

![The finished game: the same gun and flash, two drones close in front, and a red bar and a score under the HUD text.](img/WEEK027-FIG05.png)

**Figure 5.** The finished game, from the end of the book, at the moment of a shot. Look for:

- The same flash, the same gun and the same crosshair that you built this week.
- Two things you do not have yet, at the top left: a red health bar, and `Score: 0`. Those are Week 29.

---

## Your Turn

**1. Easy: a faster gun.** In `weapon.h`, change `WEAPON_COOLDOWN` from `0.55f` to `0.15f`. Rebuild and click fast. How many shots a second can you fire now? Look at the gun as it fires: the kick is smaller. Why? Put it back when you are done.

**2. Easy: a long flash.** Change `WEAPON_MUZZLE` to `0.5f`. Predict first: on how many frames will the flash be drawn at 60 frames a second? Rebuild and watch.

**3. Medium: a sniper's cone.** In `drone.h`, change `DRONE_SHOOT_DOT` to `0.999f`. Work out the angle with the Python line from Part 4. Then work out how far to the side of a drone 10 m away the crosshair may now be. Play, and feel the difference. Put it back.

**4. Medium: an automatic shotgun.** In `game_fire`, change `IsMouseButtonPressed` to `IsMouseButtonDown`. Hold the button. How often does it fire, and which line of the function is doing the limiting?

**5. Medium: show the cooldown.** In `game_hud_play`, add a third `DrawText` that shows `READY` when `weapon_ready` returns 1 and `WAIT` when it returns 0. Remember the eight-line rule.

**6. Hard: the drone under the crosshair.** Change `drones_shoot` so that, of the drones in sight, it destroys the one **closest to the crosshair**, not the nearest one. Closest to the crosshair means the biggest dot product. Keep a best index that starts at -1 and a best dot that starts at `DRONE_SHOOT_DOT`, and write a helper that weighs one drone, like `door_weigh` in Week 20. No function may be longer than eight lines.

**7. Game: a miss that costs nothing.** Right now a missed shot starts the full cooldown. Change the game so that a miss starts a cooldown of only 0.2 seconds. You will need the answer of `drones_shoot`, and a way to set the cooldown to a value of your choice. Which module should that new function belong to?

---

## Review

1. What two things ever happen to a countdown timer?
2. Why does `weapon_lower` clamp the timer at zero, and which line of `game.c` would go wrong without the clamp?
3. What does the dot product of two unit vectors tell you? What do +1, 0 and -1 mean?
4. Work out the dot product of (0.6, 0.8) and (1, 0). Is that pair more alike or less alike than (0.8, 0.6) and (1, 0)?
5. `DRONE_SHOOT_DOT` is 0.95. What angle is that, and why does a **bigger** number make the cone **narrower**?
6. Why does `drone_in_cone` divide `to` by `dist` before it takes the dot product?
7. Three living drones are in the cone and in sight when you click. Which one is destroyed, and how does the loop find it?
8. You stand at the start, do not turn, and click once. Drones 2 and 3 are in the cone. Why are they not destroyed?
9. Why does `game_fire` use `IsMouseButtonPressed` and not `IsMouseButtonDown`?
10. How does one line in `game_gun_pos` make the gun kick back and then slide forward again?

The answers are at the end of the book.

---

## Key Takeaways

1. A cooldown is one `float`: set it on the action, subtract `dt` every frame, stop at zero. "Ready" means "at zero".
2. Subtract time, not frames, and the wait is the same on every machine.
3. Clamp a timer at zero and you can safely use it in arithmetic.
4. The dot product is "multiply the matching components and add". For unit vectors it is the cosine of the angle between them: +1 the same, 0 square, -1 opposite.
5. "Within 18 degrees of my aim" and "dot product above 0.95" are the same test. The second needs no angle at all.
6. "To minus from" is the arrow between two points. Normalize it before you compare directions.
7. Hitscan decides a hit on the frame of the click, with no bullet.
8. A shot needs the cone **and** line of sight. Walls and shut doors stop it; `drones_shoot` destroys the nearest drone in sight, and only one.
9. To test a line against a box, cut the line down one axis at a time and see if anything is left. The test still ignores the drone's size. Know what your code does not do.
10. One timer can drive several things: the cooldown says when you may fire and where the gun is drawn.
11. Keep "may I?" (`weapon_ready`) apart from "do it" (`weapon_shoot`).

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Aim cone** | Every direction close enough to your aim to count as a hit. |
| **Alpha** | How solid a color is, from 0 (invisible) to 255 (solid). |
| **Arccosine** | The reverse of the cosine: it turns a number from -1 to 1 back into an angle. Written `acos`. |
| **Clamp** | To hold a value inside a limit. |
| **Component** | One of the numbers of a vector: its x, y or z part. |
| **Cone** | A shape with a point at one end that widens steadily, like the light of a torch. |
| **Cooldown** | A wait that must pass before something may happen again. |
| **Cosine** | A function that turns an angle into a number from -1 to 1. Written `cos`. |
| **Countdown timer** | A number of seconds that is set once and then lowered every frame until it reaches zero. |
| **Crosshair** | The small mark in the middle of the screen that shows where you are aiming. |
| **Dot product** | One number made from two vectors: multiply the matching components and add. |
| **dt** | Delta time: the seconds the last frame took. |
| **Hitscan** | A shot that lands the instant you click, with no bullet object. |
| **Length** | How long a vector is: the square root of the sum of its squared components. |
| **Line of sight** | Having nothing solid on the straight line between you and a thing. |
| **Muzzle** | The open end of a gun's barrel. |
| **Muzzle flash** | The burst of light at the muzzle when a gun fires. |
| **Normalize** | To divide a vector by its length, giving a unit vector in the same direction. |
| **Range** | The distance a weapon reaches. |
| **Raycast** | A test that follows a straight line and asks what the line touches. |
| **Recoil** | The backward kick of a gun when it fires. |
| **Segment** | A straight line with two ends. |
| **Slab test** | A test of a line against a box that cuts the line down one axis at a time and sees if anything is left. |
| **Short-circuit** | The way `\|\|` and `&&` stop as soon as the answer is known, without running the rest. |
| **Threshold** | The value a test compares against. |
| **Tick** | To move something forward by one small step of time. |
| **Transform** | The matrix that turns, sizes and places a model. |
| **Unit vector** | A vector of length exactly 1: a pure direction. |
| **Vector** | An arrow: a direction and a length, written as a list of components. |
| **Viewmodel** | A model drawn fixed to the camera, such as the gun you hold. |

---

Next: [Week 27a — Every Line and Every Step in LLDB](WEEK027a.md).
