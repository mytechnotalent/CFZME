# Week 11: Into the Third Dimension: Vectors and the 3D Camera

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

- Name the three axes of this game's world, and say which way each one points
- Use a `Vector3` as a **point** (a place) and as a **direction** (an arrow)
- Add, subtract, scale, measure and normalize vectors, by hand and with raymath
- Use `sinf` and `cosf` to walk round a circle, and turn degrees into radians
- Fill in every field of a `Camera3D`, and say what each one changes on the screen
- Explain **perspective**: why far things look smaller, and what the field of view does
- Draw a grid, cubes, a sphere and lines inside `BeginMode3D` and `EndMode3D`
- Draw flat text on top of a 3D scene, and say why the order matters

This week belongs to **Chapter 11: The 3D camera** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 10

Last week you opened your first window and made a square move in it with the arrow keys.

- `game_open_window` opened a window 1600 pixels wide and 900 tall with `InitWindow`, and asked for 60 frames a second with `SetTargetFPS(60)`.
- `game_run` held the **game loop**: `while (!WindowShouldClose())`, run one more frame.
- `game_frame` ran one frame in two halves. `game_update` changed the numbers. `game_draw` showed them.
- `dt` is the number of seconds since the last frame, from `GetFrameTime()`. At 60 frames a second it is about 0.0167.
- You moved the square by **speed × dt**, so it covered the same distance each second on a fast Mac and on a slow one.
- `game_axis` turned keys into a push of -1, 0 or +1, and `game_clamp` held the square inside the window. Both come back this week.
- `game_hud` drew text with `DrawText`, and `TextFormat` put numbers into that text.

```
   +---------------------- one frame ----------------------+
   |  game_update(game, dt)     change the numbers         |
   |  game_draw(game)           draw the numbers           |
   +-------------------------------------------------------+
            ^                                  |
            |        60 times a second         |
            +----------------------------------+
```

The square lived on a flat screen. It had two coordinates, `x` and `y`: how far across and how far down, both counted in pixels.

This week the loop stays exactly the same. What changes is the world inside it. You add a third coordinate, and you add a camera to look at it with.

---

## Part 1: A World with Three Directions

### What is a dimension?

A **dimension** is a direction you can measure along. A line has one. A sheet of paper has two: across and up. The room you are sitting in has three: across, up, and toward you. A world with three dimensions is called **3D**.

Last week's window was **2D**. You said where the square was with two numbers. A 3D world needs three.

### What is an axis?

An **axis** is one of those measuring directions, given a name. This game has three axes: **X**, **Y** and **Z**. (The plural of axis is **axes**.)

| Axis | Points | Think of it as | Drawn this week in |
| ---- | ------ | -------------- | ------------------ |
| X | To your right | Across the room | Red |
| Y | Up | Floor to ceiling | Green |
| Z | Toward you | Out of the screen | Blue |

```
                    +Y  (up)
                     |
                     |
                     |
                     |
                     +------------------  +X  (right)
                    /
                   /
                  /
                +Z  (toward you)
```

Each axis also runs the other way. Minus X is to your left. Minus Y is down, under the floor. Minus Z is **away from you**, into the screen.

> **Watch out:** in this game, "forward" is **minus Z**. When the game starts, the player looks into the screen, toward negative Z. That feels odd at first. You will see the minus sign in the engine's code later this week, and now you know why it is there.

### What is the origin?

The **origin** is the point where all three axes meet. Every one of its coordinates is zero: (0, 0, 0). Every other place in the world is measured from it.

A place is written as three numbers in the order **(x, y, z)**.

| Place | Means |
| ----- | ----- |
| (0, 0, 0) | The origin, on the floor |
| (3, 0, 0) | 3 to the right of the origin, on the floor |
| (0, 4, 0) | 4 straight up from the origin |
| (0, 0, -6) | 6 away from you, on the floor |
| (2, 0.5, 2) | 2 to the right, half a unit up, 2 toward you |

### What is the unit?

On the flat screen you counted in pixels. In the 3D world you count in **meters**. One unit is one meter.

This is a choice, and the whole game keeps to it. Blender builds the level in meters, and the C code moves the player in meters. Because both sides agree, a door that is 2.5 wide in Blender is 2.5 wide in the game.

Here are some of the finished game's own numbers, so you get a feel for the scale:

| Thing in the finished game | Size |
| -------------------------- | ---- |
| A room | 12 m square |
| A wall | 4 m high, 0.5 m thick |
| A doorway | 2.5 m wide, 3 m high |
| The player's eye | 1.7 m above the floor |

### Why is Y up?

Some programs make Z the up axis. raylib and this game make **Y** the up axis. Neither is more correct. What matters is that you pick one and never mix them.

Y up also matches what you already know. On a graph in a math class, x goes across and y goes up. This game keeps that graph, stands it upright in front of you, and adds Z coming out of the paper.

> **Look deeper:** last week, in 2D, y grew **downward**: pixel row 0 is at the top of the window. In the 3D world, Y grows **upward**. They are two different coordinate systems. The 3D camera does the work of turning one into the other, and you never have to convert by hand.

### Screen and world are different places

```
   THE WORLD (3D, meters)                    THE SCREEN (2D, pixels)

            +Y                               (0,0) +-------------------+ x
             |   o cube at (2, 0.5, 2)             |                   |
             |  /                                  |        []         |
             | /                 --- camera -->    |                   |
             +---------- +X                        |                   |
            /                                    y +-------------------+
          +Z                                         1600 x 900 pixels
```

The **world** is the 3D space where things really are. The **screen** is the flat picture of it. A cube stays at (2, 0.5, 2) in the world for the whole program. Where it lands on the screen depends on where the camera is. That is the main idea of the week: **the world does not move; the camera does.**

---

## Part 2: Vector3, Three Floats with One Name

### What is a `Vector3`?

In Week 7 you learned that a struct groups several values under one name. raylib gives you a struct for a place in 3D. Here it is, copied from `raylib.h`:

```c
typedef struct Vector3 {
    float x;                // Vector x component
    float y;                // Vector y component
    float z;                // Vector z component
} Vector3;
```

That is all a `Vector3` is: three `float` values named `x`, `y` and `z`. Each of the three is called a **component**. A `float` takes 4 bytes, so a `Vector3` takes 12.

You make one the same way you made any struct in Week 7:

```c
Vector3 spot = { 2.0f, 0.5f, 2.0f };
```

and you reach a component with the dot:

```c
spot.y = 1.0f;
```

### A `Vector3` on the spot

Often you need a `Vector3` for one moment only, to hand to a function. C lets you build a struct right where it is needed:

```c
DrawSphere((Vector3){ 2.0f, 0.5f, 2.0f }, 0.5f, GOLD);
```

The part `(Vector3){ 2.0f, 0.5f, 2.0f }` is called a **compound literal**. It is a struct value with no variable name. The type goes in round brackets and the values go in braces. It means the same as making a variable first and passing that, in one line and with no name to invent.

### Two meanings: a point and an arrow

The same three floats can mean two different things. It is important to know which one you are holding.

| Meaning | The three numbers say | Example |
| ------- | --------------------- | ------- |
| A **point** | Where something **is** | The camera is at (0, 4, 12) |
| A **direction** | Which way, and how far, to **go** | Move by (1, 0, 0): one meter to the right |

A direction is best pictured as an arrow. The word **vector** really means that arrow: something with a direction and a length.

```
   a POINT                              a DIRECTION (an arrow)

        y                                    y
        |                                    |        tip
        |      o  (3, 2)                     |      ^
        |                                    |     /   go 2 right
        |                                    |    /    and 2 up
        +---------- x                        |   o  start anywhere
                                             +---------- x
```

A point is fixed to the world. An arrow is not: "one meter to the right" is the same arrow wherever you start it.

### Adding: start at a point, follow an arrow

To **add** two vectors, add them component by component.

```
   (1, 2, 3) + (4, 0, -1)  =  (1 + 4,  2 + 0,  3 + -1)  =  (5, 2, 2)
```

The most common use is **point + arrow = new point**. You stand at a point, follow an arrow, and arrive at a new point.

```
        y
        |            B = A + move
        |          o
        |         ^
        |        /  move = (2, 2)
        |       /
        |      o  A = (1, 1)
        +-------------------- x          B = (1 + 2, 1 + 2) = (3, 3)
```

By hand in C it is three lines:

```c
Vector3 b;
b.x = a.x + move.x;
b.y = a.y + move.y;
b.z = a.z + move.z;
```

raylib comes with a second header, `raymath.h`, full of small math functions. This is its `Vector3Add`, copied from the file:

```c
RMAPI Vector3 Vector3Add(Vector3 v1, Vector3 v2)
{
    Vector3 result = { v1.x + v2.x, v1.y + v2.y, v1.z + v2.z };

    return result;
}
```

It does exactly what you did by hand. (`RMAPI` is a word raylib puts in front of its math functions. You can read it as "this is a raymath function".) So the three lines become one:

```c
Vector3 b = Vector3Add(a, move);
```

> **Look deeper:** nothing in raymath is magic. Every function in it is a few lines of the C you already know. When you meet a new one, open `lib/include/raymath.h` and read it.

### Scaling: make an arrow longer or shorter

To **scale** a vector, multiply every component by the same number.

```
   (1, 0, 2) × 3  =  (3, 0, 6)        three times as long, same direction
   (4, 2, 0) × 0.5  =  (2, 1, 0)      half as long, same direction
   (1, 0, 2) × -1  =  (-1, 0, -2)     same length, turned to point backwards
```

The plain number you multiply by is called a **scalar**, which is where the word "scale" comes from. Here is raymath's function:

```c
RMAPI Vector3 Vector3Scale(Vector3 v, float scalar)
{
    Vector3 result = { v.x*scalar, v.y*scalar, v.z*scalar };

    return result;
}
```

Scaling and adding together give you the most useful sentence in game code: **"start here, and go this far in that direction."**

```c
Vector3 there = Vector3Add(here, Vector3Scale(direction, how_far));
```

### Subtracting: the arrow from one point to another

To **subtract**, take the components away one by one. Subtracting two **points** gives the **arrow** that leads from one to the other.

```
   from A to B  =  B - A

        y
        |          o  B = (4, 3)
        |         ^
        |        /   B - A = (4 - 1, 3 - 1) = (3, 2)
        |       /
        |      o  A = (1, 1)
        +-------------------- x
```

> **Watch out:** the order matters. "From A to B" is **B minus A**: the place you are going comes first. Swap them and the arrow points the wrong way.

raymath calls it `Vector3Subtract(v1, v2)` and it gives `v1 - v2`. So the arrow from the camera to the thing it looks at is `Vector3Subtract(target, camera)`.

### Length: how long is an arrow?

The **length** of a vector is how far it reaches from its start to its tip. You find it with the **Pythagorean theorem**, which you may have met as *a² + b² = c²* for a triangle with a square corner.

In 2D, an arrow that goes 3 across and 4 up has a length of 5:

```
              /|
             / |
         5  /  |  4            length = square root of (3×3 + 4×4)
           /   |                      = square root of 25
          /    |                      = 5
         +-----+
            3
```

In 3D you simply add the third component under the square root:

```
   length of (x, y, z)  =  square root of (x×x + y×y + z×z)
```

Here is raymath's version. `sqrtf` is the square root function for a `float`:

```c
RMAPI float Vector3Length(const Vector3 v)
{
    float result = sqrtf(v.x*v.x + v.y*v.y + v.z*v.z);

    return result;
}
```

> **Stop and predict:** this week's camera starts at (0, 4, 12) and looks at the point (0, 0.5, 0). The arrow from the camera to that point is (0 - 0, 0.5 - 4, 0 - 12) = (0, -3.5, -12). How long is it?

Work it out: 0×0 + 3.5×3.5 + 12×12 = 0 + 12.25 + 144 = 156.25. The square root of 156.25 is **12.5**. You will see `range 12.50 m` printed on the screen when you run the program.

Notice that a minus sign inside a component does not matter to the length, because a negative number times itself is positive.

### Normalizing: keep the direction, make the length 1

Sometimes you only care **which way** an arrow points, not how long it is. Then you want an arrow of length exactly 1. An arrow of length 1 is called a **unit vector**. Making one is called **normalizing**.

To normalize, divide every component by the length:

```
   arrow        =  (0, -3.5, -12)          length 12.5
   normalized   =  (0 / 12.5,  -3.5 / 12.5,  -12 / 12.5)
                =  (0, -0.28, -0.96)       length 1
```

Why bother? Because a unit vector makes "go this far" exact. Scale a unit vector by 5 and you have moved **exactly** 5 meters in that direction. Scale an arrow of unknown length by 5 and you have moved who knows how far.

Here is raymath's function:

```c
RMAPI Vector3 Vector3Normalize(Vector3 v)
{
    Vector3 result = v;

    float length = sqrtf(v.x*v.x + v.y*v.y + v.z*v.z);
    if (length != 0.0f)
    {
        float ilength = 1.0f/length;

        result.x *= ilength;
        result.y *= ilength;
        result.z *= ilength;
    }

    return result;
}
```

| Lines | What they do |
| ----- | ------------ |
| `Vector3 result = v;` | Start with a copy of the arrow. |
| `float length = sqrtf(...);` | Measure it, exactly as `Vector3Length` does. |
| `if (length != 0.0f)` | An arrow of length 0 points nowhere. Dividing by 0 would be an error, so that case is skipped and the zero arrow is handed back unchanged. |
| `float ilength = 1.0f/length;` | One divided by the length. Multiplying by this is the same as dividing by the length. |
| `result.x *= ilength;` and the next two | Shrink (or stretch) each component. |
| `return result;` | Hand back the unit vector. |

### The five tools side by side

| You want | By hand | raymath |
| -------- | ------- | ------- |
| Point + arrow | add each component | `Vector3Add(a, b)` |
| A longer or shorter arrow | multiply each component | `Vector3Scale(v, s)` |
| The arrow from A to B | B's components minus A's | `Vector3Subtract(b, a)` |
| How long an arrow is | square root of x² + y² + z² | `Vector3Length(v)` |
| The same direction, length 1 | divide each component by the length | `Vector3Normalize(v)` |

### Where the finished game uses them

These are not classroom toys. Here are real lines from the finished game in `engine/`. You do not need to follow everything in them yet. Just spot the five tools.

**`Vector3Add`: the camera's target.** From `engine/player.c`:

```c
    camera.target = Vector3Add(player->position, look);
```

The player's eye is a point. `look` is a unit arrow pointing where the player aims. Point + arrow = the point one meter in front of the eye. That is what the camera looks at.

**`Vector3Add` and `Vector3Scale`: hanging the gun in front of you.** From `engine/game.c`:

```c
    Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));
    p = Vector3Add(p, Vector3Scale(r, 0.16f));
    return Vector3Add(p, Vector3Scale(u, -0.22f));
```

`f`, `r` and `u` are unit arrows: forward, right and up. Read the three lines as a sentence: start at the camera, go `reach` meters forward, then 0.16 m to the right, then 0.22 m **down** (the scale is negative). That is where the shotgun is drawn. It is "start here, go this far in that direction", three times.

**`Vector3Subtract`, `Vector3Length` and `Vector3Scale`: is a drone in your sights?** From `engine/drone.c`:

```c
    Vector3 to = Vector3Subtract(drone->pos, from);
    float dist = Vector3Length(to);
    if (dist > DRONE_SHOOT_RANGE || dist < 0.001f) return 0;
    return Vector3DotProduct(Vector3Scale(to, 1.0f / dist), aim) > DRONE_SHOOT_DOT;
```

`to` is the arrow from the gun to the drone: the place you are going (`drone->pos`) comes first. `dist` is its length, which is how far away the drone is. `Vector3Scale(to, 1.0f / dist)` divides the arrow by its own length, which is normalizing done by hand. (`Vector3DotProduct` belongs to a later week.)

**`Vector3Normalize`: which way is "right"?** From `engine/game.c`:

```c
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
```

Whatever `Vector3CrossProduct` hands back, `Vector3Normalize` makes it exactly 1 long, so that "0.16 m to the right" really is 0.16 m.

---

## Part 3: Going Round a Circle with sin and cos

This week's camera moves in a circle round the scene. To put something on a circle you need two functions that every game programmer uses daily: **sine** and **cosine**.

### What is an angle?

An **angle** says how far something has turned. You know one way to measure it already: **degrees**. A full turn is 360 degrees. A quarter turn is 90. Half a turn is 180.

### What is a radian?

C's math functions do not use degrees. They use **radians**. A radian is just a different unit for the same thing, the way a meter and a foot both measure length.

A full turn is 2 × π radians, where π (pi) is about 3.14159. So:

| Turn | Degrees | Radians |
| ---- | ------- | ------- |
| None | 0 | 0 |
| An eighth | 45 | 0.7854 |
| A quarter | 90 | 1.5708 |
| A half | 180 | 3.1416 |
| Three quarters | 270 | 4.7124 |
| A full turn | 360 | 6.2832 |

To change degrees into radians, multiply by π / 180. raylib has that number ready, with the name `DEG2RAD` ("degrees to radians"). Here are the two lines from `raylib.h`:

```c
    #define PI 3.14159265358979323846f
    #define DEG2RAD (PI/180.0f)
```

So `DEG2RAD` is about 0.017453, and this line turns an angle in degrees into radians:

```c
float turn = angle * DEG2RAD;
```

> **Watch out:** forgetting `DEG2RAD` is the classic bug. `sinf(90.0f)` does not give 1. It treats the 90 as 90 **radians**, more than 14 full turns, and gives 0.893997. The program still builds and runs. It just puts things in the wrong place.

People find degrees easier to read, so this week's program **stores** the angle in degrees and converts it at the moment of use. The finished game stores its angles in radians from the start and never needs to convert. Both ways work. The engine does use `DEG2RAD` in one place, to make a drone bob gently up and down. From `engine/drone.c`:

```c
    drone->pos.y = DRONE_FLY_Y + 0.0625f * sinf(drone->spin * DEG2RAD * 0.125f);
```

### What are sin and cos?

Picture a circle with a radius of 1, and a point on its edge. Turn the point through an angle. **Sine** and **cosine** are the two functions that tell you where the point now is.

```
   top view of a circle of radius 1 (you are looking straight down)

                        -Z  (away from you)
                         |
                         |
                         |
        -X --------------+-------------- +X
                         |  .
                         |     .   1
                 cos(a)  |        .
                         |  angle a  .
                         +-------------o   the point
                              sin(a)
                        +Z  (toward you)
```

Start with the point straight toward you, on the +Z axis. That is angle 0. Now swing it toward +X by the angle `a`:

- **sin(a)** is how far the point has moved **sideways**, along X.
- **cos(a)** is how far it still is **toward you**, along Z.

Both always stay between -1 and 1.

In C the functions are `sinf` and `cosf`. The `f` on the end means they take a `float` and give back a `float`. They live in the header `math.h`.

These values were printed by a small C program using `sinf` and `cosf`:

| Angle (degrees) | Radians | `sinf` | `cosf` |
| --------------- | ------- | ------ | ------ |
| 0 | 0.0000 | 0.0000 | 1.0000 |
| 30 | 0.5236 | 0.5000 | 0.8660 |
| 45 | 0.7854 | 0.7071 | 0.7071 |
| 60 | 1.0472 | 0.8660 | 0.5000 |
| 90 | 1.5708 | 1.0000 | 0.0000 |
| 135 | 2.3562 | 0.7071 | -0.7071 |
| 180 | 3.1416 | 0.0000 | -1.0000 |
| 270 | 4.7124 | -1.0000 | 0.0000 |
| 360 | 6.2832 | 0.0000 | 1.0000 |

Read down the table and watch the two columns trade places. At 0 the point is all "toward you" (cos is 1, sin is 0). At 90 it is all "to the right" (sin is 1, cos is 0). At 180 it is straight away from you (cos is -1). At 360 it is back where it began.

> **Look deeper:** the pair (sin, cos) is always a **unit vector**. For any angle, sin × sin + cos × cos = 1. Try 45 degrees: 0.7071 × 0.7071 + 0.7071 × 0.7071 = 0.5 + 0.5 = 1. That is the Pythagorean theorem again: the point is always exactly 1 from the middle.

### A circle of any size

sin and cos give a circle of radius 1. To get a circle of radius `distance`, scale the unit vector:

```
   x  =  sin(angle) × distance
   z  =  cos(angle) × distance
```

With a distance of 12 meters:

| Angle | x = sin × 12 | z = cos × 12 | Where the camera is |
| ----- | ------------ | ------------ | ------------------- |
| 0 | 0.00 | 12.00 | Straight in front of the scene |
| 45 | 8.49 | 8.49 | In front and to the right |
| 90 | 12.00 | 0.00 | Straight to the right |
| 135 | 8.49 | -8.49 | Behind and to the right |
| 180 | 0.00 | -12.00 | Straight behind |
| 270 | -12.00 | 0.00 | Straight to the left |

```
   top view: the camera's circle, 12 m from the middle

                         180
                       ( 0, -12)
                    .  -   |   -  .
                .          |          .
              .            |            .
      270   .              |              .   90
   (-12, 0) +--------------+--------------+ (12, 0)   +X
            .           scene             .
              .            |            .
                .          |          .   45
                    .  -   |   -  . o  (8.49, 8.49)
                        ( 0, 12)
                           0
                          +Z
```

Going round a circle like this, always looking at the middle, is called an **orbit**. The camera this week is an **orbit camera**.

> **Stop and predict:** the camera is 10 m out, at an angle of 45 degrees. What are its x and z? (Use the table of `sinf` and `cosf` above.)

x = 0.7071 × 10 = 7.07, and z is the same. You will see exactly `7.07` on the screen in Figure 2.

### The same idea in the finished game

The finished game uses the very same pair to work out which way the player faces. From `engine/player.c`, inside `player_walk`:

```c
    Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
```

`yaw` is the angle the player has turned, in radians. X is `sinf`. Z is `cosf` with a **minus** in front, because forward in this game is minus Z. With a yaw of 0 this arrow is (0, 0, -1): one meter straight into the screen. This week's camera sits on the circle looking **in**. Next week the player stands in the middle looking **out**. It is the same sine and cosine both times.

### A note on linking the math library

`sinf`, `cosf` and `sqrtf` are part of the C **math library**. You tell the compiler about them with `#include <math.h>`.

On a Mac that is all you need. The math functions are inside the system library that every program is linked with anyway.

> **Watch out:** on Linux the math library is a separate file, and you must ask the linker for it by adding `-lm` to the end of the build command (`-l` means "link this library" and `m` is its name). If you ever build your code on Linux and see `undefined reference to 'sinf'`, that missing `-lm` is why. Adding `-lm` on a Mac does no harm. This book's Mac build files do not need it and leave it out.

---

## Part 4: The Camera

### What is a camera, to a game?

Your world is a set of 3D points. Your screen is a flat grid of pixels. Something has to decide which 3D point lands on which pixel. That something is the **camera**.

A game camera is not an object you can see. It is a small struct of numbers that answers five questions.

```
   +----------------------- Camera3D ------------------------+
   |  position     where the camera is                       |
   |  target       the point it looks at                     |
   |  up           which way is "up" for the picture         |
   |  fovy         how wide it sees, top to bottom (degrees) |
   |  projection   perspective, or flat                      |
   +---------------------------------------------------------+
```

Here is the real struct, copied from `raylib.h`:

```c
typedef struct Camera3D {
    Vector3 position;       // Camera position
    Vector3 target;         // Camera target it looks-at
    Vector3 up;             // Camera up vector (rotation over its axis)
    float fovy;             // Camera field-of-view aperture in Y (degrees) in perspective, used as near plane height in world units in orthographic
    int projection;         // Camera projection: CAMERA_PERSPECTIVE or CAMERA_ORTHOGRAPHIC
} Camera3D;
```

Three `Vector3` fields, one `float` and one `int`. Take them one at a time.

### `position`: where the camera is

`position` is a **point**: the place in the world where the camera's lens sits. In the finished game it is the player's eye. This week it is a point on the orbit circle, lifted up by the camera's height.

### `target`: the point it looks at

`target` is also a **point**, not a direction. The camera looks from `position` straight at `target`. Whatever is at the target lands in the exact middle of the screen.

```
   side view

     position o
               \
                 \        the line of sight
                   \
                     \
                       o  target          the target is always
   ---------------------------- floor     in the middle of the screen
```

The **distance** between the two does not change the picture. A target 1 m in front of the lens and a target 100 m along the same line give the same view. Only the direction from `position` to `target` matters. That is why the finished game can simply use "the eye, plus one meter of look direction".

> **Watch out:** `position` and `target` must never be the same point. Then there is no direction to look in, and the screen shows nothing sensible.

### `up`: which way is up

Knowing where you stand and what you look at is still not enough. You could be looking at the same thing with your head upright, or tilted on one side, or standing on your head. `up` is a **direction** that settles it.

```
   up = (0, 1, 0)          up = (1, 0, 0)          up = (0, -1, 0)

      +-------+               +-------+               +-------+
      |   ^   |               |       |               |       |
      |  /|\  |               |  --|> |               |  \|/  |
      |   |   |               |       |               |   v   |
      +-------+               +-------+               +-------+
      upright                 on its side             upside down
```

In this game `up` is always (0, 1, 0): the +Y axis. The player never tilts their head sideways.

### `fovy`: the field of view

**Field of view** is how wide an angle the camera can see. `fovy` is the field of view in the **Y** direction: the angle from the bottom edge of the picture to the top edge, measured in **degrees**.

```
   side view of the camera

                                 . '  top edge of the screen
                            . '
                       . '
     camera o  - - - - - - - - - -   line of sight
               fovy    ' .
                            ' .
                                 ' .  bottom edge of the screen
```

| `fovy` | What you get | Like |
| ------ | ------------ | ---- |
| 30 | A narrow view. Things look big and close. | A telescope |
| 70 | A natural, wide view. This game's choice. | Your own eyes on a game screen |
| 110 | A very wide view. Things look small, and shapes near the edges are stretched. | A fisheye lens |

> **Look deeper:** raylib works out the sideways field of view for you from the shape of the window. This week's window is 1600 by 900, which is wider than it is tall, so the camera sees more from side to side than from top to bottom: about 102 degrees across for a `fovy` of 70.

### `projection`: perspective or flat

**Projection** is the rule for squashing the 3D world onto the flat screen. raylib offers two, and `projection` picks one.

| Value | Name | The rule |
| ----- | ---- | -------- |
| `CAMERA_PERSPECTIVE` | **Perspective** | Far things are drawn smaller. This is how eyes and real cameras work. |
| `CAMERA_ORTHOGRAPHIC` | **Orthographic** | Distance does not change size. Used for maps and building plans. |

A first-person game must use perspective. It is what makes a picture look deep.

### Why do far things look smaller?

A perspective camera sees a shape like a pyramid lying on its side, with its point at the lens. This shape is called the **view frustum**.

```
   side view of what the camera sees

                                              |
                                  |           |
                     |            |           |   the slice the camera
          |          |            |           |   sees gets TALLER the
   cam o--+----------+------------+-----------+   further away you go
          |          |            |           |
                     |            |           |
                                  |           |
                                              |
        2 m         4 m          8 m         16 m
```

The screen always shows one whole slice of that pyramid, top to bottom. Close to the camera the slice is short. Far away it is tall. A cube is always the same real size, so:

- Near the camera, the cube fills a **large part** of a short slice. It looks big.
- Far from the camera, the same cube fills a **small part** of a tall slice. It looks small.

The slice's height grows in step with distance. Twice as far away means a slice twice as tall, so the cube takes up **half** as much of the screen.

Here is the arithmetic for this week's camera (a `fovy` of 70 degrees and a window 900 pixels tall), for a cube half a meter high:

| Distance from the camera | Height of the cube on screen |
| ------------------------ | ---------------------------- |
| 2 m | about 161 pixels |
| 4 m | about 80 pixels |
| 8 m | about 40 pixels |
| 16 m | about 20 pixels |

Double the distance, halve the size. Nothing in your program shrinks anything. The cubes in this week's program are all drawn with their true sizes, and the camera does the rest.

> **Look deeper:** the formula behind the table is *pixels = size × 900 / (2 × distance × tan(35°))*. The 35 is half of the 70 degree field of view, and `tan` is the tangent, a cousin of sin and cos. You do not need it to write the game. raylib does this for every corner of every shape.

### What is depth?

**Depth** is how far something is from the camera, measured straight along its line of sight. Depth is what the perspective rule divides by. Depth is also how the graphics card decides which thing is in front, as you will see in Part 5.

---

## Part 5: Drawing in 3D

### `BeginMode3D` and `EndMode3D`

Last week every drawing call sat between `BeginDrawing` and `EndDrawing`, and every position was in pixels. To draw in the 3D world you open a second pair **inside** the first:

```c
BeginDrawing();
ClearBackground(...);

BeginMode3D(camera);
    /* everything here is in the 3D world, in meters */
EndMode3D();

    /* everything here is flat again, in pixels */
EndDrawing();
```

| Call | What it does |
| ---- | ------------ |
| `BeginMode3D(camera)` | Switches to 3D drawing. From now on, positions are world positions in meters, seen through `camera`. |
| `EndMode3D()` | Switches back to flat 2D drawing in pixels. |

`BeginMode3D` takes the whole `Camera3D` struct. That one call is where your five answers are used.

> **Watch out:** a 3D drawing call made **outside** the pair has no camera. It is treated as flat pixels, and your cube shows up as a smear in the top-left corner or not at all. If your scene is missing, check that pair first.

### The five shapes of this week

raylib has ready-made functions for simple 3D shapes. These five are all you need this week.

| Function | Draws | Its arguments |
| -------- | ----- | ------------- |
| `DrawGrid(slices, spacing)` | A flat grid of lines on the floor, centered on the origin | How many squares across, and the size of one square |
| `DrawCube(position, width, height, length, color)` | A solid box | The **center** point, the size along X, along Y, along Z, and the color |
| `DrawCubeWires(position, width, height, length, color)` | Only the 12 edges of a box | The same as `DrawCube` |
| `DrawSphere(centerPos, radius, color)` | A solid ball | The center point, the **radius** (center to surface), and the color |
| `DrawLine3D(startPos, endPos, color)` | A straight line between two points | The two end points and the color |

### The grid

`DrawGrid(16, 1.0f)` draws a grid 16 squares across, each square 1 m wide. It is centered on the origin, so it runs from -8 to +8 on X and on Z. It lies flat on the floor, at a height of 0.

A grid is the best friend of anyone starting in 3D. Each square is one meter, so you can count distances with your eyes. And because its far squares look smaller than its near ones, it shows you perspective at a glance.

### A cube is placed by its center

```
   side view: a cube 1 m tall

   WRONG: center at y = 0                 RIGHT: center at y = 0.5

                                              +-------+  y = 1.0
         +-------+  y = 0.5                   |       |
   ------|---o---|------- floor, y = 0        |   o   |  y = 0.5
         +-------+  y = -0.5            ------+-------+------ floor, y = 0
     half of it is under the floor         it stands on the floor
```

`DrawCube` wants the cube's **center**. If you give a center on the floor, half of the cube is below the floor. To stand a cube on the floor, lift its center by **half its height**:

```
   center y  =  size / 2
```

| Cube size | Center y |
| --------- | -------- |
| 1.0 | 0.5 |
| 0.5 | 0.25 |
| 0.25 | 0.125 |

### Why those sizes? Binary fractions

Look at the sizes: 1, 0.5, 0.25. Each is half the one before. Numbers such as 1/2, 1/4, 1/8 and 1/16, and sums of them, are called **binary fractions**.

A `float` is stored in binary, so it can hold a binary fraction **exactly**. It cannot hold a number such as 0.1 or 0.3 exactly. It stores the nearest value it can, which is a tiny bit off.

| Number | As a fraction | Stored exactly in a `float`? |
| ------ | ------------- | ---------------------------- |
| 0.5 | 1/2 | Yes |
| 0.25 | 1/4 | Yes |
| 0.125 | 1/8 | Yes |
| 0.375 | 1/4 + 1/8 | Yes |
| 0.1 | 1/10 | No |
| 0.3 | 3/10 | No |

This matters when shapes have to meet edge to edge. If every size in the level is a binary fraction, then every corner lands on an exact number and walls meet with no hairline gaps. The whole finished game keeps to this rule: 12 m rooms, 0.5 m walls, 2.5 m doors. This week's cubes follow it too, so you start the habit now.

### Why draw wires on top of a cube?

This week there is **no lighting**. `DrawCube` fills every face of the cube with the same flat color. Without light and shadow, the three faces you can see melt into one orange blob, and you cannot tell where one face ends and the next begins.

So each cube is drawn twice: once solid with `DrawCube`, then again as black edges with `DrawCubeWires` at the same place and size. The edges show the shape. You will see the same thing with the sphere: with no edges to outline, it looks like a flat gold disc. Real lighting comes in a later week.

### The three axis lines

Three calls to `DrawLine3D` draw the three axes, each from the origin to a point 4 m along it.

| Line | From | To | Color |
| ---- | ---- | -- | ----- |
| X axis | (0, 0, 0) | (4, 0, 0) | `RED` |
| Y axis | (0, 0, 0) | (0, 4, 0) | `GREEN` |
| Z axis | (0, 0, 0) | (0, 0, 4) | `BLUE` |

The colors are not a free choice. **X is red, Y is green, Z is blue** in nearly every 3D program, Blender included. Remember it as XYZ = RGB. When you are lost in a 3D view, find the three colored lines and you know which way everything points.

### Who is in front? The depth buffer

Here is a problem you never had in 2D. Two cubes are on the screen, and one is partly behind the other. Which pixels belong to which cube?

In 2D the answer was simple: whatever you draw **last** goes on top. In 3D that would be wrong. Things should be hidden by what is **nearer** to the camera, whatever order you drew them in.

The graphics card solves this with the **depth buffer**. Besides a color, it keeps one more number for every pixel: the depth of the nearest thing drawn there so far.

```
   drawing one pixel of a new shape:

      new depth  <  stored depth ?
            |
        +---+---+
       yes      no
        |        |
   draw it,    throw it away:
   and store   something nearer
   its depth   is already there
```

`BeginMode3D` switches this test on, and `EndMode3D` switches it off. Inside the pair you can draw your shapes in any order and the nearest one always wins.

> **Try it:** when your program is running, orbit until the big orange cube passes in front of the row of blue cubes. The blue cubes are drawn **after** the orange one in the code. They still vanish behind it.

### Text goes last: the HUD

A **HUD** (heads-up display) is the flat text and shapes drawn on top of the 3D view: a score, a health bar, a hint. This week it is five lines of text.

The HUD is drawn **after** `EndMode3D`. Two reasons:

1. After `EndMode3D`, positions are pixels again. `DrawText(..., 20, 20, ...)` means 20 pixels from the left and 20 from the top, wherever the camera is. The text stays put while the world swings round behind it.
2. After `EndMode3D`, the depth test is off, so the last thing drawn goes on top, as in Week 10. The text is drawn last, so nothing in the world can cover it.

```
   +-------------------------- game_draw ---------------------------+
   |  BeginDrawing                                                  |
   |    ClearBackground          wipe the last frame                |
   |    BeginMode3D(camera)                                         |
   |        grid, axes, cubes, sphere     the 3D world, in meters   |
   |    EndMode3D                                                   |
   |    DrawText ...             the HUD, in pixels, on top         |
   |  EndDrawing                 show the finished frame            |
   +----------------------------------------------------------------+
```

---

## Part 6: Where This Goes in the Finished Game

Everything in this week's program has a twin in the finished game. Here are the two real functions it grows into. Read them now, and you will recognize every line.

### `player_camera`, from `engine/player.c`

```c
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

| Line | What it does |
| ---- | ------------ |
| `Camera3D player_camera(const Player *player)` | A function that builds a camera from the player and hands it back. It is called once every frame. |
| `Vector3 look = player_forward(player);` | A unit arrow pointing where the player aims. It is made from sin and cos of the player's angles. You write `player_forward` next week. |
| `Camera3D camera = { 0 };` | A new camera with every field set to zero, ready to fill in. |
| `camera.position = player->position;` | The camera is at the player's eye. |
| `camera.target = Vector3Add(player->position, look);` | Point + arrow: the point one meter in front of the eye. |
| `camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };` | Up is +Y. The head is never tilted. |
| `camera.fovy = 70.0f;` | A 70 degree field of view, top to bottom. |
| `camera.projection = CAMERA_PERSPECTIVE;` | Far things look smaller. |
| `return camera;` | Hand the finished camera back. |

This week you write `game_camera`. It has the same last four lines. Only `position` and `target` differ, because this week's camera circles the scene and the finished game's camera sits in the player's head.

| Field | This week: `game_camera` | Finished game: `player_camera` |
| ----- | ------------------------ | ------------------------------ |
| `position` | A point on the orbit circle | The player's eye |
| `target` | The middle of the scene | The eye plus the look direction |
| `up` | (0, 1, 0) | (0, 1, 0) |
| `fovy` | 70 | 70 |
| `projection` | `CAMERA_PERSPECTIVE` | `CAMERA_PERSPECTIVE` |

### `game_draw_world`, from `engine/game.c`

```c
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    game_draw_items(game);
    game_draw_exit(game);
    game_draw_combat(game);
    if (!game->won && !game->lost) game_draw_viewmodel(game);
    EndMode3D();
}
```

| Line | What it does |
| ---- | ------------ |
| `static void game_draw_world(Game *game, Camera3D camera)` | The function that draws the whole 3D scene, seen through `camera`. |
| `BeginMode3D(camera);` | Start 3D drawing. The same call you use this week. |
| `world_draw(camera);` | Draw the level: floors, walls and ceilings. |
| `game_draw_doors(game);` | Draw the four sliding doors. |
| `game_draw_items(game);` | Draw the pieces the player collects. |
| `game_draw_exit(game);` | Draw the exit. |
| `game_draw_combat(game);` | Draw the drones and the blasts. |
| `if (!game->won && !game->lost) game_draw_viewmodel(game);` | While the game is still being played, draw the gun in the player's hands. |
| `EndMode3D();` | End 3D drawing. After this the HUD is drawn in pixels. |

Look at its shape: `BeginMode3D`, a list of things to draw, `EndMode3D`. Your `game_draw_world` this week has exactly that shape. It just has a grid, three lines, seven cubes and a sphere in the middle where the finished game has a level, doors and drones. Each later week adds one line to the list.

And in the finished game's `game_draw`, straight after `game_draw_world(game, camera);`, comes `game_hud(game);`. 3D first, flat text second, the same order you use this week.

---

## Part 7: The Code of This Week

This week's program is called `camera`. It shows a small scene and lets you fly a camera round it.

| Key | What it does |
| --- | ------------ |
| Left, Right | Orbit: swing the camera round the scene |
| Up, Down | Raise and lower the camera |
| Z, X | Zoom: move the camera in and out |
| Esc | Quit |

The whole state of the program is three numbers:

```
   +------------------------- Game --------------------------+
   |  angle      how far round the circle, in degrees        |
   |  height     how high above the floor, in meters         |
   |  distance   how far from the middle, in meters          |
   +---------------------------------------------------------+
```

```
   side view                                top view

        camera o                                 . - - - .
               |\                             .     |      .
       height  |  \                          .      |       .
               |    \                        .   distance   .
               |      \                      .      |    angle
   ------------+--------o-- floor             .     | /   .
            distance   middle                    ' -o- '  camera
```

The keys change those three numbers. Every frame the program turns the three numbers into a camera position, builds a `Camera3D`, and draws the scene through it. The scene itself never changes.

| File | What is in it |
| ---- | ------------- |
| `game.h` | The speeds and limits, the `Game` struct, and the three public functions |
| `game.c` | Everything else: the keys, the camera, the scene and the HUD |
| `main.c` | The start of the program |
| `Makefile` | The recipe that `make` follows |
| `build.sh` | A script that builds the same program without `make` |

The file names and the function names are the same as last week's, on purpose. `game.h`, `game.c` and `main.c` are the module that grows every week until it is the finished game.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 11: a 3D camera that orbits a small
 *       scene of cubes, a sphere, a grid and the three axes, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

/** How fast the camera goes round the scene, in degrees each second. */
#define ORBIT_TURN 64.0f
/** How fast the camera rises and sinks, in meters each second. */
#define ORBIT_LIFT 4.0f
/** How fast the camera moves in and out, in meters each second. */
#define ORBIT_ZOOM 8.0f
/** The lowest the camera may sink, in meters above the floor. */
#define ORBIT_LOW 0.5f
/** The highest the camera may rise, in meters above the floor. */
#define ORBIT_HIGH 16.0f
/** The nearest the camera may come to the middle, in meters. */
#define ORBIT_NEAR 2.0f
/** The farthest the camera may go from the middle, in meters. */
#define ORBIT_FAR 32.0f

/** @brief Everything the running game holds. */
typedef struct Game {
    float angle;     // How far round the circle the camera is, in degrees.
    float height;    // How high the camera is above the floor, in meters.
    float distance;  // How far the camera is from the middle, in meters.
} Game;

/**
 * @brief Open the window and put the camera at its starting place.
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

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 ...
 * Created: 2026-12-30
 */

```

The file header that every file in this book carries: who wrote it, the file's name and its job in one sentence.

```c
#ifndef GAME_H
#define GAME_H
```

The header guard from Week 3. If this file is included twice, the second copy is skipped. Its partner is the `#endif` on the last line.

```c
#include <raylib.h>
```

Brings in raylib. This header itself does not use a raylib type yet, but every file that includes `game.h` needs raylib, so it is included here once for all of them.

```c
/** How fast the camera goes round the scene, in degrees each second. */
#define ORBIT_TURN 64.0f
```

A named number, as in Week 3. While you hold Left or Right the angle changes by 64 degrees each second. A full circle is 360 degrees, so one whole trip round the scene takes 360 / 64 = 5.625 seconds. The `f` makes it a `float`.

```c
/** How fast the camera rises and sinks, in meters each second. */
#define ORBIT_LIFT 4.0f
/** How fast the camera moves in and out, in meters each second. */
#define ORBIT_ZOOM 8.0f
```

Two more speeds. The camera rises 4 m each second and zooms 8 m each second. Notice that the units differ: one speed is in degrees each second and two are in meters each second. The comment above each one says which.

```c
/** The lowest the camera may sink, in meters above the floor. */
#define ORBIT_LOW 0.5f
/** The highest the camera may rise, in meters above the floor. */
#define ORBIT_HIGH 16.0f
```

The limits for `height`. Without a low limit the camera would sink through the floor and look at the scene from underneath. Half a meter keeps it just above the grid.

```c
/** The nearest the camera may come to the middle, in meters. */
#define ORBIT_NEAR 2.0f
/** The farthest the camera may go from the middle, in meters. */
#define ORBIT_FAR 32.0f
```

The limits for `distance`. Without a near limit the distance could reach zero, or go negative. At zero the camera would sit right above its own target, and below zero it would pop out on the far side of the circle. Every number in this file is a binary fraction or a whole number.

```c
/** @brief Everything the running game holds. */
typedef struct Game {
    float angle;     // How far round the circle the camera is, in degrees.
    float height;    // How high the camera is above the floor, in meters.
    float distance;  // How far the camera is from the middle, in meters.
} Game;
```

The struct from the box diagram above. Three `float` fields, each with its unit in the comment. Last week `Game` held a square's `x` and `y` in pixels. This week it holds a camera's angle, height and distance. Notice what is **not** here: there is no `Camera3D` and no `Vector3`. The game remembers the three simple numbers, and works out the camera from them fresh every frame.

```c
/**
 * @brief Open the window and put the camera at its starting place.
 * @param game The game to start.
 * @return Nothing.
 */
void game_start(Game *game);
```

The declaration of the first public function, with its Doxygen comment. `Game *game` is a pointer to the game (Week 8), so the function can change the real struct that lives in `main`.

```c
void game_run(Game *game);
```

The declaration of the function that holds the game loop.

```c
void game_stop(Game *game);
```

The declaration of the function that closes the window.

```c
#endif /* GAME_H */
```

The end of the header guard.

> **Look deeper:** these are the same three public functions as last week, and the same three that the finished game's `engine/game.h` declares. `main` will never need to know more than start, run and stop.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 11: a 3D camera that orbits a small
 *       scene of cubes, a sphere, a grid and the three axes, run as one loop.
 * Created: 2026-12-30
 */

#include "game.h"

#include <raymath.h>
#include <math.h>

/** The point the camera always looks at: half a meter above the origin. */
static const Vector3 SCENE_CENTER = { 0.0f, 0.5f, 0.0f };

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 11: The 3D Camera");
    SetTargetFPS(60);
}

/**
 * @brief Put the camera back to the start: straight in front of the scene.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    game->angle = 0.0f;
    game->height = 4.0f;
    game->distance = 12.0f;
}

/**
 * @brief Turn a pair of keys into a push of minus one, zero or plus one.
 * @param minus The key that pushes the value down.
 * @param plus The key that pushes the value up.
 * @return Minus one, zero or plus one.
 */
static float game_axis(int minus, int plus)
{
    float push = 0.0f;
    if (IsKeyDown(minus)) push -= 1.0f;
    if (IsKeyDown(plus)) push += 1.0f;
    return push;
}

/**
 * @brief Hold a value between a low limit and a high limit.
 * @param value The value to hold.
 * @param low The least it may be.
 * @param high The most it may be.
 * @return The value, or the limit it went past.
 */
static float game_clamp(float value, float low, float high)
{
    if (value < low) return low;
    if (value > high) return high;
    return value;
}

/**
 * @brief Keep an angle in the range from 0 up to 360 degrees.
 * @param angle The angle to wrap, in degrees.
 * @return The same direction as an angle from 0 up to 360.
 */
static float game_wrap(float angle)
{
    if (angle >= 360.0f) return angle - 360.0f;
    if (angle < 0.0f) return angle + 360.0f;
    return angle;
}

/**
 * @brief Advance the game one frame: the keys move the camera.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_update(Game *game, float dt)
{
    game->angle += game_axis(KEY_LEFT, KEY_RIGHT) * ORBIT_TURN * dt;
    game->height += game_axis(KEY_DOWN, KEY_UP) * ORBIT_LIFT * dt;
    game->distance += game_axis(KEY_Z, KEY_X) * ORBIT_ZOOM * dt;
    game->angle = game_wrap(game->angle);
    game->height = game_clamp(game->height, ORBIT_LOW, ORBIT_HIGH);
    game->distance = game_clamp(game->distance, ORBIT_NEAR, ORBIT_FAR);
}

/**
 * @brief Work out where the camera is from the angle, height and distance.
 * @param game The game to read.
 * @return The camera position in world space.
 */
static Vector3 game_eye(const Game *game)
{
    float turn = game->angle * DEG2RAD;
    Vector3 ring = { sinf(turn), 0.0f, cosf(turn) };
    Vector3 flat = Vector3Scale(ring, game->distance);
    return Vector3Add(flat, (Vector3){ 0.0f, game->height, 0.0f });
}

/**
 * @brief Build the orbit camera that looks at the middle of the scene.
 * @param game The game to read.
 * @return The camera for this frame.
 */
static Camera3D game_camera(const Game *game)
{
    Camera3D camera = { 0 };
    camera.position = game_eye(game);
    camera.target = SCENE_CENTER;
    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
    camera.fovy = 70.0f;
    camera.projection = CAMERA_PERSPECTIVE;
    return camera;
}

/**
 * @brief Draw the three axes from the origin: X red, Y green, Z blue.
 * @return Nothing.
 */
static void game_draw_axes(void)
{
    Vector3 origin = { 0.0f, 0.0f, 0.0f };
    DrawLine3D(origin, (Vector3){ 4.0f, 0.0f, 0.0f }, RED);
    DrawLine3D(origin, (Vector3){ 0.0f, 4.0f, 0.0f }, GREEN);
    DrawLine3D(origin, (Vector3){ 0.0f, 0.0f, 4.0f }, BLUE);
}

/**
 * @brief Draw one cube standing on the floor, with its edges outlined.
 * @param x Where the middle of the cube is on X, in meters.
 * @param z Where the middle of the cube is on Z, in meters.
 * @param size How long each edge is, in meters.
 * @param color The color of the faces.
 * @return Nothing.
 */
static void game_draw_cube(float x, float z, float size, Color color)
{
    Vector3 center = { x, size / 2.0f, z };
    DrawCube(center, size, size, size, color);
    DrawCubeWires(center, size, size, size, BLACK);
}

/**
 * @brief Draw three cubes side by side, each half the size of the last.
 * @return Nothing.
 */
static void game_draw_sizes(void)
{
    game_draw_cube(1.5f, -2.0f, 1.0f, ORANGE);
    game_draw_cube(3.0f, -2.0f, 0.5f, PURPLE);
    game_draw_cube(4.0f, -2.0f, 0.25f, PINK);
}

/**
 * @brief Draw four cubes of one size in a row that runs away along Z.
 * @return Nothing.
 */
static void game_draw_row(void)
{
    for (int i = 0; i < 4; i++) {
        game_draw_cube(-3.0f, 2.0f - 2.0f * (float)i, 0.5f, SKYBLUE);
    }
}

/**
 * @brief Draw the whole 3D scene: grid, axes, cubes and a sphere.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    DrawGrid(16, 1.0f);
    game_draw_axes();
    game_draw_sizes();
    game_draw_row();
    DrawSphere((Vector3){ 2.0f, 0.5f, 2.0f }, 0.5f, GOLD);
    EndMode3D();
}

/**
 * @brief Draw the camera's place, its range and the way it looks, as text.
 * @param eye The camera position.
 * @return Nothing.
 */
static void game_hud_camera(Vector3 eye)
{
    Vector3 to = Vector3Subtract(SCENE_CENTER, eye);
    Vector3 look = Vector3Normalize(to);
    DrawText(TextFormat("camera (%.2f, %.2f, %.2f)", eye.x, eye.y, eye.z), 20, 68, 18, RAYWHITE);
    DrawText(TextFormat("range %.2f m", Vector3Length(to)), 20, 92, 18, RAYWHITE);
    DrawText(TextFormat("look (%.2f, %.2f, %.2f)", look.x, look.y, look.z), 20, 116, 18, RAYWHITE);
}

/**
 * @brief Draw the screen overlay: the controls hint and the camera numbers.
 * @param game The game to read.
 * @return Nothing.
 */
static void game_hud(const Game *game)
{
    DrawText("Left/Right orbit, Up/Down height, Z/X zoom", 20, 20, 18, GRAY);
    DrawText(TextFormat("angle %.0f deg  height %.2f m  distance %.2f m", game->angle,
                        game->height, game->distance),
             20, 44, 18, RAYWHITE);
    game_hud_camera(game_eye(game));
}

/**
 * @brief Draw one whole frame: the 3D scene, then the screen text.
 * @param game The game to draw.
 * @return Nothing.
 */
static void game_draw(Game *game)
{
    Camera3D camera = game_camera(game);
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

Each function is taken in the order it appears in the file.

**The includes**

```c
#include "game.h"

#include <raymath.h>
#include <math.h>
```

The file's own header comes first, then a blank line, then the system headers. `raymath.h` gives `Vector3Add`, `Vector3Scale`, `Vector3Subtract`, `Vector3Length` and `Vector3Normalize`. `math.h` gives `sinf` and `cosf`. As it happens, `raymath.h` includes `math.h` for its own use, so the program would still build without the last line. It is written anyway: a file should name every header it uses itself, and not lean on what another header happens to bring in.

**`SCENE_CENTER`**

```c
/** The point the camera always looks at: half a meter above the origin. */
static const Vector3 SCENE_CENTER = { 0.0f, 0.5f, 0.0f };
```

A `Vector3` used as a **point**. `static` means only this file can see it. `const` means nothing may change it. It is the camera's target: the origin, lifted half a meter so that the camera looks at the middle of the cubes and not at their feet. The finished game marks its exit the same way, with `static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };` in `engine/game.c`.

**`game_open_window`**

```c
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 11: The 3D Camera");
    SetTargetFPS(60);
}
```

| Line | What it does |
| ---- | ------------ |
| `SetConfigFlags(FLAG_MSAA_4X_HINT);` | Asks for smoother edges on slanted lines. It must come before the window opens. With it off, the grid lines look like tiny staircases. |
| `InitWindow(1600, 900, ...);` | Opens a window 1600 pixels wide and 900 tall, with this title. |
| `SetTargetFPS(60);` | Asks for 60 frames a second, so `dt` is near 1/60. |

This is last week's function with a new title. Nothing about a window is different in 3D.

**`game_reset`**

```c
static void game_reset(Game *game)
{
    game->angle = 0.0f;
    game->height = 4.0f;
    game->distance = 12.0f;
}
```

The starting place of the camera. An angle of 0 puts it straight in front of the scene, on the +Z side. It is 4 m up and 12 m out. The arrow `->` reaches a field through a pointer, as in Week 8. Without this function the three fields would hold whatever junk was in memory, and the camera could start anywhere.

**`game_axis`**

```c
static float game_axis(int minus, int plus)
{
    float push = 0.0f;
    if (IsKeyDown(minus)) push -= 1.0f;
    if (IsKeyDown(plus)) push += 1.0f;
    return push;
}
```

This turns a pair of keys into one number. It is a shorter form of last week's `game_axis`, which took two keys for each direction. This one takes a single key for each.

| Line | What it does |
| ---- | ------------ |
| `float push = 0.0f;` | Start with no push at all. |
| `if (IsKeyDown(minus)) push -= 1.0f;` | `IsKeyDown` is true on every frame that the key is held. If the "minus" key is held, take 1 away. |
| `if (IsKeyDown(plus)) push += 1.0f;` | If the "plus" key is held, add 1. |
| `return push;` | Hand back -1, 0 or +1. |

Hold both keys and you get -1 + 1 = 0: they cancel out. The parameters are of type `int` because raylib's key names, such as `KEY_LEFT`, are whole numbers underneath. The function is used three times with three different pairs of keys. That is why it is a function and not six `if` lines.

**`game_clamp`**

```c
static float game_clamp(float value, float low, float high)
{
    if (value < low) return low;
    if (value > high) return high;
    return value;
}
```

To **clamp** a value is to hold it between two limits. This is last week's `game_clamp`, unchanged. If the value has gone below `low`, hand back `low`. If it has gone above `high`, hand back `high`. Otherwise hand it back as it is.

**`game_wrap`**

```c
static float game_wrap(float angle)
{
    if (angle >= 360.0f) return angle - 360.0f;
    if (angle < 0.0f) return angle + 360.0f;
    return angle;
}
```

An angle is different from a height. It has no wall to stop at: after 359 degrees comes 0 again. To **wrap** a value is to send it round to the other end when it passes a limit.

| Line | What it does |
| ---- | ------------ |
| `if (angle >= 360.0f) return angle - 360.0f;` | Past a full turn: take one turn off. 361 becomes 1. |
| `if (angle < 0.0f) return angle + 360.0f;` | Below zero: add one turn. -1 becomes 359. |
| `return angle;` | Already between 0 and 360: leave it alone. |

`sinf` and `cosf` would give the right answer for 361 degrees or for 100000 degrees without this function. The wrap is there for you: it keeps the number on the HUD easy to read.

**`game_update`**

```c
static void game_update(Game *game, float dt)
{
    game->angle += game_axis(KEY_LEFT, KEY_RIGHT) * ORBIT_TURN * dt;
    game->height += game_axis(KEY_DOWN, KEY_UP) * ORBIT_LIFT * dt;
    game->distance += game_axis(KEY_Z, KEY_X) * ORBIT_ZOOM * dt;
```

The update half of a frame. Each of the three lines has the same shape: **push × speed × dt**, added to one field.

Take the first line. `game_axis(KEY_LEFT, KEY_RIGHT)` is -1, 0 or +1. `ORBIT_TURN` is 64 degrees each second. `dt` is the seconds since the last frame, about 0.0167. So with Right held, the angle grows by 1 × 64 × 0.0167, which is about 1.07 degrees this frame. With Left held it shrinks by the same amount. With no key, the push is 0 and the whole product is 0: nothing moves.

The second line does the same for `height`, with Down as minus and Up as plus. The third does it for `distance`: Z brings the camera in (minus) and X sends it out (plus).

> **Watch out:** leave out the `* dt` and the angle would change by 64 degrees every **frame**. That is 3840 degrees a second, more than ten full turns. The scene would be a blur.

```c
    game->angle = game_wrap(game->angle);
    game->height = game_clamp(game->height, ORBIT_LOW, ORBIT_HIGH);
    game->distance = game_clamp(game->distance, ORBIT_NEAR, ORBIT_FAR);
}
```

After the keys have changed the numbers, put each number back inside its range. The angle is wrapped. The height and the distance are clamped. First change, then correct: it is the same order as last week, when the square moved first and was held inside the window second.

**`game_eye`**

```c
static Vector3 game_eye(const Game *game)
{
    float turn = game->angle * DEG2RAD;
    Vector3 ring = { sinf(turn), 0.0f, cosf(turn) };
    Vector3 flat = Vector3Scale(ring, game->distance);
    return Vector3Add(flat, (Vector3){ 0.0f, game->height, 0.0f });
}
```

These four lines are the heart of the week. They turn the three numbers into one point in the world. Every tool from Parts 2 and 3 is in them.

The parameter is `const Game *game`. You met `const` in Week 3. Here it is a promise: this function will **read** the game through the pointer and never change it. If a line inside tried to write to `game->angle`, the compiler would refuse to build.

| Line | What it does | With angle 45, height 4, distance 12 |
| ---- | ------------ | ------------------------------------ |
| `float turn = game->angle * DEG2RAD;` | Degrees to radians, because `sinf` and `cosf` want radians. | `turn` = 0.7854 |
| `Vector3 ring = { sinf(turn), 0.0f, cosf(turn) };` | A point on the circle of radius 1, flat on the floor: sin goes on X, 0 on Y, cos on Z. It is a unit vector. | `ring` = (0.7071, 0, 0.7071) |
| `Vector3 flat = Vector3Scale(ring, game->distance);` | Stretch the unit vector out to the real distance. Still on the floor. | `flat` = (8.49, 0, 8.49) |
| `return Vector3Add(flat, (Vector3){ 0.0f, game->height, 0.0f });` | Add an arrow that points straight up, as long as the height. Point + arrow = the camera's position. | (8.49, 4, 8.49) |

```
   step 1: ring                step 2: flat                 step 3: add the height

      a unit vector on            the same direction,          lifted straight up
      the circle of radius 1      12 times as long

          . - .                                                        o  eye
        .   |   .                                                      |
        .   +-o .   length 1         +-----------o  length 12          |  4 m
        .       .                                                      |
          ' - '                                                +-------+
```

Without the `* DEG2RAD` the camera would jump about wildly as the angle changed. Without the `Vector3Scale` the camera would sit 1 m from the middle, inside the scene. Without the `Vector3Add` it would lie on the floor.

**`game_camera`**

```c
static Camera3D game_camera(const Game *game)
{
    Camera3D camera = { 0 };
    camera.position = game_eye(game);
    camera.target = SCENE_CENTER;
    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
    camera.fovy = 70.0f;
    camera.projection = CAMERA_PERSPECTIVE;
    return camera;
}
```

This builds the camera for one frame. Put it beside `player_camera` from Part 6 and you will see the same function.

| Line | What it does |
| ---- | ------------ |
| `Camera3D camera = { 0 };` | Makes a new camera with **every** field set to zero. `{ 0 }` is a short way to zero a whole struct. It means no field is ever left holding junk, even if you forget to set one. |
| `camera.position = game_eye(game);` | Where the camera is: the point `game_eye` just worked out. |
| `camera.target = SCENE_CENTER;` | What it looks at: the middle of the scene. Because the target never moves, the scene stays in the middle of the screen however you fly. |
| `camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };` | Up is the +Y axis. The picture is upright. |
| `camera.fovy = 70.0f;` | The camera sees 70 degrees from the bottom of the picture to the top. |
| `camera.projection = CAMERA_PERSPECTIVE;` | Far things are drawn smaller. |
| `return camera;` | Hands the whole struct back to the caller. |

The function hands back a `Camera3D` by value, the way Week 7 handed back a struct. The camera is small (three vectors, a float and an int), so copying it once a frame costs nothing you could notice.

**`game_draw_axes`**

```c
static void game_draw_axes(void)
{
    Vector3 origin = { 0.0f, 0.0f, 0.0f };
    DrawLine3D(origin, (Vector3){ 4.0f, 0.0f, 0.0f }, RED);
    DrawLine3D(origin, (Vector3){ 0.0f, 4.0f, 0.0f }, GREEN);
    DrawLine3D(origin, (Vector3){ 0.0f, 0.0f, 4.0f }, BLUE);
}
```

| Line | What it does |
| ---- | ------------ |
| `Vector3 origin = { 0.0f, 0.0f, 0.0f };` | The point where all three lines start. It gets a name because it is used three times. |
| `DrawLine3D(origin, (Vector3){ 4.0f, 0.0f, 0.0f }, RED);` | A red line from the origin to the point 4 m along **X**. |
| `DrawLine3D(origin, (Vector3){ 0.0f, 4.0f, 0.0f }, GREEN);` | A green line from the origin to the point 4 m along **Y**: straight up. |
| `DrawLine3D(origin, (Vector3){ 0.0f, 0.0f, 4.0f }, BLUE);` | A blue line from the origin to the point 4 m along **Z**: toward where the camera starts. |

Each end point is a compound literal with a 4 in exactly one place. Look at which place, and you know which axis.

**`game_draw_cube`**

```c
static void game_draw_cube(float x, float z, float size, Color color)
{
    Vector3 center = { x, size / 2.0f, z };
    DrawCube(center, size, size, size, color);
    DrawCubeWires(center, size, size, size, BLACK);
}
```

One function that draws any cube standing on the floor. You give it where the cube is on the floor (`x` and `z`), how big it is, and its color.

| Line | What it does |
| ---- | ------------ |
| `Vector3 center = { x, size / 2.0f, z };` | The center of the cube. Its Y is half the size, so the bottom face sits exactly on the floor. The caller never has to think about it. |
| `DrawCube(center, size, size, size, color);` | The solid cube. Width, height and length are all `size`, which is what makes it a cube and not a box. |
| `DrawCubeWires(center, size, size, size, BLACK);` | The 12 edges in black, at the same place and size, so the shape can be seen. |

Without this function you would write those three lines for each of the seven cubes: 21 lines, and seven chances to get the height wrong.

**`game_draw_sizes`**

```c
static void game_draw_sizes(void)
{
    game_draw_cube(1.5f, -2.0f, 1.0f, ORANGE);
    game_draw_cube(3.0f, -2.0f, 0.5f, PURPLE);
    game_draw_cube(4.0f, -2.0f, 0.25f, PINK);
}
```

Three cubes in a row along X, all at z = -2. Each is half the size of the one before.

| Line | Where (x, z) | Size | Color |
| ---- | ------------ | ---- | ----- |
| First | (1.5, -2) | 1 m | Orange |
| Second | (3, -2) | 0.5 m | Purple |
| Third | (4, -2) | 0.25 m | Pink |

These three are at nearly the same distance from the camera, so when one looks smaller than another it is because it **is** smaller.

**`game_draw_row`**

```c
static void game_draw_row(void)
{
    for (int i = 0; i < 4; i++) {
        game_draw_cube(-3.0f, 2.0f - 2.0f * (float)i, 0.5f, SKYBLUE);
    }
}
```

Four cubes of the **same** size, in a row that runs away from the starting camera. The `for` loop from Week 5 counts `i` through 0, 1, 2 and 3.

The second argument is the cube's z. `(float)i` is a **cast**: it turns the `int` counter into a `float` before the arithmetic.

| `i` | z = 2 - 2 × `i` | The cube |
| --- | --------------- | -------- |
| 0 | 2 | Nearest to the starting camera |
| 1 | 0 | |
| 2 | -2 | |
| 3 | -4 | Farthest away |

These four are all 0.5 m. When one looks smaller than another, it is because it is **farther away**. The two rows together are the lesson of Part 4: you cannot tell size from distance by looking at one cube alone.

**`game_draw_world`**

```c
static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    DrawGrid(16, 1.0f);
    game_draw_axes();
    game_draw_sizes();
    game_draw_row();
    DrawSphere((Vector3){ 2.0f, 0.5f, 2.0f }, 0.5f, GOLD);
    EndMode3D();
}
```

| Line | What it does |
| ---- | ------------ |
| `BeginMode3D(camera);` | Start drawing in the 3D world, seen through this frame's camera. |
| `DrawGrid(16, 1.0f);` | The floor grid: 16 squares across, 1 m each, from -8 to +8. |
| `game_draw_axes();` | The red, green and blue axis lines. |
| `game_draw_sizes();` | The orange, purple and pink cubes. |
| `game_draw_row();` | The four sky-blue cubes. |
| `DrawSphere((Vector3){ 2.0f, 0.5f, 2.0f }, 0.5f, GOLD);` | A gold ball with a radius of 0.5 m. Its center is 0.5 m up, so it rests on the floor, just as a cube's center is lifted by half its size. |
| `EndMode3D();` | Back to flat drawing in pixels. |

This is the finished game's `game_draw_world` in small. This week's version takes only the camera, because the scene does not depend on anything in `Game`. When doors and drones arrive, it will take the game too.

**`game_hud_camera`**

```c
static void game_hud_camera(Vector3 eye)
{
    Vector3 to = Vector3Subtract(SCENE_CENTER, eye);
    Vector3 look = Vector3Normalize(to);
```

This function prints three facts about the camera, and it works two of them out with vector math. `eye` is the camera's position. `to` is the arrow **from the camera to the target**: the place you are going comes first. `look` is the same arrow shrunk to a length of 1: the pure direction the camera faces.

```c
    DrawText(TextFormat("camera (%.2f, %.2f, %.2f)", eye.x, eye.y, eye.z), 20, 68, 18, RAYWHITE);
```

`TextFormat` works like `printf` from Week 2, but it hands the text back and does not print it. `%.2f` shows a `float` with two digits after the point. So this builds text such as `camera (0.00, 4.00, 12.00)`. `DrawText` then draws it 20 pixels from the left and 68 from the top, 18 pixels tall, in near-white.

```c
    DrawText(TextFormat("range %.2f m", Vector3Length(to)), 20, 92, 18, RAYWHITE);
```

The **range** is the straight-line distance from the camera to its target: the length of the arrow `to`. It is not the same number as `distance`, which is measured along the floor. The range is the sloping side of the triangle in the side view at the top of this part.

```c
    DrawText(TextFormat("look (%.2f, %.2f, %.2f)", look.x, look.y, look.z), 20, 116, 18, RAYWHITE);
}
```

The unit vector the camera looks along. Each line of text is 24 pixels below the last: 68, 92, 116.

**`game_hud`**

```c
static void game_hud(const Game *game)
{
    DrawText("Left/Right orbit, Up/Down height, Z/X zoom", 20, 20, 18, GRAY);
    DrawText(TextFormat("angle %.0f deg  height %.2f m  distance %.2f m", game->angle,
                        game->height, game->distance),
             20, 44, 18, RAYWHITE);
    game_hud_camera(game_eye(game));
}
```

| Line | What it does |
| ---- | ------------ |
| `DrawText("Left/Right orbit, ...", 20, 20, 18, GRAY);` | The controls hint, in grey, at the top left. |
| `DrawText(TextFormat("angle %.0f deg ...", ...), 20, 44, 18, RAYWHITE);` | The three numbers the game stores. `%.0f` shows the angle with no digits after the point. The call is long, so it is folded over three lines. It is still one statement, ending at the one semicolon. |
| `game_hud_camera(game_eye(game));` | Work out the camera's position again and hand it to the function above, which draws the last three lines. |

So the HUD shows both sides of `game_eye`: the three numbers that go in, and the point that comes out. `game_eye` is called twice each frame, once for the camera and once for the HUD. It is four lines of arithmetic. Calling it twice is simpler than storing its answer, and both calls always agree.

**`game_draw`**

```c
static void game_draw(Game *game)
{
    Camera3D camera = game_camera(game);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(camera);
    game_hud(game);
    EndDrawing();
}
```

| Line | What it does |
| ---- | ------------ |
| `Camera3D camera = game_camera(game);` | Build this frame's camera from the three numbers. **New this week.** |
| `BeginDrawing();` | Start the frame. |
| `ClearBackground((Color){ 8, 10, 14, 255 });` | Wipe the last frame away to a very dark blue-grey. The four numbers are red, green, blue and alpha, each from 0 to 255. It is the same color the finished game uses. Without this line every frame would be drawn on top of the one before. |
| `game_draw_world(camera);` | The 3D scene. **New this week.** |
| `game_hud(game);` | The flat text, on top. |
| `EndDrawing();` | Show the finished frame, and wait so the game holds 60 frames a second. |

This is the frame diagram from the end of Part 5, in six lines. Compare it with the finished game's `game_draw`: only the first line differs, where the engine calls `player_camera(&game->player)`.

**`game_frame`**

```c
static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}
```

One frame: update, then draw. `GetFrameTime()` is the `dt` that reaches the three speed lines in `game_update`. Unchanged from last week.

**`game_start`**

```c
void game_start(Game *game)
{
    game_open_window();
    game_reset(game);
}
```

Open the window, then put the camera at its starting place. This function has no `static` in front, because `main.c` must be able to call it. Its Doxygen comment is in `game.h`.

**`game_run`**

```c
void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}
```

The game loop from Week 10, character for character. Run frames until the window is closed or Esc is pressed.

**`game_stop`**

```c
void game_stop(Game *game)
{
    (void)game;
    CloseWindow();
}
```

`CloseWindow()` closes the window and gives back everything raylib was holding.

The line `(void)game;` is new. This week `game_stop` has nothing to do with the game: there is nothing loaded to give back. But the function still takes the parameter, because later weeks will need it to unload models and sounds. A parameter that is never used earns a warning from `-Wextra`:

```
warning: unused parameter 'game' [-Wunused-parameter]
```

`(void)game;` is the standard way to say "I know, and I mean it". It reads the parameter and throws the value away. It does nothing when the program runs. Its only job is to keep the build free of warnings.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 11 game: open the game, run frames until the
 *       window closes, then clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 11 game: orbit a small 3D scene.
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

One include is enough. `main` only calls the three functions that `game.h` declares.

```c
int main(void)
{
    Game game;
```

The one `Game` variable. It lives in `main` for the whole run of the program. It is 12 bytes: three floats.

```c
    game_start(&game);
```

`&game` is the address of the game (Week 8). `game_start` opens the window and fills in the three fields through that address.

```c
    game_run(&game);
```

Runs frames until you close the window. The program spends nearly all of its life inside this one call.

```c
    game_stop(&game);
    return 0;
}
```

Close the window, and return 0 to tell macOS that all went well.

The body of this `main` is the same five lines as the finished game's `engine/main.c`. It will not change for the rest of the book. Everything new goes behind those three calls.

---

## Part 8: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: a 3D camera that orbits a scene.
#
# BRIEF:
# make        builds camera, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := camera

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week, and its header
SOURCES := main.c game.c
HEADERS := game.h

# Build the program by default
all: $(PROGRAM)

# Compile and link the program with raylib and the frameworks
$(PROGRAM): $(SOURCES) $(HEADERS)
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
| `PROGRAM := camera` | The name of the program to build. |
| `CC := cc` | The compiler to use: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | The compiler's switches: use the C17 standard, turn on every warning, and look for headers such as `raylib.h` and `raymath.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs for windows, input, sound and graphics. The `\` at the end of the first line joins it to the next. |
| `SOURCES := main.c game.c` | Every C file of the week. |
| `HEADERS := game.h` | The header. It is listed so that a change to `game.h` also causes a rebuild. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `camera`. |
| `$(PROGRAM): $(SOURCES) $(HEADERS)` | `camera` depends on the two C files and the header. If any is newer than `camera`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the rule's target, `camera`. This line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not names of files. |

Look for what is **not** there: no `-lm`. `game.c` calls `sinf` and `cosf`, and on a Mac the build needs no extra switch for them, as Part 3 explained. `raymath.h` needs no library either. Its functions are written out in full inside the header, so including it is enough.

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: a 3D camera that orbits a scene.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, camera.
# Give the word run to start the program after it is built.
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
SOURCES="main.c game.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o camera
echo "Built: camera"

# Run the program if asked to
if [ "${1:-}" = "run" ]; then
    ./camera
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| The `#` banner | Comments for people. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="main.c game.c"` | The same list of C files as in the `Makefile`. |
| `FRAMEWORKS="-framework Cocoa ..."` | The same macOS frameworks. |
| `cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o camera` | The same compile-and-link command, written out in full. |
| `echo "Built: camera"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./camera; fi` | If you typed `./build.sh run`, start the program after building it. `${1:-}` is the first word after the script's name, or nothing if there was none. |

---

## Part 9: Build and Run It

### Step 1: Go to the folder

```
cd WEEK011
```

### Step 2: Build

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o camera
```

If you would rather use the script, `./build.sh` runs the same command and then prints:

```
Built: camera
```

### Step 3: Predict, then run

> **Stop and predict:** the camera starts with an angle of 0, a height of 4 and a distance of 12. Before you run it, work out the three numbers on the `camera` line of the HUD. Which side of the green Y axis will the red X axis be on?

```
./camera
```

A window opens. Press **Esc** to quit.

At the same time raylib prints a log in the terminal. Most of it describes your Mac's graphics card. These lines are about your program:

```
INFO: Initializing raylib 6.2
INFO:     > Screen size:  1600 x 900
INFO: TIMER: Target time per frame: 16.667 milliseconds
```

| Line | What it proves |
| ---- | -------------- |
| `Initializing raylib 6.2` | `InitWindow` ran, and this is the raylib in `../lib`. |
| `Screen size:  1600 x 900` | The window is the size you asked for. |
| `Target time per frame: 16.667 milliseconds` | `SetTargetFPS(60)` ran. One second divided by 60 is 16.667 thousandths of a second: the `dt` you expect. |

When you press Esc, the last line of the log is:

```
INFO: Window closed successfully
```

That is `CloseWindow` in `game_stop`.

### Step 4: Check your prediction

The top-left corner of the window shows:

```
Left/Right orbit, Up/Down height, Z/X zoom
angle 0 deg  height 4.00 m  distance 12.00 m
camera (0.00, 4.00, 12.00)
range 12.50 m
look (0.00, -0.28, -0.96)
```

| HUD line | Where it comes from |
| -------- | ------------------- |
| `camera (0.00, 4.00, 12.00)` | x = sin(0) × 12 = 0. y = the height, 4. z = cos(0) × 12 = 12. |
| `range 12.50 m` | The length of (0, -3.5, -12), which you worked out in Part 2. |
| `look (0.00, -0.28, -0.96)` | That arrow divided by 12.5, also from Part 2. Slightly down (y is negative) and mostly away from you (z is negative). |

The red X axis is to the **right** of the green one. You are on the +Z side, looking toward -Z, so +X is on your right. That is the view the axes diagram in Part 1 was drawn from.

### Step 5: Fly

1. Hold **Right**. The camera swings round to the right, and the scene seems to turn the other way. Watch the angle climb at 64 degrees a second, and watch it start again from 0 after a full turn: that is `game_wrap`.
2. Stop near 90. The `camera` line is now close to `(12.00, 4.00, 0.00)`. All of the distance has moved from z to x.
3. Hold **Up**. The camera rises and tips down to keep the middle in view. The `look` line's middle number grows more negative.
4. Hold **Down** until it stops. The height sticks at 0.50: that is `game_clamp`.
5. Hold **Z**. The camera moves in and everything grows. It stops at a distance of 2.00.
6. Hold **X**. The camera backs away and everything shrinks. Nothing in the scene has changed size.

> **Try it:** hold Right and never let go. The numbers on the `camera` line trace the table from Part 3: x climbs to 12 and falls back while z falls to -12 and climbs back. You are watching sin and cos.

### Step 6: Clean up

```
make clean
```

```
rm -f camera
```

---

## Part 10: Watch It Run

The first three pictures were taken in this week's `camera` program, with the camera set to three different places.

![The scene from straight in front: a grid floor, a row of four blue cubes on the left that shrink with distance, three cubes of different sizes on the right, a gold ball, and the three colored axis lines.](img/WEEK011-FIG01.png)

**Figure 1.** The starting view: angle 0, height 4, distance 12. Look for:

- The HUD at the top left. It reads `camera (0.00, 4.00, 12.00)`, `range 12.50 m` and `look (0.00, -0.28, -0.96)`: the numbers you worked out by hand.
- The green Y axis standing straight up in the middle, and the red X axis running to the **right** from its foot. The blue Z axis points straight at the camera, so you see it almost end on, as a short faint line running down from the same spot.
- The four sky-blue cubes on the left. They are all 0.5 m. The nearest looks the biggest and each one behind it looks smaller. That is perspective.
- The orange, purple and pink cubes on the right. They stand side by side at the same distance, so here the difference you see is real: 1 m, 0.5 m and 0.25 m.
- The grid. Every square is 1 m, yet the near squares are drawn far wider than the far ones.
- The gold ball. With no lighting it is one flat color, so it looks like a disc.

![The same scene from a corner and higher up: the grid is now a diamond and the red and blue axes run toward the viewer on either side.](img/WEEK011-FIG02.png)

**Figure 2.** Angle 45, height 6, distance 10. Look for:

- `camera (7.07, 6.00, 7.07)` on the HUD. Both x and z are 10 × 0.7071.
- The grid is now seen from one corner, so it looks like a diamond. Nothing in the world turned. The camera moved an eighth of the way round its circle.
- Both floor axes are now clear: red X runs down to the right and blue Z runs down to the left, each coming toward the camera.
- The gold ball is the nearest thing to the camera and is drawn in front of the grid lines behind it.
- The row of blue cubes now runs away toward the top of the picture, and they still shrink with distance.

![The scene from low down and close in, on the far side: a large orange cube in the middle with purple and pink cubes in front of it and blue cubes behind.](img/WEEK011-FIG03.png)

**Figure 3.** Angle 135, height 1.5, distance 7: low, close, and round the back. Look for:

- `camera (4.95, 1.50, -4.95)` on the HUD. The z is **negative**: the camera has gone past the 90 degree mark to the far side of the scene.
- The size cubes are now the nearest things, and the order has flipped. The pink cube is on the left and the orange one is on the right, because you are looking from behind.
- The orange cube fills a large part of the picture. It is still 1 m. The camera is simply close to it.
- Count the blue cubes: you can see only three, and one of those is peeking out from behind the orange cube. The fourth is completely hidden behind it. That is the depth buffer at work. The blue cubes are drawn **after** the orange one in the code, and they are still hidden, because the orange cube is nearer.
- From this low the grid lines squeeze together toward the horizon.

![The finished game seen from the player's eye: a checkered floor running away to a steel door, with two red drones, crates, a gold gear on a pedestal and a gun at the bottom right.](img/WEEK011-FIG04.png)

**Figure 4.** The **finished** game at the end of the book, not this week's program. It shows many things you have not built yet. Look only for this week's ideas:

- The checkered floor. Every tile is the same size in the world. The near tiles are drawn large and the far ones small. It is your grid, with a texture on it.
- The picture is upright and you are looking from about head height: `up` is (0, 1, 0) and the camera's `position` is the player's eye, 1.7 m above the floor.
- The door in the middle of the far wall is in the middle of the screen. The camera's `target` is straight ahead of the eye.
- The white and grey text at the top left sits on top of everything in the room. It was drawn after `EndMode3D`, in pixels.

It is the same `Camera3D`, with the same five fields and the same 70 degree field of view. Only `position` and `target` come from somewhere else.

---

## Your Turn

**1. Easy: a telescope and a fisheye.** In `game_camera`, change `camera.fovy` from `70.0f` to `30.0f`. Rebuild and run. Then try `110.0f`. In each case, does the scene look bigger or smaller? The HUD numbers do not change at all. Why not? Put it back to `70.0f` when you are done.

**2. Easy: a new starting place.** Change `game_reset` so the camera starts at an angle of 45, a height of 6 and a distance of 10. Predict the `camera` line of the HUD first, then run it and compare it with Figure 2.

**3. Medium: a fourth size.** Add a fourth cube to `game_draw_sizes`, half the size of the pink one, standing at x = 4.5 and z = -2. What is its size? At what height is its center, and which function works that out for you?

**4. Medium: check the circle.** The camera's position, with its `y` set to 0, is an arrow lying on the floor. Its length should always equal `distance`. Add one more line of text to `game_hud_camera` that prints `Vector3Length` of that flat arrow. Fly around. Does it always match? Remember the eight-line rule.

**5. Medium: a camera that flies itself.** Add one line to `game_update` so the camera orbits slowly by itself at 16 degrees a second, even when no key is held. The arrow keys must still work. What happens now when you hold Left, and how fast?

**6. Hard: switch perspective off.** In `game_camera`, change the projection to `CAMERA_ORTHOGRAPHIC` and set `fovy` to `12.0f`. (In this mode `fovy` is no longer an angle. It is the height of the view in meters.) Run it. Look at the four blue cubes and at the grid lines. What has changed, and why does the scene now look flat?

**7. Game: stand in the scene.** Make a first-person camera, as a preview of next week. In `game_camera`, put the camera at the fixed point (0, 1.7, 6): eye height, standing on the floor. Work out a look arrow from the angle, `{ sinf(turn), 0.0f, -cosf(turn) }`, and set the target to the position **plus** that arrow with `Vector3Add`. Now Left and Right turn your head. Why is there a minus sign on the `cosf`?

---

## Review

1. Which way does each of the three axes point in this game, and what is one unit?
2. A `Vector3` can mean two different things. What are they?
3. What does `Vector3Subtract(b, a)` give you, in words?
4. What is a unit vector, and which raymath function makes one?
5. The camera is at (0, 4, 12) and looks at (0, 0.5, 0). Show that the range is 12.5 m.
6. What is `DEG2RAD` for, and what goes wrong without it?
7. In `game_eye`, why does `sinf` go on X and `cosf` on Z?
8. Name the five fields of `Camera3D` and say in a few words what each one sets.
9. Why does a far cube look smaller than a near cube of the same size?
10. Why is the HUD drawn after `EndMode3D`, and what two things does that give you?

The answers are at the end of the book.

---

## Key Takeaways

1. The world is 3D and measured in meters: X to the right, Y up, Z toward you. Forward is minus Z.
2. A `Vector3` is three floats. It can be a point (where something is) or an arrow (which way and how far).
3. Point + arrow = a new point. "Start here, go this far in that direction" is `Vector3Add(here, Vector3Scale(direction, how_far))`.
4. The arrow from A to B is B minus A. Its length is the distance between them.
5. A unit vector has a length of 1. Normalizing keeps a direction and throws away its length.
6. `sinf` and `cosf` take radians. Multiply degrees by `DEG2RAD` first.
7. (sin, cos) of an angle is a point on a circle of radius 1. Scale it to get a circle of any size.
8. A camera is five answers: where it is, what it looks at, which way is up, how wide it sees, and which projection it uses.
9. With perspective, twice as far away means half as big on the screen. The camera does this, not your code.
10. The world does not move. The camera does.
11. Draw the 3D world between `BeginMode3D` and `EndMode3D`. The depth buffer puts near things in front, whatever the order.
12. Draw the HUD after `EndMode3D`, in pixels, so it lies on top and stays still.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **2D** | Having two dimensions: across and up or down. A flat screen. |
| **3D** | Having three dimensions: across, up, and toward you. |
| **Angle** | How far something has turned. |
| **Axis** | One of the named measuring directions of the world: X, Y or Z. The plural is axes. |
| **Binary fraction** | A fraction such as 1/2, 1/4 or 1/8, or a sum of them. A `float` holds these exactly. |
| **Camera** | The set of numbers that decides which 3D point lands on which pixel. |
| **Cast** | Writing a type in round brackets before a value to turn it into that type, as in `(float)i`. |
| **Clamp** | To hold a value between a low limit and a high limit. |
| **Component** | One of the three numbers of a vector: x, y or z. |
| **Compound literal** | A struct value built on the spot with no variable name, as in `(Vector3){ 0, 1, 0 }`. |
| **Cosine** | For an angle, how far a point on a circle of radius 1 lies along the starting axis. `cosf` in C. |
| **Degree** | A unit of angle. A full turn is 360 degrees. |
| **Depth** | How far something is from the camera along its line of sight. |
| **Depth buffer** | A number kept for every pixel: the depth of the nearest thing drawn there so far. |
| **Dimension** | A direction you can measure along. |
| **Direction** | A vector used as an arrow: which way, and how far, to go. |
| **Field of view** | How wide an angle the camera sees. `fovy` is that angle from bottom to top. |
| **HUD** | Heads-up display: the flat text and shapes drawn over the 3D view. |
| **Length** | How long a vector is: the square root of x² + y² + z². |
| **Math library** | The part of C that holds `sinf`, `cosf` and `sqrtf`, declared in `math.h`. |
| **Meter** | The unit of the 3D world. One unit is one meter. |
| **Normalizing** | Dividing a vector by its own length, so that it has a length of 1. |
| **Orbit** | To go round something in a circle while facing it. |
| **Origin** | The point (0, 0, 0), where the three axes meet. |
| **Orthographic** | A projection in which distance does not change size. |
| **Perspective** | A projection in which far things are drawn smaller. |
| **Point** | A vector used as a place: where something is. |
| **Projection** | The rule for squashing the 3D world onto the flat screen. |
| **Pythagorean theorem** | In a triangle with a square corner, a² + b² = c². It gives the length of a vector. |
| **Radian** | The unit of angle that C's math functions use. A full turn is 2 × π radians. |
| **Range** | Here, the straight-line distance from the camera to its target. |
| **Scalar** | A plain single number, as opposed to a vector. |
| **Scale** | To multiply every component of a vector by the same number. |
| **Screen** | The flat picture, measured in pixels. |
| **Sine** | For an angle, how far a point on a circle of radius 1 has moved sideways. `sinf` in C. |
| **Unit vector** | A vector with a length of exactly 1. |
| **Vector** | Something with a direction and a length. In C here, a `Vector3`. |
| **View frustum** | The pyramid-shaped piece of the world that a perspective camera can see. |
| **World** | The 3D space where things really are, measured in meters. |
| **Wrap** | To send a value round to the other end of its range when it passes a limit. |

---

Next: [Week 11a — Every Line and Every Step in LLDB](WEEK011a.md).
