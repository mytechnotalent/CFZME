# Week 14: Four Rooms: Floor, Ceiling, Walls and Doorways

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

- Draw the floor plan of the game's four rooms and give the coordinate of every wall face and every doorway
- Read the level's **constants** at the top of `engine/build_level.py` and say why every one is a **binary fraction** of a meter
- Build any box from its low and high edges with `slab`, and split a wall round its doorways with `spans`
- Explain why the level has **one** floor slab and **one** ceiling slab, not four of each
- Work a wall through by hand: its solid pieces, the **lintel** over each doorway, and the collision records it leaves behind
- Explain how the **casing** hides the cut edge of a wall, and why no two faces of the shell ever overlap in one plane
- Build one room by hand in the Blender window, then the whole shell with the script `build_shell.py`
- Walk through your shell in the C `viewer`, and read your position off the screen

This week belongs to **Chapter 14: The level shell** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 13

Last week you met Blender twice: once with the mouse, and once as a program you drive from Python. You built a crate on a small floor and walked round it.

- A Blender script is plain Python that does `import bpy`. You run it **headless**, with no window: `Blender --background --python script.py`.
- `clear_scene` in `engine/build_level.py` deletes everything, so a build always starts from an empty world.
- `add_box(name, location, size, material)` adds one box. `location` is the box's **center** as (x, y, z). `size` is its (width, height, depth). All in meters, and **Y is up**.
- The export call writes the scene to one `.glb` file. `export_yup=False` keeps the axes exactly as you typed them.
- The C `viewer` loads a `.glb` named on the command line with `LoadModel`, draws it with `DrawModel`, and lets you walk with W, A, S and D.

Here is `add_box` again, because every box of this week goes through it:

```python
def add_box(
    name: str,
    location: tuple[float, float, float],
    size: tuple[float, float, float],
    material: bpy.types.Material,
) -> bpy.types.Object:
    """Add a cube, scale it to a size in meters, and give it a material.

    Args:
        name: The object's name, as it appears in the glTF.
        location: The center of the box as x, y, z in meters.
        size: The box's extent as width, height, depth in meters.
        material: The material to apply to the whole box.

    Returns:
        The new box object.
    """
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    box = bpy.context.active_object
    box.name = name
    box.data.transform(Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    box.data.materials.append(material)
    lo = tuple(location[k] - size[k] / 2.0 for k in range(3))
    hi = tuple(location[k] + size[k] / 2.0 for k in range(3))
    BOXES.append((name, lo, hi))
    return box
```

| Lines | What they do |
| ----- | ------------ |
| `bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)` | Adds a cube 1 m on each side, centered where you asked. |
| `box = bpy.context.active_object` and `box.name = name` | Takes hold of the new cube and names it. |
| `box.data.transform(Matrix.Diagonal(...))` | Stretches the cube's corners to the size you asked for. |
| `box.data.materials.append(material)` | Gives the box its material. |
| `lo = ...` and `hi = ...` | Work out the box's low corner and high corner: the center less half the size, and the center plus half the size. |
| `BOXES.append((name, lo, hi))` | Writes the box down in the list `BOXES`, for the checks of next week. |
| `return box` | Hands the new object back. |

And the three arguments of the export call you used:

```python
    bpy.ops.export_scene.gltf(
        filepath=str(OUT),
        export_format="GLB",
        export_yup=False,
    )
```

One crate is not a level. This week you call `add_box` thirty-three times, without typing a single center by hand, and get four rooms you can walk through.

---

## Part 1: The Plan

### What is a shell?

The **shell** of a level is the level with nothing in it: the floor, the ceiling, the walls, and the holes in the walls. No lamps, no crates, no colour. A builder would call it the bare structure. Everything else in the game stands on it, hangs from it or is fixed to it, so it has to be exactly right first.

Your shell is made of four kinds of box:

| Part | What it is | How many boxes |
| ---- | ---------- | -------------- |
| **Slab** | A wide, flat box. The floor is one slab and the ceiling is another. | 2 |
| **Wall** | An upright box, 0.5 m thick and 4 m high. A wall with a doorway is cut into several boxes. | 15 |
| **Lintel** | The piece of wall that carries on **above** a doorway. It is counted in the 15 wall boxes. | (4 of the 15) |
| **Casing** | The frame round a doorway: two posts, a header and a sill. | 16 |

That is 2 + 15 + 16 = 33 boxes. A **doorway** is not a box at all. It is the gap where a wall has no box.

### What is a floor plan?

A **floor plan** is a drawing of a building from straight above, as if the roof were lifted off. It shows two of the three axes. In this project **Y is up**, so a floor plan shows **X** (left and right) and **Z** (up and down the page).

Here is the whole level. The four rooms are named A, B, C and D. The player starts in the middle of room A, at x = 0, z = 0, facing "up" the page, toward negative Z.

```
        x = -6.5  -6                     6   6.5                    18.5  19
             |    |                      |   |                      |    |
 z = -19   - +----+----------------------+---+----------------------+----+
 z = -18.5 - |    +----------------------+   +----------------------+    |
             |    |                      |   |                      |    |
             |    |        Room B        |   |        Room C        |    |
 z = -12.5 - |    |      (0, -12.5)        1      (12.5, -12.5)     |    |
             |    |                      |   |                      |    |
             |    |                      |   |                      |    |
 z = -6.5  - |    +---------   ----------+   +---------   ----------+    |
                                 2                         3
 z = -6    - |    +---------   ----------+   +---------   ----------+    |
             |    |                      |   |                      |    |
             |    |        Room A        |   |        Room D        |    |
 z = 0     - |    |        (0, 0)          0        (12.5, 0)       |    |
             |    |      you start       |   |                      |    |
             |    |                      |   |                      |    |
 z = 6     - |    +----------------------+   +----------------------+    |
 z = 6.5   - +----+----------------------+---+----------------------+----+

   The numbers 0, 1, 2 and 3 mark the four doorways.
```

Read the edges of the drawing like a ruler. Each room is 12 m across **inside** its walls. Room A runs from x = -6 to x = 6 and from z = -6 to z = 6. Then comes a wall 0.5 m thick, from x = 6 to x = 6.5. Then room D, from x = 6.5 to x = 18.5.

| Room | Center (x, z) | Inside, along X | Inside, along Z |
| ---- | ------------- | --------------- | --------------- |
| A | (0, 0) | -6 to 6 | -6 to 6 |
| B | (0, -12.5) | -6 to 6 | -18.5 to -6.5 |
| C | (12.5, -12.5) | 6.5 to 18.5 | -18.5 to -6.5 |
| D | (12.5, 0) | 6.5 to 18.5 | -6 to 6 |

| Doorway | Center (x, z) | Joins | Its wall runs along |
| ------- | ------------- | ----- | ------------------- |
| 0 | (6.25, 0) | A and D | Z |
| 1 | (6.25, -12.5) | B and C | Z |
| 2 | (0, -6.25) | A and B | X |
| 3 | (12.5, -6.25) | D and C | X |

> **Stop and predict:** the center of room A is at x = 0 and the center of room D is at x = 12.5. Why 12.5, and not 12?

Because between the two rooms there is a wall. From the middle of A you cross half a room (6 m), one wall (0.5 m) and half of the next room (6 m). That is 12.5 m. This distance has a name in the code: `PITCH`, the step from one room's center to the next.

### The same plan, from the side

A floor plan hides the heights, so here is one doorway seen from inside a room. This is the **Y** axis.

```
   y = 4.25  +=========================================+   top of the ceiling slab
   y = 4     +-----------------------------------------+   ceiling's underside, top of the walls
             |              lintel (wall)              |
   y = 3     |          +---------------+              |   top of the doorway
             |          |               |              |
             |   wall   |    doorway    |     wall     |
             |          |   2.5 m wide  |              |
             |          |               |              |
   y = 0     +----------+---------------+--------------+   top of the floor slab
   y = -0.25 +=========================================+   bottom of the floor slab
```

The floor slab's **top** is at y = 0. That is the surface you stand on, so every height in the level is measured from it. The slab itself hangs below, down to y = -0.25.

### The four figures you will build

You will build the shell in stages. The script of this week renders a picture after each one.

![One wide, flat grey slab lying on a darker studio floor.](img/WEEK014-FIG01.png)

**Figure 1.** The floor: a single slab, 25.5 m on each side and 0.25 m thick, seen from above. It is one box, with no line across it anywhere.

![One square room with four white walls and no roof; there is a gap in the right-hand wall.](img/WEEK014-FIG02.png)

**Figure 2.** One room on its own: a floor, four walls, and one doorway cut in the right-hand wall. This is the warm-up you will also build by hand in Part 8.

![Four rooms in a two-by-two grid seen from above with the roof off; a gap in each of the four inner walls.](img/WEEK014-FIG03.png)

**Figure 3.** The whole level with the ceiling lifted off. Room A is at the bottom left, B at the top left, C at the top right and D at the bottom right, the same way round as the floor plan. Find the four doorways: one in each arm of the cross of inner walls.

---

## Part 2: The Numbers at the Top

### What is a constant?

A **constant** is a name for a value that never changes while the program runs. You met them in C as `#define`. Python has no special word for one. By habit, a name in CAPITALS means "this is a constant, do not change it".

Every size of the level is written **once**, at the top of `engine/build_level.py`. Here are the ones that shape the shell:

```python
#: The size of one room inside its walls, in meters.
CELL: float = 12.0
#: Half of one room, from its center to a wall face.
HALF: float = CELL / 2.0
#: How thick each wall is, in meters.
WALL_T: float = 0.5
#: How tall the walls stand, in meters.
WALL_H: float = 4.0
#: The distance from one room's center to the next (room plus one wall).
PITCH: float = CELL + WALL_T
#: The width of the rough doorway cut through a wall, in meters.
DOOR_W: float = 2.5
#: The height of the rough doorway, in meters; wall continues above it.
DOOR_H: float = 3.0
#: How wide each casing post and the casing header are, in meters.
CASE_W: float = 0.375
#: How far the casing wraps into the rough opening, hiding the wall's cut edge.
CASE_LAP: float = 0.125
#: How far the casing stands proud of each wall face, in meters.
CASE_PROUD: float = 0.125
```

### Breaking Down the Constants

```python
#: The size of one room inside its walls, in meters.
CELL: float = 12.0
```

A line that starts with `#` is a **comment**: a note for people, which Python skips. The `#:` form is a note about the name on the next line. `CELL` is the name. `: float` is a **type hint**: it tells the reader that the value is a number with a decimal point. `= 12.0` gives the value. One room is 12 m across, measured **inside** its walls.

```python
#: Half of one room, from its center to a wall face.
HALF: float = CELL / 2.0
```

`HALF` is not typed as a number. It is **worked out** from `CELL`: 12 / 2 = 6. This matters. If you ever change `CELL` to 16, `HALF` becomes 8 by itself, and so does everything else built from it. Stand in the middle of a room and every wall face is `HALF` meters away.

```python
#: How thick each wall is, in meters.
WALL_T: float = 0.5
#: How tall the walls stand, in meters.
WALL_H: float = 4.0
```

Walls are half a meter thick and four meters high. `T` is for thickness, `H` for height.

```python
#: The distance from one room's center to the next (room plus one wall).
PITCH: float = CELL + WALL_T
```

`PITCH` is 12 + 0.5 = 12.5. It is the step from the center of one room to the center of the next, which you worked out in Part 1. Without it, the number 12.5 would be typed in a dozen places, and one day somebody would change eleven of them.

```python
#: The width of the rough doorway cut through a wall, in meters.
DOOR_W: float = 2.5
#: The height of the rough doorway, in meters; wall continues above it.
DOOR_H: float = 3.0
```

The **rough opening** is the bare hole in the wall before any frame is put round it: 2.5 m wide and 3 m high. The wall is 4 m high, so 1 m of wall carries on above each doorway. That piece is the **lintel**.

```python
#: How wide each casing post and the casing header are, in meters.
CASE_W: float = 0.375
#: How far the casing wraps into the rough opening, hiding the wall's cut edge.
CASE_LAP: float = 0.125
#: How far the casing stands proud of each wall face, in meters.
CASE_PROUD: float = 0.125
```

These three belong to the **casing**, the frame round a doorway. A post is 0.375 m wide. It **laps** 0.125 m into the opening, which means it covers the edge of the hole by that much. It stands **proud** of the wall by 0.125 m, which is a builder's word for "sticks out past". Part 7 shows why both of those small numbers are there.

| Name | Value | How it is made |
| ---- | ----- | -------------- |
| `CELL` | 12.0 | typed |
| `HALF` | 6.0 | `CELL / 2` |
| `WALL_T` | 0.5 | typed |
| `WALL_H` | 4.0 | typed |
| `PITCH` | 12.5 | `CELL + WALL_T` |
| `DOOR_W` | 2.5 | typed |
| `DOOR_H` | 3.0 | typed |
| `CASE_W` | 0.375 | typed |
| `CASE_LAP` | 0.125 | typed |
| `CASE_PROUD` | 0.125 | typed |

### What is a binary fraction?

Look at the fractions in that table: 0.5, 0.375, 0.125. Written as ordinary fractions they are 1/2, 3/8 and 1/8. The bottom number is always a power of two: 2, 4, 8, 16, 32. A number like that is called a **binary fraction**.

A computer stores numbers in binary, so it can store halves, quarters and eighths **exactly**. It cannot store a tenth exactly, just as you cannot write one third exactly in decimal (0.3333...). Ask Python:

```
>>> 0.1 + 0.2
0.30000000000000004
>>> (0.1 + 0.2) == 0.3
False
>>> 0.125 + 0.25
0.375
>>> (0.125 + 0.25) == 0.375
True
```

One tenth plus two tenths is not quite three tenths. One eighth plus one quarter is exactly three eighths.

Why does a level care? Because a wall is built by sums. The left end of a doorway is its center **minus** 1.25. The right end is its center **plus** 1.25. The next piece of wall must start exactly where the doorway stops. If the two sums came out a hair apart, you would get a crack one hair wide, and you would see the dark behind the level shining through it. With binary fractions the two sums give the very same number, every time.

> **Try it:** every size in the shell is a multiple of 1/16 m (0.0625). Check three: 0.375 × 16 = 6. 12.5 × 16 = 200. 2.5 × 16 = 40. A whole number each time means the size is a binary fraction.

### What is symmetry?

A shape has **mirror symmetry** if one half is the mirror picture of the other half. Fold it along the middle line and the two halves match.

This level is built to be symmetric at every scale:

- Every doorway sits at the exact **middle** of its room's wall. So each wall is the same to the left of its doorway as to the right.
- The whole level is mirror-symmetric about the line x = 6.25, and again about the line z = -6.25. Those are the two center lines of the level, and each one runs straight through two doorways.
- From next week on, everything put **into** a room (mouldings, beams, lamps, crates) is placed in mirrored pairs about the room's two center lines.

```
          the two center lines of the level

                      x = 6.25
                         :
        +----------+-----:-----+----------+
        |    B     |     1     |    C     |
        |          |     :     |          |
   .....+----2-----+.....:.....+----3-----+.....  z = -6.25
        |          |     :     |          |
        |    A     |     0     |    D     |
        +----------+-----:-----+----------+
                         :
```

Symmetry and binary fractions work together. A mirrored pair is made with one plus and one minus: the center plus 4.5, the center minus 4.5. Because both results are exact, the left half is truly the mirror of the right half, down to the last bit.

### The rooms and the doorways

Two more constants hold the plan itself:

```python
#: Each doorway as x, z center and whether its wall runs along X, matching the
#: doors the engine animates in door.c.
DOORWAYS: tuple[tuple[float, float, bool], ...] = (
    (PITCH / 2.0, 0.0, False),
    (PITCH / 2.0, -PITCH, False),
    (0.0, -PITCH / 2.0, True),
    (PITCH, -PITCH / 2.0, True),
)
#: The x, z center of each room: A, B, C, D.
ROOMS: tuple[tuple[float, float], ...] = (
    (0.0, 0.0),
    (0.0, -PITCH),
    (PITCH, -PITCH),
    (PITCH, 0.0),
)
```

### Breaking Down the Tables

```python
DOORWAYS: tuple[tuple[float, float, bool], ...] = (
```

A **tuple** is a fixed row of values in round brackets, such as `(6.25, 0.0, False)`. Once made, it cannot be changed, which suits a constant. `DOORWAYS` is a tuple of tuples: a table. The type hint says each row holds a `float`, a `float` and a `bool`, and the `...` says "any number of such rows". A **bool** is a value that is either `True` or `False`.

```python
    (PITCH / 2.0, 0.0, False),
    (PITCH / 2.0, -PITCH, False),
```

Each row is one doorway: its center x, its center z, and whether its wall runs along X. Doorway 0 is at x = 12.5 / 2 = 6.25 and z = 0. That is the middle of the wall between rooms A and D, which is 0.5 m thick and runs from x = 6 to x = 6.5. Its wall runs along Z, so the last value is `False`. Doorway 1 is the same, one `PITCH` further away at z = -12.5.

```python
    (0.0, -PITCH / 2.0, True),
    (PITCH, -PITCH / 2.0, True),
)
```

Doorways 2 and 3 are in the wall that runs along X at z = -6.25, so their last value is `True`. One is at x = 0 and one at x = 12.5: straight ahead of the middle of room A and of room D.

```python
ROOMS: tuple[tuple[float, float], ...] = (
    (0.0, 0.0),
    (0.0, -PITCH),
    (PITCH, -PITCH),
    (PITCH, 0.0),
)
```

`ROOMS` gives the x and z of each room's center, in the order A, B, C, D. Not one of these eight rows has 6.25 or 12.5 typed in it. They are all made from `PITCH`, so the plan stretches by itself if a room or a wall changes size.

### The two notebooks

The script also keeps two lists as it builds:

```python
#: Every box added so far, as name, low corner, high corner, for the checker.
BOXES: list[tuple[str, tuple[float, ...], tuple[float, ...]]] = []
#: Every solid the player collides with, as name, min x, min z, max x, max z.
SOLIDS: list[tuple[str, float, float, float, float]] = []
```

A **list** is a row of values in square brackets that **can** grow. Both lists start empty: `[]`.

- `BOXES` gets one entry for every box drawn: its name, its low corner and its high corner. You saw `add_box` do that in the review.
- `SOLIDS` gets one entry for every rectangle of floor the player must not walk into: a name, then the low x, low z, high x and high z. There is no y. The player never jumps, so collision in this game is flat.

Think of them as two notebooks kept by the builder. One says "here is what I built". The other says "here is where you cannot walk".

---

## Part 3: Three Small Helpers

`add_box` wants a **center** and a **size**. But you have just seen that the plan is easier to read as **edges**: "this wall runs from x = 6 to x = 6.5". The first helper lets you build with edges.

### `slab`

```python
def slab(
    name: str,
    x: tuple[float, float],
    y: tuple[float, float],
    z: tuple[float, float],
    material: bpy.types.Material,
) -> None:
    """Add a box from its low and high edge on each axis.

    Args:
        name: The object's name.
        x: The low and high X of the box, in meters.
        y: The low and high Y (height) of the box, in meters.
        z: The low and high Z of the box, in meters.
        material: The material to apply.

    Returns:
        None.
    """
    center = ((x[0] + x[1]) / 2.0, (y[0] + y[1]) / 2.0, (z[0] + z[1]) / 2.0)
    add_box(name, center, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), material)
```

### Breaking Down `slab`

```python
def slab(
    name: str,
    x: tuple[float, float],
    y: tuple[float, float],
    z: tuple[float, float],
    material: bpy.types.Material,
) -> None:
```

`def` starts a function. `slab` takes five **parameters**: a name, three pairs, and a material. Each pair is a tuple of two numbers: the **low** edge and the **high** edge on one axis. `-> None` says the function hands nothing back. It does its work by adding a box to the scene.

```python
    """Add a box from its low and high edge on each axis.
    ...
    """
```

The text in triple quotes is the **docstring**: the function's own description. Python does not run it.

```python
    center = ((x[0] + x[1]) / 2.0, (y[0] + y[1]) / 2.0, (z[0] + z[1]) / 2.0)
```

`x[0]` is the first value of the pair `x`, the low edge. `x[1]` is the second, the high edge. Counting starts at 0, as it does in C. The center on one axis is the low edge plus the high edge, divided by two. This line does that for all three axes and packs the answers into one tuple.

```python
    add_box(name, center, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), material)
```

The size on one axis is the high edge minus the low edge. This line works out all three sizes and calls `add_box`. So `slab` adds nothing of its own to Blender. It only does the arithmetic you would otherwise do in your head, and get wrong.

Try one by hand. The wall between rooms A and D runs from x = 6 to x = 6.5:

| Axis | Low | High | Center = (low + high) / 2 | Size = high - low |
| ---- | --- | ---- | ------------------------- | ----------------- |
| X | 6 | 6.5 | 6.25 | 0.5 |
| Y | 0 | 4 | 2 | 4 |

> **Look deeper:** `slab` is a general word here. The floor is a slab, but the script also calls `slab` for every wall piece and every casing post. In this file, "slab" just means "a box given by its edges".

### `solid`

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

### Breaking Down `solid`

```python
def solid(name: str, x: tuple[float, float], z: tuple[float, float]) -> None:
```

`solid` takes a name and two pairs: the low and high x, and the low and high z. There is no y pair, because collision is flat.

```python
    SOLIDS.append((name, x[0], z[0], x[1], z[1]))
```

`append` adds one entry to the end of a list. The entry is a tuple of five values, in the order **name, min x, min z, max x, max z**. Note the order: both low values first, then both high values. That is the order of the fields of the `Box` struct that the C game uses in a later week.

`solid` draws nothing. It is the second notebook.

### `spans`

This is the cleverest function of the week, and it is four lines long. It answers one question: *a wall runs from here to there, and it has doorways at these places. Which stretches of it are solid?*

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

A **span** is a stretch of a line, given by where it starts and where it ends. A **gap** is a stretch that is left open.

### Breaking Down `spans`

```python
def spans(a: float, b: float, gaps: tuple[float, ...], half: float) -> list[tuple[float, float]]:
```

Four parameters. `a` and `b` are the two ends of the wall. `gaps` is a tuple with the **center** of each doorway; it may be empty. `half` is half the width of a doorway. The function hands back a list of pairs: the solid spans.

```python
    edges = [a, b]
```

Start a list with the two ends of the wall. Every number in this list will be a place where the wall changes between solid and open. The two ends are the first such places.

```python
    for g in gaps:
        edges += [g - half, g + half]
```

A `for` loop runs its indented lines once for each value in `gaps`, with `g` set to that value. For each doorway it adds two more numbers to the list: where the gap starts (`g - half`) and where it stops (`g + half`). `+=` on a list means "add these on the end". If `gaps` is empty, the loop does not run at all.

```python
    edges.sort()
```

Put the numbers in order, lowest first. Now the list reads along the wall like a ruler: *start, gap begins, gap ends, gap begins, gap ends, end*.

```python
    return [(edges[i], edges[i + 1]) for i in range(0, len(edges) - 1, 2)]
```

This is the line that needs care. `len(edges)` is how many numbers are in the list. `range(0, len(edges) - 1, 2)` counts 0, 2, 4, ... in steps of two. For each such `i`, it makes the pair `(edges[i], edges[i + 1])`. The square brackets round the whole thing build a list from those pairs. This form, a loop written inside brackets, is called a **list comprehension**.

So it pairs up number 0 with number 1, number 2 with number 3, number 4 with number 5. Those are exactly the solid stretches. The pairs it skips (1 with 2, 3 with 4) are the gaps.

### Working `spans` by hand

Take the wall between the left rooms and the right rooms. It runs along Z from z = -18.5 to z = 6, and it has doorways at z = 0 and z = -12.5. Half a doorway is 1.25.

```
   edges = [a, b]                      [-18.5, 6.0]
   after the doorway at 0              [-18.5, 6.0, -1.25, 1.25]
   after the doorway at -12.5          [-18.5, 6.0, -1.25, 1.25, -13.75, -11.25]
   after edges.sort()                  [-18.5, -13.75, -11.25, -1.25, 1.25, 6.0]

   index:      0        1         2        3       4      5
            -18.5    -13.75    -11.25    -1.25    1.25   6.0
              |########|          |########|       |######|
              +- span -+   gap    +- span -+  gap  +-span-+
               pair 0,1            pair 2,3        pair 4,5
```

> **Stop and predict:** how many solid spans does a wall with two doorways have? How many does a wall with no doorway have?

Three, and one. Here is the real function saying so. These lines were typed into Blender's Python console (you will open it yourself in the companion notebook):

```
>>> bl.spans(-18.5, 6.0, (0.0, -12.5), 1.25)
[(-18.5, -13.75), (-11.25, -1.25), (1.25, 6.0)]
>>> bl.spans(-18.5, 6.0, (), 1.25)
[(-18.5, 6.0)]
```

With no gaps, the list of edges is just `[a, b]`, and the one pair is the whole wall. The function needs no special case for "no doorway". That is the mark of a good small function.

> **Watch out:** `spans` trusts you. If a gap pokes out past the end of the wall, or two gaps overlap, the sorted list no longer reads solid, gap, solid, and the pairs come out wrong. The level never asks for that, so the function does not check for it.

---

## Part 4: One Floor, One Ceiling

### `build_shell`

```python
def build_shell(mat: dict[str, bpy.types.Material]) -> None:
    """Lay one floor slab and one ceiling slab under and over the whole level.

    A single slab each means no floor or ceiling seam exists anywhere.

    Args:
        mat: The shared materials.

    Returns:
        None.
    """
    x = (-HALF - WALL_T, PITCH + HALF + WALL_T)
    z = (-PITCH - HALF - WALL_T, HALF + WALL_T)
    slab("Floor", x, (-0.25, 0.0), z, mat["floor"])
    slab("Ceiling", x, (WALL_H, WALL_H + 0.25), z, mat["ceiling"])
```

### Breaking Down `build_shell`

```python
def build_shell(mat: dict[str, bpy.types.Material]) -> None:
```

The one parameter, `mat`, is a **dictionary**: a table that looks values up by name. Each name, such as `"floor"`, looks up a Blender material. The function does not make materials. Whoever calls it decides what the floor looks like. This week that is a plain grey; in Week 16 it will be marble.

```python
    x = (-HALF - WALL_T, PITCH + HALF + WALL_T)
```

The low and high X of the slab. Low: from the middle of room A go back half a room and one wall, -6 - 0.5 = -6.5. High: go one pitch to the middle of room D, then half a room and one wall, 12.5 + 6 + 0.5 = 19. So the slab runs **under the outer walls** as well as under the rooms.

```python
    z = (-PITCH - HALF - WALL_T, HALF + WALL_T)
```

The same on Z: from -12.5 - 6 - 0.5 = -19 to 6 + 0.5 = 6.5. Both pairs are 25.5 m long. The slab is square.

```python
    slab("Floor", x, (-0.25, 0.0), z, mat["floor"])
```

The floor: from y = -0.25 up to y = 0. `mat["floor"]` looks up the material named `floor`. The **top** of the floor is at 0, so "y = 1.7" means "1.7 m above the floor" everywhere in the game.

```python
    slab("Ceiling", x, (WALL_H, WALL_H + 0.25), z, mat["ceiling"])
```

The ceiling: the same `x` and `z`, from y = 4 up to y = 4.25. Its **underside** is at `WALL_H`, exactly where the walls stop. It sits on the walls like a lid on a box.

| Slab | X | Y | Z | Size |
| ---- | - | - | - | ---- |
| `Floor` | -6.5 to 19 | -0.25 to 0 | -19 to 6.5 | 25.5 × 0.25 × 25.5 |
| `Ceiling` | -6.5 to 19 | 4 to 4.25 | -19 to 6.5 | 25.5 × 0.25 × 25.5 |

### Why one slab, and not four?

Four rooms. It is natural to think "four floors". Here is what that would look like from above:

```
   FOUR FLOORS (do not)                    ONE FLOOR (do)

   +-----------+ +-----------+             +---------------------------+
   |  floor B  | |  floor C  |             |                           |
   +-----------+ +-----------+             |                           |
        what is under this wall?           |         one slab          |
   +-----------+ +-----------+             |                           |
   |  floor A  | |  floor D  |             |                           |
   +-----------+ +-----------+             +---------------------------+
```

Four floors give you three problems, and one slab has none of them:

| Problem with four floors | Why one slab cures it |
| ------------------------ | --------------------- |
| A **seam**: a line where two boxes meet. In a doorway you would walk across the join between two floors, and with a pattern on the floor you would see it. | One box has no join anywhere. |
| The floor of a doorway belongs to neither room. You would need a fifth, sixth, seventh and eighth little floor for the four doorways. | The slab is already there, under every wall and every doorway. |
| Four floors and four doorway floors must all have their tops at exactly the same height, or they overlap or leave a step. | One top face, at y = 0. |

The docstring of the function says the same in one line: *a single slab each means no floor or ceiling seam exists anywhere.*

There is a quieter gain too. The walls stand **on** the floor slab and the ceiling sits **on** the walls. So the bottom of every wall and the top of every wall is pressed against a slab. Nobody can ever see those faces, and no light leaks in at the foot of a wall.

> **Stop and predict:** the slab is 25.5 m wide. Two rooms and three walls are 12 + 12 + 0.5 + 0.5 + 0.5. Does that agree?

It is 25.5. Two rooms, the wall between them, and the two outer walls.

Figure 1 in Part 1 is this function's work, with the ceiling lifted off so that you can see the floor.

---

## Part 5: One Wall

### What does a wall with a doorway look like?

You cannot cut a hole in a box. A box is a box. So a wall with a doorway is made of **several** boxes that leave a hole between them:

```
   a wall with one doorway, seen from the side

   y = 4   +----------------+---------------+----------------+
           |                |    lintel     |                |
   y = 3   |                +---------------+                |
           |     span 0     |               |     span 1     |
           |                |    doorway    |                |
           |                |   (no box)    |                |
   y = 0   +----------------+---------------+----------------+
```

Two tall boxes, one each side of the doorway, and one short box across the top. The short one is the **lintel**. A wall with two doorways needs three tall boxes and two lintels.

### `wall`

```python
def wall(
    name: str,
    fixed: tuple[float, float],
    run: tuple[float, float],
    along_x: bool,
    mat: dict[str, bpy.types.Material],
    doors: tuple[float, ...] = (),
) -> None:
    """Raise one wall, cut by doorways, with a wall lintel over each doorway.

    Args:
        name: The base name for the wall's boxes.
        fixed: The low and high edge of the wall across its thickness.
        run: The low and high end of the wall along its length.
        along_x: True if the wall runs along X, False if along Z.
        mat: The shared materials.
        doors: The center of each doorway along the wall's length.

    Returns:
        None.
    """
    clear = DOOR_W / 2.0 - CASE_LAP
    pieces = [(s, (0.0, WALL_H)) for s in spans(run[0], run[1], doors, DOOR_W / 2.0)]
    pieces += [((d - DOOR_W / 2.0, d + DOOR_W / 2.0), (DOOR_H, WALL_H)) for d in doors]
    for i, (s, y) in enumerate(pieces):
        x, z = (s, fixed) if along_x else (fixed, s)
        slab(f"{name}{i}", x, y, z, mat["wall"])
    for s in spans(run[0], run[1], doors, clear):
        x, z = (s, fixed) if along_x else (fixed, s)
        solid(name, x, z)
```

### Breaking Down `wall`

```python
def wall(
    name: str,
    fixed: tuple[float, float],
    run: tuple[float, float],
    along_x: bool,
    mat: dict[str, bpy.types.Material],
    doors: tuple[float, ...] = (),
) -> None:
```

Six parameters. The two pairs are the heart of it:

- `run` is the low and high end of the wall **along its length**.
- `fixed` is the low and high edge of the wall **across its thickness**. It is called fixed because it is the same for every piece of the wall.

`along_x` says which way the wall runs. If it is `True`, `run` is a pair of x values and `fixed` is a pair of z values. If it is `False`, it is the other way round. `doors` holds the center of each doorway, measured along the wall. The `= ()` gives it a **default value**: leave it out and the wall has no doorways.

```
   top view of a wall that runs along Z  (along_x = False)

              fixed[0]  fixed[1]
                 |        |
     run[0] -    +--------+
                 |        |
                 |  wall  |        run   = where it starts and stops
                 |        |        fixed = its two faces
     run[1] -    +--------+
```

```python
    clear = DOOR_W / 2.0 - CASE_LAP
```

Half the width of the **clear opening**: 2.5 / 2 - 0.125 = 1.125. The clear opening is the hole you can actually walk through once the casing is in place. It is narrower than the rough opening, because each casing post laps 0.125 m into the hole. This number is used at the very end, for collision.

```python
    pieces = [(s, (0.0, WALL_H)) for s in spans(run[0], run[1], doors, DOOR_W / 2.0)]
```

A list comprehension again. It calls `spans` to get the solid stretches of the wall, leaving a gap of half a door width (1.25) each side of every doorway center. For each span `s` it makes a pair: the span itself, and the heights `(0.0, WALL_H)`. So `pieces` is now a list of the **tall** boxes, each one from the floor to the top of the wall.

```python
    pieces += [((d - DOOR_W / 2.0, d + DOOR_W / 2.0), (DOOR_H, WALL_H)) for d in doors]
```

Now the lintels. For each doorway center `d`, add one more piece. Along the wall it runs from `d - 1.25` to `d + 1.25`: exactly the gap. In height it runs from `DOOR_H` to `WALL_H`: from 3 to 4. So every gap that `spans` left open is closed again above the doorway. With no doorways, this line adds nothing.

```python
    for i, (s, y) in enumerate(pieces):
```

Loop over every piece. `enumerate` hands out a counter with each one: `i` is 0, then 1, then 2. `(s, y)` takes each piece apart into its span along the wall and its pair of heights.

```python
        x, z = (s, fixed) if along_x else (fixed, s)
```

This one line makes the function work for both directions. If the wall runs along X, the span is the box's `x` pair and the thickness is its `z` pair. If not, they swap. The form `A if test else B` gives `A` when the test is true and `B` when it is not.

```python
        slab(f"{name}{i}", x, y, z, mat["wall"])
```

Build the piece. `f"{name}{i}"` is an **f-string**: a string with values dropped into the curly brackets. For a wall named `InnerV`, the pieces are called `InnerV0`, `InnerV1`, `InnerV2`, and so on. Every box in a glTF file needs its own name.

```python
    for s in spans(run[0], run[1], doors, clear):
        x, z = (s, fixed) if along_x else (fixed, s)
        solid(name, x, z)
```

The second notebook. This calls `spans` a **second** time, with the smaller half-width `clear` (1.125 in place of 1.25). So the collision rectangles reach 0.125 m further into each doorway than the wall boxes do. That extra eighth is where the casing post will stand. The player is stopped by the face of the post, not by the hidden wall behind it. There is no lintel here: you cannot bump your head in a flat world.

### Working a wall through by hand

Take the wall named `InnerV`. It is the upright bar of the cross: the wall between the left rooms (A and B) and the right rooms (D and C). It holds doorways 0 and 1.

| Argument | Value | Meaning |
| -------- | ----- | ------- |
| `name` | `"InnerV"` | Inner wall, vertical on the plan |
| `fixed` | `(6.0, 6.5)` | Its two faces are at x = 6 and x = 6.5 |
| `run` | `(-18.5, 6.0)` | It runs from z = -18.5 to z = 6 |
| `along_x` | `False` | It runs along Z |
| `doors` | `(0.0, -12.5)` | Doorways centered at z = 0 and z = -12.5 |

**Step 1.** `clear` = 1.25 - 0.125 = 1.125.

**Step 2.** The tall pieces. You already worked out `spans(-18.5, 6.0, (0.0, -12.5), 1.25)` in Part 3: three spans.

**Step 3.** The lintels. For the doorway at 0: from -1.25 to 1.25. For the doorway at -12.5: from -13.75 to -11.25. Both from y = 3 to y = 4.

**Step 4.** Because `along_x` is `False`, the span is the z pair and `fixed` is the x pair.

| Box | X | Y | Z | What it is |
| --- | - | - | - | ---------- |
| `InnerV0` | 6 to 6.5 | 0 to 4 | -18.5 to -13.75 | Tall piece beyond doorway 1 |
| `InnerV1` | 6 to 6.5 | 0 to 4 | -11.25 to -1.25 | Tall piece between the doorways |
| `InnerV2` | 6 to 6.5 | 0 to 4 | 1.25 to 6 | Tall piece on the near side of doorway 0 |
| `InnerV3` | 6 to 6.5 | 3 to 4 | -1.25 to 1.25 | Lintel over doorway 0 |
| `InnerV4` | 6 to 6.5 | 3 to 4 | -13.75 to -11.25 | Lintel over doorway 1 |

```
   InnerV seen from the right-hand rooms (D and C), looking toward -X

   y=4  +--------+--------+------------------------+--------+----------+
        |        |InnerV3 |                        |InnerV4 |          |
   y=3  |        +--------+                        +--------+          |
        |InnerV2 |        |        InnerV1         |        | InnerV0  |
        |        |doorway0|                        |doorway1|          |
   y=0  +--------+--------+------------------------+--------+----------+
       z=6     1.25    -1.25                   -11.25   -13.75      -18.5
```

**Step 5.** The collision records. `spans(-18.5, 6.0, (0.0, -12.5), 1.125)`:

| Record | min x | min z | max x | max z |
| ------ | ----- | ----- | ----- | ----- |
| `InnerV` | 6 | -18.5 | 6.5 | -13.625 |
| `InnerV` | 6 | -11.375 | 6.5 | -1.125 |
| `InnerV` | 6 | 1.125 | 6.5 | 6 |

Five boxes to look at, three rectangles to bump into. Now check against the real thing. This is what the two notebooks held after that one call to `wall`:

```
>>> for box in bl.BOXES: print(box)
...
('InnerV0', (6.0, 0.0, -18.5), (6.5, 4.0, -13.75))
('InnerV1', (6.0, 0.0, -11.25), (6.5, 4.0, -1.25))
('InnerV2', (6.0, 0.0, 1.25), (6.5, 4.0, 6.0))
('InnerV3', (6.0, 3.0, -1.25), (6.5, 4.0, 1.25))
('InnerV4', (6.0, 3.0, -13.75), (6.5, 4.0, -11.25))
>>> for s in bl.SOLIDS: print(s)
...
('InnerV', 6.0, -18.5, 6.5, -13.625)
('InnerV', 6.0, -11.375, 6.5, -1.125)
('InnerV', 6.0, 1.125, 6.5, 6.0)
```

Each box is printed as its name, its low corner (x, y, z) and its high corner. Every number matches the table.

### What are the collision records for?

Not for this week. The viewer has no collision, and you will walk straight through these walls. But the builder knows where the walls are **now**, at the moment it builds them, so now is the time to write that down. A small function at the end of the file prints the list in the form of C code:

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
| `for name, x0, z0, x1, z1 in SOLIDS:` | Takes each record apart into its five values. |
| `print(f"    {{ {x0}f, {z0}f, {x1}f, {z1}f }},  // {name}")` | Prints one row of a C table. In an f-string, `{{` and `}}` print a real curly bracket, and each single pair drops a value in. The `f` after each number is the C mark for a `float`. |

For `InnerV` it prints:

```
    { 6.0f, -18.5f, 6.5f, -13.625f },  // InnerV
    { 6.0f, -11.375f, 6.5f, -1.125f },  // InnerV
    { 6.0f, 1.125f, 6.5f, 6.0f },  // InnerV
```

That is C. In Week 19 those rows become the table that stops the player at a wall. The Python script that draws the level also writes the C that makes it solid, so the two can never disagree.

---

## Part 6: Seven Walls

### `build_walls`

```python
def build_walls(mat: dict[str, bpy.types.Material]) -> None:
    """Raise the four outer walls and the inner cross with its four doorways.

    The two X-running outer walls span the full width; every other wall butts
    against a wall face, so no two wall boxes overlap anywhere.

    Args:
        mat: The shared materials.

    Returns:
        None.
    """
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

### Breaking Down `build_walls`

```python
    lo, hi = -HALF, PITCH + HALF
```

Two names set in one line. `lo` is -6: the inside face of the left outer wall. `hi` is 12.5 + 6 = 18.5: the inside face of the right outer wall. These are the limits of the rooms along X.

```python
    far, near = -PITCH - HALF, HALF
```

The same along Z. `far` is -12.5 - 6 = -18.5. `near` is 6. "Near" is the side by the player's back at the start; "far" is two rooms ahead.

```python
    wall("OuterNear", (near, near + WALL_T), (lo - WALL_T, hi + WALL_T), True, mat)
    wall("OuterFar", (far - WALL_T, far), (lo - WALL_T, hi + WALL_T), True, mat)
```

The two outer walls that run along X. `OuterNear` is 0.5 m thick from z = 6 to z = 6.5. Its run is from `lo - WALL_T` to `hi + WALL_T`: from -6.5 to 19, the **full width** of the level, corners included. `OuterFar` is the same at z = -19 to -18.5. No `doors` argument, so each is one single box.

```python
    wall("OuterLeft", (lo - WALL_T, lo), (far, near), False, mat)
    wall("OuterRight", (hi, hi + WALL_T), (far, near), False, mat)
```

The two outer walls that run along Z. Look at their run: from `far` to `near`, -18.5 to 6. That is **shorter** than the full depth. These two walls stop at the inside faces of `OuterNear` and `OuterFar`. They do not go into the corners, because the first two walls already fill the corners.

```python
    wall("InnerV", (HALF, HALF + WALL_T), (far, near), False, mat, (0.0, -PITCH))
```

The wall you worked by hand. Its faces are at x = 6 and 6.5, it runs from one outer wall to the other, and it has doorways at z = 0 and z = -12.5.

```python
    wall("InnerHL", (-HALF - WALL_T, -HALF), (lo, HALF), True, mat, (0.0,))
    wall("InnerHR", (-HALF - WALL_T, -HALF), (HALF + WALL_T, hi), True, mat, (PITCH,))
```

The other arm of the cross is built in **two halves**, left (`InnerHL`) and right (`InnerHR`). Both are 0.5 m thick, from z = -6.5 to z = -6. The left half runs from x = -6 to x = 6 and stops at the face of `InnerV`. The right half starts at the other face of `InnerV`, x = 6.5, and runs to 18.5. Each has one doorway, at x = 0 and at x = 12.5.

`(0.0,)` with its odd comma is a tuple with **one** value. Without the comma, `(0.0)` would just be the number 0.0 in brackets.

| Wall | Runs along | Thickness | Run | Doorways at | Boxes |
| ---- | ---------- | --------- | --- | ----------- | ----- |
| `OuterNear` | X | z 6 to 6.5 | x -6.5 to 19 | none | 1 |
| `OuterFar` | X | z -19 to -18.5 | x -6.5 to 19 | none | 1 |
| `OuterLeft` | Z | x -6.5 to -6 | z -18.5 to 6 | none | 1 |
| `OuterRight` | Z | x 18.5 to 19 | z -18.5 to 6 | none | 1 |
| `InnerV` | Z | x 6 to 6.5 | z -18.5 to 6 | z = 0, z = -12.5 | 5 |
| `InnerHL` | X | z -6.5 to -6 | x -6 to 6 | x = 0 | 3 |
| `InnerHR` | X | z -6.5 to -6 | x 6.5 to 18.5 | x = 12.5 | 3 |

Seven walls, fifteen boxes.

### What is a butt joint?

Where two walls meet, there are two ways to build the corner:

```
   OVERLAP (do not)                         BUTT JOINT (do)

   +------------------+                     +------------------+
   |   wall 1     +---|--+                  |      wall 1      |
   +--------------|---+  |                  +--------------+---+
                  |      |                                 |   |
                  | wall |                                 | 2 |
                  |  2   |                                 |   |
```

On the left, the two boxes share a block of space in the corner. Their top faces lie in the same plane **and cover the same area**. The graphics card cannot decide which top to show, and the corner flickers. That flicker is called **z-fighting**, and next week you will write the proof that the level has none.

On the right, wall 2 stops at the face of wall 1. This is a **butt joint**: one piece ends flat against the side of another. The two boxes touch but share no space. That is why `OuterLeft` runs only from `far` to `near`, why `InnerV` stops at the outer walls, and why the horizontal inner wall is two halves that each stop at `InnerV`. The docstring says it: *every other wall butts against a wall face, so no two wall boxes overlap anywhere.*

> **Watch out:** two faces **side by side** in one plane are fine. `InnerV1` and the lintel `InnerV3` both have a face at x = 6, and they meet edge to edge. The eye sees one flat wall. The trouble comes only when two faces in one plane **overlap**, so that two surfaces claim the same patch.

The same idea holds in the walls themselves. A lintel is exactly as wide as the gap, so it touches the tall pieces on each side and overlaps neither.

Figure 3 in Part 1 shows the floor and the seven walls together.

---

## Part 7: The Casing

### Why does a doorway need a frame?

Look at a bare doorway:

![A plain rectangular opening in a pale wall, with another room and another opening visible through it.](img/WEEK014-FIG04.png)

**Figure 4.** Doorway 0 with no casing, seen from room A. The opening is a clean rectangular hole, and through it you can see into room D and part of another opening beyond. It is correct, and it is dull. It also shows something a real builder would hide: the raw cut edge of the wall, right round the hole.

A **casing** is the frame fixed round a doorway. It has four parts:

| Part | Where | Name in the code |
| ---- | ----- | ---------------- |
| Two **posts** | Upright, one each side | `PostL`, `PostR` |
| A **header** | Across the top, between the posts | `Head` |
| A **sill** | A low strip on the floor, between the posts | `Sill` |

![The same opening with a dark frame round it that stands out from the wall.](img/WEEK014-FIG05.png)

**Figure 5.** The same doorway with its casing. The dark frame covers the edge of the hole, stands out from the wall face, and has a low sill across the floor. The opening you can see through is a little smaller than in Figure 4.

### `casing`

```python
def casing(i: int, cx: float, cz: float, along_x: bool, material: bpy.types.Material) -> None:
    """Case one doorway: two posts, a header and a threshold.

    The posts and header wrap CASE_LAP into the rough opening, so the wall's
    cut edges are buried inside them instead of sharing a plane with them. The
    header fits between the posts and the threshold between them too, so the
    casing parts only ever meet face to face.

    Args:
        i: The doorway index, for unique names.
        cx: The doorway's center X.
        cz: The doorway's center Z.
        along_x: True if the doorway's wall runs along X.
        material: The casing material.

    Returns:
        None.
    """
    inner = DOOR_W / 2.0 - CASE_LAP
    outer = inner + CASE_W
    deep = WALL_T / 2.0 + CASE_PROUD
    top = DOOR_H - CASE_LAP + CASE_W
    parts = (
        ("PostL", (-outer, -inner), (0.0, top)),
        ("PostR", (inner, outer), (0.0, top)),
        ("Head", (-inner, inner), (DOOR_H - CASE_LAP, top)),
        ("Sill", (-inner, inner), (0.0, 0.0625)),
    )
    for name, u, y in parts:
        x = (cx + u[0], cx + u[1]) if along_x else (cx - deep, cx + deep)
        z = (cz - deep, cz + deep) if along_x else (cz + u[0], cz + u[1])
        slab(f"Case{i}{name}", x, y, z, material)
```

### Breaking Down `casing`

```python
def casing(i: int, cx: float, cz: float, along_x: bool, material: bpy.types.Material) -> None:
```

Five parameters: the doorway's number `i` (for names), its center `cx`, `cz`, which way its wall runs, and one material. Note that it takes a single material, not the dictionary. The whole frame is one stuff.

```python
    inner = DOOR_W / 2.0 - CASE_LAP
    outer = inner + CASE_W
```

Two distances measured **along the wall** from the doorway's center. `inner` is 1.25 - 0.125 = 1.125: the inside face of a post. `outer` is 1.125 + 0.375 = 1.5: the outside face of a post.

```python
    deep = WALL_T / 2.0 + CASE_PROUD
```

A distance measured **across** the wall from its middle. Half the wall is 0.25; add 0.125 and you have 0.375. The wall's faces are 0.25 from the middle, so the casing's faces are 0.125 further out on both sides.

```python
    top = DOOR_H - CASE_LAP + CASE_W
```

The top of the frame: 3 - 0.125 + 0.375 = 3.25. The header's underside is at 3 - 0.125 = 2.875.

| Name | Sum | Value | Meaning |
| ---- | --- | ----- | ------- |
| `inner` | 2.5 / 2 - 0.125 | 1.125 | Doorway center to the inside face of a post |
| `outer` | 1.125 + 0.375 | 1.5 | Doorway center to the outside face of a post |
| `deep` | 0.5 / 2 + 0.125 | 0.375 | Wall middle to the front of the casing |
| `top` | 3 - 0.125 + 0.375 | 3.25 | Top of the header and of the posts |

```python
    parts = (
        ("PostL", (-outer, -inner), (0.0, top)),
        ("PostR", (inner, outer), (0.0, top)),
        ("Head", (-inner, inner), (DOOR_H - CASE_LAP, top)),
        ("Sill", (-inner, inner), (0.0, 0.0625)),
    )
```

A table of the four parts. Each row is a name, a pair **along the wall** measured from the doorway's center, and a pair of heights.

- `PostL` runs from -1.5 to -1.125 along the wall, and from the floor to 3.25.
- `PostR` is its mirror: 1.125 to 1.5. One minus sign makes the pair symmetric.
- `Head` fills the space **between** the posts, -1.125 to 1.125, from 2.875 up to 3.25.
- `Sill` fills the same space on the floor, and is 0.0625 m (1/16 m) high.

```python
    for name, u, y in parts:
```

Loop over the four rows. `u` is the pair along the wall, `y` the pair of heights.

```python
        x = (cx + u[0], cx + u[1]) if along_x else (cx - deep, cx + deep)
        z = (cz - deep, cz + deep) if along_x else (cz + u[0], cz + u[1])
```

Turn "along the wall" and "across the wall" into real x and z. If the wall runs along X, the along-wall pair `u` is added to `cx`, and the part is `deep` either side of `cz`. If the wall runs along Z, it is the other way round. This is the same trick as in `wall`, written out for two lines.

```python
        slab(f"Case{i}{name}", x, y, z, material)
```

Build the part. For doorway 0 the names are `Case0PostL`, `Case0PostR`, `Case0Head` and `Case0Sill`.

Here is what the real function built for doorway 0, whose center is (6.25, 0) and whose wall runs along Z:

```
>>> bl.casing(0, 6.25, 0.0, False, grey)
>>> for box in bl.BOXES: print(box)
...
('Case0PostL', (5.875, 0.0, -1.5), (6.625, 3.25, -1.125))
('Case0PostR', (5.875, 0.0, 1.125), (6.625, 3.25, 1.5))
('Case0Head', (5.875, 2.875, -1.125), (6.625, 3.25, 1.125))
('Case0Sill', (5.875, 0.0, -1.125), (6.625, 0.0625, 1.125))
```

Every part runs from x = 5.875 to x = 6.625. That is 6.25 - 0.375 to 6.25 + 0.375. The wall itself runs from x = 6 to 6.5.

### Why lap, and why proud?

Here is the right-hand side of a doorway, cut through and seen from above. The numbers are distances from the doorway's center, along the wall.

```
   top view of one post (cut through at waist height)

                1.125    1.25      1.5
                  |       |         |
                  +-----------------+   - 0.375   front of the casing (proud)
                  |                 |
                  |       +---------+-----------  - 0.25   wall face
     doorway      |  post |      wall
     (open)       |       |  (cut edge at 1.25,
                  |       |   buried in the post)
                  |       +---------+-----------  - -0.25  wall face
                  |                 |
                  +-----------------+   - -0.375  back of the casing (proud)

                  <- lap ->
                   0.125
```

Now ask, for each face of the post, "does any face of the wall lie in the same plane and overlap it?"

| Face of the post | Where it is | Nearest wall face | Same plane? |
| ---------------- | ----------- | ----------------- | ----------- |
| Inside face (toward the doorway) | 1.125 along the wall | The wall's cut edge, at 1.25 | No. The cut edge is 0.125 **inside** the post. |
| Front and back | ±0.375 across the wall | The wall's faces, at ±0.25 | No. The post stands 0.125 proud. |
| Outside face (away from the doorway) | 1.5 along the wall | None. The wall is solid there. | No. It is buried in the wall. |
| Top | y = 3.25 | The ceiling's underside, at 4 | No. |

That is what the two small numbers buy:

- **`CASE_LAP`** pulls the post's inside face 0.125 m into the opening, so the wall's raw cut edge ends up **inside** the post, where nobody can see it. Without the lap, the post's inside face and the wall's cut edge would both be at 1.25: two faces in one plane, fighting.
- **`CASE_PROUD`** pushes the post's front 0.125 m out past the wall face. Without it, the front of the post and the face of the wall would both be at 0.25 from the middle: the same plane again.

The header plays the same game with the lintel. The lintel's underside is at y = 3. The header runs from 2.875 to 3.25, so the lintel's underside is buried inside the header.

And the casing parts among themselves? The header fits **between** the posts, from -1.125 to 1.125. Its ends press flat against the posts' inside faces: a butt joint. The sill does the same on the floor. The docstring says: *the casing parts only ever meet face to face.*

> **Look deeper:** two boxes may pass **through** one another, as the post passes through the wall. The part that overlaps is inside solid stuff and is never drawn to your eye. What two boxes must never do is show you the same plane at the same spot. Remember this rule. In Week 15 it becomes a function, `check_coplanar`, that tests every pair of boxes in the level.

### `side_doors`

One more function looks at the plan. It builds nothing. It answers a question you will need from next week on, when mouldings run along the walls of each room and must stop at each doorway: *which doorways are on this side of this room?*

```python
def side_doors(cx: float, cz: float, side: str) -> tuple[float, ...]:
    """Find the doorways on one side of a room, as centers along that side.

    Args:
        cx: The room's center X.
        cz: The room's center Z.
        side: ``N`` (+Z), ``S`` (-Z), ``E`` (+X) or ``W`` (-X).

    Returns:
        The center of each doorway along the side's length.
    """
    step = HALF + WALL_T / 2.0
    want = {"N": (cx, cz + step, True), "S": (cx, cz - step, True),
            "E": (cx + step, cz, False), "W": (cx - step, cz, False)}[side]
    hit = [d for d in DOORWAYS if d == want]
    return tuple((d[0] if d[2] else d[1]) for d in hit)
```

### Breaking Down `side_doors`

```python
def side_doors(cx: float, cz: float, side: str) -> tuple[float, ...]:
```

It takes a room's center and one letter: `"N"`, `"S"`, `"E"` or `"W"`. These are only labels for the four sides. The docstring fixes what they mean: N is the +Z side, S is the -Z side, E is +X and W is -X.

```python
    step = HALF + WALL_T / 2.0
```

From a room's center to the **middle** of one of its walls: 6 + 0.25 = 6.25. A doorway's center is in the middle of its wall's thickness, so this is how far away a doorway would be.

```python
    want = {"N": (cx, cz + step, True), "S": (cx, cz - step, True),
            "E": (cx + step, cz, False), "W": (cx - step, cz, False)}[side]
```

A dictionary written out on the spot, and looked up at once with `[side]`. For each letter it holds the doorway that **would** be on that side, in the same form as a row of `DOORWAYS`: x, z, and whether the wall runs along X. A doorway on the N or S side is in a wall that runs along X, so its last value is `True`. `want` is the one row for the side you asked about.

```python
    hit = [d for d in DOORWAYS if d == want]
```

A list comprehension with a test: keep each row `d` of `DOORWAYS` that is **equal** to `want`. Two tuples are equal when every value matches. So `hit` holds one doorway or none.

This line compares decimal numbers with `==`. That is usually a mistake, because of the 0.30000000000000004 problem you saw in Part 2. Here it is safe, and it is safe **because** every size is a binary fraction: 0 + 6.25 made here is exactly the 12.5 / 2 made in `DOORWAYS`.

```python
    return tuple((d[0] if d[2] else d[1]) for d in hit)
```

Hand back the center of each doorway found, measured **along the side**. If the doorway's wall runs along X (`d[2]` is true), that is its x, `d[0]`. If not, it is its z, `d[1]`. That is exactly the form that `spans` takes for its `gaps`.

Here is every room and every side, from the real function:

```
room A {'N': (), 'S': (0.0,), 'E': (0.0,), 'W': ()}
room B {'N': (0.0,), 'S': (), 'E': (-12.5,), 'W': ()}
room C {'N': (12.5,), 'S': (), 'E': (), 'W': (-12.5,)}
room D {'N': (), 'S': (12.5,), 'E': (), 'W': (0.0,)}
```

Check room A against the plan. Its S side (-Z, toward room B) has doorway 2, centered at x = 0. Its E side (+X, toward room D) has doorway 0, centered at z = 0. Its N and W sides are outer walls with no doorway: an empty tuple, `()`.

> **Stop and predict:** room C is at (12.5, -12.5). Its W side has a doorway. Why is the answer -12.5 and not 6.25?

Because the answer is the doorway's place **along** the side. The W side of room C runs along Z, and doorway 1 is at z = -12.5 on it.

---

## Part 8: One Room by Hand in the Blender Window

A script is quick to change and gives the same result every time. But you should also be able to do this with the mouse, so that you know what each line stands for. Here you build the room of Figure 2: a floor, four walls, and one doorway cut in the right-hand wall. It is room A on its own, centered on the origin.

> **Watch out:** Blender's own window treats **Z** as up. This project treats **Y** as up. So when you type these numbers, the room will look as if it has been tipped onto its side on Blender's grid. That is correct. The export step at the end keeps the axes as you typed them, and the viewer stands the room up.

### The seven boxes

A wall with a doorway is three boxes, so the room needs seven boxes in all. Blender's side panel asks for a **Location** (the center) and **Dimensions** (the size), so the edges have to be turned into centers and sizes. That is the arithmetic `slab` does for you.

| Object | From the edges | Location X, Y, Z | Dimensions X, Y, Z |
| ------ | -------------- | ---------------- | ------------------ |
| `Floor` | x -6.5 to 6.5, y -0.25 to 0, z -6.5 to 6.5 | 0, -0.125, 0 | 13, 0.25, 13 |
| `Near` | x -6.5 to 6.5, y 0 to 4, z 6 to 6.5 | 0, 2, 6.25 | 13, 4, 0.5 |
| `Far` | x -6.5 to 6.5, y 0 to 4, z -6.5 to -6 | 0, 2, -6.25 | 13, 4, 0.5 |
| `Left` | x -6.5 to -6, y 0 to 4, z -6 to 6 | -6.25, 2, 0 | 0.5, 4, 12 |
| `Right0` | x 6 to 6.5, y 0 to 4, z -6 to -1.25 | 6.25, 2, -3.625 | 0.5, 4, 4.75 |
| `Right1` | x 6 to 6.5, y 0 to 4, z 1.25 to 6 | 6.25, 2, 3.625 | 0.5, 4, 4.75 |
| `Right2` | x 6 to 6.5, y 3 to 4, z -1.25 to 1.25 | 6.25, 3.5, 0 | 0.5, 1, 2.5 |

Check one row yourself before you type it. `Right0`: the center on Z is (-6 + -1.25) / 2 = -3.625, and the size is -1.25 - (-6) = 4.75.

### Step 1: an empty scene

1. Open Blender. Choose **File > New > General**.
2. Move the mouse over the 3D view. Press **A** to select everything, then **X** and choose **Delete**. The starting cube, camera and light are gone.

### Step 2: the floor

1. Press **Shift+A** and choose **Mesh > Cube**. A 2 m cube appears at the center.
2. Press **N** to open the side panel. Click the **Item** tab.
3. Under **Location**, type **X** `0`, **Y** `-0.125`, **Z** `0`. Press **Tab** to move from box to box.
4. Under **Dimensions**, type **X** `13`, **Y** `0.25`, **Z** `13`.
5. Press **Ctrl+A** and choose **Scale**. This is called **applying the scale**: it bakes the new size into the mesh, so the object's own scale reads 1 again.
6. Press **F2**, type `Floor`, and press **Return** to name the object.

Scroll the mouse wheel to zoom out until you can see the whole slab.

### Step 3: the two long walls

1. Press **Shift+A** and choose **Mesh > Cube**.
2. In the **Item** tab set **Location** to `0`, `2`, `6.25` and **Dimensions** to `13`, `4`, `0.5`.
3. Press **Ctrl+A** and choose **Scale**. Press **F2** and name it `Near`.
4. With `Near` still selected, press **Shift+D** to make a copy, then press **Esc** at once so the copy stays where it is. Now change only the copy's **Location Z** from `6.25` to `-6.25`. Name it `Far`.

You typed one number and got the mirrored wall. That is symmetry saving you work, and it is exactly what a minus sign does in the script.

### Step 4: the left wall

1. Add another cube. Set **Location** to `-6.25`, `2`, `0` and **Dimensions** to `0.5`, `4`, `12`.
2. Apply the scale. Name it `Left`.

Notice the 12. This wall is one meter shorter than the first two, because it fits **between** them. That is the butt joint of Part 6.

### Step 5: the right wall, with its doorway

1. Add a cube. Set **Location** to `6.25`, `2`, `-3.625` and **Dimensions** to `0.5`, `4`, `4.75`. Apply the scale. Name it `Right0`.
2. Press **Shift+D**, then **Esc**. Change the copy's **Location Z** to `3.625`. Name it `Right1`. There is now a gap 2.5 m wide between the two pieces.
3. Add a cube. Set **Location** to `6.25`, `3.5`, `0` and **Dimensions** to `0.5`, `1`, `2.5`. Apply the scale. Name it `Right2`. This is the lintel.

Orbit the view (hold the middle mouse button and drag, or drag with two fingers on a trackpad). You should have Figure 2, lying on its side.

### Step 6: export

1. Choose **File > Export > glTF 2.0 (.glb/.gltf)**.
2. On the right of the file window, set **Format** to **glTF Binary (.glb)**.
3. Open **Transform** and **untick +Y Up**. This is the step that keeps your Y as the game's up.
4. Name the file `room_mine.glb`, choose the `WEEK014/out` folder, and click **Export glTF 2.0**.

Then look at it with the viewer you build in Part 9: `./viewer out/room_mine.glb`.

| By hand | In the script |
| ------- | ------------- |
| Work out a center and a size from the edges | `bl.slab(name, x, y, z, material)` |
| Shift+A, Mesh, Cube, type Location and Dimensions, apply Scale | `bl.add_box(...)`, called by `slab` |
| Three cubes for a wall with a doorway | `bl.wall(..., doors=(0.0,))` |
| Shift+D and change one sign | The same call with a mirrored pair |
| File, Export, glTF 2.0, untick +Y Up | `export_glb(path)` |

> **Look deeper:** by hand you typed seven centers and seven sizes, and nothing checked them. Type `3.265` for `3.625` and you get a crack beside the doorway that you may not notice for a week. The script types no centers at all. It is given edges, and each edge is used by both of the boxes that meet there, so they cannot disagree.

---

## Part 9: The Code of This Week

This week has two programs. The Python script `build_shell.py` builds the shell and renders the figures. The C program `viewer` lets you walk through what the script built.

### `build_shell.py`

```python
#!/usr/bin/env python3
r"""Build the bare shell of the level for Week 14 and render its stages.

The shell is the level with nothing in it: one floor slab, one ceiling slab,
seven walls cut by four doorways, and a casing round each doorway. This script
builds it by calling the real functions of ``engine/build_level.py``, so the
shell it makes is the one the finished game stands on. The only thing it
swaps is the look: every surface gets a plain grey material, because textures
belong to a later week.

Run it headless, with no Blender window, from the ``WEEK014`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_shell.py

It writes ``out/shell.glb`` for the viewer, renders ``WEEK014-FIG01.png``
through ``WEEK014-FIG05.png`` into ``img/``, and prints the numbers the
chapter works out by hand. It never writes into ``engine/``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import bpy

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402

#: Where the shell model is written.
OUT: Path = HERE / "out"
#: Where the stage figures are written.
IMG: Path = HERE / "img"
#: How bright each plain material is, from 0 (black) to 1 (white).
GREYS: dict[str, float] = {"floor": 0.25, "ceiling": 0.4, "wall": 0.6, "trim": 0.1}
#: The middle of the whole level on the floor, as x, y, z.
MIDDLE: tuple[float, float, float] = (bl.PITCH / 2.0, 0.0, -bl.PITCH / 2.0)
#: The middle of the doorway between rooms A and D, at half its height.
DOORWAY: tuple[float, float, float] = (bl.PITCH / 2.0, 1.5, 0.0)


def plain(name: str, grey: float) -> bpy.types.Material:
    """Make one plain grey material with no texture.

    Args:
        name: The material's name, as it appears in the glTF.
        grey: The brightness from 0 (black) to 1 (white).

    Returns:
        The new material.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (grey, grey, grey, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat


def plain_materials() -> dict[str, bpy.types.Material]:
    """Make the plain materials the shell functions ask for by name.

    Returns:
        A mapping from ``floor``, ``ceiling``, ``wall`` and ``trim`` to a grey.
    """
    return {key: plain(key, grey) for key, grey in GREYS.items()}


def lift_ceiling() -> None:
    """Take the ceiling slab off, so a figure can look down into the rooms.

    Returns:
        None.
    """
    bpy.data.objects.remove(bpy.data.objects["Ceiling"], do_unlink=True)


def studio(
    eye: tuple[float, float, float],
    target: tuple[float, float, float],
    lens: float,
    power: float,
) -> None:
    """Light the scene and aim the figure camera.

    Args:
        eye: Where the camera stands, as x, y, z in meters.
        target: The point the camera looks at, as x, y, z in meters.
        lens: The focal length in millimeters; shorter sees more of the scene.
        power: A factor on the studio lights, so pale grey is not washed out.

    Returns:
        None.
    """
    br.studio(target, -0.5, 14.0)
    br.add_camera(eye, target)
    bpy.context.scene.camera.data.lens = lens
    for light in bpy.data.lights:
        light.energy *= power


def shot(number: int) -> None:
    """Render one numbered figure of the week.

    Args:
        number: The figure number, from 1 up.

    Returns:
        None.
    """
    br.render(str(IMG / f"WEEK014-FIG{number:02d}.png"))


def stage_floor() -> None:
    """Figure 1: the one floor slab, with the ceiling lifted off.

    Returns:
        None.
    """
    bl.clear_scene()
    bl.build_shell(plain_materials())
    lift_ceiling()
    studio((12.0, 34.0, 14.0), MIDDLE, 28.0, 0.4)
    shot(1)


def one_room(mat: dict[str, bpy.types.Material]) -> None:
    """Build room A alone: a floor, four walls and one doorway.

    This is the warm-up the chapter also builds by hand in the Blender window.

    Args:
        mat: The plain materials.

    Returns:
        None.
    """
    h, t = bl.HALF, bl.WALL_T
    bl.slab("Floor", (-h - t, h + t), (-0.25, 0.0), (-h - t, h + t), mat["floor"])
    bl.wall("Near", (h, h + t), (-h - t, h + t), True, mat)
    bl.wall("Far", (-h - t, -h), (-h - t, h + t), True, mat)
    bl.wall("Left", (-h - t, -h), (-h, h), False, mat)
    bl.wall("Right", (h, h + t), (-h, h), False, mat, (0.0,))


def stage_room() -> None:
    """Figure 2: one room on its own, seen from above.

    Returns:
        None.
    """
    bl.clear_scene()
    one_room(plain_materials())
    studio((-9.0, 18.0, 15.0), (0.0, 1.0, 0.0), 35.0, 0.4)
    shot(2)


def stage_walls() -> None:
    """Figure 3: the floor and all seven walls, with the ceiling lifted off.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    lift_ceiling()
    studio((12.0, 34.0, 14.0), MIDDLE, 28.0, 0.4)
    shot(3)


def stage_doorway() -> None:
    """Figures 4 and 5: one doorway close up, bare and then cased.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    lift_ceiling()
    studio((0.5, 2.25, 4.5), DOORWAY, 40.0, 0.6)
    shot(4)
    bl.casing(0, bl.DOORWAYS[0][0], bl.DOORWAYS[0][1], bl.DOORWAYS[0][2], mat["trim"])
    shot(5)


def build_all() -> None:
    """Build the whole shell: floor, ceiling, walls and the four casings.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])


def report() -> None:
    """Print the numbers the chapter works out by hand, to check them.

    Returns:
        None.
    """
    far, near = -bl.PITCH - bl.HALF, bl.HALF
    print("spans InnerV:", bl.spans(far, near, (0.0, -bl.PITCH), bl.DOOR_W / 2.0))
    for name, (cx, cz) in zip("ABCD", bl.ROOMS):
        print("room", name, {side: bl.side_doors(cx, cz, side) for side in "NSEW"})
    print("boxes:", len(bl.BOXES), "solids:", len(bl.SOLIDS))
    bl.print_solids()


def export_glb(path: Path) -> None:
    """Write the whole scene to one glTF binary file, keeping Y as up.

    The engine's own ``export`` always writes ``engine/assets/level.glb``. This
    is the same call with a path of our choosing, so the game's file is safe.

    Args:
        path: The ``.glb`` file to write.

    Returns:
        None.
    """
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=False)
    print(f"wrote {path}")


def main() -> None:
    """Render the stage figures, then build and export the whole shell.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    stage_floor()
    stage_room()
    stage_walls()
    stage_doorway()
    build_all()
    report()
    export_glb(OUT / "shell.glb")


if __name__ == "__main__":
    main()
```

### Breaking Down `build_shell.py`

```python
#!/usr/bin/env python3
```

The **shebang**. It tells a Unix shell which program runs this file. Blender ignores it, but it marks the file as Python for people and for editors.

```python
r"""Build the bare shell of the level for Week 14 and render its stages.
...
"""
```

The module docstring: what the file is for and how to run it. The `r` in front makes it a **raw string**, so that the backslash at the end of the long command line is kept as it is.

```python
from __future__ import annotations
```

This lets the type hints in the file be written in the modern, short form on any recent Python. It must be the first real line of code.

```python
import sys
from pathlib import Path

import bpy
```

`sys` gives access to Python's own settings; you need one of them in a moment. `Path` is a tidy way to build file paths. `bpy` is Blender itself. It only exists when the script is run **by** Blender, which is why you cannot run this file with plain `python3`.

```python
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
```

`__file__` is the path of this script. `.resolve().parent` turns that into the full path of the folder it lives in: `WEEK014`. `HERE.parent / "engine"` is the folder next door. `sys.path` is the list of folders where Python looks for modules to import, and `insert(0, ...)` puts the engine folder at the front of that list.

```python
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402
```

Now the two files in `engine/` can be imported as modules. `as bl` gives `build_level` the short name `bl`, so `bl.wall` means "the function `wall` in `build_level.py`". This is the most important line of the script. You are not copying the engine's functions. You are **calling** them. The `# noqa` comment tells a style checker not to complain that these imports come after other code; they have to.

```python
OUT: Path = HERE / "out"
IMG: Path = HERE / "img"
```

Where the model and the figures go: both inside this week's folder. Nothing is written into `engine/`.

```python
GREYS: dict[str, float] = {"floor": 0.25, "ceiling": 0.4, "wall": 0.6, "trim": 0.1}
```

A dictionary of four greys, from 0 (black) to 1 (white). The names are not free choices. `build_shell` asks for `mat["floor"]` and `mat["ceiling"]`, and `wall` asks for `mat["wall"]`, so the dictionary must have exactly those names. `trim` is what the engine calls the casing's material. The four greys differ on purpose: the viewer has no lights, so if everything were one grey you could not tell a wall from the floor.

```python
MIDDLE: tuple[float, float, float] = (bl.PITCH / 2.0, 0.0, -bl.PITCH / 2.0)
DOORWAY: tuple[float, float, float] = (bl.PITCH / 2.0, 1.5, 0.0)
```

Two points for the figure camera to look at. `MIDDLE` is the center of the whole level on the floor, (6.25, 0, -6.25): the place where the two inner walls cross. `DOORWAY` is the middle of doorway 0, at half its height. Both are made from `bl.PITCH`, the engine's own constant.

```python
def plain(name: str, grey: float) -> bpy.types.Material:
    ...
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
```

`plain` makes one material. `bpy.data.materials.new(name)` creates it. `use_nodes = True` gives it Blender's standard surface, the **Principled BSDF**, to set values on.

```python
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (grey, grey, grey, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat
```

Take hold of that surface. Set its colour to red = green = blue = `grey`, which is a grey; the fourth value, 1.0, means fully solid, not see-through. Set it rough, so it is matt and not shiny in the figures. Hand the material back.

```python
def plain_materials() -> dict[str, bpy.types.Material]:
    ...
    return {key: plain(key, grey) for key, grey in GREYS.items()}
```

A **dictionary comprehension**: the same idea as a list comprehension, but it builds a dictionary. `GREYS.items()` gives each name with its grey. For each one it makes the entry `name: material`. The result is the `mat` dictionary that the engine's functions expect.

> **Look deeper:** the engine has its own `build_materials()`, which makes eight textured materials from picture files. This script does not call it. Textures are Week 16. Because `build_shell`, `wall` and `casing` take their materials as **parameters**, you can hand them any materials you like. That one design choice is what lets you build the real shell two weeks before the real materials exist.

```python
def lift_ceiling() -> None:
    ...
    bpy.data.objects.remove(bpy.data.objects["Ceiling"], do_unlink=True)
```

`bpy.data.objects["Ceiling"]` looks up the object named `Ceiling`, and `remove` deletes it. `build_shell` always makes both slabs, so for a picture that looks down into the rooms the script builds the lid and then takes it off. `do_unlink=True` also takes it out of the scene it was in.

```python
def studio(
    eye: tuple[float, float, float],
    target: tuple[float, float, float],
    lens: float,
    power: float,
) -> None:
```

`studio` sets up the lights and the camera for a figure. It takes where the camera stands, what it looks at, how wide its lens is, and a factor for the lights.

```python
    br.studio(target, -0.5, 14.0)
    br.add_camera(eye, target)
```

`br.studio` is the ready-made studio in `engine/book_render.py`: a soft grey background, a big ground plane (here at y = -0.5, just under the floor slab) and three area lights. `br.add_camera` then places a camera of our own at `eye`, aimed at `target`, with Y kept as up.

```python
    bpy.context.scene.camera.data.lens = lens
    for light in bpy.data.lights:
        light.energy *= power
```

Set the camera's focal length in millimeters; a smaller number sees a wider view. Then multiply every light's power by `power`. The studio was made for small objects, and at full power a pale grey level comes out nearly white. `*=` means "multiply by, and keep the answer".

```python
def shot(number: int) -> None:
    ...
    br.render(str(IMG / f"WEEK014-FIG{number:02d}.png"))
```

Render the scene to a picture. In the f-string, `{number:02d}` prints the number with two digits, so 1 becomes `01`.

```python
def stage_floor() -> None:
    ...
    bl.clear_scene()
    bl.build_shell(plain_materials())
    lift_ceiling()
    studio((12.0, 34.0, 14.0), MIDDLE, 28.0, 0.4)
    shot(1)
```

Figure 1. Empty the world; lay the real floor and ceiling in plain grey; take the ceiling off; put the camera 34 m up, a little to the side, looking at the middle of the level; render. Every `stage_` function has this same shape: clear, build, light, shoot.

```python
def one_room(mat: dict[str, bpy.types.Material]) -> None:
    ...
    h, t = bl.HALF, bl.WALL_T
```

`one_room` builds the room of Part 8, with the engine's helpers and no typed centers. `h` and `t` are short names for 6 and 0.5, to keep the next lines readable.

```python
    bl.slab("Floor", (-h - t, h + t), (-0.25, 0.0), (-h - t, h + t), mat["floor"])
```

A floor from -6.5 to 6.5 on both X and Z: the room and its four walls.

```python
    bl.wall("Near", (h, h + t), (-h - t, h + t), True, mat)
    bl.wall("Far", (-h - t, -h), (-h - t, h + t), True, mat)
```

The two long walls, running along X for the full 13 m. `Near` is at z = 6 to 6.5, `Far` at z = -6.5 to -6. One is the mirror of the other.

```python
    bl.wall("Left", (-h - t, -h), (-h, h), False, mat)
    bl.wall("Right", (h, h + t), (-h, h), False, mat, (0.0,))
```

The two walls that run along Z, only from -6 to 6, so that they butt against the first two. `Right` gets one more argument, `(0.0,)`: a doorway at z = 0. That one argument turns one box into three. Compare these five lines with the table of seven boxes in Part 8.

```python
def stage_room() -> None:
    ...
    bl.clear_scene()
    one_room(plain_materials())
    studio((-9.0, 18.0, 15.0), (0.0, 1.0, 0.0), 35.0, 0.4)
    shot(2)
```

Figure 2: the one room, seen from above and to one side.

```python
def stage_walls() -> None:
    ...
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    lift_ceiling()
    studio((12.0, 34.0, 14.0), MIDDLE, 28.0, 0.4)
    shot(3)
```

Figure 3. The materials are kept in `mat` this time, because two functions need them. `bl.build_shell` and `bl.build_walls` are the real engine functions of Parts 4 and 6. The camera is in the same place as for Figure 1, so you can compare the two.

```python
def stage_doorway() -> None:
    ...
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    lift_ceiling()
    studio((0.5, 2.25, 4.5), DOORWAY, 40.0, 0.6)
    shot(4)
```

Figure 4. The same build, but the camera now stands **inside** room A, at x = 0.5, z = 4.5 and a little above head height, looking at doorway 0. The ceiling is off only to let the studio lights in.

```python
    bl.casing(0, bl.DOORWAYS[0][0], bl.DOORWAYS[0][1], bl.DOORWAYS[0][2], mat["trim"])
    shot(5)
```

Figure 5. Add the casing of doorway 0 and render again without moving anything. `bl.DOORWAYS[0]` is the first row of the table, and `[0]`, `[1]`, `[2]` are its x, its z and its `along_x`. The only difference between Figure 4 and Figure 5 is this one call.

```python
def build_all() -> None:
    ...
    bl.clear_scene()
    mat = plain_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
```

`build_all` builds the shell that is exported. It starts like the stages, and this time the ceiling stays on.

```python
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
```

Case all four doorways. `enumerate` gives the doorway's number `i`, and `(cx, cz, along_x)` takes each row of the table apart. These are the same two lines as in the engine's own `build` function, with `bl.` put in front of the names that live in `build_level.py`.

```python
def report() -> None:
    ...
    far, near = -bl.PITCH - bl.HALF, bl.HALF
    print("spans InnerV:", bl.spans(far, near, (0.0, -bl.PITCH), bl.DOOR_W / 2.0))
```

`report` prints numbers for you to check against your own working. First, the spans of the wall `InnerV`, made from the same expressions that `build_walls` uses.

```python
    for name, (cx, cz) in zip("ABCD", bl.ROOMS):
        print("room", name, {side: bl.side_doors(cx, cz, side) for side in "NSEW"})
```

`zip` walks two rows side by side: the letters A, B, C, D and the four room centers. For each room it prints a small dictionary: for every side letter, the answer of `bl.side_doors`. A string such as `"NSEW"` can be looped over one letter at a time.

```python
    print("boxes:", len(bl.BOXES), "solids:", len(bl.SOLIDS))
    bl.print_solids()
```

How many entries are in each of the two notebooks, and then the collision records as C rows.

```python
def export_glb(path: Path) -> None:
    ...
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=False)
    print(f"wrote {path}")
```

The export call from last week, with the path as a parameter. The engine's own `export` function always writes to `engine/assets/level.glb`, the finished game's level. You must not replace that file with a bare grey shell, so this script has its own export with its own path. `export_yup=False` keeps Y as up.

```python
def main() -> None:
    ...
    OUT.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
```

Make the two output folders if they are not there yet. `exist_ok=True` means "do not complain if it already exists".

```python
    stage_floor()
    stage_room()
    stage_walls()
    stage_doorway()
    build_all()
    report()
    export_glb(OUT / "shell.glb")
```

The whole job, in order: four stages that render five figures, then the full shell, the report, and the export. The order matters at the end. Each stage clears the scene, so `build_all` must come **after** the stages, and `report` and `export_glb` after `build_all`, or the wrong scene would be counted and saved.

```python
if __name__ == "__main__":
    main()
```

Run `main` only when this file is the script being run, not when another file imports it.

### The viewer

The C program is the `viewer` of last week, with two small changes: it opens `out/shell.glb` when you name no file, and it prints where you are on the screen. It is shown and explained here in full, so that this week stands on its own.

It has five files. Two of them, `player.h` and `player.c`, are **unchanged** copies of the finished game's player module in `engine/`. They are the same files as last week, so they are not listed again. What you need from them is this:

| From `player.h` | What it is |
| --------------- | ---------- |
| `Player` | A struct: `position` (a `Vector3`), `yaw` and `pitch` (the way the player faces, in radians). |
| `PLAYER_EYE` | 1.7: the eye height in meters. |
| `player_init(&player)` | Puts the player at (0, 1.7, 0), facing negative Z. That is the middle of room A. |
| `player_turn(&player, dt)` | Aims with the mouse or the arrow keys. |
| `player_walk(&player, dt)` | Moves with W, A, S and D at 4 m each second. |
| `player_camera(&player)` | Builds the `Camera3D` that looks out of the player's eyes. |

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 14: a viewer that loads one model file
 *       and lets the player walk round it, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** The model file to show when none is named on the command line. */
#define GAME_MODEL "out/shell.glb"

/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model model;    // The model file being walked round.
} Game;

/**
 * @brief Pick the model file: the first command-line word, or the default.
 * @param argc How many words were on the command line.
 * @param argv The words of the command line; the first is the program.
 * @return The path of the model file to load.
 */
const char *game_model_path(int argc, char *argv[]);

/**
 * @brief Open the window, load the model file, and reset the player.
 * @param game The game to start.
 * @param path The glTF file to load, such as "out/shell.glb".
 * @return Nothing.
 */
void game_start(Game *game, const char *path);

/**
 * @brief Run frames until the window is closed.
 * @param game The game to run.
 * @return Nothing.
 */
void game_run(Game *game);

/**
 * @brief Unload the model and close the window.
 * @param game The game to stop.
 * @return Nothing.
 */
void game_stop(Game *game);

#endif /* GAME_H */
```

### Breaking Down `game.h`

```c
#ifndef GAME_H
#define GAME_H
```

The **header guard**. If this file is included twice into one C file, the second copy is skipped. Its partner is the `#endif` on the last line.

```c
#include <raylib.h>

#include "player.h"
```

The struct below holds a raylib `Model` and a `Player`, so the header needs both of those types.

```c
#define GAME_MODEL "out/shell.glb"
```

The file to open when you name none. It is a **relative path**: it has no leading slash, so it is looked up from the folder you run the program in. Run `./viewer` from the `WEEK014` folder and it finds `WEEK014/out/shell.glb`, the file the Python script wrote.

```c
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model model;    // The model file being walked round.
} Game;
```

Everything the program remembers: one player and one model. A `Model` is raylib's type for a loaded 3D file: its meshes and its materials.

```c
const char *game_model_path(int argc, char *argv[]);
```

The first **public function**: one that other files may call. It takes the two things `main` is given and hands back a path as a C string.

```c
void game_start(Game *game, const char *path);
void game_run(Game *game);
void game_stop(Game *game);
```

The three stages of the program's life: start, run, stop. Each takes a pointer to the one `Game`. These three names stay the same from now until the last week of the book, while what they do grows.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 14: a viewer that loads one model file
 *       and lets the player walk round it, run as one loop.
 * Created: 2026-12-30
 */

#include "game.h"

const char *game_model_path(int argc, char *argv[])
{
    if (argc > 1) return argv[1];
    return GAME_MODEL;
}

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 14: The Level Shell");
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
 * @brief Turn and walk the player; nothing stops them yet.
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
 * @brief Draw the whole 3D scene: the model, then its edges as black lines.
 * @param game The game to draw.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    DrawModel(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    DrawModelWires(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, BLACK);
    EndMode3D();
}

/**
 * @brief Draw the screen overlay: the controls hint and the player's place.
 * @param game The game whose player to report.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    Vector3 p = game->player.position;
    DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);
    DrawText(TextFormat("x %.2f   z %.2f", p.x, p.z), 20, 44, 18, GRAY);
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

void game_start(Game *game, const char *path)
{
    game_open_window();
    game->model = LoadModel(path);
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
    UnloadModel(game->model);
    CloseWindow();
}
```

### Breaking Down `game.c`

```c
#include "game.h"
```

The file's own header, first. It brings in raylib and the player too.

```c
const char *game_model_path(int argc, char *argv[])
{
    if (argc > 1) return argv[1];
    return GAME_MODEL;
}
```

When you start a program from the Terminal, the words you typed are handed to `main`. `argc` is how many words there were. `argv` is an array of those words as strings. `argv[0]` is always the program's own name, so the first word **you** added is `argv[1]`. If you typed `./viewer out/room_mine.glb`, `argc` is 2 and this returns `"out/room_mine.glb"`. If you typed only `./viewer`, `argc` is 1 and it returns the default. Without the `argc > 1` test, the program would read `argv[1]` when there is no such word, and crash.

```c
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 14: The Level Shell");
    SetTargetFPS(60);
    DisableCursor();
}
```

`static` keeps this helper private to `game.c`. `SetConfigFlags(FLAG_MSAA_4X_HINT)` asks for smooth edges, and has to come **before** the window is made. `InitWindow` opens a window 1600 pixels wide and 900 high with a title. `SetTargetFPS(60)` asks for 60 frames each second. `DisableCursor` hides the mouse pointer and keeps it in the window, so that moving the mouse turns your head.

```c
static void game_reset(Game *game)
{
    player_init(&game->player);
}
```

Put the player at the start: the middle of room A. `&game->player` is the address of the `player` field inside the game, because `player_init` wants a pointer.

```c
static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
}
```

Turn first, then walk, so that a step goes the way you are now facing. `dt` is the time since the last frame, in seconds. There is no third line here. Nothing checks where the player ends up, so the walls do not stop you. That third line arrives in Week 19.

```c
static void game_update(Game *game, float dt)
{
    game_move(game, dt);
}
```

Advance the game one frame. Today that is only moving. Later weeks add doors, drones and shots here, one line each.

```c
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    DrawModel(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    DrawModelWires(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, BLACK);
    EndMode3D();
}
```

`BeginMode3D(camera)` switches raylib to 3D drawing as seen from `camera`. `DrawModel` draws the model's faces. Its arguments are the model, where to put its origin (0, 0, 0: exactly where Blender had it), a scale of 1 (full size), and a tint; `WHITE` means "leave the colours alone". `DrawModelWires` draws the same model again as thin black lines along the edges of every triangle. `EndMode3D` ends 3D drawing.

Why the wires? The viewer has no lights and no shadows. Every wall is exactly the same flat grey from corner to corner, so the corner where two walls meet would vanish. The black lines show you where each box begins and ends.

```c
static void game_hud(Game *game)
{
    Vector3 p = game->player.position;
    DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);
    DrawText(TextFormat("x %.2f   z %.2f", p.x, p.z), 20, 44, 18, GRAY);
}
```

The **HUD** is the flat text drawn on top of the 3D view. `p` is a copy of the player's position, to keep the last line short. The first `DrawText` writes the controls at pixel (20, 20), 18 pixels tall, in grey. The second is new this week. `TextFormat` works like `printf`, but hands back a string and prints nothing: `%.2f` is a number with two digits after the point. So the second line of the HUD shows your x and z, which lets you check the floor plan with your own feet.

```c
static void game_draw(Game *game)
{
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(game, camera);
    game_hud(game);
    EndDrawing();
}
```

One whole picture. Build the camera from the player. `BeginDrawing` starts the frame. `ClearBackground` wipes the last frame to a near-black blue. Then the 3D world, then the HUD on top of it, and `EndDrawing` shows the result. The order matters: draw the HUD first and the world would be painted over it.

```c
static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}
```

One frame is one update and one draw. `GetFrameTime` is raylib's measure of how long the last frame took.

```c
void game_start(Game *game, const char *path)
{
    game_open_window();
    game->model = LoadModel(path);
    game_reset(game);
}
```

Open the window **first**: a model cannot be loaded before the window exists, because loading puts the meshes on the graphics card. `LoadModel(path)` reads the `.glb` file and returns a `Model`, which is kept in the game. Then set the player at the start.

```c
void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}
```

The **game loop**: run a frame, again and again, until the window is closed or Esc is pressed.

```c
void game_stop(Game *game)
{
    UnloadModel(game->model);
    CloseWindow();
}
```

Give back what was taken, in the reverse order: the model first, then the window.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 14 viewer: pick the model file, open the game,
 *       run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 14 viewer: walk round a model file.
 * @param argc How many words were on the command line.
 * @param argv The words of the command line; the first is the program.
 * @return Zero when the program ends well.
 */
int main(int argc, char *argv[])
{
    Game game;
    game_start(&game, game_model_path(argc, argv));
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

### Breaking Down `main.c`

```c
#include "game.h"
```

`main.c` needs only the game's header.

```c
int main(int argc, char *argv[])
```

This form of `main` receives the command line. Until last week you wrote `int main(void)`, which says "I do not care what was typed".

```c
    Game game;
```

The one variable that holds the whole program's state. It lives here in `main`, and every function is handed its address.

```c
    game_start(&game, game_model_path(argc, argv));
```

Two calls in one line. The inner one, `game_model_path(argc, argv)`, runs first and gives a path. That path is then the second argument of `game_start`.

```c
    game_run(&game);
    game_stop(&game);
    return 0;
```

Run until the window closes, clean up, and tell the system all went well.

> **Look deeper:** later weeks start `main` with a `ChangeDirectory` line that steps into the `engine` folder, because the finished game always loads the same files from there. The viewer does not do that. It opens whatever file **you** name, and a path you type should mean what it means in your Terminal.

---

## Part 10: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the model viewer.
#
# BRIEF:
# make        builds viewer, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := viewer

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the viewer, and the headers they share
SOURCES := main.c game.c player.c
HEADERS := game.h player.h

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
| The banner, every line starting with `#` | Comments: the file's name, what it is for, how to use it, who wrote it and when. `make` skips them. |
| `PROGRAM := viewer` | A variable holding the name of the program to build. `:=` sets it. |
| `CC := cc` | The compiler to use. On a Mac `cc` is Clang. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | The compiler's flags: the 2017 C standard, all the usual warnings, the extra warnings, and where to find `raylib.h`. |
| `RAYLIB := ../lib/libraylib.a` | The raylib library itself, already compiled, kept once in `../lib` for every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs for a window, input, sound and graphics. The `\` carries the line on to the next. |
| `SOURCES := main.c game.c player.c` | The three C files of the viewer. |
| `HEADERS := game.h player.h` | The two headers they share. |
| `all: $(PROGRAM)` | The first rule, so it is what plain `make` does: "to make `all`, make `viewer`". |
| `$(PROGRAM): $(SOURCES) $(HEADERS)` | "`viewer` depends on these files." If any of them is newer than `viewer`, the next line runs. Listing the headers means that changing `GAME_MODEL` in `game.h` causes a rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The command: compile and link everything into one program. `$@` is the name of the thing being made, `viewer`. This line must start with a **tab**. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. `-f` means "do not complain if it is not there". |
| `.PHONY: all clean` | Tells `make` that `all` and `clean` are names of jobs, not files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the model viewer.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, viewer.
# Give the word run to start the viewer after it is built.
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

# Every C file of the viewer
SOURCES="main.c game.c player.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o viewer
echo "Built: viewer"

# Run the viewer if asked to
if [ "${1:-}" = "run" ]; then
    ./viewer
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | The shebang: run this file with the Bash shell. |
| The banner | Comments, as in the `Makefile`. |
| `set -euo pipefail` | Stop at the first command that fails (`-e`), treat a misspelled variable as an error (`-u`), and notice a failure in the middle of a pipe (`-o pipefail`). |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` | Work out the folder this script is in. `$0` is the script's own path. |
| `cd "$HERE"` | Go there, so the script works from wherever you call it. |
| `SOURCES="main.c game.c player.c"` | The three C files. |
| `FRAMEWORKS="-framework Cocoa ..."` | The macOS frameworks, in one string. |
| `cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o viewer` | The same compile-and-link command as in the `Makefile`. |
| `echo "Built: viewer"` | Say so. Because of `set -e`, this line is only reached if the compile worked. |
| `if [ "${1:-}" = "run" ]; then` ... `fi` | If the first word after the script's name is `run`, start the viewer. `${1:-}` means "the first word, or nothing if there is none", which keeps `set -u` content. |

Use whichever you like. `make` only rebuilds when a file has changed; `./build.sh` always rebuilds.

---

## Part 11: Build and Run It

### Step 1: build the shell

From the `WEEK014` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_shell.py
```

`--background` keeps Blender's window shut. The script renders five figures, which takes a few minutes, and then builds and exports the shell.

> **Stop and predict:** the script calls `add_box`, through `slab`, once for each box. 2 slabs, 15 wall boxes and 4 casings of 4 parts each. What will it print for `boxes:`? And 7 walls made how many collision rectangles? Count them in the table in Part 6: a wall with no doorway makes one, a wall with one doorway two, a wall with two doorways three.

Blender prints a great many lines of its own, most of them about rendering. Among them are five lines that start with `rendered`, one for each figure, and near the end, these:

```
spans InnerV: [(-18.5, -13.75), (-11.25, -1.25), (1.25, 6.0)]
room A {'N': (), 'S': (0.0,), 'E': (0.0,), 'W': ()}
room B {'N': (0.0,), 'S': (), 'E': (-12.5,), 'W': ()}
room C {'N': (12.5,), 'S': (), 'E': (), 'W': (-12.5,)}
room D {'N': (), 'S': (12.5,), 'E': (), 'W': (0.0,)}
boxes: 33 solids: 11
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
```

The very last line starts with `wrote` and ends with the full path of `out/shell.glb`.

| Line | What it proves |
| ---- | -------------- |
| `spans InnerV: ...` | The three spans you worked out by hand in Part 3. |
| `room A ...` to `room D ...` | Every room has doorways on exactly two sides, and each doorway shows up twice: once from each of the rooms it joins. |
| `boxes: 33` | 2 + 15 + 16. |
| `solids: 11` | 1 + 1 + 1 + 1 + 3 + 2 + 2. |
| The eleven rows | The collision table, as C. The four casings added nothing to it: `casing` never calls `solid`. |

Read one row against the plan. `{ -6.5f, 6.0f, 19.0f, 6.5f }` is `OuterNear`: min x -6.5, min z 6, max x 19, max z 6.5. A strip 25.5 m long and 0.5 m thick, along the near edge of the level.

The script made two things in the folder: `out/shell.glb`, about 47 KB, and five pictures in `img/`. A file of 33 plain boxes is tiny. The finished level, with its pictures packed inside, is hundreds of times bigger.

### Step 2: build the viewer

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c player.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o viewer
```

### Step 3: walk in

```
./viewer
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** `game_start` loads the model. Blender made 33 boxes and 4 materials. How many meshes and how many materials will raylib say it found?

raylib prints a long log in the Terminal as it starts. These are the lines about your file:

```
INFO: FILEIO: [out/shell.glb] File loaded successfully
INFO: MODEL: [out/shell.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 33
INFO:     > Materials count: 4 (+1 default)
```

| Line | What it proves |
| ---- | -------------- |
| `[out/shell.glb] File loaded successfully` | `game_model_path` returned the default, and the file was found from the folder you ran in. |
| `Meshes count: 33` | Each Blender box became one **mesh**: a set of corner points and the triangles between them. |
| `Materials count: 4 (+1 default)` | `floor`, `ceiling`, `wall` and `trim`. raylib always keeps one plain white material of its own as well. |

Now walk:

1. You start in the middle of room A. Look at the second line of text at the top left: `x 0.00   z 0.00`.
2. Hold **W**. You walk toward negative Z, and `z` counts down. The doorway ahead of you is doorway 2. Its center is at z = -6.25. Walk through and watch the number pass it.
3. You are in room B. Turn right and walk to doorway 1, at x = 6.25. Go through into room C, on through doorway 3 into room D, and back through doorway 0 to room A. That is the whole loop.
4. Now walk straight at a wall. You pass through it, and from inside it or behind it the wall vanishes. Walk on and you leave the level altogether and see it from outside.

> **Watch out:** walking through walls is not a bug in your shell. The viewer has no collision yet. And a wall seems to vanish from behind because the graphics card only draws the **front** of each face, the side that points out of its box. From inside a box, every face has its back to you.

To look at any other file, name it:

```
./viewer out/room_mine.glb
```

If you name a file that is not there, the window still opens, with nothing in it, and the log says why:

```
WARNING: FILEIO: [nothere.glb] Failed to open file
WARNING: MESH: [nothere.glb] Failed to load model mesh(es) data
WARNING: MATERIAL: [nothere.glb] Failed to load model material data, default to white material
```

A line that says `WARNING` and names a file nearly always means a wrong path or a wrong folder.

---

## Part 12: Watch It Run

These three pictures were taken in this week's own `viewer`, with `out/shell.glb` loaded. The floor is dark grey, the walls pale grey, the ceiling mid grey and the casings almost black. Those are the four values of `GREYS`.

![A grey room seen from one corner, with a dark-framed doorway in each of the two walls ahead.](img/WEEK014-FIG06.png)

**Figure 6.** Room A, seen from near one corner. The HUD at the top left reads `x -4.50   z 4.50`. Look for:

- Two cased doorways. The one on the left is doorway 2, in the far wall, leading to room B. The one on the right is doorway 0, leading to room D. Each sits in the exact middle of its wall.
- The thin black lines on the walls. Upright lines mark where one wall box stops and the next begins: beside each doorway you can see the edges of the lintel above it. The slanted lines are there because the graphics card draws every flat face as two triangles, and `DrawModelWires` draws the edge between them too.
- No line across the floor. It is one slab.

![A square dark frame in a pale wall, seen from close by, with the next room visible through it.](img/WEEK014-FIG07.png)

**Figure 7.** Looking through doorway 0 from room A into room D. Look for:

- The frame: two posts, the header across the top and the low sill across the floor.
- Through the opening, the floor, the far wall and the ceiling of room D. One floor slab runs straight on under the doorway.
- The two upright lines that rise from the top corners of the frame to the ceiling. They are the ends of the lintel, `InnerV3`. The lintel is 2.5 m wide; the frame is 3 m wide and covers its lower corners.

![A dark door frame seen from close up and to one side, standing out from the wall, with a second smaller frame visible through it.](img/WEEK014-FIG08.png)

**Figure 8.** The casing of doorway 0 from close up and to one side. Look for:

- The frame standing **out** from the wall. You can see its thick side as well as its front. That is `CASE_PROUD`.
- The inside of the frame, running back through the wall and out the other side. The casing is 0.75 m deep; the wall is 0.5 m.
- A second, smaller frame seen through the first. That is doorway 3, across room D.
- A few lines on the left-hand wall that look dotted. A black line drawn exactly **in** a grey face is fighting that face for the same spot on the screen, and wins on some pixels and loses on others. It is a small, harmless taste of the z-fighting that next week's chapter is about.

---

## Your Turn

**1. Easy: spans on paper.** The wall `InnerHL` runs along X from x = -6 to x = 6 and has one doorway, at x = 0. Write down the list `edges` before and after the sort, and the spans that come back from `spans(-6.0, 6.0, (0.0,), 1.25)`. Then give the low and high corner of its lintel.

**2. Easy: read your feet.** Run the viewer and walk to the middle of doorway 3, between rooms D and C. Before you get there, write down what the HUD should say. Then stand in the opening and compare.

**3. Easy: count the boxes.** In `one_room`, give the `Far` wall a doorway too, by adding `(0.0,)` as its last argument. How many boxes will the room have now? Run the script and check Figure 2. Put it back when you are done.

**4. Medium: wider doorways.** The engine's functions read `DOOR_W` each time they run. In your copy of `build_shell.py`, add the line `bl.DOOR_W = 3.5` as the first line of `main`. Predict the three boxes of a wall that runs from z = -6 to z = 6 with a doorway at z = 0. Run the script and walk the result. Why did you not have to change `casing` as well?

**5. Medium: which room am I in?** Add a third line to the HUD that says `Room A`, `Room B`, `Room C` or `Room D`. Write a small `static` function in `game.c` that takes the player's position and returns the right string. The two inner walls are centered on x = 6.25 and z = -6.25. Remember the eight-line rule.

**6. Hard: break `spans`.** Part 3 warned that `spans` trusts you. Work out by hand what `spans(0.0, 10.0, (9.5,), 1.0)` returns: a wall 10 m long with a doorway 2 m wide centered half a meter from its end. Which of the pairs is wrong, and why? What one-line check at the top of `spans` would catch it?

**7. Game: case your own doorway.** Open your hand-built room from Part 8 in Blender. Its doorway is centered at (6.25, 0), exactly like doorway 0, so the four casing boxes printed in Part 7 fit it. Turn each of the four into a Location and Dimensions, add them by hand, export, and look at your cased doorway in the viewer.

---

## Review

1. What is the shell of a level, and which four kinds of box is this one made of?
2. What is `PITCH`, what is its value, and why is it worked out from `CELL` and `WALL_T` and not typed as a number?
3. Why is every size in the level a binary fraction of a meter? Give one sum that would go wrong with tenths.
4. `slab` takes edges and `add_box` takes a center and a size. Give the two sums `slab` does on each axis.
5. `spans(a, b, gaps, half)` sorts a list of numbers and then pairs them up. Why does pairing number 0 with 1, 2 with 3 and 4 with 5 give the solid parts?
6. Why does the level have one floor slab and not four?
7. What is a lintel, and which line of `wall` makes them?
8. `wall` calls `spans` twice, once with 1.25 and once with 1.125. What is each call for?
9. What do `CASE_LAP` and `CASE_PROUD` each prevent?
10. Why does the viewer draw the model a second time with `DrawModelWires`?

The answers are at the end of the book.

---

## Key Takeaways

1. The shell is the floor, the ceiling, the walls and the casings: 33 boxes, and nothing else. A doorway is the place where there is no box.
2. Write every size once, as a named constant at the top, and work the others out from it. `PITCH` is `CELL + WALL_T`.
3. Use binary fractions (halves, quarters, eighths) for sizes. The computer stores them exactly, so two sums that should meet do meet.
4. Build with **edges**, not centers. `slab` turns a low and a high edge into the center and size that `add_box` wants.
5. `spans` turns "a wall with doorways" into a list of solid stretches: collect the edges, sort them, pair them up.
6. One floor slab and one ceiling slab, under and over everything. No seams, and no doorway floors to add.
7. A wall with a doorway is tall pieces beside it and a lintel above it.
8. Walls meet in butt joints: one stops flat against the face of another. Faces may touch and may sit side by side, but two faces must never overlap in one plane.
9. The casing laps into the opening and stands proud of the wall, so the wall's cut edge is buried inside it and no plane is shared.
10. Record what is solid at the moment you build it. The same script that draws a wall writes the C row that will stop the player.
11. Functions that take their materials as parameters can be reused before the real materials exist.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Applying the scale** | In Blender, baking an object's stretched size into its mesh so its own scale reads 1 again. |
| **Binary fraction** | A fraction whose bottom number is a power of two, such as 1/2, 3/8 or 1/16. A computer stores it exactly. |
| **Bool** | A value that is either `True` or `False`. |
| **Butt joint** | A joint where one piece ends flat against the side of another, with no overlap. |
| **Casing** | The frame round a doorway: two posts, a header and a sill. |
| **Clear opening** | The hole in a cased doorway that you can see and walk through. |
| **Comment** | A note for people in the code, which the computer skips. In Python it starts with `#`. |
| **Constant** | A name for a value that never changes while the program runs. |
| **Default value** | The value a parameter takes when the caller leaves it out. |
| **Dictionary** | A Python table that looks values up by name. |
| **Dictionary comprehension** | A loop written inside curly brackets that builds a dictionary. |
| **Docstring** | The description in triple quotes at the top of a Python file or function. |
| **Doorway** | A gap in a wall to walk through; the place where the wall has no box. |
| **F-string** | A Python string that starts with `f` and drops values into its curly brackets. |
| **Floor plan** | A drawing of a building from straight above. |
| **Game loop** | The loop that runs one frame after another until the window closes. |
| **Gap** | A stretch of a line that is left open. |
| **Header** | The part of a casing that runs across the top of the doorway. |
| **Header guard** | The `#ifndef` / `#define` / `#endif` lines that stop a C header being included twice. |
| **Headless** | Running a program with no window. |
| **HUD** | Heads-up display: the flat text drawn over the 3D view. |
| **Lap** | To cover the edge of something by a small amount. |
| **Lintel** | The piece of wall that carries on above a doorway. |
| **List** | A row of values in square brackets that can grow. |
| **List comprehension** | A loop written inside square brackets that builds a list. |
| **Mesh** | A set of corner points and the triangles between them; one drawable shape. |
| **Mirror symmetry** | Being the same on both sides of a middle line, like a shape and its reflection. |
| **Post** | An upright side piece of a casing. |
| **Principled BSDF** | Blender's standard surface, with inputs such as Base Color and Roughness. |
| **Proud** | Sticking out past the surface beside it. |
| **Public function** | A function declared in a header so that other files may call it. |
| **Raw string** | A Python string that starts with `r`, in which a backslash is kept as it is. |
| **Relative path** | A file path with no leading slash, looked up from the folder you run in. |
| **Rough opening** | The bare hole cut in a wall, before the casing is added. |
| **Seam** | A line where two boxes meet. |
| **Shebang** | The first line `#!...` of a script, naming the program that runs it. |
| **Shell** | The bare structure of a level: floor, ceiling, walls and doorways. |
| **Sill** | The low strip of a casing that lies across the floor of the doorway. |
| **Slab** | A wide, flat box, such as a floor. In the script, any box given by its edges. |
| **Span** | A stretch of a line, given by where it starts and where it ends. |
| **Tuple** | A fixed row of values in round brackets. |
| **Type hint** | A note after a name, such as `: float`, that says what kind of value it holds. |
| **Wall** | An upright box that divides or encloses rooms. |
| **Z-fighting** | The flicker when two faces overlap in the same plane and the graphics card cannot tell which is in front. |

---

Next: [Week 14a — Every Line and Every Step in LLDB](WEEK014a.md).
