# Week 26: The Shotgun: A Model in Your Hands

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

- Model a **pump shotgun** in Blender from seven boxes, and name each part
- Explain why a small object needs a finer **bevel** than a door, and what goes wrong with the standard one
- Build the gun two ways: with the script `build_gun`, and by hand in the Blender window
- Say what a **viewmodel** is, and why the gun is not really "in" the level
- Place the gun from the player's **forward**, **right** and **up** vectors, and work one placement through with real numbers
- Read the 16 numbers of a **matrix** that turns and moves the gun to match your yaw and pitch
- Explain why the gun is drawn **last**, after clearing only the **depth buffer**, so that no wall cuts it off and its own parts still hide each other
- Add the gun to the game with four short functions, without touching one line that was already there

This week belongs to **Chapter 26: The shotgun model** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 25

Last week the level stopped being empty. Eight drones now hunt you.

- A `Drone` is three values: `pos` (where it hovers), `spin` (how far its rotors have turned, in degrees) and `alive` (1 while it flies).
- `drones_init` places eight drones, two in each room, from the table `DRONE_START`.
- `drone_chase` flies a drone at you in three steps: **subtract** to get the arrow from the drone to you, **normalize** it to length 1, then multiply by `DRONE_SPEED` (1.3 m each second) and `dt`.
- A drone stops 1.5 m short of you. That is the **standoff** rule, `DRONE_STANDOFF`.
- `game_combat` calls `drones_update` once a frame. `game_draw_drone` draws one body and four rotors.
- The HUD reads `Pieces: 0 / 3   Drones: 8`.

```
   top view of room A at the start

   +---------------------door 2---------------------+
   |                                                |
   |        drone                    drone          |
   |          o  \                  /  o            |
   |              \                /                |
   |               v              v                 |
   |                    you                         |
   |                     ^  (facing up the map)     |
   +------------------------------------------------+
```

The drones come for you, and you can do nothing about it. You have empty hands. This week you put a shotgun in them. It does **not** fire yet. Firing is Week 27. This week is about one question that every first-person game has to answer: how do you draw a thing that the player is holding?

---

## Part 1: What a Held Weapon Needs

### What is a weapon, to a game?

A drone is a thing **in the world**. It has a place in a room. You can walk round it.

The gun is different. It has no place in any room. Wherever you go, it is there, at the bottom right of your view, pointing where you look. It is closer to the HUD text than to a drone: it belongs to **you**, not to the level.

| Thing | Where it lives | Moves when you turn your head? |
| ----- | -------------- | ------------------------------ |
| A wall, a door, a drone | At a fixed place in the world | Yes, it slides across the screen |
| The HUD text | At a fixed place on the **screen** | No |
| The gun | At a fixed place in front of your **eye** | No |

A model that is drawn fixed to the camera like this has a name. It is a **viewmodel**: a model that belongs to the view, not to the world.

### The two halves of the week

```
   +--------------------- Week 26 ---------------------+
   |                                                   |
   |   HALF 1: the model          HALF 2: the viewmodel|
   |   (Blender)                  (C)                  |
   |                                                   |
   |   seven boxes        --->    load gun.glb         |
   |   steel and wood             work out where the   |
   |   a fine bevel               eye is and where it  |
   |   export gun.glb             looks; hang the gun  |
   |                              there; draw it last  |
   +---------------------------------------------------+
```

A gun, to this game, is three things:

| Thing | What it is | Where it lives |
| ----- | ---------- | -------------- |
| A **model** | The shape and textures you see | `engine/assets/gun.glb`, built in Blender |
| A **placement** | Where to draw it this frame: a point and a direction | Worked out fresh every frame by `game_gun_pos` and `game_gun_place` |
| A **drawing rule** | Draw it after the world, on top of everything | `game_draw_viewmodel` |

Notice what is **not** in the table. There is no `Gun` struct. The gun has no state of its own this week. Its place is worked out from the player, every frame, and then forgotten. Next week the gun gets a small state (two timers, for the kick and the flash). This week it needs none.

---

## Part 2: The Shotgun Model in Blender

### The parts of a pump shotgun

A **pump shotgun** is a long gun that you reload by sliding a wooden handle under the barrel back and forward. Here are its parts, with the names the model uses.

```
   side view (the barrel points to the right; in the model that is -Z)

                    Receiver            Barrel
                  +-----------+ +-----------------------------------+
     Stock        |           | +-----------------------------------+
   +-----------+  |           | +----------+------------------------+
   |           |  |           | |  Forend  |        Tube            |
   +-----------+--+-----------+ +----------+------------------------+
               |  | +-------+
               |Gr| | Guard |
               |ip| +-------+
               +--+

   back  <------------------------------------------------>  front
   +Z                                                         -Z
```

| Part | What it is on a real gun |
| ---- | ------------------------ |
| **Receiver** | The steel body in the middle. Everything else is fixed to it. |
| **Barrel** | The long tube the shot travels down. |
| **Tube** | The **magazine tube**: a second tube under the barrel that holds the shells. |
| **Forend** | The wooden handle that slides along the magazine tube. This is the **pump**. |
| **Guard** | The **trigger guard**: the metal loop round the trigger. |
| **Grip** | The wooden handle your shooting hand holds. |
| **Stock** | The wooden end that rests against your shoulder. |

### What the code really builds

Be clear about what this model is. It is **seven boxes**. That is all.

- The barrel is a long, thin box. It is not a round tube.
- The magazine tube is a long, thin box too.
- The trigger guard is a small solid block. It is not a loop, and there is no trigger inside it.
- There are no sights on top of the barrel.

That is a choice, not a mistake. The gun is seen small, at the edge of the screen, for a few seconds at a time. Seven boxes with good materials read as "shotgun" at once. A box is also the shape you already know how to make, with the `add_box` you have used since the level. One of this week's exercises asks you to add a front sight yourself.

Here is every box. **Y is up**, as always in this project. The gun points down **-Z**, so "length" is the Z size.

| Box | Center (x, y, z) | Size (x, y, z) | Material | Clay colour in the figures |
| --- | ---------------- | -------------- | -------- | -------------------------- |
| `Receiver` | (0, 0, 0) | 0.09 × 0.12 × 0.26 | `body` | light grey |
| `Barrel` | (0, 0.035, -0.45) | 0.045 × 0.05 × 0.62 | `body` | light grey |
| `Tube` | (0, -0.025, -0.42) | 0.04 × 0.04 × 0.55 | `trim` | dark grey |
| `Forend` | (0, -0.02, -0.22) | 0.075 × 0.06 × 0.16 | `wood` | tan |
| `Guard` | (0, -0.08, 0.02) | 0.05 × 0.03 × 0.1 | `trim` | dark grey |
| `Grip` | (0, -0.11, 0.11) | 0.055 × 0.13 × 0.08 | `wood` | tan |
| `Stock` | (0, -0.04, 0.3) | 0.06 × 0.1 × 0.3 | `wood` | tan |

Every X center is 0. So the gun is the same on its left side and its right side.

### Where does each box start and stop?

A box's low edge is its center less half its size. Its high edge is its center plus half its size. Do that for the Z axis, the gun's length:

| Box | Z center | Z size | Runs from | to |
| --- | -------- | ------ | --------- | -- |
| `Barrel` | -0.45 | 0.62 | -0.76 | -0.14 |
| `Tube` | -0.42 | 0.55 | -0.695 | -0.145 |
| `Forend` | -0.22 | 0.16 | -0.30 | -0.14 |
| `Receiver` | 0 | 0.26 | -0.13 | 0.13 |
| `Guard` | 0.02 | 0.1 | -0.03 | 0.07 |
| `Grip` | 0.11 | 0.08 | 0.07 | 0.15 |
| `Stock` | 0.3 | 0.3 | 0.15 | 0.45 |

The front of the gun, the **muzzle**, is at z = -0.76. The back of the stock is at z = 0.45. So the whole gun is 0.45 + 0.76 = **1.21 m** long.

> **Stop and predict:** the barrel stops at z = -0.14. The receiver starts at z = -0.13. Do they touch?

They do not. There is a gap of 0.01 m, one centimeter, between the back of the barrel and the front of the receiver. You can see it in Figure 2 below as a thin dark line. The stock and the receiver do not touch either: the stock starts at 0.15 and the receiver ends at 0.13. The grip fills that step, because it runs from 0.07 to 0.15 and reaches up into the receiver.

> **Look deeper:** the level and the door were built from **binary fractions**: halves, quarters, eighths, down to 1/64 of a meter. The gun is not. Its numbers are plain centimeters, such as 0.09 and 0.62. A number like 0.09 cannot be stored exactly in a `float`; the computer keeps the nearest value it can. For the level that would matter, because walls must meet exactly. For the gun it does not: nothing has to line up with it, and it is never mirrored against anything.

### The origin: where the gun is "held"

The **origin** of a model is its point (0, 0, 0). When the game draws a model "at" a place, the origin is the point that lands there.

The receiver is centered on the origin. So the origin is in the middle of the gun's steel body, a little in front of the grip. 0.76 m of gun reaches forward from it, and 0.45 m reaches back. Remember that. In Part 6 the game hangs the gun in front of your eye **by its origin**, so the barrel reaches forward into the view and the stock reaches back toward you.

### The six clay figures

The figures below were rendered by the small script `gun_figs.py` in this week's folder. It builds the gun one box at a time in plain colours, so you can see the shape without the textures. The gun hangs in the air over a grey floor. The muzzle is to the right.

![One light grey box hanging over a grey floor.](img/WEEK026-FIG01.png)

**Figure 1.** The receiver alone: one box, 0.09 m wide, 0.12 m tall and 0.26 m long. It is about the size of a brick.

![The receiver with a long thin bar running to the right from its upper half.](img/WEEK026-FIG02.png)

**Figure 2.** The barrel added. It is the long thin bar on the right, level with the top of the receiver. Look for the thin dark line between the two boxes: that is the one-centimeter gap.

![The same, with a darker thin bar under the barrel.](img/WEEK026-FIG03.png)

**Figure 3.** The magazine tube added: the darker bar under the barrel. It is a little shorter than the barrel, so the barrel sticks out past it at the muzzle.

![The same, with a short tan block wrapped round the near end of the dark bar.](img/WEEK026-FIG04.png)

**Figure 4.** The forend added: the short tan block. It is wider and taller than the tube, so the tube runs through the middle of it and comes out of its front.

![The same, with a small dark block under the receiver and a tan block hanging down at the back.](img/WEEK026-FIG05.png)

**Figure 5.** The trigger guard and the grip added. The guard is the small dark block under the receiver. The grip is the tan block that hangs down at the back.

![The whole gun in plain colours, with a long tan block at the back.](img/WEEK026-FIG06.png)

**Figure 6.** The stock added: the long tan block on the left. All seven boxes are now in place. This is the whole shape of the gun.

---

## Part 3: `build_gun` Line by Line

The gun is built by one short function in `engine/build_props.py`. Here it is in full:

```python
def build_gun(mats: dict[str, bpy.types.Material]) -> None:
    """Build the pump shotgun the player holds, pointing down -Z.

    It is modelled centred near its grip, barrel reaching forward, so the engine
    can hang it off the camera. Steel barrel, tube and receiver; wood forend,
    grip and stock. Every part is textured.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    bl.add_box("Receiver", (0.0, 0.0, 0.0), (0.09, 0.12, 0.26), mats["body"])
    bl.add_box("Barrel", (0.0, 0.035, -0.45), (0.045, 0.05, 0.62), mats["body"])
    bl.add_box("Tube", (0.0, -0.025, -0.42), (0.04, 0.04, 0.55), mats["trim"])
    bl.add_box("Forend", (0.0, -0.02, -0.22), (0.075, 0.06, 0.16), mats["wood"])
    bl.add_box("Guard", (0.0, -0.08, 0.02), (0.05, 0.03, 0.1), mats["trim"])
    bl.add_box("Grip", (0.0, -0.11, 0.11), (0.055, 0.13, 0.08), mats["wood"])
    bl.add_box("Stock", (0.0, -0.04, 0.3), (0.06, 0.1, 0.3), mats["wood"])
```

### Breaking Down the Code

```python
def build_gun(mats: dict[str, bpy.types.Material]) -> None:
```

This starts a function named `build_gun`. It takes one parameter, `mats`, the dictionary of prop materials that looks a material up by a short name such as `"wood"`. `-> None` says the function hands nothing back. It does its work by adding objects to the Blender scene.

```python
    """Build the pump shotgun the player holds, pointing down -Z.

    It is modelled centred near its grip, barrel reaching forward, so the engine
    can hang it off the camera. Steel barrel, tube and receiver; wood forend,
    grip and stock. Every part is textured.
    ...
    """
```

The docstring. Python ignores it when running. It states the two design rules of this model: the gun **points down -Z**, and its origin is **near the grip** so the engine can hang it off the camera by that point. Both rules are promises to the C code. If you turned the gun round in Blender, the game would hold it backward.

```python
    bl.add_box("Receiver", (0.0, 0.0, 0.0), (0.09, 0.12, 0.26), mats["body"])
```

`bl` is the module `build_level.py`. `bl.add_box` is the same function that built the walls and the door. It takes a name, the box's **center**, the box's **size**, and a material. This line adds the receiver, centered on the origin, in the `body` material. Without this line the gun has no middle, and the origin sits in empty air.

```python
    bl.add_box("Barrel", (0.0, 0.035, -0.45), (0.045, 0.05, 0.62), mats["body"])
```

The barrel. Its center is 0.035 m above the origin and 0.45 m in front of it. Its top is at 0.035 + 0.025 = 0.06, the same height as the top of the receiver (0.12 / 2 = 0.06). So the barrel runs level with the receiver's top, as you saw in Figure 2. It uses the same `body` steel.

```python
    bl.add_box("Tube", (0.0, -0.025, -0.42), (0.04, 0.04, 0.55), mats["trim"])
```

The magazine tube, a square bar 0.04 m on a side, 0.025 m below the origin. It uses `trim`, not `body`. You will see in a moment that this week those two names lead to the same texture set.

```python
    bl.add_box("Forend", (0.0, -0.02, -0.22), (0.075, 0.06, 0.16), mats["wood"])
```

The forend, in wood. It is 0.075 m wide and 0.06 m tall, which is bigger both ways than the tube's 0.04 by 0.04. So the forend **wraps** the tube: the tube passes through the inside of it. This matters in Part 7.

```python
    bl.add_box("Guard", (0.0, -0.08, 0.02), (0.05, 0.03, 0.1), mats["trim"])
```

The trigger guard: a small block under the receiver. Its top is at -0.08 + 0.015 = -0.065. The receiver's underside is at -0.06. So the guard hangs half a centimeter below the receiver.

```python
    bl.add_box("Grip", (0.0, -0.11, 0.11), (0.055, 0.13, 0.08), mats["wood"])
```

The grip, in wood. It is 0.13 m tall. Its top is at -0.11 + 0.065 = -0.045, which is **above** the receiver's underside at -0.06. So the top of the grip is sunk a little way into the receiver. That is the same trick as the door's panel in Week 20: let one box pass into another, and the join is hidden inside.

```python
    bl.add_box("Stock", (0.0, -0.04, 0.3), (0.06, 0.1, 0.3), mats["wood"])
```

The stock, in wood: 0.3 m long, starting where the grip ends. It is the last box. The function ends here. It returns nothing.

> **Watch out:** `build_door` ended with `bl.check_coplanar()`, the test that stops the build if two boxes show the same plane. `build_gun` does **not** call it. The script `gun_figs.py` does call it, on the same seven boxes, and it prints `coplanar check: 7 boxes, 0 visible coplanar pairs`. So the gun is clean, but nothing in the real build proves it. If you change a number in `build_gun`, check it yourself.

### The materials: `PROP_SETS`

`mats["body"]`, `mats["trim"]` and `mats["wood"]` come from a table near the top of `build_props.py`. Here are the three rows the gun uses, and the function that turns the table into materials:

```python
PROP_SETS: dict[str, tuple[str, tuple[float, float, float]]] = {
    "body": ("MetalPlates004", (1.0, 1.0, 1.0)),    # the gun: dark panelled steel
    ...
    "trim": ("MetalPlates004", (1.0, 1.0, 1.0)),    # dark raised panels and caps
    ...
    "wood": ("Wood062", (1.0, 1.0, 1.0)),           # the gun's furniture
}


def prop_materials() -> dict[str, bpy.types.Material]:
    mats = {}
    for key, (set_name, tint) in PROP_SETS.items():
        mats[key] = bl.make_material(key, set_name, 1.0 if key != "wood" else 0.0)
        if tint != (1.0, 1.0, 1.0):
            bl.tint_material(mats[key], tint)
    return mats
```

(The table has ten rows. The other seven belong to the drone, the door, the gear and the exit. The docstring of `prop_materials` is left out here.)

```python
    "body": ("MetalPlates004", (1.0, 1.0, 1.0)),    # the gun: dark panelled steel
```

Each row has a short key, then a pair. The first of the pair is the name of a **texture set**: a folder in `engine/textures/` that holds a colour picture, a roughness picture, a metalness picture and a normal map. `MetalPlates004` is dark steel plate with thin grooves between the plates. The second of the pair is a **tint**: three numbers that the colour is multiplied by. (1.0, 1.0, 1.0) means "no change".

```python
    "trim": ("MetalPlates004", (1.0, 1.0, 1.0)),    # dark raised panels and caps
```

`trim` leads to the same set, with the same tint. So on the gun, `body` and `trim` look the same. The two names are kept apart because other props use them for different jobs, and because you can now change the gun's body without changing the door's panel.

```python
    "wood": ("Wood062", (1.0, 1.0, 1.0)),           # the gun's furniture
```

`Wood062` is a dark, straight-grained wood. The wooden parts of a gun are called its **furniture**.

```python
    mats = {}
    for key, (set_name, tint) in PROP_SETS.items():
```

Start with an empty dictionary, then walk every row of the table. Each turn of the loop unpacks one row into three names: `key`, `set_name` and `tint`.

```python
        mats[key] = bl.make_material(key, set_name, 1.0 if key != "wood" else 0.0)
```

`bl.make_material` is the function that dressed the level's surfaces. It wires the set's pictures into a Blender material. Its third argument is the **metalness** to use if the set has no metalness picture. `MetalPlates004` has one, so for the steel the number is ignored. `Wood062` has none. So the wood gets the number, and `1.0 if key != "wood" else 0.0` gives it 0.0: wood is not a metal. Without that small test the stock would shine like chrome.

```python
        if tint != (1.0, 1.0, 1.0):
            bl.tint_material(mats[key], tint)
    return mats
```

If a row asks for a tint, bake it into the colour picture. None of the gun's three rows does, so these lines do nothing for the gun. Then the finished dictionary is handed back.

### Round edges for a small thing: the 1/256 bevel

`build_gun` only makes the boxes. As you saw in Week 20, the function `build_one` does the rest for every prop: it clears the scene, calls the builder, bevels every edge, lays out the textures and exports the file.

```python
def build_one(name: str, builder, bevel: float = bl.BEVEL) -> None:
    bl.clear_scene()
    builder(prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    export_glb(name)
```

```python
def build_one(name: str, builder, bevel: float = bl.BEVEL) -> None:
```

The third parameter, `bevel`, has a **default value**: `bl.BEVEL`, which is 0.015625, or 1/64 of a meter. A default value is what a parameter gets when the caller leaves it out. The door left it out, so the door's edges are rounded by 1/64 m.

Now look at how `main` calls it for the gun:

```python
    build_one("gun", build_gun, 0.00390625)
```

The gun does **not** leave it out. It asks for 0.00390625, which is **1/256 of a meter**: four times finer. Why?

A bevel cuts into **both** sides of an edge. Take the magazine tube. It is 0.04 m wide.

```
   the tube from the front, 0.04 m wide

   1/64 m bevel (0.015625)              1/256 m bevel (0.00390625)

      ..--------..                       .----------------------.
    /              \                     |                      |
   |                |                    |                      |
   |                |                    |                      |
    \              /                     |                      |
      ''--------''                       '----------------------'

   flat left: 0.04 - 2 x 0.015625        flat left: 0.04 - 2 x 0.00390625
            = 0.00875 m (22%)                     = 0.0321875 m (80%)
```

| Bevel | Cut from each side | Flat face left on a 0.04 m bar | What it looks like |
| ----- | ------------------ | ------------------------------ | ------------------ |
| 1/64 m | 0.015625 | 0.00875 m, about a fifth | A round rod |
| 1/256 m | 0.00390625 | 0.0321875 m, about four fifths | A square bar with soft edges |

On a door 2.5 m wide, a 1/64 m bevel is a hairline. On a bar 0.04 m wide, the same bevel eats nearly the whole face. A bevel must be small **compared with the thing it is on**.

![The finished gun in dark steel and wood, with crisp, slightly softened edges.](img/WEEK026-FIG07.png)

**Figure 7.** The finished gun, built by the real `build_gun` with its real materials and the 1/256 m bevel. The steel parts are dark, with thin lines where the texture's plates meet. The forend, grip and stock are brown wood with the grain running up and down. Every part still looks like a box, with edges that catch a little light.

![The same gun with heavily rounded parts: the barrel and tube look like round rods.](img/WEEK026-FIG08.png)

**Figure 8.** The same gun with the standard 1/64 m bevel. The barrel and the tube have turned into round rods. The receiver has become a rounded lump. The guard is a small pill. Nothing is wrong with the picture. It is simply a different gun from the seven square boxes that `build_gun` describes. That is why the gun asks for the finer bevel.

> **Look deeper:** the rotor from Week 24 gets the same treatment: `build_one("rotor", build_rotor, 0.00390625)`. Its blades are only 1/64 m thick, so a 1/64 m bevel would leave nothing of them at all.

### Laying on the textures: `uv_all` and `own_uv`

A **UV map** says which part of a flat picture goes on which part of a 3D shape. After the bevel, `build_one` calls `bl.uv_all()`, which gives every mesh its UV map with `uv_box`. The start of `uv_box` is:

```python
    mesh = obj.data
    if obj.get("own_uv"):
        return
```

```python
    if obj.get("own_uv"):
        return
```

Every Blender object can carry small named notes, called **custom properties**. `obj.get("own_uv")` reads the note named `own_uv`, and gives `None` if there is no such note. If the note is there, `uv_box` returns at once and leaves the object's UV map alone.

Who writes that note? The round shapes of `build_props.py` do. Look at the end of `add_cyl`, the cylinder helper you used for the drone:

```python
    cyl["own_uv"] = True
```

Blender gives a new cylinder, ring or ball a good UV map of its own, wrapped round the curve. `own_uv` means "keep it". Without the note, `uv_box` would flatten a picture onto the curve from one side and smear it.

Now the point for this week: **the gun never sets `own_uv`**. All seven parts are made with `add_box`, and `add_box` does not write the note. So `uv_box` carries on past the `return` and lays the texture on each box the same way it did for the walls: straight on to each face, at a scale of 2 m of surface for one copy of the picture.

| Shape | Made by | Sets `own_uv`? | UV map comes from |
| ----- | ------- | -------------- | ----------------- |
| Box | `bl.add_box` | No | `uv_box`: projected straight on to each face |
| Cylinder | `add_cyl` | Yes | Blender's own wrap |
| Ring | `add_ring` | Yes | Blender's own wrap |
| Ball | `add_ball` | Yes | Blender's own wrap |

The whole gun is 1.21 m long, and one copy of the picture covers 2 m. So each part shows only a small piece of its texture. That is why the steel in Figure 7 looks so plain, with just a few of the plate grooves crossing it.

### Run the build headless

From the `engine` folder:

```
cd engine
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_props.py
```

`--background` keeps Blender's window shut. The script rebuilds every prop and writes each file again, the gun last. The finished `engine/assets/gun.glb` is about 8 MB. Almost all of that is the texture pictures packed inside it.

> **Watch out:** `build_props.py` overwrites the files in `engine/assets/`. That is fine: it writes the same files again. But if you have changed a number in `build_gun`, the game's gun changes with it.

### Render the figures yourself

The eight figures above come from `gun_figs.py` in this week's folder. It is modelled on `door_figs.py` from Week 20: it adds `../engine` to Python's search path, imports `build_level.py`, `build_props.py` and the render studio `book_render.py`, and calls their real functions. From the `WEEK026` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python gun_figs.py
```

It writes `img/WEEK026-FIG01.png` to `img/WEEK026-FIG08.png`. It does not touch the game's files. Among Blender's own lines you will see this one, printed after the sixth figure:

```
coplanar check: 7 boxes, 0 visible coplanar pairs
```

The heart of the script is one table and one loop:

```python
STEPS: tuple[tuple[str, tuple[float, float, float], tuple[float, float, float], tuple[float, float, float], bool], ...] = (
    ("Receiver", (0.0, 0.0, 0.0), (0.09, 0.12, 0.26), STEEL, True),
    ("Barrel", (0.0, 0.035, -0.45), (0.045, 0.05, 0.62), STEEL, True),
    ("Tube", (0.0, -0.025, -0.42), (0.04, 0.04, 0.55), DARK, True),
    ("Forend", (0.0, -0.02, -0.22), (0.075, 0.06, 0.16), WOOD, True),
    ("Guard", (0.0, -0.08, 0.02), (0.05, 0.03, 0.1), DARK, False),
    ("Grip", (0.0, -0.11, 0.11), (0.055, 0.13, 0.08), WOOD, True),
    ("Stock", (0.0, -0.04, 0.3), (0.06, 0.1, 0.3), WOOD, True),
)
```

Each row is one box: its name, its center, its size, its clay colour, and `True` if a figure should be rendered after it. The centers and sizes are the same numbers as in `build_gun`. The guard's row says `False`, so the guard and the grip share Figure 5.

```python
def build_clay_gun() -> int:
    fresh_studio()
    number = 0
    for name, center, size, rgb, render in STEPS:
        bl.add_box(name, center, size, clay(f"Clay{name}", rgb))
        if render:
            number += 1
            shot(number)
    bl.check_coplanar()
    return number
```

| Line | What it does |
| ---- | ------------ |
| `fresh_studio()` | Empties the scene and sets up the floor, the lights and the camera. |
| `number = 0` | No figures yet. |
| `for name, center, size, rgb, render in STEPS:` | Walks the table, unpacking one row into five names. |
| `bl.add_box(name, center, size, clay(f"Clay{name}", rgb))` | Adds the box with the engine's own `add_box`, in a plain clay material of the row's colour. |
| `if render:` | Only some rows ask for a figure. |
| `number += 1` and `shot(number)` | Count the figure and render it. |
| `bl.check_coplanar()` | Test the seven boxes for faces that would fight. This prints the line you saw above. |
| `return number` | Hands back 6, so the two textured figures can be numbered 7 and 8. |

The last two figures come from `build_real_gun`, which does what `build_one` does but renders a picture where `build_one` exports a file:

```python
def build_real_gun(number: int, bevel: float) -> None:
    fresh_studio()
    bp.build_gun(bp.prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    shot(number)
```

`main` calls it twice: once with `FINE_BEVEL` (0.00390625) for Figure 7 and once with `bl.BEVEL` (0.015625) for Figure 8. One number is the only difference between the two pictures.

> **Try it:** change the `0.62` in the `Barrel` row of `STEPS` to `0.9`, and its center from `-0.45` to `-0.59`, so the back of the barrel stays where it was. Run the script and look at Figure 6. You have made a long-barrelled gun in two numbers.

---

## Part 4: The Same Gun by Hand in the Blender Window

A script gives the same result every time. But you should also be able to build this gun with the mouse. Here is every click. Save your work under a new name, such as `gun_mine.glb`, so you do not replace the game's gun until you are happy.

> **Watch out:** Blender's own window treats **Z** as up. This project treats **Y** as up, and the gun points down -Z. So when you type these numbers, the gun will look as if it is pointing **straight down** at Blender's floor grid, with the stock in the air. That is correct. The export step at the end keeps the axes as you typed them, and the game holds the gun level.

### Step 1: an empty scene

1. Open Blender. Choose **File > New > General**.
2. Move the mouse over the 3D view. Press **A** to select everything, then **X** and choose **Delete**. The starting cube, camera and light are gone.
3. Press **N** to open the side panel, and click its **Item** tab. You will type every number here.

### Step 2: the receiver

1. Press **Shift+A** and choose **Mesh > Cube**. A 2 m cube appears at the center. It is far bigger than a gun; the next step shrinks it.
2. In the **Item** tab, under **Dimensions**, type **X** `0.09`, **Y** `0.12`, **Z** `0.26`. Press **Tab** to move from box to box.
3. Check that **Location** is `0`, `0`, `0`.
4. Press **Ctrl+A** and choose **Scale**. This **applies the scale**, so the bevel later works in true meters.
5. Press **F2**, type `Receiver`, and press **Return**.
6. The gun is small. Press the **period key on the number pad** (or choose **View > Frame Selected**) to zoom in on it.

You now have Figure 1.

### Step 3: the other six boxes

Do the same five things for each row of this table: **Shift+A**, **Mesh > Cube**; type the **Dimensions**; type the **Location**; **Ctrl+A**, **Scale**; **F2** and the name.

| Name | Location X | Location Y | Location Z | Dimensions X | Dimensions Y | Dimensions Z | You now have |
| ---- | ---------- | ---------- | ---------- | ------------ | ------------ | ------------ | ------------ |
| `Barrel` | 0 | 0.035 | -0.45 | 0.045 | 0.05 | 0.62 | Figure 2 |
| `Tube` | 0 | -0.025 | -0.42 | 0.04 | 0.04 | 0.55 | Figure 3 |
| `Forend` | 0 | -0.02 | -0.22 | 0.075 | 0.06 | 0.16 | Figure 4 |
| `Guard` | 0 | -0.08 | 0.02 | 0.05 | 0.03 | 0.1 | |
| `Grip` | 0 | -0.11 | 0.11 | 0.055 | 0.13 | 0.08 | Figure 5 |
| `Stock` | 0 | -0.04 | 0.3 | 0.06 | 0.1 | 0.3 | Figure 6 |

> **Watch out:** a new cube appears at the **3D cursor**, which starts at the center. If you have clicked somewhere with **Shift+right-click**, the cursor has moved, and new cubes will appear there. Press **Shift+C** to send the cursor back to the center.

Orbit the view (hold the middle mouse button and drag, or drag with two fingers on a trackpad) and check the gun against Figure 6. Look for the one-centimeter gap between the barrel and the receiver. If it is there, your numbers are right.

### Step 4: round the edges, finely

Do this for each of the seven objects:

1. Click the object to select it.
2. In the **Properties** editor on the right, click the blue wrench icon (**Modifiers**).
3. Click **Add Modifier > Generate > Bevel**. Set **Amount** to `0.00390625 m` and **Segments** to `2`. Set **Limit Method** to **Angle** and the angle to `40°`.
4. Click **Add Modifier > Normals > Weighted Normal**.
5. In the 3D view, right-click the object and choose **Shade Smooth**.

> **Try it:** on the `Tube` only, change the bevel's **Amount** to `0.015625 m` and watch the square bar turn into a round rod, as in Figure 8. Then put it back.

### Step 5: materials

Give each object its material the way you did for the level's surfaces: select the object, open the **Material** tab (the red ball icon), click **New**, and connect the colour, roughness, metalness and normal pictures of the texture set to the **Principled BSDF** node.

| Objects | Texture set in `engine/textures/` | Metalness |
| ------- | --------------------------------- | --------- |
| `Receiver`, `Barrel`, `Tube`, `Guard` | `MetalPlates004` | From the set's metalness picture |
| `Forend`, `Grip`, `Stock` | `Wood062` | No picture: set **Metallic** to `0` |

Make each material once and reuse it: for the second steel object, click the material drop-down beside **New** and pick the steel you already made.

### Step 6: export

1. Choose **File > Export > glTF 2.0 (.glb/.gltf)**.
2. On the right of the file window, set **Format** to **glTF Binary (.glb)**.
3. Open **Transform** and **untick +Y Up**. This keeps your Y as the game's up and your -Z as the gun's front.
4. Open **Data > Mesh** and tick **Tangents**. The shader needs them for the normal map.
5. In the same **Mesh** section, make sure **Apply Modifiers** is ticked, so the bevel is saved into the file.
6. Name the file `gun_mine.glb`, choose the `engine/assets` folder, and click **Export glTF 2.0**.

| By hand | In the script |
| ------- | ------------- |
| Shift+A, Mesh, Cube, type Dimensions and Location, apply Scale | `bl.add_box(name, center, size, material)` |
| Bevel 0.00390625 and Weighted Normal modifiers, Shade Smooth | `bl.bevel_all(width=0.00390625)` |
| Wire the pictures into a Principled BSDF | `bl.make_material(key, set_name, metallic)` |
| File, Export, glTF 2.0, untick +Y Up | `export_glb("gun")` |

> **Look deeper:** by hand you type 42 numbers for the seven boxes, and nothing checks them. In the script the same 42 numbers sit in seven lines that you can read at a glance. That is the best reason to prefer the script once you know what each click does.

---
## Part 5: The Viewmodel Idea

### What is a viewmodel?

Hold your hand out in front of your face and turn your head. Your hand stays in the same place in your view. Walk across the room. It is still there. Your hand is not fixed to the room. It is fixed to **you**.

A **viewmodel** is a model drawn that way: at a fixed place in front of the camera, whatever the camera does. The player's gun in a first-person game is the classic viewmodel.

```
   top view: the gun is NOT at a place in the room

        looking up the map                 looking right
        (yaw = 0)                          (yaw = 90 degrees)

              ^                                 gun
              |  gun                         you  >====
              |  ||                          o------------>
              |  ||                         
              o                             
             you

   Turn round, and the gun swings round with you.
   It is always the same distance ahead, to the right and below.
```

### Two ways to do it

There are two ways to make a gun stay put on the screen.

| Way | How | Used here? |
| --- | --- | ---------- |
| **Draw it on the screen** | Draw the gun after `EndMode3D`, like the HUD text, with its own fixed camera | No |
| **Carry it in the world** | Every frame, work out the point in the **world** that is just in front of the eye, and draw the gun there, in the same 3D scene as the walls | **Yes** |

This game uses the second way. The gun is drawn **inside** `BeginMode3D` ... `EndMode3D`, through the same camera as the level, with the same shader and the same light. Each frame the game asks: "Where is the eye, and which way is it looking? Then the gun belongs **here**." It moves the gun there and draws it.

So the opening line of this week, "the gun is not in the world", needs one honest correction. For the length of one frame the gun **is** at a real point in the world. LLDB will show you its x, y and z in Week 26a. But that point is worked out from the eye, it is thrown away after the frame, and no other part of the game ever asks where the gun is. The drones do not bump into it. The walls do not stop it. It is in the world only for the purpose of being drawn.

> **Look deeper:** the first way gives the gun its own camera, so it never goes through a wall and its size on screen never changes with the game's field of view. The second way is less code and the gun is lit by the room it is in. The price of the second way is the subject of Part 8.

### What the game has to work out each frame

Two things:

```
   +------------------ every frame ------------------+
   |                                                 |
   |  1. WHERE:   a point p, in front of the eye,    |
   |              a little right and a little down   |
   |              (game_gun_pos)                     |
   |                                                 |
   |  2. FACING:  turn the model so its barrel       |
   |              points where the eye is looking    |
   |              (game_gun_place)                   |
   |                                                 |
   +-------------------------------------------------+
```

Both come from three arrows.

---

## Part 6: Forward, Right and Up

### Three arrows that travel with the eye

The world has three fixed directions: X, Y and Z. Your **view** has three directions of its own, and they turn when you turn:

| Arrow | Name in the code | Points |
| ----- | ---------------- | ------ |
| **Forward** | `f` | Out of your eye, at the middle of the screen |
| **Right** | `r` | To the right-hand edge of the screen |
| **Up** | `u` | To the top edge of the screen |

Each is a **unit vector**: an arrow of length 1, as in Week 25. The three are at right angles to each other. Together they are called a **basis**: three arrows that let you describe any direction as "so much of this one, so much of that one, so much of the third".

```
                u (up)
                ^
                |
                |
                o--------> r (right)
               /
              /
             v
            (toward you: the opposite of f)

   f points away from you, into the screen.
```

### Forward: from yaw and pitch

You have had `f` since Week 12. It is `player_forward` in `player.c`:

```c
    float cp = cosf(player->pitch);
    return (Vector3){ sinf(player->yaw) * cp, sinf(player->pitch), -cosf(player->yaw) * cp };
```

**Yaw** is the angle you have turned left or right. **Pitch** is the angle you are looking up or down. Both are in radians. With yaw 0 and pitch 0 this gives (0, 0, -1): straight up the map, toward negative Z.

### Right: one cross product

The **cross product** of two arrows is a third arrow at right angles to both. You saw one line that uses it in Week 11, when you first met `Vector3Normalize`, but not the rule behind it. Here is the rule. For `a × b`:

```
   x = a.y * b.z - a.z * b.y
   y = a.z * b.x - a.x * b.z
   z = a.x * b.y - a.y * b.x
```

The right arrow must be at right angles to forward, and it must lie flat, which means at right angles to the world's "straight up", (0, 1, 0). One cross product does both:

```
   r = f × (0, 1, 0)        then normalize
```

Put (0, 1, 0) in for `b` and the rule shrinks to almost nothing:

```
   x = f.y * 0 - f.z * 1 = -f.z
   y = f.z * 0 - f.x * 0 =  0
   z = f.x * 1 - f.y * 0 =  f.x

   r = (-f.z, 0, f.x)
```

The y part is always 0, so `r` is always flat. But its length is not 1 when you look up or down, because `f.x` and `f.z` both shrink as the pitch grows. So the code **normalizes** it: divides it by its own length to make it a unit vector again.

### Up: one more cross product

```
   u = r × f
```

`r` and `f` are both unit vectors at right angles to each other, so `u` comes out with length 1 by itself. It needs no normalizing.

`u` is **not** always (0, 1, 0). When you look level, it is. When you tilt your head back, the "top of the screen" tilts back with you, and `u` leans. That is exactly what you want: "below the eye" for the gun should mean "toward the bottom of the screen", not "toward the floor".

> **Watch out:** the order of a cross product matters. `f × (0, 1, 0)` points right. `(0, 1, 0) × f` points **left**. Swap the two and the gun moves to your left hand and is drawn inside out.

### The offsets: three small numbers

Now the gun's place is one line of arithmetic. Start at the eye and take three steps:

```
   p = eye + 0.42 * f      forward, so it is in front of you
           + 0.16 * r      right, so it is in your right hand
           - 0.22 * u      down, so it does not block the middle of the view
```

| Step | Along | How far | In the code |
| ---- | ----- | ------- | ----------- |
| Forward | `f` | 0.42 m | `float reach = 0.42f;` |
| Right | `r` | 0.16 m | `Vector3Scale(r, 0.16f)` |
| Down | `u` | 0.22 m (so the scale is -0.22) | `Vector3Scale(u, -0.22f)` |

`p` is where the gun's **origin** goes: the middle of the receiver, from Part 2.

```
   what the eye sees                         side view

   +--------------------------------+         eye
   |                                |          o - - - - - - - - - -> f
   |               + (middle)       |          |
   |               .                |          | 0.22 down
   |               . 0.22 down      |          |
   |               .                |          v     0.42 forward
   |               ....> p          |          +------------------> p
   |              0.16 right        |               (and 0.16 to the
   +--------------------------------+                right, out of the page)
```

The three numbers are hand-picked, not worked out from a rule. The way to choose numbers like these is to change one, run the game, and look. They are the first thing to play with in this week's exercises.

### One placement worked through: looking straight ahead

Take the very first frame of the game. `player_init` puts the eye at (0, 1.7, 0) with yaw 0 and pitch 0.

**Step 1: forward.**

```
   f = (sin 0 * cos 0,  sin 0,  -cos 0 * cos 0) = (0, 0, -1)
```

**Step 2: right.** Use the short form `(-f.z, 0, f.x)`:

```
   r = (-(-1), 0, 0) = (1, 0, 0)        length 1 already
```

**Step 3: up.** `u = r × f` with r = (1, 0, 0) and f = (0, 0, -1):

```
   x = r.y * f.z - r.z * f.y = 0 * -1 - 0 * 0  = 0
   y = r.z * f.x - r.x * f.z = 0 * 0  - 1 * -1 = 1
   z = r.x * f.y - r.y * f.x = 1 * 0  - 0 * 0  = 0

   u = (0, 1, 0)
```

**Step 4: the point.**

```
   p = (0, 1.7, 0) + 0.42 * (0, 0, -1) + 0.16 * (1, 0, 0) - 0.22 * (0, 1, 0)

   x = 0   + 0     + 0.16 - 0    =  0.16
   y = 1.7 + 0     + 0    - 0.22 =  1.48
   z = 0   - 0.42  + 0    - 0    = -0.42

   p = (0.16, 1.48, -0.42)
```

The gun's origin is 0.16 m to the right of the middle of room A, 1.48 m above the floor, and 0.42 m up the map from you. In Week 26a you will stop the game on this very frame and LLDB will print `(x = 0.159999996, y = 1.48000002, z = -0.419999987)`: the same three numbers, as near as a `float` can hold them.

> **Stop and predict:** how far is `p` from the eye? The three steps are at right angles, so use the Pythagorean theorem in 3D: the square root of (0.42² + 0.16² + 0.22²).

That is the square root of 0.1764 + 0.0256 + 0.0484 = 0.2504, which is about **0.5004 m**. The gun's origin is always half a meter from your eye. It cannot be anything else, whichever way you turn, because the three steps never change length.

### A second placement: turned and looking up

Now turn right by 0.5 radians (about 29 degrees) and look up by 0.3 radians (about 17 degrees). The eye is still at (0, 1.7, 0). To four places, sin 0.5 = 0.4794, cos 0.5 = 0.8776, sin 0.3 = 0.2955 and cos 0.3 = 0.9553.

| Step | Sum | Result |
| ---- | --- | ------ |
| `f` | (0.4794 × 0.9553, 0.2955, -0.8776 × 0.9553) | (0.4580, 0.2955, -0.8384) |
| `(-f.z, 0, f.x)` | | (0.8384, 0, 0.4580), length 0.9553 |
| `r` | divide by 0.9553 | (0.8776, 0, 0.4794) |
| `u = r × f` | x = 0 × -0.8384 - 0.4794 × 0.2955 | -0.1417 |
| | y = 0.4794 × 0.4580 - 0.8776 × -0.8384 | 0.9553 |
| | z = 0.8776 × 0.2955 - 0 × 0.4580 | 0.2593 |

Look at `r`: it is (cos 0.5, 0, sin 0.5). The pitch has dropped out of it completely. Normalizing did that. And look at `u`: it is no longer (0, 1, 0). It leans back (x and z are no longer 0) because your head is tilted back.

```
   p.x = 0   + 0.42 *  0.4580 + 0.16 * 0.8776 - 0.22 * -0.1417 = 0.3639
   p.y = 1.7 + 0.42 *  0.2955 + 0.16 * 0      - 0.22 *  0.9553 = 1.6139
   p.z = 0   + 0.42 * -0.8384 + 0.16 * 0.4794 - 0.22 *  0.2593 = -0.3325
```

LLDB, on the real program with the same yaw and pitch, prints `(x = 0.363948137, y = 1.61394441, z = -0.332469851)`. And the distance from the eye to that point is 0.500399828: still half a meter.

### Where does that land on the screen?

> **Look deeper:** you can work out the pixel. The camera's `fovy` is 70 degrees, so the view reaches 35 degrees above and below the middle. At 0.42 m in front of the eye, half the height of the view is 0.42 × tan 35° = 0.42 × 0.7002 = 0.294 m. The window is 1600 by 900, which is 16 wide for every 9 tall, so half the width is 0.294 × 16 / 9 = 0.523 m. The gun's origin is 0.16 m right of the middle, which is 0.16 / 0.523 = 0.306 of the way to the right edge: pixel 800 + 0.306 × 800 = **1045** across. It is 0.22 m below the middle, which is 0.22 / 0.294 = 0.748 of the way to the bottom edge: pixel 450 + 0.748 × 450 = **787** down. Find the point (1045, 787) in any screenshot in Part 12. It is on the big steel block, the receiver.

---

## Part 7: Turning the Gun: One Matrix

### Why `DrawModelEx` is not enough

Until now every prop was drawn with `DrawModelEx`. It takes a position, **one** axis and **one** angle. That was enough for a door: a door only ever turns about the upright Y axis.

The gun must follow your yaw (a turn about Y) **and** your pitch (a tilt up or down) at once. One axis and one angle cannot say that simply. But you already have something better than angles. You have `r`, `u` and `f`: the three directions the gun's own axes should point along.

| The model's own axis | In Blender it is | It must end up pointing along |
| -------------------- | ---------------- | ----------------------------- |
| +X | The gun's right side | `r`, the view's right |
| +Y | The gun's top | `u`, the view's up |
| +Z | The gun's **back** (the stock end) | `-f`, toward you |

Read the last row again. The gun points down **-Z**. So its +Z is its back. For the barrel (-Z) to point forward (`f`), the model's +Z must point backward: `-f`.

### What is a matrix?

A **matrix**, as in Week 18, is a grid of numbers that moves, turns or scales a point. raylib's `Matrix` is a 4 by 4 grid, 16 numbers. Every `Model` has one, in the field `transform`. Before a model is drawn, every corner of every triangle in it is pushed through that matrix.

The matrix the gun needs is easy to read, because each **column** has one plain job:

```
              column 1     column 2     column 3     column 4

   row x   |  r.x * s      u.x * s     -f.x * s        p.x   |
   row y   |  r.y * s      u.y * s     -f.y * s        p.y   |
   row z   |  r.z * s      u.z * s     -f.z * s        p.z   |
   row 4   |    0            0            0             1    |

              where the     where the    where the     where the
              model's +X    model's +Y   model's +Z    model's
              goes          goes         goes          origin goes
```

`s` is the **scale**, 0.85. Multiplying a column by `s` makes the model that much bigger or smaller along that axis. All three columns use the same `s`, so the gun shrinks evenly to 85% of its Blender size.

The matrix turns a point (x, y, z) of the model into a point in the world like this:

```
   world = p + s * (x * r + y * u - z * f)
```

In words: start at `p`. Go the model's x along `r`, its y along `u`, and its z **backward** along `f`. Shrink all of that by `s`.

### The model's scale: why 0.85?

In Blender the gun is 1.21 m long. The game draws it a little smaller, at 0.85 of its size, so it takes up less of the lower right of the screen: 1.21 × 0.85 = **1.03 m**.

| Part | In the model | × 0.85 | Where that puts it |
| ---- | ------------ | ------ | ------------------ |
| Muzzle | 0.76 m in front of the origin | 0.646 m | 0.42 + 0.646 = **1.07 m** in front of the eye |
| Back of the stock | 0.45 m behind the origin | 0.3825 m | 0.42 - 0.3825 = **0.04 m** in front of the eye |

So the gun runs from just in front of your eye to a little over a meter ahead.

### One matrix worked through

Take the first frame again: r = (1, 0, 0), u = (0, 1, 0), f = (0, 0, -1), p = (0.16, 1.48, -0.42), s = 0.85.

```
              col 1    col 2    col 3    col 4

   row x   |  0.85      0        0       0.16  |
   row y   |  0         0.85     0       1.48  |
   row z   |  0         0        0.85   -0.42  |
   row 4   |  0         0        0       1     |
```

Column 3 is `-f * s` = -(0, 0, -1) × 0.85 = (0, 0, 0.85). No turning at all: when you face up the map, the model's axes already match the world's. The matrix only shrinks the gun and moves it to `p`.

Now push the **muzzle** through it. In the model, the middle of the barrel's front end is at (0, 0.035, -0.76):

```
   world = p + 0.85 * (0 * r + 0.035 * u - (-0.76) * f)
         = (0.16, 1.48, -0.42) + 0.85 * ((0, 0.035, 0) + (0, 0, -0.76))
         = (0.16, 1.48 + 0.02975, -0.42 - 0.646)
         = (0.16, 1.50975, -1.066)
```

The muzzle is 1.066 m up the map from you, 0.16 m to the right, and about 0.19 m below your eye. That matches the table above.

For the second placement (yaw 0.5, pitch 0.3) the first column is `r * s` = (0.8776, 0, 0.4794) × 0.85 = (0.7459, 0, 0.4075). LLDB prints `m0 = 0.745945215` and `m2 = 0.407511741` for that frame. You will see all 16 numbers in Week 26a.

### How raylib stores the 16 numbers

One detail trips everybody up once. raylib names the 16 fields `m0` to `m15`, and it numbers them **down the columns**: `m0`, `m1`, `m2`, `m3` are the first column. But it **declares** them in the struct across the rows:

```c
typedef struct Matrix {
    float m0, m4, m8, m12;  // Matrix first row (4 components)
    float m1, m5, m9, m13;  // Matrix second row (4 components)
    float m2, m6, m10, m14; // Matrix third row (4 components)
    float m3, m7, m11, m15; // Matrix fourth row (4 components)
} Matrix;
```

When you fill a struct with `{ ... }`, the values go into the fields **in the order they are declared**. So the first four values you write fill `m0, m4, m8, m12`, which is the first **row**. The result is that you can type the grid exactly as you would draw it on paper, row by row:

```c
    Matrix m = { r.x * s, u.x * s, -f.x * s, p.x, r.y * s, u.y * s, -f.y * s, p.y,
                 r.z * s, u.z * s, -f.z * s, p.z, 0.0f, 0.0f, 0.0f, 1.0f };
```

The code formatter has wrapped it after the eighth value, so it does not look like a grid. It is one: four values for row x, four for row y, four for row z, and `0, 0, 0, 1` for the last row.

---

## Part 8: Drawn Last, on a Cleared Depth Buffer

### The problem: a meter of gun, and a wall 0.35 m away

The muzzle is 1.07 m in front of your eye. But `PLAYER_RADIUS` is 0.35: you can walk until your eye is 0.35 m from a wall. Then about 0.7 m of gun is **on the other side of the wall's face**.

```
   side view, standing against a wall

                        wall
                        |####
    eye                 |####
     o                  |####
       \                |####
        ===stock==[receiver]=====barrel========>
                        |####        ^
                        |####        this part of the gun
     <----- 0.35 m ---->|####        is inside the wall
```

Recall the **depth buffer** from Week 11. For every pixel, the graphics card remembers how far away the nearest thing drawn there is. When it is asked to draw a new pixel, it runs the **depth test**: is the new thing nearer than what is already there? If not, the new pixel is thrown away.

The wall is nearer than the barrel. So the depth test throws the barrel away. The gun looks as if it has been pushed into the plaster and sawn off.

### The cure: forget the distances, keep the picture

The graphics card holds two things for every pixel: a **colour** (the picture you see) and a **depth** (how far away that colour is). The depth test reads only the depth. So just before the gun is drawn, the game **erases the depths and keeps the colours**.

```
                      colour buffer              depth buffer

   after the world    wall, floor, drones        their distances
   the clear          wall, floor, drones        "nothing is here"
   after the gun      the same, gun on top       the gun's distances
```

Now every pixel of the gun is nearer than "nothing", so no wall can reject it. And the depth test is still **on**, so while the gun is being drawn its own parts hide each other by distance, as they should: the receiver hides the end of the magazine tube, and the forend wraps round it.

```c
static void game_draw_viewmodel(Game *game)
{
    rlDrawRenderBatchActive();
    rlColorMask(false, false, false, false);
    rlClearScreenBuffers();  // colour is masked, so only the depth is cleared
    rlColorMask(true, true, true, true);
    game_draw_gun(game);
}
```

Two things must still be true:

1. **The gun must be drawn last.** The clear only forgets what has been drawn **before** it. A wall drawn after the gun would be compared with the gun's distances, and a near wall would be painted over the gun again. So `game_draw_viewmodel` is the last call inside `BeginMode3D` ... `EndMode3D`.
2. **The colour mask must be opened again** before the gun is drawn. Otherwise the gun would write no colour, and you would not see it.

Nothing else needs putting back. The next frame's `ClearBackground` clears both buffers as usual.

### What is `rlgl`, and what is a render batch?

The functions that begin `rl` come from **rlgl**, the thin layer inside raylib that talks to the graphics card. You get them with `#include <rlgl.h>`. Most raylib programs never need it. This is the first time the book reaches below the ordinary raylib functions.

| Function | What it does |
| -------- | ------------ |
| `rlColorMask(r, g, b, a)` | Says which parts of a colour may be written: red, green, blue, alpha. All four `false`: nothing that follows can change the picture. |
| `rlClearScreenBuffers()` | Clears the colour buffer **and** the depth buffer. With the colour mask shut, only the depth is cleared. |
| `rlDrawRenderBatchActive()` | Draws, right now, everything that raylib has been saving up. |

A **colour mask** is that set of four yes-or-no switches. It works like masking tape over the parts of a wall you do not want painted.

The last function in the table needs a word. When you call `DrawText`, `DrawLine` or `DrawSphere`, raylib does not draw at once. It adds the shape to a list called the **render batch**, and sends the whole list to the graphics card in one go later. That is faster. But "later" is a problem here: a shape from the world that was saved up **before** the clear would be drawn **after** it, with no depths left to hide it.

`rlDrawRenderBatchActive()` empties the list: draw now what you have saved. So the order is:

```
   rlDrawRenderBatchActive();    draw everything saved so far, with the world's depths
   rlColorMask(all false);       shut the colour mask
   rlClearScreenBuffers();       erase the depths (the colours are safe)
   rlColorMask(all true);        open the mask
   game_draw_gun(game);          the gun goes on top of everything
```

> **Look deeper:** a model drawn with `DrawModel` is **not** saved up. It goes to the graphics card at once. This week nothing in the world is saved up either, so the flush has nothing to do. It costs almost nothing, and it keeps the function right whatever is drawn before it.

### See it work

These pictures were taken with this week's program. In the first two, the player stands in room A with the eye 0.4 m from the west wall, facing it and looking slightly up.

![A plaster wall fills the view; the whole gun is drawn over it at the lower right.](img/WEEK026-FIG09.png)

**Figure 9.** The real program. The depths are cleared before the gun is drawn, so the whole gun appears over the wall: the barrel, the tube under it and the receiver are all there, although most of them are "inside" the plaster.

![The same wall; only a short dark block is left at the lower right.](img/WEEK026-FIG10.png)

**Figure 10.** An experiment: the same view with the line `rlClearScreenBuffers();` taken out. The world's depths are still there, and the depth test throws away every part of the gun that is behind the wall's face. All that is left is the back end of the receiver, the 0.09 m or so that is still on your side of the wall.

![An enlarged view of the gun in the game: a big steel block with two long bars running away from it, and a brown wooden block on its left.](img/WEEK026-FIG11.png)

**Figure 11.** The real program, enlarged (this is the lower right of Figure 14). The gun's parts hide each other properly. The big steel receiver covers the back end of the magazine tube, and the forend is a clear brown block on the left, wrapped round the tube. That is the depth test, still doing its job.

![A nearly black screen with only the gun and the two lines of HUD text.](img/WEEK026-FIG12.png)

**Figure 12.** Another experiment: the first `rlColorMask` line, the one with `false`, taken out. Now the clear erases the colours too. The whole world is gone and only the gun is left, on the near-black of `ClearBackground`. This is why the mask is there.

### What it costs, and what it does not

| | Clear the depths first (the engine) | No clear (Figure 10) |
| - | ----------------------------------- | -------------------- |
| Against a wall | The whole gun shows | The gun is cut off |
| The gun's own parts | Hide each other correctly | Hide each other correctly |
| Things drawn after the gun | Cannot be hidden by the world, only by the gun | As usual |

The price is in the last row: after the clear, the card no longer knows where the walls are. That does not matter here, because nothing from the world is drawn after the gun. The HUD is flat text on the screen and never asks about depth.

> **Watch out:** because the depth test is on while the gun is drawn, two of its faces in the same plane **would** fight (z-fighting, Week 17). `build_gun` never calls `check_coplanar`, but `gun_figs.py` does, on the same seven boxes, and finds no such pair. If you change the gun, run that check.

### One more surprise: the wood you never see

Look at Figure 7 again. Nearly half the gun's length is wood: the grip and the long stock. Now look at any picture from the game. Where are they?

They are below the bottom of the screen. The gun's origin sits at pixel 787 of 900 down the screen (Part 6). The grip hangs **below** the origin and the stock reaches **back** from it, toward your eye, where things spread out fast on the screen. Both fall just under the bottom edge. The only wood you see is the forend, up beside the tube.

The stock and the grip are in the file, they are loaded, and they are drawn every frame. You just cannot see them from where the gun is held. Many games do not bother to model the parts of a viewmodel that the player can never see. This one keeps them, so the gun is a whole gun in Figure 7, and so you can bring them into view yourself by changing the three offsets.

---
## Part 9: The Code of This Week

### Where does the gun go in a frame?

```
   +------------------------- one frame --------------------------+
   |  UPDATE                                                      |
   |    game_move        walk, collide, slide the doors, footsteps|
   |    game_use         E: a door, or the exit                   |
   |    game_pickups     collect a piece                          |
   |    game_combat      fly the drones                           |
   |  DRAW                                                        |
   |    world_draw       the level                                |
   |    game_draw_doors, game_draw_items, game_draw_exit          |
   |    game_draw_combat the drones and their rotors              |
   |    game_draw_viewmodel   the gun, LAST, depths cleared  NEW  |
   |    game_hud         "Pieces: 0 / 3   Drones: 8"              |
   +--------------------------------------------------------------+
```

Nothing new happens in the update half. The gun has no state, so there is nothing to update. Everything new is in the draw half, and it is one line in the list.

The files `box`, `world`, `player`, `door`, `item`, `sfx` and `drone` are in this week's folder exactly as you left them in Week 25. They are not printed again. There is no new module this week. The three files below are the whole of the change.

### What is new in `game.h` and `game.c`

Everything from Week 25 is still there, unchanged. This week only **adds**. Here is every addition.

| File | Where | What was added |
| ---- | ----- | -------------- |
| `game.h` | `struct Game` | One field: `Model gun;` |
| `game.c` | The includes | `#include <rlgl.h>` |
| `game.c` | `game_make_models` | One line that loads `gun.glb` |
| `game.c` | New declaration | `static void game_draw_gun(Game *game);` |
| `game.c` | New function `game_draw_viewmodel` | Clears only the depth buffer, then draws the gun |
| `game.c` | `game_draw_world` | One line: `if (!game->won) game_draw_viewmodel(game);` |
| `game.c` | New function `game_gun_place` | Builds the matrix that turns and moves the gun |
| `game.c` | New function `game_gun_pos` | Works out the point `p` |
| `game.c` | New function `game_draw_gun` | Calls the two above, then `DrawModel` |
| `game.c` | `game_drop_models` | One line that unloads the gun |

Two comments and the window's title also changed their wording. No other line moved.

### What is left for Week 27

The four gun functions are taken from the finished game, `engine/game.c`. In the finished game, two of them also read the weapon's timers, which do not exist until next week. So two lines are simpler here than they will be, and a few things are missing. This is the exact list.

| In this week's `game.c` | In the finished game | Why it waits |
| ----------------------- | -------------------- | ------------ |
| `float reach = 0.42f;` | `float reach = 0.42f - game->weapon.cooldown * 0.06f;` | The **kick**: after a shot the gun is pulled back toward you. With no `weapon` there is no cooldown, so the kick is taken as zero. |
| `game_draw_gun` ends after `DrawModel` | One more line draws the **muzzle flash** while `game->weapon.muzzle` is above zero | There is no shot to flash for. |
| No `game_gun_flash` | A function that draws two bright balls at the muzzle | The same. |
| No `game_crosshair` | A small cross in the middle of the screen | It belongs with aiming and shooting. |
| No `weapon.h`, `weapon.c`, `game_fire` | The shotgun's timers, the click, the aim cone, the hit | That is Week 27. |

Because the names and the order of the functions are already the finished game's, next week changes one line, adds one line, and adds new functions. It moves nothing.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 26: the player, the doors, the pieces,
 *       the exit, the sounds, the drones and now the shotgun in your hands.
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
| The five `#include "..."` lines | The struct below holds doors, drones, pieces, a player and sounds, so it must know all five types. None is new. |
| `Player player;` | The player: a position, a yaw and a pitch. The gun is placed from these three. |
| `Door doors[DOOR_MAX];` and `int door_count;` | The doors, from Week 20. |
| `Item items[ITEM_MAX];` and `int item_count;` | The pieces to collect, from Week 21. |
| `Drone drones[DRONE_MAX];` and `int drone_count;` | The drones, from Week 25. |
| `Model door_model;`, `Model item_model;`, `Model exit_model;` | The door, the gear and the exit pillar. |
| `Model drone;` and `Model rotor;` | The drone body and one rotor, from Week 25. |
| `Model gun;` | **New.** The shotgun's shape and textures, loaded from `gun.glb`. A `Model` also holds the `transform` matrix that this week's code rewrites every frame. |
| `Sfx sfx;` | The sounds, from Week 23. |
| `int won;` | 1 once you have won, from Week 22. This week it also decides whether the gun is drawn. |
| `float step_walked;` | The distance walked since the last footstep sound, from Week 23. |
| `game_start`, `game_run`, `game_stop` | The three public functions. `main` calls only these. |

One field. That is the whole change to the header. There is no gun position, no gun angle. Those are worked out each frame and never stored.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 26: the player, the doors, the pieces,
 *       the exit, the sounds, the drones and now the shotgun in your hands.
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
    InitWindow(1600, 900, "C From Zero - Week 26: The Shotgun");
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
 * @param game The game whose player drives the placement.
 * @param f The camera's forward axis.
 * @return The world-space point to place the gun at.
 */
static Vector3 game_gun_pos(Game *game, Vector3 f)
{
    Camera3D cam = player_camera(&game->player);
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
    float reach = 0.42f;
    Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));
    p = Vector3Add(p, Vector3Scale(r, 0.16f));
    return Vector3Add(p, Vector3Scale(u, -0.22f));
}

/**
 * @brief Draw the first-person shotgun, hung off the camera.
 * @param game The game whose gun to draw.
 * @return Nothing.
 */
static void game_draw_gun(Game *game)
{
    Vector3 f = player_forward(&game->player);
    Vector3 p = game_gun_pos(game, f);
    game_gun_place(&game->gun, f, p);
    DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);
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

Each function is named in bold, in the order it appears in the file. Functions that have not changed since Week 25 get a short reminder. The new ones are walked line by line.

**The includes and the values at the top**

```c
#include "game.h"

#include "world.h"

#include <raymath.h>
#include <rlgl.h>
```

`game.h` first, then `world.h` for the level functions, then the system headers. `raymath.h` gives the vector functions: `Vector3Distance` from earlier weeks, and this week `Vector3Add`, `Vector3Scale`, `Vector3Normalize` and `Vector3CrossProduct`. `rlgl.h` is **new**. It declares the three `rl` functions of Part 8. Leave it out and the compiler stops with an error at `rlDrawRenderBatchActive`, because it has never heard of that name.

`EXIT_SPOT`, `FRAME_MAX`, `EXIT_RANGE` and `STEP_STRIDE` are unchanged: where the exit stands, the longest step one frame may take, how near you must be to use the exit, and how far you walk between footstep sounds.

**`game_open_window`**

Unchanged, except for the window's title. `SetConfigFlags(FLAG_MSAA_4X_HINT)` asks for smooth edges. `InitWindow` opens a window 1600 by 900. `SetTargetFPS(60)` asks for 60 frames a second. `DisableCursor` hides the pointer and keeps it in the window so the mouse can aim.

**`game_crisp_tex`, `game_crisp` and `game_prop_model`**

Unchanged. `game_crisp_tex` leaves at once if a texture slot is empty; otherwise it makes mipmaps and chooses the sharpest filtering. `game_crisp` hands it every one of the 12 texture slots of every material of a model. `game_prop_model` loads a `.glb` file, sharpens its textures, gives every material the shader that lights the level, and calls `world_mute_metal` so that non-metals do not shine like metal. The gun is the sixth model to go through it without one new line.

**`game_make_models`**

```c
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
    game->exit_model = game_prop_model("assets/exit.glb");
    game->drone = game_prop_model("assets/drone.glb");
    game->rotor = game_prop_model("assets/rotor.glb");
    game->gun = game_prop_model("assets/gun.glb");
```

The first five lines are from earlier weeks. The last is **new**. It loads the gun you built in Parts 2 to 4 and keeps it in `game->gun`. The path is relative, so it is looked up in `engine/assets`, where `main.c` has made the program stand. Because the gun goes through `game_prop_model`, it is lit by the same shader as the walls. Leave this line out and `game->gun` holds whatever happened to be in memory, and drawing it may well crash.

**`game_reset_state` and `game_reset`**

Unchanged. `game_reset_state` sets `won` and `step_walked` to 0. `game_reset` puts the player, the doors, the pieces and the drones back to the start. There is no line for the gun, because the gun has nothing to reset.

**`game_footsteps`, `game_move`, `game_try_exit`, `game_use`, `game_pickups`**

All unchanged. `game_move` remembers where you were, turns and walks you, pushes you out of walls and shut doors, slides the doors, and hands the distance you really moved to `game_footsteps`. `game_use` handles E: a door if one is in reach, or else the exit. `game_pickups` collects a piece you are standing on.

**`game_combat` and `game_update`**

Unchanged. `game_combat` flies the drones with `drones_update`. `game_update` leaves at once if the game is won; otherwise it calls move, use, pickups and combat. Notice that nothing in the update half mentions the gun.

**`game_draw_door`, `game_draw_doors`, `game_draw_item`, `game_draw_items`, `game_draw_exit`**

All unchanged. Each draws one kind of prop with `DrawModelEx`: a position, the Y axis, an angle, a scale and a tint.

**`game_draw_rotor`, `game_draw_drone`, `game_draw_drones`, `game_draw_combat`**

All unchanged from Week 25. One drone is a body and four rotors, with neighbouring rotors turning opposite ways.

**The forward declaration** (new)

```c
/** Hang the textured shotgun off the camera; defined below. */
static void game_draw_gun(Game *game);
```

This line ends in a semicolon, not a body. It is a **forward declaration**: it tells the compiler that a function named `game_draw_gun` exists, what it takes and what it returns, before the function itself appears.

It is needed because of the order of the file. The compiler reads from the top down. `game_draw_viewmodel`, just below, calls `game_draw_gun`. But the body of `game_draw_gun` is a hundred lines further down, after the HUD functions. Without this line the compiler would reach the call, not know the name, and stop with an error.

Why not just move the function up? Because this file keeps the same order as the finished game's `game.c`. In a header, every declaration is a forward declaration. This is the same thing, done inside one `.c` file, and marked `static` because the function is private to this file.

**`game_draw_viewmodel`** (new)

```c
static void game_draw_viewmodel(Game *game)
{
    rlDrawRenderBatchActive();
    rlColorMask(false, false, false, false);
    rlClearScreenBuffers();  // colour is masked, so only the depth is cleared
    rlColorMask(true, true, true, true);
    game_draw_gun(game);
}
```

```c
    rlDrawRenderBatchActive();
```

Draw, now, every shape raylib has saved up in its render batch. Anything saved up belongs to the world, and it must be drawn while the world's depths are still there. This week nothing is waiting, so the line has nothing to do.

```c
    rlColorMask(false, false, false, false);
```

Shut the colour mask. The four arguments are red, green, blue and alpha. From here until it is opened again, nothing can change a pixel's colour. Take this line out and you get Figure 12.

```c
    rlClearScreenBuffers();  // colour is masked, so only the depth is cleared
```

Clear the screen buffers. The function would clear both, but the colours are masked, so only the depths are erased. This one line is what keeps the gun from being cut off by a wall. Take it out and you get Figure 10.

```c
    rlColorMask(true, true, true, true);
```

Open the mask. Without this line the gun would be drawn and leave no colour at all.

```c
    game_draw_gun(game);
```

Draw the gun. The depth test is on, as it has been all along, so the gun's seven meshes hide each other by distance.

**`game_draw_world`**

```c
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    game_draw_items(game);
    game_draw_exit(game);
    game_draw_combat(game);
    if (!game->won) game_draw_viewmodel(game);
    EndMode3D();
```

One **new** line, the seventh. Two things about it matter.

First, **where** it is: after every other draw call, and still before `EndMode3D`. Last, because the clear forgets only what is already drawn, so the world must be finished first. Inside the 3D block, because the gun is drawn through the same camera as the level.

Second, the `if`. `!game->won` is true while you are still playing. Once you have won, the gun is no longer drawn, and the "YOU WIN" message stands over a clear view of the level.

**`game_hud_win`, `game_hud_play`, `game_hud_end`**

All unchanged. The big win message, the line `Pieces: 0 / 3   Drones: 8` with the grey hint under it, and the function that picks between them.

**`game_gun_place`** (new)

```c
static void game_gun_place(Model *gun, Vector3 f, Vector3 p)
{
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
    float s = 0.85f;
    Matrix m = { r.x * s, u.x * s, -f.x * s, p.x, r.y * s, u.y * s, -f.y * s, p.y,
                 r.z * s, u.z * s, -f.z * s, p.z, 0.0f, 0.0f, 0.0f, 1.0f };
    gun->transform = m;
}
```

This function turns the model to face where you look and moves it to `p`. It takes the gun as a **pointer**, `Model *gun`, because it must change the real model's `transform` and not a copy.

```c
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
```

The right arrow, from Part 6. Read it from the inside out. `(Vector3){ 0, 1, 0 }` is the world's straight up. `Vector3CrossProduct(f, ...)` gives an arrow at right angles to both forward and straight up: it points to your right. `Vector3Normalize` makes its length exactly 1.

```c
    Vector3 u = Vector3CrossProduct(r, f);
```

The up arrow: at right angles to right and to forward. Its length is already 1.

```c
    float s = 0.85f;
```

The scale. The gun is drawn at 85% of the size it was built. Change this one number to make the gun bigger or smaller on the screen.

```c
    Matrix m = { r.x * s, u.x * s, -f.x * s, p.x, r.y * s, u.y * s, -f.y * s, p.y,
                 r.z * s, u.z * s, -f.z * s, p.z, 0.0f, 0.0f, 0.0f, 1.0f };
```

The 16 numbers of Part 7, typed row by row. The first four are row x: the x parts of `r`, `u` and `-f`, each times `s`, then `p.x`. The next four are row y. The next four are row z. The last four are always `0, 0, 0, 1`. Read down the columns and you get `r`, `u`, `-f` and `p`: where the model's +X, +Y, +Z and origin go. The minus signs on the `f` terms are what point the barrel forward.

```c
    gun->transform = m;
```

Store the matrix in the model. `->` is used because `gun` is a pointer. From now until the next frame overwrites it, the model carries this placement with it.

**`game_gun_pos`** (new)

```c
static Vector3 game_gun_pos(Game *game, Vector3 f)
{
    Camera3D cam = player_camera(&game->player);
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
    float reach = 0.42f;
    Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));
    p = Vector3Add(p, Vector3Scale(r, 0.16f));
    return Vector3Add(p, Vector3Scale(u, -0.22f));
}
```

This function works out the point `p`. It returns it as a `Vector3`.

```c
    Camera3D cam = player_camera(&game->player);
```

Build the same camera that `game_draw` built for this frame. Only one thing is wanted from it: `cam.position`, the eye. That is the same point as `game->player.position`. Asking the camera for it makes the meaning plain: the gun hangs off the **camera**.

```c
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
```

The same two lines as in `game_gun_place`. Each function works the arrows out for itself, so each can be read, and tested, on its own.

```c
    float reach = 0.42f;
```

How far in front of the eye the gun hangs: 0.42 m. It has a name, and a line of its own, because in the finished game this is the one number that **changes**: next week the kick is subtracted from it. This week it is a plain 0.42.

```c
    Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));
```

`Vector3Scale(f, reach)` is the forward arrow made 0.42 long. `Vector3Add` adds it to the eye. `p` is now the point 0.42 m straight in front of the eye: the middle of the screen.

```c
    p = Vector3Add(p, Vector3Scale(r, 0.16f));
```

Move `p` 0.16 m to the right.

```c
    return Vector3Add(p, Vector3Scale(u, -0.22f));
```

Move it 0.22 m **down**: the scale is negative, so the up arrow is turned over. Hand the finished point back. These three lines are the sum `p = eye + 0.42 f + 0.16 r - 0.22 u` from Part 6, one step to a line.

**`game_draw_gun`** (new)

```c
static void game_draw_gun(Game *game)
{
    Vector3 f = player_forward(&game->player);
    Vector3 p = game_gun_pos(game, f);
    game_gun_place(&game->gun, f, p);
    DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);
}
```

This is the body that the forward declaration promised.

```c
    Vector3 f = player_forward(&game->player);
```

The forward arrow, from the player's yaw and pitch. Everything else follows from this one arrow and the eye.

```c
    Vector3 p = game_gun_pos(game, f);
```

Where to hang the gun.

```c
    game_gun_place(&game->gun, f, p);
```

Turn and move the model. `&game->gun` is the **address** of the model, so `game_gun_place` writes into the real one.

```c
    DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);
```

Draw it. `DrawModel` takes four arguments:

| Argument | Value here | Meaning |
| -------- | ---------- | ------- |
| The model | `game->gun` | What to draw, with its `transform` |
| The position | `(Vector3){ 0, 0, 0 }` | Move it by nothing |
| The scale | `1.0f` | Scale it by nothing |
| The tint | `WHITE` | No colour change |

The position is zero and the scale is one **on purpose**. `DrawModel` applies its own position and scale as well as the model's `transform`. The `transform` already holds the whole placement, so `DrawModel` is told to add nothing. If you passed `p` here as well, the gun would be moved twice and land a long way off.

**`game_hud`, `game_draw`, `game_frame`, `game_start`, `game_run`**

All unchanged. `game_draw` builds the camera, clears the screen, draws the 3D world (which now ends with the gun) and then the HUD on top. `game_start` opens the window, loads the level, the sounds and the models, and resets.

**`game_drop_models` and `game_stop`**

```c
    UnloadModel(game->rotor);
    UnloadModel(game->gun);
```

One **new** line at the end of `game_drop_models` gives the gun's meshes and textures back. `game_stop` is unchanged.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 26 game: step into the engine folder for the
 *       assets, open the game, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 26 game: walk the level, gun in hand.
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

Only the two comments changed. The code is the same six lines as last week.

| Line | What it does |
| ---- | ------------ |
| `#include "game.h"` | Brings in `Game` and, through it, `raylib.h`. |
| `Game game;` | The one variable that holds the whole game, the gun's model included. |
| `ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));` | Steps from the folder that holds the program into `../engine`, so that `assets/gun.glb` is found. |
| `game_start(&game);` | Opens the window and loads everything. |
| `game_run(&game);` | Runs frames until the window closes. |
| `game_stop(&game);` | Unloads everything and closes the window. |
| `return 0;` | Ends the program with success. |

---

## Part 10: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the game with the shotgun in view.
#
# BRIEF:
# make        builds gun, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := gun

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
| `PROGRAM := gun` | The name of the program to build. |
| `CC := cc` | The compiler: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on every warning, and look for headers in `../lib/include`. That folder holds `raylib.h`, `raymath.h` and this week's new `rlgl.h`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library. The `rl` functions are inside it too, so nothing new is linked. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs. The `\` joins the first line to the next. |
| `SOURCES := main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c` | Every C file of the week. It is the same list as Week 25: the gun added no file. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `gun`. |
| `$(PROGRAM): $(SOURCES)` | `gun` depends on the nine C files. If any is newer than `gun`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the target, `gun`. This line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not names of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the game with the shotgun in view.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, gun.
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
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o gun
echo "Built: gun"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./gun
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="..."` and `FRAMEWORKS="..."` | The same two lists as in the `Makefile`. |
| `cc -std=c17 ... -o gun` | The same compile-and-link command, written out in full. |
| `echo "Built: gun"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./gun; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 11: Build and Run It

From the `WEEK026` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o gun
```

Now run it:

```
./gun
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** the gun is seven boxes in three materials, but two of those materials use the same steel pictures. When raylib loads `gun.glb`, how many meshes will it count, and how many materials?

raylib prints several hundred lines as it loads. Here are the ones that name a model, in order. The start of each folder path is different on every Mac, so it is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../CFZME/WEEK026/../engine
INFO: FILEIO: [assets/level.glb] File loaded successfully
INFO:     > Meshes count: 1
INFO:     > Materials count: 8 (+1 default)
INFO: FILEIO: [assets/door.glb] File loaded successfully
INFO:     > Meshes count: 3
INFO:     > Materials count: 3 (+1 default)
INFO: FILEIO: [assets/item.glb] File loaded successfully
INFO:     > Meshes count: 10
INFO:     > Materials count: 2 (+1 default)
INFO: FILEIO: [assets/exit.glb] File loaded successfully
INFO:     > Meshes count: 7
INFO:     > Materials count: 2 (+1 default)
INFO: FILEIO: [assets/drone.glb] File loaded successfully
INFO:     > Meshes count: 30
INFO:     > Materials count: 4 (+1 default)
INFO: FILEIO: [assets/rotor.glb] File loaded successfully
INFO:     > Meshes count: 2
INFO:     > Materials count: 2 (+1 default)
INFO: FILEIO: [assets/gun.glb] File loaded successfully
INFO:     > Meshes count: 7
INFO:     > Materials count: 3 (+1 default)
```

| Line | What it proves |
| ---- | -------------- |
| `Working Directory: .../WEEK026/../engine` | The `ChangeDirectory` line in `main.c` ran first. |
| `[assets/gun.glb] File loaded successfully` | The new line in `game_make_models` ran, and the file was found. It is the last model loaded, because it is the last line of the function. |
| `Meshes count: 7` | Seven boxes in Blender became seven meshes in C. |
| `Materials count: 3 (+1 default)` | `body`, `wood` and `trim`. They stay three separate materials even though `body` and `trim` share their pictures. raylib adds one plain default material of its own in front, which makes four. |

> **Watch out:** as in earlier weeks, macOS may print one line that begins `UNSUPPORTED (log once): POSSIBLE ISSUE: unit 4`. It comes from the Mac's graphics driver, not from your code. The shader has a place for the level's lightmap picture, and the props have no lightmap.

Now play:

1. Do nothing. Look at the lower right of the screen. The gun is there, pointing up the room.
2. Move the mouse left and right. The room swings past. The gun does not move on the screen at all.
3. Look up at the ceiling, then down at the floor. The gun still does not move.
4. Walk up to a wall with **W** until you stop. The gun is drawn over the wall, whole.
5. Click the mouse. Nothing happens. The gun cannot fire until next week.
6. The drones still come for you, and you still cannot stop them. Next week you can.

---

## Part 12: Watch It Run

These three pictures were taken in **this week's program**, with the eye at the starting point in the middle of room A. Only the yaw and the pitch differ. Each shows the same HUD: `Pieces: 0 / 3   Drones: 8`, with the grey hint line under it.

![Room A straight ahead: a shut door, a gold gear on a black pedestal, a red drone on each side, and the gun at the lower right.](img/WEEK026-FIG13.png)

**Figure 13.** Looking straight ahead: yaw 0, pitch 0. This is the placement you worked through in Part 6. Look for:

- The gun at the lower right. The big dark block nearest you is the receiver. The two thin bars running away from it, up and to the left, are the barrel (upper) and the magazine tube (lower).
- The barrel runs toward the middle of the view, where the gold gear floats over its black pedestal. The gun is to the right of the eye and below it, but it is turned the same way the eye is.
- A red drone on each side, already part of the way across the room toward you, each with four rotors. You have a gun in view and drones ahead of it, and no way yet to join the two.
- A small brown block on the left of the receiver: the wooden forend. The grip and the stock are below the bottom edge of the picture.

![Looking down and to the right at the checkered floor, with a drone in the far corner and a door on the right; the gun is in the same place.](img/WEEK026-FIG14.png)

**Figure 14.** Turned right by 0.9 radians (about 52 degrees) and looking down by 0.45 radians (about 26 degrees). Look for:

- Everything in the world has moved. The floor fills the view, a drone hovers by the crates in the far corner, and a door with its red lock plate is at the upper right.
- The gun has **not** moved. It is in exactly the same place on the screen, at the same size and the same angle, as in Figure 13. Hold a ruler to both pictures and check: the muzzle is at the same pixel.
- A brown block just left of the receiver, below the thinner bars. That is the wooden forend. Figure 11 is this part of this picture, enlarged.

![Looking up and to the left at the ceiling and the top of a wall, with a drone low in the view; the gun is in the same place.](img/WEEK026-FIG15.png)

**Figure 15.** Turned left by 0.6 radians (about 34 degrees) and looking up by 0.5 radians (about 29 degrees). Look for:

- The dark ceiling and its beam fill the top of the view. A drone is low in the middle, and the door and the gold gear are at the lower right, partly behind the gun.
- The gun, once more, is in the same place. In the world it has swung up and round with your head: its barrel now points up at the ceiling. On the screen nothing about it has changed.
- The gun is drawn **over** the door and the gear. It was drawn last.

Three different views of the world, and one unchanging gun. That is what "glued to the camera" means, and it is the whole job of `game_gun_pos` and `game_gun_place`.

---

## Your Turn

**1. Easy: a left-handed gun.** In `game_gun_pos`, change `0.16f` to `-0.16f`. Predict first: where will the gun be on the screen? Rebuild and look. Put it back when you are done.

**2. Easy: a bigger gun.** In `game_gun_place`, change `s` from `0.85f` to `1.5f`. Rebuild. What happens to the end of the barrel, and why does the receiver stay where it was?

**3. Medium: show me the wood.** In `game_gun_pos`, change `reach` from `0.42f` to `0.7f`. Rebuild and look at the gun. What has come into view? Then change the other two offsets until you like the look of it, and write down the three numbers you settle on. Why does pushing the gun further away bring more of it into view?

**4. Medium: saw the gun off.** Put `//` in front of the line `rlClearScreenBuffers();` in `game_draw_viewmodel`. Rebuild, walk up to a wall and look at the gun. Then stand in the open and look at the gun again. What changes against the wall, and what does not change in the open? Why? Take the `//` out again.

**5. Medium: a gun that bobs.** Make the gun rise and fall a little as you walk. In `game_gun_pos`, add one line that works out `float bob = 0.01f * sinf(game->step_walked * 3.5f);` and add `bob` to the `-0.22f`. Count your lines: the function must still be within the eight-line rule. What makes the gun stop bobbing when you stand still?

**6. Hard: lower the gun at a wall.** A person carrying a long gun lowers it when they step up to a wall. Make the game do the same. Write a `static` function `game_gun_drop(Game *game, Vector3 f)` that returns how far below the eye to hang the gun: `-0.34f` if the point 1.07 m in front of the eye (where the muzzle is) is inside a wall, else `-0.22f`. Use its answer in the last line of `game_gun_pos`. Hint: copy the point, hand the copy to `world_collide` with a tiny radius such as `0.01f`, and see whether the copy moved.

**7. Game: a front sight.** Copy `gun_figs.py` to a new name. Add an eighth row to its `STEPS` table: a small box named `Sight` that stands on top of the barrel near the muzzle. Work out its center and size yourself from the barrel's numbers in Part 2. Render the figures. What does the coplanar check print now? Then slide the sight forward until its front face is exactly level with the muzzle, at z = -0.76, and run it again. What happens, and why?

---

## Review

1. What is a viewmodel, and how is it different from a drone?
2. Name the seven boxes of the gun. Which three are wood?
3. Why does the gun use a bevel of 1/256 m when the door uses 1/64 m?
4. What does `own_uv` mean, which helpers set it, and why does the gun never set it?
5. Write the sum that gives the gun's point `p` from the eye and the arrows `f`, `r` and `u`.
6. How is `r` made from `f`, and why must it be normalized?
7. In the matrix that `game_gun_place` builds, what does each of the four columns hold? Why do the `f` terms carry a minus sign?
8. Why is the gun drawn last, and what would you see if the depth buffer were not cleared first?
9. Why is the colour mask shut while the buffers are cleared, and why is the depth test left on?
10. This week's `reach` is `0.42f`. What will it be next week, and why is it not that already?

The answers are at the end of the book.

---

## Key Takeaways

1. A viewmodel belongs to the view, not to the world. It is placed from the eye, fresh, every frame.
2. A held gun needs no state of its own. Its place is the eye plus three fixed steps: forward, right and down.
3. Forward comes from yaw and pitch. Right is forward crossed with straight up, normalized. Up is right crossed with forward.
4. Three steps at right angles keep the gun the same distance from the eye, whichever way you turn.
5. A matrix whose columns are right, up, back and the point turns a model to face any way and moves it there, all at once.
6. A model's origin and the way it points are a promise between Blender and C. This gun points down -Z with its origin in the receiver.
7. A bevel must be small compared with the thing it is on. The standard bevel turned a small square bar into a round rod.
8. Draw the viewmodel last, on a cleared depth buffer, and no wall can cut it off.
9. Leave the depth test on, and the viewmodel's own parts still hide each other.
10. Flush raylib's render batch before you clear or change a drawing setting.
11. Keep the finished game's names and order from the start, and each later week only has to add.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Barrel** | The long tube of a gun that the shot travels down. |
| **Basis** | Three arrows at right angles that together describe any direction. |
| **Binary fraction** | A number built from halves, quarters, eighths and so on, which a computer stores exactly. |
| **Colour mask** | Four switches that say which parts of a pixel's colour may be written. |
| **Cross product** | An arrow at right angles to two other arrows. |
| **Custom property** | A small named note that a Blender object can carry, such as `own_uv`. |
| **Default value** | The value a parameter gets when the caller leaves it out. |
| **Depth buffer** | The graphics card's record, for every pixel, of how far away the drawn thing is. |
| **Depth test** | The graphics card's question for each new pixel: is this nearer than what is already drawn here? |
| **Forend** | The wooden handle under a shotgun's barrel. On a pump shotgun it slides, and is the pump. |
| **Forward declaration** | A function's first line followed by a semicolon, placed before the function's body so that earlier code may call it. |
| **Furniture** | The wooden parts of a gun. |
| **Grip** | The handle a gun is held by. |
| **Kick** | A gun's jump backward when it fires. Taken as zero this week. |
| **Magazine tube** | The tube under a shotgun's barrel that holds the shells. |
| **Matrix** | A grid of numbers that moves, turns or scales a point. |
| **Muzzle** | The open front end of a gun's barrel. |
| **Origin** | A model's point (0, 0, 0): the point that lands where the model is drawn. |
| **Pitch** | The angle the player looks up or down. |
| **Pump shotgun** | A long gun reloaded by sliding its forend back and forward. |
| **Receiver** | The steel body in the middle of a gun, to which the other parts are fixed. |
| **Render batch** | raylib's list of shapes saved up to be drawn together. |
| **rlgl** | The thin layer inside raylib that talks to the graphics card. |
| **Scale** | How much bigger or smaller a model is drawn than it was built. |
| **Stock** | The end of a long gun that rests against the shoulder. |
| **Texture set** | A folder of pictures (colour, roughness, metalness, normal) that together describe one surface. |
| **Tint** | A colour that another colour is multiplied by. |
| **Trigger guard** | The loop of metal round a gun's trigger. |
| **Unit vector** | An arrow of length exactly 1. |
| **UV map** | The record of which part of a flat picture goes on which part of a 3D shape. |
| **Viewmodel** | A model drawn fixed to the camera, such as the gun the player holds. |
| **Yaw** | The angle the player has turned left or right. |

---

Next: [Week 26a — Every Line and Every Step in LLDB](WEEK026a.md).
