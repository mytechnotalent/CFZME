# Week 24: Building the Enemy: A Quadcopter Drone in Blender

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

- Name the parts of a **quadcopter** and say where each one sits, in meters
- Build round parts in Blender with three small helpers: `add_cyl`, `add_ring` and `add_ball`
- Turn a box 45 degrees to make a diagonal **boom**
- Get perfect symmetry **by construction**: one function called four times with a sign of +1 or -1
- Explain why the rotor is exported as its **own model**, and why it gets a finer bevel
- Explain why a turned cylinder smears its texture when it is laid out like a box, and how one mark, `own_uv`, prevents it
- Build the same drone by hand in the Blender window, key by key
- Load `drone.glb` and `rotor.glb` in C and draw one body with four rotors on a plain floor

This week belongs to **Chapter 24: The drone model** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 23

Last week the game found its voice.

- `InitAudioDevice` opens the Mac's sound output. It is called once, at the start, by `sfx_load`.
- `LoadSound` reads one `.wav` file into a `Sound`. The `Sfx` struct holds every sound of the game.
- `PlaySound` plays a sound once. The door, the pickup, the locked exit and the win each call it at the right moment.
- Footsteps are played **by distance walked**, not by time. Each frame the game adds the distance the player moved to `step_walked`. When that passes one stride, 1.8 m, it plays the step and starts counting again.

```
   distance walked:   0.0 ......... 1.8 ......... 3.6 ......... 5.4
                                     |             |             |
                                   step          step          step

   stand still and the count stops, so the steps stop too
```

The level now has doors, a gear to collect, an exit, and sound. It has no danger. This week you build the enemy. Next week you make it chase you.

There is no sound in this week's program, and no doors. It is a small **viewer**: a program whose only job is to show you a model so you can walk round it and check it.

---

## Part 1: What Is a Quadcopter?

### Four rotors and a body

A **quadcopter** is a flying machine lifted by four spinning rotors. "Quad" means four. Toy drones and camera drones are almost all quadcopters, because the shape is simple: a body in the middle and one rotor at each corner.

A **rotor** is a set of blades that spins to push air down. Pushing air down pushes the machine up.

The game's enemy is a **hunter drone**: a quadcopter that flies toward the player. Here are its parts, from the middle out.

| Part | What it is on a real quadcopter | How many |
| ---- | ------------------------------- | -------- |
| **Hull** | The body in the middle. It holds the battery and the electronics. | 1 |
| Lid | A cover plate on top of the hull. | 1 |
| Puck | A small round cap on the lid. | 1 |
| Belly | A plate under the hull that the camera hangs from. | 1 |
| Camera ball | A ball under the belly. It can turn to look anywhere. | 1 |
| **Lens** | The glass eye at the bottom of the camera ball. | 1 |
| **Boom** | An arm from the hull out to a motor. | 4 |
| **Motor** | The can at the end of a boom that turns a rotor. | 4 |
| **Bell** | The cap on top of a motor. The rotor sits on it. | 4 |
| LED | A small light under each motor. | 4 |
| Leg | A thin rod under each motor, for landing. | 4 |
| Foot | A pad at the bottom of each leg. | 4 |
| Rotor | A hub and two blades, on top of each bell. | 4 |

That is 6 parts in the middle, 6 parts at each of 4 corners, and 4 rotors. 6 + 24 = 30 parts in the body. Remember the number 30. You will see it again when the C program loads the file.

### Why an X?

The four booms make an **X** when you look from above. The motors are at the four corners of a square, and the hull is in the middle of the square.

```
   top view of the drone (meters). X runs right, Z runs down the page.

            x = -0.4375                 x = +0.4375

                (M)                         (M)          z = -0.4375
                   \                       /
                    \        boom         /
                     \     .-------.     /
                      \   /         \   /
                       \ |   hull    | /
                         |  r = 0.25 |                   z = 0
                       / |           | \
                      /   \         /   \
                     /     '-------'     \
                    /                     \
                   /                       \
                (M)                         (M)          z = +0.4375

        <------------- 0.875 m --------------->
               motor center to motor center
```

`(M)` is a motor. Each motor is 0.4375 m from the center along X **and** 0.4375 m along Z. That one number is called `MOTOR_OFF` in the code.

| Measurement | Value | How it is worked out |
| ----------- | ----- | -------------------- |
| Motor offset along X, and along Z | 0.4375 m | `MOTOR_OFF` |
| Motor to the next motor | 0.875 m | 2 × 0.4375 |
| Hull center to a motor, along the boom | 0.6187 m | 0.4375 × 1.4142 (the diagonal of a square) |
| Width of the body, motor edge to motor edge | 1.03125 m | 2 × (0.4375 + 0.078125) |
| Height of the body, foot to bell | 0.40625 m | from -0.265625 up to 0.140625 |

So the drone is about one meter across and less than half a meter tall. It is the size of a large pizza box.

### The side view

Remember that in this project **Y is up**. The drone's center is at Y = 0. Parts above the center have a positive Y, parts below have a negative Y.

```
   side view (meters). Only the heights are to scale.

     0.1875   ====+====              ====+====    rotor (its own model)
     0.140625   [bell]                 [bell]
     0.109375  +------+    [puck]     +------+
               |      |  [  lid   ]   |      |
     0.0625    |motor |-+----------+--|motor |
     0         |      |=|   hull   |==|      |    booms at Y = 0
    -0.0625    |      |-+----------+--|      |
    -0.046875  +------+   [belly]     +------+
                [led]     (      )     [led]
                  |       (camera)       |        legs
                  |       (      )       |
    -0.234375     |        [lens]        |
    -0.265625   [foot]                 [foot]
```

Every part is described by where its **center** is and how big it is. Here is the whole drone as one table. The bottom and top are worked out from the center and the size.

| Part | Center Y | Radius | Height | Bottom | Top |
| ---- | -------- | ------ | ------ | ------ | --- |
| Hull | 0 | 0.25 | 0.125 | -0.0625 | 0.0625 |
| Lid | 0.078125 | 0.15625 | 0.03125 | 0.0625 | 0.09375 |
| Puck | 0.109375 | 0.0625 | 0.03125 | 0.09375 | 0.125 |
| Belly | -0.078125 | 0.125 | 0.03125 | -0.09375 | -0.0625 |
| Camera ball | -0.15625 | 0.09375 | (a ball) | -0.25 | -0.0625 |
| Lens | -0.25 | 0.046875 | 0.03125 | -0.265625 | -0.234375 |
| Motor | 0.03125 | 0.078125 | 0.15625 | -0.046875 | 0.109375 |
| Bell | 0.125 | 0.0625 | 0.03125 | 0.109375 | 0.140625 |
| LED | -0.0625 | 0.046875 | 0.03125 | -0.078125 | -0.046875 |
| Leg | -0.140625 | 0.015625 | 0.1875 | -0.234375 | -0.046875 |
| Foot | -0.25 | 0.046875 | 0.03125 | -0.265625 | -0.234375 |

Read down the Top and Bottom columns and you can see how the parts stack. The lid's bottom (0.0625) is the hull's top (0.0625). The puck's bottom (0.09375) is the lid's top. The bell's bottom (0.109375) is the motor's top. Nothing floats and nothing is left with a gap.

> **Try it:** every number in that table is a multiple of 1/64 of a meter, which is 0.015625. Check one: 0.140625 × 64 = 9. As you saw with the door, numbers like these are stored exactly by the computer. That matters this week more than ever, because the drone must be the same on all four sides.

### What the lens and the feet share

Look at the last column for the lens and the foot. Both end at -0.265625. The camera's lens and the four feet all reach the same lowest height. If you stood the drone on a table it would rest on five points.

---

## Part 2: Three Helpers for Round Parts

Until now almost everything you built was a box. `add_box` in `build_level.py` made every wall, crate and door. A drone is mostly round, so `engine/build_props.py` adds three more helpers. You met `add_cyl` when you built the gear in Week 21. Here it is again in full, because this week it does nearly all the work.

### `add_cyl`: a cylinder

A **cylinder** is a round can: two flat circles joined by a curved side.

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

### Breaking Down `add_cyl`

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

This starts the function. It takes six things. `name` is text. `location` is three numbers, the x, y and z of the cylinder's center. `radius` is how far the curved side is from the middle. `depth` is the length of the can from one flat end to the other. `material` is the Blender material to paint it with. `vertical` is a `bool`, a value that is either `True` or `False`. The `= True` gives it a **default**: if you leave it out, it is `True`. The `-> bpy.types.Object` says the function hands back the new Blender object.

```python
    """Add a cylinder, aim its axis up or along Z, and give it a material.
    ...
    """
```

The docstring. It says what the function does, what each argument means (`Args:`), and what comes back (`Returns:`). Python skips it when it runs.

```python
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=location, vertices=24)
```

This is the script's way of pressing **Shift+A > Mesh > Cylinder**. `bpy` is Blender's Python module. A **primitive** is one of Blender's ready-made starting shapes. The line passes the radius, the depth and the location straight through. `vertices=24` says the circle is drawn with 24 corners, so the "round" side is really 24 flat strips. A **vertex** is one corner point of a mesh; the plural is **vertices**. 24 is enough to look round at this size and few enough to draw fast.

```python
    cyl = bpy.context.active_object
    cyl.name = name
```

A new object is always the **active object**, the one Blender has in hand. The first line takes hold of it and calls it `cyl`. The second gives it its name. Without the first line the function would have nothing to rename, turn or paint.

```python
    if vertical:
        cyl.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
```

A new Blender cylinder always has its axis along Blender's Z. The **axis** of a cylinder is the line through the middle of both flat ends. But in this project Y is up. So if `vertical` is true, the cylinder is turned a quarter turn about X, which tips its axis from Z onto Y. `rotation_euler` holds three angles: a turn about X, about Y, and about Z. Angles are in **radians**, where `math.pi` is half a turn, so `math.pi / 2.0` is a quarter turn, 90 degrees.

Without these two lines every cylinder would lie on its side, like a can that has fallen over. The gear in Week 21 passed `vertical=False` because a gear stands on its edge.

```python
    cyl.data.materials.append(material)
```

`cyl.data` is the mesh itself. `materials` is its list of **material slots**. `append` adds one item to the end of a list. The list was empty, so the material goes into slot 1 and covers the whole cylinder.

```python
    cyl["own_uv"] = True
```

This is a new idea, and Part 6 is all about it. Square brackets on a Blender object set a **custom property**: a note with a name that you can stick on any object. Blender does nothing with it. It is a message from this function to a later one, `uv_all`. The message says: "this object already has a good texture layout. Leave it alone."

```python
    return cyl
```

Hands the new object back to the caller, in case the caller wants to change it further.

### `add_ring`: a ring

A **torus** is a ring shape, like a doughnut. `add_ring` makes one lying flat.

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

### Breaking Down `add_ring`

```python
def add_ring(
    name: str,
    location: tuple[float, float, float],
    major: float,
    minor: float,
    material: bpy.types.Material,
) -> bpy.types.Object:
```

Five things come in. A ring needs two sizes. `major` is the big radius: from the center of the ring out to the middle of the tube. `minor` is the small radius: the thickness of the tube itself.

```
   top view of a ring              a cut through the tube

        .-''''''-.
      .'  .----.  '.                    .---.
     /   /      \   \                  ( o-->)  minor
    |   |   +----|--->|  major          '---'
     \   \      /   /
      '.  '----'  .'
        '-......-'
```

```python
    bpy.ops.mesh.primitive_torus_add(
        location=location, major_radius=major, minor_radius=minor, major_segments=24, minor_segments=8
    )
```

The script's **Shift+A > Mesh > Torus**. `major_segments=24` cuts the ring into 24 pieces going round, the same 24 as a cylinder. `minor_segments=8` gives the tube 8 sides. The call is split over three lines only because it is long. Python reads everything between the round brackets as one call.

```python
    ring = bpy.context.active_object
    ring.name = name
    ring.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    ring.data.materials.append(material)
    ring["own_uv"] = True
    return ring
```

The same six steps as `add_cyl`: take hold of the new object, name it, tip it a quarter turn so it lies flat with Y as up, give it its material, mark it as having its own texture layout, and hand it back. There is no `if` here. A ring made by this helper always lies flat.

> **Watch out:** the drone you build this week does **not** use `add_ring`. Search `build_props.py` and you will find the function, but no call to it. It is a helper kept ready in the toolbox. You will use it yourself in the last exercise, to give a rotor a guard ring.

### `add_ball`: a sphere

```python
def add_ball(
    name: str,
    location: tuple[float, float, float],
    radius: float,
    material: bpy.types.Material,
) -> bpy.types.Object:
    """Add a smooth sphere and give it a material.

    Args:
        name: The object's name.
        location: The sphere's center as x, y, z in meters.
        radius: The sphere's radius in meters.
        material: The material to apply.

    Returns:
        The new sphere object.
    """
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=location, segments=24, ring_count=12)
    ball = bpy.context.active_object
    ball.name = name
    bpy.ops.object.shade_smooth()
    ball.data.materials.append(material)
    ball["own_uv"] = True
    return ball
```

### Breaking Down `add_ball`

```python
def add_ball(
    name: str,
    location: tuple[float, float, float],
    radius: float,
    material: bpy.types.Material,
) -> bpy.types.Object:
```

A ball needs only one size, its radius. So this helper takes four things.

```python
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=location, segments=24, ring_count=12)
```

The script's **Shift+A > Mesh > UV Sphere**. A **UV sphere** is a ball built like a globe. `segments=24` is the number of slices from pole to pole, like the lines of longitude. `ring_count=12` is the number of bands from top to bottom, like the lines of latitude.

```python
    ball = bpy.context.active_object
    ball.name = name
```

Take hold of the new ball and name it.

```python
    bpy.ops.object.shade_smooth()
```

This is the script's **right-click > Shade Smooth**. A mesh is made of flat faces. With **flat shading**, each face is lit as one flat piece, so you see every face. With **smooth shading**, Blender blends the light across the faces, so the eye sees one curved surface. The shape does not change at all. Only the way light falls on it changes. A ball of 24 by 12 flat faces looks like a golf ball without this line.

```python
    ball.data.materials.append(material)
    ball["own_uv"] = True
    return ball
```

Give it its material, mark its texture layout as its own, and hand it back. Notice there is no `rotation_euler` line. A ball looks the same whichever way it is turned.

| Helper | Blender's primitive | Sizes it takes | Turned to stand on Y? | Shaded smooth here? |
| ------ | ------------------- | -------------- | --------------------- | ------------------- |
| `bl.add_box` | Cube | width, height, depth | no need | no |
| `add_cyl` | Cylinder, 24 sides | radius, depth | yes, unless `vertical=False` | no (later, by `bevel_all`) |
| `add_ring` | Torus, 24 by 8 | major, minor | always | no (later, by `bevel_all`) |
| `add_ball` | UV sphere, 24 by 12 | radius | no need | yes |

---

## Part 3: The Materials of the Drone

### Four materials for thirty parts

You met `PROP_SETS` and `prop_materials` when you built the door. Here they are again, because this week you use four of the keys.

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

### Breaking Down `PROP_SETS` and `prop_materials`

```python
PROP_SETS: dict[str, tuple[str, tuple[float, float, float]]] = {
```

`PROP_SETS` is a dictionary. Each **key** is a short name such as `"shell"`. Each value is a pair: the name of a texture set in `engine/textures/`, and a **tint**, three numbers for red, green and blue that the colour picture is multiplied by. A tint of `(1.0, 1.0, 1.0)` multiplies by one, which changes nothing.

```python
    "motor": ("MetalPlates004", (0.4, 0.4, 0.42)),  # near-black booms and blades
    "shell": ("PaintedMetal004", (1.0, 1.0, 1.0)),  # the drone hull: worn red paint
    "gear": ("Metal007", (1.0, 1.0, 1.0)),          # gold: the piece and motor bells
    "prop": ("Metal032", (1.0, 1.0, 1.0)),          # brushed steel motors
```

These are the four rows the drone uses. `"motor"` is the only one with a real tint. It takes the dark steel plates of `MetalPlates004` and multiplies every colour by about 0.4, which makes them nearly black. The other six rows belong to the door, the gear, the exit pillar and the shotgun.

```python
def prop_materials() -> dict[str, bpy.types.Material]:
    ...
    mats = {}
    for key, (set_name, tint) in PROP_SETS.items():
```

`mats = {}` starts an empty dictionary. The `for` line walks every row of `PROP_SETS`. `.items()` gives each key together with its value, and the brackets unpack the value into `set_name` and `tint` in one go.

```python
        mats[key] = bl.make_material(key, set_name, 1.0 if key != "wood" else 0.0)
```

`bl.make_material` is the function from `build_level.py` that you wrote for the walls. It makes one material and wires in the colour, roughness, metalness and normal pictures of a texture set. The third argument is the flat metalness to use if a set has no metalness picture: 1.0 (metal) for everything except `"wood"`, which gets 0.0. The new material is stored in `mats` under its key.

```python
        if tint != (1.0, 1.0, 1.0):
            bl.tint_material(mats[key], tint)
    return mats
```

`!=` means "is not equal to". Only a material whose tint is not plain white is tinted. For the drone that is `"motor"` alone. Then the finished dictionary is handed back.

### Which part gets which material?

| Key | Texture set | What it looks like | Drone parts that use it |
| --- | ----------- | ------------------ | ----------------------- |
| `shell` | `PaintedMetal004` | Red paint, scratched down to bare metal | Hull |
| `motor` | `MetalPlates004`, tinted dark | Near-black steel plates | Lid, belly, camera ball, booms, legs, feet, and the rotor blades |
| `gear` | `Metal007` | Gold | Puck, bells, LEDs, and the rotor hub |
| `prop` | `Metal032` | Smooth grey steel | Motors, lens |

A good model uses **few** materials and uses them with a plan. Here the plan is easy to say: the body is red, the working parts are black, the motors are steel, and every small round cap is gold. Your eye picks out the four gold bells at once, and that tells you where the rotors go.

> **Watch out:** the comment beside `"eye"` in `PROP_SETS` says "red lens, lights and lock plate". The door's lock plate does use `"eye"`. The drone does not. Read `build_drone` in Part 5 and you will see the lens is made with `mats["prop"]`, the grey steel. The red on this drone is its hull. Always trust the code over the comment, and check with a render. One of this week's exercises gives the drone a red eye.

---

## Part 4: Symmetry by Construction

### Never by eye

A real quadcopter must be balanced. If one boom is a little longer than the others, the machine tips. A model has the same need for a different reason: the eye is very good at spotting a shape that is nearly, but not quite, the same on both sides.

There are two ways to get four matching corners.

| Way | How | What can go wrong |
| --- | --- | ----------------- |
| **By eye** | Build one corner. Copy it. Drag the copy to where it looks right. | It is never exactly right. |
| **By construction** | Write one function that builds a corner from two signs. Call it four times. | Nothing. All four use the same numbers. |

**Symmetry** means a shape matches itself when it is flipped or turned. **By construction** means the way you build it makes the result certain, so there is nothing to check afterwards.

### The two signs

A corner is named by two numbers, `sx` and `sz`. Each is either +1.0 or -1.0. `sx` says which side of the hull the corner is on along X. `sz` says which side along Z.

```
   top view: the four corners and their signs

            sx = -1                 sx = +1

          +-----------+           +-----------+
          | sx = -1   |           | sx = +1   |
          | sz = -1   |           | sz = -1   |       sz = -1
          +-----------+           +-----------+
                        \       /
                         ( hull )
                        /       \
          +-----------+           +-----------+
          | sx = -1   |           | sx = +1   |
          | sz = +1   |           | sz = +1   |       sz = +1
          +-----------+           +-----------+
```

Now the trick. Multiply `MOTOR_OFF` by a sign and you get the motor's place on that axis.

| `sx` | `sz` | Motor X = `sx` × 0.4375 | Motor Z = `sz` × 0.4375 |
| ---- | ---- | ----------------------- | ----------------------- |
| -1 | -1 | -0.4375 | -0.4375 |
| -1 | +1 | -0.4375 | +0.4375 |
| +1 | -1 | +0.4375 | -0.4375 |
| +1 | +1 | +0.4375 | +0.4375 |

Multiplying by -1 flips a number to the other side of zero and changes nothing else. So the four motors are the same distance out, exactly. There is no fourth number to get wrong, because there is only one number.

### `MOTOR_OFF` and `add_boom`

```python
#: How far each motor sits from the hull's center along X and along Z.
MOTOR_OFF: float = 0.4375


def add_boom(name: str, sx: float, sz: float, material: bpy.types.Material) -> None:
    """Add one diagonal boom from the hull out to a motor.

    Args:
        name: The object's name.
        sx: +1.0 or -1.0, the boom's side along X.
        sz: +1.0 or -1.0, the boom's side along Z.
        material: The boom material.

    Returns:
        None.
    """
    mid = MOTOR_OFF / 2.0
    boom = bl.add_box(name, (sx * mid, 0.0, sz * mid), (0.625, 0.0625, 0.09375), material)
    boom.rotation_euler = (0.0, -sx * sz * math.pi / 4.0, 0.0)
```

### Breaking Down `add_boom`

```python
#: How far each motor sits from the hull's center along X and along Z.
MOTOR_OFF: float = 0.4375
```

One named number for the whole drone. A line that starts with `#:` is a comment that describes the value below it. `MOTOR_OFF` is 28/64 of a meter.

```python
def add_boom(name: str, sx: float, sz: float, material: bpy.types.Material) -> None:
```

The function takes a name, the two signs, and a material. `-> None` says it hands nothing back.

```python
    mid = MOTOR_OFF / 2.0
```

A boom runs from the hull's center to a motor. Its own center is halfway along, so `mid` is half of `MOTOR_OFF`: 0.21875.

```python
    boom = bl.add_box(name, (sx * mid, 0.0, sz * mid), (0.625, 0.0625, 0.09375), material)
```

The boom is a plain box from `add_box`. Its center is at (`sx` × 0.21875, 0, `sz` × 0.21875): halfway out to its corner, level with the hull's middle. Its size is 0.625 long (X), 0.0625 tall (Y) and 0.09375 wide (Z). At this moment the box lies **along X**, not along the diagonal. `add_box` hands the object back, and this time the result is kept, in `boom`, because the next line needs it.

```python
    boom.rotation_euler = (0.0, -sx * sz * math.pi / 4.0, 0.0)
```

This turns the box to lie along the diagonal. Only the middle angle is set, so the turn is about Y, the upright axis: the boom swings round flat like the hand of a clock lying on a table. `math.pi / 4.0` is an eighth of a turn, 45 degrees. The sign in front is `-sx * sz`.

| `sx` | `sz` | `-sx * sz` | Turn about Y | The boom runs toward |
| ---- | ---- | ---------- | ------------ | -------------------- |
| +1 | +1 | -1 | -45° | (+X, +Z) |
| -1 | -1 | -1 | -45° | (-X, -Z) |
| +1 | -1 | +1 | +45° | (+X, -Z) |
| -1 | +1 | +1 | +45° | (-X, +Z) |

Two things to notice. First, opposite corners get the same angle. That is right: a boom toward (+X, +Z) and a boom toward (-X, -Z) lie along the same diagonal line. Second, the minus sign. In Blender a **positive** turn about Y swings the +X end of a box toward **-Z**. To aim at +Z you need a negative turn. The product `sx * sz` is +1 when the two signs match and -1 when they differ, and the minus in front makes that come out the right way round.

### Does the boom reach?

Check the numbers along the diagonal, measuring from the hull's center.

| Point | Distance along the diagonal |
| ----- | --------------------------- |
| The boom's center | 0.21875 × 1.4142 = 0.3094 m |
| The boom's inner end | 0.3094 - 0.3125 = -0.0031 m (just past the center) |
| The boom's outer end | 0.3094 + 0.3125 = 0.6219 m |
| The motor's center | 0.4375 × 1.4142 = 0.6187 m |

The boom is 0.625 long, so each end is 0.3125 from its middle. Its inner end is buried in the middle of the hull. Its outer end is 0.003 m past the motor's center, which is deep inside the motor, whose radius is 0.078 m. Both ends are hidden inside other parts. This is the same rule as the door's panel: **sink one part into another** so no join shows.

The boom is 0.0625 tall and the hull is 0.125 tall, both centered on Y = 0. So the boom's top and bottom (±0.03125) are well inside the hull's top and bottom (±0.0625). The boom comes out of the hull's curved side, never out of its top.

### `drone_corner`

```python
def drone_corner(mats: dict[str, bpy.types.Material], sx: float, sz: float) -> None:
    """Add one boom, its motor, a landing leg and a foot at one corner.

    Args:
        mats: The prop materials.
        sx: +1.0 or -1.0, the corner's side along X.
        sz: +1.0 or -1.0, the corner's side along Z.

    Returns:
        None.
    """
    name = f"C{sx}{sz}"
    mx, mz = sx * MOTOR_OFF, sz * MOTOR_OFF
    add_boom(name + "Boom", sx, sz, mats["motor"])
    add_cyl(name + "Motor", (mx, 0.03125, mz), 0.078125, 0.15625, mats["prop"])
    add_cyl(name + "Bell", (mx, 0.125, mz), 0.0625, 0.03125, mats["gear"])
    add_cyl(name + "Leg", (mx, -0.140625, mz), 0.015625, 0.1875, mats["motor"])
    add_cyl(name + "Foot", (mx, -0.25, mz), 0.046875, 0.03125, mats["motor"])
    add_cyl(name + "Led", (mx, -0.0625, mz), 0.046875, 0.03125, mats["gear"])
```

### Breaking Down `drone_corner`

```python
def drone_corner(mats: dict[str, bpy.types.Material], sx: float, sz: float) -> None:
```

It takes the materials dictionary and the two signs. Everything at one corner is built from these.

```python
    name = f"C{sx}{sz}"
```

An **f-string** is text with values dropped in. The `f` before the quote turns it on, and each `{...}` is replaced by the value inside. `sx` and `sz` are floats, so they print as `1.0` and `-1.0`. The four corners are named `C-1.0-1.0`, `C-1.01.0`, `C1.0-1.0` and `C1.01.0`. Each part then adds its own word to the end, such as `C1.0-1.0Motor`. Blender needs every object to have its own name, and these names say which corner a part belongs to.

```python
    mx, mz = sx * MOTOR_OFF, sz * MOTOR_OFF
```

Two values are set in one line. `mx` is the motor's X and `mz` is the motor's Z. This is the table of four rows you read above, in one line of code.

```python
    add_boom(name + "Boom", sx, sz, mats["motor"])
```

Adds this corner's boom in the near-black material. `name + "Boom"` joins two pieces of text.

```python
    add_cyl(name + "Motor", (mx, 0.03125, mz), 0.078125, 0.15625, mats["prop"])
```

The motor: a steel can at (`mx`, 0.03125, `mz`), radius 0.078125, 0.15625 tall. Its center is 1/32 m **above** the boom's center, so more of the can stands above the boom than hangs below it.

```python
    add_cyl(name + "Bell", (mx, 0.125, mz), 0.0625, 0.03125, mats["gear"])
```

The bell: a thin gold disc sitting on top of the motor. It is a little narrower than the motor (0.0625 against 0.078125), so a ring of steel shows round it.

```python
    add_cyl(name + "Leg", (mx, -0.140625, mz), 0.015625, 0.1875, mats["motor"])
```

The leg: a thin black rod, only 1/64 m in radius, hanging straight down under the motor. Its top is at -0.046875, exactly the motor's bottom.

```python
    add_cyl(name + "Foot", (mx, -0.25, mz), 0.046875, 0.03125, mats["motor"])
```

The foot: a black pad three times as wide as the leg, at the leg's lower end.

```python
    add_cyl(name + "Led", (mx, -0.0625, mz), 0.046875, 0.03125, mats["gear"])
```

The LED: a gold disc directly under the motor, round the top of the leg. Its top is at -0.046875, the motor's bottom again.

Every one of the five cylinders uses the same `mx` and `mz`. They are stacked on one upright line, like beads on a string. Change `MOTOR_OFF` and all five move together with the boom.

> **Stop and predict:** none of the five `add_cyl` lines passes a sixth argument. Which way does each cylinder's axis point?

Up, along Y. `vertical` has the default `True`.

---

## Part 5: `build_drone` and `build_rotor`

### `build_drone`

```python
def build_drone(mats: dict[str, bpy.types.Material]) -> None:
    """Build the hunter drone: a quadcopter with a camera slung under it.

    A round hull carries four diagonal booms, each ending in a motor on a
    landing leg, with a camera ball and red lens underneath. The rotors are a
    separate model the engine spins on each motor. The drone is four-fold
    symmetric about its vertical axis and every value is a multiple of 1/64 m.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    add_cyl("Hull", (0.0, 0.0, 0.0), 0.25, 0.125, mats["shell"])
    add_cyl("Lid", (0.0, 0.078125, 0.0), 0.15625, 0.03125, mats["motor"])
    add_cyl("Puck", (0.0, 0.109375, 0.0), 0.0625, 0.03125, mats["gear"])
    add_cyl("Belly", (0.0, -0.078125, 0.0), 0.125, 0.03125, mats["motor"])
    add_ball("Camera", (0.0, -0.15625, 0.0), 0.09375, mats["motor"])
    add_cyl("Lens", (0.0, -0.25, 0.0), 0.046875, 0.03125, mats["prop"])
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            drone_corner(mats, sx, sz)
```

### Breaking Down `build_drone`

```python
def build_drone(mats: dict[str, bpy.types.Material]) -> None:
    """Build the hunter drone: a quadcopter with a camera slung under it.
    ...
    """
```

The function and its docstring. Read the docstring's last sentence: the drone is "four-fold symmetric about its vertical axis". **Four-fold** means you can turn it a quarter turn, four times, and each time it looks the same.

```python
    add_cyl("Hull", (0.0, 0.0, 0.0), 0.25, 0.125, mats["shell"])
```

The hull: a red disc at the very center, 0.25 in radius and 0.125 tall. It is four times as wide as it is tall, the shape of a hockey puck. Everything else is placed relative to it.

```python
    add_cyl("Lid", (0.0, 0.078125, 0.0), 0.15625, 0.03125, mats["motor"])
    add_cyl("Puck", (0.0, 0.109375, 0.0), 0.0625, 0.03125, mats["gear"])
```

Two thin discs stacked on top of the hull. The black lid is narrower than the hull, so a red rim shows round it. The gold puck is narrower than the lid. Each is 1/32 m tall. From above you see three rings: red, black, gold.

```python
    add_cyl("Belly", (0.0, -0.078125, 0.0), 0.125, 0.03125, mats["motor"])
```

A black disc under the hull, half the hull's radius. It is the mount the camera hangs from.

```python
    add_ball("Camera", (0.0, -0.15625, 0.0), 0.09375, mats["motor"])
```

The camera ball. Its center is 0.15625 below the drone's center, and its radius is 0.09375. So its top is at -0.0625, which is the hull's own underside. The top of the ball is buried in the belly plate. The ball is sunk into its mount, not balanced under it.

```python
    add_cyl("Lens", (0.0, -0.25, 0.0), 0.046875, 0.03125, mats["prop"])
```

The lens: a small steel disc whose center is at the very bottom of the ball. Half of it is inside the ball and half sticks out below.

```python
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            drone_corner(mats, sx, sz)
```

Two loops, one inside the other. The outer loop gives `sx` the value -1.0 and then 1.0. For each of those, the inner loop gives `sz` the value -1.0 and then 1.0. So `drone_corner` is called four times:

| Call | `sx` | `sz` | Corner |
| ---- | ---- | ---- | ------ |
| 1 | -1.0 | -1.0 | (-X, -Z) |
| 2 | -1.0 | 1.0 | (-X, +Z) |
| 3 | 1.0 | -1.0 | (+X, -Z) |
| 4 | 1.0 | 1.0 | (+X, +Z) |

Three lines of code build 24 of the drone's 30 parts. Without the loops you would write the six lines of `drone_corner` four times over with the signs typed by hand, and sooner or later one sign would be wrong.

> **Look deeper:** `build_door` ended with `bl.check_coplanar()`. `build_drone` does not. The checker only knows about boxes that lie straight along the axes. It cannot reason about cylinders, a ball, or a box turned 45 degrees. So for the drone the proof is the table in Part 1 and a careful look at the renders.

### Why is the rotor a separate model?

`build_drone` makes no rotors. They are built by another function and saved in another file, `rotor.glb`. There are two reasons.

**Reason 1: the game draws a whole model with one position and one turn.** In C, `DrawModelEx` takes a model, a position and an angle. It moves and turns **every** mesh in that model together. If the rotors were inside `drone.glb`, the only way to spin them would be to spin the whole drone. To turn the rotors while the body stays still, the rotors must be a model of their own.

**Reason 2: one rotor is enough.** All four rotors are the same. You saw this with the door: one `door.glb`, drawn in four doorways. So the file holds a single rotor, and the game draws it four times, once on each motor.

```
   drone.glb (1 model)                rotor.glb (1 model)

        o       o                          =====+=====
         \     /
          (hull)                     drawn 4 times, each at a
         /     \                     motor, each with its own
        o       o                    angle
```

### `build_rotor`

```python
def build_rotor(mats: dict[str, bpy.types.Material]) -> None:
    """Build one two-blade rotor, centered on its spin axis.

    The engine draws this four times per drone, one on each motor, and spins
    it. The two blades are one bar through the hub, so the rotor is symmetric.

    Args:
        mats: The prop materials.

    Returns:
        None.
    """
    add_cyl("Hub", (0.0, 0.0, 0.0), 0.03125, 0.046875, mats["gear"])
    bl.add_box("Blades", (0.0, 0.0, 0.0), (0.5625, 0.015625, 0.0625), mats["motor"])
```

### Breaking Down `build_rotor`

```python
def build_rotor(mats: dict[str, bpy.types.Material]) -> None:
    """Build one two-blade rotor, centered on its spin axis.
    ...
    """
```

The key words are "centered on its spin axis". When the game turns a model, it turns it about the model's own center, the point (0, 0, 0) of the file. So the rotor is built with its hub exactly there. A rotor built off-center would swing round in a circle like a stone on a string.

```python
    add_cyl("Hub", (0.0, 0.0, 0.0), 0.03125, 0.046875, mats["gear"])
```

The **hub** is the middle of a rotor, the part that grips the motor's shaft. Here it is a small gold cylinder at the center: radius 0.03125, 0.046875 tall.

```python
    bl.add_box("Blades", (0.0, 0.0, 0.0), (0.5625, 0.015625, 0.0625), mats["motor"])
```

Both blades are **one** box, passing through the hub. It is 0.5625 long, 0.0625 wide, and only 0.015625 thick, which is 1/64 m. Because one bar sticks out the same distance on both sides, the rotor is symmetric without any effort. This is symmetry by construction again, in its simplest form.

The hub is 0.046875 tall and the bar is 0.015625 thick, both centered at Y = 0. So the hub stands up above the bar and hangs down below it, and the bar is sunk through the hub.

### `build_one`, `main` and `export_glb`

You read these in Week 20. Here they are once more, because two lines of `main` are this week's.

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


def main() -> None:
    """Build and export every prop.

    Returns:
        None.
    """
    build_one("drone", build_drone)
    build_one("rotor", build_rotor, 0.00390625)
    build_one("door", build_door)
    build_one("item", build_item)
    build_one("exit", build_exit)
    build_one("gun", build_gun, 0.00390625)


if __name__ == "__main__":
    main()
```

### Breaking Down the Build and Export

```python
def export_glb(name: str) -> None:
    ...
    out = Path(__file__).resolve().parent / "assets" / f"{name}.glb"
```

`__file__` is the path of the script itself. `.resolve().parent` is the folder that holds it, `engine`. The `/` joins path pieces. So for the name `"drone"`, `out` is `engine/assets/drone.glb`.

```python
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

The script's **File > Export > glTF 2.0**. `export_format="GLB"` packs the meshes and the texture pictures into one file. `export_yup=False` is the line that keeps this project's Y as up: it tells Blender **not** to swap the axes on the way out. `export_tangents`, `export_normals` and `export_texcoords` write the extra numbers the game's shader needs for the normal map, the lighting and the textures. Then one line is printed so you can see the file was written.

```python
def build_one(name: str, builder, bevel: float = bl.BEVEL) -> None:
```

`build_one` takes the file name, a **builder**, and a bevel width. The builder is a function passed as a value, such as `build_drone`, with no brackets after it. `bevel` has a default, `bl.BEVEL`, which is 0.015625.

```python
    bl.clear_scene()
    builder(prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    export_glb(name)
```

Five steps for every prop: empty the scene, make the materials and call the builder, round every edge, lay out the textures, write the file.

```python
def main() -> None:
    ...
    build_one("drone", build_drone)
    build_one("rotor", build_rotor, 0.00390625)
```

The first two lines of `main` are this week's. The drone is built with the default bevel. The rotor is given a bevel of its own: 0.00390625, which is 1/256 m. The four lines after them build the door, the gear, the exit and the shotgun.

```python
if __name__ == "__main__":
    main()
```

These two lines run `main` only when the file is run as a script. When another script **imports** `build_props`, as this week's script does, `main` does not run, and nothing is written into `engine/assets`.

### Why does the rotor get a finer bevel?

A bevel rounds an edge by cutting a little off each of the two faces that meet there. With the default width, 1/64 m is taken from each face.

Now look at the blade bar. It is 1/64 m thick. Its long side face is only 1/64 m tall, and it has an edge along the top **and** an edge along the bottom. Each edge wants 1/64 m of that face. Together they want 2/64 m, and the face only has 1/64 m to give.

```
   the end of the blade bar, seen head-on (not to scale)

   default bevel, 1/64 m            fine bevel, 1/256 m

      the two rounded edges            +----------------------+
      want more height than           (                        )
      the bar has                      +----------------------+

      bar thickness: 1/64 m            bar thickness: 1/64 m
      needed:        2/64 m            needed:        2/256 m = 1/128 m
```

With 1/256 m, the two edges together take 1/128 m, half of the bar's thickness. A flat strip is left between them. The blade keeps its shape and still catches a thin line of light along each edge.

| Prop | Bevel | As a fraction | Thinnest part |
| ---- | ----- | ------------- | ------------- |
| Drone | 0.015625 m | 1/64 m | The leg, 1/32 m across |
| Rotor | 0.00390625 m | 1/256 m | The blade bar, 1/64 m thick |

The rule: **a bevel must be much smaller than the thinnest part it touches.**

### What `bevel_all` does to round parts

`bevel_all` is the function from `build_level.py` that rounded the level's edges. Read it again with a cylinder in mind.

```python
def bevel_all(skip: tuple[str, ...] = (), width: float = BEVEL) -> None:
    """Round the edges of every mesh, shade it smooth and bake that in.

    Real objects have no razor edges: a small bevel catches a highlight along
    every edge and is the difference between a toy block and a solid thing.
    Weighted normals keep the flat faces flat while the bevel shades smooth.

    Args:
        skip: Material keys whose objects keep square edges.
        width: How wide the rounded edge is, in meters.

    Returns:
        None.
    """
    todo = [o for o in bpy.data.objects if o.type == "MESH" and material_key(o) not in skip]
    for obj in todo:
        bevel = obj.modifiers.new("Bevel", "BEVEL")
        bevel.width, bevel.segments, bevel.limit_method = width, 2, "ANGLE"
        bevel.angle_limit = math.radians(40.0)
        obj.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = False
        obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in todo:
        mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
        obj.modifiers.clear()
        obj.data = mesh
```

### Breaking Down `bevel_all`

```python
def bevel_all(skip: tuple[str, ...] = (), width: float = BEVEL) -> None:
```

Two optional arguments. `skip` is a list of material keys to leave square; it defaults to an empty tuple, so nothing is skipped. `width` is the bevel's width.

```python
    todo = [o for o in bpy.data.objects if o.type == "MESH" and material_key(o) not in skip]
```

This builds a list of every mesh object in the scene whose material is not in `skip`. It is a loop and a test written inside square brackets, which Python calls a **list comprehension**.

```python
    for obj in todo:
        bevel = obj.modifiers.new("Bevel", "BEVEL")
        bevel.width, bevel.segments, bevel.limit_method = width, 2, "ANGLE"
        bevel.angle_limit = math.radians(40.0)
```

For each object it adds a Bevel **modifier**: a step Blender applies on top of a mesh without changing the mesh underneath. The bevel is `width` wide, made of 2 strips, and limited by angle. The limit is 40 degrees: only an edge where two faces meet at more than 40 degrees is bevelled. `math.radians` changes degrees into radians.

This limit is what makes the bevel work on a cylinder. The side of a cylinder has 24 strips, so each strip meets the next at 360 ÷ 24 = 15 degrees. That is less than 40, so those edges are left alone. The rim, where the flat end meets the side, is a 90 degree corner. That is more than 40, so the rim is rounded. On a ball every edge is gentle, so nothing on the camera ball is bevelled at all.

```python
        obj.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = False
        obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
```

The first line adds a Weighted Normal modifier, which keeps big flat faces looking flat. The second turns on smooth shading for every face of the mesh. `[True] * len(...)` makes a list with one `True` for each face. This is where the cylinders get their Shade Smooth. `add_ball` did it for itself; `add_cyl` leaves it to this line.

```python
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in todo:
        mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
        obj.modifiers.clear()
        obj.data = mesh
```

These lines are the script's **Apply**. `deps` is Blender's record of what every object looks like after its modifiers. For each object, a new mesh is made from that finished look, the modifiers are removed, and the new mesh takes the place of the old one. Now the rounded edges are real geometry that the export can save.

---

## Part 6: UVs, and the Bug of the Grey Streaks

### What a UV map does

You met UVs when you textured the walls. A **UV map** says, for every corner of every face, which point of the flat texture picture belongs there. U runs across the picture and V runs up it.

The level and the door get their UVs from `uv_box`. It looks at each face, asks which way the face points, and projects the texture straight onto it from that side. For boxes this is perfect.

### `uv_box`

```python
def uv_box(obj: bpy.types.Object) -> None:
    """Give one mesh world-projected UVs at its material's tile scale.

    Each face is projected along its dominant axis onto the other two world
    axes, so every surface shows the same texel density and neighbours line up.

    Args:
        obj: The mesh object to lay out.

    Returns:
        None.
    """
    mesh = obj.data
    if obj.get("own_uv"):
        return
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uvs = mesh.uv_layers.active.data
    world = obj.matrix_world
    key = material_key(obj)
    tile, shift = UV_LAYOUT.get(key, (TILE, 0.0))
    for poly in mesh.polygons:
        axis = max(range(3), key=lambda k: abs(poly.normal[k]))
        u_ax, v_ax = (k for k in range(3) if k != axis)
        for li in poly.loop_indices:
            co = world @ mesh.vertices[mesh.loops[li].vertex_index].co
            uvs[li].uv = ((co[u_ax] + shift) / tile, (co[v_ax] + shift) / tile)
```

### Breaking Down `uv_box`

```python
def uv_box(obj: bpy.types.Object) -> None:
    ...
    mesh = obj.data
    if obj.get("own_uv"):
        return
```

`mesh` is the object's mesh. Then comes the line this part is about. `obj.get("own_uv")` reads the custom property that `add_cyl`, `add_ring` and `add_ball` set. If the mark is there and true, the function **returns at once** and does nothing to this object. If the mark is missing, `get` gives `None`, the `if` fails, and the function carries on.

```python
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uvs = mesh.uv_layers.active.data
```

If the mesh has no UV map yet, make one. Then `uvs` is the list of UV points to fill in.

```python
    world = obj.matrix_world
    key = material_key(obj)
    tile, shift = UV_LAYOUT.get(key, (TILE, 0.0))
```

`world` is the object's **world matrix**: the numbers that carry a point from the object's own space out into the scene, including any turn the object has been given. `key` is the material's short name. `tile` is how many meters one copy of the texture covers, 2.0 unless the material has its own entry in `UV_LAYOUT`.

```python
    for poly in mesh.polygons:
        axis = max(range(3), key=lambda k: abs(poly.normal[k]))
        u_ax, v_ax = (k for k in range(3) if k != axis)
```

For each face, `poly.normal` is the direction the face points. The `max` line finds which of the three axes that direction is mostly along: 0 for X, 1 for Y, 2 for Z. `u_ax` and `v_ax` are the two axes that are left. The texture is laid along those two.

```python
        for li in poly.loop_indices:
            co = world @ mesh.vertices[mesh.loops[li].vertex_index].co
            uvs[li].uv = ((co[u_ax] + shift) / tile, (co[v_ax] + shift) / tile)
```

For each corner of the face, `co` is that corner's position in the scene: `world @` moves it from the object's own space into world space. The UV is then that position along the two chosen axes, divided by the tile size.

### The bug

Read two of those lines again, side by side.

| Line | Which space it works in |
| ---- | ----------------------- |
| `poly.normal[k]` | The object's **own** space, before any turn |
| `world @ ... .co` | **World** space, after the turn |

For a box that has not been turned, the two spaces agree and all is well. But `add_cyl` turns every cylinder a quarter turn about X. Now follow one flat end of the hull through the function.

1. In the cylinder's own space, the flat end points along its own Z. So `axis` is 2, and the texture is laid along the other two: `u_ax` = 0 (X) and `v_ax` = 1 (Y).
2. The corner positions are then taken in **world** space. After the quarter turn, that flat end lies level, at one height. Every corner of it has the **same** world Y.
3. So every corner gets the same V. The texture cannot run up the picture at all. One thin line of the picture is dragged across the whole face.

```
   what should happen                  what the box layout does

   texture picture     face            texture picture     face
   +-----------+     .-------.         +-----------+     .-------.
   | /  x   .  |    / /  x  . \        |           |    / | | | | \
   |   o   /   | -> |  o   /  |        |-----------| -> | | | | | |
   | .   x     |    \ .   x   /        |  one line |    \ | | | | /
   +-----------+     '-------'         +-----------+     '-------'
     a patch is used                    one line is used: streaks
```

A scratch in the paint, which should be a short mark, becomes a stripe from one side of the hull to the other. This was a real bug in this project. The first textured drone came out with long grey streaks across its red hull.

### The fix: `own_uv`

A new cylinder from Blender already has a perfectly good UV map. Blender makes it when it makes the cylinder: the curved side is unrolled into a strip, and each flat end is a circle. The same is true of a torus and a UV sphere. So the fix is not to compute a better layout. It is to **keep the one that is already there**.

That is all `own_uv` does. `add_cyl`, `add_ring` and `add_ball` each set `obj["own_uv"] = True`. `uv_box` sees the mark and returns before it can overwrite the good layout.

```
   add_cyl                           uv_all -> uv_box
   +----------------------+          +------------------------------+
   | make the cylinder    |          | if obj.get("own_uv"):        |
   | (Blender gives it a  |  mark    |     return   <-- leave it    |
   |  UV map of its own)  | -------> |                              |
   | cyl["own_uv"] = True |          | ...box projection for the    |
   +----------------------+          |    objects with no mark...   |
                                     +------------------------------+
```

The figure below shows the bug and the fix together. Both discs were made by `add_cyl` with the hull's own numbers. The script then removed the `own_uv` mark from one of them before calling `uv_all`.

![Two red discs side by side: the left one covered in straight stripes, the right one in natural scratches.](img/WEEK024-FIG11.png)

**Figure 11.** Left: a hull laid out like a box. The top is covered in straight pale stripes that all run the same way, and the curved side is cut into upright bars of red, white and grey. Right: the same hull with its own UV map kept. The scratches go in every direction, and there is one worn patch of bare metal, as on a real painted part.

> **Look deeper:** the booms are boxes and have no `own_uv` mark, so `uv_box` does lay them out. But they are turned too, by 45 degrees about Y. Why do they not smear? Because that turn is about the upright axis. A boom's top still faces up and its sides still stand upright, so "mostly along Y" means the same thing in both spaces. The texture on a boom's side is stretched by about 1.4, because the side is measured along world X while it really runs along the diagonal, and that is all. A quarter turn about X swaps two axes completely. A turn about Y does not.

---

## Part 7: This Week's Script, `build_drone_steps.py`

### What the script does

This week's own Python script builds the drone and takes its picture at every stage. It does three jobs.

| Job | How | What it writes |
| --- | --- | -------------- |
| The clay stages | Builds the whole drone with `build_drone` in plain colours, then hides the parts a stage has not reached | `img/WEEK024-FIG01.png` to `FIG06.png` |
| The real models | Builds the drone and the rotor with the real materials, bevel and UVs, and exports them | `out/drone.glb`, `out/rotor.glb`, `FIG07` to `FIG10` |
| The UV bug | Builds two hulls, one without its `own_uv` mark | `FIG11` |

Notice what the script does **not** do. It does not type the drone's numbers a second time. It calls `bp.build_drone`, the engine's own function. So the figures cannot drift away from the game. And it never writes into the `engine` folder. Its models go to `WEEK024/out/`.

### `build_drone_steps.py`

```python
#!/usr/bin/env python3
r"""Build the hunter drone step by step, render each step, and export it.

The week models the game's enemy, a quadcopter drone. This script builds the
whole drone with ``build_drone`` from the engine in plain clay colours, then
shows it one stage at a time by hiding the parts that a stage has not reached
yet, and renders a figure of each stage. It then builds the drone and its
rotor again with their real steel and paint, renders them from the front,
from above and from below, and exports both models. One more figure shows the
smeared texture that a turned cylinder gets when it is laid out like a box.

Every modelling function comes straight from ``engine/build_level.py`` and
``engine/build_props.py``, so the figures always match the game. Nothing is
written into the ``engine`` folder.

Run it headless, with no Blender window, from the ``WEEK024`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_drone_steps.py

It writes ``WEEK024-FIG01.png`` through ``WEEK024-FIG11.png`` into ``img/``,
and ``drone.glb`` and ``rotor.glb`` into ``out/``.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

import bpy

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402
import build_props as bp  # noqa: E402

#: Where the figures are written.
IMG: Path = HERE / "img"
#: Where this week's own copies of the two models are written.
OUT: Path = HERE / "out"
#: The height of the studio floor: the drone hovers well above it.
FLOOR_Y: float = -0.625
#: Roughly the drone's size in meters, for placing lights and cameras.
REACH: float = 1.0
#: Roughly the rotor's size in meters.
ROTOR_REACH: float = 0.5
#: The finer bevel the rotor gets, 1/256 m, the same value ``main`` uses.
ROTOR_BEVEL: float = 0.00390625

#: A camera a little above the drone, to show its top and its X of booms.
HIGH: tuple[float, float, float] = (1.375, 1.0, -1.875)
#: A camera a little below the drone, to show what hangs under the hull.
LOW: tuple[float, float, float] = (1.375, -0.25, -1.875)
#: A camera straight in front of the drone, level with it.
FRONT: tuple[float, float, float] = (0.0, 0.125, -2.25)
#: A camera almost straight above the drone.
ABOVE: tuple[float, float, float] = (0.0, 2.25, -0.25)
#: A camera under the drone, looking up at its belly.
BELOW: tuple[float, float, float] = (0.75, -1.75, -1.25)

#: A camera above and beside the rotor, close enough to fill the picture.
ROTOR_AT: tuple[float, float, float] = (0.5, 0.5, -0.75)
#: The focal length of every camera in millimeters; shorter sees more.
LENS: float = 35.0

#: The corner nearest the camera: +X and -Z, named the way ``drone_corner`` does.
NEAR: str = "C1.0-1.0"

#: The clay colour of each material key the drone uses.
CLAY: dict[str, tuple[float, float, float]] = {
    "shell": (0.62, 0.20, 0.16),
    "motor": (0.14, 0.14, 0.16),
    "gear": (0.80, 0.62, 0.22),
    "prop": (0.66, 0.68, 0.72),
}

#: Each clay stage: the name prefixes of the parts shown, and the camera.
STAGES: tuple[tuple[tuple[str, ...], tuple[float, float, float]], ...] = (
    (("Hull",), HIGH),
    (("Hull", "Lid", "Puck", "Belly"), LOW),
    (("Hull", "Lid", "Puck", "Belly", NEAR + "Boom"), HIGH),
    (("Hull", "Lid", "Puck", "Belly", NEAR), HIGH),
    (("Hull", "Lid", "Puck", "Belly", "C1.0", "C-1.0"), HIGH),
    (("Hull", "Lid", "Puck", "Belly", "C1.0", "C-1.0", "Camera", "Lens"), LOW),
)


def clay(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
    """Make a plain matte clay material for the form-only stages.

    Args:
        name: The material's name.
        rgb: The clay colour as red, green, blue from 0 to 1.

    Returns:
        The clay material.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    return mat


def clay_materials() -> dict[str, bpy.types.Material]:
    """Make one clay material for every key in ``CLAY``.

    Returns:
        A mapping from a material key to its clay material.
    """
    return {key: clay(f"Clay{key}", rgb) for key, rgb in CLAY.items()}


def meshes() -> list[bpy.types.Object]:
    """List every mesh object in the scene.

    Returns:
        The mesh objects, in no special order.
    """
    return [obj for obj in bpy.data.objects if obj.type == "MESH"]


def studio(reach: float, floor: bool) -> None:
    """Set up the grey world and the lights, with or without a floor.

    Args:
        reach: Roughly the size of the object, in meters.
        floor: True to lay the ground plane under the object.

    Returns:
        None.
    """
    br.set_world()
    if floor:
        br.add_ground(FLOOR_Y)
    k = (reach / 1.3) ** 2
    br.add_area((reach, reach * 1.6, -reach), 130.0 * k, reach)
    br.add_area((-reach * 1.3, reach, reach * 0.8), 70.0 * k, reach)
    br.add_area((0.0, -reach * 1.5, -reach * 0.5), 60.0 * k, reach)


def shot(number: int, camera_at: tuple[float, float, float]) -> None:
    """Aim a new camera at the origin and render one numbered figure.

    Args:
        number: The figure number, from 1 up.
        camera_at: Where the camera stands, as x, y, z in meters.

    Returns:
        None.
    """
    br.add_camera(camera_at, (0.0, 0.0, 0.0))
    bpy.context.scene.camera.data.lens = LENS
    br.render(str(IMG / f"WEEK024-FIG{number:02d}.png"))


def show_only(parts: list[bpy.types.Object], prefixes: tuple[str, ...]) -> None:
    """Hide every part from the render unless its name starts with a prefix.

    Args:
        parts: The drone's parts.
        prefixes: The beginnings of the names of the parts to show.

    Returns:
        None.
    """
    for part in parts:
        part.hide_render = not part.name.startswith(prefixes)


def clay_stages() -> None:
    """Build the whole drone in clay and render it one stage at a time.

    Returns:
        None.
    """
    bl.clear_scene()
    bp.build_drone(clay_materials())
    parts = meshes()
    studio(REACH, True)
    for number, (prefixes, camera_at) in enumerate(STAGES, start=1):
        show_only(parts, prefixes)
        shot(number, camera_at)


def export(name: str) -> None:
    """Write the current scene to ``out/<name>.glb`` in this week's folder.

    The options are the same ones ``export_glb`` in the engine uses. Only the
    folder differs, so the game's own files are never touched.

    Args:
        name: The model's file name without extension.

    Returns:
        None.
    """
    out = OUT / f"{name}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        export_yup=False,
        export_tangents=True,
        export_normals=True,
        export_texcoords=True,
    )
    print(f"wrote {out}")


def build(name: str, builder: Callable[[dict[str, bpy.types.Material]], None], bevel: float) -> None:
    """Build one prop the way ``build_one`` does, and export it to ``out/``.

    Args:
        name: The model's file name without extension.
        builder: The engine function that models the prop.
        bevel: How wide to round the prop's edges, in meters.

    Returns:
        None.
    """
    bl.clear_scene()
    builder(bp.prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    print(f"{name}: {len(meshes())} meshes")
    export(name)


def real_drone() -> None:
    """Build, export and render the finished drone from three sides.

    Returns:
        None.
    """
    build("drone", bp.build_drone, bl.BEVEL)
    studio(REACH, True)
    shot(7, FRONT)
    shot(8, ABOVE)
    bpy.data.objects["Plane"].hide_render = True
    shot(9, BELOW)


def real_rotor() -> None:
    """Build, export and render the finished rotor on its own.

    Returns:
        None.
    """
    build("rotor", bp.build_rotor, ROTOR_BEVEL)
    studio(ROTOR_REACH, True)
    shot(10, ROTOR_AT)


def smeared_hull() -> None:
    """Render two hulls side by side: box UVs on the left, own UVs on the right.

    Both are made by ``add_cyl``. The left one then has its ``own_uv`` mark
    taken away, so ``uv_all`` lays it out as if it were a box.

    Returns:
        None.
    """
    bl.clear_scene()
    mats = bp.prop_materials()
    wrong = bp.add_cyl("Wrong", (0.3125, 0.0, 0.0), 0.25, 0.125, mats["shell"])
    del wrong["own_uv"]
    bp.add_cyl("Right", (-0.3125, 0.0, 0.0), 0.25, 0.125, mats["shell"])
    bl.bevel_all()
    bl.uv_all()
    studio(REACH, True)
    shot(11, (0.0, 0.75, -1.25))


def main() -> None:
    """Render every figure of the week and export the two models.

    Returns:
        None.
    """
    IMG.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    clay_stages()
    real_drone()
    real_rotor()
    smeared_hull()


if __name__ == "__main__":
    main()
```

### Breaking Down `build_drone_steps.py`

```python
#!/usr/bin/env python3
r"""Build the hunter drone step by step, render each step, and export it.
...
"""
```

The first line is the **shebang**: it tells the shell this file is a Python 3 script. The long text in triple quotes is the module's docstring. The `r` in front makes it a **raw** string, so the backslash in the command it shows is kept as it is typed.

```python
from __future__ import annotations
```

This lets the type hints in the file be written in the newest style whatever version of Python reads them.

```python
import sys
from collections.abc import Callable
from pathlib import Path

import bpy
```

Four imports. `sys` gives the list of folders Python searches for modules. `Callable` is the type hint for "a function". `Path` is the tool for building file paths. `bpy` is Blender itself, which is why this script only runs inside Blender.

```python
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
```

`HERE` is the folder this script is in, `WEEK024`. `HERE.parent` is the folder above it, and `/ "engine"` steps down into `engine`. `sys.path.insert(0, ...)` puts that folder at the front of Python's search list. Without this line the three imports below would fail with `ModuleNotFoundError`, because those files are not in `WEEK024`.

```python
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402
import build_props as bp  # noqa: E402
```

Now the three engine modules can be imported, each under a short name. `br` is the render studio, `bl` is `build_level.py`, and `bp` is `build_props.py`. The `# noqa` comments tell a code checker not to complain that these imports are not at the very top. They cannot be: they need the path line first.

```python
IMG: Path = HERE / "img"
OUT: Path = HERE / "out"
```

The two folders the script writes to, both inside `WEEK024`.

```python
FLOOR_Y: float = -0.625
REACH: float = 1.0
ROTOR_REACH: float = 0.5
ROTOR_BEVEL: float = 0.00390625
```

Four named numbers. The studio floor is 0.625 m below the drone's center, so the drone hangs in the air above it with room for a camera underneath. `REACH` and `ROTOR_REACH` are rough sizes used to place the lights. `ROTOR_BEVEL` is the 1/256 m from `main` in `build_props.py`.

```python
HIGH: tuple[float, float, float] = (1.375, 1.0, -1.875)
LOW: tuple[float, float, float] = (1.375, -0.25, -1.875)
FRONT: tuple[float, float, float] = (0.0, 0.125, -2.25)
ABOVE: tuple[float, float, float] = (0.0, 2.25, -0.25)
BELOW: tuple[float, float, float] = (0.75, -1.75, -1.25)
ROTOR_AT: tuple[float, float, float] = (0.5, 0.5, -0.75)
LENS: float = 35.0
```

Six camera positions, each an x, y, z in meters, and one focal length. `HIGH` has a positive Y, so it looks down on the drone. `LOW` has a negative Y, so it looks up from below the drone's middle and can see what hangs under the hull. `ABOVE` is not exactly overhead: it is set 0.25 m back along Z, because a camera looking perfectly straight down has no way to decide which way is "up" in its picture. `LENS` is in millimeters, as on a real camera. A shorter lens sees a wider view.

```python
NEAR: str = "C1.0-1.0"
```

The name `drone_corner` gives the corner at (+X, -Z). The `HIGH` and `LOW` cameras stand at +X and -Z, so this is the corner nearest to them. The one-corner stages show this corner.

```python
CLAY: dict[str, tuple[float, float, float]] = {
    "shell": (0.62, 0.20, 0.16),
    "motor": (0.14, 0.14, 0.16),
    "gear": (0.80, 0.62, 0.22),
    "prop": (0.66, 0.68, 0.72),
}
```

One plain colour for each of the four material keys the drone uses: a red, a dark grey, a yellow and a light grey. The keys are the same four as in `PROP_SETS`. That is the whole trick of the clay stages, as you will see.

```python
STAGES: tuple[tuple[tuple[str, ...], tuple[float, float, float]], ...] = (
    (("Hull",), HIGH),
    (("Hull", "Lid", "Puck", "Belly"), LOW),
    (("Hull", "Lid", "Puck", "Belly", NEAR + "Boom"), HIGH),
    (("Hull", "Lid", "Puck", "Belly", NEAR), HIGH),
    (("Hull", "Lid", "Puck", "Belly", "C1.0", "C-1.0"), HIGH),
    (("Hull", "Lid", "Puck", "Belly", "C1.0", "C-1.0", "Camera", "Lens"), LOW),
)
```

The six clay stages. Each row is a pair: the **beginnings** of the names of the parts to show, and the camera to use. Row 3 shows the four middle parts and the one object named `C1.0-1.0Boom`. Row 4 lists just `C1.0-1.0`, which is the beginning of all six names at that corner. Row 5 lists `C1.0` and `C-1.0`, which between them begin the names of every part at all four corners.

> **Watch out:** row 5 does not use the short prefix `"C"`. The camera ball is named `Camera`, and that begins with a `C` too. The prefix `"C"` would show the camera a stage too early.

```python
def clay(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
    ...
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    return mat
```

`clay` makes one plain material. It creates the material, turns on its nodes, finds the **Principled BSDF** node (the one node that describes a surface), and sets two of its inputs: the colour, with a fourth value of 1.0 for "fully solid", and a roughness of 0.55 so the surface is matte. Then it hands the material back.

```python
def clay_materials() -> dict[str, bpy.types.Material]:
    ...
    return {key: clay(f"Clay{key}", rgb) for key, rgb in CLAY.items()}
```

This builds a dictionary in one line, a **dictionary comprehension**. For each key and colour in `CLAY` it makes a clay material and stores it under the **same key**. The result has the keys `"shell"`, `"motor"`, `"gear"` and `"prop"`, exactly the keys `build_drone` looks up. So you can hand this dictionary to `build_drone` in place of the real materials, and it builds the same drone in clay. `build_drone` never knows the difference.

```python
def meshes() -> list[bpy.types.Object]:
    ...
    return [obj for obj in bpy.data.objects if obj.type == "MESH"]
```

Every object in the scene whose type is `"MESH"`. Cameras and lights are objects too, and this leaves them out.

```python
def studio(reach: float, floor: bool) -> None:
    ...
    br.set_world()
    if floor:
        br.add_ground(FLOOR_Y)
```

`studio` sets up the lighting. `br.set_world()` fills the background with a soft grey. If `floor` is true, `br.add_ground` lays a big plane under the drone to catch its shadow.

```python
    k = (reach / 1.3) ** 2
    br.add_area((reach, reach * 1.6, -reach), 130.0 * k, reach)
    br.add_area((-reach * 1.3, reach, reach * 0.8), 70.0 * k, reach)
    br.add_area((0.0, -reach * 1.5, -reach * 0.5), 60.0 * k, reach)
```

Three soft lights. `**` means "to the power of", so `k` is a scale that shrinks the lights' power for a small object. The first light is high and to the front right. The second is on the other side and weaker, to soften the shadows. The third has a **negative** Y: it is below the drone and shines up. Without it the belly, the camera and the lens would be black in the views from below.

```python
def shot(number: int, camera_at: tuple[float, float, float]) -> None:
    ...
    br.add_camera(camera_at, (0.0, 0.0, 0.0))
    bpy.context.scene.camera.data.lens = LENS
    br.render(str(IMG / f"WEEK024-FIG{number:02d}.png"))
```

`shot` takes one picture. `br.add_camera` places a camera and aims it at the point (0, 0, 0), keeping Y as up, and makes it the scene's camera. The second line sets that camera's focal length. The third renders to a file. In the f-string, `{number:02d}` prints the number with two digits, so 7 becomes `07`.

```python
def show_only(parts: list[bpy.types.Object], prefixes: tuple[str, ...]) -> None:
    ...
    for part in parts:
        part.hide_render = not part.name.startswith(prefixes)
```

This is the heart of the clay stages. `startswith` asks whether a name begins with any one of the given prefixes. `hide_render` is the switch that leaves an object out of the rendered picture. `not` flips true and false. So a part is hidden unless its name starts with one of the prefixes.

```python
def clay_stages() -> None:
    ...
    bl.clear_scene()
    bp.build_drone(clay_materials())
    parts = meshes()
    studio(REACH, True)
```

Empty the scene. Build the **whole** drone in clay with the engine's own `build_drone`. Take the list of its parts. Only then build the studio. The order matters: `parts` is taken before the studio's floor exists, so the floor is not in the list and is never hidden.

```python
    for number, (prefixes, camera_at) in enumerate(STAGES, start=1):
        show_only(parts, prefixes)
        shot(number, camera_at)
```

`enumerate(..., start=1)` walks the rows of `STAGES` and counts them from 1. For each stage: show only that stage's parts, and take the picture. The drone is built once and photographed six times.

```python
def export(name: str) -> None:
    ...
    out = OUT / f"{name}.glb"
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

The same export as `export_glb` in the engine, with the same six options. One thing differs: the file goes to `OUT`, this week's own `out` folder. The engine's `export_glb` cannot be used here, because it always writes into `engine/assets`.

```python
def build(name: str, builder: Callable[[dict[str, bpy.types.Material]], None], bevel: float) -> None:
    ...
    bl.clear_scene()
    builder(bp.prop_materials())
    bl.bevel_all(width=bevel)
    bl.uv_all()
    print(f"{name}: {len(meshes())} meshes")
    export(name)
```

The same five steps as `build_one` in the engine, with one extra line that prints how many meshes were built. The type hint for `builder` reads: a function that takes a materials dictionary and hands back nothing. The model is exported **before** any studio is added, so no floor or light ends up in the file.

```python
def real_drone() -> None:
    ...
    build("drone", bp.build_drone, bl.BEVEL)
    studio(REACH, True)
    shot(7, FRONT)
    shot(8, ABOVE)
    bpy.data.objects["Plane"].hide_render = True
    shot(9, BELOW)
```

Build and export the real drone with the default bevel. Then set up the studio and take three pictures. Before the third, the floor is hidden. The floor is the object named `Plane`, the name Blender gives a new plane. The `BELOW` camera is under the floor, and with the floor still there it would photograph the floor's underside.

```python
def real_rotor() -> None:
    ...
    build("rotor", bp.build_rotor, ROTOR_BEVEL)
    studio(ROTOR_REACH, True)
    shot(10, ROTOR_AT)
```

The same for the rotor, with its finer bevel and a closer camera.

```python
def smeared_hull() -> None:
    ...
    bl.clear_scene()
    mats = bp.prop_materials()
    wrong = bp.add_cyl("Wrong", (0.3125, 0.0, 0.0), 0.25, 0.125, mats["shell"])
    del wrong["own_uv"]
    bp.add_cyl("Right", (-0.3125, 0.0, 0.0), 0.25, 0.125, mats["shell"])
```

The experiment behind Figure 11. Two hulls are made with the real `add_cyl` and the real red material, one on each side of the center. `del wrong["own_uv"]` deletes the custom property from the first. That one line is the whole difference between the two.

```python
    bl.bevel_all()
    bl.uv_all()
    studio(REACH, True)
    shot(11, (0.0, 0.75, -1.25))
```

Round the edges, lay out the UVs, and take the picture. `uv_all` skips the hull that still has its mark and box-projects the one that lost it.

```python
def main() -> None:
    ...
    IMG.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    clay_stages()
    real_drone()
    real_rotor()
    smeared_hull()
```

`mkdir` makes a folder. `exist_ok=True` means "do not complain if it is already there". Then the four jobs run in order.

```python
if __name__ == "__main__":
    main()
```

Run `main` when this file is run as a script.

### Run it headless

From the `WEEK024` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_drone_steps.py
```

`--background` keeps Blender's window shut. The script takes a little over a minute.

> **Stop and predict:** `build` prints how many meshes it made. `build_drone` makes 6 parts in the middle and 6 at each of 4 corners. `build_rotor` makes a hub and a bar. What two numbers will you see?

Blender prints a great many lines of its own. Among them are these, in this order. The start of each path is different on every Mac, so it is cut here to `...`:

```
rendered .../CFZME/WEEK024/img/WEEK024-FIG01.png
rendered .../CFZME/WEEK024/img/WEEK024-FIG02.png
rendered .../CFZME/WEEK024/img/WEEK024-FIG03.png
rendered .../CFZME/WEEK024/img/WEEK024-FIG04.png
rendered .../CFZME/WEEK024/img/WEEK024-FIG05.png
rendered .../CFZME/WEEK024/img/WEEK024-FIG06.png
drone: 30 meshes
wrote .../CFZME/WEEK024/out/drone.glb
rendered .../CFZME/WEEK024/img/WEEK024-FIG07.png
rendered .../CFZME/WEEK024/img/WEEK024-FIG08.png
rendered .../CFZME/WEEK024/img/WEEK024-FIG09.png
rotor: 2 meshes
wrote .../CFZME/WEEK024/out/rotor.glb
rendered .../CFZME/WEEK024/img/WEEK024-FIG10.png
rendered .../CFZME/WEEK024/img/WEEK024-FIG11.png
```

30 and 2. Your `out/drone.glb` is 14,727,212 bytes and your `out/rotor.glb` is 6,214,360 bytes, the same sizes as the game's own files in `engine/assets`. Almost all of that is the texture pictures packed inside.

> **Watch out:** while it exports, Blender prints warnings such as `Could not calculate tangents. Please try to triangulate the mesh first.` and `More than one shader node tex image used for a texture.` and, near the top, a `DeprecationWarning` about `use_nodes`. They are notes from Blender, not errors. The files are written, and the game loads them, as you will see in Part 11.

### The clay stages

![A single flat pink-red disc hanging above a grey floor.](img/WEEK024-FIG01.png)

**Figure 1.** The hull alone, from the high camera. It is one flat disc hanging above the studio floor, with its soft shadow below it. Look at its side: you can count the flat strips. The disc is not round yet. It has 24 sides.

![The disc seen from slightly below, with a dark plate under it and a pale cap showing above.](img/WEEK024-FIG02.png)

**Figure 2.** The lid, puck and belly added, from the low camera. The dark disc under the hull is the belly. Above the hull's top edge you can just see the lid, and the pale puck on top of it. The grey band across the bottom of the picture is the studio floor, seen nearly edge-on.

![The hull from above with a grey lid, a pale puck, and one grey bar sticking out toward the camera.](img/WEEK024-FIG03.png)

**Figure 3.** Back to the high camera, with one boom added. From above the three rings are clear: the red hull, the grey lid, the pale puck. The boom is the grey bar coming out of the hull's side toward the lower left. It is a plain box, and it leaves the hull on a diagonal.

![The same view with a pale can at the end of the boom, a yellow cap on it, and a thin leg with a foot below.](img/WEEK024-FIG04.png)

**Figure 4.** One full corner. At the end of the boom stands the motor, the pale can, with its bell on top as a yellow cap. Under the motor a thin dark leg drops to a round foot. Just under the motor, round the top of the leg, a sliver of yellow is the LED.

![The full X: four booms, four motors with caps, four legs and feet round the central hull.](img/WEEK024-FIG05.png)

**Figure 5.** All four corners. The loop has called `drone_corner` four times and the X is complete. Every corner has the same boom, motor, bell, leg and foot. Nobody placed the other three by hand.

![The drone from below its middle: a dark ball hangs under the hull between the four legs.](img/WEEK024-FIG06.png)

**Figure 6.** The camera ball and lens added, from the low camera. The dark ball hangs under the belly plate, in the middle of the four legs, with the small lens at its very bottom. From this side you can see that the lens and the feet reach down to the same height. The nearest motor stands tall on the left of the hull, because it is the closest thing to the camera.

In all six clay figures the cylinders show their flat strips, and no edge is rounded. Clay shows the **form** only.

### The finished drone

![The finished drone from the front: red hull, black booms, grey motors with gold caps, black legs.](img/WEEK024-FIG07.png)

**Figure 7.** The real drone from the front, level with its middle. The hull is red paint with pale scratches. The booms, legs, feet, lid and camera ball are black. The motors are grey steel with a gold bell above and a gold LED below. The flat strips are gone: `bevel_all` has rounded the rims and smoothed the sides. From straight in front you see two near corners and, between them and further back, the two far corners.

![The drone from straight above: a black X with a gold cap at each end and a red ring in the middle.](img/WEEK024-FIG08.png)

**Figure 8.** From above. This is the ASCII top view from Part 1 made real: four black booms in an X, a gold bell at each end with a rim of grey motor showing round it, and in the middle a red ring, a black lid and a gold puck. The lid and the booms show the fine panel lines of the steel-plate texture.

![The drone from underneath: the black camera ball with a grey lens in the middle, and four feet.](img/WEEK024-FIG09.png)

**Figure 9.** From below, with the floor hidden. In the middle of the red hull is the black belly plate, the black camera ball, and the grey steel lens at its tip. At the end of each boom you look up at a motor, a gold LED, and a leg ending in a round black foot.

![The rotor alone: a long thin black bar with a small gold disc in its middle.](img/WEEK024-FIG10.png)

**Figure 10.** The rotor on its own, hanging above the floor. It is one long, thin black bar with the gold hub through its middle. You can see the hub both above the bar and below it: the bar is sunk through the hub. The pale lines along the bar are the panel lines of the steel-plate texture. The bar is so thin that only the 1/256 m bevel fits on it.

---

## Part 8: The Same Drone by Hand in the Blender Window

A script gives the same drone every time. You should also be able to build it with the mouse and keyboard, so you know which buttons the script is pressing. Here is every key for Blender 5. Save your work as `drone_mine.blend`, and export under a new name, so you never replace the game's files.

> **Watch out:** Blender's window treats **Z** as up. This project treats **Y** as up. You will type the same x, y, z numbers the script uses, so in Blender's window the drone will look as if it is standing on its edge, like a wheel. That is correct. The export step keeps the axes as you typed them, and the game shows the drone the right way up.

### The three places you type numbers

| Place | How to open it | What it is for |
| ----- | -------------- | -------------- |
| The **Add** panel | It appears at the bottom left of the 3D view right after Shift+A. Click its title to unfold it, or press **F9**. | The settings of the shape you **just** added: radius, depth, location, rotation. It goes away when you do anything else. |
| The **N panel** | Press **N** with the mouse over the 3D view. Click the **Item** tab. | The Location, Rotation, Scale and Dimensions of the selected object, at any time. |
| The **Properties** editor | The tall column of tabs at the right of the window. | Modifiers (the wrench tab) and materials (the round ball tab). |

### Step 1: an empty scene

1. Open Blender. Choose **File > New > General**.
2. Move the mouse over the 3D view. Press **A** to select everything, then **X** and choose **Delete**.
3. Press **Shift+C**. This puts the **3D cursor**, the small red and white ring, back at the center of the world. New objects appear at the 3D cursor.

### Step 2: the hull

1. Press **Shift+A** and choose **Mesh > Cylinder**.
2. Unfold the **Add Cylinder** panel at the bottom left (or press **F9**). Type:

| Field | Value |
| ----- | ----- |
| Vertices | `24` |
| Radius | `0.25` |
| Depth | `0.125` |
| Location X, Y, Z | `0`, `0`, `0` |
| Rotation X | `90` |

3. Leave **Generate UVs** ticked. This is the cylinder's own UV map, the one `own_uv` protects in the script.
4. Press **F2**, type `Hull`, and press **Return**.

You now have Figure 1. Rotation X of 90 is the script's `math.pi / 2.0`: Blender's window shows degrees, and the script works in radians.

### Step 3: the lid, the puck and the belly

Add three more cylinders the same way. For each one press **Shift+A > Mesh > Cylinder**, open the Add panel, and type its row. Keep **Vertices** at `24` and **Rotation X** at `90` every time. Blender remembers the last values you typed, so you only change what differs.

| Name | Radius | Depth | Location X | Location Y | Location Z |
| ---- | ------ | ----- | ---------- | ---------- | ---------- |
| `Lid` | `0.15625` | `0.03125` | `0` | `0.078125` | `0` |
| `Puck` | `0.0625` | `0.03125` | `0` | `0.109375` | `0` |
| `Belly` | `0.125` | `0.03125` | `0` | `-0.078125` | `0` |

Press **F2** and name each one as you make it. You now have Figure 2.

### Step 4: one boom

1. Press **Shift+A** and choose **Mesh > Cube**.
2. Press **N** and click the **Item** tab. Under **Dimensions** type **X** `0.625`, **Y** `0.0625`, **Z** `0.09375`. Press **Tab** to move from box to box.
3. Press **Ctrl+A** and choose **Scale**. This is **applying the scale**, as you did for the door: it bakes the new size into the mesh so the bevel later works in true meters.
4. In the same tab, under **Location**, type **X** `0.21875`, **Y** `0`, **Z** `-0.21875`.
5. Under **Rotation**, type **Y** `45`.
6. Press **F2** and name it `Boom`.

This is the boom of the corner `sx` = +1, `sz` = -1, the one in Figure 3. Check it against the table in Part 4: for those signs the turn is +45 degrees.

### Step 5: the rest of that corner

Add five cylinders. All five have **Location X** `0.4375` and **Location Z** `-0.4375`, with **Vertices** `24` and **Rotation X** `90`.

| Name | Radius | Depth | Location Y |
| ---- | ------ | ----- | ---------- |
| `Motor` | `0.078125` | `0.15625` | `0.03125` |
| `Bell` | `0.0625` | `0.03125` | `0.125` |
| `Leg` | `0.015625` | `0.1875` | `-0.140625` |
| `Foot` | `0.046875` | `0.03125` | `-0.25` |
| `Led` | `0.046875` | `0.03125` | `-0.0625` |

You now have Figure 4: one finished corner.

### Step 6: the other three corners, by mirroring

Here is where a hand build can go wrong. Do **not** copy the corner and drag it into place. Mirror it, so Blender does the arithmetic.

To **mirror** is to flip something to the other side of a line, as a mirror does. To **duplicate** is to make a copy.

1. Press **.** (the period key) over the 3D view and choose **3D Cursor**. This sets the **pivot point**, the point that turns and flips happen about, to the 3D cursor. The cursor is at the center of the world, which is the center of the hull.
2. Click the `Boom`. Hold **Shift** and click the `Motor`, `Bell`, `Leg`, `Foot` and `Led`. All six parts of the corner are selected.
3. Press **Shift+D** to duplicate them, then press **Esc** at once. Shift+D starts a move as well as a copy; Esc cancels the move, so the copies stay exactly on top of the originals. The copies are now the selection.
4. Press **Ctrl+M**, then **X**, then **Return**. The copies flip across the center along X. You have a second corner, at (-X, -Z).
5. Now select all **twelve** corner parts: click one, then hold Shift and click the other eleven.
6. Press **Shift+D**, then **Esc**.
7. Press **Ctrl+M**, then **Z**, then **Return**. Both corners flip across the center along Z. You have all four.
8. Press **A** to select everything, then **Ctrl+A** and choose **Scale**. A mirror in Blender is stored as a scale of -1. Applying it turns that back into plain geometry.

You now have Figure 5.

| By hand | In the script |
| ------- | ------------- |
| Pivot at the 3D cursor, Shift+D, Ctrl+M, X | `sx` × `MOTOR_OFF` with `sx` = -1 |
| Shift+D, Ctrl+M, Z | `sz` × `MOTOR_OFF` with `sz` = -1 |
| Two mirrors, done once each | `for sx in (-1.0, 1.0): for sz in (-1.0, 1.0):` |

> **Watch out:** if the pivot point is left on its usual setting, **Median Point**, the copies flip about their **own** middle and do not move to the other side at all. If a mirror seems to do nothing, check the pivot.

### Step 7: the camera ball and the lens

1. Press **Shift+A** and choose **Mesh > UV Sphere**. In the Add panel type **Segments** `24`, **Rings** `12`, **Radius** `0.09375`, and **Location** `0`, `-0.15625`, `0`. Name it `Camera`.
2. Add one more cylinder: **Radius** `0.046875`, **Depth** `0.03125`, **Location** `0`, `-0.25`, `0`, **Rotation X** `90`. Name it `Lens`.

You now have Figure 6: all 30 parts.

### Step 8: smooth the round parts and round the edges

Your drone still shows its flat strips, like the clay figures. Fix that in two moves.

1. Press **A** to select everything. Right-click in the 3D view and choose **Shade Auto Smooth**. Leave the angle at `30°`. **Auto Smooth** shades gentle edges smooth and keeps sharp edges sharp. The 15 degree edges round each cylinder go smooth. The 90 degree rims stay crisp. (Plain **Shade Smooth** would smooth the rims as well and make each disc look like a soft pillow.)
2. Click the `Hull` so it is the active object. In the **Properties** editor click the wrench tab (**Modifiers**). Click **Add Modifier > Generate > Bevel**. Set **Amount** to `0.015625 m` and **Segments** to `2`. Set **Limit Method** to **Angle** and the angle to `40°`.
3. Click **Add Modifier > Normals > Weighted Normal**.
4. To give every other part the same modifiers: press **A** to select everything, then hold **Shift** and click the `Hull` so it is the active object again. Press **Ctrl+L** and choose **Copy Modifiers**.

### Step 9: four materials in material slots

The drone has 30 parts and only four materials. Make each material **once** and share it.

1. Click the `Hull`. In the **Properties** editor click the **Material** tab (the round ball). The list at the top shows the object's **material slots**. Click **New**. Double-click the new material's name and type `shell`.
2. Connect the colour, roughness, metalness and normal pictures of `engine/textures/PaintedMetal004` to the **Principled BSDF** node, the way you did for the level's surfaces.
3. Do the same for one part of each other material:

| Make it on | Name it | Texture set in `engine/textures/` |
| ---------- | ------- | --------------------------------- |
| `Lid` | `motor` | `MetalPlates004` |
| `Puck` | `gear` | `Metal007` |
| `Motor` | `prop` | `Metal032` |

4. Now share them. For every other part: click it, open the **Material** tab, and do **not** click New. Click the small ball icon to the left of the **New** button. It opens a list of the materials that already exist. Pick the right one from the table in Part 3.

A quicker way for many parts at once: select all the parts that should be black, hold **Shift** and click the `Lid` last, press **Ctrl+L**, and choose **Link Materials**. Every selected part now uses the `Lid`'s material.

> **Look deeper:** the script darkens `motor` by multiplying the colour picture by 0.4 with `tint_material`. By hand, the plain `MetalPlates004` set will come out a lighter grey. The door's dark panel uses the same set untinted, so you know that look already.

### Step 10: the rotor, in its own file

1. Save the drone: **File > Save As**, `drone_mine.blend`.
2. Choose **File > New > General**. Delete everything, as in Step 1.
3. Add a cylinder: **Vertices** `24`, **Radius** `0.03125`, **Depth** `0.046875`, **Location** `0`, `0`, `0`, **Rotation X** `90`. Name it `Hub`.
4. Add a cube. In the N panel set **Dimensions** to **X** `0.5625`, **Y** `0.015625`, **Z** `0.0625`. Leave **Location** at `0`, `0`, `0`. Press **Ctrl+A** and choose **Scale**. Name it `Blades`.
5. Shade and bevel as in Step 8, but set the Bevel **Amount** to `0.00390625 m`.
6. Give the `Hub` a material named `gear` and the `Blades` a material named `motor`.

### Step 11: export both

Do this once in each file.

1. Choose **File > Export > glTF 2.0 (.glb/.gltf)**.
2. On the right of the file window, set **Format** to **glTF Binary (.glb)**.
3. Open **Transform** and **untick +Y Up**.
4. Open **Data > Mesh**. Tick **Tangents**, and make sure **Apply Modifiers** is ticked.
5. Name the file `drone_mine.glb` (or `rotor_mine.glb`) and click **Export glTF 2.0**.

| By hand | In the script |
| ------- | ------------- |
| Shift+A, Mesh, Cylinder, the Add panel, Rotation X 90 | `add_cyl(name, center, radius, depth, material)` |
| Shift+A, Mesh, UV Sphere, Shade Smooth | `add_ball(name, center, radius, material)` |
| Cube, Dimensions, Ctrl+A Scale, Rotation Y | `add_boom(name, sx, sz, material)` |
| Shift+D and Ctrl+M about the 3D cursor | the two `for` loops round `drone_corner` |
| Shade Auto Smooth, Bevel and Weighted Normal modifiers | `bl.bevel_all(width=...)` |
| Leave **Generate UVs** ticked | `obj["own_uv"] = True` |
| Pick an existing material in the slot | `mats["motor"]`, the same object each time |
| A second `.blend` file for the rotor | `build_one("rotor", build_rotor, 0.00390625)` |

> **Look deeper:** a cube added by hand also comes with a UV map of its own, an unfolded cross. The script does not keep that one for boxes: `uv_box` replaces it so that the texture is the same size, in meters, on every box. So the texture on a hand-made boom will be at a different scale from the script's. The shape will be identical.

---

## Part 9: A Viewer in C

### What does the viewer do?

Before the drone is allowed to chase anyone, look at it. This week's C program is a **viewer**. It loads `drone.glb` and `rotor.glb`, hangs the drone still in the air over a plain floor, and lets you walk round it with the keys you already know.

```
   every frame

   +--------------+     +-------------------------------------------+
   | game_update  |     | game_draw                                 |
   |  player_turn | --> |  the floor and its grid                   |
   |  player_walk |     |  the drone body          (1 draw)         |
   +--------------+     |  a rotor on each motor   (4 draws)        |
                        |  one line of text                         |
                        +-------------------------------------------+
```

There are no doors, no gear, no exit and no sound. Nothing moves except you. The rotors do **not** spin: that is next week.

### Which files?

| File | Where it comes from |
| ---- | ------------------- |
| `player.h`, `player.c` | Unchanged copies from `engine/`. The player, the mouse look and WASD from Week 12. |
| `world.h`, `world.c` | Unchanged copies from `engine/`. The viewer needs the textured shader and the four room lamps that live here. |
| `box.h`, `box.c` | Unchanged copies from `engine/`. `world.c` includes `box.h`. |
| `game.h`, `game.c`, `main.c` | Written for this week. They are the only C files you read below. |

> **Look deeper:** the game's shader is loaded inside `world_load`, and `world_load` also loads the level and its lightmap. So the viewer loads the whole level and then never draws it. That costs a second or two at the start. It is the price of using `world.c` exactly as it is, with no changes.

### The rotors sit on the bells

The body and the rotor are separate models. The C code must put each rotor where the Blender model expects it. Two numbers do that.

```
   one corner, side view (meters, measured from the drone's center)

      0.1875     +=====+=====+     top of the hub
      0.1640625  ------+------     the rotor's center  <-- VIEW_ROTOR_Y
      0.140625   +=====+=====+     bottom of the hub = top of the bell
                    [bell]
      0.109375   +----------+
                 |  motor   |
```

| Constant | Value | Where the number comes from |
| -------- | ----- | --------------------------- |
| `VIEW_MOTOR_OFF` | 0.4375 | `MOTOR_OFF` in `build_props.py`. The same number, typed again in C. |
| `VIEW_ROTOR_Y` | 0.1640625 | The bell's top, 0.140625, plus half the hub's height, 0.046875 ÷ 2 = 0.0234375. |

With the rotor's center at 0.1640625, the hub's bottom rests exactly on the bell's top. Get this number wrong and the rotor floats above the motor or sinks into it.

> **Watch out:** `MOTOR_OFF` now lives in two places: once in Python and once in C. Nothing checks that they agree. If you change one, you must change the other. The comment above each one says what it must match.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The Week 24 model viewer: the player walking round the drone model,
 *       which hangs still over a plain floor with a rotor on each motor.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** How far each motor sits from the drone's center along X and Z, in meters. */
#define VIEW_MOTOR_OFF 0.4375f
/** How high the rotors sit above the drone's center, in meters. */
#define VIEW_ROTOR_Y 0.1640625f
/** How far each still rotor is turned to lie across its boom, in degrees. */
#define VIEW_ROTOR_TURN 45.0f

/** @brief Everything the running viewer holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model drone;    // The textured hunter-drone body.
    Model rotor;    // The textured rotor, drawn on each motor.
} Game;

/**
 * @brief Open the window, load the shader and the two models, and reset.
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
| The `/* ... */` block at the top | The file header every file in this book carries. |
| `#ifndef GAME_H`, `#define GAME_H`, and `#endif` at the bottom | The header guard. A second include of this file is skipped. |
| `#include <raylib.h>` | Brings in `Model`, the type that holds a loaded 3D model. |
| `#include "player.h"` | Brings in `Player`, which the struct below holds. |
| `#define VIEW_MOTOR_OFF 0.4375f` | How far each motor is from the drone's center along X and along Z. The `f` makes it a `float`. |
| `#define VIEW_ROTOR_Y 0.1640625f` | How high a rotor's center is above the drone's center. |
| `#define VIEW_ROTOR_TURN 45.0f` | How far each still rotor is turned, in degrees, so that it lies across its boom. |

```c
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model drone;    // The textured hunter-drone body.
    Model rotor;    // The textured rotor, drawn on each motor.
} Game;
```

Everything the viewer owns: the player and two models. There is **one** `rotor`, not four. The same model is drawn four times.

The rest of the header declares the three public functions: `game_start`, `game_run` and `game_stop`. They have the same names and the same jobs as in every week since Week 10.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The Week 24 model viewer: the player walking round the drone model,
 *       which hangs still over a plain floor with a rotor on each motor.
 * Created: 2026-12-30
 */

#include "game.h"

#include "world.h"

/** Where the drone hangs: three meters ahead of the start, one meter up. */
static const Vector3 VIEW_SPOT = { 0.0f, 1.0f, -3.0f };

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 24: The Drone Model");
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
 * @brief Load the drone and rotor models, each fully textured.
 * @param game The game that owns the models.
 * @return Nothing.
 */
static void game_make_models(Game *game)
{
    game->drone = game_prop_model("assets/drone.glb");
    game->rotor = game_prop_model("assets/rotor.glb");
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
 * @brief Advance the viewer one frame: turn and walk the player.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_update(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
}

/**
 * @brief Send the camera position to the prop shader for its highlights.
 * @param camera The camera the scene is seen through.
 * @return Nothing.
 */
static void game_set_view(Camera3D camera)
{
    Shader shader = world_textured_shader();
    float eye[3] = { camera.position.x, camera.position.y, camera.position.z };
    SetShaderValue(shader, GetShaderLocation(shader, "viewPos"), eye, SHADER_UNIFORM_VEC3);
}

/**
 * @brief Draw the plain floor, with a one-meter grid just above it.
 * @return Nothing.
 */
static void game_draw_floor(void)
{
    DrawPlane((Vector3){ 0.0f, -0.03125f, 0.0f }, (Vector2){ 24.0f, 24.0f },
              (Color){ 38, 42, 50, 255 });
    DrawGrid(24, 1.0f);
}

/**
 * @brief Draw one still rotor on one of the drone's four motors.
 * @param game The game that owns the rotor model.
 * @param sx Which side along X the motor sits, +1 or -1.
 * @param sz Which side along Z the motor sits, +1 or -1.
 * @return Nothing.
 */
static void game_draw_rotor(Game *game, float sx, float sz)
{
    Vector3 at = { VIEW_SPOT.x + sx * VIEW_MOTOR_OFF, VIEW_SPOT.y + VIEW_ROTOR_Y,
                   VIEW_SPOT.z + sz * VIEW_MOTOR_OFF };
    DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, VIEW_ROTOR_TURN * sx * sz,
                (Vector3){ 1, 1, 1 }, WHITE);
}

/**
 * @brief Draw the drone: its quadcopter body and a rotor on each motor.
 * @param game The game that owns the drone and rotor models.
 * @return Nothing.
 */
static void game_draw_drone(Game *game)
{
    DrawModelEx(game->drone, VIEW_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);
    for (int i = 0; i < 4; i++)
        game_draw_rotor(game, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);
}

/**
 * @brief Draw the whole 3D scene: the floor, then the drone.
 * @param game The game to draw.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    game_set_view(camera);
    game_draw_floor();
    game_draw_drone(game);
    EndMode3D();
}

/**
 * @brief Draw the screen overlay: the one-line controls hint.
 * @return Nothing.
 */
static void game_hud(void)
{
    DrawText("Mouse aim, WASD move: walk round the drone", 20, 20, 18, GRAY);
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
 * @brief Run one frame: advance the viewer, then draw it.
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
    UnloadModel(game->drone);
    UnloadModel(game->rotor);
}

void game_stop(Game *game)
{
    game_drop_models(game);
    world_unload();
    CloseWindow();
}
```

### Breaking Down `game.c`

```c
#include "game.h"

#include "world.h"
```

The file's own header first, then `world.h` for `world_load`, `world_unload` and `world_textured_shader`.

```c
/** Where the drone hangs: three meters ahead of the start, one meter up. */
static const Vector3 VIEW_SPOT = { 0.0f, 1.0f, -3.0f };
```

The one place the drone is. The player starts at (0, 1.7, 0) looking toward negative Z, so a point at z = -3 is three meters straight ahead. Y = 1 puts the drone's center one meter above the floor, below your eye, so you look down onto it a little. `static` keeps the name private to this file. `const` means the value can never change.

**`game_open_window`**

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 24: The Drone Model");
    SetTargetFPS(60);
    DisableCursor();
```

The same four lines as every game week. Ask for smooth edges, open a 1600 by 900 window with this week's title, ask for 60 frames a second, and hide the mouse pointer so it can steer the view.

**`game_crisp_tex`**

```c
    if (t->id == 0) return;
    GenTextureMipmaps(t);
    SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);
```

A texture with an `id` of 0 is an empty slot, so leave. Otherwise make **mipmaps**, the smaller copies of a texture used when it is far away, and pick the sharpest filter for surfaces seen at a slant.

**`game_crisp`**

```c
    for (int i = 0; i < model.materialCount; i++) {
        for (int m = 0; m < 12; m++)
            game_crisp_tex(&model.materials[i].maps[m].texture);
    }
```

Every material of a model has 12 texture slots. The two loops visit every slot of every material and sharpen whatever texture is there.

**`game_prop_model`**

```c
    Model model = LoadModel(path);
    game_crisp(model);
    for (int i = 0; i < model.materialCount; i++)
        model.materials[i].shader = world_textured_shader();
    world_mute_metal(model);
    return model;
```

This is the function from Week 20, unchanged, and it is the bridge between Blender and C. `LoadModel` reads a `.glb` file: its meshes, its materials and the texture pictures packed inside. `game_crisp` sharpens those textures. The loop then gives every material the game's own shader, so the drone is lit by the same code as the level. `world_mute_metal` then gives any material that is not a metal the black metalness picture from Week 18. All the drone's materials are metals, so it keeps its own pictures. Without the loop the model would be drawn with raylib's plain shader: flat colour, no highlights, no normal map.

**`game_make_models`**

```c
    game->drone = game_prop_model("assets/drone.glb");
    game->rotor = game_prop_model("assets/rotor.glb");
```

Two calls, two files, two models. These are the two files `build_props.py` wrote.

**`game_reset`**

```c
    player_init(&game->player);
```

Put the player at the start: (0, 1.7, 0), facing negative Z.

**`game_update`**

```c
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
```

The whole update is two lines: aim with the mouse, walk with W, A, S and D. There is no `world_collide` here, on purpose. No walls are drawn, so none should stop you, and you can walk right through the drone to look at it from inside.

**`game_set_view`**

```c
    Shader shader = world_textured_shader();
    float eye[3] = { camera.position.x, camera.position.y, camera.position.z };
    SetShaderValue(shader, GetShaderLocation(shader, "viewPos"), eye, SHADER_UNIFORM_VEC3);
```

The shader needs to know where your eye is. A shiny highlight is light bouncing off a surface **toward the eye**, so it moves as you move. In the full game `world_draw` sends the eye position each frame. The viewer never calls `world_draw`, so it sends the position itself.

Line 1 gets the shader. Line 2 copies the camera's three numbers into a small array. Line 3 does the sending. `GetShaderLocation` asks the shader where its variable named `viewPos` is. `SetShaderValue` writes the array there. `SHADER_UNIFORM_VEC3` says the value is three floats. A **uniform** is a value your C code hands to a shader.

Without this function `viewPos` would stay at (0, 0, 0), and the highlights on the drone would be worked out as if your eye never left that one spot on the floor.

**`game_draw_floor`**

```c
    DrawPlane((Vector3){ 0.0f, -0.03125f, 0.0f }, (Vector2){ 24.0f, 24.0f },
              (Color){ 38, 42, 50, 255 });
    DrawGrid(24, 1.0f);
```

`DrawPlane` draws a flat, level rectangle. It takes its center, its size as a width and a length, and a colour. Here it is 24 m by 24 m, in a dark blue-grey. `DrawGrid` draws a grid of lines on the floor at Y = 0. Its two arguments are how many squares across and how big each square is: 24 squares of 1 m. The grid is your ruler. Each square is one meter.

Look at the plane's Y: -0.03125, not 0. The grid lines are at exactly Y = 0. If the plane were at Y = 0 too, the lines and the plane would lie in the same plane and fight, the z-fighting you met with the door. Dropping the plane by 1/32 m puts it clearly under the lines.

**`game_draw_rotor`**

```c
    Vector3 at = { VIEW_SPOT.x + sx * VIEW_MOTOR_OFF, VIEW_SPOT.y + VIEW_ROTOR_Y,
                   VIEW_SPOT.z + sz * VIEW_MOTOR_OFF };
```

`at` is where this rotor goes. Start at the drone's center. Along X, add `sx` times the motor offset. Along Y, add the rotor height. Along Z, add `sz` times the motor offset. This is the line `mx, mz = sx * MOTOR_OFF, sz * MOTOR_OFF` from `drone_corner`, written in C. The same two signs that placed the motor in Blender place the rotor in the game.

```c
    DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, VIEW_ROTOR_TURN * sx * sz,
                (Vector3){ 1, 1, 1 }, WHITE);
```

`DrawModelEx` draws a model with a position, a turn and a size. Its six arguments, in order:

| Argument | Value here | Meaning |
| -------- | ---------- | ------- |
| The model | `game->rotor` | What to draw. |
| The position | `at` | Where its center goes. |
| The axis | `(Vector3){ 0, 1, 0 }` | The line to turn about: Y, straight up. |
| The angle | `VIEW_ROTOR_TURN * sx * sz` | How far to turn, in degrees: +45 or -45. |
| The scale | `(Vector3){ 1, 1, 1 }` | Full size on every axis. |
| The tint | `WHITE` | No change of colour. |

The rotor is built with its bar along X. The angle is 45 times `sx * sz`: +45 where the signs match, -45 where they differ. That is the same product as in `add_boom`, and it turns each bar to lie square **across** its boom, so the four still rotors make a tidy pattern. Next week this fixed angle is replaced by one that grows every frame.

**`game_draw_drone`**

```c
    DrawModelEx(game->drone, VIEW_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);
```

Draw the body: at `VIEW_SPOT`, not turned, full size, not tinted.

```c
    for (int i = 0; i < 4; i++)
        game_draw_rotor(game, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);
```

Four rotors from one loop. The Python used two loops, one inside the other. C can do the same job with one loop and a small trick with **bits**.

A **bit** is one binary digit, a 0 or a 1. The numbers 0 to 3 need two bits each.

| `i` | In binary | `i & 1` | `i & 2` | `sx` | `sz` |
| --- | --------- | ------- | ------- | ---- | ---- |
| 0 | `00` | 0 | 0 | -1 | -1 |
| 1 | `01` | 1 | 0 | +1 | -1 |
| 2 | `10` | 0 | 2 | -1 | +1 |
| 3 | `11` | 1 | 2 | +1 | +1 |

`&` is the **bitwise AND** operator. It compares two numbers bit by bit and keeps a 1 only where **both** have a 1. So `i & 1` keeps just the right-hand bit of `i`, and `i & 2` keeps just the left-hand bit. Do not confuse it with `&&`, which asks whether two whole tests are both true.

The result goes into the conditional operator you met with the doors: `test ? a : b`. C counts 0 as false and anything else as true, so `(i & 1) ? 1.0f : -1.0f` gives +1 when the right-hand bit is set and -1 when it is not. The two bits of `i` become the two signs. As `i` counts 0, 1, 2, 3, every pair of signs comes up exactly once.

**`game_draw_world`**

```c
    BeginMode3D(camera);
    game_set_view(camera);
    game_draw_floor();
    game_draw_drone(game);
    EndMode3D();
```

Everything between `BeginMode3D` and `EndMode3D` is drawn in 3D through the camera. First tell the shader where the eye is, then draw the floor, then the drone with its rotors.

**`game_hud`**

```c
    DrawText("Mouse aim, WASD move: walk round the drone", 20, 20, 18, GRAY);
```

One line of grey text at the top left, 20 pixels in from each edge, 18 pixels tall.

**`game_draw`**

```c
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(game, camera);
    game_hud();
    EndDrawing();
```

One whole frame. Build the camera from the player. Start the frame. Wipe the screen to near black. Draw the 3D scene, then the text on top of it. `EndDrawing` shows the finished frame.

**`game_frame`**

```c
    game_update(game, GetFrameTime());
    game_draw(game);
```

Update, then draw. `GetFrameTime` gives the seconds since the last frame, which becomes `dt`.

**`game_start`**

```c
    game_open_window();
    world_load();
    game_make_models(game);
    game_reset(game);
```

The order matters. The window must be open before anything is loaded onto the graphics card. `world_load` must run before `game_make_models`, because `game_prop_model` asks for the shader that `world_load` creates.

**`game_run`**

```c
    while (!WindowShouldClose()) {
        game_frame(game);
    }
```

The game loop: run frames until the window is closed or Esc is pressed.

**`game_drop_models` and `game_stop`**

```c
    UnloadModel(game->drone);
    UnloadModel(game->rotor);
```

```c
    game_drop_models(game);
    world_unload();
    CloseWindow();
```

Give back what was loaded, in the reverse order: the two models, then the level and the shader, then the window.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 24 viewer: step into the engine folder for the
 *       assets, open the viewer, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 24 viewer: walk round the drone.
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

One include. `game.h` brings in `raylib.h`, which declares the three raylib functions used below.

```c
    Game game;
```

The one variable that holds the whole viewer.

```c
    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
```

The line from Week 20. `GetApplicationDirectory` gives the folder the program is in, `.../WEEK024/`. `TextFormat` adds `../engine` to it. `ChangeDirectory` makes that the working directory. After this line, `assets/drone.glb` means `engine/assets/drone.glb`. Without it, every load would fail.

```c
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
```

Start, run, stop, and return 0 to say all went well.

---

## Part 10: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the drone model viewer.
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

# Every C file of the viewer
SOURCES := main.c game.c world.c player.c box.c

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
| `PROGRAM := viewer` | The name of the program to build. |
| `CC := cc` | The compiler to use: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on every warning, and look for headers such as `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs. The `\` at the end of the first line joins it to the next. |
| `SOURCES := main.c game.c world.c player.c box.c` | Every C file of the viewer. Five files: there is no `door.c`, `item.c` or `sfx.c` this week. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `viewer`. |
| `$(PROGRAM): $(SOURCES)` | `viewer` depends on the five C files. If any is newer than `viewer`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the rule's target, `viewer`. This line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not names of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the drone model viewer.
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
SOURCES="main.c game.c world.c player.c box.c"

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
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="..."` and `FRAMEWORKS="..."` | The same two lists as in the `Makefile`. |
| `cc -std=c17 ... -o viewer` | The same compile-and-link command, written out in full. |
| `echo "Built: viewer"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./viewer; fi` | If you typed `./build.sh run`, start the viewer after building it. |

---

## Part 11: Build and Run It

From the `WEEK024` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o viewer
```

Now run it:

```
./viewer
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** raylib prints a log as it loads. For each model it prints `Meshes count:` and `Materials count:`. What will those two numbers be for `drone.glb`? And for `rotor.glb`? Use the table in Part 3.

raylib prints about three hundred lines. Here are the ones that matter, in order. The start of the folder path is different on every Mac, so it is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../CFZME/WEEK024/../engine
INFO: FILEIO: [shaders/level.vs] Text file loaded successfully
INFO: FILEIO: [shaders/level.fs] Text file loaded successfully
INFO: SHADER: [ID 6] Program shader loaded successfully
INFO: FILEIO: [assets/level.glb] File loaded successfully
INFO: MODEL: [assets/level.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 1
INFO:     > Materials count: 8 (+1 default)
INFO: FILEIO: [assets/lightmap.png] File loaded successfully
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
| `Working Directory: .../WEEK024/../engine` | The `ChangeDirectory` line in `main.c` ran, and ran first. |
| `[shaders/level.vs]`, `[shaders/level.fs]`, `SHADER: [ID 6]` | `world_load` built the game's shader. Its number is 6. |
| `[assets/level.glb]` and `[assets/lightmap.png]` | `world_load` also loaded the level, though the viewer never draws it. |
| `[assets/drone.glb]` ... `Meshes count: 30` | The 30 parts you counted in Part 1 became 30 meshes. |
| `Materials count: 4 (+1 default)` | `shell`, `motor`, `gear` and `prop`. raylib always adds one plain material of its own. |
| `[assets/rotor.glb]` ... `Meshes count: 2` | The hub and the blade bar. |
| `Materials count: 2 (+1 default)` | `gear` for the hub and `motor` for the bar. |

Thirty objects in Blender, thirty meshes in C. Thirty parts share four materials, which is why the material count is so much smaller than the mesh count.

Now walk:

1. You start three meters from the drone. It hangs ahead of you, below eye level.
2. Hold **W** to walk up to it. Move the mouse down to look onto its top.
3. Hold **A** or **D** and keep the mouse on the drone to circle it. Watch the highlights slide over the gold bells as you move. That is `game_set_view` at work.
4. Walk straight through it. Nothing stops you.
5. Press **Esc**.

---

## Part 12: Watch It Run

These three pictures were taken from this week's `viewer` program itself.

![The drone hanging over a dark grid floor, seen from the front: two rotors near, two far.](img/WEEK024-FIG12.png)

**Figure 12.** Standing 1.6 m from the drone and looking down a little. Look for:

- The floor of one-meter squares running away to a straight edge, and the near-black background above it. Each square is one meter.
- The red hull in the middle with the gold puck on top. The lid round the puck looks pale here, not black: you are seeing the room lamp's highlight on a dark, shiny plate.
- Four grey motors, each with a gold bell and a black rotor bar lying across its boom.
- The black camera ball just showing under the hull, between the two near booms.
- The one line of grey text at the top left.

![The drone seen along one boom: one motor nearest the camera, one hidden behind the hull, one to each side.](img/WEEK024-FIG13.png)

**Figure 13.** The same drone after walking 45 degrees round it. Now one boom points straight at you. Look for:

- The nearest motor in the middle, low in the picture, with its rotor bar running left to right across the view.
- The far motor directly behind the hull, with its upper part and its rotor showing above the hull.
- The other two motors out to the left and right, at the ends of one straight line of boom.
- The lid is black in this picture. Same plate, different angle: the highlight has moved away.

> **Look deeper:** there is no separate "side view" here. The drone is four-fold symmetric, so its side looks exactly like its front. Only two views are really different: square on, as in Figure 12, and along a boom, as in Figure 13.

![The drone from close up and above: the red hull, the X of black booms, and a rotor bar across each motor.](img/WEEK024-FIG14.png)

**Figure 14.** Standing 0.8 m away and looking steeply down. Look for:

- The X of four black booms, each with the crossed panel lines of its steel-plate texture.
- The red hull with pale scratches and a patch worn to bare metal on its near edge. The scratches go in every direction. There are no streaks: the hull kept its own UV map.
- The black lid with fine panel lines, and the gold puck in its center.
- Each rotor bar lying **square across** its boom. That is `VIEW_ROTOR_TURN * sx * sz`.
- Each gold hub sitting exactly on the middle of its gold bell. That is `VIEW_MOTOR_OFF` and `VIEW_ROTOR_Y` agreeing with the Blender model.

---

## Your Turn

**1. Easy: lift the drone.** In `game.c`, change the `1.0f` in `VIEW_SPOT` to `1.7f`, your eye height. Rebuild and run. What do you see of the top of the drone now? Put it back when you are done.

**2. Easy: rotors along the booms.** In `game.h`, change `VIEW_ROTOR_TURN` from `45.0f` to `-45.0f`. Predict first: which way will each bar lie? Rebuild and look from above.

**3. Medium: a floating rotor.** Change `VIEW_ROTOR_Y` to `0.25f` and rebuild. Describe what is wrong. Then work out, from the table in Part 1, exactly how big the gap between the bell and the hub is.

**4. Medium: count the parts.** In a copy of `build_drone_steps.py`, write a function that builds the drone with `bp.build_drone(clay_materials())` and prints how many parts use each material. The numbers must add up to 30. (Hint: `obj.data.materials[0].name` is the name of an object's first material.)

**5. Medium: one loop or two.** Rewrite the loop in `game_draw_drone` as two loops, one inside the other, the way `build_drone` does it in Python. You will need an array such as `static const float SIGNS[2] = { -1.0f, 1.0f };`. Which version do you find easier to read?

**6. Hard: longer arms.** `MOTOR_OFF` is 0.4375 and each boom is 0.625 long. Suppose you changed `MOTOR_OFF` to 0.625 and left the boom alone. Using the method of the "Does the boom reach?" table in Part 4, work out where the boom's outer end and the motor's nearest side would be. What would you see? What other number, in which C file, would also have to change?

**7. Game: a red eye and a rotor guard.** In a copy of `build_drone_steps.py`, add two functions. The first builds the drone with the real materials and then swaps the lens to the red `"eye"` material before the bevel. The second builds a rotor and adds a guard ring round it with `bp.add_ring`, with a `major` radius of 0.3125 and a `minor` radius of 0.015625. Render both. Why must the guard's `major` radius be more than 0.28125?

---

## Review

1. What is a quadcopter, and how many parts does the body of this one have?
2. What does `MOTOR_OFF` measure, and how do `sx` and `sz` turn that one number into four motor positions?
3. What does "symmetry by construction" mean, and why is it better than placing parts by eye?
4. `add_cyl` sets `rotation_euler = (math.pi / 2.0, 0.0, 0.0)` when `vertical` is true. Why?
5. A boom is a box. How does it end up lying along a diagonal, and why do opposite corners get the same angle?
6. Give two reasons why the rotor is exported as its own file, `rotor.glb`.
7. Why does the rotor get a bevel of 1/256 m when everything else gets 1/64 m?
8. What does `obj["own_uv"] = True` do, and which function reads it?
9. Why does a box-style UV layout smear the texture on a cylinder made by `add_cyl`?
10. In `game_draw_drone`, what do `(i & 1)` and `(i & 2)` give as `i` goes from 0 to 3?

The answers are at the end of the book.

---

## Key Takeaways

1. A quadcopter is a hull, four booms in an X, and a motor and rotor at each corner. This one has 30 parts and four materials.
2. Describe every part by its center and its size, in numbers that are multiples of 1/64 m. Then the parts stack with no gaps.
3. Get symmetry by construction: one function, called once for each pair of signs. Never place a matching part by eye.
4. Multiplying by +1 or -1 mirrors a position exactly. The product `sx * sz` tells you which diagonal you are on.
5. Sink each part into the next: the boom into the hull and the motor, the ball into the belly, the bar through the hub.
6. Anything that must move on its own must be its own model, built centered on the point it turns about.
7. A bevel must be much smaller than the thinnest part it touches.
8. Blender's round primitives come with good UV maps. Mark them with `own_uv` and leave them alone.
9. Check which space each number is in. The grey streaks came from mixing an object's own space with world space.
10. Build a small viewer before you build the game around a model. Problems are easy to see when nothing else is on the screen.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Active object** | The object Blender has in hand: the last one added or clicked. |
| **Auto Smooth** | Shading that smooths gentle edges and keeps sharp edges sharp. |
| **Axis** | For a cylinder, the line through the middle of both flat ends. |
| **Bell** | The cap on top of a motor, which the rotor sits on. |
| **Bit** | One binary digit, a 0 or a 1. |
| **Bitwise AND** | The `&` operator. It keeps a 1 only where both numbers have a 1 in that bit. |
| **Boom** | An arm from the hull of a quadcopter out to a motor. |
| **By construction** | Built in a way that makes the result certain, so nothing needs checking afterwards. |
| **Custom property** | A named note you can attach to any Blender object, such as `own_uv`. |
| **Cylinder** | A round can: two flat circles joined by a curved side. |
| **Default** | The value a parameter takes when the caller leaves it out. |
| **Dictionary comprehension** | A dictionary built by a loop written inside curly brackets. |
| **Duplicate** | To make a copy of an object. In Blender, Shift+D. |
| **F-string** | Python text with values dropped in, written `f"...{value}..."`. |
| **Flat shading** | Lighting each face as one flat piece, so every face shows. |
| **Four-fold** | Looking the same after each quarter turn. |
| **Hub** | The middle of a rotor, which grips the motor's shaft. |
| **Hull** | The body of the drone. |
| **Hunter drone** | The game's enemy: a quadcopter that flies toward the player. |
| **Lens** | The glass eye of a camera. |
| **List comprehension** | A list built by a loop written inside square brackets. |
| **Material slot** | A place on an object that holds one material. |
| **Mipmaps** | Smaller copies of a texture, used when it is far away. |
| **Mirror** | To flip something to the other side of a line or point. In Blender, Ctrl+M. |
| **Modifier** | A step Blender applies on top of a mesh without changing the mesh underneath. |
| **Motor** | The part at the end of a boom that turns a rotor. |
| **Pivot point** | The point that turns, scales and mirrors happen about. |
| **Primitive** | One of Blender's ready-made starting shapes. |
| **Quadcopter** | A flying machine lifted by four rotors. |
| **Radians** | A way of measuring angles in which half a turn is pi. |
| **Rotor** | A hub and blades that spin to push air down. |
| **Smooth shading** | Blending the light across faces so the eye sees one curved surface. |
| **Symmetry** | Matching itself when flipped or turned. |
| **3D cursor** | The red and white ring in Blender's 3D view where new objects appear. |
| **Tint** | Three numbers, for red, green and blue, that a colour picture is multiplied by. |
| **Torus** | A ring shape, like a doughnut. |
| **Uniform** | A value that C code hands to a shader. |
| **UV map** | The record of which point of a texture belongs at each corner of each face. |
| **UV sphere** | A ball built like a globe, from segments and rings. |
| **Vertex** | One corner point of a mesh. The plural is vertices. |
| **Viewer** | A small program whose only job is to show a model. |
| **World matrix** | The numbers that carry a point from an object's own space into the scene. |

---

Next: [Week 24a — Every Line and Every Step in LLDB](WEEK024a.md).
