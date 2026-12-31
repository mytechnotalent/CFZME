# Week 15: Finishing the Rooms: Mouldings, Beams, Crates and a Proof Against Z-Fighting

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

- Name the four **mouldings** of a finished wall (base, wainscot, rail and crown) and say how high each one is and how far it stands out
- Read `moulding` and `room_finish` in `engine/build_level.py` line by line, and work out by hand the boxes they make
- Place things in mirrored pairs with two small loops, so every room stays **symmetric**
- Build a **crate stack** and a **pedestal** from two and three boxes, and record each one as a **solid** for collision
- Explain **z-fighting**: what a **depth buffer** is, why two faces in one plane flicker, and what it looks like
- Read `overlap`, `covered` and `check_coplanar` line by line, and explain how they **prove** the level has no z-fighting
- Make the proof fail on purpose and read the error it prints
- Print the level's collision table as C code with `print_solids`
- Add one wall's mouldings and one crate stack by hand in the Blender window

This week belongs to **Chapter 15: Room finish** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 14

Last week you built the **shell** of the level: the bare rooms, with nothing in them.

- The numbers at the top of `engine/build_level.py` fix the plan. A room is 12 m square (`CELL`), so its walls are 6 m from its center (`HALF`). Walls are 0.5 m thick (`WALL_T`) and 4 m high (`WALL_H`). Room centers are 12.5 m apart (`PITCH`).
- `ROOMS` holds the four room centers as (x, z): A (0, 0), B (0, -12.5), C (12.5, -12.5), D (12.5, 0).
- `DOORWAYS` holds the four doorways as (x, z, along_x): (6.25, 0), (6.25, -12.5), (0, -6.25) and (12.5, -6.25).
- `slab(name, x, y, z, material)` adds one box from its **edges**: a low and a high value on each axis. It works out the center and the size and calls `add_box`, which also writes the box down in the list `BOXES`.
- `solid(name, x, z)` writes a floor rectangle down in the list `SOLIDS`. It draws nothing.
- `spans(a, b, gaps, half)` cuts the line from `a` to `b` into solid pieces, leaving a hole of half-width `half` round each gap.
- `build_shell` lays one floor and one ceiling. `build_walls` raises seven walls with `wall`. `casing` frames each doorway with two posts, a header and a sill.
- `side_doors(cx, cz, side)` answers one question: which doorways are on side `N`, `S`, `E` or `W` of the room centered at (cx, cz)?

```
              x = 0             x = 6.25            x = 12.5

          +-----------------+----+-----------------+
          |                 |    |                 |
 z=-12.5  |     Room B      door      Room C       |
          |                 |    |                 |
          +------door-------+----+------door-------+   z = -6.25
          |                 |    |                 |
 z=0      |     Room A      door      Room D       |
          |    (you start)  |    |                 |
          +-----------------+----+-----------------+

          N is +Z (down this page), S is -Z (up this page),
          E is +X (right), W is -X (left)
```

The casing numbers matter again this week, because the mouldings stop against the casing. From the doorway's center, the inside face of a post is at 1.125 m and its outside face is at 1.5 m. The casing stands 0.125 m out from the wall face (`CASE_PROUD`), and its header's top is at 3.25 m.

That shell was 33 boxes and 11 collision rectangles. It is a set of empty grey halls.

![Two walls of room A meeting in a corner, each with a cased doorway, and nothing else.](img/WEEK015-FIG01.png)

**Figure 1.** Where Week 14 left off: the inside of room A, looking at its south wall (left) and its east wall (right). Each wall has one doorway with a dark casing. The walls are bare, and the ceiling has been taken off for the picture, so the top of the frame is the plain grey backdrop of the render.

This week you finish the rooms. By the end there are 194 boxes, and a short piece of code that proves none of them can flicker.

---

## Part 1: What a Finished Wall Is Made Of

### What is a moulding?

A **moulding** is a long strip fixed along a wall. Real buildings use mouldings to hide joins: where the wall meets the floor, where it meets the ceiling. In a game they do a second job. A bare wall is one flat rectangle, and the eye cannot tell how big it is. A wall with a strip at shin height and another at waist height looks like a wall in a real room.

Each wall of each room gets four mouldings:

| Moulding | From (m) | To (m) | Height | Stands out | What it is in a real room |
| -------- | -------- | ------ | ------ | ---------- | ------------------------- |
| **Base** | 0.0 | 0.25 | 0.25 | 1/16 m (0.0625) | The baseboard, or skirting, along the floor |
| **Wainscot** | 0.25 | 1.0 | 0.75 | 1/32 m (0.03125) | A panel covering the lower wall |
| **Rail** | 1.0 | 1.125 | 0.125 | 1/16 m (0.0625) | The chair rail: a strip that caps the panel |
| **Crown** | 3.75 | 4.0 | 0.25 | 1/8 m (0.125) | The crown moulding, up against the ceiling |

A **wainscot** is a panel that covers the lower part of a wall. A **rail** (or chair rail) is the strip along its top edge. The **crown** is the moulding where the wall meets the ceiling.

### What does "proud" mean?

A carpenter says one piece stands **proud** of another when its face sticks out past the other's face. A moulding that is 1/16 m proud of the wall has its front face 1/16 m in front of the wall's face.

Here is the wall cut through and seen from the side. The wall is on the left. The room is on the right.

```
   a wall in section (not to scale)

   y = 4.0   ####+-------+
             ####| Crown |  0.125 proud
   y = 3.75  ####+-------+
             ####|
             ####|   bare wall
             ####|
   y = 1.125 ####+---+
             ####|Rail|     0.0625 proud
   y = 1.0   ####+-+-+
             ####| |
             ####| |  Wainscot   0.03125 proud
             ####| |
   y = 0.25  ####+-+-+
             ####|Base|     0.0625 proud
   y = 0.0   ####+---+
   ==================== floor
             wall  room -->
```

Read it from the floor up. The base sticks out. The wainscot above it is thinner, so the base makes a small ledge at the bottom. The rail sticks out again, so it makes a second ledge at the top. The panel sits back between the two, like a picture in a frame. High above, the crown stands out furthest of all.

### Why is each proud distance different?

| Moulding | Proud | Why that much |
| -------- | ----- | ------------- |
| Wainscot | 1/32 m | It is only a thin skin over the wall. It should look like part of the wall, not like a shelf. |
| Base and Rail | 1/16 m | Twice the wainscot. Each makes a ledge 1/32 m deep above or below the panel, and a ledge is an edge the eye can see. |
| Crown | 1/8 m | It is far above your head. A small step up there would be lost, so it is the boldest. It matches the casing, which also stands 1/8 m proud. |

There is one more reason, and it is the theme of this week. Every moulding that is **lower than the door casing** has to stop when it reaches a doorway. It stops against the side of the casing post. The post stands 1/8 m proud. The base and rail stand 1/16 m proud. So the cut end of the moulding is pressed flat against the side of a post that sticks out further than it does, and the end is hidden.

```
   top view of a moulding meeting a casing post

   ########## wall ##########+--------+
   ##########################|  post  |
   --------------------------+        |    wall face
   +-------------------------|        |
   |   base, 0.0625 proud    |        |
   +-------------------------|        |
                             |        |   post, 0.125 proud
                             +--------+
```

> **Stop and predict:** the crown starts at 3.75 m. The top of the casing header is at 3.25 m. Does the crown have to stop at a doorway?

No. The crown is above the casing, so it runs straight across the top of the doorway in one piece. You will see the single line of code that decides this.

### What else goes in a room?

| Piece | How many per room | What it is |
| ----- | ----------------- | ---------- |
| **Pilaster** | 4 | A square column standing in a corner, 0.375 m on a side, floor to ceiling |
| **Beam** | 2 | A bar under the ceiling, 0.25 m wide and 0.375 m deep, running the whole length of the room |
| Lamp rim | 1 | A flat square frame on the ceiling, 1.5 m on a side |
| Lamp | 1 | A square panel inside the rim, 1.0 m on a side, hanging a little lower |
| **Crate stack** | 4 | A 1 m crate with a 0.5 m crate on top |

A **pilaster** is a column that stands against a wall, as part of it. Here it stands in the corner, and it has a job: it gives the mouldings something to stop against, so two mouldings never have to meet each other in a corner.

A **beam** is a long bar that holds up a ceiling, or looks as if it does.

Three rooms also get a **pedestal**: a low square stand, a **plinth**, for one of the game's pieces to float over.

### The five figures

You will build the rooms in stages. The script of this week, `build_rooms.py`, renders a picture of each stage.

![The same two walls with a dark base, a grey panel, a dark rail and a dark crown running along them.](img/WEEK015-FIG02.png)

**Figure 2.** The mouldings added. Look for the dark base along the floor, the lighter grey wainscot panel above it, the thin dark rail on top of the panel, and the dark crown at the very top of each wall. The three lower mouldings stop at each doorway. The crown does not: it runs across above the casing. Through each doorway you can see the same mouldings in the next room. In the corner there is a pale gap where no moulding reaches. That is where the pilaster goes.

![The same view with a pale column in the corner, two dark beams overhead, and a square lamp on the ceiling.](img/WEEK015-FIG03.png)

**Figure 3.** The whole room finish. A pale pilaster now fills the corner. Two dark beams cross overhead, and between them hangs the square lamp: a pale panel inside a dark rim. The ceiling itself is still hidden for the picture, which is why you can see the beams against the backdrop.

![A corner of the room with a stack of two tan crates, and a low dark and pale stand in front.](img/WEEK015-FIG04.png)

**Figure 4.** The furniture. A crate stack stands toward the corner: a 1 m crate with a 0.5 m crate centered on top. In front is a pedestal: a dark foot, a pale shaft that is narrower, and a dark cap the same size as the foot. Through the doorway on the left you can see the next room's pedestal and one of its crate stacks.

![The whole of room A seen from above with its ceiling and two near walls removed.](img/WEEK015-FIG05.png)

**Figure 5.** Room A from above, opened like a doll's house: the ceiling and the two nearest walls are hidden. Look for the four crate stacks, one toward each corner, the two beams crossing the room, the two doorways, and the pedestal, a small dark square partly hidden by the nearer beam. The lamp in the middle of the room, and the lamps of the rooms behind, look like **black** squares. They are not black. Hold on to that puzzle. Part 6 explains it, and it is the best lesson of the week.

---

## Part 2: `MOULDINGS` and `moulding` Line by Line

### The table of mouldings

The four mouldings are not four pieces of code. They are four rows of one table, in `engine/build_level.py`:

```python
#: Each moulding as name, low and high Y, how proud it stands, and material.
MOULDINGS: tuple[tuple[str, tuple[float, float], float, str], ...] = (
    ("Base", (0.0, 0.25), 0.0625, "trim"),
    ("Wainscot", (0.25, 1.0), 0.03125, "wainscot"),
    ("Rail", (1.0, 1.125), 0.0625, "trim"),
    ("Crown", (3.75, 4.0), 0.125, "trim"),
)
```

### Breaking Down the Table

```python
#: Each moulding as name, low and high Y, how proud it stands, and material.
```

A comment that starts `#:` describes the value on the next line. Python ignores it. It tells you the order of the four things in each row.

```python
MOULDINGS: tuple[tuple[str, tuple[float, float], float, str], ...] = (
```

`MOULDINGS` is the name. It is in capitals because it is a **constant**: a value set once and never changed. The part after the colon is a **type hint**. Read it from the inside out: each row is a tuple of a `str`, a pair of `float`s, a `float` and a `str`. The `...` means "any number of rows like that". A **tuple** is a row of values in round brackets that cannot be changed after it is made.

```python
    ("Base", (0.0, 0.25), 0.0625, "trim"),
```

The first row. The name is `"Base"`. It runs from Y = 0.0 to Y = 0.25. It stands 0.0625 m proud. Its material is looked up under the key `"trim"`.

```python
    ("Wainscot", (0.25, 1.0), 0.03125, "wainscot"),
```

The wainscot starts at 0.25, exactly where the base ends. It ends at 1.0. It is the only moulding with its own material, `"wainscot"`.

```python
    ("Rail", (1.0, 1.125), 0.0625, "trim"),
```

The rail starts at 1.0, exactly where the wainscot ends, and is an eighth of a meter tall.

```python
    ("Crown", (3.75, 4.0), 0.125, "trim"),
)
```

The crown ends at 4.0, which is `WALL_H`, the height of the wall. The closing bracket ends the table.

> **Try it:** every number in the table is a **binary fraction**: a whole number of halves, quarters, eighths, sixteenths or thirty-seconds. 0.03125 is 1/32. 0.0625 is 2/32. 0.125 is 4/32. Week 13 showed why: a computer stores these exactly, so two boxes that should meet at the same number really do.

A table like this is called **data-driven** code. The data (four rows) says *what* to build. One function says *how*. To add a fifth moulding you add a row. You do not write a new function.

### `moulding`

Here is the one function that builds any moulding on any side of any room:

```python
def moulding(
    name: str,
    cx: float,
    cz: float,
    side: str,
    y: tuple[float, float],
    proud: float,
    material: bpy.types.Material,
) -> None:
    """Run one moulding along one side of a room, between the corner pilasters.

    A moulding lower than the door casing stops against the casing posts; one
    above it (the crown) runs straight across.

    Args:
        name: The base name for the moulding's boxes.
        cx: The room's center X.
        cz: The room's center Z.
        side: ``N``, ``S``, ``E`` or ``W``.
        y: The moulding's low and high Y.
        proud: How far it stands out from the wall face.
        material: The moulding material.

    Returns:
        None.
    """
    c = cx if side in "NS" else cz
    gap = DOOR_W / 2.0 - CASE_LAP + CASE_W
    doors = side_doors(cx, cz, side) if y[0] < DOOR_H else ()
    depth = {"N": (cz + HALF - proud, cz + HALF), "S": (cz - HALF, cz - HALF + proud),
             "E": (cx + HALF - proud, cx + HALF), "W": (cx - HALF, cx - HALF + proud)}[side]
    for i, s in enumerate(spans(c - HALF + PILASTER, c + HALF - PILASTER, doors, gap)):
        x, z = (s, depth) if side in "NS" else (depth, s)
        slab(f"{name}{side}{i}", x, y, z, material)
```

### Breaking Down `moulding`

```python
def moulding(
    name: str,
    cx: float,
    cz: float,
    side: str,
    y: tuple[float, float],
    proud: float,
    material: bpy.types.Material,
) -> None:
```

`def` starts a function. It takes seven **parameters**. `name` is the start of the box names. `cx` and `cz` are the center of the room. `side` is one letter: `"N"`, `"S"`, `"E"` or `"W"`. `y` is the low and high height. `proud` is how far it stands out. `material` is the Blender material. `-> None` says the function hands nothing back: it does its work by adding boxes.

```python
    """Run one moulding along one side of a room, between the corner pilasters.

    A moulding lower than the door casing stops against the casing posts; one
    above it (the crown) runs straight across.
    ...
    """
```

The **docstring**: the function's own description, in triple quotes. Python does not run it. It states the two rules you met in Part 1.

```python
    c = cx if side in "NS" else cz
```

A moulding runs **along** its wall. The north and south walls run along X. The east and west walls run along Z. So `c` is the room's center on the axis the moulding runs along: `cx` for N and S, `cz` for E and W.

Two new pieces of Python are on this line. `side in "NS"` asks "is this letter somewhere inside the string `"NS"`?" It is true for `"N"` and for `"S"`. And `A if test else B` gives `A` when the test is true and `B` when it is not. It is Python's form of C's `test ? A : B`.

```python
    gap = DOOR_W / 2.0 - CASE_LAP + CASE_W
```

How much of the wall to leave clear on each side of a doorway's center. 2.5 / 2 - 0.125 + 0.375 = **1.5**. That is the outside face of the casing post, which you met in the review. So the moulding stops exactly where the post begins.

```python
    doors = side_doors(cx, cz, side) if y[0] < DOOR_H else ()
```

This is the line that lets the crown run across. `y[0]` is the moulding's low edge. `DOOR_H` is 3.0. If the moulding starts below 3.0, ask `side_doors` for the doorways on this side. If it starts at 3.0 or above, use `()`, an empty tuple: no doorways at all. The crown starts at 3.75, so for the crown `doors` is always empty.

```python
    depth = {"N": (cz + HALF - proud, cz + HALF), "S": (cz - HALF, cz - HALF + proud),
             "E": (cx + HALF - proud, cx + HALF), "W": (cx - HALF, cx - HALF + proud)}[side]
```

`depth` is the moulding's low and high edge **across** its thickness. It is the thin direction.

The curly brackets make a **dictionary**: a table that looks things up by a key. Here there are four keys, one for each side, and each value is a pair of edges. The `[side]` at the end looks up the one pair for this side and throws the other three away.

Take the north wall. Its face is at `cz + HALF`, 6 m toward +Z from the center. The moulding goes from `proud` in front of that face up to the face itself: `(cz + HALF - proud, cz + HALF)`. On the south wall the face is at `cz - HALF`, and the room is on the +Z side of it, so the pair is `(cz - HALF, cz - HALF + proud)`. In both pairs the smaller number comes first. `slab` needs that.

| Side | Wall face is at | The moulding's thin edges, for room A's base |
| ---- | --------------- | -------------------------------------------- |
| N | z = cz + 6 | z from 5.9375 to 6.0 |
| S | z = cz - 6 | z from -6.0 to -5.9375 |
| E | x = cx + 6 | x from 5.9375 to 6.0 |
| W | x = cx - 6 | x from -6.0 to -5.9375 |

```python
    for i, s in enumerate(spans(c - HALF + PILASTER, c + HALF - PILASTER, doors, gap)):
```

The loop. Take it from the inside.

`c - HALF + PILASTER` is where the moulding starts: at the wall's end (`c - HALF`), moved in by the width of the corner pilaster (0.375). `c + HALF - PILASTER` is where it ends. For room A that is -5.625 to 5.625.

`spans(...)` cuts that line into solid pieces, with a hole of half-width `gap` at each doorway. `enumerate` numbers the pieces: `i` is 0, 1, ... and `s` is each piece, a (low, high) pair.

```python
        x, z = (s, depth) if side in "NS" else (depth, s)
```

One box needs an X range and a Z range. For a north or south wall, the long way is X and the thin way is Z, so `x` is the span and `z` is the depth. For an east or west wall it is the other way round.

```python
        slab(f"{name}{side}{i}", x, y, z, material)
```

Add the box. `f"{name}{side}{i}"` is an **f-string**: Python puts the value of each name in curly brackets into the text. With `name` = `"R0Base"`, `side` = `"S"` and `i` = 0 it makes `"R0BaseS0"`.

### Working `moulding` by hand

Take room A (center 0, 0), the base, on the **south** side. That wall has a doorway in its middle, at x = 0.

| Step | Sum | Value |
| ---- | --- | ----- |
| `c` | `side` is S, so `cx` | 0.0 |
| `gap` | 1.25 - 0.125 + 0.375 | 1.5 |
| `doors` | 0.0 < 3.0, so `side_doors(0, 0, "S")` | (0.0,) |
| `depth` | (0 - 6, 0 - 6 + 0.0625) | (-6.0, -5.9375) |
| start | 0 - 6 + 0.375 | -5.625 |
| end | 0 + 6 - 0.375 | 5.625 |
| `spans(-5.625, 5.625, (0.0,), 1.5)` | cut out -1.5 to 1.5 | (-5.625, -1.5) and (1.5, 5.625) |

Two pieces, so two boxes. These are the real boxes the function made, printed from the list `BOXES` as name, low corner, high corner:

```
('R0BaseS0', (-5.625, 0.0, -6.0), (-1.5, 0.25, -5.9375))
('R0BaseS1', (1.5, 0.0, -6.0), (5.625, 0.25, -5.9375))
```

> **Stop and predict:** now the **crown** on the same wall. How many boxes, and from which x to which x?

One box, from -5.625 to 5.625, because `doors` is empty for the crown:

```
('R0CrownS0', (-5.625, 3.75, -6.0), (5.625, 4.0, -5.875))
```

Its thin edges run from z = -6.0 to z = -5.875: an eighth of a meter, the crown's proud distance.

And the base on the **north** side of room A, where there is no doorway, is one box too:

```
('R0BaseN0', (-5.625, 0.0, 5.9375), (5.625, 0.25, 6.0))
```

> **Look deeper:** count the mouldings of one room. Every room has two sides with a doorway and two without. A side without a doorway gets 4 boxes. A side with one gets 2 + 2 + 2 + 1 = 7. So a room has 4 + 4 + 7 + 7 = **22** moulding boxes, and four rooms have 88. The shell was 33 boxes. 33 + 88 = 121, which is what the list `BOXES` holds after the mouldings alone.

---

## Part 3: `room_finish` Line by Line

`moulding` builds one strip on one side. `room_finish` builds everything fixed to one room:

```python
def room_finish(r: int, cx: float, cz: float, mat: dict[str, bpy.types.Material]) -> None:
    """Finish one room: mouldings, corner pilasters, ceiling beams and a lamp.

    Args:
        r: The room index, for unique names.
        cx: The room's center X.
        cz: The room's center Z.
        mat: The shared materials.

    Returns:
        None.
    """
    for side in "NSEW":
        for name, y, proud, key in MOULDINGS:
            moulding(f"R{r}{name}", cx, cz, side, y, proud, mat[key])
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            x = sorted((cx + sx * HALF, cx + sx * (HALF - PILASTER)))
            z = sorted((cz + sz * HALF, cz + sz * (HALF - PILASTER)))
            slab(f"R{r}Pilaster{sx}{sz}", tuple(x), (0.0, WALL_H), tuple(z), mat["stone"])
        slab(f"R{r}Beam{sx}", (cx + sx * 3.0 - 0.125, cx + sx * 3.0 + 0.125),
             (3.625, WALL_H), (cz - HALF, cz + HALF), mat["trim"])
    slab(f"R{r}LampRim", (cx - 0.75, cx + 0.75), (3.9375, WALL_H), (cz - 0.75, cz + 0.75), mat["trim"])
    slab(f"R{r}Lamp", (cx - 0.5, cx + 0.5), (3.875, WALL_H), (cz - 0.5, cz + 0.5), mat["lamp"])
```

### Breaking Down `room_finish`

```python
def room_finish(r: int, cx: float, cz: float, mat: dict[str, bpy.types.Material]) -> None:
```

Four parameters. `r` is the room's number, 0 to 3, used only to make names. `cx` and `cz` are its center. `mat` is a dictionary of materials, looked up by short keys such as `"trim"` and `"stone"`.

```python
    """Finish one room: mouldings, corner pilasters, ceiling beams and a lamp.
    ...
    """
```

The docstring lists the four jobs, in the order the code does them.

```python
    for side in "NSEW":
        for name, y, proud, key in MOULDINGS:
            moulding(f"R{r}{name}", cx, cz, side, y, proud, mat[key])
```

Two loops, one inside the other. A `for` loop over a string walks its letters, so the outer loop runs four times with `side` as `"N"`, `"S"`, `"E"` and `"W"`. The inner loop walks the four rows of `MOULDINGS`. Writing four names after `for` **unpacks** each row: `name` gets the first value, `y` the second, `proud` the third and `key` the fourth.

Four sides times four mouldings is sixteen calls to `moulding`. `f"R{r}{name}"` makes a name such as `"R0Base"`. `mat[key]` looks up the material for this row.

Without these three lines the walls would stay bare, as in Figure 1.

```python
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
```

Two more loops, and the most useful trick of the week. `sx` is first -1 and then +1. Inside each, `sz` is first -1 and then +1. So the inner lines run four times:

| Run | `sx` | `sz` | Which corner of the room |
| --- | ---- | ---- | ------------------------ |
| 1 | -1 | -1 | West and south |
| 2 | -1 | +1 | West and north |
| 3 | +1 | -1 | East and south |
| 4 | +1 | +1 | East and north |

These are **sign** values. Multiply a distance by -1 and you get the mirror image of it on the other side of the center. One piece of code builds one corner, and the signs copy it into all four. The four copies are exact mirror images, so the room is **symmetric**: the same on both sides of each of its two center lines.

```python
            x = sorted((cx + sx * HALF, cx + sx * (HALF - PILASTER)))
            z = sorted((cz + sz * HALF, cz + sz * (HALF - PILASTER)))
```

The pilaster's edges. `cx + sx * HALF` is the wall face: 6 m from the center, on the side `sx` picks. `cx + sx * (HALF - PILASTER)` is 0.375 m back toward the center from that face: 5.625 m out.

When `sx` is +1 these are 6.0 and 5.625. When `sx` is -1 they are -6.0 and -5.625. The first is not always the smaller. `sorted` puts any values in order, smallest first, and hands back a **list**, which is a row of values in square brackets. So `x` is always [low, high].

```python
            slab(f"R{r}Pilaster{sx}{sz}", tuple(x), (0.0, WALL_H), tuple(z), mat["stone"])
```

Add the pilaster: `x` wide, from the floor (0.0) to the top of the wall (`WALL_H`, 4.0), `z` deep, in the `"stone"` material. `tuple(x)` turns the list back into a tuple, which is what `slab` is declared to take.

The name is built from `sx` and `sz`, and they are floats, so Python writes them as `-1.0` and `1.0`. The names look a little odd, but each is different, and that is all a name needs:

```
('R0Pilaster-1.0-1.0', (-6.0, 0.0, -6.0), (-5.625, 4.0, -5.625))
('R0Pilaster-1.01.0', (-6.0, 0.0, 5.625), (-5.625, 4.0, 6.0))
('R0Pilaster1.0-1.0', (5.625, 0.0, -6.0), (6.0, 4.0, -5.625))
('R0Pilaster1.01.0', (5.625, 0.0, 5.625), (6.0, 4.0, 6.0))
```

Look at the first one. It fills the corner from x = -6 to -5.625 and from z = -6 to -5.625. Now look back at the mouldings: they start at -5.625. The moulding's end and the pilaster's side meet at the same number.

```python
        slab(f"R{r}Beam{sx}", (cx + sx * 3.0 - 0.125, cx + sx * 3.0 + 0.125),
             (3.625, WALL_H), (cz - HALF, cz + HALF), mat["trim"])
```

Look at how far in this line is **indented**: the spaces at its start. It lines up with `for sz`, not with the pilaster line. In Python the indent decides which loop a line belongs to. This line is inside `for sx` but outside `for sz`. So it runs **twice**, not four times: once with `sx` = -1 and once with `sx` = +1.

It adds one beam. The beam's center line is at `cx + sx * 3.0`: 3 m to one side of the center. It reaches 0.125 either way, so it is 0.25 m wide. It hangs from 3.625 up to the ceiling at 4.0, so it is 0.375 m deep. It runs from `cz - HALF` to `cz + HALF`: the full 12 m, from wall face to wall face.

```
('R0Beam-1.0', (-3.125, 3.625, -6.0), (-2.875, 4.0, 6.0))
('R0Beam1.0', (2.875, 3.625, -6.0), (3.125, 4.0, 6.0))
```

> **Watch out:** move that line four spaces to the right and it lands inside `for sz`. It would then run four times, and build each beam **twice in the same place**. Two boxes in exactly the same place are the worst z-fight there is. In Python, the indent is not decoration.

```python
    slab(f"R{r}LampRim", (cx - 0.75, cx + 0.75), (3.9375, WALL_H), (cz - 0.75, cz + 0.75), mat["trim"])
```

This line is indented least of all, so it is outside both loops and runs once. It adds the lamp's rim: a square 1.5 m on a side, centered on the room, from 3.9375 up to 4.0. That is only 1/16 m thick: a flat frame on the ceiling.

```python
    slab(f"R{r}Lamp", (cx - 0.5, cx + 0.5), (3.875, WALL_H), (cz - 0.5, cz + 0.5), mat["lamp"])
```

The lamp panel: 1.0 m square, from 3.875 up to 4.0. It is 1/8 m thick, twice the rim, so it hangs 1/16 m **below** the rim. It is one box that goes right through the rim, the same way the door's panel in a later week goes through its slab.

### How deep does each thing hang?

Four different things hang from the ceiling at y = 4.0. Each hangs a different distance:

```
   y = 4.0    ======================= ceiling =======================
   y = 3.9375      +--- rim ---+
   y = 3.875       |+- lamp --+|
   y = 3.75   +-------+                      crown (along the walls)
   y = 3.625  | crown |    +------+
                           | beam |
                           +------+
```

| Piece | Its underside is at | It hangs |
| ----- | ------------------- | -------- |
| Lamp rim | 3.9375 | 1/16 m |
| Lamp | 3.875 | 1/8 m |
| Crown | 3.75 | 1/4 m |
| Beam | 3.625 | 3/8 m |

> **Stop and predict:** each beam runs from wall face to wall face. The crown runs along the wall face and stands 0.125 m out. So the last 0.125 m of each end of a beam is **inside** the crown. What would you see where they cross if the beam were only 0.25 m deep, like the crown?

Both undersides would be at y = 3.75, in the same plane, in the same patch of ceiling. That is z-fighting. Because the beam hangs to 3.625 and the crown to 3.75, the beam simply passes through the crown and comes out below it. You will make this mistake on purpose in **Your Turn**.

### One room, counted

| Piece | Boxes |
| ----- | ----- |
| Mouldings | 22 |
| Pilasters | 4 |
| Beams | 2 |
| Lamp rim and lamp | 2 |
| **One room** | **30** |

Four rooms make 120 boxes. With the 33 of the shell that is 153.

`room_finish` is called once for each room, by two lines in the engine's `build` function:

```python
    for r, (cx, cz) in enumerate(ROOMS):
        room_finish(r, cx, cz, mat)
```

`enumerate(ROOMS)` gives the room number `r` and the room's center together. The brackets round `(cx, cz)` unpack the center into two names.

---

## Part 4: Furniture: Crates and Pedestals

### `crate_stack`

```python
def crate_stack(name: str, x: float, z: float, material: bpy.types.Material) -> None:
    """Stack a half-meter crate centered on a one-meter crate.

    Args:
        name: The base name for the two crates.
        x: The stack's center X.
        z: The stack's center Z.
        material: The crate material.

    Returns:
        None.
    """
    slab(name + "Big", (x - 0.5, x + 0.5), (0.0, 1.0), (z - 0.5, z + 0.5), material)
    slab(name + "Small", (x - 0.25, x + 0.25), (1.0, 1.5), (z - 0.25, z + 0.25), material)
    solid("crate", (x - 0.5, x + 0.5), (z - 0.5, z + 0.5))
```

### Breaking Down `crate_stack`

```python
def crate_stack(name: str, x: float, z: float, material: bpy.types.Material) -> None:
```

Four parameters: a name, the center of the stack on the floor as `x` and `z`, and the crate material.

```python
    """Stack a half-meter crate centered on a one-meter crate.
    ...
    """
```

The docstring says the whole design in eight words.

```python
    slab(name + "Big", (x - 0.5, x + 0.5), (0.0, 1.0), (z - 0.5, z + 0.5), material)
```

The big crate. It reaches 0.5 m each way from the center, so it is 1 m wide and 1 m deep. It stands from the floor (0.0) to 1.0. `name + "Big"` joins two strings end to end.

```python
    slab(name + "Small", (x - 0.25, x + 0.25), (1.0, 1.5), (z - 0.25, z + 0.25), material)
```

The small crate. It reaches 0.25 m each way, so it is 0.5 m on a side. It stands from 1.0 to 1.5: its bottom is the big crate's top. It has the same center, so it sits in the middle, with 0.25 m of the big crate's top showing all round it.

```python
    solid("crate", (x - 0.5, x + 0.5), (z - 0.5, z + 0.5))
```

The new idea. `solid` draws nothing. It writes down a rectangle of floor that nothing may walk into: here, the footprint of the big crate. One rectangle does for the whole stack, because the small crate stands inside the big one's footprint.

Here is `solid` again from Week 14, with the list it writes to:

```python
#: Every solid the player collides with, as name, min x, min z, max x, max z.
SOLIDS: list[tuple[str, float, float, float, float]] = []
```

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
| `SOLIDS: list[...] = []` | Makes an empty list. A **list** is a row of values that can grow. |
| `def solid(name, x, z)` | Takes a name and two ranges. There is no `y`: the player never jumps, so collision in this game is flat. |
| `SOLIDS.append((name, x[0], z[0], x[1], z[1]))` | Adds one **record** to the end of the list: the name, then the low x, the low z, the high x and the high z. |

So two lists grow side by side as the level is built. `BOXES` holds everything you can **see**. `SOLIDS` holds everything you can **bump into**. They are not the same list, because the two questions have different answers: you can see a crown moulding, but you can never bump into it.

One call, `crate_stack("R0Crate1.01.0", 4.5, 4.5, ...)`, made these two boxes and this one record:

```
('R0Crate1.01.0Big', (4.0, 0.0, 4.0), (5.0, 1.0, 5.0))
('R0Crate1.01.0Small', (4.25, 1.0, 4.25), (4.75, 1.5, 4.75))
('crate', 4.0, 4.0, 5.0, 5.0)
```

> **Stop and predict:** the small crate's bottom face and the big crate's top face are both at y = 1.0, and they overlap. Is that z-fighting?

No, and the reason matters. The big crate's top looks **up**. The small crate's bottom looks **down**. They are pressed face to face, like two books in a pile. You can never see either one. Z-fighting needs two faces in the same plane that look the **same way**. Keep that in mind for Part 6.

### `pedestal`

```python
def pedestal(name: str, x: float, z: float, mat: dict[str, bpy.types.Material]) -> None:
    """Build a square plinth for an inventory piece to float over.

    Args:
        name: The base name for the plinth's boxes.
        x: The plinth's center X.
        z: The plinth's center Z.
        mat: The shared materials.

    Returns:
        None.
    """
    slab(name + "Foot", (x - 0.5, x + 0.5), (0.0, 0.125), (z - 0.5, z + 0.5), mat["trim"])
    slab(name + "Shaft", (x - 0.375, x + 0.375), (0.125, 0.625), (z - 0.375, z + 0.375), mat["stone"])
    slab(name + "Cap", (x - 0.5, x + 0.5), (0.625, 0.75), (z - 0.5, z + 0.5), mat["trim"])
    solid("pedestal", (x - 0.5, x + 0.5), (z - 0.5, z + 0.5))
```

### Breaking Down `pedestal`

```python
def pedestal(name: str, x: float, z: float, mat: dict[str, bpy.types.Material]) -> None:
```

Like `crate_stack`, but the last parameter is the whole dictionary of materials, because a pedestal uses two of them.

```python
    slab(name + "Foot", (x - 0.5, x + 0.5), (0.0, 0.125), (z - 0.5, z + 0.5), mat["trim"])
```

The foot: 1 m square and only 0.125 m thick, flat on the floor, in dark trim.

```python
    slab(name + "Shaft", (x - 0.375, x + 0.375), (0.125, 0.625), (z - 0.375, z + 0.375), mat["stone"])
```

The shaft: 0.75 m square, from 0.125 to 0.625, in stone. It is 0.125 m narrower than the foot on every side.

```python
    slab(name + "Cap", (x - 0.5, x + 0.5), (0.625, 0.75), (z - 0.5, z + 0.5), mat["trim"])
```

The cap: the same size as the foot, from 0.625 to 0.75. The pedestal is 0.75 m tall in all.

```python
    solid("pedestal", (x - 0.5, x + 0.5), (z - 0.5, z + 0.5))
```

One collision rectangle, the size of the foot and cap, which are the widest parts.

```
   a pedestal from the side

   y = 0.75   +---------------+
   y = 0.625  +--+---------+--+   cap    1.0 wide
                 |         |
                 |  shaft  |      shaft  0.75 wide
                 |         |
   y = 0.125  +--+---------+--+
   y = 0.0    +---------------+   foot   1.0 wide
```

> **Watch out:** the foot and the cap are the same size, so their side faces are in the same four planes. Is that a z-fight? No: the foot's side goes from y = 0 to 0.125 and the cap's from 0.625 to 0.75. They are in the same plane but they never **overlap**. Two faces must share some area to fight.

### `PEDESTALS`

Where the pedestals go is another row of data near the top of the file:

```python
#: Where the three piece pedestals stand, as x, z.
PEDESTALS: tuple[tuple[float, float], ...] = ((0.0, -3.0), (0.0, -PITCH), (PITCH, 0.0))
```

Three (x, z) pairs. The first is in room A, 3 m ahead of where you start. The second is the center of room B. The third is the center of room D. `-PITCH` is -12.5 and `PITCH` is 12.5.

| Pedestal | x, z | Room |
| -------- | ---- | ---- |
| 0 | (0, -3) | A, in front of the start |
| 1 | (0, -12.5) | B, at the center |
| 2 | (12.5, 0) | D, at the center |

Room C gets no pedestal. It gets the exit, as you will see.

### `build_furniture`

```python
def build_furniture(mat: dict[str, bpy.types.Material]) -> None:
    """Put a crate stack toward every corner of every room, and the plinths.

    Four stacks per room, one in each quadrant at the same offset, keep every
    room mirror-symmetric about both of its center lines.

    Args:
        mat: The shared materials.

    Returns:
        None.
    """
    for r, (cx, cz) in enumerate(ROOMS):
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                crate_stack(f"R{r}Crate{sx}{sz}", cx + sx * 4.5, cz + sz * 4.5, mat["crate"])
    for i, (x, z) in enumerate(PEDESTALS):
        pedestal(f"Pedestal{i}", x, z, mat)
    solid("exit pillar", (PITCH - 0.625, PITCH + 0.625), (-PITCH - 0.625, -PITCH + 0.625))
```

### Breaking Down `build_furniture`

```python
def build_furniture(mat: dict[str, bpy.types.Material]) -> None:
```

One parameter: the materials. This function needs no room center, because it walks all the rooms itself.

```python
    """Put a crate stack toward every corner of every room, and the plinths.

    Four stacks per room, one in each quadrant at the same offset, keep every
    room mirror-symmetric about both of its center lines.
    ...
    """
```

The docstring gives the reason for four stacks. A **quadrant** is one quarter of a room, cut by its two center lines.

```python
    for r, (cx, cz) in enumerate(ROOMS):
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                crate_stack(f"R{r}Crate{sx}{sz}", cx + sx * 4.5, cz + sz * 4.5, mat["crate"])
```

Three loops deep. The outer loop walks the four rooms. The two inner loops are the same sign trick as the pilasters. So the last line runs 4 × 2 × 2 = **16** times.

Each stack is centered 4.5 m from the room's center on both axes: `cx + sx * 4.5` and `cz + sz * 4.5`. The big crate reaches 0.5 m further, to 5.0. The wall face is at 6.0. So there is a clear gap of 1 m between every crate and the walls, wide enough to walk round the back of it.

```
   room A from above (each # is a crate stack, P is the pedestal)

     z = -6  +-------------- door --------------+
             |                                  |
     z = -4.5|   #                          #   |
             |               P                  |
     z = 0   |               +  start          door
             |                                  |
     z = 4.5 |   #                          #   |
             |                                  |
     z = 6   +----------------------------------+
            x=-6  -4.5       0       4.5      x=6
```

```python
    for i, (x, z) in enumerate(PEDESTALS):
        pedestal(f"Pedestal{i}", x, z, mat)
```

Walk the three rows of `PEDESTALS` and build a pedestal at each, named `Pedestal0`, `Pedestal1` and `Pedestal2`.

```python
    solid("exit pillar", (PITCH - 0.625, PITCH + 0.625), (-PITCH - 0.625, -PITCH + 0.625))
```

The last line makes a collision rectangle with **no box at all**. It is 1.25 m square, centered on (12.5, -12.5): the middle of room C. That is where the exit will stand. The exit is a **prop**: an object the game draws and animates on its own, not part of the level model. A later week builds it. But the player must not walk through it, so its footprint is recorded here, with the other solids.

> **Look deeper:** this is why `BOXES` and `SOLIDS` are two lists. A crown moulding is a box with no solid. The exit pillar is a solid with no box.

### The furniture, counted

| Piece | Boxes | Solids |
| ----- | ----- | ------ |
| 16 crate stacks | 32 | 16 |
| 3 pedestals | 9 | 3 |
| Exit pillar | 0 | 1 |
| **Furniture** | **41** | **20** |

| Stage | Boxes | Solids |
| ----- | ----- | ------ |
| The shell of Week 14 | 33 | 11 |
| + mouldings | 121 | 11 |
| + pilasters, beams, lamps | 153 | 11 |
| + furniture | **194** | **31** |

Those four rows are real: they are the lengths of `BOXES` and `SOLIDS` after each stage of the build.

---

## Part 5: Z-Fighting

### What is a depth buffer?

A graphics card draws a scene one triangle at a time, in whatever order it is handed them. It does not sort them from far to near. So how does a crate in front of a wall end up **in front**, even when the wall is drawn second?

The answer is the **depth buffer**. A **buffer** is a block of memory. The depth buffer holds one number for every **pixel** (every dot) of the screen: how far away the nearest thing drawn at that dot is, so far.

```
   drawing one pixel

   new triangle covers this pixel, at distance d
                  |
                  v
        +------------------------+
        | is d nearer than the   |    yes --> paint the pixel with the new colour,
        | number in the depth    |            and write d into the depth buffer
        | buffer for this pixel? |
        +------------------------+    no  --> throw the new colour away
```

This test runs for every pixel of every triangle. It is why you never have to tell the game what is in front of what.

### What is z-fighting?

Now put two faces in exactly the **same plane**. A **plane** is a flat sheet that goes on for ever: "everything at y = 1" is a plane. Two faces that lie in one plane are called **coplanar**.

At every pixel where they overlap, the two faces are the **same distance** from your eye. The depth test asks "which is nearer?" and the honest answer is "neither". But the card must pick. It works out each distance with a few sums on numbers that hold only so many digits, and the two faces are made of different triangles, so the two answers come out a hair different: sometimes one is a hair nearer, sometimes the other.

```
   two faces in one plane, seen edge-on

        eye  o - - - - - - - - - - - - >|   face A (orange)  at distance 5.0000
                                        |   face B (grey)    at distance 5.0000
                                        ^
                                 the same plane

   what the depth test works out, pixel by pixel:

        pixel 1:  A = 5.00001   B = 4.99999   --> B wins, grey
        pixel 2:  A = 4.99999   B = 5.00001   --> A wins, orange
        pixel 3:  A = 5.00000   B = 5.00000   --> a tie; the one drawn last wins
```

The result is a patch that is partly one colour and partly the other, in stripes or blocks. Worse, the pattern depends on where your eye is. Take one step and every one of those tiny sums changes, so the pattern jumps. The surface **shimmers**. That is **z-fighting**. It is named after the depth value, which graphics programmers call z.

### What does it look like?

The script of this week builds a bad pair on purpose and saves it as `out/zfight.glb`. It is two crates, both 1 m tall, both standing on the floor, with the grey one pushed half a meter **into** the orange one.

```
   the two crates from above

   z = 1  +---------+----+---------+
          |         |////|         |      //// = the half meter where
          | CrateA  |////|  CrateB |             both crates are
          | orange  |////|  grey   |
   z = 0  +---------+----+---------+
         x=0       0.5   1.0      1.5
```

In the strip marked `////` both crates have a top face at y = 1, a front face at z = 1 and a back face at z = 0. Three pairs of faces, each pair in one plane, each pair looking the same way.

These two pictures are real. They were taken from the viewer you build in Part 10, looking at `out/zfight.glb` from two places.

![Two crates seen from the front: an orange strip on the left, the rest grey, with clean edges.](img/WEEK015-FIG06.png)

**Figure 6.** Straight on, from x = 0.75, z = 3.00 (the numbers at the top left). The left third is orange and the rest is grey. The middle third, between the two upright black lines, is where both crates are. From here the grey crate has won every pixel of it, on the front and on the top. The picture looks clean, but it is already wrong: there is an orange crate in that strip too, and you cannot see it.

![The same two crates from the right and above: the strip between them is broken into orange and grey blocks.](img/WEEK015-FIG07.png)

**Figure 7.** The same file from x = 2.50, z = 2.30, looking down and across. Nothing in the model has changed. Now look at the front face, in the strip next to the orange part: it is broken into blocks and stripes of orange showing through the grey. Those are pixels where the orange crate won the depth test. Walk a step and the blocks move.

> **Watch out:** Figure 6 is the dangerous one. Z-fighting does not always show. From some places one face wins cleanly, and the model looks fine. Then a player walks to a place you never tested, and a wall flickers. You cannot find z-fighting by looking. You have to prove it is not there.

### The rule

A pair of faces z-fights when all three of these are true:

| Test | Meaning |
| ---- | ------- |
| Same plane | Both faces sit at the same value on one axis |
| Same way | Both look toward plus, or both look toward minus |
| Shared area | Their rectangles overlap, by more than an edge |

Take any one away and there is no fight:

| Situation | Which test fails | Fight? |
| --------- | ---------------- | ------ |
| The small crate sitting on the big crate | Same way: one looks up, one looks down | No |
| The foot and cap of a pedestal, side by side in one plane | Shared area: one is above the other | No |
| A beam passing through the crown | Same plane: undersides at 3.625 and 3.75 | No |
| Two crates pushed into each other | None fails | **Yes** |

Every box in this level has its faces square to the axes. Such a box is called **axis-aligned**. That makes the rule easy to check with nothing but comparisons of numbers. And because every size is a binary fraction, "the same value" can be tested with a plain `==`.

---

## Part 6: The Proof: `overlap`, `covered` and `check_coplanar`

Three short functions in `engine/build_level.py` check the rule for **every pair of boxes in the level**. They read the list `BOXES`, which `add_box` has been filling all along. Each entry is a name, a low corner and a high corner:

```python
#: Every box added so far, as name, low corner, high corner, for the checker.
BOXES: list[tuple[str, tuple[float, ...], tuple[float, ...]]] = []
```

A box has six faces, and with two corners you can name all of them:

| Face | Sits at | Looks toward |
| ---- | ------- | ------------ |
| Low X | `lo[0]` | -X |
| High X | `hi[0]` | +X |
| Low Y (the bottom) | `lo[1]` | -Y |
| High Y (the top) | `hi[1]` | +Y |
| Low Z | `lo[2]` | -Z |
| High Z | `hi[2]` | +Z |

Python counts from 0, so axis 0 is X, axis 1 is Y and axis 2 is Z. Two **high** faces on the same axis look the same way. So do two **low** faces. That takes care of "same way" before any code runs.

### `overlap`

```python
def overlap(a_lo, a_hi, b_lo, b_hi, axis: int) -> tuple | None:
    """Return the rectangle two boxes share across the two axes other than one.

    Args:
        a_lo: The first box's low corner.
        a_hi: The first box's high corner.
        b_lo: The second box's low corner.
        b_hi: The second box's high corner.
        axis: The axis to ignore.

    Returns:
        The shared rectangle as low and high pairs, or None if it has no area.
    """
    rect = []
    for k in range(3):
        if k == axis:
            continue
        lo, hi = max(a_lo[k], b_lo[k]), min(a_hi[k], b_hi[k])
        if lo >= hi:
            return None
        rect.append((k, lo, hi))
    return tuple(rect)
```

### Breaking Down `overlap`

```python
def overlap(a_lo, a_hi, b_lo, b_hi, axis: int) -> tuple | None:
```

Five parameters: the low and high corners of box A, the low and high corners of box B, and one axis number. It hands back either a tuple or `None`. `None` is Python's value for "nothing". The `|` in the type hint means "or".

```python
    """Return the rectangle two boxes share across the two axes other than one.
    ...
    """
```

If you are testing the tops of two boxes (axis 1, Y), the question is whether they share any floor area: do they overlap on X **and** on Z? Those are "the two axes other than one".

```python
    rect = []
```

Start an empty list to collect the shared range on each of the two other axes.

```python
    for k in range(3):
        if k == axis:
            continue
```

`range(3)` gives 0, 1, 2. For the axis being tested, `continue` skips the rest of the loop body and goes on to the next `k`. So the lines below run for the other two axes only.

```python
        lo, hi = max(a_lo[k], b_lo[k]), min(a_hi[k], b_hi[k])
```

The heart of the function. On axis `k`, box A runs from `a_lo[k]` to `a_hi[k]` and box B from `b_lo[k]` to `b_hi[k]`. The part they share starts at the **larger** of the two low ends and stops at the **smaller** of the two high ends.

```
   A:   0.0 |==================| 1.0
   B:             0.5 |==================| 1.5

   shared:        0.5 |========| 1.0
                  ^             ^
           max of the lows   min of the highs
```

```python
        if lo >= hi:
            return None
```

If the shared part starts at or after where it stops, there is no shared part. `>=` and not `>` is deliberate: two boxes that only **touch** along an edge share a line, not an area, and a line cannot fight. Return `None` at once: no overlap on one axis means no shared rectangle.

```python
        rect.append((k, lo, hi))
```

Otherwise, write down the axis and the shared range.

```python
    return tuple(rect)
```

Both other axes overlapped. Hand back the two ranges as a tuple.

Here are three real calls, on the two bad crates (A from (0, 0, 0) to (1, 1, 1), B from (0.5, 0, 0) to (1.5, 1, 1)) and on two boxes that only touch:

| Call | It returned | Meaning |
| ---- | ----------- | ------- |
| The two crates, `axis` = 1 | `((0, 0.5, 1), (2, 0, 1))` | They share x from 0.5 to 1 and z from 0 to 1 |
| The two crates, `axis` = 0 | `((1, 0, 1), (2, 0, 1))` | They share y from 0 to 1 and z from 0 to 1 |
| A box from x = 0 to 1 and a box from x = 1 to 2, `axis` = 1 | `None` | On X they only touch at 1 |

### `covered`

Some coplanar pairs do no harm, because a third box hides them. The tops of every wall, pilaster, beam and crown in the level are all at y = 4.0. But the ceiling sits right on top of them. You can never see those faces.

```python
def covered(rect: tuple, axis: int, plane: float, high: bool, skip: tuple[int, int]) -> bool:
    """Tell whether another box sits flush against a rectangle and hides it.

    Args:
        rect: The rectangle from ``overlap``.
        axis: The axis the rectangle faces along.
        plane: Where the rectangle sits on that axis.
        high: True if the fighting faces look toward +axis.
        skip: The indices of the two boxes that own the faces.

    Returns:
        True if one other box's opposite face covers the whole rectangle.
    """
    for i, (_, lo, hi) in enumerate(BOXES):
        if i in skip or (lo[axis] if high else hi[axis]) != plane:
            continue
        if all(lo[k] <= a and hi[k] >= b for k, a, b in rect):
            return True
    return False
```

### Breaking Down `covered`

```python
def covered(rect: tuple, axis: int, plane: float, high: bool, skip: tuple[int, int]) -> bool:
```

Five parameters. `rect` is the shared rectangle from `overlap`. `axis` and `plane` say where the two faces are, such as axis 1 at 4.0. `high` is `True` if they are high faces, which look toward plus. `skip` holds the list positions of the two boxes that own the faces. It hands back a `bool`: `True` or `False`.

```python
    for i, (_, lo, hi) in enumerate(BOXES):
```

Walk every box in the level. `i` is its position in the list. The name is not needed here, so it is unpacked into `_`, which is the usual Python name for "a value I will not use".

```python
        if i in skip or (lo[axis] if high else hi[axis]) != plane:
            continue
```

Two reasons to pass over a box. First, if it is one of the two boxes being tested: a box cannot hide its own face.

Second, if it has no face in the right place. A cover must be pressed against the two faces from the **other side**. If the two faces look up (`high` is true), the cover must sit on top of them, so its **low** face must be at `plane`. If the two faces look down, the cover's **high** face must be at `plane`. The part in brackets picks the right one, and `!=` means "is not equal to".

```python
        if all(lo[k] <= a and hi[k] >= b for k, a, b in rect):
            return True
```

The box is in the right plane. Is it big enough? For each of the two ranges in `rect`, the cover must start at or before the range's start (`lo[k] <= a`) and end at or after its end (`hi[k] >= b`). `all(...)` is true only if every one of those tests is true. If so, this one box hides the whole shared rectangle. Return `True`.

```python
    return False
```

The loop ended with no cover found. The fight is real.

> **Look deeper:** the test is strict. It wants **one** box that covers the **whole** rectangle. Two boxes that cover half each would be turned down, even though together they hide it. That makes the check a little too careful, which is the safe side to be wrong on: it may complain about a pair that is fine, but it will never pass a pair that flickers.

### `check_coplanar`

```python
def check_coplanar() -> None:
    """Abort unless no two boxes show the same plane to the viewer.

    Two faces z-fight when they lie in one plane, look the same way and overlap
    with real area. Such a pair is harmless only if a third box sits flush over
    the shared area, as the ceiling does over the wall tops.

    Returns:
        None.

    Raises:
        SystemExit: If any visible coplanar pair is found.
    """
    bad = []
    for i, (na, a_lo, a_hi) in enumerate(BOXES):
        for j in range(i + 1, len(BOXES)):
            nb, b_lo, b_hi = BOXES[j]
            for axis in range(3):
                for high, a, b in ((True, a_hi, b_hi), (False, a_lo, b_lo)):
                    rect = overlap(a_lo, a_hi, b_lo, b_hi, axis) if a[axis] == b[axis] else None
                    if rect and not covered(rect, axis, a[axis], high, (i, j)):
                        bad.append(f"{na} / {nb} axis {axis} at {a[axis]}")
    print(f"coplanar check: {len(BOXES)} boxes, {len(bad)} visible coplanar pairs")
    if bad:
        raise SystemExit("Z-FIGHT: " + "; ".join(bad[:20]))
```

### Breaking Down `check_coplanar`

```python
def check_coplanar() -> None:
    """Abort unless no two boxes show the same plane to the viewer.

    Two faces z-fight when they lie in one plane, look the same way and overlap
    with real area. Such a pair is harmless only if a third box sits flush over
    the shared area, as the ceiling does over the wall tops.
    ...
    """
```

No parameters: it reads the list `BOXES`. The docstring is the rule from Part 5, plus the one excuse. The `Raises:` section of the full docstring says what happens on failure: a `SystemExit`.

```python
    bad = []
```

An empty list for the fights found.

```python
    for i, (na, a_lo, a_hi) in enumerate(BOXES):
        for j in range(i + 1, len(BOXES)):
            nb, b_lo, b_hi = BOXES[j]
```

Every **pair** of boxes, once each. The outer loop takes box `i` as box A, with name `na`. The inner loop takes every box **after** it as box B, with name `nb`. Starting `j` at `i + 1` means a box is never paired with itself, and the pair (3, 7) is not tested again as (7, 3).

With 194 boxes that is 194 × 193 / 2 = 18,721 pairs.

```python
            for axis in range(3):
                for high, a, b in ((True, a_hi, b_hi), (False, a_lo, b_lo)):
```

For each pair, six tests: three axes, and on each axis first the two high faces and then the two low faces. The inner `for` walks a tuple of two rows. On the first pass `high` is `True` and `a` and `b` are the two high corners. On the second pass `high` is `False` and they are the two low corners. Faces that look the same way are only ever compared with each other.

```python
                    rect = overlap(a_lo, a_hi, b_lo, b_hi, axis) if a[axis] == b[axis] else None
```

The first two tests of the rule in one line. `a[axis] == b[axis]` asks: are the two faces in the same plane? If they are, call `overlap` to find the shared rectangle, which may be `None`. If they are not, `rect` is `None` without calling anything.

This `==` on two floats is safe **only** because every number in the level is a binary fraction. With sizes like 0.1 or 0.3, two faces meant to be in one plane might be stored as 0.30000001 and 0.29999999, and `==` would miss the fight.

```python
                    if rect and not covered(rect, axis, a[axis], high, (i, j)):
                        bad.append(f"{na} / {nb} axis {axis} at {a[axis]}")
```

`if rect` is true when `rect` is a real rectangle, and false when it is `None`. So: if the faces share a plane and an area, **and** no third box covers that area, write the pair down. The f-string records both names, the axis number and where the plane is.

```python
    print(f"coplanar check: {len(BOXES)} boxes, {len(bad)} visible coplanar pairs")
```

Always print one line: how many boxes were checked and how many fights were found. `len` gives the length of a list.

```python
    if bad:
        raise SystemExit("Z-FIGHT: " + "; ".join(bad[:20]))
```

An empty list counts as false, so this runs only if there is at least one fight. `raise SystemExit(...)` **stops the whole program** with a message. `bad[:20]` is the first 20 entries, so a huge mistake does not print a thousand lines. `"; ".join(...)` glues them into one string with `; ` between them.

Stopping is the point. In the engine's `build` function, `check_coplanar()` comes before the export. A level with a fight in it is never written to disk. You cannot ship the flicker by accident.

### The proof, run

Here is the real line the check prints for the finished rooms:

```
coplanar check: 194 boxes, 0 visible coplanar pairs
```

194 boxes. 18,721 pairs. Six tests on each pair: 112,326 tests. Zero fights.

This is a **proof**, not a spot check. You did not walk round and look. Every pair that exists was tested, and the test is the definition of the problem. As long as the level is made of the boxes in `BOXES`, it cannot z-fight.

### The proof, failing on purpose

A check that has never failed might be broken. So make it fail. The script of this week builds the two crates of Figure 6 on a small floor and runs the same check:

```python
    bl.slab("Floor", (-2.0, 3.5), (-0.25, 0.0), (-2.5, 3.0), mat["floor"])
    bl.slab("CrateA", (0.0, 1.0), (0.0, 1.0), (0.0, 1.0), mat["crate"])
    bl.slab("CrateB", (0.5, 1.5), (0.0, 1.0), (0.0, 1.0), mat["stone"])
```

> **Stop and predict:** the two crates share four pairs of faces in the strip where they overlap: tops, bottoms, fronts and backs. How many will the check report?

The real output:

```
coplanar check: 3 boxes, 3 visible coplanar pairs
caught on purpose: Z-FIGHT: CrateA / CrateB axis 1 at 1.0; CrateA / CrateB axis 2 at 1.0; CrateA / CrateB axis 2 at 0.0
```

Three, not four. Walk through it as `check_coplanar` does. There are three boxes, so three pairs. The floor shares no plane with either crate that looks the same way, so only the pair CrateA and CrateB matters:

| Axis | Faces | A is at | B is at | Same plane? | Shared rectangle | Covered? | Result |
| ---- | ----- | ------- | ------- | ----------- | ---------------- | -------- | ------ |
| 0 (X) | high | 1.0 | 1.5 | No | | | Fine |
| 0 (X) | low | 0.0 | 0.5 | No | | | Fine |
| 1 (Y) | high (tops) | 1.0 | 1.0 | Yes | x 0.5 to 1, z 0 to 1 | No | **`axis 1 at 1.0`** |
| 1 (Y) | low (bottoms) | 0.0 | 0.0 | Yes | x 0.5 to 1, z 0 to 1 | **Yes, by Floor** | Fine |
| 2 (Z) | high (fronts) | 1.0 | 1.0 | Yes | x 0.5 to 1, y 0 to 1 | No | **`axis 2 at 1.0`** |
| 2 (Z) | low (backs) | 0.0 | 0.0 | Yes | x 0.5 to 1, y 0 to 1 | No | **`axis 2 at 0.0`** |

The bottoms **are** coplanar and they **do** overlap. But the floor's top face is at y = 0, pressed against them from below, and the floor is far bigger than the shared strip. `covered` returns `True`. Nobody can get under a crate to look.

The fronts are the fight you saw in Figure 7.

In the script the error is caught, so the script can go on. In the engine nothing catches it, and Blender stops.

### The lamp puzzle, solved

Now go back to Figure 5, and the lamps that look black.

The lamp and its rim both reach up to y = 4.0. The lamp is inside the rim. So their two **top** faces are in the same plane, look the same way, and overlap over the whole 1 m square of the lamp. By the rule that is a z-fight.

`check_coplanar` knows. It lets the pair pass for one reason: the ceiling. The ceiling's low face is at y = 4.0 and it covers the whole level, so `covered` returns `True`.

To take Figure 5, the script **hid the ceiling** so the camera could see in. That took the cover away. From above, you are looking straight at a coplanar pair that was never meant to be seen, and Blender's renderer cannot draw it properly. It comes out black. The same thing is true of the tops of the beams where they cross the crowns, but those are both the same dark colour, so you cannot tell.

This was tested. Rendering the same view again with the four rims hidden made the lamp tops come out in their real pale cream colour.

> **Look deeper:** "covered" is a promise about what the player can see. In the game the ceiling is always there, so the promise holds. The moment you remove a cover, every pair it was excusing can show. If you ever build a level with a skylight, the faces under the hole lose their excuse.

---

## Part 7: The Collision Table, at First Look

The build has been filling a second list, `SOLIDS`. One more short function prints it:

```python
def print_solids() -> None:
    """Print the collision boxes as the C table world.c holds.

    Returns:
        None.
    """
    for name, x0, z0, x1, z1 in SOLIDS:
        print(f"    {{ {x0}f, {z0}f, {x1}f, {z1}f }},  // {name}")
```

### Breaking Down `print_solids`

```python
def print_solids() -> None:
    """Print the collision boxes as the C table world.c holds.
    ...
    """
```

No parameters, nothing handed back. The docstring names the C file that will hold the table: `world.c`, which you write in Week 19.

```python
    for name, x0, z0, x1, z1 in SOLIDS:
```

Walk every record, unpacking its five values: the name, the low x, the low z, the high x and the high z.

```python
        print(f"    {{ {x0}f, {z0}f, {x1}f, {z1}f }},  // {name}")
```

Print one line for each. This f-string is writing **C code**. Three details:

| In the f-string | What it prints | Why |
| --------------- | -------------- | --- |
| `{{` and `}}` | `{` and `}` | A single curly bracket in an f-string starts a value. To print a real bracket, you double it. |
| `{x0}f` | `4.0f` | The number, then the letter `f`. In C, `4.0f` is a `float` and plain `4.0` is a `double`. |
| `// {name}` | `// crate` | A C comment, so each row says what it is. |

So the Python program writes a table for the C program. For the crate stack of Part 4 it prints:

```
    { 4.0f, 4.0f, 5.0f, 5.0f },  // crate
```

In Week 19 each row becomes a `Box`, a struct of four floats, and the rows together become the table the player is tested against every frame. For now, notice two things. The numbers come straight from the same calls that made the boxes you see, so the level you see and the level you bump into cannot drift apart. And you did not type one of them.

The full printout, all 31 rows, is in Part 12.

---

## Part 8: The Script of This Week: `build_rooms.py`

The functions you have read live in `engine/build_level.py`, the builder of the finished game. You do not run that file this week. It needs textures (Week 16) and it bakes light (Week 17). You run a small script of your own that **calls** its functions, with plain colours in place of textures.

### `build_rooms.py`

```python
#!/usr/bin/env python3
r"""Finish the four rooms in plain colours and prove them free of z-fighting.

Week 14 built the shell of the level: one floor, one ceiling, the walls and the
four cased doorways. This script adds the finish of Week 15 on top of it: the
four mouldings on every wall, the corner pilasters, the ceiling beams, the lamp
panels, the crate stacks and the pedestals. Every box is made by the real
functions of ``engine/build_level.py``, so the rooms here are the rooms of the
finished game, only without textures or baked light. Those come in Weeks 16
and 17, so every surface here wears one flat colour.

The script does five jobs, in this order:

1. Builds two crates that share three face planes, runs the z-fighting check on
   them, and prints the error the check raises. That pair is saved too.
2. Builds the finished rooms and runs the same check on them.
3. Prints the collision table the build recorded, as C code.
4. Exports the rooms to ``out/rooms.glb`` for the C viewer of this week.
5. Renders the five stage figures of the chapter into ``img/``.

Run it headless, with no Blender window, from the ``WEEK015`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_rooms.py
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

#: Where the models of this week are written.
OUT: Path = HERE / "out"
#: Where the figures of this week are written.
IMG: Path = HERE / "img"
#: The height of the studio floor, just under the level's floor slab.
FLOOR_Y: float = -0.28125
#: How far back the studio sets its lights, roughly the size of one room.
REACH: float = 12.0
#: How much of the studio's light to keep; it is tuned for small props.
LIGHT: float = 0.45

#: One flat colour for each material key the engine's functions ask for.
COLORS: dict[str, tuple[float, float, float]] = {
    "floor": (0.30, 0.31, 0.33),
    "wall": (0.74, 0.73, 0.70),
    "wainscot": (0.42, 0.44, 0.48),
    "trim": (0.12, 0.13, 0.15),
    "ceiling": (0.55, 0.55, 0.57),
    "lamp": (1.00, 0.96, 0.82),
    "crate": (0.62, 0.45, 0.26),
    "stone": (0.56, 0.56, 0.54),
}

#: Each figure as its number, the build stage it shows, where the camera
#: stands, the point it looks at, and its lens in millimeters.
FIGURES: tuple[tuple[int, int, tuple[float, float, float], tuple[float, float, float], float], ...] = (
    (1, 1, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (2, 2, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (3, 3, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (4, 4, (-1.5, 2.6, 0.5), (2.2, 0.5, -4.0), 24.0),
    (5, 4, (-9.0, 11.0, 9.0), (0.0, 0.5, 0.0), 30.0),
)


def plain(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
    """Make a matte material of one flat colour.

    Args:
        name: The material's name, as it appears in the glTF.
        rgb: The colour as red, green, blue from 0 to 1.

    Returns:
        The new material.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def plain_materials() -> dict[str, bpy.types.Material]:
    """Make one plain material for every key the engine's functions look up.

    The engine's ``build_materials`` makes textured materials under these same
    keys. Handing over a dictionary with the same keys lets every engine
    function run unchanged, in flat colour.

    Returns:
        A mapping from each key in COLORS to its plain material.
    """
    return {key: plain(key, rgb) for key, rgb in COLORS.items()}


def build_stage(stage: int, mat: dict[str, bpy.types.Material]) -> None:
    """Build the level up to one stage of the week, from an empty scene.

    Stage 1 is the shell of Week 14. Stage 2 adds only the mouldings. Stage 3
    is the whole room finish. Stage 4 adds the furniture.

    Args:
        stage: How far to build, from 1 to 4.
        mat: The plain materials.

    Returns:
        None.
    """
    bl.clear_scene()
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
    if stage == 2:
        mouldings_only(mat)
    if stage >= 3:
        for r, (cx, cz) in enumerate(bl.ROOMS):
            bl.room_finish(r, cx, cz, mat)
    if stage >= 4:
        bl.build_furniture(mat)


def mouldings_only(mat: dict[str, bpy.types.Material]) -> None:
    """Run the four mouldings round every room and nothing else, for Figure 2.

    This is the first loop of ``room_finish``, repeated for each room.

    Args:
        mat: The plain materials.

    Returns:
        None.
    """
    for r, (cx, cz) in enumerate(bl.ROOMS):
        for side in "NSEW":
            for name, y, proud, key in bl.MOULDINGS:
                bl.moulding(f"R{r}{name}", cx, cz, side, y, proud, mat[key])


def export(path: Path) -> None:
    """Write the whole scene to one glTF binary file, keeping Y as up.

    The engine's own ``export`` always writes ``engine/assets/level.glb``, the
    finished game's level, so this week uses its own copy of that call with a
    path of its own.

    Args:
        path: The ``.glb`` file to write.

    Returns:
        None.
    """
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=False)
    print(f"wrote {path}")


def show_failure(mat: dict[str, bpy.types.Material]) -> None:
    """Build two crates pushed into each other and let the check catch them.

    Both crates stand on the floor and are one meter tall, and the second is
    pushed half a meter into the first. Their tops, fronts and backs share a
    plane where they overlap.

    Args:
        mat: The plain materials.

    Returns:
        None.
    """
    bl.clear_scene()
    bl.slab("Floor", (-2.0, 3.5), (-0.25, 0.0), (-2.5, 3.0), mat["floor"])
    bl.slab("CrateA", (0.0, 1.0), (0.0, 1.0), (0.0, 1.0), mat["crate"])
    bl.slab("CrateB", (0.5, 1.5), (0.0, 1.0), (0.0, 1.0), mat["stone"])
    try:
        bl.check_coplanar()
    except SystemExit as stop:
        print(f"caught on purpose: {stop}")
    export(OUT / "zfight.glb")


def cut_away() -> int:
    """Hide the ceiling and the two near walls of room A from the renders.

    A box is hidden if it is the ceiling, or lies wholly in the strip along
    room A's +Z wall, or wholly in the strip along its -X wall. That opens the
    room like a doll's house, so the camera can see in.

    Returns:
        How many boxes were hidden.
    """
    hidden = 0
    for name, lo, hi in bl.BOXES:
        if name == "Ceiling" or lo[2] >= 5.5 or hi[0] <= -5.5:
            bpy.data.objects[name].hide_render = True
            hidden += 1
    return hidden


def dim_lights() -> None:
    """Turn every studio light down to the fraction LIGHT of its power.

    Returns:
        None.
    """
    for light in bpy.data.lights:
        light.energy *= LIGHT


def figure(
    number: int,
    stage: int,
    eye: tuple[float, float, float],
    target: tuple[float, float, float],
    lens: float,
    mat: dict[str, bpy.types.Material],
) -> None:
    """Build one stage, open the room, and render one numbered figure.

    Args:
        number: The figure number, from 1 up.
        stage: The build stage to show, from 1 to 4.
        eye: Where the camera stands, as x, y, z in meters.
        target: The point the camera looks at.
        lens: The camera's focal length in millimeters; shorter sees more.
        mat: The plain materials.

    Returns:
        None.
    """
    build_stage(stage, mat)
    print(f"figure {number}: stage {stage}, {cut_away()} boxes hidden")
    br.studio((0.0, 0.0, 0.0), FLOOR_Y, REACH)
    dim_lights()
    br.add_camera(eye, target)
    bpy.context.scene.camera.data.lens = lens
    br.render(str(IMG / f"WEEK015-FIG{number:02d}.png"))


def main() -> None:
    """Show the failing case, build and prove the rooms, export and render.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    mat = plain_materials()
    show_failure(mat)
    build_stage(4, mat)
    bl.check_coplanar()
    bl.print_solids()
    export(OUT / "rooms.glb")
    for number, stage, eye, target, lens in FIGURES:
        figure(number, stage, eye, target, lens, mat)


if __name__ == "__main__":
    main()
```

### Breaking Down `build_rooms.py`

```python
#!/usr/bin/env python3
```

The **shebang** line. It tells a Unix shell which program runs this file. Blender does not need it, but every Python file in this book starts with it.

```python
r"""Finish the four rooms in plain colours and prove them free of z-fighting.
...
"""
```

The module docstring: what the file is for, the five jobs it does, and how to run it. The `r` in front makes it a **raw** string, in which a backslash is just a backslash. The run command near the end has one.

```python
from __future__ import annotations
```

Lets type hints use newer Python forms on any Python 3. It must be the first line of code.

```python
import sys
from pathlib import Path

import bpy
```

Three imports. `sys` gives access to Python's own settings. `Path` is a tidy way to build file paths. `bpy` is Blender itself, as a Python module.

```python
#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
```

`__file__` is the path of this script. `.resolve()` makes it a full path from the top of the disk. `.parent` is the folder it is in. So `HERE` is the `WEEK015` folder, wherever you keep the book.

```python
sys.path.insert(0, str(HERE.parent / "engine"))
```

`sys.path` is the list of folders Python searches when you `import` something. `HERE.parent / "engine"` is the `engine` folder beside `WEEK015`. `insert(0, ...)` puts it at the front of the list. Without this line the next two imports would fail with `ModuleNotFoundError`.

```python
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402
```

Now Python can find them. `book_render.py` is a ready-made studio for rendering figures, called `br` here. `build_level.py` is the level builder, called `bl`. From here on, `bl.moulding` means "the function `moulding` in `build_level.py`". The comment `# noqa: E402` tells a code checker not to complain that these imports are not at the very top. They cannot be.

Importing `build_level` does **not** build the level. The file ends with `if __name__ == "__main__": main()`, which runs `main` only when the file is run directly. Imported, it only defines its functions.

```python
#: Where the models of this week are written.
OUT: Path = HERE / "out"
#: Where the figures of this week are written.
IMG: Path = HERE / "img"
```

Two output folders inside `WEEK015`. Nothing this script makes ever goes into `engine/`.

```python
#: The height of the studio floor, just under the level's floor slab.
FLOOR_Y: float = -0.28125
#: How far back the studio sets its lights, roughly the size of one room.
REACH: float = 12.0
#: How much of the studio's light to keep; it is tuned for small props.
LIGHT: float = 0.45
```

Three settings for the figures. The level's floor slab reaches down to y = -0.25, so the studio's backdrop goes just below it. `REACH` tells the studio how big the thing being lit is. `LIGHT` turns the studio's lamps down to 45 percent, because they are set up for small objects and wash out a whole room.

```python
#: One flat colour for each material key the engine's functions ask for.
COLORS: dict[str, tuple[float, float, float]] = {
    "floor": (0.30, 0.31, 0.33),
    "wall": (0.74, 0.73, 0.70),
    "wainscot": (0.42, 0.44, 0.48),
    "trim": (0.12, 0.13, 0.15),
    "ceiling": (0.55, 0.55, 0.57),
    "lamp": (1.00, 0.96, 0.82),
    "crate": (0.62, 0.45, 0.26),
    "stone": (0.56, 0.56, 0.54),
}
```

A dictionary of eight colours, each as red, green and blue from 0 to 1. Most are greys. The crates are tan and the lamp is cream, so you can pick them out.

The **keys** are the important part. Look back at the engine code: `mat["trim"]`, `mat["stone"]`, `mat["lamp"]`, `mat["crate"]`, `mat[key]` for `"wainscot"`. The shell uses `mat["floor"]`, `mat["ceiling"]` and `mat["wall"]`. The engine's functions do not make materials. They **look them up by key** in whatever dictionary you hand them. The engine's own `build_materials` fills those eight keys with textures. This script fills the same eight keys with flat colours. The functions cannot tell the difference, and that is how the real code runs here unchanged.

> **Watch out:** leave one key out and the build stops with a `KeyError` naming it, at the first function that asks for it.

```python
#: Each figure as its number, the build stage it shows, where the camera
#: stands, the point it looks at, and its lens in millimeters.
FIGURES: tuple[tuple[int, int, tuple[float, float, float], tuple[float, float, float], float], ...] = (
    (1, 1, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (2, 2, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (3, 3, (-5.0, 2.2, 5.0), (2.0, 1.9, -3.0), 18.0),
    (4, 4, (-1.5, 2.6, 0.5), (2.2, 0.5, -4.0), 24.0),
    (5, 4, (-9.0, 11.0, 9.0), (0.0, 0.5, 0.0), 30.0),
)
```

A table again: one row for each figure. Figures 1, 2 and 3 share a camera, standing in room A's north-west corner at head height and looking toward the south-east corner. Only the stage changes, so you can compare them. Figure 4 moves in close. Figure 5 goes up to 11 m, far above the 4 m walls. A shorter lens sees a wider view.

```python
def plain(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
    """Make a matte material of one flat colour.
    ...
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
```

`plain` makes one material. `bpy.data.materials.new(name)` creates it. `use_nodes = True` gives it Blender's standard set of shading **nodes**, the boxes-and-wires recipe Week 16 teaches. (Blender prints a warning that this setting will go away in a later version. It still works.)

```python
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat
```

`Principled BSDF` is the name of the one node that describes a surface. Its `Base Color` input takes four numbers: red, green, blue and alpha (how solid it is; 1.0 is fully solid). `Roughness` 0.6 makes it **matte**: dull, not shiny. Then the material is handed back.

```python
def plain_materials() -> dict[str, bpy.types.Material]:
    """Make one plain material for every key the engine's functions look up.
    ...
    """
    return {key: plain(key, rgb) for key, rgb in COLORS.items()}
```

One line builds the whole dictionary. `COLORS.items()` gives each key with its colour. The curly brackets with a `for` inside are a **dictionary comprehension**: "for each key and colour, make an entry whose key is `key` and whose value is `plain(key, rgb)`".

```python
def build_stage(stage: int, mat: dict[str, bpy.types.Material]) -> None:
    """Build the level up to one stage of the week, from an empty scene.
    ...
    """
    bl.clear_scene()
```

`build_stage` builds the level as far as you ask. It starts by clearing the scene. `clear_scene` also empties `BOXES` and `SOLIDS`, so every build starts from a clean slate.

```python
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
```

Stage 1, always: the shell of Week 14. One floor and one ceiling, seven walls, and a casing round each of the four doorways. These are the same three steps the engine's `build` function takes.

```python
    if stage == 2:
        mouldings_only(mat)
```

Stage 2 is special. `room_finish` builds mouldings, pilasters, beams and lamps in one go, and Figure 2 wants the mouldings alone. So for stage 2 only, a helper runs just the moulding loop.

```python
    if stage >= 3:
        for r, (cx, cz) in enumerate(bl.ROOMS):
            bl.room_finish(r, cx, cz, mat)
```

Stage 3 and up: the real `room_finish`, once for each room. Note `>=`: stage 4 gets this too.

```python
    if stage >= 4:
        bl.build_furniture(mat)
```

Stage 4: the crates, the pedestals and the exit pillar's solid.

```python
def mouldings_only(mat: dict[str, bpy.types.Material]) -> None:
    """Run the four mouldings round every room and nothing else, for Figure 2.
    ...
    """
    for r, (cx, cz) in enumerate(bl.ROOMS):
        for side in "NSEW":
            for name, y, proud, key in bl.MOULDINGS:
                bl.moulding(f"R{r}{name}", cx, cz, side, y, proud, mat[key])
```

The first two lines of `room_finish`, copied out and wrapped in a loop over the rooms. It reads the table through `bl.MOULDINGS` and calls `bl.moulding`, so it still builds exactly what the engine builds.

```python
def export(path: Path) -> None:
    """Write the whole scene to one glTF binary file, keeping Y as up.
    ...
    """
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=False)
    print(f"wrote {path}")
```

This script has its **own** `export`. The engine's `export` takes no path: it always writes `engine/assets/level.glb`, the finished game's level. Calling it from here would replace the real level with a plain grey one. So this is a copy of the same Blender call with a path you choose. `export_format="GLB"` writes one binary file. `export_yup=False` keeps Y as up.

```python
def show_failure(mat: dict[str, bpy.types.Material]) -> None:
    """Build two crates pushed into each other and let the check catch them.
    ...
    """
    bl.clear_scene()
    bl.slab("Floor", (-2.0, 3.5), (-0.25, 0.0), (-2.5, 3.0), mat["floor"])
    bl.slab("CrateA", (0.0, 1.0), (0.0, 1.0), (0.0, 1.0), mat["crate"])
    bl.slab("CrateB", (0.5, 1.5), (0.0, 1.0), (0.0, 1.0), mat["stone"])
```

The failing case of Part 6: a small floor and two crates. `CrateB` starts at x = 0.5, inside `CrateA`. It wears the `stone` colour so you can tell the two apart in Figures 6 and 7.

```python
    try:
        bl.check_coplanar()
    except SystemExit as stop:
        print(f"caught on purpose: {stop}")
```

`try` runs the lines inside it. If one of them raises a `SystemExit`, Python jumps to the `except` block and does not stop the program. `stop` is the error, and printing it shows its message. This is the only place in the book where the z-fight error is caught, and it is caught **only** to show it to you.

```python
    export(OUT / "zfight.glb")
```

Save the bad pair, so you can walk round it in the viewer.

```python
def cut_away() -> int:
    """Hide the ceiling and the two near walls of room A from the renders.
    ...
    """
    hidden = 0
    for name, lo, hi in bl.BOXES:
        if name == "Ceiling" or lo[2] >= 5.5 or hi[0] <= -5.5:
            bpy.data.objects[name].hide_render = True
            hidden += 1
    return hidden
```

A camera cannot see into a closed box. `cut_away` hides three kinds of box from the **render** only. The ceiling, by name. Any box whose low Z is 5.5 or more: that is everything in the half-meter strip along room A's north wall, and the wall itself. And any box whose high X is -5.5 or less: the same for the west wall. `bpy.data.objects[name]` finds the Blender object by the name in `BOXES`, and `hide_render = True` leaves it out of the picture. The boxes are still in the scene. The function counts how many it hid.

```python
def dim_lights() -> None:
    """Turn every studio light down to the fraction LIGHT of its power.
    ...
    """
    for light in bpy.data.lights:
        light.energy *= LIGHT
```

Walk every light in the file and multiply its power by `LIGHT`. `*=` means "multiply, and store the result back".

```python
def figure(
    number: int,
    stage: int,
    eye: tuple[float, float, float],
    target: tuple[float, float, float],
    lens: float,
    mat: dict[str, bpy.types.Material],
) -> None:
    """Build one stage, open the room, and render one numbered figure.
    ...
    """
    build_stage(stage, mat)
    print(f"figure {number}: stage {stage}, {cut_away()} boxes hidden")
```

`figure` makes one picture. It builds the stage from scratch, then opens the room and reports how many boxes that hid.

```python
    br.studio((0.0, 0.0, 0.0), FLOOR_Y, REACH)
    dim_lights()
    br.add_camera(eye, target)
    bpy.context.scene.camera.data.lens = lens
    br.render(str(IMG / f"WEEK015-FIG{number:02d}.png"))
```

`br.studio` adds a backdrop and three lights. `dim_lights` turns them down. `br.add_camera` places a camera at `eye`, aimed at `target`, with Y as up, and the next line sets its lens. `br.render` draws the picture to a file. `{number:02d}` writes the number with two digits, so 1 becomes `01`.

```python
def main() -> None:
    """Show the failing case, build and prove the rooms, export and render.
    ...
    """
    OUT.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    mat = plain_materials()
```

`main` runs the five jobs. First it makes sure the two output folders exist; `exist_ok=True` means "do not complain if they already do". Then it makes the eight materials, once.

```python
    show_failure(mat)
```

Job 1: the failing case.

```python
    build_stage(4, mat)
    bl.check_coplanar()
```

Job 2: build the finished rooms, and prove them. There is no `try` here. If this check fails, the script stops, and nothing below runs.

```python
    bl.print_solids()
    export(OUT / "rooms.glb")
```

Jobs 3 and 4: print the collision table and write the model.

```python
    for number, stage, eye, target, lens in FIGURES:
        figure(number, stage, eye, target, lens, mat)
```

Job 5: one figure for each row of the table. This comes **last** on purpose: `figure` adds a backdrop, lights and a camera to the scene, and none of that should be in `rooms.glb`.

```python
if __name__ == "__main__":
    main()
```

Run `main` when the file is run as a script, which is what Blender's `--python` does.

---

## Part 9: The Same Finish by Hand in the Blender Window

A script builds 194 boxes in a second. You should still build a few with the mouse, so you know what each call stands for. Here you add the four mouldings of one wall, and one crate stack, to the room you built by hand in Week 14. If you did not keep that room, the steps work in an empty scene too: you will just see the pieces floating.

> **Watch out:** Blender's own window treats **Z** as up. This project treats **Y** as up. So as you type these numbers, the pieces will look as if they are tipped onto their side on Blender's grid. That is correct. The export step keeps the axes as you typed them.

### The numbers

Blender's side panel wants a **Location** (the center) and **Dimensions** (the size). The code works in edges. So turn each pair of edges into a center (add them and halve) and a size (take one from the other). This is the arithmetic `slab` does for you.

Take room A's **north** wall, the one with no doorway. Its face is at z = 6.

| Object | From the edges | Location X, Y, Z | Dimensions X, Y, Z |
| ------ | -------------- | ---------------- | ------------------ |
| `BaseN` | x -5.625 to 5.625, y 0 to 0.25, z 5.9375 to 6 | 0, 0.125, 5.96875 | 11.25, 0.25, 0.0625 |
| `WainscotN` | x -5.625 to 5.625, y 0.25 to 1, z 5.96875 to 6 | 0, 0.625, 5.984375 | 11.25, 0.75, 0.03125 |
| `RailN` | x -5.625 to 5.625, y 1 to 1.125, z 5.9375 to 6 | 0, 1.0625, 5.96875 | 11.25, 0.125, 0.0625 |
| `CrownN` | x -5.625 to 5.625, y 3.75 to 4, z 5.875 to 6 | 0, 3.875, 5.9375 | 11.25, 0.25, 0.125 |
| `CrateBig` | x 4 to 5, y 0 to 1, z 4 to 5 | 4.5, 0.5, 4.5 | 1, 1, 1 |
| `CrateSmall` | x 4.25 to 4.75, y 1 to 1.5, z 4.25 to 4.75 | 4.5, 1.25, 4.5 | 0.5, 0.5, 0.5 |

Check one row before you type it. `WainscotN`: the center on Z is (5.96875 + 6) / 2 = 5.984375, and the size is 6 - 5.96875 = 0.03125.

### Step 1: open the room

1. Open Blender. If you saved last week's room as a `.blend` file, open it with **File > Open**. If not, choose **File > New > General**, move the mouse over the 3D view, press **A**, then **X**, and choose **Delete**.

### Step 2: the base

1. Press **Shift+A** and choose **Mesh > Cube**.
2. Press **N** to open the side panel. Click the **Item** tab.
3. Under **Location**, type **X** `0`, **Y** `0.125`, **Z** `5.96875`. Press **Tab** to move from box to box.
4. Under **Dimensions**, type **X** `11.25`, **Y** `0.25`, **Z** `0.0625`.
5. Press **Ctrl+A** and choose **Scale**, to apply the scale.
6. Press **F2**, type `BaseN`, and press **Return**.

The strip is very thin. Scroll to zoom in on the foot of the wall to see it.

### Step 3: the wainscot, the rail and the crown

All four mouldings are the same length and sit at the same X. So copy the base three times and change only what differs.

1. With `BaseN` selected, press **Shift+D** to copy it, then **Esc** at once so the copy stays in place.
2. In the **Item** tab, change **Location Y** to `0.625` and **Location Z** to `5.984375`. Change **Dimensions Y** to `0.75` and **Dimensions Z** to `0.03125`. Press **Ctrl+A** and choose **Scale**. Name it `WainscotN`.
3. Select `BaseN` again. Press **Shift+D**, then **Esc**. Change **Location Y** to `1.0625` and **Dimensions Y** to `0.125`. Apply the scale. Name it `RailN`. The Z numbers stay: the rail is as proud as the base.
4. Select `BaseN` once more. Press **Shift+D**, then **Esc**. Change **Location Y** to `3.875` and **Location Z** to `5.9375`. Change **Dimensions Z** to `0.125`. Apply the scale. Name it `CrownN`.

Press **Numpad 3** (or choose **View > Viewpoint > Right**) to look along the wall from its end. You should see the stepped outline of the section drawing in Part 1, on its side.

### Step 4: the opposite wall

The room you built by hand in Week 14 has a plain far wall too, with its face at z = -6. Its mouldings are the mirror image of the four you just made.

1. Click `BaseN`. Press **Shift+D**, then **Esc**. In the **Item** tab change the **sign** of **Location Z**: `5.96875` becomes `-5.96875`. Name the copy `BaseS`.
2. Do the same for `WainscotN` (`5.984375` becomes `-5.984375`), `RailN` and `CrownN`.

Four signs changed, and the far wall is finished. In the code this is the dictionary line in `moulding`: the `"N"` entry and the `"S"` entry differ only in their signs.

In the real level, room A's south wall has a doorway in it, so `moulding` cuts the three lower strips in two there. By hand you would make each strip 4.125 m long (from 1.5 to 5.625) and place one on each side of the doorway.

### Step 5: the crate stack

1. Press **Shift+A** and choose **Mesh > Cube**. Set **Location** to `4.5`, `0.5`, `4.5` and **Dimensions** to `1`, `1`, `1`. Apply the scale. Name it `CrateBig`.
2. Press **Shift+A** and choose **Mesh > Cube**. Set **Location** to `4.5`, `1.25`, `4.5` and **Dimensions** to `0.5`, `0.5`, `0.5`. Apply the scale. Name it `CrateSmall`.
3. Select both. Press **Shift+D**, then **Esc**. Change the sign of **Location X** on each copy: `4.5` becomes `-4.5`. That is the stack in the next quadrant. Do it twice more, with the sign of Z, and you have all four.

### Step 6: plain colours

1. Click `CrateBig`. In the **Properties** editor on the right, click the **Material** tab (the checkered ball icon).
2. Click **New**. Click the colour bar beside **Base Color** and pick a tan. Name the material `crate`.
3. Click `CrateSmall`. In its **Material** tab, do not click **New**: click the drop-down beside it and choose `crate`. Both crates now share one material.
4. Do the same for the mouldings, with a dark `trim` for the base, rail and crown and a mid grey `wainscot` for the panel.

To see colours in the 3D view, press **Z** and choose **Material Preview**.

### Step 7: export

1. Choose **File > Export > glTF 2.0 (.glb/.gltf)**.
2. On the right of the file window, set **Format** to **glTF Binary (.glb)**.
3. Open **Transform** and **untick +Y Up**.
4. Name the file `finish_mine.glb`, choose the `WEEK015/out` folder, and click **Export glTF 2.0**.

Look at it with the viewer of Part 10: `./viewer out/finish_mine.glb`.

| By hand | In the script |
| ------- | ------------- |
| Work out a center and a size from the edges | `bl.slab(name, x, y, z, material)` |
| Shift+D, then change two heights and two depths | The next row of `MOULDINGS` |
| Shift+D, then change one sign | `for sx in (-1.0, 1.0):` |
| Pick a material from the drop-down | `mat["crate"]` |
| Look hard for flickering faces | `bl.check_coplanar()` |

> **Look deeper:** by hand, nothing stops you typing `5.9375` for the wainscot's Z where you meant `5.984375`. The wainscot would then be as proud as the base and rail, and the framed-panel look would be gone. Would it flicker? Try **Your Turn 6** before you answer.

---

## Part 10: The Viewer in C

You need a program to walk round what Blender made. It is the same small **viewer** as the last two weeks: it loads one `.glb` file and lets you walk. Only its window title and its default file name have changed. It is listed again in full, because each week of this book stands on its own.

It has five files. Two of them, `player.h` and `player.c`, are **unchanged** copies of the finished game's player module in `engine/`. What you need from them is this:

| From `player.h` | What it is |
| --------------- | ---------- |
| `Player` | A struct: `position` (a `Vector3`), `yaw` and `pitch` (the way the player faces, in radians). |
| `player_init(&player)` | Puts the player at (0, 1.7, 0), facing negative Z. That is the middle of room A, with the eye 1.7 m up. |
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
 * Desc: The game as it stands in Week 15: a viewer that loads one model file
 *       and lets the player walk round it, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** The model file to show when none is named on the command line. */
#define GAME_MODEL "out/rooms.glb"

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
 * @param path The glTF file to load, such as "out/rooms.glb".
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
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: game.h
 * Desc: The game as it stands in Week 15: a viewer that loads one model file
 *       and lets the player walk round it, run as one loop.
 * Created: 2026-12-30
 */

```

The file header. Every `.c` and `.h` file in the book starts with one: who wrote it, what file it is, and one line on what it is for.

```c
#ifndef GAME_H
#define GAME_H
```

The **header guard**. The first time this file is included, `GAME_H` is not defined, so the compiler reads on and defines it. If the file is included a second time, `GAME_H` is already defined and everything down to `#endif` is skipped. Without it, including the header twice would declare the struct twice, which is an error.

```c
#include <raylib.h>

#include "player.h"
```

`raylib.h` declares `Model`, `Vector3` and every raylib function. `player.h` declares `Player`. Angle brackets are for library headers; quotes are for your own.

```c
/** The model file to show when none is named on the command line. */
#define GAME_MODEL "out/rooms.glb"
```

A `#define` gives a name to a piece of text. Wherever the compiler sees `GAME_MODEL` it puts `"out/rooms.glb"`. This is the file `build_rooms.py` writes.

```c
/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model model;    // The model file being walked round.
} Game;
```

One struct holds the whole state of the program: a player and a model. A `Model` is raylib's struct for a loaded 3D file: its meshes, its materials, and which material each mesh wears. `typedef` lets you write `Game` and not `struct Game`.

```c
const char *game_model_path(int argc, char *argv[]);
```

A **declaration**: it tells other files that this function exists, what it takes and what it returns. It takes the two values `main` is given and returns a string: the path of the file to load. `const` promises the caller will not change the text.

```c
void game_start(Game *game, const char *path);
void game_run(Game *game);
void game_stop(Game *game);
```

The three steps of every game in this book: start, run, stop. Each takes a **pointer** to the `Game`, so that it works on the one real `Game` in `main` and not on a copy. The comment above each one, with `@brief`, `@param` and `@return`, is its Doxygen comment.

```c
#endif /* GAME_H */
```

The end of the header guard.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 15: a viewer that loads one model file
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
    InitWindow(1600, 900, "C From Zero - Week 15: The Finished Rooms");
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

A `.c` file includes its own header first. That brings in `Game`, `Player`, `Model`, and all of raylib.

```c
const char *game_model_path(int argc, char *argv[])
{
    if (argc > 1) return argv[1];
    return GAME_MODEL;
}
```

`argc` counts the words on the command line. `argv` holds them. `argv[0]` is always the program itself, so a file name, if there is one, is `argv[1]`. If you typed `./viewer out/zfight.glb`, `argc` is 2 and this returns `"out/zfight.glb"`. If you typed just `./viewer`, `argc` is 1 and it returns the default. Without the `if`, running `./viewer` alone would read `argv[1]`, which is not a file name at all.

```c
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 15: The Finished Rooms");
    SetTargetFPS(60);
    DisableCursor();
}
```

`static` means only this file can call the function. `SetConfigFlags(FLAG_MSAA_4X_HINT)` asks for smoothed edges, and must come before the window opens. `InitWindow` opens a window 1600 pixels wide and 900 tall, with a title. `SetTargetFPS(60)` holds the loop to sixty frames a second. `DisableCursor` hides the mouse arrow and keeps the mouse inside the window, so it can aim the view.

```c
static void game_reset(Game *game)
{
    player_init(&game->player);
}
```

Put the player at the start. `game->player` is the `player` field of the struct `game` points to, and `&` gives its address, because `player_init` wants a pointer.

```c
static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
}
```

Turn, then walk. `dt` is the time since the last frame, in seconds, so the speed is the same on a fast Mac and a slow one. Nothing stops the player yet: you can walk straight through a wall or a crate. The table `print_solids` printed is the cure, and Week 19 uses it.

```c
static void game_update(Game *game, float dt)
{
    game_move(game, dt);
}
```

One frame of game logic. It is one line today. Later weeks add doors, drones and shooting here, and this function is where they go.

```c
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    DrawModel(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    DrawModelWires(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, BLACK);
    EndMode3D();
}
```

`BeginMode3D(camera)` switches to drawing in 3D, seen through the camera. `DrawModel` draws every mesh of the model as filled triangles. Its arguments are the model, where to put it (the origin, so every box lands at the coordinates Blender gave it), a scale of 1, and a tint of `WHITE`, which leaves the colours alone.

`DrawModelWires` draws the same model again as thin lines along the edges of its triangles, in black. There is no lighting yet, so every face of a crate is exactly the same tan. Without the lines a crate would be a flat tan blob. The lines show you its shape. Each rectangle is drawn as two triangles, which is why you see a diagonal line across each face.

`EndMode3D` goes back to flat drawing.

```c
static void game_hud(Game *game)
{
    Vector3 p = game->player.position;
    DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);
    DrawText(TextFormat("x %.2f   z %.2f", p.x, p.z), 20, 44, 18, GRAY);
}
```

Two lines of text on top of the 3D view. The first is a reminder of the keys. The second prints where you are standing. `TextFormat` works like `printf` but hands back the string, and `%.2f` prints a float with two decimals. This line is your ruler: walk up to a crate and read off its place.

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

One whole picture. Build the camera from the player. `BeginDrawing` starts a frame. `ClearBackground` wipes the last frame to a near-black blue, and also wipes the depth buffer of Part 5, so each frame's depth test starts fresh. Then the 3D scene, then the text on top, then `EndDrawing` shows the finished frame.

```c
static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}
```

One frame: update, then draw. `GetFrameTime` returns the seconds the last frame took.

```c
void game_start(Game *game, const char *path)
{
    game_open_window();
    game->model = LoadModel(path);
    game_reset(game);
}
```

The first public function, so it has no `static`. Its Doxygen comment is in `game.h`. The order matters: the window must be open **before** `LoadModel`, because loading a model sends its triangles to the graphics card, and there is no graphics card to talk to until a window exists.

```c
void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}
```

The game loop. `WindowShouldClose` is true once you press Esc or close the window. `!` means "not". So: while the window should not close, run a frame.

```c
void game_stop(Game *game)
{
    UnloadModel(game->model);
    CloseWindow();
}
```

Give back what was taken, in reverse order: free the model, then close the window.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 15 viewer: pick the model file, open the game,
 *       run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 15 viewer: walk round a model file.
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
{
    Game game;
```

`main` takes the command line as `argc` and `argv`. `Game game;` makes the one `Game` of the program.

```c
    game_start(&game, game_model_path(argc, argv));
```

The inner call runs first: it picks the file. Its answer is passed straight in as `game_start`'s second argument.

```c
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

Run until the window closes, clean up, and return 0 to say all went well. `main` is five lines, and it reads like a sentence: start, run, stop.

---

## Part 11: The Build Files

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
| The banner | Says what the file is, what `make` and `make clean` do, and who wrote it. Lines that start with `#` are comments. |
| `PROGRAM := viewer` | The name of the program to build. `:=` sets a variable. |
| `CC := cc` and `CFLAGS := ...` | The compiler, and its flags: the C17 standard, all the usual warnings, and `-I../lib/include`, which says where `raylib.h` is. |
| `RAYLIB := ../lib/libraylib.a` | The raylib library itself, already compiled. |
| `FRAMEWORKS := ...` | The parts of macOS that raylib needs for windows, sound and graphics. The `\` carries the line on. |
| `SOURCES := ...` and `HEADERS := ...` | The three C files to compile, and the two headers they share. |
| `all: $(PROGRAM)` | The first rule is the one plain `make` runs. It says: to make `all`, make `viewer`. |
| `$(PROGRAM): $(SOURCES) $(HEADERS)` | `viewer` depends on every source and header. Change any of them and `make` rebuilds it. |
| `$(CC) $(CFLAGS) ... -o $@` | The command that does it. It must start with a tab. `$@` stands for the rule's target, `viewer`. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the program. |
| `.PHONY: all clean` | Tells `make` that `all` and `clean` are names of jobs, not of files. |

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
| `#!/bin/bash` | The shebang: run this file with bash. |
| The banner | The same kind of header as the `Makefile`. |
| `set -euo pipefail` | Stop at the first command that fails, and treat an unset variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in, and step into it. So the script works whichever folder you call it from. |
| `SOURCES="..."` and `FRAMEWORKS="..."` | The same lists as in the `Makefile`. |
| `cc -std=c17 ... -o viewer` | The same compile-and-link command. |
| `echo "Built: viewer"` | Says it worked. |
| `if [ "${1:-}" = "run" ]; then ./viewer; fi` | If you typed `./build.sh run`, start the viewer. `${1:-}` is the first word after the script's name, or nothing. |

---

## Part 12: Build and Run It

### Step 1: finish the rooms

From the `WEEK015` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_rooms.py
```

`--background` keeps Blender's window shut.

> **Stop and predict:** the shell was 33 boxes. Each room's finish is 30 and the furniture is 41. What will the check print for the finished rooms? And how many rows will the collision table have?

Blender prints a great many lines of its own, about exporting and rendering. Among them, in this order, are these. The start of each folder path is different on every Mac, so it is cut here to `...`:

```
coplanar check: 3 boxes, 3 visible coplanar pairs
caught on purpose: Z-FIGHT: CrateA / CrateB axis 1 at 1.0; CrateA / CrateB axis 2 at 1.0; CrateA / CrateB axis 2 at 0.0
wrote .../CFZME/WEEK015/out/zfight.glb
coplanar check: 194 boxes, 0 visible coplanar pairs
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
wrote .../CFZME/WEEK015/out/rooms.glb
figure 1: stage 1, 3 boxes hidden
rendered .../CFZME/WEEK015/img/WEEK015-FIG01.png
figure 2: stage 2, 19 boxes hidden
rendered .../CFZME/WEEK015/img/WEEK015-FIG02.png
figure 3: stage 3, 26 boxes hidden
rendered .../CFZME/WEEK015/img/WEEK015-FIG03.png
figure 4: stage 4, 26 boxes hidden
rendered .../CFZME/WEEK015/img/WEEK015-FIG04.png
figure 5: stage 4, 26 boxes hidden
rendered .../CFZME/WEEK015/img/WEEK015-FIG05.png
```

| Lines | What they prove |
| ----- | --------------- |
| `3 boxes, 3 visible coplanar pairs` and `caught on purpose: Z-FIGHT: ...` | The check can fail, and it names the two boxes, the axis and the plane. |
| `194 boxes, 0 visible coplanar pairs` | 33 + 4 × 30 + 41 = 194, and not one pair can flicker. |
| The 31 rows | 11 for the walls, 16 crates, 3 pedestals and the exit pillar. |
| `figure 1: ... 3 boxes hidden` | In the bare shell the cutaway hides only the ceiling and two walls. |
| `figure 2: ... 19 boxes hidden` | With mouldings there are 16 more: the 4 mouldings of room A's north and west walls, and of room B's west wall and room D's north wall, which lie in the same two strips. |
| `figure 3: ... 26 boxes hidden` | Seven more: the corner pilasters that stand in those strips. |

Read the crate rows against the picture in Part 4. The first four are room A: (-5, -5) to (-4, -4) is the stack centered on (-4.5, -4.5), and so on round the room. The next four are room B, 12.5 m further along -Z.

> **Try it:** open `engine/world.c` and find the table `WORLD_BOXES`. Compare its rows with the 31 above. The numbers are the same, row for row. Only the comments were tidied by hand. That table is this printout.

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

> **Stop and predict:** Blender made 194 boxes and 8 materials. How many meshes and how many materials will raylib say it found?

raylib prints a long log in the Terminal as it starts. These are the lines about your file:

```
INFO: FILEIO: [out/rooms.glb] File loaded successfully
INFO: MODEL: [out/rooms.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 194
INFO:     > Materials count: 8 (+1 default)
```

| Line | What it proves |
| ---- | -------------- |
| `[out/rooms.glb] File loaded successfully` | `game_model_path` returned the default, and the file was found from the folder you ran in. |
| `Meshes count: 194` | Each Blender box became one **mesh**: a set of corner points and the triangles between them. The number the check printed and the number raylib counted agree. |
| `Materials count: 8 (+1 default)` | The eight keys of `COLORS`. raylib always keeps one plain white material of its own as well. |

Now walk:

1. You start in the middle of room A, facing the doorway to room B. The pedestal is right in front of you.
2. Hold **W** and walk straight through the pedestal. Nothing is solid yet.
3. Turn with the mouse and look along a wall. Find the base, the wainscot panel, the rail and, high up, the crown.
4. Walk to a corner and look at how the mouldings stop against the pilaster.
5. Look up. Find the two beams and the lamp. Follow a beam to the wall and see it pass through the crown.
6. Walk up to a crate stack until the text at the top left reads about `x 4.50   z 3.00`. You are 1 m from the big crate's near face.

### Step 4: look at the fight

```
./viewer out/zfight.glb
```

You start at x = 0, z = 0, which is one corner of the orange crate, facing away from it. Hold **W** for a second to step clear, then turn right round. Walk round the crates slowly and watch the strip where they overlap. From some places it is clean. From others it breaks into blocks that crawl as you move. Press **Esc** when you have seen it.

### Step 5: clean up

```
make clean
```

This deletes the `viewer` program. The `out` folder can stay: the next run of the script writes it again.

---

## Part 13: Watch It Run

These three pictures were taken in this week's `viewer`, showing `out/rooms.glb`. The colours are flat because nothing lights the rooms yet. The thin black lines are the triangle edges that `DrawModelWires` draws.

![The start view of room A: beams overhead, crates left and right, a pedestal in front of a dark cased doorway.](img/WEEK015-FIG08.png)

**Figure 8.** Where you start, at x = 0, z = 0. Look for:

- The pedestal straight ahead: a dark cap and foot with the pale shaft between them, narrower than both.
- The dark casing of the doorway behind it, and through it room B, with its own pedestal and its lamp.
- A crate stack at each side, a small crate centered on a big one.
- A pale pilaster in each far corner, floor to ceiling. The dark base, the grey wainscot and the dark rail all stop against it.
- The crown across the top of the far wall, running above the doorway without a break, and the two beams coming toward you overhead.

![A close view along the foot of a wall: a dark base, a grey panel, a dark rail, a pale pilaster and a crate stack.](img/WEEK015-FIG09.png)

**Figure 9.** Crouched view along room A's south wall, from x = 2.00, z = -5.10, looking toward the corner. Look for:

- The three lower mouldings as three bands: the dark base at the bottom, the wide grey wainscot, and the dark rail above it.
- The step at the bottom edge of the picture, where the base stands out further than the panel above it. That is the 1/32 m ledge.
- The pale pilaster in the corner. The mouldings on this wall end at its side. The mouldings of the next wall begin on its other side.
- The crate stack on the right, with the gap between it and the wall that you could walk through.

![Looking up at the ceiling: a cream square lamp inside a dark rim, with two dark beams and the crown round the walls.](img/WEEK015-FIG10.png)

**Figure 10.** Looking up from x = -1.50, z = 4.00. Look for:

- The lamp: a cream panel inside a dark rim. The panel hangs lower than the rim, so you can see its near edge.
- The two beams running to the far wall, and the crown running round the top of the walls.
- Where each beam meets the far wall, it passes through the crown and hangs below it. No flicker: the two undersides are at different heights.
- The lamp is cream here, not black as in Figure 5. The ceiling is in place, so the tops of the lamp and rim are hidden, as `covered` promised.

---

## Your Turn

Every exercise changes only files in `WEEK015`. Never edit `engine/`. To try a change to the level, add lines to `main` in `build_rooms.py`, between `build_stage(4, mat)` and `bl.check_coplanar()`.

**1. Easy: find the fight.** Run `./viewer out/zfight.glb`. Find one place where the overlap strip looks clean and one where it is broken. Write down the `x` and `z` the viewer shows for each.

**2. Easy: red crates.** In `COLORS`, change the `"crate"` colour to a bright red. Run the script and the viewer. Which line of which engine function made every crate change at once?

**3. Medium: a plaque.** Add a flat panel to room A's north wall:

```python
    bl.slab("Plaque", (-1.0, 1.0), (1.5, 2.5), (5.875, 6.0), mat["trim"])
```

Its back face is at z = 6.0, the same plane as the wall's face. Predict what the check prints. Then run it.

**4. Medium: a shelf.** Replace the plaque with a shelf at the height of the rail:

```python
    bl.slab("Shelf", (-1.0, 1.0), (1.0, 1.125), (5.75, 6.0), mat["trim"])
```

Predict, then run. Read the error: which box does the shelf fight, and on which faces? Then change the shelf's Y range so it sits on top of the rail, and run the check again.

**5. Hard: a third beam.** Add a beam to room A that is only as deep as the crown:

```python
    bl.slab("R0BeamMine", (1.375, 1.625), (3.75, 4.0), (-6.0, 6.0), mat["trim"])
```

Predict how many pairs the check reports and name them. Then fix it the way the engine's beams are fixed.

**6. Hard: equal prouds.** At the top of `main`, before anything is built, make every moulding 1/16 m proud:

```python
    bl.MOULDINGS = tuple((n, y, 0.0625, k) for n, y, _, k in bl.MOULDINGS)
```

The base, wainscot and rail now have their front faces in one plane. Predict what the check prints. Run it. Explain the answer with the three tests of Part 5.

**7. Game: one more stack.** Add a crate stack in room D with `bl.crate_stack("Mine", 12.5, -3.0, mat["crate"])`. Run the script. What new row does the collision table print, and where in the table is it? Then move your stack to `(5.125, 5.125)` and read what the check says.

---

## Review

1. Name the four mouldings from the floor up, and give the height each one starts at.
2. What does "proud" mean? Which moulding stands proudest, and by how much?
3. In `moulding`, what does the line `doors = side_doors(cx, cz, side) if y[0] < DOOR_H else ()` decide, and which moulding does it treat differently?
4. In `room_finish`, the beam line runs twice but the pilaster line runs four times. What in the code decides that?
5. What is a depth buffer, and what question does it answer for each pixel?
6. State the three tests two faces must pass to z-fight.
7. The small crate sits on the big crate, face to face at y = 1.0. Why is that not a z-fight?
8. What does `covered` look for, and which box excuses the tops of the beams and crowns?
9. Why is it safe for `check_coplanar` to compare two floats with `==`?
10. What is the difference between the lists `BOXES` and `SOLIDS`? Give one thing that is in each but not in the other.

The answers are at the end of the book.

---

## Key Takeaways

1. A finished wall is a bare wall plus four strips: base, wainscot, rail and crown. Each is one box per run of wall.
2. Put what varies in a table and what is the same in a function. `MOULDINGS` is four rows; `moulding` is the one function.
3. A moulding below the casing stops at each doorway. One above it runs straight across. One comparison, `y[0] < DOOR_H`, decides.
4. Two loops over `(-1.0, 1.0)` copy one corner into all four, and the room comes out symmetric for free.
5. In Python the indent decides which loop a line is in. It is part of the program.
6. The depth buffer keeps, for each pixel, the distance of the nearest thing drawn. Two faces at the same distance leave it with nothing to choose by.
7. Faces z-fight when they share a plane, look the same way, and share an area. Remove any one and the fight is gone.
8. Let boxes pass **through** each other, or stop **against** each other. Never let two of them end in the same visible plane.
9. You cannot find z-fighting by looking, because it hides from some viewpoints. Check every pair in code, and refuse to export if any pair fails.
10. A coplanar pair is harmless only while something covers it. Take the cover away and it shows.
11. What you see (`BOXES`) and what you bump into (`SOLIDS`) are two lists, written by the same calls, so they cannot disagree.
12. Binary fractions are what make `==` on floats trustworthy here.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Axis-aligned** | Having every face square to the X, Y and Z axes. |
| **Base** | The moulding along the foot of a wall; a baseboard. |
| **Beam** | A long bar under a ceiling. |
| **Binary fraction** | A whole number of halves, quarters, eighths and so on, which a computer stores exactly. |
| **Buffer** | A block of memory that holds data for a while. |
| **Constant** | A value set once and never changed; written in capitals. |
| **Coplanar** | Lying in the same flat plane. |
| **Crate stack** | A 1 m crate with a 0.5 m crate centered on top. |
| **Crown** | The moulding where a wall meets the ceiling. |
| **Data-driven** | Code in which a table says what to build and one function says how. |
| **Declaration** | A line that says a function exists, what it takes and what it returns. |
| **Depth buffer** | One number for each pixel: the distance of the nearest thing drawn there so far. |
| **Dictionary** | A Python table that looks values up by a key. |
| **Dictionary comprehension** | One line that builds a dictionary with a `for` inside curly brackets. |
| **Docstring** | The description in triple quotes at the top of a Python file or function. |
| **f-string** | A Python string starting `f"` that puts values into the text at `{name}`. |
| **Header guard** | The `#ifndef` / `#define` / `#endif` lines that stop a header being read twice. |
| **Indent** | The spaces at the start of a line; in Python they decide which block the line is in. |
| **List** | A row of Python values in square brackets that can grow. |
| **Matte** | Dull, not shiny. |
| **Mesh** | A set of corner points and the triangles between them. |
| **Moulding** | A long strip fixed along a wall. |
| **Pedestal** | A low stand for something to be shown on. |
| **Pilaster** | A square column standing against a wall or in a corner. |
| **Pixel** | One dot of the screen. |
| **Plane** | A flat sheet that goes on for ever, such as "everything at y = 1". |
| **Plinth** | Another word for a pedestal. |
| **Pointer** | A value that says where another value lives in memory. |
| **Proof** | A check of every case, not a sample of them. |
| **Prop** | An object the game draws and moves on its own, not part of the level model. |
| **Proud** | Standing out past the face of something else. |
| **Quadrant** | One quarter of a room, cut by its two center lines. |
| **Rail** | The strip along the top of a wainscot; a chair rail. |
| **Raw string** | A Python string starting `r"` in which a backslash is just a backslash. |
| **Record** | One entry in a list, holding the facts about one thing. |
| **Shebang** | The first line of a script, starting `#!`, that names the program to run it. |
| **Shell** | The bare level: floor, ceiling, walls and doorways. |
| **Sign** | A value of -1 or +1 used to mirror a distance. |
| **Solid** | A rectangle of floor that nothing may walk into. |
| **Symmetric** | The same on both sides of a center line. |
| **Tuple** | A row of Python values in round brackets that cannot be changed. |
| **Type hint** | A note after a name saying what kind of value it holds. |
| **Unpack** | To split a row into separate names in one step. |
| **Viewer** | The small program that loads one model file and lets you walk round it. |
| **Wainscot** | A panel covering the lower part of a wall. |
| **Z-fighting** | The flicker when two faces lie in one plane, look the same way and overlap. |

---

Next: [Week 15a — Every Line and Every Step in LLDB](WEEK015a.md).
