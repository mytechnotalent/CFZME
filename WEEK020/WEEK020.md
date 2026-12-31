# Week 20: Doors: A Sliding Blast Door You Open with E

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

- Model a **blast door** in Blender from three boxes, and say why each box is sunk into the one below it
- Explain how the door fits the **cased doorway** you built in the level, and why it is thinner than the wall
- Build the door two ways: with the script `build_door`, and by hand in the Blender window
- Describe a door in C with one small `struct`: where it is, which way it slides, how open it is, and where it is heading
- Find the **nearest** door to the player and **toggle** it with the E key
- Slide a door smoothly with **easing**, so it starts fast and settles gently
- Make a shut door **solid** with the same box collision you wrote last week
- Draw one model in four places, turned a quarter turn where the wall runs the other way

This week belongs to **Chapter 20: Doors** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 19

Last week the player learned to walk, and the walls learned to stop them.

- `player_walk` moves the player with W, A, S and D. `player_turn` aims with the mouse.
- A `Box` is a rectangle on the floor: `min_x`, `min_z`, `max_x`, `max_z`.
- `box_push` treats the player as a circle. It grows the box by the player's radius. If the player's center is inside the grown box, it moves the center to the nearest edge.
- `world_collide` calls `box_push` once for every wall, crate and pedestal in the table `WORLD_BOXES`.

```
          top view of one wall box

      +- - - - - - - - - - - - - - -+   <-- the box grown by the radius
      :   +---------------------+   :
      :   |      solid box      |   :
      :   +---------------------+   :
      +- - - - - - - - - - - - - - -+
                    ^
                    |  a center that lands inside the dashed line
                    o  is moved back out to the nearest dashed edge
```

That gives you a level you can walk through. But look at the four doorways. Each one is an open hole with a frame around it. This week you fill each hole with a door that slides open when you press E.

---

## Part 1: What a Door Needs

### What is a door, to a game?

A real door is wood, hinges and a handle. A game door is much less. It is three things:

| Thing | What it is | Where it lives |
| ----- | ---------- | -------------- |
| A **model** | The shape and textures you see | `engine/assets/door.glb`, built in Blender |
| A **state** | A few numbers that say how open the door is | The `Door` struct in `door.h` |
| A **rule** | Shut doors are solid; open doors are not | `doors_collide` in `door.c` |

A **model** is a 3D shape saved in a file. A **state** is the set of values that describes one thing at one moment. The model never changes. Only the state changes, and each frame the game draws the same model in a new place.

### What is a sliding door?

A **sliding door** does not swing. It moves sideways into the wall, the way an elevator door does. A sliding door is the easiest door to program, because its whole motion is one number.

```
   SHUT (open = 0.0)                  HALF (open = 0.5)                 OPEN (open = 1.0)

 wall  +--------+  wall             wall  +--------+  wall             wall            wall
 ======|  door  |======             ==========|  door  |==             ================|  door  |
       +--------+                             +--------+                               +--------+
       <-- 2.5 m -->                     slid 1.25 m                          slid 2.5 m, hidden
```

The number is called `open`. It runs from 0.0 (shut) to 1.0 (fully open). The door's sideways shift is `open` times the door's width. That is the whole idea of the week.

### The four doors of the level

Your level has four rooms in a square: A, B, C and D. Four doorways join them. Here is the level from above. The player starts in the middle of room A, facing "up" on this map (toward negative Z).

```
              x = 0             x = 6.25            x = 12.5

          +-----------------+----+-----------------+
          |                 |    |                 |
 z=-12.5  |     Room B     door 1     Room C       |
          |                 |    |                 |
          +------door 2-----+----+------door 3-----+   z = -6.25
          |                 |    |                 |
 z=0      |     Room A     door 0     Room D       |
          |    (you start)  |    |                 |
          +-----------------+----+-----------------+
```

| Door | Center (x, z) | Joins | Its wall runs along | It slides along |
| ---- | ------------- | ----- | ------------------- | --------------- |
| 0 | (6.25, 0) | A and D | Z | Z |
| 1 | (6.25, -12.5) | B and C | Z | Z |
| 2 | (0, -6.25) | A and B | X | X |
| 3 | (12.5, -6.25) | D and C | X | X |

A door always slides **along its own wall**, because that is where it hides. So two of the doors slide along X and two slide along Z. You will see that one small `int` in the struct handles this.

---

## Part 2: The Doorway You Already Built

### What is a casing?

When you built the level in Weeks 13 to 17, you cut doorways in the walls and gave each one a **casing**: the frame of two posts, a header across the top and a sill on the floor. The door has to fit that frame, so look at its numbers again. They are at the top of `engine/build_level.py`:

```python
WALL_T: float = 0.5        # how thick each wall is
DOOR_W: float = 2.5        # the width of the rough doorway cut in the wall
DOOR_H: float = 3.0        # the height of the rough doorway
CASE_W: float = 0.375      # how wide each casing post and the header are
CASE_LAP: float = 0.125    # how far the casing wraps into the rough opening
CASE_PROUD: float = 0.125  # how far the casing stands out from each wall face
```

The **rough opening** is the bare hole in the wall: 2.5 m wide and 3.0 m tall. The casing wraps `CASE_LAP` (an eighth of a meter) into that hole on each side, so the wall's cut edge is buried inside the casing. Here are the first lines of the `casing` function, which work out the frame:

```python
inner = DOOR_W / 2.0 - CASE_LAP
outer = inner + CASE_W
deep = WALL_T / 2.0 + CASE_PROUD
top = DOOR_H - CASE_LAP + CASE_W
```

| Name | Sum | Value | Meaning |
| ---- | --- | ----- | ------- |
| `inner` | 2.5 / 2 - 0.125 | 1.125 | From the doorway's center to the inside face of a post |
| `outer` | 1.125 + 0.375 | 1.5 | From the center to the outside face of a post |
| `deep` | 0.5 / 2 + 0.125 | 0.375 | From the wall's middle to the front of the casing |
| `top` | 3.0 - 0.125 + 0.375 | 3.25 | The top of the header |

So the **clear opening**, the hole you can actually see through, is 2 × 1.125 = 2.25 m wide. The header's underside is at 3.0 - 0.125 = 2.875 m, and the sill's top is at 0.0625 m.

### How big must the door be?

The door must be a little **bigger** than the clear opening, so that its edges hide behind the frame. If it were exactly the size of the hole you would see a crack of light all round it.

```
   front view of one doorway (meters)

   3.25  +-----------------------------+
         |           header            |
   2.875 +---+---------------------+---+     the slab is 2.5 wide:
         | p |                     | p |     it tucks 0.125 behind
         | o |    clear opening    | o |     each post
         | s |    2.25 m wide      | s |
         | t |                     | t |     the slab is 2.9375 tall:
         |   |                     |   |     it tucks into the header
   0.0625+---+----------sill-------+---+     and into the sill
   0     +-----------------------------+
        -1.5 -1.125     0      1.125  1.5
```

| Door size | Value | Why |
| --------- | ----- | --- |
| Width | 2.5 m | The full rough opening. 0.125 m of it hides behind each post. |
| Height | 2.9375 m | The rough opening less 1/32 m at the top and 1/32 m at the bottom, so it never pokes through the floor or the wall above. |
| Thickness | 0.25 m | Half the wall's 0.5 m. The door must slide **inside** the wall. |

> **Stop and predict:** the wall is 0.5 m thick. What would you see in the next room if the door were 0.6 m thick and slid into that wall?

You would see the door sticking out of both faces of the wall as it slid. A door thinner than its wall vanishes completely when it is open. That is why the thickest part of this door, the lock plate, is 0.375 m: still less than 0.5 m.

---

## Part 3: The Door Model in Blender

### The three boxes

The door is made of three boxes, all centered on the same point:

| Box | Width (X) | Height (Y) | Thickness (Z) | Material | What it is |
| --- | --------- | ---------- | ------------- | -------- | ---------- |
| `Slab` | 2.5 | 2.9375 | 0.25 | `plates` (riveted steel) | The door itself |
| `Panel` | 1.75 | 2.25 | 0.3125 | `trim` (dark steel) | A raised panel on each face |
| `Lock` | 0.25 | 0.25 | 0.375 | `eye` (red paint) | A small lock plate on each face |

Remember that in this project **Y is up**. Width is X, height is Y, and thickness is Z.

Each box is smaller across and **thicker** than the one before it. Look at the door from above and you can see why that makes a raised panel on both faces at once:

```
   top view, cut through the middle (not to scale)

                        Lock   0.375 thick
                       +----+
          +------------|    |------------+     Panel  0.3125 thick
   +------|            |    |            |------+
   |      |            |    |            |      |    Slab  0.25 thick
   +------|            |    |            |------+
          +------------|    |------------+
                       +----+
   <------------------ 2.5 m ------------------->
```

The panel is one box that goes **right through** the slab and comes out 1/32 m on each face. The lock is one box that goes right through the panel and comes out another 1/32 m on each face. Three boxes give you a door that is finished on both sides.

### Why is each box sunk into the one below?

You could make a raised panel another way: a thin plate glued onto the front of the slab, touching it. Do not. When two faces lie in the same plane, the graphics card cannot decide which one is in front. The two fight, pixel by pixel, and the surface flickers as you move. This is called **z-fighting**, and two faces in the same plane are called **coplanar**.

```
   BAD: a plate sitting ON the slab            GOOD: a box sunk THROUGH the slab

   +---------+  <-- plate back face            +---------+
   +=========+  <-- slab front face:           |         |  the panel's faces are
   |  slab   |      same plane. They fight.    |  +---+  |  1/32 m in front of the
   +---------+                                 +--|   |--+  slab's faces. No plane
                                                  +---+     is shared.
```

When one box passes through another, the hidden part is simply inside solid metal where nobody can see it. No face of the panel shares a plane with a face of the slab:

| Face | Slab is at | Panel is at | Lock is at | Shared? |
| ---- | ---------- | ----------- | ---------- | ------- |
| Front and back (Z) | ±0.125 | ±0.15625 | ±0.1875 | No |
| Left and right (X) | ±1.25 | ±0.875 | ±0.125 | No |
| Top and bottom (Y) | ±1.46875 | ±1.125 | ±0.125 | No |

> **Watch out:** the slab's front face is at Z = 0.125 and the lock's **side** face is at X = 0.125. Those are the same number, but on different axes. They are different planes and they do not fight.

### Why is the door symmetric?

All three boxes share one center, so the door is the same left to right, top to bottom and front to back. That matters for a practical reason. The game draws this one model in four doorways, and for two of them it turns the model a quarter turn. A door that is the same from every side looks right from both rooms, whichever way it is turned.

### The four figures

The figures below were rendered by the small script `door_figs.py` in this week's folder. It builds the door one box at a time.

![The slab alone: a plain grey box standing on a grey floor.](img/WEEK020-FIG01.png)

**Figure 1.** The slab alone, in plain grey clay. It is one box, 2.5 m wide, 2.9375 m tall and 0.25 m thick. You can see its thin edge on the left.

![The slab with a darker raised panel in the middle of its face.](img/WEEK020-FIG02.png)

**Figure 2.** The panel added. It is the darker rectangle. It leaves a border of slab all round it, and it stands a little way out from the slab's face.

![The slab and panel with a small red square in the center.](img/WEEK020-FIG03.png)

**Figure 3.** The lock plate added: the small red square in the exact center of the panel.

![The finished door in riveted steel with a dark panel and a red lock plate.](img/WEEK020-FIG04.png)

**Figure 4.** The finished door, built by the real `build_door` with its real materials. The slab is riveted steel plate, the panel is dark steel, and the lock plate is red painted metal. The edges are now slightly rounded.

---

## Part 4: `build_door` Line by Line

The door is built by one short function in `engine/build_props.py`. Here it is in full:

```python
def build_door(mats: dict[str, bpy.types.Material]) -> None:
    """Build the sliding blast door: one solid slab, the same on both faces.

    The slab is a single box with no seams or slots. Each face carries one
    raised panel and a small lock plate, each sunk into the layer below so no
    two faces share a plane. The door is symmetric left to right, top to
    bottom and front to back, and thinner than the wall it slides into.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    bl.add_box("Slab", (0.0, 0.0, 0.0), (2.5, 2.9375, 0.25), mats["plates"])
    bl.add_box("Panel", (0.0, 0.0, 0.0), (1.75, 2.25, 0.3125), mats["trim"])
    bl.add_box("Lock", (0.0, 0.0, 0.0), (0.25, 0.25, 0.375), mats["eye"])
    bl.check_coplanar()
```

### Breaking Down the Code

```python
def build_door(mats: dict[str, bpy.types.Material]) -> None:
```

This starts a function named `build_door`. It takes one parameter, `mats`, which is a **dictionary**: a table that looks things up by name. Here each name, such as `"plates"`, looks up a Blender material. `-> None` says the function hands nothing back. It does its work by adding objects to the Blender scene.

```python
    """Build the sliding blast door: one solid slab, the same on both faces.
    ...
    """
```

The text between the triple quotes is the **docstring**: the function's own description. Python ignores it when running. It is there for you. It states the three design rules you just read: sunk layers, symmetry, and thinner than the wall.

```python
    bl.add_box("Slab", (0.0, 0.0, 0.0), (2.5, 2.9375, 0.25), mats["plates"])
```

`bl` is the module `build_level.py`, imported at the top of the file with `import build_level as bl`. So `bl.add_box` is the same `add_box` you used to build the walls. It takes four things: a name, the box's **center** as (x, y, z), the box's **size** as (width, height, depth), and a material. This line adds the slab, centered on the origin, in the riveted steel material. Without this line there is no door at all.

```python
    bl.add_box("Panel", (0.0, 0.0, 0.0), (1.75, 2.25, 0.3125), mats["trim"])
```

This adds the panel. The center is the same (0, 0, 0), so the panel sits in the middle of the slab. It is 0.0625 m thicker than the slab, so half of that, 1/32 m, shows on each face. Without this line the door would be one flat sheet, as in Figure 1.

```python
    bl.add_box("Lock", (0.0, 0.0, 0.0), (0.25, 0.25, 0.375), mats["eye"])
```

This adds the lock plate, again on the same center, another 0.0625 m thicker than the panel. It uses the `eye` material, the red painted metal that a later week also uses for a drone's lens.

```python
    bl.check_coplanar()
```

`add_box` quietly wrote down the low and high corner of every box it made. `check_coplanar` now compares every pair of boxes. If two of them show the same plane to the viewer, it stops the whole build with the message `Z-FIGHT:` and no file is written. If the door is clean it prints one line and carries on. This is a test that runs every time you build. A mistake in a number cannot slip into the game.

> **Try it:** every number in these three lines is a multiple of 1/32 of a meter (0.03125). Check one: 2.9375 × 32 = 94. Numbers like these are stored exactly by the computer, with no rounding, which is why a mirrored door comes out perfectly mirrored.

### What happens after `build_door`?

`build_door` only makes the three boxes. Another function in the same file, `build_one`, does the rest for every prop:

```python
    bl.clear_scene()
    builder(prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    export_glb(name)
```

| Line | What it does |
| ---- | ------------ |
| `bl.clear_scene()` | Deletes everything, so the door starts in an empty world. |
| `builder(prop_materials())` | Makes the materials, then calls the builder. For the door, `builder` is `build_door`. |
| `bl.bevel_all(width=bevel)` | Rounds every edge. A **bevel** is a small rounded or slanted edge in place of a razor-sharp one. |
| `bl.uv_all()` | Lays the textures onto the boxes, the same way the level's textures were laid on. |
| `export_glb(name)` | Writes the scene to `engine/assets/door.glb`. |

The bevel here is 0.015625 m wide, which is 1/64 m. It is tiny, but real metal has no perfectly sharp edges, and a rounded edge catches a line of light. Compare the edges of Figure 3 and Figure 4.

### Run the build headless

**Headless** means "with no window". Blender can run a script and quit without ever showing its screen. From the `engine` folder:

```
cd engine
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_props.py
```

`--background` is the switch that keeps the window shut. `--python build_props.py` tells Blender which script to run.

> **Stop and predict:** `build_door` makes three boxes and calls `check_coplanar`. What will the check print for the door?

Blender prints many lines of its own. Among them, just before the door is written, is this one:

```
coplanar check: 3 boxes, 0 visible coplanar pairs
```

Three boxes, no fights. After it comes a line that starts with `wrote` and ends with the full path of `assets/door.glb`.

> **Watch out:** `build_props.py` rebuilds **every** prop of the finished game, not only the door, and it overwrites the files in `engine/assets/`. That is fine: it writes the same files again. The other props belong to later weeks.

The finished `door.glb` is about 11 MB. Almost all of that is the texture pictures, which are packed inside the file.

### Render the figures yourself

The four figures above come from `door_figs.py` in this week's folder. It adds `../engine` to Python's search path, imports `build_level.py`, `build_props.py` and the render studio `book_render.py` as modules, builds the door one box at a time, and renders a picture after each box. From the `WEEK020` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python door_figs.py
```

It writes `img/WEEK020-FIG01.png` to `img/WEEK020-FIG04.png`. It does not touch the game's files. Change a number in its `STEPS` table, run it again, and look at what you made.

---

## Part 5: The Same Door by Hand in the Blender Window

A script is quick to change and gives the same result every time. But you should also be able to build this door with the mouse. Here is every click. Save your work under a new name, such as `door_mine.glb`, so you do not replace the game's door until you are happy.

> **Watch out:** Blender's own window treats **Z** as up. This project treats **Y** as up. So when you type these sizes, the door will look as if it is lying flat on its back on Blender's grid. That is correct. The export step at the end keeps the axes as you typed them, and the game stands the door up.

### Step 1: an empty scene

1. Open Blender. Choose **File > New > General**.
2. Move the mouse over the 3D view. Press **A** to select everything, then **X** and choose **Delete**. The starting cube, camera and light are gone.

### Step 2: the slab

1. Press **Shift+A** and choose **Mesh > Cube**. A 2 m cube appears at the center.
2. Press **N** to open the side panel. Click the **Item** tab.
3. Under **Dimensions**, type **X** `2.5`, **Y** `2.9375`, **Z** `0.25`. Press **Tab** to move from box to box.
4. Check that **Location** is `0`, `0`, `0`.
5. Press **Ctrl+A** and choose **Scale**. This is called **applying the scale**: it bakes the new size into the mesh, so later tools such as the bevel work in true meters.
6. Press **F2**, type `Slab`, and press **Return** to name the object.

You now have Figure 1.

### Step 3: the panel

1. Press **Shift+A** and choose **Mesh > Cube** again.
2. In the **Item** tab set **Dimensions** to **X** `1.75`, **Y** `2.25`, **Z** `0.3125`.
3. Leave **Location** at `0`, `0`, `0`. Press **Ctrl+A** and choose **Scale**.
4. Press **F2** and name it `Panel`.

You now have Figure 2. Orbit the view (hold the middle mouse button and drag, or drag with two fingers on a trackpad) and look at the back: the panel is there too.

### Step 4: the lock plate

1. Press **Shift+A** and choose **Mesh > Cube** a third time.
2. Set **Dimensions** to **X** `0.25`, **Y** `0.25`, **Z** `0.375`.
3. Leave **Location** at `0`, `0`, `0`. Press **Ctrl+A** and choose **Scale**.
4. Press **F2** and name it `Lock`.

You now have Figure 3.

### Step 5: round the edges

Do this for each of the three objects:

1. Click the object to select it.
2. In the **Properties** editor on the right, click the blue wrench icon (**Modifiers**).
3. Click **Add Modifier > Generate > Bevel**. Set **Amount** to `0.015625 m` and **Segments** to `2`. Set **Limit Method** to **Angle** and the angle to `40°`.
4. Click **Add Modifier > Normals > Weighted Normal**. This keeps the big flat faces shading flat while the rounded edges shade smooth.
5. In the 3D view, right-click the object and choose **Shade Smooth**.

### Step 6: materials

Give each object its material the way you did for the level's surfaces: select the object, open the **Material** tab (the red ball icon), click **New**, and connect the colour, roughness, metalness and normal pictures of the texture set to the **Principled BSDF** node.

| Object | Texture set in `engine/textures/` |
| ------ | --------------------------------- |
| `Slab` | `MetalPlates001` |
| `Panel` | `MetalPlates004` |
| `Lock` | `PaintedMetal004` |

### Step 7: export

1. Choose **File > Export > glTF 2.0 (.glb/.gltf)**.
2. On the right of the file window, set **Format** to **glTF Binary (.glb)**.
3. Open **Transform** and **untick +Y Up**. This is the step that keeps your Y as the game's up.
4. Open **Data > Mesh** and tick **Tangents**. The shader needs them for the normal map.
5. In the same **Mesh** section, make sure **Apply Modifiers** is ticked, so the bevel is saved into the file.
6. Name the file `door_mine.glb`, choose the `engine/assets` folder, and click **Export glTF 2.0**.

| By hand | In the script |
| ------- | ------------- |
| Shift+A, Mesh, Cube, type Dimensions, apply Scale | `bl.add_box(name, center, size, material)` |
| Look carefully for flickering faces | `bl.check_coplanar()` |
| Bevel and Weighted Normal modifiers, Shade Smooth | `bl.bevel_all()` |
| File, Export, glTF 2.0, untick +Y Up | `export_glb("door")` |

> **Look deeper:** by hand, nothing checks your numbers. Type 0.25 for the panel's thickness by mistake and it will be coplanar with the slab, and it will flicker in the game. That one automatic check is a good reason to prefer the script once you know what each click does.

---

## Part 6: The Door in C

### What does one door need to remember?

Four values. That is all:

```
   +------------------------- Door -------------------------+
   |  center    (x, y, z)   the middle of the doorway,      |
   |                        on the floor                    |
   |  along_x   0 or 1      1: slides along X, 0: along Z   |
   |  open      0.0 .. 1.0  how far open it is right now    |
   |  target    0 or 1      where it is heading:            |
   |                        0 = shut, 1 = open              |
   +--------------------------------------------------------+
```

The trick of the week is the pair `open` and `target`. Pressing E does **not** move the door. It only flips `target`. Then, every frame, the door moves `open` a little toward `target`. To **toggle** something is to flip it to its other state: shut to open, or open to shut.

```
   press E            every frame                 every frame
      |                    |                           |
      v                    v                           v
  target = 1   -->   open creeps toward 1   -->   slab drawn at
  (one line)         (door_step)                  center + open * 2.5
```

Because the two are separate, you can press E again while the door is half open, and it simply turns round and slides back from where it is.

### `door.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: door.h
 * Desc: The sliding doors in the doorways: toggled with E, animated open and
 *       shut, and solid to the player while they are closed.
 * Created: 2026-12-30
 */

#ifndef DOOR_H
#define DOOR_H

#include <raylib.h>

#include "box.h"

/** The most doors the level can hold. */
#define DOOR_MAX 8
/** How wide a door is, matching the doorway, in meters. */
#define DOOR_W 2.5f
/** How tall a door stands, in meters. */
#define DOOR_HEIGHT 3.0f
/** The height of the door slab's center: the middle of the frame's clear opening. */
#define DOOR_SLAB_Y 1.5f
/** How near the player must be to toggle a door, in meters. */
#define DOOR_RANGE 2.6f

/** @brief One sliding door in a doorway. */
typedef struct Door {
    Vector3 center;  // The middle of the doorway, on the floor.
    int along_x;     // One if the door slides along X, else along Z.
    float open;      // Zero when shut, one when fully open.
    int target;      // One while opening, zero while closing.
} Door;

/**
 * @brief Fill in the level's doors and report how many there are.
 * @param doors The array to fill, at least DOOR_MAX long.
 * @param count Set to the number of doors placed.
 * @return Nothing.
 */
void doors_init(Door doors[], int *count);

/**
 * @brief Toggle the door nearest the player, if one is in reach.
 * @param doors The doors.
 * @param count How many doors there are.
 * @param player The player position.
 * @return One if a door was toggled, else zero.
 */
int door_toggle_near(Door doors[], int count, Vector3 player);

/**
 * @brief Slide every door a little toward its open or shut target.
 * @param doors The doors.
 * @param count How many doors there are.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void doors_update(Door doors[], int count, float dt);

/**
 * @brief Push the player out of every door that is still shut.
 * @param doors The doors.
 * @param count How many doors there are.
 * @param pos The player position; X and Z may change.
 * @param radius How wide the player is, in meters.
 * @return Nothing.
 */
void doors_collide(Door doors[], int count, Vector3 *pos, float radius);

/**
 * @brief Give the center of a door's slab, slid by how far it is open.
 * @param door The door.
 * @return The slab center in world space.
 */
Vector3 door_slab_pos(Door door);

#endif /* DOOR_H */
```

### Breaking Down `door.h`

| Lines | What they do |
| ----- | ------------ |
| The `/* ... */` block at the top | The file header every file in this book carries: who wrote it, the file's name and its job. |
| `#ifndef DOOR_H`, `#define DOOR_H`, and `#endif` at the bottom | The header guard. If this file is included twice, the second copy is skipped. |
| `#include <raylib.h>` | Brings in `Vector3`, the x, y, z type used for the door's center. |
| `#include "box.h"` | Brings in last week's `Box`, so the files that include `door.h` get it too. |
| `#define DOOR_MAX 8` | The most doors the game has room for. The level uses four; the array has four spare places. |
| `#define DOOR_W 2.5f` | The door's width. It is the same 2.5 as `DOOR_W` in `build_level.py` and the slab's width in `build_door`. The `f` makes it a `float`. |
| `#define DOOR_HEIGHT 3.0f` | The height of the doorway. It is here for reference; no code of this week reads it. |
| `#define DOOR_SLAB_Y 1.5f` | The height of the slab's center above the floor. The model's center is its middle, so the slab is drawn at half the doorway's 3.0 m. |
| `#define DOOR_RANGE 2.6f` | How close you must be to use a door, in meters. |

```c
typedef struct Door {
    Vector3 center;  // The middle of the doorway, on the floor.
    int along_x;     // One if the door slides along X, else along Z.
    float open;      // Zero when shut, one when fully open.
    int target;      // One while opening, zero while closing.
} Door;
```

This is the struct from the box diagram above. `center` never changes after the game starts. `along_x` never changes either. Only `open` and `target` change while you play. `open` is a `float` because it passes through every value between 0 and 1. `target` is an `int` because it is only ever 0 or 1.

The rest of the header declares the five public functions. A **public** function is one that other files may call. Each has its comment here, so a reader of the header knows how to use the module without opening `door.c`.

| Function | Its job in one line |
| -------- | ------------------- |
| `doors_init` | Copy the starting doors into the game's array and say how many there are. |
| `door_toggle_near` | Flip the target of the nearest door in reach. Return 1 if one was flipped. |
| `doors_update` | Move every door a small step toward its target. |
| `doors_collide` | Push the player out of every door that is still shut. |
| `door_slab_pos` | Say where to draw one door's slab right now. |

> **Look deeper:** the names follow the book's `module_action` rule. A name with `doors_` works on the whole array. A name with `door_` works on one door.

### `door.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: door.c
 * Desc: The sliding doors in the doorways: toggled with E, animated open and
 *       shut, and solid to the player while they are closed.
 * Created: 2026-12-30
 */

#include "door.h"

#include <raymath.h>
#include <math.h>

/** The doors as they start: all shut, in the four inner doorways. */
static const Door DOOR_START[] = {
    { { 6.25f, 0.0f, 0.0f }, 0, 0.0f, 0 },    // between rooms A and D
    { { 6.25f, 0.0f, -12.5f }, 0, 0.0f, 0 },  // between rooms B and C
    { { 0.0f, 0.0f, -6.25f }, 1, 0.0f, 0 },   // between rooms A and B
    { { 12.5f, 0.0f, -6.25f }, 1, 0.0f, 0 },  // between rooms D and C
};

/**
 * @brief Give the floor box a shut door fills in its doorway.
 * @param door The door.
 * @return The box the door blocks while closed.
 */
static Box door_box(Door door)
{
    float ax = door.along_x ? DOOR_W / 2.0f : 0.25f;
    float az = door.along_x ? 0.25f : DOOR_W / 2.0f;
    Box box = { door.center.x - ax, door.center.z - az,
                door.center.x + ax, door.center.z + az };
    return box;
}

/**
 * @brief Note one door as the nearest so far, if it is closer.
 * @param doors The doors.
 * @param i The door to weigh.
 * @param player The player position.
 * @param best The index of the nearest door so far; may be set.
 * @param best_dist The distance of the nearest so far; may be set.
 * @return Nothing.
 */
static void door_weigh(Door doors[], int i, Vector3 player, int *best,
                       float *best_dist)
{
    float d = Vector3Distance(doors[i].center, player);
    if (d < *best_dist) {
        *best_dist = d;
        *best = i;
    }
}

/**
 * @brief Find the door nearest the player within reach.
 * @param doors The doors.
 * @param count How many doors there are.
 * @param player The player position.
 * @return The nearest door's index, or -1 if none is in reach.
 */
static int door_nearest(Door doors[], int count, Vector3 player)
{
    int best = -1;
    float best_dist = DOOR_RANGE;
    for (int i = 0; i < count; i++) {
        door_weigh(doors, i, player, &best, &best_dist);
    }
    return best;
}

/**
 * @brief Slide one door a step toward its target.
 * @param door The door to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void door_step(Door *door, float dt)
{
    float goal = (float)door->target;
    door->open += (goal - door->open) * fminf(1.0f, dt * 4.0f);
}

void doors_init(Door doors[], int *count)
{
    *count = (int)(sizeof(DOOR_START) / sizeof(DOOR_START[0]));
    for (int i = 0; i < *count; i++) {
        doors[i] = DOOR_START[i];
    }
}

int door_toggle_near(Door doors[], int count, Vector3 player)
{
    int n = door_nearest(doors, count, player);
    if (n < 0) return 0;
    doors[n].target = doors[n].target ? 0 : 1;
    return 1;
}

void doors_update(Door doors[], int count, float dt)
{
    for (int i = 0; i < count; i++) {
        door_step(&doors[i], dt);
    }
}

void doors_collide(Door doors[], int count, Vector3 *pos, float radius)
{
    for (int i = 0; i < count; i++) {
        if (doors[i].open < 0.5f) box_push(door_box(doors[i]), pos, radius);
    }
}

Vector3 door_slab_pos(Door door)
{
    float slide = door.open * DOOR_W;
    float dx = door.along_x ? slide : 0.0f;
    float dz = door.along_x ? 0.0f : slide;
    return (Vector3){ door.center.x + dx, DOOR_SLAB_Y, door.center.z + dz };
}
```

### Breaking Down `door.c`

```c
#include "door.h"

#include <raymath.h>
#include <math.h>
```

The file's own header comes first, then a blank line, then the system headers. `raymath.h` gives `Vector3Distance`. `math.h` gives `fminf`, which returns the smaller of two `float` values.

```c
static const Door DOOR_START[] = {
    { { 6.25f, 0.0f, 0.0f }, 0, 0.0f, 0 },    // between rooms A and D
    { { 6.25f, 0.0f, -12.5f }, 0, 0.0f, 0 },  // between rooms B and C
    { { 0.0f, 0.0f, -6.25f }, 1, 0.0f, 0 },   // between rooms A and B
    { { 12.5f, 0.0f, -6.25f }, 1, 0.0f, 0 },  // between rooms D and C
};
```

This is a table of the four doors as they are when the game begins. `static` means only this file can see it. `const` means nothing may change it. Each row fills one `Door` in the order of the struct's fields: the center, then `along_x`, then `open`, then `target`. Read the first row: center (6.25, 0, 0), `along_x` 0 so it slides along Z, `open` 0.0 so it is shut, `target` 0 so it means to stay shut. These centers are the same four doorways listed in `DOORWAYS` in `build_level.py`. If the two tables ever disagreed, a door would hang in the middle of a room.

```c
static Box door_box(Door door)
{
    float ax = door.along_x ? DOOR_W / 2.0f : 0.25f;
    float az = door.along_x ? 0.25f : DOOR_W / 2.0f;
```

`door_box` builds the floor rectangle that a shut door blocks. `ax` is half the box's size along X, and `az` is half its size along Z. The `? :` pair is the **conditional operator**: `test ? a : b` gives `a` if the test is true and `b` if not. A door in a wall that runs along X is long in X (half of 2.5 is 1.25) and thin in Z (0.25). A door in a wall that runs along Z is the other way round. The 0.25 is half the **wall's** thickness, so a shut door blocks exactly the gap in the wall, however thin the slab itself is.

```c
    Box box = { door.center.x - ax, door.center.z - az,
                door.center.x + ax, door.center.z + az };
    return box;
}
```

A `Box` is `min_x`, `min_z`, `max_x`, `max_z`. So the box runs from the center less the half size to the center plus the half size, on each axis. For door 2 that is X from -1.25 to 1.25 and Z from -6.5 to -6.0. You will see LLDB print exactly those numbers in Week 20a.

```c
static void door_weigh(Door doors[], int i, Vector3 player, int *best,
                       float *best_dist)
{
    float d = Vector3Distance(doors[i].center, player);
    if (d < *best_dist) {
        *best_dist = d;
        *best = i;
    }
}
```

`door_weigh` looks at one door, number `i`, and asks: is it closer than the closest door found so far? `d` is the straight-line distance from the door's center to the player. `best` and `best_dist` are **pointers**, as in Week 8, because this function must change two variables that belong to its caller. If `d` is smaller than the best distance so far, the function writes the new distance and the new index through the pointers. If not, it changes nothing.

```c
static int door_nearest(Door doors[], int count, Vector3 player)
{
    int best = -1;
    float best_dist = DOOR_RANGE;
    for (int i = 0; i < count; i++) {
        door_weigh(doors, i, player, &best, &best_dist);
    }
    return best;
}
```

This is a **nearest search**: walk the whole array and keep the best one. Two starting values do something clever.

- `best` starts at -1. No array index is ever -1, so -1 means "none found".
- `best_dist` starts at `DOOR_RANGE`, not at some huge number. So a door only "wins" if it is closer than 2.6 m. A door further away than that can never be chosen.

The loop weighs every door. At the end `best` is the index of the nearest door in reach, or still -1.

> **Look deeper:** the distance is measured from the player's **eye**, 1.7 m up, to the door's center **on the floor**. So it is a sloping line, longer than the distance along the floor. With a reach of 2.6 m and an eye height of 1.7 m, the Pythagorean theorem gives the reach along the floor: the square root of (2.6 × 2.6 - 1.7 × 1.7), which is about 1.97 m. You must stand within about two meters of the middle of the doorway.

```c
static void door_step(Door *door, float dt)
{
    float goal = (float)door->target;
    door->open += (goal - door->open) * fminf(1.0f, dt * 4.0f);
}
```

These two lines are the animation. `goal` is the target as a `float`: 0.0 or 1.0. `(goal - door->open)` is the **gap**: how far the door still has to go. The line adds a **fraction** of that gap to `open`. The fraction is `dt * 4.0f`, where `dt` is the seconds since the last frame.

At 60 frames a second, `dt` is about 0.0167, so the fraction is about 0.067. Each frame the door covers about one fifteenth of the distance that is **left**:

| Frame | Gap before | Step (gap × 0.067) | `open` after |
| ----- | ---------- | ------------------ | ------------ |
| 1 | 1.000 | 0.067 | 0.067 |
| 2 | 0.933 | 0.062 | 0.129 |
| 3 | 0.871 | 0.058 | 0.187 |
| 10 | 0.537 | 0.036 | 0.498 |

The steps get smaller as the gap shrinks. The door starts fast and settles gently. This is called **easing**. It looks far better than a door that moves at one fixed speed and stops dead.

`fminf(1.0f, dt * 4.0f)` keeps the fraction from going over 1. If the game freezes for half a second, `dt * 4` would be 2, and the door would jump **past** its target. With the limit, the worst that can happen is that the door lands exactly on its target in one step. Because `goal` can be 0 as well as 1, the same line closes the door: the gap is then negative, and `open` shrinks.

```c
void doors_init(Door doors[], int *count)
{
    *count = (int)(sizeof(DOOR_START) / sizeof(DOOR_START[0]));
    for (int i = 0; i < *count; i++) {
        doors[i] = DOOR_START[i];
    }
}
```

`sizeof(DOOR_START)` is the size of the whole table in bytes. `sizeof(DOOR_START[0])` is the size of one row. Dividing gives the number of rows: 4. The function writes that through `count`, then copies each row into the game's own array. The game needs its own copy because `DOOR_START` is `const` and the game's doors must change. Add a fifth row to the table and the count becomes 5 by itself.

```c
int door_toggle_near(Door doors[], int count, Vector3 player)
{
    int n = door_nearest(doors, count, player);
    if (n < 0) return 0;
    doors[n].target = doors[n].target ? 0 : 1;
    return 1;
}
```

`n` is the nearest door in reach, or -1. If it is -1 the function returns 0: nothing happened. Otherwise the third line flips the target: if it was 1 it becomes 0, and if it was 0 it becomes 1. Then the function returns 1 to say a door was toggled. Notice what it does **not** do: it does not touch `open`.

```c
void doors_update(Door doors[], int count, float dt)
{
    for (int i = 0; i < count; i++) {
        door_step(&doors[i], dt);
    }
}
```

Once a frame, step every door. `&doors[i]` is the address of door `i`, so `door_step` changes the real door and not a copy. A door that is already at its target has a gap of 0, so its step is 0 and it stays still.

```c
void doors_collide(Door doors[], int count, Vector3 *pos, float radius)
{
    for (int i = 0; i < count; i++) {
        if (doors[i].open < 0.5f) box_push(door_box(doors[i]), pos, radius);
    }
}
```

For every door that is less than half open, build its box and push the player out of it with last week's `box_push`. A door that is half open or more blocks nothing. This is the whole of the rule "shut doors are solid". There is no new collision code this week: a shut door is just one more box.

> **Watch out:** the test is `open < 0.5f`, so you can walk through as soon as the door passes the halfway mark, about a sixth of a second after you press E. It feels quick and never leaves you stuck. One of this week's exercises asks you to change it.

```c
Vector3 door_slab_pos(Door door)
{
    float slide = door.open * DOOR_W;
    float dx = door.along_x ? slide : 0.0f;
    float dz = door.along_x ? 0.0f : slide;
    return (Vector3){ door.center.x + dx, DOOR_SLAB_Y, door.center.z + dz };
}
```

This turns the state into a place to draw. `slide` is how far the slab has moved: 0 m when shut and the full 2.5 m when open. The slide goes onto X or onto Z, never both. The result is the door's center shifted by the slide, at the height `DOOR_SLAB_Y`. When `open` is 1 the slab has moved one whole door-width sideways, so all of it is inside the wall.

---

## Part 7: Wiring the Doors into the Game

### Where do the doors go in a frame?

Every frame the game does two things: it **updates** (changes the numbers) and it **draws** (shows the numbers). The doors join both halves.

```
   +------------------------- one frame --------------------------+
   |  UPDATE                                                      |
   |    player_turn, player_walk     move the player              |
   |    world_collide                push out of walls            |
   |    doors_collide                push out of shut doors  NEW  |
   |    doors_update                 slide the doors         NEW  |
   |    E pressed? door_toggle_near  flip the nearest door   NEW  |
   |  DRAW                                                        |
   |    world_draw                   the level                    |
   |    game_draw_doors              the four door slabs     NEW  |
   |    game_hud                     the hint text                |
   +--------------------------------------------------------------+
```

The files `box.c`, `box.h`, `world.c`, `world.h`, `player.c` and `player.h` are in this week's folder exactly as you left them in Week 19. They are not printed again. The three files below tie everything together.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 20: the player, the sliding doors and
 *       the textured door model, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "door.h"
#include "player.h"

/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;         // Where the player is and the way they face.
    Door doors[DOOR_MAX];  // The sliding doors in the doorways.
    int door_count;        // How many doors are in use.
    Model door_model;      // The textured sliding blast-door leaf.
} Game;

/**
 * @brief Open the window, load the level and the door model, and reset.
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
| `#include "door.h"` and `#include "player.h"` | The struct below holds doors and a player, so it must know both types. |
| `Player player;` | The player from Week 12: a position, a yaw and a pitch. |
| `Door doors[DOOR_MAX];` | **New.** Room for eight doors. This is the game's own copy that `doors_init` fills. |
| `int door_count;` | **New.** How many of the eight are in use: four. |
| `Model door_model;` | **New.** The door shape and textures loaded from `door.glb`. One model is enough for all four doors. |
| `game_start`, `game_run`, `game_stop` | The three public functions: begin, loop, end. `main` calls only these. |

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 20: the player, the sliding doors and
 *       the textured door model, run as one loop.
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
    InitWindow(1600, 900, "C From Zero - Week 20: Doors");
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
 * @brief Load the door model, fully textured.
 * @param game The game that owns the model.
 * @return Nothing.
 */
static void game_make_models(Game *game)
{
    game->door_model = game_prop_model("assets/door.glb");
}

/**
 * @brief Put the player and the doors back to the start.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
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
 * @brief On the E key, toggle a nearby door.
 * @param game The game to act on.
 * @return Nothing.
 */
static void game_use(Game *game)
{
    if (!IsKeyPressed(KEY_E)) return;
    door_toggle_near(game->doors, game->door_count, game->player.position);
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
    game_use(game);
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
 * @brief Draw the whole 3D scene: the level, then the doors.
 * @param game The game to draw.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    EndMode3D();
}

/**
 * @brief Draw the screen overlay: the one-line controls hint.
 * @return Nothing.
 */
static void game_hud(void)
{
    DrawText("Mouse aim, WASD move, E for doors", 20, 20, 18, GRAY);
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
}

void game_stop(Game *game)
{
    game_drop_models(game);
    world_unload();
    CloseWindow();
}
```

### Breaking Down `game.c`

Each function is named in bold, in the order it appears in the file above.

**The includes**

The file's own header, then `world.h` for the level functions. `game.h` already brought in `door.h`, `player.h` and `raylib.h`.

**`game_open_window`**

| Line | What it does |
| ---- | ------------ |
| `SetConfigFlags(FLAG_MSAA_4X_HINT);` | Asks for smoother edges. It must come before the window opens. |
| `InitWindow(1600, 900, ...);` | Opens a window 1600 pixels wide and 900 tall, with this title. |
| `SetTargetFPS(60);` | Asks for 60 frames a second, so `dt` is near 1/60. |
| `DisableCursor();` | Hides the mouse pointer and keeps it inside the window, so the mouse can aim. |

**`game_crisp_tex`**

This makes one texture look sharp when it is far away or seen at a slant. An `id` of 0 means "no texture here", so the function leaves at once. `GenTextureMipmaps` makes smaller copies of the picture for use at a distance. `SetTextureFilter` chooses the best blending between them. Without these two lines, the rivets on a far door would sparkle and crawl as you walk.

**`game_crisp`**

A model has several materials, and every raylib material has 12 texture slots (colour, normal, roughness and so on). The outer loop walks the materials. The inner loop walks the 12 slots. Each slot is handed to `game_crisp_tex`, which skips the empty ones.

**`game_prop_model`**

A **prop** is an object placed in the level that is not part of the walls and floor. This function loads any prop. `LoadModel` reads the `.glb` file. `game_crisp` sharpens its textures. The loop then gives every material the same shader that lights the level, which `world_textured_shader` hands over. Without that loop the door would be drawn with raylib's plain default shader and would look flat and bright, like a sticker on the scene. Last, `world_mute_metal(model)`, the function you read in Week 18, checks each material's metalness number. A material whose number is 0 gets the black metalness picture, so the shader does not treat it as metal. The door's three materials all have the number 1, so here it changes nothing. It is in the loader so that any prop, with any material, comes out right. It comes after `game_crisp`, because the black dot needs no mipmaps.

**`game_make_models`**

Load the door, once, and keep it in the `Game`. The path is **relative**: it has no leading `/`, so it is looked up from the program's working directory. That is why `main.c` changes directory first, as you will see.

**`game_reset`**

Put the player at the start, and fill the doors from `DOOR_START`. `game->doors` is the array and `&game->door_count` is the address of the count, so `doors_init` can write the 4 into it.

**`game_move`**

The first three lines are Week 19: turn, walk, then get pushed out of the walls. The fourth line is new: get pushed out of any shut door, using the same radius. The fifth line is new: slide every door one step. The order matters. The player moves first, and is corrected second. If you collided first and walked second, the player would end each frame a little way inside a wall.

**`game_use`**

`IsKeyPressed` is true only on the **one frame** when the key goes down. That is what you want for a toggle. Its cousin `IsKeyDown` is true on every frame the key is held; with that, holding E for a quarter of a second would flip the door fifteen times. If E was not pressed this frame, the function leaves. If it was, the nearest door in reach is toggled. The function returns 1 or 0, and this week nothing needs that answer, so it is not stored.

**`game_update`**

The whole update half of a frame: move, then use.

**`game_draw_door`**

The model was built with its width along X. That is already right for a door whose wall runs along X, so its angle is 0. For a door whose wall runs along Z, the model must be turned a quarter turn: 90 degrees. `DrawModelEx` is `DrawModel` with extra controls. Its six arguments are:

| Argument | Value here | Meaning |
| -------- | ---------- | ------- |
| The model | `game->door_model` | What to draw |
| The position | `door_slab_pos(door)` | Where its center goes, slide included |
| The rotation axis | `(Vector3){ 0, 1, 0 }` | Turn about the Y axis, the upright one |
| The rotation angle | `angle` | 0 or 90, in degrees |
| The scale | `(Vector3){ 1, 1, 1 }` | Full size on every axis |
| The tint | `WHITE` | No colour change |

```
   top view                 along_x = 1, angle 0          along_x = 0, angle 90

                                                                  |
                               ==========                         |   the same model,
                                                                  |   turned about Y
```

**`game_draw_doors`**

Draw each of the four doors. One model, four draws, four different positions.

**`game_draw_world`**

Everything between `BeginMode3D` and `EndMode3D` is drawn in 3D through the camera. The level is drawn first, then the doors.

**`game_hud`**

A **HUD** (heads-up display) is the flat text and shapes drawn on top of the 3D view. This week it is one grey line of help, 20 pixels in from the left and 20 down from the top, 18 pixels tall.

**`game_draw`**

Build the camera from the player. `BeginDrawing` starts the frame. `ClearBackground` wipes it to a very dark blue-grey. The 3D world is drawn, then the HUD on top of it. `EndDrawing` shows the finished frame and waits so the game holds 60 frames a second.

**`game_frame`**

One frame: update, then draw. `GetFrameTime` is the `dt` that reaches `door_step`.

**`game_start`**

The order matters here too. The window must open first, because textures and shaders can only be loaded once a window exists. `world_load` must come before `game_make_models`, because the door borrows the shader that `world_load` creates.

**`game_run`**

The game loop from Week 10: run frames until the window is closed or Esc is pressed.

**`game_drop_models` and `game_stop`**

Give back what was loaded, in the reverse order: the door model, then the level, then the window.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 20 game: step into the engine folder for the
 *       assets, open the game, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 20 game: walk the level, open doors.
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

```c
#include "game.h"
```

One include is enough. `game.h` brings in `raylib.h`, which declares the three raylib functions used below.

```c
    Game game;
```

The one `Game` variable that holds everything. It lives in `main` for the whole run of the program.

```c
    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
```

This line is new, and it solves a real problem. The program asks for files by relative paths such as `assets/door.glb` and `shaders/level.vs`. A relative path is looked up from the **working directory**: the folder the program is "standing in". But those files are not in `WEEK020`. They are next door, in `engine`. Read the line from the inside out:

| Piece | What it gives |
| ----- | ------------- |
| `GetApplicationDirectory()` | The folder that holds the program itself, ending in a slash: `.../CFZME/WEEK020/` |
| `TextFormat("%s../engine", ...)` | Works like `printf` but hands back the text instead of printing it: `.../CFZME/WEEK020/../engine` |
| `ChangeDirectory(...)` | Makes that folder the working directory |

In a path, `..` means "the folder above". So `WEEK020/../engine` is "up out of `WEEK020`, then down into `engine`". After this line, `assets/door.glb` means `engine/assets/door.glb`. Without it, every load would fail and you would see an empty dark window. And because the line starts from where the **program** is, not from where **you** are, it works no matter which folder you launch the program from.

```c
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
```

Start, run, stop, and return 0 to say all went well. `main` stays tiny because each job has its own function.

---

## Part 8: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the game with sliding doors.
#
# BRIEF:
# make        builds doors, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := doors

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week
SOURCES := main.c game.c world.c player.c door.c box.c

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
| `PROGRAM := doors` | The name of the program to build. |
| `CC := cc` | The compiler to use: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | The compiler's switches: use the C17 standard, turn on every warning, and look for headers such as `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs for windows, input, sound and graphics. The `\` at the end of the first line joins it to the next. |
| `SOURCES := main.c game.c world.c player.c door.c box.c` | Every C file of the week. `door.c` is the new one. Leave it out and the linker will say `door_toggle_near` is an undefined symbol. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `doors`. |
| `$(PROGRAM): $(SOURCES)` | `doors` depends on the six C files. If any is newer than `doors`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the rule's target, `doors`. This line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not names of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the game with sliding doors.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, doors.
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
SOURCES="main.c game.c world.c player.c door.c box.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o doors
echo "Built: doors"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./doors
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="..."` and `FRAMEWORKS="..."` | The same two lists as in the `Makefile`. |
| `cc -std=c17 ... -o doors` | The same compile-and-link command, written out in full. |
| `echo "Built: doors"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./doors; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 9: Build and Run It

From the `WEEK020` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o doors
```

Now run it:

```
./doors
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** the program prints a log in the terminal as it loads. `main` changes directory before anything else. What do you expect the very first line of the log to say?

raylib prints about two hundred lines. Here are the ones that matter, in order. The start of each folder path is different on every Mac, so it is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../CFZME/WEEK020/../engine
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
```

| Line | What it proves |
| ---- | -------------- |
| `Working Directory: .../WEEK020/../engine` | The `ChangeDirectory` line in `main.c` ran, and ran first. |
| `[shaders/level.vs]` and `[shaders/level.fs]` | The shader files were found in `engine/shaders`. |
| `[assets/level.glb]` and `[assets/lightmap.png]` | The level and its baked light were found. |
| `[assets/door.glb]` ... `Meshes count: 3` | The door loaded, and it has three meshes: the slab, the panel and the lock. |
| `Materials count: 3` | One material for each of the three boxes: `plates`, `trim` and `eye`. |

Three boxes in Blender became three meshes in C. Every line says `INFO`. A line that says `WARNING` and names a file would mean a file was not found.

> **Watch out:** after the loading lines, macOS may print one line that begins `UNSUPPORTED (log once): POSSIBLE ISSUE: unit 3`. It comes from the Mac's graphics driver, not from your code. The shader has a place for the lightmap picture, and the door has no lightmap. The shader only reads that picture while it draws the level, so the door is not affected.

Now play:

1. Walk forward with **W**, stepping round the stone pedestal in the middle of the room. The door ahead of you is shut. Walk into it. You stop.
2. Stand close and press **E**. The door slides to the right, fast at first and then slowly.
3. Walk through into room B.
4. Turn round and press **E** again. The door slides back.
5. Press **E** twice quickly. The door starts to open and then turns back.

---

## Part 10: Watch It Run

These three pictures were taken in the **finished** game at the end of the book, not in this week's program. So they also show things you have not built yet: the red drones, the gold gear on its pedestal, the shotgun at the bottom right, and the score and health bar at the top left. Ignore those. The doors, the rooms and the way the doors move are exactly what your `doors` program has now. Your screen has one line of grey text at the top left and nothing else on top of the 3D view.

![The view from the start of room A: a shut steel door straight ahead and another in the right wall.](img/WEEK020-FIG05.png)

**Figure 5.** The start of the game, looking across room A. Look for:

- The shut door straight ahead, in the far wall. This is door 2, between rooms A and B. You can see the riveted slab filling the black frame, and the darker raised panel in its middle.
- A second shut door at the right edge of the picture, in the right-hand wall. This is door 0, between rooms A and D. It is the same model turned 90 degrees.
- Each door sits inside its casing. No light shows round its edges, because the slab is wider than the clear opening.

![A doorway seen from close up with the door almost fully slid away to the right.](img/WEEK020-FIG06.png)

**Figure 6.** Standing at door 2 just after pressing E. Look for:

- The thin, bright strip of steel just inside the right-hand post. That is the last edge of the slab, about to vanish into the wall. `open` is close to 1 but has not reached it yet.
- The next room, now in view through the opening.
- The door slid to the **right**. You are facing negative Z, so your right is positive X, and `door_slab_pos` adds the slide to X.

![The same doorway with the door fully open and nothing in the opening.](img/WEEK020-FIG07.png)

**Figure 7.** The same doorway a moment later. Look for:

- The strip of steel is gone. The whole slab is inside the wall, and nothing sticks out, because the door is thinner than the wall.
- The frame looks just as it did before you built any doors. An open door costs nothing to look at.

---

## Your Turn

**1. Easy: a longer reach.** In `door.h`, change `DOOR_RANGE` from `2.6f` to `4.0f`. Rebuild and run. From how far away can you now open a door? Put it back when you are done.

**2. Easy: a slow door.** In `door_step`, change the `4.0f` to `1.0f`. Predict first: will the door open faster or slower? Rebuild and watch.

**3. Medium: no walking through half-open doors.** In `doors_collide`, change `0.5f` to `0.9f`. Open a door and walk at it at once. What is different? Which feels better to play?

**4. Medium: start with one door open.** Change one row of `DOOR_START` so that the door between rooms A and B is already fully open when the game begins. You must change two numbers in the row. Why two?

**5. Medium: say it on the HUD.** Add a function `doors_open_count` to `door.h` and `door.c` that returns how many doors have a `target` of 1. In `game_hud`, draw a second line of text: `Doors open: N`. You will need to pass the game to `game_hud`. Remember the eight-line rule.

**6. Hard: a door that goes up.** Make the doors rise into the wall above instead of sliding sideways. Change `door_slab_pos` so the slide is added to Y. Then look at the numbers in Part 2: the wall above the doorway is only 1.0 m tall. What will you see from the next room, and how could you hide it?

**7. Game: a bigger panel.** Copy `door_figs.py` to a new name and change the `Panel` row of its `STEPS` table to make the panel 2.0 m wide. Render the figures. Then try making the panel 0.25 m thick, the same as the slab, and run it again. What does the last line of the output say, and why?

---

## Review

1. What three things make up a door in this game?
2. The `Door` struct has both `open` and `target`. What is the job of each, and which one does pressing E change?
3. Why is the door slab 0.25 m thick when the wall is 0.5 m thick?
4. What is z-fighting, and how does sinking each box into the one below prevent it?
5. In `door_nearest`, why does `best_dist` start at `DOOR_RANGE` and `best` start at -1?
6. In `door_step`, what does `fminf(1.0f, dt * 4.0f)` protect against?
7. Why does the door slow down as it nears its target?
8. Why does `game_use` call `IsKeyPressed` and not `IsKeyDown`?
9. Why are two of the doors drawn with an angle of 90 degrees?
10. What does the `ChangeDirectory` line in `main.c` do, and what would happen without it?

The answers are at the end of the book.

---

## Key Takeaways

1. A game door is a model, a small state, and a collision rule.
2. A sliding door's whole motion is one number, `open`, from 0 to 1. Its position is the center plus `open` times the width.
3. Keep "where it is" (`open`) apart from "where it is going" (`target`). Input changes the target. The update moves the door.
4. Easing adds a fraction of the remaining gap each frame. It is one line of code and it makes motion look natural.
5. Limit that fraction to 1, so a long frame can never throw the door past its target.
6. A nearest search keeps the best so far. Starting the best distance at the reach limits the search for free.
7. A shut door is just one more box for `box_push`. Reuse what you already have.
8. Never let two faces share a plane. Sink one box into another, and let `check_coplanar` prove it on every build.
9. Make a moving part thinner than the thing it hides in.
10. One model can be drawn many times, each with its own position and angle.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Applying the scale** | In Blender, baking an object's stretched size into its mesh so tools work in true meters. |
| **Bevel** | A small rounded or slanted edge in place of a sharp one. |
| **Blast door** | A heavy steel door; here, the game's sliding door model. |
| **Casing** | The frame round a doorway: two posts, a header and a sill. |
| **Clear opening** | The hole in a cased doorway that you can see and walk through. |
| **Conditional operator** | `test ? a : b`. Gives `a` if the test is true, and `b` if not. |
| **Coplanar** | Lying in the same flat plane. |
| **Dictionary** | A Python table that looks values up by name. |
| **Docstring** | The description in triple quotes at the top of a Python function. |
| **Easing** | Motion that changes speed smoothly, such as starting fast and settling gently. |
| **Gap** | How far a value still is from its target. |
| **Headless** | Running a program with no window. |
| **HUD** | Heads-up display: the flat text and shapes drawn over the 3D view. |
| **Model** | A 3D shape, with its textures, saved in a file. |
| **Nearest search** | Walking a list while keeping the closest item found so far. |
| **Prop** | An object placed in the level that is not part of the walls and floor. |
| **Public function** | A function declared in a header so that other files may call it. |
| **Relative path** | A file path with no leading slash, looked up from the working directory. |
| **Rough opening** | The bare hole cut in a wall, before the casing is added. |
| **Sliding door** | A door that moves sideways into the wall and does not swing. |
| **State** | The values that describe one thing at one moment. |
| **Toggle** | To flip something to its other state. |
| **Working directory** | The folder a running program looks in for relative paths. |
| **Z-fighting** | The flicker when two faces lie in the same plane and the graphics card cannot tell which is in front. |

---

Next: [Week 20a — Every Line and Every Step in LLDB](WEEK020a.md).
