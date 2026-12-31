# Week 22: The Way Out: An Exit Pillar and Winning the Game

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

- Say what a **goal** and a **win condition** are, and write this game's win condition as two tests in C
- Keep the game's **state** as data: one `int` named `won` in the `Game` struct
- Draw the game as a tiny **state machine** with two states, playing and won
- Model the **exit pillar** in Blender from seven boxes, with the script `build_exit` and by hand
- Explain why the pillar has four separate side panels, and read the `Z-FIGHT` message that two crossed panels cause
- Make the E key do the nearest useful thing: a door first, the exit second
- **Tint** one model red or green as it is drawn, and say how a tint multiplies a texture
- Draw a centered win message and stop the game's updates once it is won

This week belongs to **Chapter 22: The exit and winning** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 21

Last week you put three gold gears in the level and let the player pick them up.

- An `Item` is a position and one `int`, `taken`. It is 0 while the gear waits and 1 once the player has it.
- `items_init` copies the three starting gears into the game's own array and sets the count to 3.
- `items_collect` runs every frame. If the player stands within `ITEM_RANGE` (1.4 m) of a gear that is not taken, it sets `taken` to 1.
- `items_taken` adds up the `taken` values. That sum is the **inventory**: how many pieces the player holds.
- `game_draw_items` draws only the gears that are not taken, each one slowly spinning.
- The HUD shows the count: `Pieces: 0 / 3`.

```
   +------------------ Item ------------------+
   |  pos    (x, y, z)   where the gear floats |
   |  taken  0 or 1      1 once collected      |
   +-------------------------------------------+

   items_taken = taken[0] + taken[1] + taken[2]     0, 1, 2 or 3
```

The files `item.h` and `item.c` are in this week's folder exactly as you left them. This week's code calls `items_taken` four times, so here they are once more, to save you turning back.

### `item.h` (unchanged from Week 21)

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: item.h
 * Desc: The inventory pieces scattered through the rooms: the player must
 *       gather every one before the exit will open.
 * Created: 2026-12-30
 */

#ifndef ITEM_H
#define ITEM_H

#include <raylib.h>

/** The most inventory pieces the level can hold. */
#define ITEM_MAX 8
/** How near the player must be to pick a piece up, in meters. */
#define ITEM_RANGE 1.4f

/** @brief One inventory piece waiting in a room. */
typedef struct Item {
    Vector3 pos;  // Where the piece floats, in world space.
    int taken;    // One once the player has collected it.
} Item;

/**
 * @brief Fill in the level's inventory pieces and report how many.
 * @param items The array to fill, at least ITEM_MAX long.
 * @param count Set to the number of pieces placed.
 * @return Nothing.
 */
void items_init(Item items[], int *count);

/**
 * @brief Collect the nearest uncollected piece the player is standing on.
 * @param items The pieces.
 * @param count How many pieces there are.
 * @param player The player position.
 * @return One if a piece was collected this call, else zero.
 */
int items_collect(Item items[], int count, Vector3 player);

/**
 * @brief Count how many pieces have been collected.
 * @param items The pieces.
 * @param count How many pieces there are.
 * @return The number collected so far.
 */
int items_taken(Item items[], int count);

#endif /* ITEM_H */
```

### `item.c` (unchanged from Week 21)

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: item.c
 * Desc: The inventory pieces scattered through the rooms: the player must
 *       gather every one before the exit will open.
 * Created: 2026-12-30
 */

#include "item.h"

#include <raymath.h>

/** The pieces as they start: one in room A, one in B, one in C. */
static const Item ITEM_START[] = {
    { { 0.0f, 1.25f, -3.0f }, 0 },   // over the plinth in room A
    { { 0.0f, 1.25f, -12.5f }, 0 },  // over the plinth in room B
    { { 12.5f, 1.25f, 0.0f }, 0 },   // over the plinth in room D
};

/**
 * @brief Collect one piece if it is uncollected and close enough.
 * @param item The piece to try.
 * @param player The player position.
 * @return One if this piece was just collected, else zero.
 */
static int item_grab(Item *item, Vector3 player)
{
    if (item->taken) return 0;
    if (Vector3Distance(item->pos, player) > ITEM_RANGE) return 0;
    item->taken = 1;
    return 1;
}

void items_init(Item items[], int *count)
{
    *count = (int)(sizeof(ITEM_START) / sizeof(ITEM_START[0]));
    for (int i = 0; i < *count; i++) {
        items[i] = ITEM_START[i];
    }
}

int items_collect(Item items[], int count, Vector3 player)
{
    for (int i = 0; i < count; i++) {
        if (item_grab(&items[i], player)) return 1;
    }
    return 0;
}

int items_taken(Item items[], int count)
{
    int taken = 0;
    for (int i = 0; i < count; i++) {
        taken += items[i].taken;
    }
    return taken;
}
```

| Function | What it gives this week's code |
| -------- | ------------------------------ |
| `items_init` | Three gears, none taken. Called when the game resets. |
| `items_collect` | Sets `taken` on a gear the player walks into. Returns 1 on the frame it happens. |
| `items_taken` | The number of gears held so far. The exit asks for this number. |

So you can walk, open doors and collect things. But collect them for what? Nothing happens when you hold all three. The game has no end. This week you give it one.

---

## Part 1: A Game Needs a Goal

### What is a goal?

A **goal** is the thing the player is trying to do. Without one, a program you can walk around in is a toy. With one, it is a game. This game's goal fits in one sentence:

> Collect all three gears, then reach the exit.

A **win condition** is the goal written as a test the computer can check: a question with a yes or no answer. The computer cannot check "reach the exit". It can check these:

| The goal in words | The test in C |
| ----------------- | ------------- |
| The player is at the exit | The distance from the player to the exit is no more than 2.6 m |
| The player holds every gear | `items_taken` is not less than the number of gears |
| The player asks to leave | The E key was pressed this frame |

When all three are true on the same frame, the player has won.

### What is game state?

In Week 20 you met the word **state**: the values that describe one thing at one moment. A door's state was `open` and `target`. The **game state** is the same idea, one level up: it describes the whole game at one moment. Is it still being played? Is it over?

This week the game state is one `int` in the `Game` struct:

```c
    int won;               // One once the exit has been reached.
```

An `int` that only ever holds 0 or 1 and answers one yes-or-no question is called a **flag**. `won` is 0 while you play and 1 once you have escaped. That one number decides what every frame does.

### What is a state machine?

A **state machine** is a way to describe something that is always in exactly one of a small set of states, and that moves from one state to another only when a named thing happens. Each move is called a **transition**. You can draw any state machine with boxes for the states and arrows for the transitions.

Here is this week's whole game:

```
                   E pressed at the pillar,
                   holding fewer than 3 gears
                        +---------+
                        |         |    (nothing changes)
                        v         |
   game_reset     +-----------------+   E pressed at the pillar,   +-----------+
   ------------>  |     PLAYING     |   holding 3 of 3 gears       |    WON    |
    won = 0       |     won == 0    | ---------------------------> |  won == 1 |
                  +-----------------+          won = 1             +-----------+
```

| State | `won` | What the update does | What the screen shows |
| ----- | ----- | -------------------- | --------------------- |
| Playing | 0 | Move, use, pick up | The piece count and the controls hint |
| Won | 1 | Nothing at all | `YOU WIN` |

There are two states and one transition that matters. Notice that no arrow leaves **WON**. Once you have won, the game stays won until you close the window. The only thing that sets `won` back to 0 is `game_reset`, and this game calls `game_reset` once, when it starts.

> **Look deeper:** two states is the smallest state machine there is, so one flag is enough. Week 29 adds a third state, lost, with a second flag. A game with many states (a menu, a pause screen, several levels) usually keeps one `enum` variable that names the state. The drawing is the same: boxes and arrows.

### Why keep the state as data?

You could try to work out "has the player won?" from other things each frame. Do not. Store the answer once, at the moment it becomes true, and let everything else read it.

| Who reads `won` | What it decides |
| --------------- | --------------- |
| `game_update` | Whether to run the frame's update at all |
| `game_hud_end` | Which text to draw |

One writer, two readers. If the update and the HUD each worked the answer out for themselves, they could disagree. Reading one stored value, they never can.

---

## Part 2: The Exit Pillar

### What is the exit?

The exit is a tall steel pillar in the middle of room C, the room furthest from where you start. It is a **prop**, like the door and the gears: a model the game draws that is not part of the walls and floor. It does not move. It does one thing a door cannot do: it changes **colour**. It is red while it is locked and green once you hold all three gears.

```
              x = 0             x = 6.25            x = 12.5

          +-----------------+----+-----------------+
          |                 |    |                 |
 z=-12.5  |     Room B     door 1     Room C       |
          |      gear       |    |    [PILLAR]     |
          +------door 2-----+----+------door 3-----+   z = -6.25
          |      gear       |    |                 |
 z=0      |     Room A     door 0     Room D       |
          |    (you start)  |    |      gear       |
          +-----------------+----+-----------------+
```

The gears are in rooms A, B and D. The pillar is in room C. To win you must visit every room, and you must open at least three of the four doors on the way.

### The seven boxes

The pillar is made of seven boxes. Remember that in this project **Y is up**: a size is (width along X, height along Y, depth along Z).

| Box | Center (x, y, z) | Size (x, y, z) | Material | What it is |
| --- | ---------------- | -------------- | -------- | ---------- |
| `Column` | (0, 0, 0) | 1.0 × 2.5 × 1.0 | `beacon` (light brushed steel) | The tall square shaft |
| `Base` | (0, -1.375, 0) | 1.25 × 0.25 × 1.25 | `trim` (dark steel) | A wider slab under the column |
| `Cap` | (0, 1.375, 0) | 1.25 × 0.25 × 1.25 | `trim` | The same slab on top |
| `PanelX-1.0` | (-0.53125, 0, 0) | 0.0625 × 1.0 × 0.5 | `trim` | A status panel on the -X side |
| `PanelX1.0` | (0.53125, 0, 0) | 0.0625 × 1.0 × 0.5 | `trim` | A status panel on the +X side |
| `PanelZ-1.0` | (0, 0, -0.53125) | 0.5 × 1.0 × 0.0625 | `trim` | A status panel on the -Z side |
| `PanelZ1.0` | (0, 0, 0.53125) | 0.5 × 1.0 × 0.0625 | `trim` | A status panel on the +Z side |

A **status panel** here is just a small dark plate on a side of the column. It gives the eye something to read as "a machine", and because the whole pillar is tinted, the plates go dark red or dark green with it.

```
   front view (meters, model space)            top view, cut through the middle

    1.5   +---------------------+                         PanelZ-1.0
          |         Cap         |                          +-----+
    1.25  +--+---------------+--+                    +-----+-----+-----+
             |               |                       |                 |
    0.5      |    +-----+    |               Panel  ++                 ++  Panel
             |    |     |    |               X-1.0  ||     Column      ||  X1.0
    0        |    |Panel|    |   <-- origin         ||     1.0 x 1.0   ||
             |    |     |    |                      ++                 ++
   -0.5      |    +-----+    |                       |                 |
             |    Column     |                       +-----+-----+-----+
   -1.25  +--+---------------+--+                          +-----+
          |        Base         |                         PanelZ1.0
   -1.5   +---------------------+
        -0.625  -0.5   0   0.5  0.625                each panel stands 0.0625 m
                                                     out from its side
```

Check the heights. The column runs from -1.25 to 1.25. The base's center is at -1.375 and it is 0.25 tall, so it runs from -1.5 to -1.25: it ends exactly where the column begins. The cap does the same on top. The whole pillar is 3.0 m tall, from -1.5 to 1.5, and its center is the origin.

That is why the game draws it at a height of 1.5. Put the model's center 1.5 m above the floor and its base lands exactly on the floor.

> **Stop and predict:** the walls are 4 m high. How much air is there between the top of the cap and the ceiling?

One meter: 4.0 - 3.0. The pillar stands free in the room, like a monument, and you can see the lamp above it.

### Why is the column light steel?

Look at the material names. The base, cap and panels use `trim`, the same dark steel as the door's panel. The column uses its own material, `beacon`. Here is its line in the table `PROP_SETS` at the top of `engine/build_props.py`:

```python
    "beacon": ("Metal032", (1.0, 1.0, 1.0)),        # the exit column the engine tints
```

`Metal032` is a pale, brushed steel. The comment tells you why it was chosen: **the engine tints it**. You will see in Part 6 that a tint can only take light away, never add it. A tint on a dark surface gives a dark, muddy result. A tint on a pale surface gives a clear colour. So the big faces of the column are pale on purpose, to carry the red and the green.

### Why is the pillar the same on every side?

The player can walk right round the pillar and can come into room C through either of two doors. A status panel on only one side would be hidden half the time. With one on each of the four sides, the pillar looks the same from every corner of the room. This is the same reason the door was symmetric in Week 20.

### The four figures

The figures below were rendered by the small script `exit_figs.py` in this week's folder. It builds the pillar in three stages, in plain grey clay.

![A plain grey square column floating just above a grey floor.](img/WEEK022-FIG01.png)

**Figure 1.** The column alone. It is one box, 1.0 m square and 2.5 m tall. Look at its foot: it hangs a little above the floor, with a shadow under it. The floor of the picture is at -1.5 and the column stops at -1.25. That quarter-meter gap is where the base goes.

![The column with a wider slab under it and the same slab on top.](img/WEEK022-FIG02.png)

**Figure 2.** The base and the cap added. Each is a flat slab, 1.25 m square and 0.25 m thick, so it sticks out an eighth of a meter past the column on every side. The pillar now stands on the floor.

![The pillar with a small flat panel standing out from each of the two sides in view.](img/WEEK022-FIG03.png)

**Figure 3.** The four status panels added. You can see two of them, one on each side that faces the camera. Each is half a meter wide, a meter tall, and stands a sixteenth of a meter out from the column. The other two are on the far sides.

![The finished pillar: a blue-grey steel column with a black tiled base, cap and panels.](img/WEEK022-FIG04.png)

**Figure 4.** The finished pillar, built by the real `build_exit` with its real materials. The column is smooth blue-grey steel. The base, the cap and the panels are dark steel plate with fine seams. This is the pillar with **no tint**. In the game you never see it like this: it is always drawn red or green.

---

## Part 3: `build_exit` Line by Line

The pillar is built by one short function in `engine/build_props.py`. Here it is in full:

```python
def build_exit(mats: dict[str, bpy.types.Material]) -> None:
    """Build the exit pillar: a square column with a base, a cap and panels.

    The engine tints the whole pillar green or red to show whether it is open,
    so the column is light steel that the tint reads clearly on. A status panel
    on each of the four sides keeps it the same from every room corner.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    bl.add_box("Column", (0.0, 0.0, 0.0), (1.0, 2.5, 1.0), mats["beacon"])
    bl.add_box("Base", (0.0, -1.375, 0.0), (1.25, 0.25, 1.25), mats["trim"])
    bl.add_box("Cap", (0.0, 1.375, 0.0), (1.25, 0.25, 1.25), mats["trim"])
    for sign in (-1.0, 1.0):
        bl.add_box(f"PanelX{sign}", (sign * 0.53125, 0.0, 0.0), (0.0625, 1.0, 0.5), mats["trim"])
        bl.add_box(f"PanelZ{sign}", (0.0, 0.0, sign * 0.53125), (0.5, 1.0, 0.0625), mats["trim"])
    bl.check_coplanar()
```

### Breaking Down the Code

```python
def build_exit(mats: dict[str, bpy.types.Material]) -> None:
```

This starts a function named `build_exit`. Like `build_door`, it takes the dictionary of materials, `mats`, and hands nothing back. It does its work by adding objects to the Blender scene.

```python
    """Build the exit pillar: a square column with a base, a cap and panels.
    ...
    """
```

The docstring. It states the two design rules from Part 2: the column is light so the tint shows, and there is a panel on each of the four sides.

```python
    bl.add_box("Column", (0.0, 0.0, 0.0), (1.0, 2.5, 1.0), mats["beacon"])
```

`bl.add_box` is the same function that built the walls and the door: a name, a center, a size and a material. This line adds the column, centered on the origin, in the pale `beacon` steel. Without it there is nothing to tint.

```python
    bl.add_box("Base", (0.0, -1.375, 0.0), (1.25, 0.25, 1.25), mats["trim"])
    bl.add_box("Cap", (0.0, 1.375, 0.0), (1.25, 0.25, 1.25), mats["trim"])
```

Two slabs of the same size, one below the column and one above. The only difference is the sign of the Y in the center: -1.375 and 1.375. Each slab **touches** the column: the top of the base and the bottom of the column are both at -1.25. That is not z-fighting. The base's top face looks **up** and the column's bottom face looks **down**. Two faces only fight when they lie in the same plane **and** look the same way. Here the column simply stands on the base, and where they meet neither face can be seen.

```python
    for sign in (-1.0, 1.0):
```

A loop that runs its body twice: once with `sign` equal to -1.0 and once with 1.0. `(-1.0, 1.0)` is a **tuple**, a fixed list of values in round brackets. Looping over a sign is a tidy way to build two mirror-image things with one piece of code.

```python
        bl.add_box(f"PanelX{sign}", (sign * 0.53125, 0.0, 0.0), (0.0625, 1.0, 0.5), mats["trim"])
```

This adds a panel on a side that faces along X. Take the pieces one at a time.

| Piece | What it gives |
| ----- | ------------- |
| `f"PanelX{sign}"` | An **f-string**: text with a value dropped into the curly braces. It gives the names `PanelX-1.0` and `PanelX1.0`. Every object needs its own name. |
| `sign * 0.53125` | The X of the center: -0.53125 the first time round, 0.53125 the second. |
| `(0.0625, 1.0, 0.5)` | The size: thin along X, 1 m tall, half a meter wide along Z. |

Where does 0.53125 come from? The column's side face is at X = 0.5. The panel is 0.0625 thick, so half of it is 0.03125. Put the panel's center at 0.5 + 0.03125 = 0.53125 and its back face sits exactly on the column's side, at 0.5, and its front face is at 0.5625.

```python
        bl.add_box(f"PanelZ{sign}", (0.0, 0.0, sign * 0.53125), (0.5, 1.0, 0.0625), mats["trim"])
```

The same thing for a side that faces along Z. The shift moves from the X of the center to the Z, and the thin size moves from X to Z. Two trips round the loop, two boxes each trip: four panels.

```python
    bl.check_coplanar()
```

The automatic test from Week 20. It compares every pair of the seven boxes. If two of them show the same plane to the viewer, it stops the build. For the pillar it prints:

```
coplanar check: 7 boxes, 0 visible coplanar pairs
```

> **Try it:** every number in `build_exit` is a multiple of 1/32 of a meter. Check the odd-looking one: 0.53125 × 32 = 17. The computer stores such numbers exactly, so a mirrored panel is a perfect mirror.

### Why four separate panels?

Four `add_box` calls for four panels looks like the long way round. In Week 20 you learned a neat trick: the door's panel was **one** box pushed right through the slab, so it came out on both faces at once. Why not do that here? One long box through the column along X would give both X panels. A second through the column along Z would give both Z panels. Two boxes, not four.

```
   top view: TWO long panels, each pushed through the column

                    +-----+
                    |     |
              +-----|- - -|-----+
              |     :     :     |
        +-----+ - - +-----+ - - +-----+   <-- PanelX: 1.125 long in X
        |     :     |/////|     :     |
        +-----+ - - +-----+ - - +-----+
              |     :     :     |          the shaded square in the middle is
              +-----|- - -|-----+          inside BOTH panels
                    |     |
                    +-----+
                       ^
                       PanelZ: 1.125 long in Z
```

Here is that idea as code:

```python
    bl.add_box("PanelX", (0.0, 0.0, 0.0), (1.125, 1.0, 0.5), mats["trim"])
    bl.add_box("PanelZ", (0.0, 0.0, 0.0), (0.5, 1.0, 1.125), mats["trim"])
```

> **Stop and predict:** both boxes are 1.0 m tall and both are centered on the origin. Where is the top face of each one?

Both top faces are at Y = 0.5. Both look up. And the two boxes cross in the middle, so those two faces overlap in a half-meter square. Same plane, same direction, real overlap: that is exactly a z-fight. The check says so. This is its real output for the two-panel pillar:

```
coplanar check: 5 boxes, 2 visible coplanar pairs
Z-FIGHT: PanelX / PanelZ axis 1 at 0.5; PanelX / PanelZ axis 1 at -0.5
```

Read the message. `axis 1` is Y (the axes are numbered 0, 1, 2 for X, Y, Z). The tops fight at Y = 0.5 and the bottoms fight at Y = -0.5. The build stops and no file is written.

Now, you might say: that square is **inside the column**. Nobody could ever see it. That is true. But the check does not know what is hidden inside what. It only knows that two faces share a plane, and its rule is strict on purpose: a strict rule with no exceptions is one you can trust on every build.

The four separate panels obey the rule with no argument:

| Pair | Why they cannot fight |
| ---- | --------------------- |
| `PanelX-1.0` and `PanelX1.0` | Their tops are both at Y = 0.5, but one is at X below -0.5 and the other at X above 0.5. They do not overlap. |
| A `PanelX` and a `PanelZ` | The X panel lies at X beyond ±0.5. The Z panel only reaches X = ±0.25. They do not overlap. |
| Any panel and the column | The panel's front face is at 0.5625. The column's is at 0.5. Different planes. |
| Any panel and the base or cap | The panels stop at Y = ±0.5. The slabs start at Y = ±1.25. Nowhere near. |

> **Watch out:** "it is hidden anyway" is how flickering faces get into games. A later change, such as a thinner column, can uncover what used to be hidden. Four small boxes cost almost nothing. A rule you never have to think about is worth a lot.

### What happens after `build_exit`?

As with the door, `build_exit` only makes the boxes. `build_one` in the same file does the rest:

```python
    bl.clear_scene()
    builder(prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    export_glb(name)
```

| Line | What it does for the pillar |
| ---- | --------------------------- |
| `bl.clear_scene()` | Empties the scene, and empties the list of boxes that `check_coplanar` reads. |
| `builder(prop_materials())` | Makes the materials, then calls `build_exit`. |
| `bl.bevel_all(width=bevel)` | Rounds every edge by 1/64 m. |
| `bl.uv_all()` | Lays the textures onto the boxes. |
| `export_glb(name)` | Writes the scene to `engine/assets/exit.glb`. |

And the line in `main` that asks for it:

```python
    build_one("exit", build_exit)
```

`"exit"` is the file name without its ending. `build_exit` is passed **without brackets**: the function itself is handed over, to be called later inside `build_one`.

### Run the build headless

From the `engine` folder, the same command as in Week 20:

```
cd engine
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_props.py
```

It rebuilds every prop of the finished game and writes the same files again. Among Blender's many lines, just before the pillar is written, is the line `coplanar check: 7 boxes, 0 visible coplanar pairs`.

### Render the figures yourself

The four figures in Part 2 come from `exit_figs.py` in this week's folder. It works the same way as last week's and Week 20's figure scripts: it adds `../engine` to Python's search path, imports `build_level.py`, `build_props.py` and the render studio `book_render.py` as modules, builds the pillar a stage at a time from a table named `STAGES`, and renders a picture after each stage. Then it calls the real `bp.build_exit` and renders that. From the `WEEK022` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python exit_figs.py
```

It writes `img/WEEK022-FIG01.png` to `img/WEEK022-FIG04.png`. It does not touch the game's files. The third stage of its table is the four panels:

```python
    (
        ("PanelX-1.0", (-0.53125, 0.0, 0.0), (0.0625, 1.0, 0.5), DARK),
        ("PanelZ-1.0", (0.0, 0.0, -0.53125), (0.5, 1.0, 0.0625), DARK),
        ("PanelX1.0", (0.53125, 0.0, 0.0), (0.0625, 1.0, 0.5), DARK),
        ("PanelZ1.0", (0.0, 0.0, 0.53125), (0.5, 1.0, 0.0625), DARK),
    ),
```

Each row is a name, a center, a size and a clay colour. One of this week's exercises asks you to swap these four rows for the two crossed panels and watch the check stop you.

---

## Part 4: The Same Pillar by Hand in the Blender Window

Here is every click to build the pillar with the mouse. Save your work under a new name, such as `exit_mine.glb`, so you do not replace the game's pillar until you are happy.

> **Watch out:** as in Week 20, Blender's own window treats **Z** as up and this project treats **Y** as up. Type the numbers exactly as they are given here and the pillar will look as if it is lying on its side on Blender's grid. That is correct. The export step keeps the axes as you typed them, and the game stands the pillar up.

### Step 1: an empty scene

1. Open Blender. Choose **File > New > General**.
2. Move the mouse over the 3D view. Press **A** to select everything, then **X** and choose **Delete**.

### Step 2: the column

1. Press **Shift+A** and choose **Mesh > Cube**.
2. Press **N** to open the side panel. Click the **Item** tab.
3. Under **Dimensions**, type **X** `1`, **Y** `2.5`, **Z** `1`. Press **Tab** to move from box to box.
4. Check that **Location** is `0`, `0`, `0`.
5. Press **Ctrl+A** and choose **Scale** to apply the scale.
6. Press **F2**, type `Column`, and press **Return**.

You now have Figure 1.

### Step 3: the base and the cap

1. Press **Shift+A** and choose **Mesh > Cube**.
2. Set **Dimensions** to **X** `1.25`, **Y** `0.25`, **Z** `1.25`.
3. Set **Location** to **X** `0`, **Y** `-1.375`, **Z** `0`.
4. Press **Ctrl+A** and choose **Scale**. Press **F2** and name it `Base`.
5. With the base still selected, press **Shift+D** to **duplicate** it (make a copy), then press **Esc** so the copy stays where it is.
6. In the **Item** tab change the copy's **Location Y** from `-1.375` to `1.375`. Press **F2** and name it `Cap`.

You now have Figure 2.

### Step 4: the four panels

1. Press **Shift+A** and choose **Mesh > Cube**.
2. Set **Dimensions** to **X** `0.0625`, **Y** `1`, **Z** `0.5`.
3. Set **Location** to **X** `0.53125`, **Y** `0`, **Z** `0`.
4. Press **Ctrl+A** and choose **Scale**. Press **F2** and name it `PanelX1.0`.
5. Press **Shift+D**, then **Esc**. Change the copy's **Location X** to `-0.53125`. Name it `PanelX-1.0`.
6. Press **Shift+A** and choose **Mesh > Cube** once more.
7. Set **Dimensions** to **X** `0.5`, **Y** `1`, **Z** `0.0625`.
8. Set **Location** to **X** `0`, **Y** `0`, **Z** `0.53125`.
9. Press **Ctrl+A** and choose **Scale**. Name it `PanelZ1.0`.
10. Press **Shift+D**, then **Esc**. Change the copy's **Location Z** to `-0.53125`. Name it `PanelZ-1.0`.

You now have Figure 3. Orbit the view and check that there is a panel on all four sides.

| Object | Location (X, Y, Z) | Dimensions (X, Y, Z) |
| ------ | ------------------ | -------------------- |
| `Column` | 0, 0, 0 | 1, 2.5, 1 |
| `Base` | 0, -1.375, 0 | 1.25, 0.25, 1.25 |
| `Cap` | 0, 1.375, 0 | 1.25, 0.25, 1.25 |
| `PanelX1.0` | 0.53125, 0, 0 | 0.0625, 1, 0.5 |
| `PanelX-1.0` | -0.53125, 0, 0 | 0.0625, 1, 0.5 |
| `PanelZ1.0` | 0, 0, 0.53125 | 0.5, 1, 0.0625 |
| `PanelZ-1.0` | 0, 0, -0.53125 | 0.5, 1, 0.0625 |

### Step 5: round the edges

Do this for each of the seven objects, exactly as you did for the door:

1. Click the object to select it.
2. In the **Properties** editor on the right, click the blue wrench icon (**Modifiers**).
3. Click **Add Modifier > Generate > Bevel**. Set **Amount** to `0.015625 m` and **Segments** to `2`. Set **Limit Method** to **Angle** and the angle to `40°`.
4. Click **Add Modifier > Normals > Weighted Normal**.
5. In the 3D view, right-click the object and choose **Shade Smooth**.

### Step 6: materials

Give each object its material the way you did for the door: select the object, open the **Material** tab, click **New**, and connect the colour, roughness, metalness and normal pictures of the texture set to the **Principled BSDF** node. Leave the **Base Color** multiplier white. The game adds the red and the green later; the model itself has no colour of its own.

| Object | Texture set in `engine/textures/` |
| ------ | --------------------------------- |
| `Column` | `Metal032` |
| `Base`, `Cap` and the four panels | `MetalPlates004` |

Make the dark material once and pick it from the list for the other five objects. Two materials are enough for seven boxes.

### Step 7: export

1. Choose **File > Export > glTF 2.0 (.glb/.gltf)**.
2. Set **Format** to **glTF Binary (.glb)**.
3. Open **Transform** and **untick +Y Up**.
4. Open **Data > Mesh** and tick **Tangents**. Make sure **Apply Modifiers** is ticked.
5. Name the file `exit_mine.glb`, choose the `engine/assets` folder, and click **Export glTF 2.0**.

| By hand | In the script |
| ------- | ------------- |
| Shift+A, Mesh, Cube, type Dimensions and Location, apply Scale | `bl.add_box(name, center, size, material)` |
| Shift+D and change one sign | `for sign in (-1.0, 1.0):` |
| Look carefully for flickering faces | `bl.check_coplanar()` |
| Bevel and Weighted Normal modifiers, Shade Smooth | `bl.bevel_all()` |
| File, Export, glTF 2.0, untick +Y Up | `export_glb("exit")` |

> **Look deeper:** the loop over `sign` is the script's Shift+D. By hand you copy an object and flip one number. In code you write the object once and let the loop flip the number. If you later change the panel's height, the script changes all four at once. By hand you must remember to change four objects.

---

## Part 5: A Pillar You Cannot Walk Through

### Where does the pillar's collision come from?

A pillar you could walk through would feel like a ghost. It needs a **collision box**: a floor rectangle the player cannot enter. Here is the surprise of the week: you already have it. You have had it since Week 19.

Look at the last row of the table `WORLD_BOXES` in `world.c`:

```c
    { 11.875f, -13.125f, 13.125f, -11.875f },  // exit pillar, room C
```

A `Box` is `min_x`, `min_z`, `max_x`, `max_z`. So this box runs from 11.875 to 13.125 in X and from -13.125 to -11.875 in Z.

| Edge | Value | Sum |
| ---- | ----- | --- |
| `min_x` | 11.875 | 12.5 - 0.625 |
| `max_x` | 13.125 | 12.5 + 0.625 |
| `min_z` | -13.125 | -12.5 - 0.625 |
| `max_z` | -11.875 | -12.5 + 0.625 |

It is a square 1.25 m on a side, centered on (12.5, -12.5): the middle of room C. And 1.25 m is the width of the pillar's **base**, its widest part. The box was put there when the level was built. This is the last line of `build_furniture` in `engine/build_level.py`:

```python
    solid("exit pillar", (PITCH - 0.625, PITCH + 0.625), (-PITCH - 0.625, -PITCH + 0.625))
```

`solid` writes down a floor rectangle that nothing may walk into: a name, the low and high X, and the low and high Z. `PITCH` is the distance from one room's center to the next, 12.5 m. So the line says "a solid, 0.625 either side of (12.5, -12.5)". The level build prints each solid as a row for `WORLD_BOXES`.

```
   top view of the middle of room C (meters)

            x = 11.875      x = 13.125
                 |               |
   z = -13.125 --+---------------+
                 |  +---------+  |
                 |  |         |  |      outer square: the collision box
                 |  | column  |  |      and the pillar's base, 1.25 wide
                 |  |  1.0    |  |
                 |  +---------+  |      inner square: the column, 1.0 wide
   z = -11.875 --+---------------+

                         o   <-- the player, a circle of radius 0.35,
                                 stops 0.35 m from the outer square
```

So in Weeks 19, 20 and 21 there was an invisible solid square in the middle of room C. You may have bumped into it. This week you finally draw the thing that was standing there.

> **Look deeper:** the level's **shape** and the level's **solids** come from the same script, so they cannot drift apart. The pillar's own shape comes from a different script, `build_props.py`. That is why the pillar's base (1.25) and the solid (0.625 each side) are two numbers in two files that must agree. If you ever change one, change the other.

### Why is the collision in `world.c` and not in `game.c`?

A door's collision is in `door.c` because a door's collision **changes**: a shut door is solid and an open door is not. The pillar never moves and never opens. It is always solid. Something that is always solid belongs with the walls, the crates and the pedestals, where one loop, `world_collide`, already handles it. No new collision code is needed this week at all.

---

## Part 6: The Rules of the Exit in C

### Where is the exit, to the code?

One constant, at the top of `game.c`:

```c
/** Where the exit pillar stands, in the middle of room C. */
static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };
```

| Part | Value | Meaning |
| ---- | ----- | ------- |
| x | 12.5 | Room C's center in X |
| y | 1.5 | Half the pillar's 3.0 m height, so its base rests on the floor |
| z | -12.5 | Room C's center in Z |

This one point is used for two jobs: it is where the model is **drawn**, and it is where the reach is **measured from**. One constant for both means the place you see the pillar and the place you can use it can never disagree.

### How close is close enough?

```c
/** How near the player must be to use the exit, in meters. */
#define EXIT_RANGE 2.6f
```

The same 2.6 m as `DOOR_RANGE`. The test is one line:

```c
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
```

`Vector3Distance` gives the straight-line distance between two points in 3D. If that distance is more than 2.6, the function leaves at once.

```
   side view

      eye  o- - - - - - - - - - - - - - -+  y = 1.7
           |  \                          |
           |     \   distance            |
           |        \  (at most 2.6)     |
           |           \                 * EXIT_SPOT, y = 1.5
           |                             |
   --------+-----------------------------+--------- floor, y = 0
        player                         pillar
```

The player's eye is 1.7 m up and `EXIT_SPOT` is 1.5 m up, so the line is nearly level: it drops only 0.2 m. The reach along the floor is the square root of (2.6 × 2.6 - 0.2 × 0.2), which is about 2.59 m. Compare that with a door in Week 20. A door's center was on the floor, 1.7 m below the eye, and the same 2.6 gave a floor reach of only 1.97 m.

How near can you get? The collision box is 0.625 m from the pillar's center and your radius is 0.35 m, so walking straight at a side you stop 0.975 m from the center. Anywhere from there out to about 2.59 m, E reaches the exit.

### The 3 of 3 rule

```c
    if (items_taken(game->items, game->item_count) < game->item_count) {
        return;
    }
    game->won = 1;
```

`items_taken` counts the gears you hold. `game->item_count` is how many gears there are: 3. If you hold fewer than there are, the function leaves and nothing changes. Otherwise it reaches the last line and sets the flag.

Notice that the code never says `3`. It compares the count held with the count that exists. Add a fourth gear to `ITEM_START` and the exit asks for four with no change here.

### E does the nearest useful thing

There is one "use" key, E, and now two things it can use. The rule is: **try a door first; if no door was in reach, try the exit**.

```
                     E pressed this frame?
                        |            |
                       no           yes
                        |            |
                     (leave)    door in reach? ---- yes ---> toggle it, leave
                                     |
                                     no
                                     |
                                exit in reach? ---- no ----> leave
                                     |
                                    yes
                                     |
                                hold every gear? -- no ----> leave (still locked)
                                     |
                                    yes
                                     |
                                  won = 1
```

In Week 20, `door_toggle_near` handed back 1 if it toggled a door and 0 if it did not, and nothing read that answer. This week it is read. It is what tells `game_use` whether to go on to the exit.

> **Stop and predict:** could one press of E ever both toggle a door **and** win the game?

No, for two reasons. The code leaves as soon as a door is toggled. And the geometry never allows it: the nearest doors to the pillar are 6.25 m away, at (6.25, -12.5) and (12.5, -6.25), and neither reach is more than 2.6 m. You are never in reach of both at once.

### What is a tint?

A **tint** is a colour that a whole model is multiplied by as it is drawn. Every draw call you have written so far ended with `WHITE`. That was the tint. This week one of them is not white.

A colour on the screen is three numbers, for red, green and blue, each from 0 to 255. To tint, raylib multiplies each channel of the surface's own colour by the same channel of the tint, and divides by 255. So a tint channel of 255 means "keep all of this channel" and a channel of 0 means "remove all of it".

| Tint | Red kept | Green kept | Blue kept | Result |
| ---- | -------- | ---------- | --------- | ------ |
| `WHITE` (255, 255, 255) | all | all | all | No change |
| Locked (255, 70, 60) | all | about a quarter | about a quarter | Red |
| Open (60, 255, 150) | about a quarter | all | about three fifths | Green, a little toward blue |

Take one pale grey spot on the column, with the colour (200, 200, 200):

| Channel | Surface | × locked tint ÷ 255 | × open tint ÷ 255 |
| ------- | ------- | ------------------- | ----------------- |
| Red | 200 | 200 × 255 ÷ 255 = 200 | 200 × 60 ÷ 255 = 47 |
| Green | 200 | 200 × 70 ÷ 255 = 54 | 200 × 255 ÷ 255 = 200 |
| Blue | 200 | 200 × 60 ÷ 255 = 47 | 200 × 150 ÷ 255 = 117 |

The same grey becomes (200, 54, 47), a clear red, or (47, 200, 117), a clear green. The texture's detail is still there, because every spot is multiplied by the same tint: a light spot stays lighter than a dark spot.

Now do the same sum for a nearly black spot on a panel, (30, 30, 30). Locked, it becomes (30, 8, 7). That is still nearly black, with a faint red cast. **A tint can only take light away.** This is why the column is pale steel, and why the dark panels show as darker rectangles on it in both colours.

> **Look deeper:** the multiply happens inside the fragment shader you met when you lit the level. `engine/shaders/level.fs` has the line `vec3 albedo = pow(texture(texture0, fragTexCoord).rgb, vec3(2.2)) * colDiffuse.rgb;`. `colDiffuse` is the tint, handed to the shader by raylib as numbers from 0 to 1. The lighting is worked out **after** this line, so the tinted pillar is still lit and shaded by the room's lamp like everything else.

The whole of "red when locked, green when open" is these two lines:

```c
    int open = items_taken(game->items, game->item_count) >= game->item_count;
    Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };
```

There is no "pillar colour" variable stored anywhere. Each frame, the colour is worked out fresh from the inventory. The moment you pick up the third gear, wherever you are standing, the pillar is green on the very next frame.

> **Watch out:** this may look like it breaks the advice in Part 1, "store the answer once". It does not. `won` records something that **happened** (you pressed E at the right place and time), which cannot be worked out later from other values. "Is the pillar open?" is a plain fact about the inventory right now. A fact you can always recompute should be recomputed. A thing that happened must be stored.

---

## Part 7: The Code of This Week

The program of the week is named `escape`. It is last week's program with the exit and the win added. Thirteen files make it up:

| Files | From | Changed this week? |
| ----- | ---- | ------------------ |
| `box.h`, `box.c` | Week 19 | No |
| `world.h`, `world.c` | Week 19 | No |
| `player.h`, `player.c` | Week 12 | No |
| `door.h`, `door.c` | Week 20 | No |
| `item.h`, `item.c` | Week 21 | No |
| `game.h`, `game.c`, `main.c` | Every week | **Yes** |

Only the three `game` files change. Here is everything that is new in them, before you read them whole:

| Where | What is new this week |
| ----- | --------------------- |
| `game.h`, `Game` struct | Two fields: `exit_model` and `won` |
| `game.c`, top | `#include <raymath.h>`, `EXIT_SPOT`, `EXIT_RANGE` |
| `game_make_models` | One line: load `exit.glb` |
| `game_reset_state` | A new function: `won = 0` |
| `game_reset` | One line: call `game_reset_state` |
| `game_try_exit` | A new function: the win condition |
| `game_use` | Reads the answer of `door_toggle_near`, then tries the exit |
| `game_update` | One line at the top: stop if the game is won |
| `game_draw_exit` | A new function: the tinted pillar |
| `game_draw_world` | One line: call `game_draw_exit` |
| `game_hud_win` | A new function: the big `YOU WIN` |
| `game_hud_play` | The hint now ends `E for doors/exit` |
| `game_hud_end` | A new function: pick the text for the state |
| `game_hud` | Calls `game_hud_end` |
| `game_drop_models` | One line: unload the pillar |
| `game_open_window`, `main.c` | The window title and the comments name Week 22 |

Everything else is word for word what you had at the end of Week 21.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 22: the player, the doors, the
 *       inventory pieces, the exit pillar and the win state, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "door.h"
#include "item.h"
#include "player.h"

/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;         // Where the player is and the way they face.
    Door doors[DOOR_MAX];  // The sliding doors in the doorways.
    int door_count;        // How many doors are in use.
    Item items[ITEM_MAX];  // The inventory pieces to gather.
    int item_count;        // How many pieces are in use.
    Model door_model;      // The textured sliding blast-door leaf.
    Model item_model;      // The textured inventory gear.
    Model exit_model;      // The textured exit pillar, tinted by state.
    int won;               // One once the exit has been reached.
} Game;

/**
 * @brief Open the window, load the level and the prop models, and reset.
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
| `#include "door.h"`, `#include "item.h"`, `#include "player.h"` | The struct below holds doors, items and a player, so it must know all three types. |
| `Player player;` | The player: a position, a yaw and a pitch. |
| `Door doors[DOOR_MAX];` and `int door_count;` | The four doors and how many are in use. |
| `Item items[ITEM_MAX];` and `int item_count;` | The three gears and how many are in use. |
| `Model door_model;` and `Model item_model;` | The door and gear models from Weeks 20 and 21. |
| `Model exit_model;` | **New.** The pillar's shape and textures, loaded from `exit.glb`. The comment says "tinted by state": the model is the same grey steel always, and the colour is added as it is drawn. |
| `int won;` | **New.** The game state. 0 while playing, 1 once the exit has been reached. It is an `int` and not a `float` because there is nothing between "not yet" and "yes". |
| `game_start`, `game_run`, `game_stop` | The three public functions. `main` calls only these. They have not changed. |

The struct has grown a little every week, and `main.c` has never had to change because of it. `main` only ever passes the address of the whole `Game`. That is the reward for keeping everything in one struct.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 22: the player, the doors, the
 *       inventory pieces, the exit pillar and the win state, run as one loop.
 * Created: 2026-12-30
 */

#include "game.h"

#include "world.h"

#include <raymath.h>

/** Where the exit pillar stands, in the middle of room C. */
static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };

/** How near the player must be to use the exit, in meters. */
#define EXIT_RANGE 2.6f

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 22: The Way Out");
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
 * @brief Load the door, gear and exit models, each fully textured.
 * @param game The game that owns the models.
 * @return Nothing.
 */
static void game_make_models(Game *game)
{
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
    game->exit_model = game_prop_model("assets/exit.glb");
}

/**
 * @brief Reset the win state for a fresh game.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset_state(Game *game)
{
    game->won = 0;
}

/**
 * @brief Put the player, doors and inventory back to the start.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    game_reset_state(game);
}

/**
 * @brief Turn and walk the player, then hold them out of walls and doors.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    world_collide(&game->player.position, PLAYER_RADIUS);
    doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);
    doors_update(game->doors, game->door_count, dt);
}

/**
 * @brief Try the exit: win if the inventory is full, else leave it shut.
 * @param game The game to test.
 * @return Nothing.
 */
static void game_try_exit(Game *game)
{
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
    if (items_taken(game->items, game->item_count) < game->item_count) {
        return;
    }
    game->won = 1;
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
        return;
    }
    game_try_exit(game);
}

/**
 * @brief Collect a piece the player is standing on.
 * @param game The game to act on.
 * @return Nothing.
 */
static void game_pickups(Game *game)
{
    items_collect(game->items, game->item_count, game->player.position);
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
 * @brief Draw the whole 3D scene: level, doors, pieces and the exit.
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
 * @brief Draw the inventory count and the controls hint.
 * @param game The game to read the inventory from.
 * @return Nothing.
 */
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);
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
}

void game_stop(Game *game)
{
    game_drop_models(game);
    world_unload();
    CloseWindow();
}
```

### Breaking Down `game.c`

Each function is named in bold, in the order it appears in the file. Functions that are new or changed this week are marked **New** or **Changed**.

**The includes (Changed)**

```c
#include "game.h"

#include "world.h"

#include <raymath.h>
```

The file's own header, then `world.h` for the level functions, then one system header. `raymath.h` is new to this file. It gives `Vector3Distance`, which `game_try_exit` needs. Until now only `door.c` and `item.c` measured distances.

**`EXIT_SPOT` and `EXIT_RANGE` (New)**

```c
static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };
```

`static` means only this file can see it. `const` means nothing may change it. The three numbers are x, y and z: the middle of room C, 1.5 m up, as Part 6 explained.

```c
#define EXIT_RANGE 2.6f
```

How near the player must be, in meters. These two live in `game.c` and not in a header because no other file needs them. The exit is one fixed thing with no array and no struct, so it does not get a module of its own.

> **Look deeper:** why is one a `static const` and the other a `#define`? A `#define` is plain text swapped in before compiling, which is perfect for one number. A `Vector3` is three numbers in a struct, and a real named constant is the clean way to hold one. It also means LLDB can print `EXIT_SPOT` by name, as you will see in Week 22a.

**`game_open_window` (Changed)**

| Line | What it does |
| ---- | ------------ |
| `SetConfigFlags(FLAG_MSAA_4X_HINT);` | Asks for smoother edges. It must come before the window opens. |
| `InitWindow(1600, 900, "C From Zero - Week 22: The Way Out");` | Opens a window 1600 pixels wide and 900 tall. Only the title text is new. |
| `SetTargetFPS(60);` | Asks for 60 frames a second. |
| `DisableCursor();` | Hides the mouse pointer and keeps it inside the window, so the mouse can aim. |

**`game_crisp_tex`**

| Line | What it does |
| ---- | ------------ |
| `if (t->id == 0) return;` | An `id` of 0 means "no texture in this slot". Leave at once. |
| `GenTextureMipmaps(t);` | Makes smaller copies of the picture for use at a distance. |
| `SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);` | Picks the sharpest blending for surfaces seen at a slant. |

**`game_crisp`**

| Line | What it does |
| ---- | ------------ |
| `for (int i = 0; i < model.materialCount; i++) {` | For every material of the model. |
| `for (int m = 0; m < 12; m++)` | For each of a material's 12 texture slots. |
| `game_crisp_tex(&model.materials[i].maps[m].texture);` | Sharpen that slot's texture. Empty slots are skipped inside. |

**`game_prop_model`**

| Line | What it does |
| ---- | ------------ |
| `Model model = LoadModel(path);` | Reads the `.glb` file. |
| `game_crisp(model);` | Sharpens all its textures. |
| `for (int i = 0; i < model.materialCount; i++)` | For every material of the model. |
| `model.materials[i].shader = world_textured_shader();` | Give it the shader that lights the level, so the prop is lit like the room it stands in. |
| `world_mute_metal(model);` | Give any material that is not a metal the black metalness picture, as in Week 18. |
| `return model;` | Hand the finished model back. |

This function was written in Week 20 to load "any prop", and this is the third week it pays off. The pillar needs no loading code of its own.

**`game_make_models` (Changed)**

```c
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
    game->exit_model = game_prop_model("assets/exit.glb");
```

The first two lines are from Weeks 20 and 21. The third is new: load the pillar and keep it in the `Game`. The path is relative, so it is looked up from the working directory, which `main.c` sets to `../engine`. Without this line `exit_model` would hold whatever happened to be in memory, and drawing it would crash or draw rubbish.

**`game_reset_state` (New)**

```c
static void game_reset_state(Game *game)
{
    game->won = 0;
}
```

One line: the game has not been won. It looks too small to be a function. It is one because it is the single place that says what a **fresh game** means for the game state. A later week adds health, a score and more to this function, and every one of them starts here.

Why is the line needed at all? Look at `main.c`: the `Game` is declared with `Game game;` and nothing else. C does **not** fill a local variable with zeros for you. Until something writes to it, `game.won` holds whatever was left in that part of memory. If that happened to be a 7, the game would start already won: frozen, with `YOU WIN` on the screen. This line makes the start certain.

**`game_reset` (Changed)**

```c
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    game_reset_state(game);
```

Put the player at the start, shut the four doors, put the three gears back, and (new) clear the win flag. After these four lines the game is exactly as it is when the program begins. In the state machine drawing, this function is the arrow that points into **PLAYING**.

**`game_move`**

| Line | What it does |
| ---- | ------------ |
| `player_turn(&game->player, dt);` | Aim with the mouse or the arrow keys. |
| `player_walk(&game->player, dt);` | Move with W, A, S and D. |
| `world_collide(&game->player.position, PLAYER_RADIUS);` | Push the player out of every wall, crate and pedestal, **and out of the exit pillar**. Not one character of this line changed. The pillar's box was already in the table. |
| `doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);` | Push the player out of any shut door. |
| `doors_update(game->doors, game->door_count, dt);` | Slide every door one step toward its target. |

**`game_try_exit` (New)**

```c
static void game_try_exit(Game *game)
{
```

The win condition, in one function. It takes the game by address because it may change it. It hands nothing back: its only result is the flag.

```c
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
```

Test one: is the player near enough? If the distance is more than 2.6 m, leave. An `if` at the top of a function whose only job is to leave early is called a **guard clause**. It guards the rest of the function: every line below it can be sure the player is in reach.

```c
    if (items_taken(game->items, game->item_count) < game->item_count) {
        return;
    }
```

Test two: does the player hold every gear? If the count held is less than the count that exists, leave. The pillar is locked and nothing happens. This second guard is written with braces, on three lines, where the first was written on one. That is on purpose. In Week 23 a line goes inside these braces: a "locked" buzz, so the player hears that the exit said no. This week the exit says no silently.

```c
    game->won = 1;
}
```

Both guards were passed. The player is at the exit and holds everything. Set the flag. This is the only line in the whole program that writes a 1 into `won`: the one transition of the state machine. In Week 23 a second line follows it, to play a fanfare.

**`game_use` (Changed)**

```c
    if (!IsKeyPressed(KEY_E)) return;
```

Unchanged. `IsKeyPressed` is true only on the one frame when E goes down. If it did not, leave.

```c
    if (door_toggle_near(game->doors, game->door_count, game->player.position)) {
        return;
    }
```

**Changed.** Last week this call stood alone and its answer was thrown away. Now it sits inside an `if`. The call still does its work: it toggles the nearest door in reach, if there is one. Then its answer is tested. 1 means "a door was toggled", so E has done its job and the function leaves. Again the braces are there for Week 23, which puts the door's sound inside them.

```c
    game_try_exit(game);
```

**New.** The code only gets here if E was pressed and no door was in reach. So try the exit. `game_try_exit` does its own two tests and may or may not set `won`.

**`game_pickups`**

```c
    items_collect(game->items, game->item_count, game->player.position);
```

Unchanged from Week 21. Every frame, collect a gear if the player is standing on one.

**`game_update` (Changed)**

```c
    if (game->won) return;
```

**New.** One guard clause, and it is the whole of "the game is over". `game->won` is 0 or 1. In C, 0 counts as false and anything else as true, so `if (game->won)` means "if the game is won". Then leave, before any of the three lines below.

```c
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
```

Unchanged: move, then use, then pick up. Once `won` is 1, none of these runs again. Here is what that freezes:

| Skipped call | What stops |
| ------------ | ---------- |
| `game_move` | The mouse no longer turns you. W, A, S and D no longer walk. Doors stop sliding, even one that was half open. |
| `game_use` | E does nothing. |
| `game_pickups` | Nothing can be collected (there is nothing left to collect anyway). |

> **Watch out:** only the **update** stops. `game_frame` still calls `game_draw` every frame, 60 times a second. The window is alive, it still redraws, and Esc still closes it. A game that is over is not a program that has hung.

**`game_draw_door`**

| Line | What it does |
| ---- | ------------ |
| `float angle = door.along_x ? 0.0f : 90.0f;` | No turn for a door in a wall that runs along X, a quarter turn for the others. |
| `DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle, (Vector3){ 1, 1, 1 }, WHITE);` | Draw the door model at the slab's position, turned by `angle` about the upright axis, full size, with a white tint: no colour change. |

**`game_draw_doors`**

| Line | What it does |
| ---- | ------------ |
| `for (int i = 0; i < game->door_count; i++) {` | For each of the four doors. |
| `game_draw_door(game, game->doors[i]);` | Draw it. |

**`game_draw_item`**

| Line | What it does |
| ---- | ------------ |
| `DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 }, (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);` | Draw the gear at its position, turned about the upright axis by 60 degrees for every second the program has run, full size, untinted. |

The gears turn by the clock, `GetTime`, and not by anything in the update. So a gear would go on spinning after a win. You never see that, because you cannot win with a gear still on its pedestal.

**`game_draw_items`**

| Line | What it does |
| ---- | ------------ |
| `for (int i = 0; i < game->item_count; i++) {` | For each of the three gears. |
| `if (!game->items[i].taken) game_draw_item(game, game->items[i]);` | Draw it only if it has not been taken. |

**`game_draw_exit` (New)**

```c
    int open = items_taken(game->items, game->item_count) >= game->item_count;
```

A comparison in C gives an `int`: 1 if it is true and 0 if it is false. So `open` is 1 when the count held is at least the count that exists, and 0 otherwise. This is the same question `game_try_exit` asks, turned round: there the test was `<` ("not enough, leave"), here it is `>=` ("enough").

```c
    Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };
```

The conditional operator from Week 20 picks one of two colours. A `Color` is four numbers from 0 to 255: red, green, blue and **alpha**. Alpha is how solid the colour is: 255 is fully solid and 0 is fully see-through. If `open` is 1 the colour is (60, 255, 150): green. If not it is (255, 70, 60): red.

```c
    DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f,
                (Vector3){ 1, 1, 1 }, color);
```

The same six arguments as every other prop, with two differences worth seeing.

| Argument | Value here | Meaning |
| -------- | ---------- | ------- |
| The model | `game->exit_model` | The pillar |
| The position | `EXIT_SPOT` | Its center: the middle of room C, 1.5 m up |
| The rotation axis | `(Vector3){ 0, 1, 0 }` | The upright Y axis |
| The rotation angle | `0.0f` | **No turn.** The pillar is the same on all four sides, so there is nothing to gain by turning it. |
| The scale | `(Vector3){ 1, 1, 1 }` | Full size |
| The tint | `color` | **Not `WHITE`.** Every other prop in this game is drawn untinted. This one is drawn in the colour worked out on the line above. |

One model, loaded once, drawn in one of two colours. There is no red pillar file and no green pillar file.

**`game_draw_world` (Changed)**

| Line | What it does |
| ---- | ------------ |
| `BeginMode3D(camera);` | Start drawing in 3D through the camera. |
| `world_draw(camera);` | The level. |
| `game_draw_doors(game);` | The four doors. |
| `game_draw_items(game);` | The gears still waiting. |
| `game_draw_exit(game);` | **New.** The pillar. |
| `EndMode3D();` | Stop drawing in 3D. |

**`game_hud_win` (New)**

```c
    const char *text = "YOU WIN";
```

The message, kept in a variable because the next two lines both need it. `const char *` is the type of a piece of text that will not be changed.

```c
    int width = MeasureText(text, 80);
```

`MeasureText` tells you how many pixels wide a piece of text will be at a given size, **without drawing it**. The size is 80: each letter is 80 pixels tall. For `YOU WIN` it gives 344. You need this number to center the text, because `DrawText` wants to know where the text's **left edge** goes.

```c
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80,
             (Color){ 46, 255, 138, 255 });
```

Draw it. The five arguments are the text, x, y, the size and the colour.

| Argument | Sum | Value |
| -------- | --- | ----- |
| x | (1600 - 344) / 2 | 628 |
| y | 900 / 2 - 40 | 410 |
| size | | 80 |
| colour | | (46, 255, 138, 255): a bright green |

```
   0                628                    972               1600
   +-----------------+----------------------+------------------+
   |    628 pixels   |   YOU WIN  (344)     |    628 pixels    |
   +-----------------+----------------------+------------------+
```

To **center** something is to leave the same space on both sides. The space left over is the screen's width less the text's width. Half of it goes on the left. The same idea works downward: y is the **top** of the text, the text is 80 tall, so starting 40 above the middle of the screen puts the middle of the letters on the middle of the screen. The code asks `GetScreenWidth` and `GetScreenHeight` and does not write 1600 and 900, so the message stays centered if you ever change the window's size.

**`game_hud_play` (Changed)**

| Line | What it does |
| ---- | ------------ |
| `int have = items_taken(game->items, game->item_count);` | How many gears the player holds. |
| `DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);` | The count, such as `Pieces: 2 / 3`, in white at the top left. `TextFormat` works like `printf` but hands the text back. |
| `DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);` | The controls hint, in grey under the count. **Changed:** it now ends `doors/exit`, because E has a second job. |

**`game_hud_end` (New)**

```c
    if (game->won) game_hud_win();
    if (!game->won) game_hud_play(game);
```

This function is the state machine's table, for the screen: each state has its own text. If the game is won, draw the big message. If it is **not** won (`!` means "not"), draw the playing HUD. Exactly one of the two lines does something on any frame.

Why two `if`s and not an `if` with an `else`? Because a third line is coming. Week 29 adds a lost state and a `GAME OVER` message, and the function becomes three plain `if`s in a row, one for each state. Written this way, that week only adds a line.

**`game_hud` (Changed)**

```c
    game_hud_end(game);
```

The screen overlay. This week it has one thing to draw, so it has one line. It stays a function of its own because it is the place where later weeks add a crosshair and a health bar, above this call.

**`game_draw`**

| Line | What it does |
| ---- | ------------ |
| `Camera3D camera = player_camera(&game->player);` | Build the camera from the player. After a win the player is frozen, so this is the same camera every frame. |
| `BeginDrawing();` | Start the frame. |
| `ClearBackground((Color){ 8, 10, 14, 255 });` | Wipe it to a very dark blue-grey. |
| `game_draw_world(game, camera);` | The 3D scene. |
| `game_hud(game);` | The text, on top. |
| `EndDrawing();` | Show the finished frame. |

**`game_frame`**

| Line | What it does |
| ---- | ------------ |
| `game_update(game, GetFrameTime());` | Update, with the seconds since the last frame. Once the game is won this returns at its first line. |
| `game_draw(game);` | Draw. Always. |

**`game_start`**

| Line | What it does |
| ---- | ------------ |
| `game_open_window();` | The window first: nothing can be loaded without one. |
| `world_load();` | The level and its shader. |
| `game_make_models(game);` | The three props, which borrow that shader. |
| `game_reset(game);` | Player, doors, gears and the win flag to their starting values. |

**`game_run`**

| Line | What it does |
| ---- | ------------ |
| `while (!WindowShouldClose()) {` | Until the window is closed or Esc is pressed. |
| `game_frame(game);` | Run one frame. |

Notice what is **not** in this loop: any test of `won`. Winning does not end the loop. The loop ends only when the player closes the window.

**`game_drop_models` (Changed) and `game_stop`**

| Line | What it does |
| ---- | ------------ |
| `UnloadModel(game->door_model);` | Give the door model back. |
| `UnloadModel(game->item_model);` | Give the gear model back. |
| `UnloadModel(game->exit_model);` | **New.** Give the pillar model back. Everything you load, you unload. |
| `game_drop_models(game);` | In `game_stop`: the models first. |
| `world_unload();` | Then the level. |
| `CloseWindow();` | Then the window. |

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 22 game: step into the engine folder for the
 *       assets, open the game, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 22 game: gather the pieces, escape.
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
| `#include "game.h"` | Brings in `Game`, the three game functions and, through it, raylib. |
| `Game game;` | The one variable that holds the whole game. Its fields are **not** zeroed here, which is why `game_reset_state` exists. |
| `ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));` | Step from the program's own folder into `../engine`, where `assets/exit.glb` and the rest live. |
| `game_start(&game);` | Open and load everything, and reset. |
| `game_run(&game);` | Run frames until the window closes. |
| `game_stop(&game);` | Unload and close. |
| `return 0;` | End the program with success. |

Only two comments in this file changed since last week. A whole new game state was added and `main` did not notice.

---

## Part 8: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the game with an exit and a win.
#
# BRIEF:
# make        builds escape, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := escape

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week
SOURCES := main.c game.c world.c player.c door.c item.c box.c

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
| `PROGRAM := escape` | The name of the program to build. |
| `CC := cc` | The compiler: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on every warning, and look for `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs. The `\` joins the first line to the next. |
| `SOURCES := main.c game.c world.c player.c door.c item.c box.c` | Every C file of the week: the same seven as last week. No new `.c` file was needed for the exit. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `escape`. |
| `$(PROGRAM): $(SOURCES)` | `escape` depends on the seven C files. If any is newer than `escape`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the target, `escape`. This line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not names of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the game with an exit and a win.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, escape.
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
SOURCES="main.c game.c world.c player.c door.c item.c box.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o escape
echo "Built: escape"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./escape
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="..."` and `FRAMEWORKS="..."` | The same two lists as in the `Makefile`. |
| `cc -std=c17 ... -o escape` | The same compile-and-link command, written out in full. |
| `echo "Built: escape"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./escape; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 9: Build and Run It

From the `WEEK022` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o escape
```

Now run it:

```
./escape
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** `build_exit` made seven boxes from two materials. raylib prints how many meshes and materials each model holds as it loads. What will it print for `exit.glb`?

raylib prints about three hundred lines. Here are the ones that matter, in order. The start of each folder path is different on every Mac, so it is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../CFZME/WEEK022/../engine
INFO: FILEIO: [shaders/level.vs] Text file loaded successfully
INFO: FILEIO: [shaders/level.fs] Text file loaded successfully
INFO: SHADER: [ID 6] Program shader loaded successfully
INFO: FILEIO: [assets/level.glb] File loaded successfully
INFO: MODEL: [assets/level.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 1
INFO:     > Materials count: 8 (+1 default)
INFO: FILEIO: [assets/lightmap.png] File loaded successfully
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
```

| Line | What it proves |
| ---- | -------------- |
| `Working Directory: .../WEEK022/../engine` | The `ChangeDirectory` line in `main.c` ran first. |
| `[assets/door.glb]` and `[assets/item.glb]` | The door and the gear still load, in the order `game_make_models` asks for them. |
| `[assets/exit.glb]` ... `Meshes count: 7` | The pillar loaded, and it has seven meshes: the column, the base, the cap and four panels. |
| `Materials count: 2` | Two materials for seven boxes: `beacon` for the column and `trim` for the other six. |

Seven boxes in Blender became seven meshes in C. When `DrawModelEx` draws the pillar it draws all seven, and it gives every one of them the same tint. That is why the dark panels turn red and green along with the pale column.

> **Watch out:** as in Week 20, macOS may print one line that begins `UNSUPPORTED (log once): POSSIBLE ISSUE: unit 3`. It comes from the Mac's graphics driver, not from your code, and it does no harm.

Now play the whole game, start to finish:

1. Look at the top left. It says `Pieces: 0 / 3`.
2. Walk forward to the pedestal in room A. The gear vanishes and the count becomes `1 / 3`.
3. Go on to the door ahead, press **E**, and walk into room B. Take the gear in the middle: `2 / 3`.
4. Turn right, open the door into room C, and walk in. The pillar in the middle is **red**.
5. Walk up to the pillar and into it. You stop. It is solid.
6. Press **E**. Nothing happens. You hold two gears and the exit wants three.
7. Leave by the door on your right into room D. Take the gear there: `3 / 3`.
8. Go back into room C. The pillar is **green**. It changed the moment you took the third gear, while you were in the other room.
9. Walk up to it and press **E**. `YOU WIN` appears. Move the mouse, press W, press E: nothing moves.
10. Press **Esc** to close the window.

That is a complete game: a start, a goal, a way to reach it and an end.

---

## Part 10: Watch It Run

The first three pictures below were taken in **this week's program**, `escape`. To take them, a test copy of the game was made that keeps its window hidden, puts the player at one spot in room C, and saves the picture it has drawn after a set number of frames. The copy sets the gears to "taken" in memory for the second picture and sets `won` to 1 for the third, so all three are seen from exactly the same place.

![A dark red pillar in the middle of a room with a checkered floor. The text at the top left says Pieces: 0 / 3.](img/WEEK022-FIG05.png)

**Figure 5.** The exit, locked. Look for:

- The text at the top left: `Pieces: 0 / 3`, and under it the hint that now ends `E for doors/exit`.
- The pillar is red: the column, the base, the cap and both panels in view. The whole model has one tint.
- The panels are darker than the column. They are the dark `trim` steel under the same red. A tint cannot make a dark surface bright.
- The red is not one flat colour. Each face shades gently from lighter to darker, because the tint is applied first and the lamp's light after.
- The pillar stops a meter short of the ceiling, and you can see the room's lamp above it.

![The same pillar, now dark green. The text at the top left says Pieces: 3 / 3.](img/WEEK022-FIG06.png)

**Figure 6.** The exit, open. Look for:

- `Pieces: 3 / 3` at the top left.
- The pillar is green. Nothing else in the picture has changed: not the floor, not the walls, not the crates at the left edge, not the shape of the pillar. It is the same model drawn with a different last argument.
- The seams in the base and cap, and the grid on the panels, are still there. The texture shows through the tint.

![The same view with large bright green letters YOU WIN across the middle of the screen. The text at the top left is gone.](img/WEEK022-FIG07.png)

**Figure 7.** The win screen. Look for:

- `YOU WIN` in big bright green letters, centered left to right, with the middle of the letters on the middle of the screen.
- The top left corner is empty. `game_hud_end` drew the win message and did **not** draw the piece count or the hint.
- The 3D view is still being drawn behind the text. Drawing has not stopped. Only updating has.
- The letters are flat and sharp, in front of the pillar. They are drawn after `EndMode3D`, straight onto the screen, so nothing in the 3D world can cover them.

![The finished game's win screen: a green pillar seen from straight in front, YOU WIN across it, and a red bar and Score: 0 at the top left, with drones on both sides.](img/WEEK022-FIG08.png)

**Figure 8.** The same moment in the **finished** game at the end of the book, for comparison. Look for:

- The same green pillar and the same `YOU WIN`, in the same place. That part of the finished game is the code you wrote this week.
- A red bar and `Score: 0` at the top left, and drones on both sides of the room. Those are the health bar and the score, which later weeks add. They stay on the screen after a win. You have not built them yet.
- The pillar seen from straight in front shows one panel in the middle of its face. From the corner view of Figures 5 to 7 you saw two.

---

## Your Turn

**1. Easy: a longer reach.** In `game.c`, change `EXIT_RANGE` from `2.6f` to `6.0f`. Rebuild, collect the three gears, and find out from how far away you can now win. Can you win from the doorway of room C? Put it back when you are done.

**2. Easy: your own colours.** In `game_draw_exit`, change the locked colour to amber, `(Color){ 255, 170, 40, 255 }`. Predict first: which channel does amber keep the least of? Then try a locked colour of `(Color){ 255, 255, 255, 255 }` and say what you see and why.

**3. Medium: say how to leave.** Under `YOU WIN`, draw a second, smaller line: `Press Esc to quit`, at size 24, also centered. Put it in a new function, `game_hud_quit`, and call it from `game_hud_end`. You will need `MeasureText` again.

**4. Medium: restart with R.** Give the state machine an arrow back. Add a function `game_restart` that calls `game_reset` when the R key is pressed, and call it from `game_update`. Think hard about **where** in `game_update` the call must go for R to work after you have won.

**5. Medium: tell the player the exit is open.** In `game_hud_play`, when the player holds every gear, draw a third line: `The exit is open`, in the same green as the open pillar. Remember the eight-line rule: the function already has three lines.

**6. Hard: time the run.** Add a `float time` field to `Game`. Set it to 0 in `game_reset_state`. Add `dt` to it once a frame in `game_update`. Show it on the win screen as `Time: 42.3 s`. If you put the adding line in the right place, the clock stops by itself the moment you win. Why?

**7. Game: two crossed panels.** Copy `exit_figs.py` to a new name. In its `STAGES` table, replace the four panel rows with these two: `("PanelX", (0.0, 0.0, 0.0), (1.125, 1.0, 0.5), DARK)` and `("PanelZ", (0.0, 0.0, 0.0), (0.5, 1.0, 1.125), DARK)`. Run it. Which figures are rendered? What are the last two lines the check prints, and what do they mean?

---

## Review

1. What is a win condition, and what are the three tests that make up this game's?
2. What is a flag? Why is `won` an `int` and not a `float`?
3. Draw this week's state machine. How many states does it have, and which function is the arrow into the first one?
4. Why does `game_reset_state` set `won` to 0, when `main` has only just made the `Game`?
5. `game_use` tries a door before it tries the exit. How does it know whether a door was used?
6. Why does the exit pillar have four separate side panels and not two long ones pushed through the column?
7. Where is the pillar's collision box, and why did this week need no new collision code?
8. What does a tint do to a colour? Why is the column made of pale steel?
9. After you win, which of these still happen each frame: drawing, walking, the doors sliding, the Esc key closing the window?
10. In `game_hud_win`, why is `MeasureText` called before `DrawText`?

The answers are at the end of the book.

---

## Key Takeaways

1. A game needs a goal. A win condition is the goal written as tests the computer can check.
2. Keep the game state as data. One flag, `won`, written in one place and read wherever it matters.
3. A state machine is boxes and arrows: a few states, and named transitions between them. Draw it before you code it.
4. Store a thing that **happened**. Recompute a thing that simply **is**. `won` is stored; the pillar's colour is worked out fresh each frame.
5. A guard clause at the top of a function deals with the "not this time" cases first and leaves the real work unindented.
6. One `if (game->won) return;` at the top of the update freezes the whole game. Drawing carries on.
7. C does not zero a local variable. A reset function makes the start of the game certain.
8. One "use" key can do several jobs if you try them in order and stop at the first that succeeds.
9. A tint multiplies every channel of a model's colour. It can only take light away, so tint pale surfaces.
10. One model drawn with different tints is many looks for the price of one file.
11. Two faces fight only if they share a plane, look the same way and overlap. A strict automatic check is worth obeying even where "nobody would see it".
12. Something that is always solid belongs in the world's table of boxes, not in new code.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Alpha** | The fourth number of a colour: how solid it is, from 0 (see-through) to 255 (solid). |
| **Center** | To place something with the same space on both sides of it. |
| **Collision box** | A floor rectangle the player cannot enter. |
| **Duplicate** | In Blender, to make a copy of the selected object (Shift+D). |
| **F-string** | Python text with an `f` in front, in which `{name}` is replaced by a value. |
| **Flag** | A variable that holds only 0 or 1 and answers one yes-or-no question. |
| **Game state** | The values that describe the whole game at one moment, such as whether it has been won. |
| **Goal** | The thing the player is trying to do. |
| **Guard clause** | An `if` at the top of a function whose only job is to leave early. |
| **Inventory** | The things the player holds; here, the count of gears collected. |
| **Prop** | An object placed in the level that is not part of the walls and floor. |
| **State** | The values that describe one thing at one moment. |
| **State machine** | Something that is always in exactly one of a small set of states and changes state only when a named thing happens. |
| **Status panel** | A small dark plate on a side of the exit pillar. |
| **Tint** | A colour that a whole model is multiplied by as it is drawn. |
| **Transition** | A move from one state of a state machine to another. |
| **Tuple** | In Python, a fixed list of values in round brackets. |
| **Win condition** | The goal written as a test the computer can check. |

---

Next: [Week 22a — Every Line and Every Step in LLDB](WEEK022a.md).
