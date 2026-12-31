# Week 21: Pieces to Collect: A Gear, a Pedestal and an Inventory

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

- Model a **gear** in Blender from two cylinders and eight small boxes, and place the teeth on a circle with cosine and sine
- Explain why a cylinder keeps the UV layout Blender gives it, while a box gets the level's projected one
- Build the gear two ways: with the script `build_item`, and by hand in the Blender window
- Say why the three pedestals in the level and the three pieces in C must share the same numbers
- Describe a piece in C with a two-field `struct`, and collect it by walking close to it
- Keep an **inventory** with no counter at all, by counting the `taken` flags when you need the number
- Spin a model with one line, using the clock and not the frame count
- Show the count on the HUD as `Pieces: 1 / 3`

This week belongs to **Chapter 21: Pieces and inventory** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 20

Last week you filled the four doorways with sliding doors.

- A `Door` is four values: `center`, `along_x`, `open` and `target`.
- Pressing E calls `door_toggle_near`. It finds the nearest door in reach with a **nearest search** and flips its `target`. It does not move the door.
- Every frame `doors_update` moves `open` a fraction of the way toward `target`. That is **easing**.
- `doors_collide` makes a door solid while `open` is less than 0.5. A shut door is one more box for `box_push`.
- One model, `door.glb`, is drawn four times with `DrawModelEx`, turned 90 degrees where the wall runs along Z.

```
   press E            every frame                 every frame
      |                    |                           |
      v                    v                           v
  target = 1   -->   open creeps toward 1   -->   slab drawn at
  (one line)         (door_step)                  center + open * 2.5
```

You can now walk through all four rooms. But there is nothing to **do** in them. This week you give the player a job: three gold gears stand on three pedestals, and the player must collect them all. The door code is your pattern. A piece, like a door, is a model, a small state and a rule. It is simpler than a door, because a piece never moves.

---

## Part 1: What a Piece Needs

### What is a pickup?

A **pickup** is an object in a game that the player collects by touching it or walking close to it. Coins, keys and health packs are all pickups. In this game the pickups are gears, and the book calls each one a **piece**.

A piece is three things, just as a door was:

| Thing | What it is | Where it lives |
| ----- | ---------- | -------------- |
| A **model** | The gold gear you see | `engine/assets/item.glb`, built in Blender |
| A **state** | Two values: where it is, and whether it is taken | The `Item` struct in `item.h` |
| A **rule** | Walk close and it is yours | `items_collect` in `item.c` |

### What is an inventory?

An **inventory** is the set of things the player is carrying. In a big game it might be a bag with fifty slots. In this game it is one number: how many pieces you hold. The HUD shows it like this:

```
   Pieces: 1 / 3
```

Here is the surprise of the week. The game has **no variable** that holds that number. Each piece remembers one thing, `taken`, which is 0 or 1. When the game needs the count, it adds up the `taken` flags. A **flag** is a value that is only ever 0 (no) or 1 (yes).

```
   +--------- items[0] ---------+   +--------- items[1] ---------+   +--------- items[2] ---------+
   |  pos    (0, 1.25, -3)      |   |  pos    (0, 1.25, -12.5)   |   |  pos    (12.5, 1.25, 0)    |
   |  taken  1                  |   |  taken  0                  |   |  taken  0                  |
   +----------------------------+   +----------------------------+   +----------------------------+
                 |                                |                                |
                 +---------------- 1 + 0 + 0 = 1 ---------------------------------+
                                          |
                                          v
                                    Pieces: 1 / 3
```

Why not keep a counter and add 1 to it at each pickup? Because then the same fact would be stored in two places: in the flags and in the counter. Two copies of one fact can disagree. If a later week adds a way to put a piece back, and someone forgets to subtract 1, the HUD lies. With one copy, there is nothing to get out of step.

### How is a piece different from a door?

| | A door | A piece |
| - | ------ | ------- |
| How you use it | Press E near it | Just walk near it |
| How many states | Every value from 0.0 to 1.0 | Two: waiting or taken |
| Does it move? | Yes, it slides | No. It spins, but its position never changes |
| Is it solid? | Yes, while shut | No. The pedestal under it is solid |
| Can you undo it? | Yes, press E again | No. Taken is taken |

### Where are the three pieces?

Here is the level from above again. Each `*` is a piece on its pedestal.

```
              x = 0             x = 6.25            x = 12.5

          +-----------------+----+-----------------+
          |                 |    |                 |
 z=-12.5  |   Room B   *   door 1     Room C       |
          |                 |    |                 |
          +------door 2-----+----+------door 3-----+   z = -6.25
          |        *        |    |                 |
 z=0      |     Room A     door 0     Room D   *   |
          |    (you start)  |    |                 |
          +-----------------+----+-----------------+
```

| Piece | Position (x, y, z) | Room | Why there |
| ----- | ------------------ | ---- | --------- |
| 0 | (0, 1.25, -3) | A | Three meters in front of where you start. You cannot miss it. |
| 1 | (0, 1.25, -12.5) | B | The exact middle of room B. |
| 2 | (12.5, 1.25, 0) | D | The exact middle of room D. |

The piece in room A is **not** in the middle of the room, because you start in the middle of room A. Room C has no piece. Its middle is kept for something you build next week.

The first piece is a lesson for the player. They see it at once, walk into it, and the count goes up. Now they know what the game wants. The other two are behind doors, so they must use what they learned last week to reach them.

---

## Part 2: The Pedestals You Already Built

### What is a pedestal?

A **pedestal** is a short stand that holds something up to be looked at. The code also calls it a **plinth**, which is another word for the same thing. You built three of them with the level in Week 15. They have stood empty ever since. This week you put something over each one.

Here is the function again, from `engine/build_level.py`:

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

### Breaking Down the Code

```python
def pedestal(name: str, x: float, z: float, mat: dict[str, bpy.types.Material]) -> None:
```

The function takes a name, the center of the pedestal on the floor as `x` and `z`, and the dictionary of the level's materials. It hands nothing back. There is no `y` parameter, because every pedestal stands on the floor.

```python
    slab(name + "Foot", (x - 0.5, x + 0.5), (0.0, 0.125), (z - 0.5, z + 0.5), mat["trim"])
```

`slab` adds a box from its low and high edge on each axis: first the X pair, then the Y pair (height), then the Z pair. The foot runs half a meter each side of the center, so it is 1 m square. It runs from the floor (0.0) up to 0.125 m. It uses the dark steel `trim` material.

```python
    slab(name + "Shaft", (x - 0.375, x + 0.375), (0.125, 0.625), (z - 0.375, z + 0.375), mat["stone"])
```

The shaft is narrower: 0.75 m square. It starts where the foot ends (0.125) and rises to 0.625. It uses the `stone` material.

```python
    slab(name + "Cap", (x - 0.5, x + 0.5), (0.625, 0.75), (z - 0.5, z + 0.5), mat["trim"])
```

The cap is 1 m square again, from 0.625 up to 0.75. So the top of every pedestal is exactly 0.75 m above the floor.

```python
    solid("pedestal", (x - 0.5, x + 0.5), (z - 0.5, z + 0.5))
```

`solid` writes down a floor rectangle that the player cannot enter: the 1 m square of the foot and cap. The level build prints every such rectangle as a line of C, and those lines are the table `WORLD_BOXES` in `world.c`. Without this line you could walk straight through the stone.

```
   side view of one pedestal (meters)

   0.75   +-------------------+
          |        cap        |    1.0 wide
   0.625  +--+-------------+--+
             |             |
             |    shaft    |       0.75 wide
             |             |
   0.125  +--+-------------+--+
          |       foot        |    1.0 wide
   0      +-------------------+
         -0.5      0        0.5
```

### Where do the three pedestals stand?

One line near the top of `build_level.py` says where:

```python
PEDESTALS: tuple[tuple[float, float], ...] = ((0.0, -3.0), (0.0, -PITCH), (PITCH, 0.0))
```

`PEDESTALS` is a list of three (x, z) pairs. `PITCH` is the distance from one room's center to the next: the 12 m room plus the 0.5 m wall, which is 12.5. So the three pedestals are at (0, -3), (0, -12.5) and (12.5, 0).

`build_furniture` then calls `pedestal` once for each pair:

```python
    for i, (x, z) in enumerate(PEDESTALS):
        pedestal(f"Pedestal{i}", x, z, mat)
```

`enumerate` hands out a counter with each item, so `i` is 0, 1, 2 and the pedestals are named `Pedestal0`, `Pedestal1` and `Pedestal2`.

### Three tables that must agree

The same three places are now written down **three times**, in two languages:

| Table | File | What it holds | Used for |
| ----- | ---- | ------------- | -------- |
| `PEDESTALS` | `engine/build_level.py` | (x, z) of each pedestal | Building the stone you see |
| `WORLD_BOXES` | `world.c` | A 1 m square round each (x, z) | Stopping the player |
| `ITEM_START` | `item.c` | (x, y, z) of each piece | Drawing and collecting the gear |

Put them side by side:

| Pedestal in `PEDESTALS` | Row in `WORLD_BOXES` | Row in `ITEM_START` |
| ----------------------- | -------------------- | ------------------- |
| (0.0, -3.0) | `{ -0.5f, -3.5f, 0.5f, -2.5f }` | `{ 0.0f, 1.25f, -3.0f }` |
| (0.0, -12.5) | `{ -0.5f, -13.0f, 0.5f, -12.0f }` | `{ 0.0f, 1.25f, -12.5f }` |
| (12.5, 0.0) | `{ 12.0f, -0.5f, 13.0f, 0.5f }` | `{ 12.5f, 1.25f, 0.0f }` |

The X and the Z of every piece are the X and the Z of a pedestal. That is the only thing that puts a gear over a stand. The C code never asks Blender where the pedestals are. It just holds the same numbers.

> **Watch out:** if you move a pedestal in `build_level.py` and forget `item.c`, the gear will float over bare floor and the empty pedestal will stand somewhere else. Nothing will warn you. When one fact is written in two files, changing it is a two-file job.

### How high does the gear float?

Every piece has a Y of 1.25. That is the height of the gear's **center**. The gear reaches 0.35 m from its center to the tip of a tooth, as you will see in Part 3.

```
   1.70   - - - - - - - - - - -   your eye

   1.60          +---+            top of the gear      1.25 + 0.35
   1.25        (  gear  )         center of the gear   the Y in ITEM_START
   0.90          +---+            bottom of the gear   1.25 - 0.35
                                  a gap of 0.15 m
   0.75   +-------------------+   top of the pedestal
          |     pedestal      |
   0      +-------------------+   floor
```

| Height | Value | How you get it |
| ------ | ----- | -------------- |
| Top of the pedestal | 0.75 m | The high Y of the cap |
| Bottom of the gear | 0.90 m | 1.25 - 0.35 |
| The gap between them | 0.15 m | 0.90 - 0.75 |
| Center of the gear | 1.25 m | The Y of every row of `ITEM_START` |
| Your eye | 1.70 m | `PLAYER_EYE` |

The gear does not touch the pedestal. It **floats** 15 cm over it. A floating, turning object says "take me" in a way that an object lying on a table does not. And its center is 45 cm below your eye, so you look slightly down at it, which shows it off well.

---

## Part 3: The Gear Model in Blender

### The ten parts

The gear is two cylinders and eight boxes:

| Part | Shape | Size | Material | What it is |
| ---- | ----- | ---- | -------- | ---------- |
| `GearRim` | Cylinder | Radius 0.26, 0.1 thick | `gear` (gold) | The flat wheel |
| `GearHub` | Cylinder | Radius 0.1, 0.16 thick | `trim` (dark steel) | The boss in the middle |
| `Tooth0` to `Tooth7` | Box | 0.1 × 0.1 × 0.12 | `gear` (gold) | The eight teeth |

A **cylinder** is the shape of a tin can: two round flat ends joined by a curved side. Its **radius** is the distance from the middle of a round end to its edge. Its **depth** is the distance between the two ends. A cylinder with a large radius and a small depth is a disc, like a coin. That is what the rim is.

### Which way does the gear face?

Remember that in this project **Y is up**. The gear's flat faces look along Z. So the gear stands on its edge, like a wheel on a car or a coin stood up on a table.

```
   front view (looking along Z)           side view (looking along X)

              Y                                   Y
              |                                   |
          +-------+                              +-+
         /    _    \                             | |
        |    (_)    |  --- X                     |#|  --- Z      # = the hub,
         \         /                             | |              sticking out
          +-------+                              +-+              of both faces

      0.7 m across                           0.1 m thick
```

This matters for the spin. The game turns the gear about the upright Y axis. A wheel standing on its edge and turned about an upright axis shows you its face, then its thin edge, then its other face. It looks like a coin spinning on a table. If the gear lay flat instead, a turn about Y would hardly show: you would see the same top face going round.

### Three thicknesses, no shared plane

Look at the gear from above. Each part has its own thickness along Z:

```
   top view, cut through the middle (not to scale)

                     hub  0.16 thick
                    +----+
     +--+           |    |           +--+        teeth  0.12 thick
     |  |-----------|    |-----------|  |
     |  |           |    |           |  |        rim    0.1 thick
     |  |-----------|    |-----------|  |
     +--+           |    |           +--+
                    +----+
     <------------- 0.7 m ------------->
```

| Part | Front and back faces at Z = | Shared with another part? |
| ---- | --------------------------- | ------------------------- |
| Rim | ±0.05 | No |
| Teeth | ±0.06 | No |
| Hub | ±0.08 | No |

This is the rule you learned last week: never let two faces lie in the same plane, or they flicker with **z-fighting**. The hub passes right **through** the rim and comes out 3 cm on each face. Each tooth is 1 cm thicker than the rim on each face. One hub and one set of teeth finish both faces of the gear at once.

### Teeth on a circle

The eight teeth sit on a circle of radius 0.3 m, evenly spaced. How do you find eight evenly spaced points on a circle? With **cosine** and **sine**, the two functions you met when the player learned to turn.

For an angle `a` and a radius `r`, the point on the circle is:

```
   x = r * cos(a)
   y = r * sin(a)

                 90 degrees
                  (0, 0.3)
                     *
          135     .  |  .     45
        (-0.21,     |     (0.21,
          0.21) *   |   *  0.21)
               .    |    .
   180  *-----------+-----------*  0 degrees
   (-0.3, 0)        |        (0.3, 0)
               .    |    .
              *     |     *
          225     . | .     315
                     *
                 270 degrees
                 (0, -0.3)
```

A full circle is 360 degrees. Eight teeth share it, so they are 360 / 8 = 45 degrees apart:

| Tooth | Angle | x = 0.3 × cos | y = 0.3 × sin |
| ----- | ----- | ------------- | ------------- |
| 0 | 0° | 0.3 | 0.0 |
| 1 | 45° | 0.2121 | 0.2121 |
| 2 | 90° | 0.0 | 0.3 |
| 3 | 135° | -0.2121 | 0.2121 |
| 4 | 180° | -0.3 | 0.0 |
| 5 | 225° | -0.2121 | -0.2121 |
| 6 | 270° | 0.0 | -0.3 |
| 7 | 315° | 0.2121 | -0.2121 |

Each tooth is a box 0.1 m square, centered on its point. Take tooth 0, at x = 0.3. It runs from x = 0.25 to x = 0.35. The rim's edge is at 0.26. So the tooth's inner 1 cm is **sunk into** the rim, and its outer 9 cm sticks out. No gap, and no face shared with the rim's curved side.

That also gives you the size of the whole gear: from the tip of tooth 4 at x = -0.35 to the tip of tooth 0 at x = 0.35 is 0.7 m.

> **Watch out:** the level and the door use only sizes that are binary fractions, such as 1/8 and 1/32. The gear does not: 0.26, 0.1 and 0.3 are plain decimal numbers. That is fine here. Binary fractions matter when two parts must meet exactly on a shared edge or mirror exactly. The gear's parts overlap on purpose, so nothing has to meet exactly.

### The five figures

The figures below were rendered by the small script `item_figs.py` in this week's folder. It builds the gear one stage at a time.

![A pale disc standing on its edge above a grey floor.](img/WEEK021-FIG01.png)

**Figure 1.** The rim alone, in pale clay. It is one cylinder, 0.52 m across and 0.1 m thick, standing on its edge. Look at its left side: the curved side is made of flat strips. A computer cylinder is not truly round. This one has 24 flat sides.

![The disc with a grey round hub in its middle.](img/WEEK021-FIG02.png)

**Figure 2.** The hub added: the grey cylinder in the middle. It is narrower than the rim and thicker, so it stands out from the rim's face.

![The disc and hub with eight pale cubes spaced round the edge.](img/WEEK021-FIG03.png)

**Figure 3.** The eight teeth added. Each is a small box with its inner part sunk into the rim. Look closely at the four corner teeth: they are **not** turned to point outward. All eight boxes stand square to the axes, like the teeth at the top and the sides. `build_item` places the teeth on a circle but does not rotate them. One of this week's exercises asks you to turn them.

![The finished gear in shiny scratched gold with a dark hub.](img/WEEK021-FIG04.png)

**Figure 4.** The finished gear, built by the real `build_item` with its real materials. The rim and the teeth are scratched gold. The hub is dark steel with a grid of plate lines. The edges are slightly rounded and catch the light.

![The gold gear floating above a pale stone pedestal.](img/WEEK021-FIG05.png)

**Figure 5.** The real gear lifted to a height of 1.25 m over a pedestal. The pedestal here was built by the level's own `pedestal` function, but in plain clay so the gear stands out. You can see the foot, the narrower shaft and the cap, and the gap of air between the cap and the lowest tooth.

---

## Part 4: The Script Line by Line

The gear is built by `build_item` in `engine/build_props.py`. That function is only five lines long, because it stands on helpers. You will read the helpers first, then `build_item`, then the functions that finish and save the model.

### The gold material: `PROP_SETS`

```python
PROP_SETS: dict[str, tuple[str, tuple[float, float, float]]] = {
    "body": ("MetalPlates004", (1.0, 1.0, 1.0)),    # the gun: dark panelled steel
    "plates": ("MetalPlates001", (1.0, 1.0, 1.0)),  # the door slab: riveted steel
    "trim": ("MetalPlates004", (1.0, 1.0, 1.0)),    # dark raised panels and caps
    "motor": ("MetalPlates004", (0.4, 0.4, 0.42)),  # near-black booms and blades
    "shell": ("PaintedMetal004", (1.0, 1.0, 1.0)),  # the drone hull: worn red paint
    "eye": ("PaintedMetal004", (1.0, 1.0, 1.0)),    # red lens, lights and lock plate
    "gear": ("Metal007", (1.0, 1.0, 1.0)),          # gold: the piece and motor bells
    "prop": ("Metal032", (1.0, 1.0, 1.0)),          # brushed steel motors
    "beacon": ("Metal032", (1.0, 1.0, 1.0)),        # the exit column the engine tints
    "wood": ("Wood062", (1.0, 1.0, 1.0)),           # the gun's furniture
}
```

`PROP_SETS` is a dictionary. Each line is one material for the props. The name on the left, such as `"gear"`, is the **key** you look the material up by. On the right are two things in round brackets: the name of a texture set in `engine/textures/`, and a **tint**, which is a colour the texture is multiplied by. A tint of `(1.0, 1.0, 1.0)` is "times one" for red, green and blue, so it changes nothing.

Most of these lines belong to later weeks. This week uses two:

| Key | Texture set | Tint | Used on |
| --- | ----------- | ---- | ------- |
| `"gear"` | `Metal007` | None | The rim and the eight teeth |
| `"trim"` | `MetalPlates004` | None | The hub. The door's panel used it last week. |

`Metal007` is a gold metal with fine scratches. Like every set in this book it is four pictures: a colour map, a roughness map, a metalness map and a normal map. You wired those four into a material in Week 16.

### `prop_materials`

```python
def prop_materials() -> dict[str, bpy.types.Material]:
    """Build every prop material fresh in the current scene.

    Returns:
        A mapping from a short key to its material.
    """
    mats = {}
    for key, (set_name, tint) in PROP_SETS.items():
        mats[key] = bl.make_material(key, set_name, 1.0 if key != "wood" else 0.0)
        if tint != (1.0, 1.0, 1.0):
            bl.tint_material(mats[key], tint)
    return mats
```

### Breaking Down the Code

```python
def prop_materials() -> dict[str, bpy.types.Material]:
```

The function takes nothing and hands back a dictionary from a key to a Blender material. This is the `mats` that `build_door` received last week and `build_item` receives this week.

```python
    mats = {}
```

Start with an empty dictionary.

```python
    for key, (set_name, tint) in PROP_SETS.items():
```

Walk every line of `PROP_SETS`. `.items()` gives each key together with its value. The value is a pair, and the round brackets in `(set_name, tint)` split that pair into two names on the spot. On the `"gear"` line, `key` is `"gear"`, `set_name` is `"Metal007"` and `tint` is `(1.0, 1.0, 1.0)`.

```python
        mats[key] = bl.make_material(key, set_name, 1.0 if key != "wood" else 0.0)
```

`bl.make_material` is the same function that made the level's materials. It takes the material's name, the texture set, and a flat metalness to fall back on if the set has no metalness map. The piece `1.0 if key != "wood" else 0.0` is Python's version of C's `? :`. It reads: "1.0 if the key is not wood, otherwise 0.0". Everything but wood is metal. The new material is stored in the dictionary under its key.

```python
        if tint != (1.0, 1.0, 1.0):
            bl.tint_material(mats[key], tint)
```

If the tint is anything but "times one", bake it into the colour picture. For `"gear"` the tint is "times one", so this step is skipped and the gold keeps its own colour.

```python
    return mats
```

Hand back the full dictionary.

### `add_cyl`

`build_level.py` has `add_box`. The gear needs a cylinder, so `build_props.py` adds one more primitive. A **primitive** is one of the simple ready-made shapes a modelling program gives you to start from: a cube, a cylinder, a ball, a ring.

```python
def add_cyl(
    name: str,
    location: tuple[float, float, float],
    radius: float,
    depth: float,
    material: bpy.types.Material,
    vertical: bool = True,
) -> bpy.types.Object:
    """Add a cylinder, aim its axis up or along Z, and give it a material.

    Args:
        name: The object's name.
        location: The cylinder's center as x, y, z in meters.
        radius: The cylinder's radius in meters.
        depth: The cylinder's length along its axis in meters.
        material: The material to apply.
        vertical: True to stand the axis up along Y, False to leave it along Z.

    Returns:
        The new cylinder object.
    """
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=location, vertices=24)
    cyl = bpy.context.active_object
    cyl.name = name
    if vertical:
        cyl.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    cyl.data.materials.append(material)
    cyl["own_uv"] = True
    return cyl
```

### Breaking Down the Code

```python
def add_cyl(
    name: str,
    location: tuple[float, float, float],
    radius: float,
    depth: float,
    material: bpy.types.Material,
    vertical: bool = True,
) -> bpy.types.Object:
```

Six parameters, one to a line so they are easy to read. The first five are a name, a center, a radius, a depth and a material. The sixth, `vertical`, has `= True` after it. That is a **default value**: if the caller leaves the sixth argument out, it is `True`. `bool` is Python's type for true or false. The function hands back the new Blender object.

```python
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=location, vertices=24)
```

This is the script's version of **Shift+A > Mesh > Cylinder**. `bpy` is Blender's Python module. It makes a cylinder of the given radius and depth, centered on `location`. `vertices=24` asks for 24 points round each end, so the side has 24 flat strips. More points would look rounder and cost more to draw. For a gear half a meter across, 24 is plenty.

A new Blender cylinder always has its **axis** along Blender's Z. The axis is the line through the middle of both round ends.

```python
    cyl = bpy.context.active_object
    cyl.name = name
```

The cylinder just made is the **active object**: the one Blender is working on. The first line gets hold of it. The second gives it the name you asked for, in place of Blender's own `Cylinder`.

```python
    if vertical:
        cyl.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
```

If `vertical` is true, turn the cylinder a quarter turn about X. `math.pi / 2.0` is a quarter turn in **radians**, the angle unit you have used since Week 11: pi radians is half a turn. That swings the axis from Z over to Y, so the cylinder stands **up**, like a pillar. If `vertical` is false, nothing happens and the axis stays along Z.

```
   vertical=True  (axis along Y)           vertical=False  (axis along Z)

            Y                                       Y
            |                                       |
          +---+                                  .-----.
          |   |                                 /       \
          |   |   a pillar                     |    o    |   a wheel
          |   |                                 \       /    facing you
          +---+                                  '-----'
```

The gear is a wheel, so `build_item` passes `vertical=False`.

```python
    cyl.data.materials.append(material)
```

Give the cylinder its material. `cyl.data` is the mesh, and `materials` is its list of materials. `append` adds one to the end of a list.

```python
    cyl["own_uv"] = True
```

This writes a note onto the object. Square brackets on a Blender object set a **custom property**: a named value of your own that travels with the object. The note says "this object already has a good UV layout; leave it alone". You will see who reads the note in a moment. Without this line the gold on the rim would be smeared.

```python
    return cyl
```

Hand the new object back to the caller.

### `add_ring`

The third primitive in the file is a ring.

```python
def add_ring(
    name: str,
    location: tuple[float, float, float],
    major: float,
    minor: float,
    material: bpy.types.Material,
) -> bpy.types.Object:
    """Add a horizontal ring (a torus whose axis stands up along Y).

    Args:
        name: The object's name.
        location: The ring's center as x, y, z in meters.
        major: The radius out to the middle of the ring, in meters.
        minor: The radius of the ring's tube, in meters.
        material: The material to apply.

    Returns:
        The new torus object.
    """
    bpy.ops.mesh.primitive_torus_add(
        location=location, major_radius=major, minor_radius=minor, major_segments=24, minor_segments=8
    )
    ring = bpy.context.active_object
    ring.name = name
    ring.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    ring.data.materials.append(material)
    ring["own_uv"] = True
    return ring
```

### Breaking Down the Code

A **torus** is the shape of a doughnut or a rubber ring: a tube bent round into a circle. It needs **two** radii:

```
   top view of a torus                     cut through the tube

         .---------.
       /    .---.    \                          major
      |    /     \    |               |<------------------->|
      |   |   +   |   |               +                    (o)  <-- minor is the
      |    \     /    |            center                         radius of this
       \    '---'    /             of the ring                    small circle
         '---------'
```

| Lines | What they do |
| ----- | ------------ |
| `def add_ring(name, location, major, minor, material)` | Five parameters. `major` is the distance from the ring's center to the middle of the tube. `minor` is the radius of the tube itself. |
| `bpy.ops.mesh.primitive_torus_add(...)` | The script's version of **Shift+A > Mesh > Torus**. `major_segments=24` puts 24 steps round the ring. `minor_segments=8` puts 8 steps round the tube. |
| `ring = bpy.context.active_object` and `ring.name = name` | Get hold of the new object and name it, exactly as `add_cyl` does. |
| `ring.rotation_euler = (math.pi / 2.0, 0.0, 0.0)` | A quarter turn about X. A new torus lies flat in Blender's X and Y, with its axis along Z. The turn stands that axis up along Y, so the ring lies flat like a hoop on the floor. There is no `vertical` switch: a ring from this function always lies flat. |
| `ring.data.materials.append(material)` | Give it its material. |
| `ring["own_uv"] = True` | The same note as on a cylinder: keep Blender's own UV layout. |
| `return ring` | Hand it back. |

> **Look deeper:** nothing in the finished game calls `add_ring`. The gear does not use it, and neither does any other prop. It is in the file as a tool, ready for you. One of this week's exercises uses it.

### Why round shapes keep their own UVs

A **UV layout** says which part of a flat texture picture goes on which part of a 3D surface. In Week 16 you met the function that lays textures on boxes. It looks straight at each flat face along X, Y or Z and projects the picture onto it, like a slide projector aimed square at a wall. That is perfect for a box, where every face is flat and square to an axis.

A cylinder's side is curved. Project a picture at it from one direction and the middle looks right, but the picture stretches into long streaks where the side curves away:

```
   a projector aimed at a box face          a projector aimed at a curved side

      | | | | | |                               | | | | | |
      v v v v v v                               v v v v v v
     +-----------+                                .-----.
     |  picture  |   even everywhere            /         \     stretched here,
     +-----------+                             |           |    at the two sides
```

Blender already solves this. When it makes a cylinder it also makes a UV layout for it: the curved side is **unwrapped** like the paper label peeled off a tin can, and each round end gets its own circle of the picture. A torus and a ball get sensible layouts too. So for a round primitive the right thing to do is nothing. That is what the note `own_uv` is for. Here are the first lines of `uv_box` in `build_level.py`, which lays out one object:

```python
    mesh = obj.data
    if obj.get("own_uv"):
        return
```

`obj.get("own_uv")` reads the custom property. It gives `True` if `add_cyl` or `add_ring` set it, and nothing at all if no one did. `return` leaves the function at once. So a cylinder walks out with the layout Blender gave it, and a box, which carries no note, goes on to be projected.

| Part of the gear | Made by | Carries `own_uv`? | Its UV layout |
| ---------------- | ------- | ----------------- | ------------- |
| `GearRim`, `GearHub` | `add_cyl` | Yes | Blender's own: side unwrapped, ends as circles |
| `Tooth0` to `Tooth7` | `bl.add_box` | No | Projected, 2 m of surface to one tile |

A tooth is only 0.1 m across, and one tile of texture covers 2 m. So each tooth shows a patch one twentieth of the picture wide. For scratched gold that is fine: every patch looks like gold.

### `build_item`

Now the function itself, in full:

```python
def build_item(mats: dict[str, bpy.types.Material]) -> None:
    """Build the inventory piece: a brass gear that spins as it waits.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    add_cyl("GearRim", (0.0, 0.0, 0.0), 0.26, 0.1, mats["gear"], vertical=False)
    add_cyl("GearHub", (0.0, 0.0, 0.0), 0.1, 0.16, mats["trim"], vertical=False)
    for i in range(8):
        a = i / 8.0 * math.tau
        bl.add_box(f"Tooth{i}", (0.3 * math.cos(a), 0.3 * math.sin(a), 0.0), (0.1, 0.1, 0.12), mats["gear"])
```

### Breaking Down the Code

```python
def build_item(mats: dict[str, bpy.types.Material]) -> None:
```

The same shape as `build_door`: it takes the dictionary of prop materials and hands nothing back. It works by adding objects to the scene.

```python
    """Build the inventory piece: a brass gear that spins as it waits.
```

The docstring. It calls the gear brass. Brass and gold look much alike, and the texture set, `Metal007`, is a gold.

```python
    add_cyl("GearRim", (0.0, 0.0, 0.0), 0.26, 0.1, mats["gear"], vertical=False)
```

The rim: a cylinder named `GearRim`, centered on the origin, radius 0.26, depth 0.1, in the gold material. `vertical=False` leaves its axis along Z, so it is a wheel facing along Z. This line alone gives you Figure 1.

```python
    add_cyl("GearHub", (0.0, 0.0, 0.0), 0.1, 0.16, mats["trim"], vertical=False)
```

The hub: the same center, a smaller radius of 0.1, a larger depth of 0.16, in dark steel. Because it is deeper than the rim, 0.03 m of it shows on each face. Without this line the gear would be a plain gold disc with teeth and nothing for the eye to rest on in the middle.

```python
    for i in range(8):
```

Do the next two lines eight times, with `i` counting 0, 1, 2, 3, 4, 5, 6, 7. `range(8)` gives those eight numbers.

```python
        a = i / 8.0 * math.tau
```

Work out the angle of tooth `i`. `math.tau` is a whole turn in radians: two times pi, about 6.2832. `i / 8.0` is the fraction of a turn: 0, one eighth, two eighths and so on. Multiply them and `a` is the angle in radians. For `i` = 1 it is one eighth of a turn, which is 45 degrees.

```python
        bl.add_box(f"Tooth{i}", (0.3 * math.cos(a), 0.3 * math.sin(a), 0.0), (0.1, 0.1, 0.12), mats["gear"])
```

Add one tooth. Read the four arguments:

| Argument | Value | Meaning |
| -------- | ----- | ------- |
| The name | `f"Tooth{i}"` | An **f-string**: text with a value dropped into the curly brackets. For `i` = 3 it is `Tooth3`. |
| The center | `(0.3 * math.cos(a), 0.3 * math.sin(a), 0.0)` | The point on the circle of radius 0.3 at angle `a`, from the table in Part 3. Z is 0, so every tooth is centered in the rim's thickness. |
| The size | `(0.1, 0.1, 0.12)` | 0.1 wide, 0.1 tall, and 0.12 thick: a little thicker than the rim's 0.1. |
| The material | `mats["gear"]` | The same gold as the rim. |

The circle lies in X and Y because the gear faces along Z. If you wrote the sine into the third slot instead of the second, the teeth would sit in a flat ring on the floor and miss the rim.

> **Stop and predict:** the loop gives the teeth different **places**. Does anything in the line give them different **turns**?

Nothing does. `add_box` makes a box square to the axes, and the line never rotates it. That is why the corner teeth in Figure 3 stand square and do not point outward.

> **Watch out:** `build_door` ends with `bl.check_coplanar()`. `build_item` does not. The check only knows about boxes, and it would not see the two cylinders. Here the three thicknesses (0.1, 0.12 and 0.16) keep the faces apart, and you checked that by hand in Part 3.

### `build_one`: finishing the gear

`build_item` only adds the ten parts. `build_one` does everything round it, for any prop:

```python
def build_one(name: str, builder, bevel: float = bl.BEVEL) -> None:
    """Clear the scene, build one prop, lay out its UVs and export it.

    Args:
        name: The prop's file name without extension.
        builder: The function that models the prop into the empty scene.
        bevel: How wide to round the prop's edges, in meters.

    Returns:
        None.
    """
    bl.clear_scene()
    builder(prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    export_glb(name)
```

### Breaking Down the Code

```python
def build_one(name: str, builder, bevel: float = bl.BEVEL) -> None:
```

Three parameters. `name` is the file's name without its ending, such as `"item"`. `builder` is a **function** handed over as an argument, the way C hands over a function pointer. `bevel` has a default value, `bl.BEVEL`, which is 0.015625 m: one sixty-fourth of a meter.

```python
    bl.clear_scene()
```

Delete everything. Each prop starts in an empty world, so the door built just before the gear is not saved into the gear's file.

```python
    builder(prop_materials())
```

Make the materials, then call the builder with them. For the gear, `builder` is `build_item`, so this line is `build_item(prop_materials())`.

```python
    bl.bevel_all(width=bevel)
```

Round every edge by the bevel width. On the teeth, every one of a box's twelve edges is rounded. On a cylinder, only the two rims of the ends are rounded: the 24 strips of the side meet at a shallow angle, and the bevel leaves shallow edges alone so the side stays smooth.

```python
    bl.uv_all()
```

Lay out the UVs of every object. This calls `uv_box` for each one, and that is where the `own_uv` note is read: cylinders are skipped, boxes are projected.

```python
    export_glb(name)
```

Save the scene to a file.

`main`, at the bottom of the script, has one line for each prop. The gear's line is:

```python
    build_one("item", build_item)
```

No third argument, so the bevel is the default.

### `export_glb`: saving the file

```python
def export_glb(name: str) -> None:
    """Write the current scene to ``assets/<name>.glb`` next to this script.

    Args:
        name: The prop's file name without extension.

    Returns:
        None.
    """
    out = Path(__file__).resolve().parent / "assets" / f"{name}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        export_yup=False,
        export_tangents=True,
        export_normals=True,
        export_texcoords=True,
    )
    print(f"wrote {out}")
```

### Breaking Down the Code

```python
    out = Path(__file__).resolve().parent / "assets" / f"{name}.glb"
```

Work out where to save. `__file__` is the path of the script itself. `.resolve().parent` is the folder that holds it: `engine`. The `/` signs join path pieces. For the gear the result is `engine/assets/item.glb`. Because the path starts from the script and not from where you are standing, the file lands in the right place from any folder.

```python
    bpy.ops.export_scene.gltf(
        filepath=str(out),
```

Call Blender's glTF exporter. This is the script's version of **File > Export > glTF 2.0**. `filepath` is where to write. `str(out)` turns the path into plain text.

```python
        export_format="GLB",
```

Write one **binary** file ending in `.glb`, with the shapes and the texture pictures all packed inside it. The other choice is a `.gltf` text file with its pictures beside it as separate files. One file is easier to ship.

```python
        export_yup=False,
```

The line that keeps your axes. By default the exporter turns everything so that Blender's Z becomes the file's Y. This project already builds with Y up, so that turn must be switched off. With `True` here, the gear would come into the game lying on its back.

```python
        export_tangents=True,
        export_normals=True,
        export_texcoords=True,
```

Three kinds of data to save with every point of the mesh. **Normals** say which way the surface faces, for lighting. **Texcoords** are the UVs. **Tangents** say which way the texture runs across the surface, and the shader needs them to use the normal map. Leave the tangents out and the gold would lose its fine scratched relief.

```python
    print(f"wrote {out}")
```

Print one line so you can see in the terminal that the file was written, and where.

### Run the build headless

From the `engine` folder:

```
cd engine
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_props.py
```

This is the same command as last week. It rebuilds **every** prop and overwrites the files in `engine/assets/` with the same files again. Among Blender's many lines of output there is one line from `export_glb` for each prop, beginning with `wrote` and ending with the full path of the file.

The finished `item.glb` is about 6 MB. As with the door, almost all of that is the texture pictures packed inside.

### Render the figures yourself

The five figures in Part 3 come from `item_figs.py` in this week's folder. Like last week's `door_figs.py`, it adds `../engine` to Python's search path and imports `build_level.py`, `build_props.py` and the render studio `book_render.py` as modules. It calls the real `add_cyl`, `add_box`, `build_item` and `pedestal`. From the `WEEK021` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python item_figs.py
```

It writes `img/WEEK021-FIG01.png` to `img/WEEK021-FIG05.png`. It does not touch the game's files. Here is the function in it that builds the clay teeth, with its docstring left out. It is the loop from `build_item`, with a clay material:

```python
def clay_teeth(material: bpy.types.Material) -> None:
    for i in range(8):
        a = i / 8.0 * math.tau
        bl.add_box(f"Tooth{i}", (0.3 * math.cos(a), 0.3 * math.sin(a), 0.0), (0.1, 0.1, 0.12), material)
```

Change a number here, run the script again, and look at what you made.

---

## Part 5: The Same Gear by Hand in the Blender Window

Here is every click to build the gear with the mouse. Save your work under a new name, such as `item_mine.glb`, so you do not replace the game's gear until you are happy.

> **Watch out:** Blender's own window treats **Z** as up. This project treats **Y** as up. A new cylinder in Blender has its axis along Z, so in Blender's window your gear will look as if it is lying flat on the grid. That is correct. The export step keeps the axes as you typed them, and in the game Z is a level direction, so the gear stands on its edge.

### Step 1: an empty scene

1. Open Blender. Choose **File > New > General**.
2. Move the mouse over the 3D view. Press **A** to select everything, then **X** and choose **Delete**.

### Step 2: the rim

1. Press **Shift+A** and choose **Mesh > Cylinder**.
2. A small panel named **Add Cylinder** appears at the bottom left of the 3D view. Click its arrow to open it if it is folded shut.
3. In that panel set **Vertices** to `24`, **Radius** to `0.26 m` and **Depth** to `0.1 m`.
4. Leave **Generate UVs** ticked. This is the layout that `own_uv` protects in the script.
5. Leave **Location** and **Rotation** at `0`, `0`, `0`.
6. Press **F2**, type `GearRim`, and press **Return**.

You now have Figure 1.

> **Watch out:** the **Add Cylinder** panel only stays while the cylinder is the last thing you did. Click anywhere else first and it is gone. If that happens, press **X** to delete the cylinder and add it again.

### Step 3: the hub

1. Press **Shift+A** and choose **Mesh > Cylinder** again.
2. In the **Add Cylinder** panel set **Vertices** to `24`, **Radius** to `0.1 m` and **Depth** to `0.16 m`.
3. Press **F2** and name it `GearHub`.

You now have Figure 2.

### Step 4: the eight teeth

1. Press **Shift+A** and choose **Mesh > Cube**.
2. Press **N** to open the side panel and click the **Item** tab.
3. Under **Dimensions** type **X** `0.1`, **Y** `0.1`, **Z** `0.12`.
4. Under **Location** type **X** `0.3`, **Y** `0`, **Z** `0`.
5. Press **Ctrl+A** and choose **Scale**, to apply the scale as you did for the door.
6. Press **F2** and name it `Tooth0`.
7. Press **Shift+D** to duplicate the tooth, then **Esc** so the copy stays where it is. Type the next **Location** from the table below and name the copy `Tooth1`.
8. Repeat step 7 until you have eight teeth.

| Tooth | Location X | Location Y | Location Z |
| ----- | ---------- | ---------- | ---------- |
| `Tooth0` | 0.3 | 0 | 0 |
| `Tooth1` | 0.2121 | 0.2121 | 0 |
| `Tooth2` | 0 | 0.3 | 0 |
| `Tooth3` | -0.2121 | 0.2121 | 0 |
| `Tooth4` | -0.3 | 0 | 0 |
| `Tooth5` | -0.2121 | -0.2121 | 0 |
| `Tooth6` | 0 | -0.3 | 0 |
| `Tooth7` | 0.2121 | -0.2121 | 0 |

You now have Figure 3.

> **Look deeper:** you typed 0.2121. The script used `0.3 * math.cos(a)`, which is 0.21213203... to many more places. The difference is a hundredth of a millimeter. But this is exactly the kind of sum a script is better at: sixteen numbers worked out with no typing mistakes.

### Step 5: round the edges

Do this for each of the ten objects, exactly as for the door:

1. Click the object to select it.
2. In the **Properties** editor on the right, click the blue wrench icon (**Modifiers**).
3. Click **Add Modifier > Generate > Bevel**. Set **Amount** to `0.015625 m` and **Segments** to `2`. Set **Limit Method** to **Angle** and the angle to `40°`.
4. Click **Add Modifier > Normals > Weighted Normal**.
5. In the 3D view, right-click the object and choose **Shade Smooth**.

The **Angle** limit of 40° is what keeps the bevel off the side of a cylinder. Each of the 24 strips meets the next at 15 degrees (360 / 24), which is under the limit. The edge where the side meets a flat end is a 90 degree corner, which is over it. So only the two end rims are rounded.

### Step 6: materials

Give the parts their materials the way you did for the level and the door: select the object, open the **Material** tab, click **New**, and connect the colour, roughness, metalness and normal pictures of the texture set to the **Principled BSDF** node. Make each material once. For the other objects, pick it from the list beside **New** and do not make a second copy.

| Objects | Texture set in `engine/textures/` |
| ------- | --------------------------------- |
| `GearRim` and `Tooth0` to `Tooth7` | `Metal007` |
| `GearHub` | `MetalPlates004` |

### Step 7: export

1. Choose **File > Export > glTF 2.0 (.glb/.gltf)**.
2. Set **Format** to **glTF Binary (.glb)**.
3. Open **Transform** and **untick +Y Up**.
4. Open **Data > Mesh** and tick **Tangents**. Make sure **Apply Modifiers** is ticked.
5. Name the file `item_mine.glb`, choose the `engine/assets` folder, and click **Export glTF 2.0**.

| By hand | In the script |
| ------- | ------------- |
| Shift+A, Mesh, Cylinder, type Radius and Depth | `add_cyl(name, center, radius, depth, material, vertical=False)` |
| Leave Generate UVs ticked | `cyl["own_uv"] = True`, read by `uv_box` |
| Shift+A, Mesh, Cube, type Dimensions and Location, eight times | The `for i in range(8)` loop with `bl.add_box` |
| Look up cosine and sine for each tooth | `math.cos(a)` and `math.sin(a)` |
| Bevel and Weighted Normal modifiers, Shade Smooth | `bl.bevel_all()` |
| File, Export, glTF 2.0, untick +Y Up | `export_glb("item")` |

---

## Part 6: The Piece in C

### What does one piece need to remember?

Two values. That is all:

```
   +------------------------- Item --------------------------+
   |  pos     (x, y, z)   where the gear floats, in meters   |
   |  taken   0 or 1      1 once the player has collected it |
   +---------------------------------------------------------+
```

The code calls a piece an **item**, a common game word for anything the player can pick up. `Item` is the type, and `items_` and `item_` start the function names. In this book "piece" and "item" mean the same thing.

A piece lives through one change, once:

```
     taken = 0                                    taken = 1
   +------------+     the player comes within    +------------+
   |  waiting   |  ---------------------------->  |   taken    |
   |  (drawn)   |          1.4 m of it            | (not drawn)|
   +------------+                                 +------------+
                         no way back
```

### `item.h`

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

### Breaking Down `item.h`

| Lines | What they do |
| ----- | ------------ |
| The `/* ... */` block at the top | The file header every file in this book carries. Its `Desc` line says what the pieces are **for**: the player must gather every one before the exit will open. The exit is next week's work. |
| `#ifndef ITEM_H`, `#define ITEM_H`, and `#endif` at the bottom | The header guard. A second include of this file is skipped. |
| `#include <raylib.h>` | Brings in `Vector3`, the x, y, z type used for a piece's position. |
| `#define ITEM_MAX 8` | The most pieces the game has room for. The level uses three. The array has five spare places. |
| `#define ITEM_RANGE 1.4f` | How near the player must be to collect a piece, in meters. The `f` makes it a `float`. |

```c
typedef struct Item {
    Vector3 pos;  // Where the piece floats, in world space.
    int taken;    // One once the player has collected it.
} Item;
```

This is the struct from the box diagram. `pos` is set once when the game starts and never changes. **World space** means the level's own coordinates, the same ones the walls and the player use, measured from the middle of room A. `taken` is an `int` used as a flag. It starts at 0 and can only ever become 1.

Compare it with last week's `Door`, which had four fields. A piece has no `open`, because it has nothing between "here" and "gone". It has no `target`, because it has nowhere to go.

The rest of the header declares the three public functions:

| Function | Its job in one line |
| -------- | ------------------- |
| `items_init` | Copy the starting pieces into the game's array and say how many there are. |
| `items_collect` | If the player is close to a piece that is still waiting, mark it taken. Return 1 if one was collected. |
| `items_taken` | Count the pieces that are marked taken. |

All three names start with `items_`, because each works on the whole array.

### `item.c`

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

### Breaking Down `item.c`

```c
#include "item.h"

#include <raymath.h>
```

The file's own header first, a blank line, then the system header. `raymath.h` gives `Vector3Distance`, the straight-line distance between two points. That is the only outside help this file needs.

```c
/** The pieces as they start: one in room A, one in B, one in C. */
static const Item ITEM_START[] = {
    { { 0.0f, 1.25f, -3.0f }, 0 },   // over the plinth in room A
    { { 0.0f, 1.25f, -12.5f }, 0 },  // over the plinth in room B
    { { 12.5f, 1.25f, 0.0f }, 0 },   // over the plinth in room D
};
```

This is the **start table**: the three pieces as they are when the game begins. `static` means only this file can see it. `const` means nothing may change it. Each row fills one `Item` in the order of the struct's fields: the inner braces are `pos` as x, y, z, and the last number is `taken`. Read the first row: position (0, 1.25, -3), not taken.

These are the numbers from Part 2. The x and z of each row are a pedestal's x and z. The y of every row is 1.25, the height of the gear's center.

> **Watch out:** the comment above the table says "one in room A, one in B, one in C". The third row's own comment says room D. The **row** is right: (12.5, 0) is the middle of room D, and that is where the third pedestal stands. A comment is for people, and the compiler never checks it. When a comment and the code disagree, believe the code.

```c
static int item_grab(Item *item, Vector3 player)
{
    if (item->taken) return 0;
```

`item_grab` tries to collect **one** piece. It takes a pointer to the piece, because it may need to change it, and the player's position. It returns 1 if this call collected the piece and 0 if not.

The first line is a **guard**: a test at the top of a function that leaves early when there is nothing to do. If the piece is already taken, return 0 at once. Without this line a taken piece would be "collected" again on every frame you stood near its pedestal, and the function would keep returning 1.

```c
    if (Vector3Distance(item->pos, player) > ITEM_RANGE) return 0;
```

The second guard. `Vector3Distance` measures the straight line from the piece to the player. If that is more than 1.4 m, the piece is out of reach: return 0. `item->pos` reads the `pos` field through the pointer, as you learned in Week 8.

```c
    item->taken = 1;
    return 1;
}
```

Both guards passed. The piece is waiting and the player is close. Set the flag through the pointer, so the real piece in the game's array changes, and return 1 to say so. This one assignment is the whole act of picking something up.

> **Look deeper:** the distance is measured from the player's **eye**, 1.7 m up, to the gear's center, 1.25 m up. So the line slopes down by 0.45 m. The Pythagorean theorem gives the reach along the floor: the square root of (1.4 × 1.4 - 0.45 × 0.45), which is about 1.33 m.

Now check that reach against the pedestal. The pedestal is solid, 0.5 m from its center to a face. You are a circle of radius 0.35 m. So the closest your center can come is 0.85 m, when you press against a face.

```
   top view of one pedestal

                  . - - - - - - .
              .                     .         the dashed circle is the reach
           .       +-----------+       .      along the floor: 1.33 m
          .        |           |        .
         .         | pedestal  |    o<----- you, pressed against a face:
          .        |   1 x 1   |        .   0.85 m from the center
           .       +-----------+       .
              .                     .
                  ' - - - - - - '
```

| Where you stand | Distance along the floor to the pedestal's center | Inside the 1.33 m reach? |
| --------------- | ------------------------------------------------- | ------------------------ |
| Pressed against a face | 0.85 m | Yes |
| Pressed against a corner | 1.20 m (0.85 × the square root of 2) | Yes |
| 0.5 m back from a face | 1.35 m | No, just outside |

So you collect the piece a moment **before** you bump into the stone, from any side. The player never has to hunt for the right spot. That is why `ITEM_RANGE` is 1.4 and not 1.0: with a reach of 1.0, the reach along the floor would be about 0.89 m, and a player at a corner, 1.20 m away, could push against the pedestal and get nothing.

```c
void items_init(Item items[], int *count)
{
    *count = (int)(sizeof(ITEM_START) / sizeof(ITEM_START[0]));
    for (int i = 0; i < *count; i++) {
        items[i] = ITEM_START[i];
    }
}
```

This is `doors_init` again with new names. `sizeof(ITEM_START)` is the size of the whole table in bytes, and `sizeof(ITEM_START[0])` is the size of one row. Dividing gives the number of rows: 3. The function writes that through `count`, then copies each row into the game's own array. The game needs its own copy, because `ITEM_START` is `const` and the game's pieces must change. Add a fourth row to the table and the count becomes 4 by itself, and the HUD will read `/ 4` with no other change.

```c
int items_collect(Item items[], int count, Vector3 player)
{
    for (int i = 0; i < count; i++) {
        if (item_grab(&items[i], player)) return 1;
    }
    return 0;
}
```

Try every piece in turn. `&items[i]` is the address of piece `i`, so `item_grab` can change the real one. If `item_grab` returns 1, a piece was just collected, and this function returns 1 at once, without looking at the rest. If the loop ends with no piece collected, return 0.

Because it returns at the first success, one call collects **at most one** piece. In this level the pieces are more than nine meters apart, so you can never be in reach of two at once.

Notice the difference from last week. `door_toggle_near` needed a nearest search, because two doors can both be in reach and E must choose one. Here there is nothing to choose. The first piece in reach is the only piece in reach.

```c
int items_taken(Item items[], int count)
{
    int taken = 0;
    for (int i = 0; i < count; i++) {
        taken += items[i].taken;
    }
    return taken;
}
```

This is the inventory. Start a total at 0. For each piece, add its flag. A flag is 0 or 1, so adding the flags **counts** the ones. With pieces 0 and 2 taken the sum is 1 + 0 + 1 = 2. No `if` is needed.

This function only reads. Call it a hundred times and you get the same answer and nothing changes. That is what lets the HUD call it on every frame.

---

## Part 7: Wiring the Pieces into the Game

### Where do the pieces go in a frame?

Like the doors, the pieces join both halves of the frame:

```
   +------------------------- one frame --------------------------+
   |  UPDATE                                                      |
   |    player_turn, player_walk     move the player              |
   |    world_collide                push out of walls            |
   |    doors_collide                push out of shut doors       |
   |    doors_update                 slide the doors              |
   |    E pressed? door_toggle_near  flip the nearest door        |
   |    items_collect                take a piece in reach   NEW  |
   |  DRAW                                                        |
   |    world_draw                   the level                    |
   |    game_draw_doors              the four door slabs          |
   |    game_draw_items              the waiting gears       NEW  |
   |    game_hud                     the count and the hint  NEW  |
   +--------------------------------------------------------------+
```

The pickup comes **after** the move and the collisions. So the test uses the place where the player really ended up this frame, after any wall or pedestal pushed them back.

The files `box`, `world`, `player` and `door` are in this week's folder exactly as you left them in Week 20. They are not printed again. `item.h` and `item.c` are above. The three files below tie everything together. `game.h` and `game.c` are last week's files with lines **added**. Nothing from last week was taken away.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 21: the player, the sliding doors, the
 *       pieces to collect and the textured prop models, run as one loop.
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
| File header, `#ifndef GAME_H`, `#define GAME_H`, `#endif` | The usual header and guard. The `Desc` line now names the pieces. |
| `#include <raylib.h>` | For the `Model` type. |
| `#include "door.h"` | For `Door` and `DOOR_MAX`. |
| `#include "item.h"` | **New.** For `Item` and `ITEM_MAX`. The struct below holds pieces, so it must know the type. |
| `#include "player.h"` | For `Player`. |
| `Player player;` | The player from Week 12. |
| `Door doors[DOOR_MAX];` and `int door_count;` | The doors from Week 20, and how many are in use. |
| `Item items[ITEM_MAX];` | **New.** Room for eight pieces. This is the game's own copy that `items_init` fills. |
| `int item_count;` | **New.** How many of the eight are in use: three. |
| `Model door_model;` | The door model from Week 20. |
| `Model item_model;` | **New.** The gear loaded from `item.glb`. One model is enough for all three pieces. |
| `game_start`, `game_run`, `game_stop` | The same three public functions. `main` calls only these. |

Notice what is **not** in the struct: there is no `int pieces;`. The count lives in the `taken` flags inside `items`.

### `game.c`

Here is the whole file. Five functions are new, and six of last week's functions gained a line:

| Function | This week |
| -------- | --------- |
| `game_make_models` | One new line: load `item.glb`. |
| `game_reset` | One new line: `items_init`. |
| `game_pickups` | **New function.** |
| `game_update` | One new line: call `game_pickups`. |
| `game_draw_item`, `game_draw_items` | **New functions.** |
| `game_draw_world` | One new line: call `game_draw_items`. |
| `game_hud_play` | **New function.** It holds last week's hint line and the new count. |
| `game_hud` | Now takes the game and calls `game_hud_play`. |
| `game_draw` | Its call is now `game_hud(game)`. |
| `game_drop_models` | One new line: unload the gear. |

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 21: the player, the sliding doors, the
 *       pieces to collect and the textured prop models, run as one loop.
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
    InitWindow(1600, 900, "C From Zero - Week 21: Pieces");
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
 * @brief Load the door and gear models, each fully textured.
 * @param game The game that owns the model.
 * @return Nothing.
 */
static void game_make_models(Game *game)
{
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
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
 * @brief Collect a piece the player is standing on.
 * @param game The game to act on.
 * @return Nothing.
 */
static void game_pickups(Game *game)
{
    items_collect(game->items, game->item_count, game->player.position);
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
 * @brief Draw the whole 3D scene: the level, the doors and the pieces.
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
    EndMode3D();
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
    DrawText("Mouse aim, WASD move, E for doors", 20, 54, 18, GRAY);
}

/**
 * @brief Draw the screen overlay: the playing HUD.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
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

The file's own header, then `world.h` for the level functions. `game.h` already brought in `door.h`, `item.h`, `player.h` and `raylib.h`.

**`game_open_window`**

| Line | What it does |
| ---- | ------------ |
| `SetConfigFlags(FLAG_MSAA_4X_HINT);` | Asks for smoother edges. It must come before the window opens. |
| `InitWindow(1600, 900, "C From Zero - Week 21: Pieces");` | Opens a window 1600 pixels wide and 900 tall. Only the title changed this week. |
| `SetTargetFPS(60);` | Asks for 60 frames a second. |
| `DisableCursor();` | Hides the mouse pointer and keeps it inside the window, so the mouse can aim. |

**`game_crisp_tex`**

Unchanged. `if (t->id == 0) return;` leaves at once when a texture slot is empty. `GenTextureMipmaps(t);` makes smaller copies of the picture for use at a distance. `SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);` picks the sharpest blending between them. This week it keeps the gold's fine scratches from sparkling when a gear is far away.

**`game_crisp`**

Unchanged. The outer `for` walks every material of a model. The inner `for` walks the 12 texture slots of each material. Each slot goes to `game_crisp_tex`, which skips the empty ones.

**`game_prop_model`**

Unchanged, and now you see why it was written to take a `path`. `LoadModel(path)` reads a `.glb` file. `game_crisp(model)` sharpens its textures. The loop gives every material the shader that lights the level, which `world_textured_shader()` hands over. `world_mute_metal(model)` gives any material that is not a metal the black metalness picture. `return model;` hands the finished model back. Last week this function loaded one prop. This week it loads two, with no change at all.

**`game_make_models`**

```c
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
```

The first line is last week's. The second is **new**: load the gear, once, and keep it in the `Game`. The path is relative, so it is looked up from the working directory, which `main.c` sets to the `engine` folder. Without this line `item_model` would hold whatever happened to be in memory, and drawing it would crash the game.

**`game_reset`**

```c
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
```

The third line is **new**. `game->items` is the array and `&game->item_count` is the address of the count, so `items_init` can write the 3 into it. After this line every piece has its place and a `taken` of 0. Without it the pieces would hold leftover values, and the count could be any number.

**`game_move`**

Unchanged. `player_turn` aims, `player_walk` moves, `world_collide` pushes the player out of walls, crates and pedestals, `doors_collide` pushes them out of shut doors, and `doors_update` slides every door one step.

**`game_use`**

Unchanged. `if (!IsKeyPressed(KEY_E)) return;` leaves unless E went down on this very frame. Then `door_toggle_near` flips the nearest door in reach.

**`game_pickups`**

```c
static void game_pickups(Game *game)
{
    items_collect(game->items, game->item_count, game->player.position);
}
```

**New.** One line: hand the pieces, their count and the player's position to `items_collect`. There is no key test. The pickup is tried on **every** frame, and on almost every frame it does nothing, because no waiting piece is in reach. On the one frame when you step inside the reach, a flag flips.

`items_collect` returns 1 or 0. This week nothing needs that answer, so it is not stored, just as last week nothing needed the answer from `door_toggle_near`.

> **Look deeper:** in the finished game this line sits inside an `if`, and a pickup sound plays when the answer is 1. You add that in Week 23, when the game gets sound. The return value was designed in from the start so that the sound would have something to ask.

**`game_update`**

```c
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
```

The third line is **new**. The whole update half of a frame is now: move, use, pick up.

**`game_draw_door` and `game_draw_doors`**

Unchanged. `float angle = door.along_x ? 0.0f : 90.0f;` picks no turn or a quarter turn. `DrawModelEx` draws the door model at the slab's position, turned by that angle about Y. The loop in `game_draw_doors` draws each of the four doors.

**`game_draw_item`**

```c
static void game_draw_item(Game *game, Item item)
{
    DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 },
                (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);
}
```

**New.** One call draws one gear. These are the same six arguments as the door's `DrawModelEx`, and the fourth one holds the trick of the week:

| Argument | Value here | Meaning |
| -------- | ---------- | ------- |
| The model | `game->item_model` | The gear |
| The position | `item.pos` | Straight from the piece. No sum is needed, because a piece never moves. |
| The rotation axis | `(Vector3){ 0, 1, 0 }` | Turn about the Y axis, the upright one |
| The rotation angle | `(float)GetTime() * 60.0f` | An angle in degrees that grows with time |
| The scale | `(Vector3){ 1, 1, 1 }` | Full size on every axis |
| The tint | `WHITE` | No colour change |

`GetTime()` is a raylib function. It returns the number of seconds since the window opened, as a `double`. The cast `(float)` turns that into a `float`, the type `DrawModelEx` wants. Multiplying by 60 turns seconds into degrees:

```
   angle in degrees = seconds since the window opened * 60
```

So the gear turns at 60 degrees every second. A full turn is 360 degrees, and 360 / 60 = 6, so the gear goes round once every 6 seconds.

| `GetTime()` | Angle (× 60) | What you see |
| ----------- | ------------ | ------------ |
| 0.0 s | 0° | The gear's face, seen from the start of room A |
| 1.5 s | 90° | The gear's thin edge |
| 3.0 s | 180° | The gear's other face |
| 4.5 s | 270° | The thin edge again |
| 6.0 s | 360° | The first face again. One full turn. |
| 7.5 s | 450° | The edge. 450° looks exactly like 90°. |

The angle is never brought back down to 0. It does not need to be: an angle of 450 degrees points the same way as 90, and `DrawModelEx` works that out for itself.

There are three things to notice about this one line.

First, the spin has **no state**. The `Item` struct has no `angle` field, and nothing in the update half of the frame touches the spin. The angle is worked out fresh from the clock at the moment of drawing. Compare the door, whose `open` had to be stored and stepped every frame. A door's motion depends on what you did. A gear's spin depends on nothing but the time.

Second, the spin uses the **clock**, not a count of frames. If the line said "add 1 degree each frame", a Mac that drew 120 frames a second would spin the gears twice as fast as one that drew 60. Time passes at the same rate on every Mac.

Third, every piece is drawn with the same angle on a given frame, so the three gears turn exactly in step.

> **Stop and predict:** the axis is `{ 0, 1, 0 }`. What would you see if it were `{ 0, 0, 1 }`, the axis the gear's own hub lies along?

The gear would turn like a wheel on an axle, facing you the whole time, with its teeth going round like the hands of a clock. Try it in the exercises.

> **Watch out:** the gear spins, and that is all it does. It does **not** bob up and down. Its Y is always 1.25. Making it bob is one of this week's exercises, and it takes one more line and one sine.

**`game_draw_items`**

```c
static void game_draw_items(Game *game)
{
    for (int i = 0; i < game->item_count; i++) {
        if (!game->items[i].taken) game_draw_item(game, game->items[i]);
    }
}
```

**New.** Walk the pieces. The `!` means "not", so `!game->items[i].taken` is true for a piece that is still waiting. Only those are drawn. A taken piece is skipped, and that is the whole of how a gear "disappears". Nothing is deleted. The piece is still in the array, at the same position, with `taken` set to 1. The game just stops drawing it.

**`game_draw_world`**

```c
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    game_draw_items(game);
    EndMode3D();
```

The fourth line is **new**. Everything between `BeginMode3D` and `EndMode3D` is drawn in 3D through the camera: the level, then the doors, then the gears.

**`game_hud_play`**

```c
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, E for doors", 20, 54, 18, GRAY);
}
```

**New.** This is the HUD you see while playing.

The first line asks the inventory how many pieces are taken and keeps the answer in `have`.

The second line draws the count. `TextFormat` works like `printf`, but it hands the text back instead of printing it. Each `%d` is replaced by the next `int` in the list: first `have`, then `game->item_count`. With one piece taken the text is `Pieces: 1 / 3`. `DrawText` then takes five things: the text, the X and Y of its top left corner in pixels (20 and 20), its height in pixels (24), and its colour. `RAYWHITE` is raylib's slightly warm white.

The "3" is not typed into the text. It comes from `item_count`, which came from `sizeof` in `items_init`. Add a row to `ITEM_START` and the HUD says `/ 4`.

The third line is last week's hint, moved down from Y = 20 to Y = 54 to make room for the count above it. It is still 18 pixels tall and grey.

**`game_hud`**

```c
static void game_hud(Game *game)
{
    game_hud_play(game);
}
```

Last week `game_hud` took nothing and drew the hint itself. Now it takes the game, because the HUD must read the inventory, and it passes the work to `game_hud_play`. A function that only calls one other function may look pointless. It is there because the HUD will grow: later weeks add other things to show, such as a message when the game is over, and `game_hud` is where the choice between them will be made.

**`game_draw`**

`Camera3D camera = player_camera(&game->player);` builds the camera from the player. `BeginDrawing();` starts the frame. `ClearBackground((Color){ 8, 10, 14, 255 });` wipes it to a very dark blue-grey. `game_draw_world(game, camera);` draws the 3D world. `game_hud(game);` draws the text on top, and this call is the one line that changed: it now passes the game. `EndDrawing();` shows the finished frame.

**`game_frame`**

Unchanged. `game_update(game, GetFrameTime());` then `game_draw(game);`. One frame: update, then draw.

**`game_start`**

Unchanged: `game_open_window();`, `world_load();`, `game_make_models(game);`, `game_reset(game);`. The order still matters. The window must exist before anything is loaded, and `world_load` must come before `game_make_models`, because both props borrow the shader that `world_load` creates.

**`game_run`**

Unchanged. `while (!WindowShouldClose())` runs `game_frame(game);` until the window is closed or Esc is pressed.

**`game_drop_models`**

```c
    UnloadModel(game->door_model);
    UnloadModel(game->item_model);
```

The second line is **new**. Everything you load, you give back. One `LoadModel` in `game_make_models`, one `UnloadModel` here.

**`game_stop`**

Unchanged: `game_drop_models(game);`, `world_unload();`, `CloseWindow();`. The models, then the level, then the window: the reverse of the order they were made in.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 21 game: step into the engine folder for the
 *       assets, open the game, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 21 game: open doors, collect pieces.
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

Only two comments changed from last week. The code is the same.

| Line | What it does |
| ---- | ------------ |
| `#include "game.h"` | One include is enough. It brings in `raylib.h` too. |
| `Game game;` | The one variable that holds the whole game: the player, the doors, the pieces and both models. |
| `ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));` | Steps from the folder that holds the program into `../engine`, where `assets/item.glb` and the shaders are. Without it every load would fail. |
| `game_start(&game);` | Opens the window and loads everything. |
| `game_run(&game);` | Runs frames until the window closes. |
| `game_stop(&game);` | Unloads and closes. |
| `return 0;` | Ends the program with success. |

Two whole features have been added to the game since Week 19, and `main` has not grown by a line. That is what the split into modules buys you.

---

## Part 8: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the game with pieces to collect.
#
# BRIEF:
# make        builds pieces, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := pieces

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
| `PROGRAM := pieces` | The name of the program to build. |
| `CC := cc` | The compiler to use: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on every warning, and look for headers such as `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs. The `\` at the end of the first line joins it to the next. |
| `SOURCES := main.c game.c world.c player.c door.c item.c box.c` | Every C file of the week. `item.c` is the new one. Leave it out and the linker will say `items_init`, `items_collect` and `items_taken` are undefined symbols. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `pieces`. |
| `$(PROGRAM): $(SOURCES)` | `pieces` depends on the seven C files. If any is newer than `pieces`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the rule's target, `pieces`. This line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not names of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the game with pieces to collect.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, pieces.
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
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o pieces
echo "Built: pieces"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./pieces
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| The `#` banner | Comments for people. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="main.c game.c world.c player.c door.c item.c box.c"` | The same seven files as in the `Makefile`. |
| `FRAMEWORKS="..."` | The same macOS frameworks. |
| `cc -std=c17 ... -o pieces` | The same compile-and-link command, written out in full. |
| `echo "Built: pieces"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then`, `./pieces`, `fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 9: Build and Run It

From the `WEEK021` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o pieces
```

Now run it:

```
./pieces
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** the gear is two cylinders and eight boxes, in two materials. As the program loads `item.glb`, raylib prints how many meshes and how many materials it found. What two numbers do you expect?

raylib prints about two hundred and fifty lines. Here are the ones that matter, in order. The start of the folder path is different on every Mac, so it is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../CFZME/WEEK021/../engine
INFO: FILEIO: [shaders/level.vs] Text file loaded successfully
INFO: FILEIO: [shaders/level.fs] Text file loaded successfully
INFO: SHADER: [ID 6] Program shader loaded successfully
INFO: FILEIO: [assets/level.glb] File loaded successfully
INFO: MODEL: [assets/level.glb] Model basic data (glb) loaded successfully
INFO: FILEIO: [assets/lightmap.png] File loaded successfully
INFO: FILEIO: [assets/door.glb] File loaded successfully
INFO: MODEL: [assets/door.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 3
INFO:     > Materials count: 3 (+1 default)
INFO: FILEIO: [assets/item.glb] File loaded successfully
INFO: MODEL: [assets/item.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 10
INFO:     > Materials count: 2 (+1 default)
```

| Line | What it proves |
| ---- | -------------- |
| `Working Directory: .../WEEK021/../engine` | The `ChangeDirectory` line in `main.c` ran, and ran first. |
| `[assets/door.glb]` ... `Meshes count: 3` | Last week's door still loads: slab, panel and lock. |
| `[assets/item.glb] File loaded successfully` | The new line in `game_make_models` found the gear. |
| `Meshes count: 10` | The rim, the hub and eight teeth: 1 + 1 + 8 = 10. |
| `Materials count: 2` | `gear` and `trim`. The rim and all eight teeth share one material. |

Ten objects in Blender became ten meshes in C. Eight of them were made by three lines of Python in a loop.

> **Watch out:** after the loading lines, macOS may print one line that begins `UNSUPPORTED (log once): POSSIBLE ISSUE: unit 3`. You met it last week. It comes from the Mac's graphics driver, not from your code, and it does no harm.

Now play:

1. Look straight ahead. A gold gear turns slowly over the pedestal, three meters in front of you. The top left of the screen reads `Pieces: 0 / 3`.
2. Walk forward with **W**. Just before you reach the pedestal, the gear vanishes and the count changes to `Pieces: 1 / 3`. You pressed no key.
3. Walk round the pedestal to the door ahead and press **E**. Go through into room B. A second gear waits in the middle of the room. Walk to it: `Pieces: 2 / 3`.
4. Go back to room A. The first pedestal is still empty. A taken piece stays taken.
5. Open the door in the right-hand wall of room A and go through into room D. Take the third gear: `Pieces: 3 / 3`.

Nothing happens when you have all three. The game has no ending yet. That is next week.

---

## Part 10: Watch It Run

The first three pictures below are this week's `pieces` program. The fourth is the finished game.

![Room A with a gold gear floating over a black and stone pedestal in front of a steel door.](img/WEEK021-FIG06.png)

**Figure 6.** Your program, standing near the start of room A and looking at the first piece. Look for:

- The gold gear floating over the pedestal, with its dark hub in the middle. It is partly turned away from you, on its way round. You can count the teeth.
- The gap between the lowest tooth and the top of the pedestal. The gear does not rest on the stone.
- The pedestal: a black riveted cap, a pale stone shaft and a black foot. The cap is wider than the shaft.
- `Pieces: 0 / 3` in white at the top left, and last week's hint in grey under it.
- Door 2 behind the gear, shut, with its red lock plate showing just above the gear.

![Looking down at an empty black pedestal top with a steel door ahead.](img/WEEK021-FIG07.png)

**Figure 7.** Your program a moment later, pressed against the pedestal and looking down a little. Look for:

- The count: `Pieces: 1 / 3`. Compare it with Figure 6.
- The empty cap of the pedestal at the bottom of the picture. The gear is gone. `game_draw_items` skipped it, because its `taken` is 1.
- Nothing else has changed. The door is still shut, and the pedestal is still solid.
- The grey hint under the count is hard to read here, because it lies over the pale wall. White text reads well over anything dark or light, which is why the count is white.

![A wide view across room A with a small gold gear over a pedestal in the middle distance.](img/WEEK021-FIG08.png)

**Figure 8.** Your program from the back of room A, before the piece was taken. Look for:

- The gear over its pedestal in the middle distance. Even this small, the gold stands out against the pale wall and the grey door. A pickup should be easy to spot from across a room.
- Where the pedestal stands: in line with the door ahead, three meters forward of the middle of the room.
- The second door at the right edge of the picture. It leads to room D, where the third piece is.
- The lamp in the ceiling, and a stack of crates each side of the far door.

![The finished game: the same gear and pedestal with two red drones, a shotgun and a fuller HUD.](img/WEEK021-FIG09.png)

**Figure 9.** The finished game at the end of the book, from almost the same spot as Figure 6. Look for:

- The same gear on the same pedestal in front of the same door. This part of the finished game is done.
- The count at the top left. It is your line with more added: `Pieces: 0 / 3   Drones: 8`.
- What you have not built yet: two red drones, the shotgun at the bottom right, and a red health bar and a score under the hint.

---

## Your Turn

**1. Easy: a longer reach.** In `item.h`, change `ITEM_RANGE` from `1.4f` to `4.0f`. Rebuild and run. Where are you standing when the first piece is collected? Work out the reach along the floor before you run it. Put the number back when you are done.

**2. Easy: a faster spin.** In `game_draw_item`, change the `60.0f` to `180.0f`. Predict first: how many seconds will one full turn take? Rebuild and watch.

**3. Medium: a wheel on an axle.** In `game_draw_item`, change the rotation axis from `(Vector3){ 0, 1, 0 }` to `(Vector3){ 0, 0, 1 }`. What do you see in room A? Then open the door on your right and walk into room D. What do you see of the gear there as you come in, and why is the upright axis the better choice?

**4. Medium: a bobbing gear.** Make each gear float gently up and down as it turns. In `game_draw_item`, make a copy of `item.pos`, and add `sinf((float)GetTime() * 2.0f) * 0.1f` to its Y before you draw. You will need `<math.h>`. How far does the gear rise and fall, and can it ever touch the pedestal?

**5. Medium: say when you have them all.** In `game_hud_play`, draw a third line of text, `All pieces found!`, only when `have` equals `game->item_count`. Remember the eight-line rule.

**6. Hard: how far to the next one?** Add a function `items_nearest` to `item.h` and `item.c` that returns the distance from the player to the nearest piece that is **not** taken, or -1 if every piece is taken. Use the nearest-search pattern from `door_nearest`. Show it on the HUD as `Nearest piece: 3.0 m`.

**7. Game: a ring and turned teeth.** Copy `item_figs.py` to a new name. In the copy's `clay_teeth`, keep the box that `bl.add_box` returns and turn it so that each tooth points outward: set its `rotation_euler` to `(0.0, 0.0, a)`. Then, in `build_clay_gear`, add a ring round the hub with `bp.add_ring`: center `(0.0, 0.0, -0.05)`, major radius `0.17`, minor radius `0.02`. A ring from `add_ring` lies flat, so you must stand it up to match the gear. Render the figures and look at what you made.

---

## Review

1. What three things make up a piece in this game?
2. The game has no variable that holds the number of pieces collected. How does the HUD know the number?
3. Why is it safer to count the `taken` flags than to keep a separate counter?
4. `ITEM_START`, `PEDESTALS` and three rows of `WORLD_BOXES` all hold the same places. What is each one used for?
5. Every piece has a Y of 1.25, and the top of a pedestal is at 0.75. Why does the gear not touch the pedestal?
6. `item_grab` starts with two `if` lines that return 0. What does each one guard against?
7. Why does `items_collect` not need a nearest search, when `door_toggle_near` did?
8. In `game_draw_item`, what does `(float)GetTime() * 60.0f` work out, and how long does one full turn take?
9. Why is the spin worked out from the clock and not by adding a fixed angle each frame?
10. `add_cyl` ends with `cyl["own_uv"] = True`. Who reads that note, and what would go wrong without it?

The answers are at the end of the book.

---

## Key Takeaways

1. A pickup is a model, a tiny state, and a rule. This one's state is a position and one flag.
2. Store each fact once. The inventory is not a counter: it is the sum of the `taken` flags, worked out when it is needed.
3. Adding flags that are 0 or 1 counts them. No `if` is needed.
4. Guards at the top of a function, each returning early, keep the real work to the last lines.
5. Motion that depends only on time needs no state. Work it out from the clock when you draw.
6. Use the clock, not the frame count, so the game looks the same on a fast Mac and a slow one.
7. A taken piece is not deleted. It is just not drawn and not collected again.
8. When C and Blender must agree on a place, the same numbers are written in both. Change one and you must change the other.
9. Evenly spaced points on a circle are `r * cos(a)` and `r * sin(a)` with the angle stepped in equal parts.
10. Flat boxes get projected UVs. Round primitives keep the UV layout Blender gives them.
11. A reach should be generous. `ITEM_RANGE` is set so that touching the pedestal from any side is always close enough.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Active object** | In Blender, the object being worked on: the one just added or last clicked. |
| **Axis (of a cylinder)** | The line through the middle of both round ends. |
| **Custom property** | A named value of your own stored on a Blender object, such as `own_uv`. |
| **Cylinder** | The shape of a tin can: two round flat ends joined by a curved side. |
| **Default value** | The value a Python parameter takes when the caller leaves it out. |
| **Depth (of a cylinder)** | The distance between a cylinder's two round ends. |
| **Flag** | A value that is only ever 0 (no) or 1 (yes). |
| **F-string** | Python text starting with `f` that drops values into curly brackets. |
| **Gear** | A wheel with teeth round its edge; here, the model of a piece. |
| **Guard** | A test at the top of a function that returns early when there is nothing to do. |
| **Inventory** | The set of things the player is carrying. |
| **Item** | The code's word for a piece: anything the player can pick up. |
| **Key** | The name a dictionary looks a value up by. |
| **Normals** | Data saved with a mesh that says which way each bit of surface faces. |
| **Pedestal** | A short stand that holds something up to be looked at. Also called a plinth. |
| **Pickup** | An object the player collects by touching it or coming close to it. |
| **Piece** | One of the three gears the player must collect. |
| **Plinth** | Another word for a pedestal. |
| **Primitive** | A simple ready-made shape in a modelling program: a cube, a cylinder, a ball, a ring. |
| **Radius** | The distance from the middle of a circle to its edge. |
| **Start table** | A `const` array that holds how things are when the game begins. |
| **Tangents** | Data saved with a mesh that says which way the texture runs, needed for normal maps. |
| **Tint** | A colour that a texture is multiplied by. |
| **Torus** | The shape of a doughnut or a rubber ring: a tube bent into a circle. |
| **Unwrap** | To lay a curved surface out flat so a picture can be put on it, like peeling the label off a can. |
| **UV layout** | The plan that says which part of a texture goes on which part of a surface. |
| **World space** | The level's own coordinates, shared by the walls, the player and the pieces. |

---

Next: [Week 21a — Every Line and Every Step in LLDB](WEEK021a.md).
