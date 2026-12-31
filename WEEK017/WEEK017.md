# Week 17: Light You Bake Once: Lamps, Cycles and the Lightmap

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

- Explain why a game **bakes** its light: work it out once, slowly, and store the answer in a picture
- Tell **direct light** from **indirect light**, and say what a **bounce** and a **soft shadow** are
- Describe a **lightmap** and say why it needs its own UV set in which no two faces overlap
- Read every line of the lighting code in `engine/build_level.py`: `join_level`, `hidden_face`, `light_uv`, `add_lamps`, `setup_cycles`, `bake_light` and `save_light`
- Explain a real bug: why the level must have its transforms applied before hidden faces are removed
- Say why the baked light is divided by `LIGHT_RANGE` before it is saved, and how the game multiplies it back
- Run the real bake at low quality with `bake_light.py`, time it, and read the result back
- Do the same bake by hand in the Blender window, in the Bake panel

This week belongs to **Chapter 17: Baked lighting** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

There is no new C program this week. The program of the week is a Python script, `bake_light.py`. The C code that loads the lightmap and puts it on the screen is Week 18.

---

## Review from Week 16

Last week the grey boxes of the level got their surfaces.

- A **material** says how a surface looks. `make_material` builds one from four pictures of a texture set: colour, roughness, metalness and a normal map.
- `tint_material` multiplies a colour into a copy of the colour picture, because a tint done with nodes does not survive the export.
- A **UV set** gives every corner of every face a place on a picture: `u` across and `v` up. `uv_box` works these out from the corner's place in the world, and `uv_all` does it for every box.
- `bevel_all` rounds the edges of the trim and the furniture.

The UVs of Week 16 are **tiling** UVs. The marble picture covers 3 m of floor and then starts again. So the `u` and `v` of the floor run far past 1.0, and thousands of different places on the floor share the same pixel of the marble picture.

```
   Week 16: one small picture, used again and again

   +-----+-----+-----+-----+-----+
   |     |     |     |     |     |     every square is the SAME
   | pic | pic | pic | pic | pic |     picture. That is fine for
   |     |     |     |     |     |     marble: marble looks the
   +-----+-----+-----+-----+-----+     same everywhere.
   |     |     |     |     |     |
   | pic | pic | pic | pic | pic |
   +-----+-----+-----+-----+-----+
```

Keep that picture in your head. This week you will meet something that is **not** the same everywhere: light. The middle of a room is bright. A corner behind a crate is dark. No small repeating picture can hold that. So this week the level gets a second picture, and a second UV set to go with it.

---

## Part 1: Why Bake the Light?

### What is real-time light?

A game draws a new picture about 60 times a second. **Real-time** means "worked out again for every one of those pictures". A real-time light is a few lines of arithmetic in the graphics card. For each pixel it asks two questions:

1. How far away is the lamp?
2. Is this surface turned toward the lamp or away from it?

That is cheap. It is also all it does. It does not ask whether anything stands **between** the lamp and the surface. So a real-time light of this simple kind casts no shadows at all, and light that hits the floor stops there. Rooms lit this way look flat, like a drawing coloured in with two felt pens.

### What is a path tracer?

A **path tracer** is a program that works out light the way light really behaves. It follows a **ray**, a straight line of light, from surface to surface as it bounces round the room, and it does this millions of times. Blender has a path tracer built in. It is called **Cycles**.

A path tracer gets everything right: shadows, soft edges, the warm glow the floor throws up onto a wall. But it is slow. One picture can take seconds or minutes, and a game has one sixtieth of a second.

| | Real-time light | Path tracer (Cycles) |
| --- | --- | --- |
| Time for one picture | Far less than 1/60 s | Seconds to minutes |
| Shadows | None (in its simple form) | Yes, with soft edges |
| Light bouncing between surfaces | No | Yes |
| Can lamps and objects move? | Yes | Yes, but you must start again |

### What does it mean to bake?

Here is the trick the whole week is built on. The walls of the level never move. The lamps never move. So the light on the walls **never changes**. Why work it out 60 times a second?

To **bake** light is to work it out once, ahead of time, with the slow and correct method, and to save the answer in a picture. The game then only **reads** the picture. Reading a pixel from a picture is one of the cheapest things a graphics card can do.

```
   BAKE (once, on your Mac, takes minutes)        PLAY (every frame, takes no time)

   +--------+    +---------+    +--------------+        +--------------+    +--------+
   | level  | -> | Cycles  | -> | lightmap.png | =====> | lightmap.png | -> | screen |
   | lamps  |    | (slow,  |    | (a picture   |        | (just read   |    |        |
   |        |    | correct)|    |  of light)   |        |  a pixel)    |    |        |
   +--------+    +---------+    +--------------+        +--------------+    +--------+
```

It is like a cake. Baking takes an hour. Eating a slice takes a moment, and you do not bake the cake again for every slice.

> **Stop and predict:** the doors in this game slide open and shut. Can their shadows be baked into the picture? Think about it; the answer is in Part 3.

---

## Part 2: Direct Light, Bounced Light and Soft Shadows

### What is direct light?

**Direct light** is light that travels from the lamp straight to a surface, with nothing in the way. It is the first leg of the light's journey.

### What is indirect light?

**Indirect light** is light that has already hit at least one surface and bounced off it. Each time light leaves a surface and travels on, that is one **bounce**. The other name for indirect light is **bounced light**.

```
   side view of one room

      ceiling   ==========[ lamp ]==========
                            |   \
                   direct   |    \  direct
                            |     \
                            v      v
      floor     ------------*------*---------
                                    \
                                     \  one bounce: INDIRECT light,
                                      \ now a little floor-coloured
                                       v
                                  +----*----+
                                  |  wall   |
```

Two things happen at every bounce:

1. **The light gets weaker.** No surface throws back all the light that lands on it. A dark surface keeps most of it.
2. **The light picks up colour.** Light that bounces off a warm cream floor is a little cream-coloured afterwards.

Without indirect light, any surface the lamp cannot "see" is pure black. Think about the ceiling of a room with the lamp set into it. The lamp shines **down**. Not one ray of direct light reaches the ceiling. Yet in a real room you can see the ceiling perfectly well. Everything you see up there is bounced light.

### See it for yourself

The two pictures below are the same room, the same lamps and the same camera. They were rendered by `light_figs.py`, a second script in this week's folder. The only difference is one number: how many bounces Cycles was allowed.

![Room A lit by direct light only: the floor and walls are lit, the ceiling is black except for the lamp panel, and the near side of a crate is black.](img/WEEK017-FIG01.png)

**Figure 1.** Room A with **zero bounces**: direct light only. Look for:

- The ceiling is black. Only the square lamp panel shows, because a second small lamp shines up onto it (you will meet it in Part 7).
- The crate in front of the camera has a lit top and a pitch-black side. The side faces away from the lamp.
- The top of the walls, where they meet the ceiling, fades into black.
- Through the two doorways the next rooms look the same: lit floors, black above.

![The same view with bounced light: the ceiling and its beams are now visible and the side of the crate shows its wooden planks.](img/WEEK017-FIG02.png)

**Figure 2.** The same view with up to **eight bounces**. Look for:

- The ceiling is there, with its two dark beams and the moulding round the top of the walls. All of that light went down to the floor or the walls first and came back up.
- The side of the crate now shows its planks. It is lit by light off the floor and the walls.
- The lit parts of the walls and the floor hardly changed. Direct light is still the strongest light in the room. Bounced light fills in what direct light cannot reach.

Figure 1 is roughly what a simple real-time lamp gives you, plus shadows. Figure 2 is what the bake gives you.

### What is a soft shadow?

A **shadow** is a place the light cannot reach because something is in the way. A shadow has a sharp edge only if the light comes from a single tiny point. Real lamps have a size. The lamp in each room is a glowing square one meter across.

From the floor, look up at that square past the edge of a crate. In some places you see the whole lamp. In some you see none of it. In between there is a strip where you see **part** of the lamp, so you get part of its light. That strip is the soft edge.

```
                 [=== lamp, 1 m wide ===]
                  \                    /
                   \                  / \
                    \                /   \
                  +----------+      /     \
                  |  crate   |     /       \
                  |          |    /         \
   ---------------+----------+###:::.........--------------
                              ^   ^      ^
                              |   |      |
                  full shadow |   |      full light (sees all of the lamp)
                     (sees no |   |
                       lamp)  |   soft edge (sees part of the lamp)
```

A lamp with a size is called an **area light**. The bigger the area light, the wider and softer the edge of every shadow. A soft shadow where an object meets the floor makes the object look as if it truly stands there. Without it, a crate seems to float.

---

## Part 3: The Lightmap

### What is a lightmap?

A **lightmap** is a picture that holds light. It is a texture, like the marble picture, but it does not say what colour a surface is. Each pixel says **how much light lands on one small patch of the level**.

A pixel of a texture has its own name: a **texel**. You will see that word in the code's printed output.

The game uses the two pictures together. For each pixel on the screen it reads the surface colour from one picture and the light from the other, and multiplies them:

```
     surface colour          light               what you see
     (Week 16 textures)      (lightmap)

     +------------+        +------------+        +------------+
     | marble,    |        | bright in  |        | lit marble,|
     | the same   |   x    | the middle,|   =    | darker in  |
     | everywhere |        | dark in    |        | the corner |
     |            |        | the corner |        |            |
     +------------+        +------------+        +------------+
```

Bright light times any colour gives that colour. No light (zero) times any colour gives black. That one multiplication is the whole of baked lighting on the game's side.

### Why does the lightmap need its own UV set?

Remember the review. The marble's UVs **tile**: thousands of places on the floor share one pixel of marble. For a lightmap that would be a disaster. If the bright middle of the floor and the dark corner shared one pixel, which brightness would the pixel hold?

So the lightmap needs UVs with one strict rule:

> **Every bit of surface in the level gets its own private patch of the picture. No two faces overlap.**

| | First UV set (`UVMap`, Week 16) | Second UV set (`Light`, this week) |
| --- | --- | --- |
| Used for | Colour, roughness, metal, normal pictures | The lightmap |
| Range of `u`, `v` | Runs far past 1.0 | Always between 0.0 and 1.0 |
| May faces share pixels? | Yes, that is the point of tiling | Never |
| Made by | `uv_box` (projecting from the world) | `light_uv` (unwrapping) |
| Name in the glTF file | `TEXCOORD_0` | `TEXCOORD_1` |

Here are real numbers from the level. The top of the floor slab is one big face, 25.5 m on a side. These are the UVs of its four corners in each set (you will print them yourself in Week 17a):

| Corner | `UVMap` (tiling) | `Light` (private) |
| ------ | ---------------- | ----------------- |
| 1 | (-2.083, -6.25) | (0.347, 0.347) |
| 2 | (-2.083, 2.25) | (0.003, 0.347) |
| 3 | (6.417, 2.25) | (0.003, 0.003) |
| 4 | (6.417, -6.25) | (0.347, 0.003) |

In `UVMap` the floor runs from -2.083 to 6.417. That is 8.5 units, so the marble picture repeats 8.5 times across the floor (8.5 × 3 m = 25.5 m). In `Light` the same floor sits in one corner of the picture, from 0.003 to 0.347, and nothing else is allowed in there.

### What are unwrapping, islands and an atlas?

To **unwrap** a mesh is to cut its surface into flat pieces and lay them side by side on a picture, the way you could cut a cardboard box along its edges and press it flat on a table. Each flat piece is called an **island**. A picture that holds many islands packed together is called an **atlas**.

```
   a crate in the level                 the same crate, unwrapped

        +--------+                      +----+ +----+ +----+
       /  top   /|                      |top | |side| |side|   each face has its
      +--------+ |                      +----+ +----+ +----+   own patch; the gaps
      |        | +                      +----+ +----+          between patches are
      | side   |/                       |side| |side|          the margin
      +--------+                        +----+ +----+
```

### The real lightmap

This is the lightmap the finished game uses, `engine/assets/lightmap.png`. The real file is 4096 pixels on each side. The copy below was shrunk to 1024 so it fits on the page.

![The game's lightmap: a black square with four bright squares at the bottom left, four dim brown squares above them, rows of grey rectangles in the middle and many tiny pieces along the top and right.](img/WEEK017-FIG03.png)

**Figure 3.** The game's real lightmap, shrunk. Every lit shape is one island. Look for:

- **Bottom left, four bright squares.** This is the floor. It is one island, because the floor is one slab. The dark cross that splits it into four is where the inner walls stand on the floor: no light gets under a wall. Each square is one room.
- **The glow in the middle of each bright square.** That is the pool of light under the room's lamp. It is the brightest part of the floor, and it fades toward the walls.
- **The small dark squares in the corners of each room,** and one small dark square near the middle of three of them. These are places where something stands on the floor: the crate stacks, the corner pilasters and the three pedestals. Round each one the floor is darker, with a soft edge. Those are the baked shadows.
- **Above the floor, four dim brown squares.** This is the ceiling. It is much darker than the floor, and it is brownish, not white. No direct light reaches the ceiling. All of this is bounced light, and it has picked up the colour of the surfaces it bounced off. The small black square in each is where the lamp panel covers the ceiling, and the two dark lines are where the two beams cover it.
- **The grey rectangles in the middle.** These are the walls.
- **Four tiny pure-white squares near the top.** These are the undersides of the four lamp panels, the brightest surfaces in the level.
- **The crumbs along the top and the right.** Mouldings, door casings, crate sides and the thin strips of every rounded edge. The level has 9,433 faces, and each needs its own patch.
- **The black.** Unused picture. About 37.5% of the pixels hold light (you will count them in Week 17a). Packing odd shapes into a square always wastes some.

### How fine is the lightmap?

The level has about 2,840 square meters of surface. A 4096 × 4096 picture has almost 17 million texels. Spread over the level, that comes to about 55 texels for each meter, so one texel covers a patch a little under 2 cm across. A shadow edge can be that sharp and no sharper.

| Lightmap size | Texels per meter | One texel covers |
| ------------- | ---------------- | ---------------- |
| 512 | 6.9 | 14.5 cm |
| 1024 | 13.8 | 7.3 cm |
| 2048 | 27.5 | 3.6 cm |
| 4096 (the game) | about 55 | about 1.8 cm |

The first three rows were printed by this week's program. The last row is the 1024 row times four, because the unwrap is the same and only the picture is bigger.

### What baking cannot do

Now the answer to the question in Part 1. A lightmap is worked out once, for things that hold still. So:

- **Doors cast no baked shadow.** They are not even in the level mesh. A door that slides open would leave its shadow behind on the floor.
- **Drones, the gold pieces and the exit pillar cast no baked shadow** either, for the same reason. They are separate models, called **props**, that the game moves.
- **The baked light cannot change.** You cannot switch a lamp off in the game, because its light is already painted on.

The moving things are lit a different, simpler way, with real-time lamps in the shader. That is Week 18. This is the trade every game with baked light makes: beautiful light on the things that stay still, simple light on the things that move.

---

## Part 4: The Plan, and Three Numbers

### Where the bake sits in `build`

All the code this week is in `engine/build_level.py`, the file you have been reading since Week 13. Here is its `build` function. The last five lines are new this week.

```python
def build() -> None:
    """Build the whole level, prove it free of z-fighting, and bake its light.

    Returns:
        None.
    """
    clear_scene()
    mat = build_materials()
    build_shell(mat)
    build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(DOORWAYS):
        casing(i, cx, cz, along_x, mat["trim"])
    for r, (cx, cz) in enumerate(ROOMS):
        room_finish(r, cx, cz, mat)
    build_furniture(mat)
    check_coplanar()
    bevel_all(SQUARE)
    uv_all()
    level = join_level()
    light_uv(level)
    add_lamps()
    setup_cycles()
    bake_light(level)
```

| Line | Week | What it does |
| ---- | ---- | ------------ |
| `clear_scene()` | 13 | Empties the Blender scene. |
| `mat = build_materials()` | 16 | Makes the eight textured materials. |
| `build_shell(mat)`, `build_walls(mat)` | 14 | The floor, the ceiling and the walls. |
| The `casing` loop | 14 | The frame round each of the four doorways. |
| The `room_finish` loop | 15 | Mouldings, pilasters, beams and the lamp panel in each room. |
| `build_furniture(mat)` | 15 | Crate stacks and pedestals. |
| `check_coplanar()` | 15 | Proves that no two faces share a plane. |
| `bevel_all(SQUARE)` | 16 | Rounds the edges of everything but the floor, walls and ceiling. |
| `uv_all()` | 16 | The first UV set, for the textures. |
| `level = join_level()` | **17** | Joins every box into one mesh and removes faces nobody can see. |
| `light_uv(level)` | **17** | Gives that mesh its second UV set. |
| `add_lamps()` | **17** | Hangs the lamps. |
| `setup_cycles()` | **17** | Switches Blender to the Cycles path tracer. |
| `bake_light(level)` | **17** | Bakes the light into a picture and saves it. |

The order matters. You cannot unwrap the level before it is one mesh. You cannot bake before there are lamps to shine and UVs to say where each texel is.

### Three numbers

Near the top of the file, with the other measurements, are the three numbers of the week:

```python
#: The lightmap's width and height in pixels.
LIGHT_SIZE: int = 4096
#: The brightest baked light the lightmap can hold; level.fs multiplies by it.
LIGHT_RANGE: float = 4.0
#: The power of each room's ceiling lamp, in watts.
LAMP_WATTS: float = 700.0
```

```python
LIGHT_SIZE: int = 4096
```

The lightmap is a square, 4096 pixels wide and 4096 tall. `int` is a type hint: it tells the reader that this is a whole number. 4096 is 2 multiplied by itself 12 times. Graphics cards like picture sizes that are powers of two. Halve it and the bake is quicker but every shadow is blurrier, as the table in Part 3 shows.

```python
LIGHT_RANGE: float = 4.0
```

This is the brightest light the picture can hold. It is the subject of Part 9. For now: the light is divided by 4.0 before it is saved, and the game multiplies it by 4.0 again.

```python
LAMP_WATTS: float = 700.0
```

How strong each room's lamp is. Blender measures a lamp's power in watts, but do not compare this with the number on a light bulb's box. A bulb's box tells you how much electricity it uses. Blender's number is the light that comes out. Treat it as a brightness dial: 700 lights a 12 m room well.

> **Watch out:** the line that starts `#:` above each number is a comment for people and for documentation tools. Python skips it. The value is set by the line below it.

---

## Part 5: `join_level` and `hidden_face` Line by Line

### Why join everything?

The level is 194 separate boxes. A lightmap is one picture with one set of non-overlapping UVs. If every box were unwrapped on its own, every box would try to fill the whole picture, and they would all overlap. So first the 194 boxes become **one mesh**. Then one unwrap lays all of its faces out on one picture.

There is a second gain. Some faces of those boxes can never be seen: the outside of the outer walls, the top of the ceiling slab, the underside of the floor slab. Each would take up texels and get nothing but darkness. `join_level` throws them away.

```python
def join_level() -> bpy.types.Object:
    """Join every mesh into one object and drop the faces nobody can see.

    Faces outside the rooms (the shell's outer skin) or lying on the outer
    boundary and facing away are removed, so the lightmap spends no pixels on
    them.

    Returns:
        The single joined level object.
    """
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    level = bpy.context.active_object
    level.name = "Level"
    lo = (-HALF, 0.0, -PITCH - HALF)
    hi = (PITCH + HALF, WALL_H, HALF)
    bm = bmesh.new()
    bm.from_mesh(level.data)
    dead = [f for f in bm.faces if hidden_face(f, lo, hi)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(level.data)
    bm.free()
    return level
```

### Breaking Down `join_level`

```python
def join_level() -> bpy.types.Object:
```

The function takes nothing and hands back one Blender object: the joined level. The functions after it need that object, so `build` keeps it in a variable named `level`.

```python
    """Join every mesh into one object and drop the faces nobody can see.
    ...
    """
```

The docstring. It names both jobs and says why the second one is worth doing: "so the lightmap spends no pixels on them".

```python
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
```

`bpy.data.objects` is every object in the Blender file. This line makes a list of the ones whose type is `"MESH"`, which means the ones made of faces. The square brackets with a `for` inside are a **list comprehension**: a short way to build a list by walking another one and keeping what passes the `if`. Right now every object is a mesh, but lamps are objects too, and they are added later. The test keeps the function correct whatever order things happen in.

```python
    bpy.ops.object.select_all(action="DESELECT")
```

Blender's tools work on whatever is **selected**, exactly as they do when you click in the window. This line makes sure nothing is selected, so the next lines start clean.

```python
    for obj in meshes:
        obj.select_set(True)
```

Selects every mesh, one at a time. It is the script's way of pressing A in the 3D view.

```python
    bpy.context.view_layer.objects.active = meshes[0]
```

Among the selected objects, Blender needs one **active object**: the one the others are joined **into**. Any mesh will do, so the script takes the first in the list. Remember which one it is. It matters in a moment.

```python
    bpy.ops.object.join()
```

Joins every selected mesh into the active one. This is Ctrl+J in the window. After this line there is one object with all the faces. Each face keeps its material and its Week 16 UVs.

```python
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
```

This is the most important line of the function, and it looks like the least. Every Blender object has an **origin**: a point that says where the object is. The corners of its faces are stored **relative to that origin**, not relative to the world. Those two ways of measuring have names:

- **World space**: measured from the one fixed zero point of the whole scene.
- **Local space**: measured from the object's own origin.

To **apply a transform** is to move the origin to the world's zero point and rewrite every corner so that nothing visibly moves. Afterwards local space and world space are the same thing, and a corner's stored numbers are its true place in the world.

```python
    level = bpy.context.active_object
    level.name = "Level"
```

Takes hold of the joined object and names it `Level`. That name ends up in the glTF file.

```python
    lo = (-HALF, 0.0, -PITCH - HALF)
    hi = (PITCH + HALF, WALL_H, HALF)
```

Two corners of the box of air that the four rooms fill, in world space. `HALF` is 6, `PITCH` is 12.5 and `WALL_H` is 4, so:

| | x | y | z |
| --- | --- | --- | --- |
| `lo` | -6.0 | 0.0 | -18.5 |
| `hi` | 18.5 | 4.0 | 6.0 |

```
   top view (x across, z down the page)

            x = -6                          x = 18.5
   z = -18.5  +-------------+--+-------------+
              |             |  |             |
              |      B      |  |      C      |
              |             |  |             |
              +-------------+--+-------------+      everything a player
              |             |  |             |      can ever see is inside
              |      A      |  |      D      |      this box, from the floor
              |             |  |             |      (y = 0) to the ceiling
   z = 6      +-------------+--+-------------+      (y = 4)
```

The outer walls are 0.5 m thick and stand **outside** this box. So are the body of the floor slab and the body of the ceiling slab.

```python
    bm = bmesh.new()
    bm.from_mesh(level.data)
```

**BMesh** is Blender's tool kit for editing a mesh from a script: walking its faces, asking questions about them, deleting some. The first line makes an empty BMesh. The second copies the level's faces into it.

```python
    dead = [f for f in bm.faces if hidden_face(f, lo, hi)]
```

Another list comprehension. It walks every face and keeps the ones for which `hidden_face` says `True`. The list is named `dead` because these faces are about to go.

```python
    bmesh.ops.delete(bm, geom=dead, context="FACES")
```

Deletes them. `context="FACES"` means "remove these faces", and their corners too if nothing else uses them.

```python
    bm.to_mesh(level.data)
    bm.free()
```

Writes the edited faces back into the level, then lets go of the BMesh's memory. Without `to_mesh` the deletion would happen in the copy and be lost.

```python
    return level
```

Hands the joined, trimmed level back to `build`.

### The helper: `hidden_face`

```python
def hidden_face(face: bmesh.types.BMFace, lo: tuple, hi: tuple) -> bool:
    """Tell whether a face lies outside the rooms or on their skin facing out.

    Args:
        face: The face to test.
        lo: The low corner of the space the rooms fill.
        hi: The high corner of that space.

    Returns:
        True if no player can ever see the face.
    """
    c = face.calc_center_median()
    eps = 0.001
    for k in range(3):
        if c[k] < lo[k] - eps or c[k] > hi[k] + eps:
            return True
        if abs(c[k] - lo[k]) <= eps and face.normal[k] < -0.5:
            return True
        if abs(c[k] - hi[k]) <= eps and face.normal[k] > 0.5:
            return True
    return False
```

### Breaking Down `hidden_face`

```python
def hidden_face(face: bmesh.types.BMFace, lo: tuple, hi: tuple) -> bool:
```

It takes one face and the two corners of the box of air. It answers `True` or `False`. A function that answers yes or no has the return type `bool`.

```python
    c = face.calc_center_median()
```

`c` is the middle of the face: the average of its corners. It is three numbers, `c[0]`, `c[1]` and `c[2]`, for x, y and z.

```python
    eps = 0.001
```

A tiny distance: one millimeter. `eps` is short for **epsilon**, the usual name for "a number small enough not to matter". Decimal sums in a computer are not always exact, so the code never asks "is this exactly on the boundary?". It asks "is this within a millimeter of the boundary?".

```python
    for k in range(3):
```

Runs the tests three times: `k` is 0 for x, 1 for y and 2 for z.

```python
        if c[k] < lo[k] - eps or c[k] > hi[k] + eps:
            return True
```

**Test 1: is the face's center outside the box?** If it is below the low side or above the high side on this axis, no player can see it. Examples: the outer face of an outer wall, the top of the ceiling slab, the underside of the floor slab.

```python
        if abs(c[k] - lo[k]) <= eps and face.normal[k] < -0.5:
            return True
```

**Test 2: is the face ON the low boundary and facing out?** Every face has a **normal**: an arrow one unit long that points straight out of its front. `face.normal[k] < -0.5` means the arrow points mostly toward the low end of this axis, which is away from the rooms. `abs` strips the minus sign from a number, so `abs(c[k] - lo[k]) <= eps` means "within a millimeter of the boundary".

```python
        if abs(c[k] - hi[k]) <= eps and face.normal[k] > 0.5:
            return True
```

**Test 3:** the same for the high boundary, with the arrow pointing toward the high end.

Why are tests 2 and 3 needed? Because two different faces can lie on the boundary. Take the plane y = 0, the floor:

```
   side view at the floor

         room (inside the box)
                                           ^ normal points UP, into the room
   y = 0 =====================*=======     |  the floor's top face: KEEP
         floor slab (outside the box)

   a wall stands on the floor. Its bottom face is ALSO at y = 0:

         | wall |
   y = 0 +--*---+                          |  normal points DOWN, out of
            |                              v  the room: DELETE
```

Both faces have their center on the boundary. Only the direction of the normal tells them apart. The floor's top passes test 2 untouched, because its normal's y is +1, not less than -0.5.

```python
    return False
```

If no test fired on any of the three axes, the face can be seen. It stays.

When you run the bake, the level has 9,660 faces before this step and 9,433 after it. So 227 faces are removed.

### The bug that `transform_apply` prevents

Go back to the line `bpy.context.view_layer.objects.active = meshes[0]`. Which mesh is first in the list? Blender keeps its objects sorted by name, and the first name in that order is `Case0Head`, the header of the casing over doorway 0. Its origin is at x = 6.25, y = 3.0625, z = 0.

After the join, the whole level is one object whose origin is **that point**, three meters up in a doorway. Every corner of every face is stored relative to it. So the floor's top face, which is at height 0 in the world, is stored at height 0 - 3.0625 = **-3.0625**.

Now imagine `hidden_face` running on those stored numbers. `lo` and `hi` are world-space numbers. Test 1 asks: is -3.0625 below 0? Yes. **Delete the floor.**

This is not a made-up danger. An earlier version of this function made exactly this mistake: it removed hidden faces while the mesh was still in the object's local space. The floor went, and the bake came out black. The fix is the one line that applies the transform first.

You can measure it. Week 17a does the join by hand and runs the test both ways. These are the real results:

| | Faces `hidden_face` would delete | Is the floor deleted? |
| --- | --- | --- |
| Before `transform_apply` (floor center stored as y = -3.0625) | 7,883 of 9,660 | Yes |
| After `transform_apply` (floor center stored as y = 0.0) | 227 of 9,660 | No |

Without the line, four fifths of the level would be thrown away: everything stored below "zero", which is everything below the top of a doorway.

And here is what the bake itself prints when the line is left out (this is the worked answer to exercise 6, run with the quick settings):

```
lightmap faces 1777
lightmap lit texels 169091 percentiles 10/50/90/99/max [0.0001, 0.001, 0.026, 7.9875, 23.4891]
```

Only 1,777 faces are left of 9,433. The middle value of the light is 0.001, where a healthy bake has 0.24. That picture is black. The health report in `save_light`, which you will read in Part 9, exists to catch exactly this.

> **Watch out:** this kind of bug gives no error message. The script runs to the end and writes a picture. The picture is simply wrong. When numbers that should be in the world are compared with numbers that are relative to an object, the computer cannot know. Only you can.

---

## Part 6: `light_uv` Line by Line

```python
def light_uv(level: bpy.types.Object) -> None:
    """Give the level a second UV set in which no two faces overlap.

    The first set tiles the textures; this one unwraps every surface to its own
    patch of one square image, sized by its area, which a lightmap needs.

    Args:
        level: The joined level object.

    Returns:
        None.
    """
    mesh = level.data
    mesh.uv_layers["UVMap"].active_render = True
    mesh.uv_layers.active = mesh.uv_layers.new(name="Light")
    bpy.ops.object.select_all(action="DESELECT")
    level.select_set(True)
    bpy.context.view_layer.objects.active = level
    print("lightmap faces", len(mesh.polygons))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.002)
    bpy.ops.object.mode_set(mode="OBJECT")
```

### Breaking Down `light_uv`

```python
def light_uv(level: bpy.types.Object) -> None:
```

It takes the joined level and hands nothing back. Its work is stored inside the level's mesh.

```python
    mesh = level.data
```

An object in Blender is a wrapper: a name, a place, and a link to its data. For a mesh object the data is the mesh itself, with its corners, faces and UV sets. This line gives that mesh a short name.

```python
    mesh.uv_layers["UVMap"].active_render = True
```

A mesh may carry several UV sets. Blender calls each one a **UV layer**. Two different flags can be set on them:

| Flag | Meaning |
| ---- | ------- |
| `active_render` | The set the textures use when the mesh is drawn. One set has it. |
| `active` | The set that tools write to and that the bake uses. One set has it. |

This line pins `active_render` on `UVMap`, the Week 16 set. The textures go on using their tiling UVs whatever happens next. It also means `UVMap` is written to the glTF file as the first set.

```python
    mesh.uv_layers.active = mesh.uv_layers.new(name="Light")
```

Two things in one line. `mesh.uv_layers.new(name="Light")` makes a new UV layer called `Light`. Putting it into `mesh.uv_layers.active` makes it the set that tools work on. Without this line the unwrap below would write over the Week 16 UVs and wreck every texture.

```python
    bpy.ops.object.select_all(action="DESELECT")
    level.select_set(True)
    bpy.context.view_layer.objects.active = level
```

The same three steps as in `join_level`: select nothing, then select the level and make it the active object. The unwrap tool works on the active object.

```python
    print("lightmap faces", len(mesh.polygons))
```

Prints how many faces are about to be unwrapped. `len` counts the items in a list. For the game's level it prints `lightmap faces 9433`.

```python
    bpy.ops.object.mode_set(mode="EDIT")
```

Blender has modes. In **Object Mode** you move whole objects. In **Edit Mode** you work on the faces inside one object. The unwrap tool only exists in Edit Mode. This line is the Tab key.

```python
    bpy.ops.mesh.select_all(action="SELECT")
```

Selects every face, because the tool unwraps only the faces that are selected. This is the A key in Edit Mode.

```python
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.002)
```

The unwrap itself. **Smart UV Project** is one of Blender's automatic unwrappers. It does three things:

1. It groups neighbouring faces that point in nearly the same direction, and cuts the mesh between the groups. Each group becomes an island.
2. It lays every island flat, at a size that matches its real area. A big wall gets a big island. A small strip of bevel gets a small one. That is why every part of the level gets the same number of texels per meter.
3. It packs all the islands into the square from 0 to 1.

| Argument | Value | Meaning |
| -------- | ----- | ------- |
| `angle_limit` | `math.radians(66.0)` | Faces whose directions differ by less than 66 degrees may share an island. The level is made of boxes, so its big faces meet at 90 degrees and are always cut apart. The small rounded edges turn gently and stay joined to a neighbour. |
| `island_margin` | `0.002` | The gap left between islands, as a fraction of the picture. |

`math.radians` turns degrees into **radians**, the angle unit Blender's tools expect. A half turn is 180 degrees, or about 3.14159 radians.

The **margin** matters more than it looks. When the game reads the lightmap it blends neighbouring texels to keep the light smooth. With no gap, a texel at the edge of a bright wall island would blend with a texel of the dark island next to it, and a faint dark line would show along every edge in the game. The gap keeps islands out of each other's reach.

```python
    bpy.ops.object.mode_set(mode="OBJECT")
```

Back to Object Mode. The new UVs are stored in the `Light` layer, and `Light` is still the active layer. The bake will use it.

> **Look deeper:** the two UV sets do not fight. One corner of one face simply carries two pairs of numbers: where it is on the texture pictures, and where it is on the lightmap. The game's vertex shader receives both, as `vertexTexCoord` and `vertexTexCoord2`.

---

## Part 7: `add_lamps` Line by Line

```python
def add_lamps() -> None:
    """Hang an area light under each room's lamp panel, for the bake only.

    A strong light shines down into the room and a weak one shines up onto the
    panel, so the panel itself bakes bright. The scene's up axis is Y.

    Returns:
        None.
    """
    for cx, cz in ROOMS:
        for name, watts, turn in (("Down", LAMP_WATTS, -1.0), ("Up", LAMP_WATTS * 0.1, 1.0)):
            data = bpy.data.lights.new(name, "AREA")
            data.energy, data.size, data.color = watts, 1.0, (1.0, 0.93, 0.82)
            lamp = bpy.data.objects.new(name, data)
            lamp.location = (cx, 3.8125, cz)
            lamp.rotation_euler = (turn * math.pi / 2.0, 0.0, 0.0)
            bpy.context.scene.collection.objects.link(lamp)
```

### Breaking Down `add_lamps`

```python
def add_lamps() -> None:
```

No parameters and no return value. It adds lamp objects to the scene.

The docstring says "for the bake only". These lamps live in Blender. They are never written into the game. By the time you play, their light is already in the picture.

```python
    for cx, cz in ROOMS:
```

`ROOMS` holds the center of each room as an x and a z: A (0, 0), B (0, -12.5), C (12.5, -12.5) and D (12.5, 0). The loop runs once for each room, with `cx` and `cz` set to that room's center.

```python
        for name, watts, turn in (("Down", LAMP_WATTS, -1.0), ("Up", LAMP_WATTS * 0.1, 1.0)):
```

A second loop inside the first. It runs twice per room, once for each row of this small table:

| `name` | `watts` | `turn` | What it is |
| ------ | ------- | ------ | ---------- |
| `"Down"` | 700.0 | -1.0 | The real lamp. It shines down into the room. |
| `"Up"` | 70.0 | 1.0 | A weak helper, one tenth as strong. It shines up. |

Four rooms times two lamps is eight lamps.

Why the `Up` lamp? In Week 15 you built a lamp panel in each ceiling: a pale square box that is meant to look like a glowing light fitting. But the `Down` lamp hangs **below** the panel and shines away from it. No direct light touches the panel. It would bake as a dull grey square in the ceiling, which is an odd thing for a lamp to be. The little `Up` lamp shines onto the panel's underside so that it bakes bright. You saw it in Figure 1: the panel was lit even with zero bounces.

```python
            data = bpy.data.lights.new(name, "AREA")
```

Makes the light's settings. `"AREA"` asks for an area light: a flat glowing shape with a size, the kind that gives soft shadows.

```python
            data.energy, data.size, data.color = watts, 1.0, (1.0, 0.93, 0.82)
```

Three settings in one line. Python hands the three values on the right to the three names on the left, in order.

| Setting | Value | Meaning |
| ------- | ----- | ------- |
| `energy` | `watts` | The lamp's power: 700 or 70. |
| `size` | `1.0` | The glowing square is 1 m on a side, the same size as the panel above it. |
| `color` | `(1.0, 0.93, 0.82)` | Red, green and blue from 0 to 1. Full red, a little less green, less blue again: a warm white, like a household bulb. |

```python
            lamp = bpy.data.objects.new(name, data)
```

The settings alone are not in the scene. This line makes an object that carries them. It is the same wrapper idea as before: an object is a place, and its data says what is at that place.

```python
            lamp.location = (cx, 3.8125, cz)
```

Puts the lamp at the room's center, 3.8125 m up. The lamp panel's underside is at 3.875 m. So the lamp hangs 0.0625 m, one sixteenth of a meter, below the panel. Remember that Y is up in this project, so the height is the middle number.

```
   side view at the ceiling of one room (heights in meters)

   4.0    =========+==================+=========   ceiling
                   |    lamp panel    |
   3.875           +------------------+
                           ^ Up lamp (70 W) shines up onto the panel
   3.8125          <------ 1 m ------->            both lamps are here
                           v Down lamp (700 W) shines down into the room
```

Both lamps are at the same point. They do not get in each other's way, because a lamp in Cycles is not a solid thing. Light passes straight through it.

```python
            lamp.rotation_euler = (turn * math.pi / 2.0, 0.0, 0.0)
```

A new area light shines along its own negative Z axis. In this project that is sideways, not down, so the lamp must be turned. `rotation_euler` holds three angles, one about each of the X, Y and Z axes, in radians. `math.pi / 2.0` is a quarter turn. With `turn` at -1.0 the lamp makes a quarter turn about X one way and ends up shining toward negative Y: **down**. With `turn` at 1.0 it turns the other way and shines **up**.

```python
            bpy.context.scene.collection.objects.link(lamp)
```

Links the lamp object into the scene. Until this line the lamp exists in the file but is in no scene, and it would light nothing.

### Where the lamps are

![The level seen from straight above with the ceiling lifted off: four rooms of checkered floor, each with a pool of light in the middle that fades toward dark corners, a black square at each center and two dark lines down each room.](img/WEEK017-FIG04.png)

**Figure 4.** The level from straight above with the ceiling slab taken away, rendered by `light_figs.py` with the real lamps. The top of the picture is negative Z, so room B is top left, C top right, A bottom left and D bottom right. Look for:

- **A pool of light in the middle of each room.** It is brightest under the lamp and fades toward the walls. The corners are the darkest part of every room.
- **The black square in the middle of each room.** That is the lamp panel, seen from above. Its top would be against the ceiling, so it gets no light. The lamps hang just under it.
- **Two dark lines down each room.** These are the two ceiling beams, also seen from above.
- **The crate stacks,** one toward each corner of each room, and in room A (bottom left) the pedestal, a little above the lamp panel in the picture.
- **The lamps themselves do not appear.** A lamp in Blender is not drawn in a render. You only see what it lights.

---

## Part 8: `setup_cycles` Line by Line

```python
def setup_cycles() -> None:
    """Switch the scene to Cycles on the GPU, ready to bake soft light.

    Returns:
        None.
    """
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = 192
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    world = bpy.data.worlds.new("Dim")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
    scene.world = world
```

### Breaking Down `setup_cycles`

```python
    scene = bpy.context.scene
```

The **scene** is the world Blender is working on, with its objects and its render settings. This line gives it a short name.

```python
    scene.render.engine = "CYCLES"
```

Blender has more than one **render engine**, the part that turns a scene into a picture. Only Cycles, the path tracer, can bake. This line chooses it.

```python
    prefs = bpy.context.preferences.addons["cycles"].preferences
```

Cycles keeps its hardware settings in Blender's preferences, not in the scene. This line reaches them. In the window they are under Edit > Preferences > System.

```python
    prefs.compute_device_type = "METAL"
```

A **GPU** is the graphics chip. It does thousands of small sums at once, which is exactly what a path tracer needs. **Metal** is Apple's way for a program to use the GPU on a Mac. This line tells Cycles to use Metal.

```python
    prefs.get_devices()
```

Asks Cycles to look for the hardware it can use and fill in its list. Without this line the list in a fresh headless Blender is empty.

```python
    for device in prefs.devices:
        device.use = True
```

Ticks the box beside every device in the list. On the Mac this book was written on, the list has two entries: the processor and its GPU.

```python
    scene.cycles.device = "GPU"
```

The preferences said which hardware **may** be used. This line tells this scene to **use** it. Leave it out and Cycles runs on the processor alone, which is slower.

```python
    scene.cycles.samples = 192
```

A **sample** is one ray of light followed to its end. For each texel of the lightmap, Cycles follows 192 of them and averages what they find. With few samples the average is rough and the picture is speckled with **noise**, like a photo taken in the dark. More samples give a cleaner picture and take longer, in direct proportion.

```python
    scene.cycles.use_denoising = True
```

**Denoising** is a clean-up step that smooths away the speckles that are left. It is what lets 192 samples look as clean as thousands.

```python
    scene.cycles.max_bounces = 8
```

A ray may bounce up to eight times before Cycles stops following it. You saw what 0 and 8 look like in Figures 1 and 2. After eight bounces so little light is left that following it further would change nothing you could see.

```python
    world = bpy.data.worlds.new("Dim")
    world.use_nodes = True
```

The **world** is Blender's sky: light that comes from everywhere, from far away. These lines make a new world named `Dim` and switch on its node set-up.

```python
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
```

Sets the sky's strength to zero. The level is a sealed building with no windows. If the sky gave off light, some would leak in through the tiny gaps a computer's arithmetic leaves, and every corner would be a little too bright. With the strength at 0.0, the only light in the bake comes from the eight lamps.

```python
    scene.world = world
```

Makes `Dim` the world of this scene. Without this line the new world would exist but not be used.

---

## Part 9: `bake_light` and `save_light` Line by Line

```python
def bake_light(level: bpy.types.Object) -> None:
    """Bake every lamp's direct and bounced light into one lightmap image.

    The bake leaves surface colour out, so the image holds only light: soft
    shadows under the mouldings and crates, darker corners, and the colour the
    floor bounces up onto the walls. It is written to ``assets/lightmap.png``.

    Args:
        level: The joined level object, with its ``Light`` UV set active.

    Returns:
        None.
    """
    image = bpy.data.images.new("Lightmap", LIGHT_SIZE, LIGHT_SIZE, float_buffer=True)
    for mat in level.data.materials:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        mat.node_tree.nodes.active = node
    bpy.ops.object.select_all(action="DESELECT")
    level.select_set(True)
    bpy.context.view_layer.objects.active = level
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=8)
    save_light(image)
```

### Breaking Down `bake_light`

```python
    image = bpy.data.images.new("Lightmap", LIGHT_SIZE, LIGHT_SIZE, float_buffer=True)
```

Makes a new, empty picture inside Blender, named `Lightmap`, 4096 by 4096. The last argument is the interesting one. An ordinary picture stores each colour as a whole number from 0 to 255, where 255 means "as bright as the picture can show". A **float buffer** stores each colour as a decimal number with no top limit. Light has no top limit either: the panel right above a lamp gets many times more light than a wall. With `float_buffer=True` the bake can write 0.02 for a dim corner and 40.0 for a lamp panel, and both are kept.

```python
    for mat in level.data.materials:
```

Walks the level's materials. There are eight: floor, wall, wainscot, trim, ceiling, lamp, crate and stone.

```python
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = image
```

Adds one more Image Texture node to the material and points it at the lightmap picture. Notice what is **not** here: the node is not connected to anything. It changes nothing about how the material looks.

```python
        mat.node_tree.nodes.active = node
```

So why add it? Because of a rule in Blender that catches everyone the first time: **the bake writes into the picture of the active Image Texture node of each material.** There is no "bake to this file" setting. The active node is the address. This line makes the new node the active one.

```
   one material's nodes, after these three lines

   [colour picture] ----> Base Color  \
   [roughness]      ----> Roughness    >  Principled BSDF ----> output
   [normal map]     ----> Normal      /

   [Lightmap picture]  (not wired to anything)   <-- ACTIVE: the bake writes here
```

Every material gets the **same** picture. The eight materials share one lightmap, because the `Light` UV set gave every face of the whole level its own patch of that one picture.

> **Watch out:** if the active node of a material is its colour picture, the bake overwrites the colour picture with light. If a material has no active Image Texture node, Blender stops with an error. If two materials point at two different pictures, you get two half-filled lightmaps. All eight must point at one.

```python
    bpy.ops.object.select_all(action="DESELECT")
    level.select_set(True)
    bpy.context.view_layer.objects.active = level
```

Select only the level and make it active, once more. The bake works on the selected, active object.

```python
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=8)
```

The bake. This one line is where the seconds, or minutes, go. For every texel that an island covers, Cycles finds the spot on the level that the texel belongs to, sends 192 rays out from it, and writes down how much light arrives.

| Argument | Value | Meaning |
| -------- | ----- | ------- |
| `type` | `"DIFFUSE"` | Bake the **diffuse** light: the soft, even light a matt surface scatters in every direction. It does not depend on where the viewer stands, which is why it can be stored in a picture. Shiny highlights do depend on the viewer, so they cannot be baked. |
| `pass_filter` | `{"DIRECT", "INDIRECT"}` | Which parts to include. Direct light and bounced light: yes. The third choice, `"COLOR"`, is **left out**. |
| `margin` | `8` | After baking, spread the colour at the edge of each island 8 pixels outward into the empty gap. |

Leaving out `"COLOR"` is what makes the picture a light**map** and not a painting of the level. With `"COLOR"` in, each texel would hold light times the surface's own colour: the marble's black squares would be baked in, at the lightmap's coarse 2 cm per texel. With it out, each texel holds only the light. The sharp marble comes from the Week 16 texture, and the game multiplies the two.

The curly braces make a **set**: a group of values where order does not matter and nothing appears twice.

The `margin` is the partner of `island_margin` in `light_uv`. That one left a gap between islands. This one fills the gap near each island with the island's own edge colour, so that when the game blends neighbouring texels at an edge, it blends light with the same light and not with black.

```python
    save_light(image)
```

The light is now in Blender's memory. This hands the picture to the function that saves it.

### `save_light`

```python
def save_light(image: bpy.types.Image) -> None:
    """Scale the baked light into the 0..1 range and save it as an 8-bit PNG.

    Args:
        image: The floating-point lightmap just baked.

    Returns:
        None.
    """
    px = np.empty(LIGHT_SIZE * LIGHT_SIZE * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    rgb = px.reshape(-1, 4)[:, :3]
    lit = rgb[rgb.max(axis=1) > 1e-5]
    print("lightmap lit texels", len(lit), "percentiles 10/50/90/99/max",
          [round(float(np.percentile(lit, q)), 4) for q in (10, 50, 90, 99, 100)])
    rgb /= LIGHT_RANGE
    image.pixels.foreach_set(px)
    image.filepath_raw = str(Path(__file__).resolve().parent / "assets" / "lightmap.png")
    image.file_format = "PNG"
    image.save()
    print(f"wrote {image.filepath_raw}")
```

### The problem `save_light` solves

A PNG file cannot hold a number above 1.0. Its brightest value means "1.0", and anything brighter is cut down to that. Cutting off the top like this is called **clipping**.

But the baked light does go above 1.0. In the game's lightmap, half of the lit texels are below about 0.25, one in ten is above about 1.16, and the floor right under a lamp is above 4. If the picture were saved as it is, everything from 1.0 up would be flattened to the same value, and the pool of light under each lamp would become a flat, featureless disc.

The fix is one division. Before saving, divide every value by `LIGHT_RANGE`, which is 4.0. Now light from 0 to 4 fits into the file's 0 to 1. When the game reads a texel, it multiplies by 4.0 and gets the light back.

```
   baked light           divide by 4        stored in the PNG       game multiplies by 4

   0.0  (black)    --->     0.0      --->         0.0         --->        0.0
   0.25 (typical)  --->     0.0625   --->         0.0625      --->        0.25
   1.0             --->     0.25     --->         0.25        --->        1.0
   4.0             --->     1.0      --->         1.0         --->        4.0
   40.0 (a panel)  --->    10.0      --->  1.0  (clipped)     --->        4.0
```

Only light brighter than 4.0 is clipped now. In the game's lightmap that is about 1.5 of every hundred lit texels: the lamp panels and the small patch of floor right under each lamp. Clipping a lamp panel to "very bright" is harmless. It is meant to look blown out.

> **Stop and predict:** why not make `LIGHT_RANGE` 100, so that nothing at all is clipped?

Because the file has only so many steps between 0 and 1. With a range of 100, the typical light of 0.25 would be stored as 0.0025, down among the very first steps, and the gentle fade of light across a wall would turn into visible stripes. A range of 4 keeps the common values spread over plenty of steps and gives up only the very brightest.

### Breaking Down `save_light`

```python
    px = np.empty(LIGHT_SIZE * LIGHT_SIZE * 4, dtype=np.float32)
```

`np` is **NumPy**, a Python library for doing arithmetic on millions of numbers at once. It comes with Blender. This line makes an array, a long row of numbers, big enough for the picture: 4096 × 4096 pixels, times 4 numbers per pixel (red, green, blue and **alpha**, which is how solid the pixel is). That is 67,108,864 numbers. `np.empty` reserves the room without filling it in. `float32` is the same kind of number as a `float` in C.

```python
    image.pixels.foreach_get(px)
```

Copies every number of the baked picture into the array in one fast step.

```python
    rgb = px.reshape(-1, 4)[:, :3]
```

Two steps. `px.reshape(-1, 4)` looks at the long row as a table with 4 columns, one row per pixel; the `-1` means "work out the number of rows yourself". Then `[:, :3]` takes every row but only the first three columns: red, green and blue, without alpha.

This does **not** copy the numbers. `rgb` is a **view**: another way of looking at the same memory as `px`. Change `rgb` and `px` changes too. That matters four lines down.

```python
    lit = rgb[rgb.max(axis=1) > 1e-5]
```

`rgb.max(axis=1)` gives, for each pixel, the largest of its three colours. `> 1e-5` asks whether that is more than 0.00001. The result picks out the pixels that hold some light, which leaves out the black, unused parts of the atlas. `lit` is only used for the report on the next line.

```python
    print("lightmap lit texels", len(lit), "percentiles 10/50/90/99/max",
          [round(float(np.percentile(lit, q)), 4) for q in (10, 50, 90, 99, 100)])
```

Prints a short health report. A **percentile** tells you where a value stands among all the others: the 50th percentile is the value that half of the numbers are below, and the 99th is the value that 99 in every 100 are below. `round(..., 4)` keeps four decimal places. For this week's quick bake the line prints:

```
lightmap lit texels 447518 percentiles 10/50/90/99/max [0.0328, 0.2409, 1.1189, 4.5566, 43.7256]
```

Read it like a doctor reads a chart. The middle value is 0.24: the level is not too dark. The 90th percentile is 1.12: most of the light is well inside the range of 4. The 99th is 4.56, a little over 4, so a little more than one value in a hundred will be clipped. The brightest texel of all is 43.7, which is a lamp panel. If the first numbers were all 0.0, the bake would be black, and you would know something was wrong (a deleted floor, perhaps) before ever starting the game.

```python
    rgb /= LIGHT_RANGE
```

The division. `/=` means "divide in place". Because `rgb` is a view of `px`, this changes the red, green and blue inside `px` and leaves the alpha column alone.

```python
    image.pixels.foreach_set(px)
```

Copies the scaled numbers back into Blender's picture.

```python
    image.filepath_raw = str(Path(__file__).resolve().parent / "assets" / "lightmap.png")
```

Works out where to save. `__file__` is a name Python gives every script: the path of the script's own file. `.resolve().parent` is the folder that file is in, which is `engine`. The `/` signs join path parts. So the picture goes to `engine/assets/lightmap.png`, wherever on your disk the project is. Remember this line: this week's program changes where it points.

```python
    image.file_format = "PNG"
    image.save()
```

Chooses the PNG format and writes the file.

```python
    print(f"wrote {image.filepath_raw}")
```

Says where the file went. The `f` before the quotes makes an **f-string**: the part in curly braces is replaced by the value of that expression.

### Two honest details about the file

**The file is not 8-bit.** The docstring says "8-bit PNG", but look at the file that is really written. `sips` is a picture tool that comes with macOS:

```
sips -g pixelWidth -g pixelHeight -g bitsPerSample engine/assets/lightmap.png
```

```
  pixelWidth: 4096
  pixelHeight: 4096
  bitsPerSample: 16
```

Sixteen bits for each colour, not eight. When Blender saves a float picture as a PNG it uses PNG's larger size, with 65,536 steps for each colour where an 8-bit file has 256. That is why the file is big: 35,226,451 bytes. The idea of the function is unchanged, because a 16-bit PNG still cannot hold anything above 1.0, so the division by `LIGHT_RANGE` is needed just the same. And the game ends up with 8 bits anyway: raylib turns the picture into 8 bits per colour as it loads it. A small console test with raylib's `LoadImage` reports the loaded picture as `4096x4096 | R8G8B8`, which is 50,331,648 bytes in memory.

**The numbers in the file are curved.** Blender does not write the light values into the PNG as they are. It first bends them with a standard curve called **sRGB**, which spends more of the file's steps on dark values, where your eye is most sensitive. Raising a stored value to the power 2.2 undoes the curve, near enough. So the full recipe for getting light back out of the file has two steps, and you will see both in the shader below.

---

## Part 10: `export`, `main` and a First Look at the Shader

### `export`

```python
def export() -> None:
    """Write the whole scene to ``assets/level.glb`` next to this script.

    Returns:
        None.
    """
    out = Path(__file__).resolve().parent / "assets" / "level.glb"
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

You met `export` in Week 13. Read it again now that the level has two UV sets.

```python
    out = Path(__file__).resolve().parent / "assets" / "level.glb"
```

The same path sum as in `save_light`: the `assets` folder beside the script, and the file `level.glb`.

```python
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
```

Calls Blender's glTF exporter. `"GLB"` asks for the single-file form, with the texture pictures packed inside.

```python
        export_yup=False,
```

Keeps the axes as the script built them. This project already builds with Y up, so the exporter must not turn anything.

```python
        export_tangents=True,
        export_normals=True,
```

Writes each corner's normal and its **tangent**, a second arrow that lies along the surface. The shader needs both to use the normal maps of Week 16.

```python
        export_texcoords=True,
```

The line that matters this week. "Texcoords" is short for texture coordinates: the UVs. The exporter writes **every** UV layer the mesh has. The glTF format names them by number:

| Blender UV layer | Name in the glTF file | Used for |
| ---------------- | --------------------- | -------- |
| `UVMap` | `TEXCOORD_0` | The textures |
| `Light` | `TEXCOORD_1` | The lightmap |

This week's program reads the finished file back and prints the list, so you will see `TEXCOORD_1` with your own eyes.

Notice what is **not** exported: the lightmap picture. The Image Texture node that holds it is wired to nothing, so the exporter leaves it out of the `.glb`. The lightmap travels as its own file, `lightmap.png`, and the game loads it separately.

```python
    print(f"wrote {out}")
```

Says where the file went.

### `main`

```python
def main() -> None:
    """Build the level, print its collision boxes and export it to glTF.

    Returns:
        None.
    """
    build()
    print_solids()
    export()


if __name__ == "__main__":
    main()
```

```python
    build()
```

Everything in Part 4: build the level, join it, unwrap it, light it and bake it. When `build` returns, `lightmap.png` is on disk.

```python
    print_solids()
```

Prints the list of solid boxes for the game's collision code. It has nothing to do with light; it is used in Week 19.

```python
    export()
```

Writes `level.glb`, with both UV sets.

```python
if __name__ == "__main__":
    main()
```

Python sets the name `__name__` to `"__main__"` only when a file is run directly. When another script **imports** the file to use its functions, `__name__` is the module's own name and `main` is not called. This guard is what lets this week's program import `build_level.py` and call its functions one by one without starting a full-quality bake.

### A first look at the other end

The game reads the lightmap in a small program that runs on the graphics card, called a **shader**. You will read all of `engine/shaders/level.fs` in Week 18. For now, look at just two lines of it.

```glsl
const float LIGHT_RANGE = 4.0; // must match build_level.py
```

The same number as in the Python file. The comment is a warning: if you change one and not the other, the game's light will be too bright or too dark.

```glsl
        vec3 light = pow(texture(lightmap, fragTexCoord2).rgb, vec3(2.2)) * LIGHT_RANGE;
```

Read it from the inside out:

| Piece | What it does |
| ----- | ------------ |
| `texture(lightmap, fragTexCoord2)` | Reads the lightmap at this pixel's **second** UV, the one from the `Light` layer. |
| `.rgb` | Takes the red, green and blue. |
| `pow(..., vec3(2.2))` | Raises each to the power 2.2, which undoes the sRGB curve. |
| `* LIGHT_RANGE` | Multiplies by 4.0, which undoes the division in `save_light`. |

The result, `light`, is the amount of light Cycles worked out for this spot. A few lines later the shader multiplies the surface's colour by it. That is the multiplication from Part 3, written in code.

```
   build_level.py (once)                              level.fs (every pixel, every frame)

   light  --/ 4.0-->  --sRGB curve-->  lightmap.png  --power 2.2-->  --x 4.0-->  light
```

Every step on the left is undone by a step on the right, in the opposite order.

---

## Part 11: The Code of This Week

The real bake is in `engine/build_level.py`, and you have now read every line of it. But you should not run that file to learn. It takes minutes, and it writes over the game's own `lightmap.png` and `level.glb`.

This week's program, `bake_light.py`, runs **the same functions** with three changes made from the outside:

| Change | Game's bake | This week's quick bake |
| ------ | ----------- | ---------------------- |
| Lightmap size | 4096 | 1024 |
| Cycles samples | 192 | 16 |
| Output folder | `engine/assets/` | `WEEK017/out/assets/` |

It does not copy the engine's code and it does not edit it. It imports the engine's file as a module and changes three of its settings in memory. So if the engine's bake is ever improved, this program picks up the improvement.

There are four files this week: `bake_light.py` (the program), `light_figs.py` (the figures), and the `Makefile` and `build.sh` that run them.

### `bake_light.py`

```python
#!/usr/bin/env python3
r"""Bake the level's lightmap at low quality, into this week's own folder.

The real bake lives in ``engine/build_level.py``. It builds the four rooms,
joins them into one mesh, gives that mesh a second UV set, hangs a lamp in
each room, and asks Cycles to work out how much light lands on every bit of
every surface. At full quality that takes minutes of GPU time and writes into
``engine/assets``.

This script runs exactly the same pipeline, with three things changed from
the outside: the lightmap is smaller, Cycles takes fewer samples, and every
file is written under ``out/`` in this week's folder. It also times each
stage and reads the finished files back, so you can see what was made.

Run it headless, with no Blender window, from the ``WEEK017`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python bake_light.py

It writes ``out/assets/lightmap.png`` and ``out/assets/level.glb``. To try
another quality, give a size and a sample count after a bare ``--``::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python bake_light.py -- 2048 32
"""

from __future__ import annotations

import json
import struct
import sys
import time
from pathlib import Path
from typing import Any, Callable

import bpy
import numpy as np

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import build_level as bl  # noqa: E402 (needs the path line above first)


def numbers_after_dashes() -> list[int]:
    """Collect the whole numbers typed after ``--`` on the command line.

    Blender stops reading its own options at a bare ``--``, so whatever
    follows is left for the script.

    Returns:
        The numbers in the order they were typed; empty if there were none.
    """
    if "--" not in sys.argv:
        return []
    return [int(word) for word in sys.argv[sys.argv.index("--") + 1 :] if word.isdigit()]


#: Where this week's files are written. Nothing goes into ``engine/``.
OUT: Path = HERE / "out"
#: The numbers given on the command line: a size, then a sample count.
EXTRA: list[int] = numbers_after_dashes()
#: The quick lightmap's width and height in pixels (the game's is 4096).
QUICK_SIZE: int = EXTRA[0] if len(EXTRA) > 0 else 1024
#: How many Cycles samples the quick bake takes (the game's bake takes 192).
QUICK_SAMPLES: int = EXTRA[1] if len(EXTRA) > 1 else 16
#: The engine's own ``setup_cycles``, kept so ``quick_cycles`` can call it.
REAL_SETUP: Callable[[], None] = bl.setup_cycles
#: The stages of the pipeline to time, in the order they run.
STAGES: tuple[str, ...] = (
    "join_level",
    "light_uv",
    "add_lamps",
    "setup_cycles",
    "bake_light",
    "export",
)


def redirect() -> None:
    """Point the engine script's output at this week's ``out`` folder.

    ``build_level.py`` finds its ``assets`` folder from ``__file__``, the path
    of its own file. Giving the module a new ``__file__`` inside ``out`` moves
    both the lightmap and the glTF there, without editing the engine.

    Returns:
        None.
    """
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    bl.__file__ = str(OUT / "build_level.py")


def timed(name: str) -> None:
    """Wrap one function of ``build_level`` so it prints how long it took.

    Args:
        name: The function's name inside the ``build_level`` module.

    Returns:
        None.
    """
    real: Callable[..., Any] = getattr(bl, name)

    def wrapper(*args: Any) -> Any:
        """Call the real function and print its running time.

        Args:
            *args: Whatever the real function takes.

        Returns:
            Whatever the real function returns.
        """
        start = time.perf_counter()
        result = real(*args)
        print(f"stage {name:<13}{time.perf_counter() - start:7.2f} s")
        return result

    setattr(bl, name, wrapper)


def quick_cycles() -> None:
    """Lower the Cycles sample count after the engine has set Cycles up.

    Returns:
        None.
    """
    REAL_SETUP()
    bpy.context.scene.cycles.samples = QUICK_SAMPLES


def uv_area(mesh: bpy.types.Mesh, poly: bpy.types.MeshPolygon) -> float:
    """Measure the area one face covers in the ``Light`` UV set.

    Args:
        mesh: The level mesh.
        poly: One face of it.

    Returns:
        The face's area in UV units, where the whole image is 1.0.
    """
    uv = [mesh.uv_layers["Light"].data[i].uv for i in poly.loop_indices]
    pairs = zip(uv, uv[1:] + uv[:1])
    return abs(sum(a.x * b.y - b.x * a.y for a, b in pairs)) / 2.0


def report_density() -> None:
    """Print how many lightmap pixels cover one meter of the level.

    Returns:
        None.
    """
    mesh = bpy.data.objects["Level"].data
    meters = sum(poly.area for poly in mesh.polygons)
    used = sum(uv_area(mesh, poly) for poly in mesh.polygons)
    per_meter = (used * bl.LIGHT_SIZE**2 / meters) ** 0.5
    print(f"surface {meters:.1f} square meters on {100.0 * used:.1f}% of the image")
    print(f"density {per_meter:.1f} pixels per meter, {100.0 / per_meter:.1f} cm per pixel")


def report_png(path: Path) -> None:
    """Read the lightmap back and print its size and the light it holds.

    Blender turns the file's numbers back into plain amounts of light as it
    loads them, so multiplying by ``LIGHT_RANGE`` gives what the bake found.

    Args:
        path: The lightmap PNG that was just written.

    Returns:
        None.
    """
    image = bpy.data.images.load(str(path))
    px = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    rgb = px.reshape(-1, 4)[:, :3] * bl.LIGHT_RANGE
    lit = rgb[rgb.max(axis=1) > 1e-5]
    print(f"lightmap {image.size[0]} x {image.size[1]} pixels, {path.stat().st_size} bytes")
    print(f"lit pixels {len(lit)} of {len(rgb)} ({100.0 * len(lit) / len(rgb):.1f}%)")
    print(f"light read back: median {np.median(lit):.4f}, brightest {lit.max():.4f}")


def report_glb(path: Path) -> None:
    """Read the glTF back and print the vertex data its mesh carries.

    A ``.glb`` file starts with a 12-byte header and then a chunk of JSON
    text that lists everything in the file.

    Args:
        path: The ``.glb`` file that was just written.

    Returns:
        None.
    """
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + length])
    prims = doc["meshes"][0]["primitives"]
    print(f"level.glb {len(data)} bytes, {len(doc['meshes'])} mesh, {len(prims)} primitives")
    print("attributes", sorted(prims[0]["attributes"]))


def main() -> None:
    """Run the real pipeline at low quality and report what it made.

    Returns:
        None.
    """
    print(f"quick bake: {QUICK_SIZE} pixels a side, {QUICK_SAMPLES} samples")
    redirect()
    bl.LIGHT_SIZE = QUICK_SIZE
    bl.setup_cycles = quick_cycles
    for name in STAGES:
        timed(name)
    start = time.perf_counter()
    bl.build()
    bl.export()
    print(f"whole pipeline     {time.perf_counter() - start:7.2f} s")
    report_density()
    report_png(OUT / "assets" / "lightmap.png")
    report_glb(OUT / "assets" / "level.glb")


if __name__ == "__main__":
    main()
```

### Breaking Down `bake_light.py`

```python
#!/usr/bin/env python3
```

The **shebang** line. It tells a Unix shell that this file is a Python 3 script. Blender runs the file with its own Python, so the line is not used here, but every Python file in the book starts with it.

```python
r"""Bake the level's lightmap at low quality, into this week's own folder.
...
"""
```

The module docstring: what the file is for and how to run it. The `r` before the quotes makes it a **raw string**, in which a backslash is just a backslash. The run commands in the docstring end their lines with a backslash, so this keeps them as written.

```python
from __future__ import annotations
```

Lets the type hints in this file use the newest style, whatever version of Python reads it. It must be the first real line of code.

```python
import json
import struct
import sys
import time
from pathlib import Path
from typing import Any, Callable
```

Six tools from Python's own library:

| Import | Used for |
| ------ | -------- |
| `json` | Reading the list of contents inside a `.glb` file. |
| `struct` | Reading a whole number out of raw bytes. |
| `sys` | The module search path and the command line. |
| `time` | A stopwatch. |
| `Path` | File paths that can be joined with `/`. |
| `Any`, `Callable` | Type hints: "any type" and "something that can be called, such as a function". |

```python
import bpy
import numpy as np
```

`bpy` is Blender itself, as a Python module. It only exists inside Blender. `numpy` is the array library from Part 9, given the short name `np`.

```python
HERE: Path = Path(__file__).resolve().parent
```

`HERE` is the folder this script is in: `WEEK017`. It is the same path sum that `save_light` uses.

```python
sys.path.insert(0, str(HERE.parent / "engine"))
```

`sys.path` is the list of folders Python searches when it meets an `import`. `HERE.parent` is the folder above `WEEK017`, so `HERE.parent / "engine"` is the `engine` folder. `insert(0, ...)` puts it at the front of the list. Without this line the next line would fail, because Python would have no idea where `build_level.py` is.

```python
import build_level as bl  # noqa: E402 (needs the path line above first)
```

Loads `engine/build_level.py` as a module and names it `bl`. From here on, `bl.LIGHT_SIZE` is that file's `LIGHT_SIZE` and `bl.build` is its `build`. Importing runs the file from top to bottom, which defines its numbers and functions, but the guard at its end keeps `main` from running. The comment is for code-checking tools, which like every import at the top of a file. This one cannot be, because it needs the line before it.

```python
def numbers_after_dashes() -> list[int]:
```

A helper that reads the command line. It returns a list of whole numbers.

```python
    if "--" not in sys.argv:
        return []
```

`sys.argv` is the list of words on the command line that started the program. Blender has a rule: it stops reading its own options at a bare `--`, and leaves everything after it for the script. If there is no `--`, nothing was given, and the function returns an empty list.

```python
    return [int(word) for word in sys.argv[sys.argv.index("--") + 1 :] if word.isdigit()]
```

`sys.argv.index("--")` finds where the `--` is. `[... + 1 :]` takes every word after it. The list comprehension keeps the words made only of digits and turns each into a whole number with `int`. So `-- 2048 32` gives `[2048, 32]`.

```python
OUT: Path = HERE / "out"
```

The folder for everything this week makes: `WEEK017/out`. The project's `.gitignore` file leaves this folder out of the repository, because what is in it can always be made again.

```python
EXTRA: list[int] = numbers_after_dashes()
```

Calls the helper once and keeps the answer.

```python
QUICK_SIZE: int = EXTRA[0] if len(EXTRA) > 0 else 1024
QUICK_SAMPLES: int = EXTRA[1] if len(EXTRA) > 1 else 16
```

The first number given is the lightmap's size, and the second is the sample count. `a if test else b` is Python's way of choosing between two values: if a number was given, use it, and if not, use 1024 pixels and 16 samples.

```python
REAL_SETUP: Callable[[], None] = bl.setup_cycles
```

Keeps hold of the engine's own `setup_cycles` under a second name. In Python a function is a value like any other: you can store it in a variable and call it later. The program is about to put a different function under the name `bl.setup_cycles`, and it must still be able to reach the original.

```python
STAGES: tuple[str, ...] = (
    "join_level",
    "light_uv",
    "add_lamps",
    "setup_cycles",
    "bake_light",
    "export",
)
```

The names of the six functions to time: the five new lines of `build` from Part 4, and `export`.

```python
def redirect() -> None:
    ...
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
```

Makes the folder `out/assets`. `parents=True` also makes `out` if it is missing. `exist_ok=True` means "do not complain if the folder is already there".

```python
    bl.__file__ = str(OUT / "build_level.py")
```

The neatest line in the file. Remember how `save_light` and `export` decide where to write: `Path(__file__).resolve().parent / "assets"`, the `assets` folder beside the script's own file. They read `__file__` at the moment they run. So this line changes the module's `__file__` to a path inside `out`. No file of that name exists, and none needs to. From now on the engine's functions believe they live in `WEEK017/out`, and they write to `WEEK017/out/assets`.

> **Watch out:** this must happen **before** `bl.build()` is called, and it is the reason this script can never damage the game's files. If you write a bake script of your own, do this first.

Not everything moves. The textures are still found, because `build_level.py` worked out its `TEX_DIR` once, at import time, when `__file__` still held the true path.

```python
def timed(name: str) -> None:
    ...
    real: Callable[..., Any] = getattr(bl, name)
```

`timed` puts a stopwatch round one function of the engine. `getattr(bl, name)` fetches something from the module by its name as text: `getattr(bl, "join_level")` is the same as `bl.join_level`. The original function is kept in `real`.

```python
    def wrapper(*args: Any) -> Any:
```

A function defined **inside** another function. It will stand in for the original. `*args` collects whatever arguments it is called with, however many there are, so the one wrapper fits `add_lamps()`, which takes none, and `light_uv(level)`, which takes one.

```python
        start = time.perf_counter()
        result = real(*args)
        print(f"stage {name:<13}{time.perf_counter() - start:7.2f} s")
        return result
```

`time.perf_counter()` reads a precise clock, in seconds. The wrapper notes the time, calls the real function with the same arguments, and prints how long it took. In the f-string, `{name:<13}` pads the name with spaces to 13 characters so the numbers line up, and `:7.2f` prints a number 7 characters wide with 2 decimal places. Then it returns whatever the real function returned. That matters for `join_level`, which hands back the level.

```python
    setattr(bl, name, wrapper)
```

`setattr` is the partner of `getattr`: it stores something in the module under a name. This puts the wrapper where the original was. When `build` later says `join_level()`, Python looks the name up in the module, finds the wrapper, and so the call is timed. Swapping a function for a wrapper like this is a common technique in Python.

```python
def quick_cycles() -> None:
    ...
    REAL_SETUP()
    bpy.context.scene.cycles.samples = QUICK_SAMPLES
```

`setup_cycles` in the engine sets the samples to 192, written straight into its body. There is no setting to change from outside. So this function first calls the real one, which does all fifteen lines of Part 8, and then lowers the one value it wants different.

```python
def uv_area(mesh: bpy.types.Mesh, poly: bpy.types.MeshPolygon) -> float:
    ...
    uv = [mesh.uv_layers["Light"].data[i].uv for i in poly.loop_indices]
```

A helper for the report: how much of the picture does one face cover? This line collects the `Light` UVs of the face's corners. `poly.loop_indices` are the numbers of this face's corners in the mesh's long list of corners.

```python
    pairs = zip(uv, uv[1:] + uv[:1])
```

Pairs each corner with the next one round the face. `uv[1:] + uv[:1]` is the same list turned by one place, so the last corner is paired with the first. `zip` walks two lists side by side.

```python
    return abs(sum(a.x * b.y - b.x * a.y for a, b in pairs)) / 2.0
```

The **shoelace formula**, an old trick for the area of any flat shape from the positions of its corners: for each pair of neighbours multiply crosswise, subtract, add everything up and halve it. `abs` removes the minus sign that appears when the corners run clockwise.

```python
def report_density() -> None:
    ...
    mesh = bpy.data.objects["Level"].data
```

Finds the joined level by the name that `join_level` gave it, and takes its mesh.

```python
    meters = sum(poly.area for poly in mesh.polygons)
    used = sum(uv_area(mesh, poly) for poly in mesh.polygons)
```

Two totals over every face. `meters` is the real surface of the level in square meters. `used` is the share of the picture the islands cover, where 1.0 would be all of it.

```python
    per_meter = (used * bl.LIGHT_SIZE**2 / meters) ** 0.5
```

`**` means "to the power of". `used * bl.LIGHT_SIZE**2` is the number of texels the islands cover. Divide by the square meters to get texels per square meter. Raising to the power 0.5 is the square root, which turns "per square meter" into "per meter along a line".

```python
    print(f"surface {meters:.1f} square meters on {100.0 * used:.1f}% of the image")
    print(f"density {per_meter:.1f} pixels per meter, {100.0 / per_meter:.1f} cm per pixel")
```

Prints both. `:.1f` is one decimal place. 100 cm divided by the pixels in a meter is the size of one pixel in centimeters. These two lines produced the table in Part 3.

```python
def report_png(path: Path) -> None:
    ...
    image = bpy.data.images.load(str(path))
```

Proof that the file is real: load the PNG back from disk, as a fresh picture.

```python
    px = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
```

The same two lines as in `save_light`, sized from the loaded picture's own width and height.

```python
    rgb = px.reshape(-1, 4)[:, :3] * bl.LIGHT_RANGE
```

One row per pixel, three colours, times 4.0. As Blender loads this PNG it undoes the sRGB curve for you, so multiplying by `LIGHT_RANGE` is all that is left to do. `rgb` now holds the light the bake found, or 4.0 where it was clipped.

```python
    lit = rgb[rgb.max(axis=1) > 1e-5]
```

Keeps the pixels that hold some light, exactly as `save_light` did.

```python
    print(f"lightmap {image.size[0]} x {image.size[1]} pixels, {path.stat().st_size} bytes")
    print(f"lit pixels {len(lit)} of {len(rgb)} ({100.0 * len(lit) / len(rgb):.1f}%)")
    print(f"light read back: median {np.median(lit):.4f}, brightest {lit.max():.4f}")
```

Three lines of report: the picture's size and the file's size in bytes (`path.stat().st_size`); how many pixels hold light; and the **median**, which is another name for the 50th percentile, with the brightest value. If the round trip works, the median here matches the 50th percentile that `save_light` printed before the file was written, and the brightest is 4.0.

```python
def report_glb(path: Path) -> None:
    ...
    data = path.read_bytes()
```

Reads the whole `.glb` file into memory as raw bytes.

```python
    length = struct.unpack_from("<I", data, 12)[0]
```

A `.glb` file has a simple layout. First come 12 bytes of header. Then comes a chunk that begins with its own length (4 bytes) and its type (4 bytes), followed by that many bytes of text. `struct.unpack_from("<I", data, 12)` reads 4 bytes starting at byte 12 as one whole number; `"<I"` means "an unsigned whole number, lowest byte first". That number is the length of the text.

```python
    doc = json.loads(data[20 : 20 + length])
```

The text starts at byte 20 (12 + 4 + 4). It is written in **JSON**, a plain-text way of writing lists and tables that many programs share. `json.loads` turns it into Python lists and dictionaries.

```python
    prims = doc["meshes"][0]["primitives"]
```

The first mesh in the file, and its **primitives**: the pieces of the mesh, one per material.

```python
    print(f"level.glb {len(data)} bytes, {len(doc['meshes'])} mesh, {len(prims)} primitives")
    print("attributes", sorted(prims[0]["attributes"]))
```

Prints the file's size, the number of meshes and primitives, and the **attributes** of the first primitive: the kinds of data stored for every corner. This is where `TEXCOORD_1` will appear.

```python
def main() -> None:
    ...
    print(f"quick bake: {QUICK_SIZE} pixels a side, {QUICK_SAMPLES} samples")
```

Says what is about to happen, so the output is clear when you look at it later.

```python
    redirect()
```

First of all, move the output to `out/`. Nothing below can now touch `engine/`.

```python
    bl.LIGHT_SIZE = QUICK_SIZE
```

The first quality change. `bake_light` and `save_light` look up `LIGHT_SIZE` in the module each time they run, so changing it here changes the size of the picture they make.

```python
    bl.setup_cycles = quick_cycles
```

The second quality change: `build` will now call `quick_cycles` when it says `setup_cycles()`.

```python
    for name in STAGES:
        timed(name)
```

Puts a stopwatch round each of the six stages. `setup_cycles` is in the list, so the wrapper goes round `quick_cycles`, which is what that name holds by now. The order of these lines matters.

```python
    start = time.perf_counter()
    bl.build()
    bl.export()
    print(f"whole pipeline     {time.perf_counter() - start:7.2f} s")
```

Starts a clock, then runs the engine's own `build` and `export`: the real pipeline, every function of Parts 4 to 10. Then it prints the total time. The program does not call `print_solids`, because the collision list is not this week's subject.

```python
    report_density()
    report_png(OUT / "assets" / "lightmap.png")
    report_glb(OUT / "assets" / "level.glb")
```

The three reports, read back from the level in memory and from the two files on disk.

```python
if __name__ == "__main__":
    main()
```

The same guard as in the engine's file. It lets Week 17a import this script and call its parts one at a time.

### `light_figs.py`

This is the script that rendered Figures 1, 2 and 4. It builds the same rooms and hangs the same lamps, but it **renders** pictures from a camera and bakes nothing.

```python
#!/usr/bin/env python3
r"""Render the lighting figures for Week 17.

The week bakes the level's light into a lightmap. This script builds the real
four rooms with the functions of ``engine/build_level.py``, hangs the real
lamps with ``add_lamps``, and renders three pictures with Cycles: room A lit
by direct light only, the same view with bounced light added, and the whole
level from above with the ceiling lifted off, to show where the lamps hang.
It then copies the quick lightmap that ``bake_light.py`` made, if there is
one, as one more figure.

Run it headless, with no Blender window, from the ``WEEK017`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python light_figs.py

It writes ``WEEK017-FIG01.png``, ``FIG02``, ``FIG04`` and ``FIG05`` into ``img/``.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402

#: Where the figures are written.
OUT: Path = HERE / "img"
#: The quick lightmap that ``bake_light.py`` writes.
QUICK_MAP: Path = HERE / "out" / "assets" / "lightmap.png"
#: How many Cycles samples each figure takes.
SAMPLES: int = 96
#: Where the room camera stands in room A, at eye height, and where it looks.
EYE: tuple[float, float, float] = (-5.0, 1.7, 5.0)
LOOK: tuple[float, float, float] = (3.0, 1.0, -4.5)
#: The middle of the whole level on the floor, as x, y, z.
MIDDLE: tuple[float, float, float] = (bl.PITCH / 2.0, 0.0, -bl.PITCH / 2.0)


def build_rooms() -> None:
    """Build the four finished rooms and their lamps, without baking.

    These are the same calls, in the same order, as the first half of
    ``build`` in ``build_level.py``. The boxes stay separate objects.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = bl.build_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
    for r, (cx, cz) in enumerate(bl.ROOMS):
        bl.room_finish(r, cx, cz, mat)
    bl.build_furniture(mat)
    bl.bevel_all(bl.SQUARE)
    bl.uv_all()
    bl.add_lamps()
    bl.setup_cycles()


def room_camera() -> None:
    """Stand a wide-angle camera in a corner of room A, with Y as up.

    Returns:
        None.
    """
    br.add_camera(EYE, LOOK)
    bpy.context.scene.camera.data.lens = 18.0


def top_camera() -> None:
    """Hang a flat, map-like camera over the level, looking straight down.

    The picture's right is +X and its top is -Z, like the level maps in the
    book. An orthographic camera has no perspective, so walls stay straight.

    Returns:
        None.
    """
    data = bpy.data.cameras.new("Top")
    data.type, data.ortho_scale = "ORTHO", 27.0
    cam = bpy.data.objects.new("Top", data)
    cam.location = Vector(MIDDLE) + Vector((0.0, 30.0, 0.0))
    turn = Matrix(((1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, 1.0, 0.0))).transposed()
    cam.rotation_euler = turn.to_euler()
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam


def shot(number: int, bounces: int, width: int = 960, height: int = 720) -> None:
    """Render one numbered figure with a chosen number of light bounces.

    Args:
        number: The figure number, from 1 up.
        bounces: How many times a ray of light may bounce; 0 is direct only.
        width: The picture's width in pixels.
        height: The picture's height in pixels.

    Returns:
        None.
    """
    scene = bpy.context.scene
    scene.cycles.samples, scene.cycles.max_bounces = SAMPLES, bounces
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.view_settings.view_transform = "AgX"
    scene.render.filepath = str(OUT / f"WEEK017-FIG{number:02d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"rendered {scene.render.filepath}")


def main() -> None:
    """Render every lighting figure of the week.

    Returns:
        None.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    build_rooms()
    room_camera()
    shot(1, 0)
    shot(2, 8)
    bpy.data.objects.remove(bpy.data.objects["Ceiling"])
    top_camera()
    shot(4, 8, 900, 900)
    if QUICK_MAP.exists():
        shutil.copy(QUICK_MAP, OUT / "WEEK017-FIG05.png")


if __name__ == "__main__":
    main()
```

### Breaking Down `light_figs.py`

The first lines are the same as in `bake_light.py`: the shebang, a docstring, the `__future__` line, the imports, `HERE`, and the line that adds `engine` to the search path.

```python
import shutil
```

A library for copying files. It is used once, at the very end.

```python
from mathutils import Matrix, Vector
```

Blender's own math types. A `Vector` is a point or a direction. A `Matrix` is a table of numbers that can turn things.

```python
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402
```

Two modules from `engine`. `book_render.py` is the small render studio the book's figures use. Only its camera helper is needed here.

```python
OUT: Path = HERE / "img"
QUICK_MAP: Path = HERE / "out" / "assets" / "lightmap.png"
SAMPLES: int = 96
```

Where the figures go, where the quick lightmap is, and how many samples each render takes.

```python
EYE: tuple[float, float, float] = (-5.0, 1.7, 5.0)
LOOK: tuple[float, float, float] = (3.0, 1.0, -4.5)
```

The camera for Figures 1 and 2 stands at `EYE`, in a corner of room A at eye height (1.7 m), and looks toward `LOOK`, across the room.

```python
MIDDLE: tuple[float, float, float] = (bl.PITCH / 2.0, 0.0, -bl.PITCH / 2.0)
```

The middle of the whole level on the floor: x = 6.25, z = -6.25. The top-down camera hangs over this point.

```python
def build_rooms() -> None:
    ...
    bl.clear_scene()
    mat = bl.build_materials()
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
    for r, (cx, cz) in enumerate(bl.ROOMS):
        bl.room_finish(r, cx, cz, mat)
    bl.build_furniture(mat)
    bl.bevel_all(bl.SQUARE)
    bl.uv_all()
```

The first half of the engine's `build`, line for line, called through `bl`. It leaves out `check_coplanar`, which has nothing to prove here, and it stops before `join_level`: a render needs no second UV set, so the boxes can stay separate.

```python
    bl.add_lamps()
    bl.setup_cycles()
```

The real lamps and the real Cycles settings. The light in the figures is the light of the bake.

```python
def room_camera() -> None:
    ...
    br.add_camera(EYE, LOOK)
    bpy.context.scene.camera.data.lens = 18.0
```

`br.add_camera` places a camera and aims it with Y as up. The second line gives it an 18 mm lens. A short lens sees a wide view, which is what you want inside a room.

```python
def top_camera() -> None:
    ...
    data = bpy.data.cameras.new("Top")
    data.type, data.ortho_scale = "ORTHO", 27.0
```

Makes a second camera's settings. `"ORTHO"` is an **orthographic** camera: one with no perspective, like a map or a floor plan. Things far away are not drawn smaller. `ortho_scale` is how many meters fit across the picture: 27, a little more than the level's 25.5.

```python
    cam = bpy.data.objects.new("Top", data)
    cam.location = Vector(MIDDLE) + Vector((0.0, 30.0, 0.0))
```

Wraps the settings in an object and puts it 30 m straight above the middle of the level.

```python
    turn = Matrix(((1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, 1.0, 0.0))).transposed()
    cam.rotation_euler = turn.to_euler()
```

Aims the camera. The three groups of numbers say where the camera's own right, up and backward directions point in the world: its right is +X, the top of its picture is -Z, and its back is +Y, so it looks toward -Y, which is down. `.transposed()` stands the three groups up as columns, the form Blender wants. `.to_euler()` turns the table into the three angles that `rotation_euler` holds.

```python
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
```

Links the camera into the scene, as `add_lamps` linked its lamps, and makes it the camera that renders.

```python
def shot(number: int, bounces: int, width: int = 960, height: int = 720) -> None:
    ...
    scene = bpy.context.scene
    scene.cycles.samples, scene.cycles.max_bounces = SAMPLES, bounces
```

Renders one figure. It sets the samples and, the key to Figures 1 and 2, the number of bounces. `width: int = 960` gives the parameter a **default value**: a caller who does not say gets 960.

```python
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.view_settings.view_transform = "AgX"
```

The picture's size in pixels, and `"AgX"`, one of Blender's ways of fitting a wide range of light onto a screen without bright parts turning flat white.

```python
    scene.render.filepath = str(OUT / f"WEEK017-FIG{number:02d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"rendered {scene.render.filepath}")
```

Names the file, renders it and says so. `{number:02d}` prints the number with two digits, so 1 becomes `01`. `write_still=True` saves the picture to the file path.

```python
def main() -> None:
    ...
    OUT.mkdir(parents=True, exist_ok=True)
    build_rooms()
    room_camera()
    shot(1, 0)
    shot(2, 8)
```

Makes sure `img` exists, builds the rooms, stands the camera in room A, and renders twice. Figure 1 has 0 bounces and Figure 2 has 8. Nothing else differs between them.

```python
    bpy.data.objects.remove(bpy.data.objects["Ceiling"])
    top_camera()
    shot(4, 8, 900, 900)
```

Deletes the ceiling slab so the camera can see in from above, switches to the top camera, and renders Figure 4 as a 900-pixel square.

```python
    if QUICK_MAP.exists():
        shutil.copy(QUICK_MAP, OUT / "WEEK017-FIG05.png")
```

If `bake_light.py` has been run, copies its lightmap into `img` as Figure 5. If it has not, there is nothing to copy and the line is skipped.

```python
if __name__ == "__main__":
    main()
```

The guard, as before.

### `Makefile`

There is nothing to compile this week. But a `Makefile` is still useful: it remembers a long command so you do not have to.

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Run the program of this week: a quick bake of the lightmap.
#
# BRIEF:
# make        bakes a small lightmap into out/ with Blender.
# make figs   renders the figures of the week into img/.
# make clean  removes everything that the bake wrote.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Blender, run with no window
BLENDER := /Applications/Blender.app/Contents/MacOS/Blender --background

# The lightmap's size in pixels and the Cycles samples for the bake
SIZE := 1024
SAMPLES := 16

# Bake the lightmap by default
all: bake

# Run the real pipeline at low quality; every file lands in out/
bake:
	$(BLENDER) --python bake_light.py -- $(SIZE) $(SAMPLES)

# Render the figures of the week
figs:
	$(BLENDER) --python light_figs.py

# Remove everything that the bake wrote
clean:
	rm -rf out

# Mark the rules that do not make a file of their own name
.PHONY: all bake figs clean
```

### Breaking Down the `Makefile`

The lines that start with `#` are comments. The banner at the top says what the file is for and lists its three commands.

```make
BLENDER := /Applications/Blender.app/Contents/MacOS/Blender --background
```

A variable holding the start of every command: the full path of the Blender program inside its app, and `--background`, the switch that keeps the window shut. With this switch nothing appears on your screen.

```make
SIZE := 1024
SAMPLES := 16
```

The two quality settings, as variables. You can change them for one run without editing the file: `make SIZE=2048 SAMPLES=32`.

```make
all: bake
```

`all` is the first rule, so it is what a bare `make` runs. It needs `bake`, so `make` and `make bake` do the same thing.

```make
bake:
	$(BLENDER) --python bake_light.py -- $(SIZE) $(SAMPLES)
```

The rule that runs the program. `$(BLENDER)` is replaced by the variable's value. `--python bake_light.py` tells Blender which script to run. The bare `--` ends Blender's own options, and the two numbers after it are the ones `numbers_after_dashes` picks up. The line under a rule must begin with a Tab character, not spaces.

```make
figs:
	$(BLENDER) --python light_figs.py
```

Renders the figures.

```make
clean:
	rm -rf out
```

Deletes the `out` folder and everything in it. `-r` means "and what is inside it", and `-f` means "do not complain if it is not there".

```make
.PHONY: all bake figs clean
```

Normally `make` treats a rule's name as a file to be made, and skips the rule if a file of that name exists. None of these four names is a file. `.PHONY` tells `make` so, and the rules always run.

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Run the program of this week: a quick bake of the lightmap.
#
# BRIEF:
# Blender runs bake_light.py with no window. The script bakes
# a small lightmap and exports the level into the out/ folder.
# Give the word figs to render the figures of the week instead.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of this week, where the Python files live
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

# Blender, the program that runs the Python scripts
BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"

# Render the figures and stop, if asked to
if [ "${1:-}" = "figs" ]; then
    "$BLENDER" --background --python light_figs.py
    exit 0
fi

# Bake the quick lightmap: 1024 pixels a side, 16 samples
"$BLENDER" --background --python bake_light.py -- 1024 16
echo "Baked: out/assets/lightmap.png"
```

### Breaking Down `build.sh`

```bash
#!/bin/bash
```

The shebang: this file is run by the `bash` shell.

```bash
set -euo pipefail
```

Three safety switches. `-e` stops the script at the first command that fails. `-u` stops it if it uses a variable that was never set. `-o pipefail` makes a chain of commands joined by `|` fail if any one of them fails.

```bash
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
```

`$0` is the path of this script. `dirname` strips the file name and leaves the folder. `cd` goes there and `pwd` prints the full path, which is stored in `HERE`. Then the script moves into that folder. So it works wherever you run it from.

```bash
BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
```

The Blender program, in a variable.

```bash
if [ "${1:-}" = "figs" ]; then
    "$BLENDER" --background --python light_figs.py
    exit 0
fi
```

`$1` is the first word you typed after the script's name. `${1:-}` means "that word, or nothing if there was none", which keeps `-u` happy. If the word is `figs`, the script renders the figures and then stops with `exit 0`, the code for success.

```bash
"$BLENDER" --background --python bake_light.py -- 1024 16
echo "Baked: out/assets/lightmap.png"
```

Otherwise it runs the quick bake, with the same numbers as the `Makefile`, and prints one line to say it is done.

---

## Part 12: Build and Run It

From the `WEEK017` folder:

```
make
```

> **Stop and predict:** the game's lightmap is 4096 on a side and this one is 1024. The game's has 6,284,633 lit texels. About how many will this one have? And will the middle value of the light, the 50th percentile, be very different?

`make` prints the command it runs, and then Blender prints the rest. Blank lines are left out here, and the start of each path is cut to `...` because it is different on every Mac:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python bake_light.py -- 1024 16
quick bake: 1024 pixels a side, 16 samples
coplanar check: 194 boxes, 0 visible coplanar pairs
stage join_level      0.07 s
lightmap faces 9433
stage light_uv        0.24 s
stage add_lamps       0.00 s
stage setup_cycles    0.00 s
Info: Baking map saved to internal image, save it externally or pack it
lightmap lit texels 447518 percentiles 10/50/90/99/max [0.0328, 0.2409, 1.1189, 4.5566, 43.7256]
wrote .../CFZME/WEEK017/out/assets/lightmap.png
stage bake_light     10.45 s
INFO Draco is available, use library at ...
INFO MeshOptimizer is available, use library at ...
20:14:25 | INFO: Starting glTF 2.0 export
20:14:25 | INFO: Extracting primitive: Cube.195
20:14:25 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
20:14:27 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
20:14:27 | INFO: Primitives created: 8
20:14:27 | INFO: Finished glTF 2.0 export in 2.1805038452148438 s
wrote .../CFZME/WEEK017/out/assets/level.glb
stage export          2.21 s
whole pipeline       17.46 s
surface 2840.4 square meters on 51.3% of the image
density 13.8 pixels per meter, 7.3 cm per pixel
lightmap 1024 x 1024 pixels, 2659861 bytes
lit pixels 447485 of 1048576 (42.7%)
light read back: median 0.2410, brightest 4.0001
level.glb 25263216 bytes, 1 mesh, 8 primitives
attributes ['NORMAL', 'POSITION', 'TANGENT', 'TEXCOORD_0', 'TEXCOORD_1']
Blender 5.2.3 LTS (hash e13b728c6880 built 2026-10-22 01:31:22)
Blender quit
```

Read it line by line. Every line was printed by code you have read.

| Line | Printed by | What it tells you |
| ---- | ---------- | ----------------- |
| `quick bake: 1024 pixels a side, 16 samples` | `main` in `bake_light.py` | The two numbers after `--` arrived. |
| `coplanar check: 194 boxes, 0 visible coplanar pairs` | `check_coplanar` (Week 15) | The level is 194 boxes and none of them z-fight. |
| `stage join_level 0.07 s` | the `timed` wrapper | Joining 194 boxes and removing 227 hidden faces is quick. |
| `lightmap faces 9433` | `light_uv` | The number of faces to unwrap. |
| `stage light_uv 0.24 s` | the wrapper | Smart UV Project laid out 9,433 faces in a quarter of a second. |
| `stage add_lamps`, `stage setup_cycles` | the wrapper | Both too quick to measure. |
| `Info: Baking map saved to internal image...` | Blender | The bake finished and the light is in Blender's memory. Blender is reminding you to save it. `save_light` does. |
| `lightmap lit texels 447518 percentiles ...` | `save_light` | The health report from Part 9. |
| `wrote .../WEEK017/out/assets/lightmap.png` | `save_light` | The path is inside `WEEK017/out`. The `redirect` trick worked. |
| `stage bake_light 10.45 s` | the wrapper | The bake itself. Nearly all of the lighting time is here. |
| The `INFO` and `WARNING` lines | Blender's glTF exporter | Its own chatter. The two warnings are about how the exporter handles a material's picture nodes. They do not stop the export. |
| `Primitives created: 8` | the exporter | One piece of mesh for each of the eight materials. |
| `wrote .../WEEK017/out/assets/level.glb` | `export` | Also inside `out`. |
| `whole pipeline 17.46 s` | `main` | Everything from an empty scene to two files, including building the level. |
| `surface 2840.4 square meters on 51.3% of the image` | `report_density` | The islands cover about half of the picture. |
| `density 13.8 pixels per meter, 7.3 cm per pixel` | `report_density` | How fine this lightmap is. |
| `lightmap 1024 x 1024 pixels, 2659861 bytes` | `report_png` | The file exists and is the size you asked for. |
| `lit pixels 447485 of 1048576 (42.7%)` | `report_png` | Read back from the file: almost the same count that `save_light` saw. |
| `light read back: median 0.2410, brightest 4.0001` | `report_png` | The round trip works. |
| `attributes [... 'TEXCOORD_0', 'TEXCOORD_1']` | `report_glb` | The file carries both UV sets. |

Now check the prediction. A 1024 picture has one sixteenth of the pixels of a 4096 one, and 6,284,633 divided by 16 is about 393,000. The quick bake has 447,518: the same order, and a little more. Much of the extra is the 8-pixel margin round every island, which is a bigger share of a small picture. The middle value of the light is 0.2409, against 0.255 in the game's lightmap. **The size of the picture and the number of samples change how sharp and how clean the light is. They do not change how much light there is.** That is why a quick bake is a trustworthy preview.

Three lines are worth a second look.

**The round trip.** `save_light` printed a 50th percentile of `0.2409` before saving. `report_png` loaded the file from disk, multiplied by `LIGHT_RANGE` and found a median of `0.2410`. The light went into the file and came back out. (The last digit differs because a few of the very darkest texels round down to zero in the file, so the second count is over slightly fewer pixels: 447,485 against 447,518.) The brightest value read back is `4.0001`, not `43.7256`: the lamp panels were clipped at the range, as Part 9 said they would be.

**The surface.** 51.3% of the picture is covered by islands, but only 42.7% of the pixels are lit. The difference is faces that have an island and receive no light at all: the back of a moulding pressed against a wall, the bottom of a crate on the floor. `hidden_face` only removes the outer skin of the level. Those buried faces are still there, using texels to store black.

**The size of `level.glb`.** 25,263,216 bytes, exactly the size of the game's own `engine/assets/level.glb`. The mesh is the same and the textures are the same. The size of the lightmap does not matter to it, because the lightmap is not inside it.

> **Watch out:** `make` in this folder never changes the game. Look at the two `wrote` lines: both paths are under `WEEK017/out`. If you ever see `engine/assets` there, stop: `redirect` did not run.

### What you made

![The quick lightmap: the same layout as the game's lightmap, but grainy, with speckles in the bright floor squares and blocky edges round the small islands.](img/WEEK017-FIG05.png)

**Figure 5.** The quick lightmap from the run above: 1024 pixels, 16 samples. Compare it with Figure 3 in Part 3, the game's lightmap shrunk to the same size. Look for:

- **The same layout.** Floors bottom left, ceilings above them, walls in the middle. Both pictures came from the same unwrap.
- **Speckles.** The floor squares and the ceiling squares are grainy, with scattered bright dots. That is noise: 16 samples are too few for a clean average. The game's 192 samples and the denoiser leave none.
- **Blocky edges.** The small islands along the top have chunky, stepped borders. That is the 8-pixel margin. Eight pixels is a wide band on a 1024 picture and a thin one on a 4096 picture.

### How long does quality take?

Give `bake_light.py` other numbers and time the `bake_light` stage. These are real runs on the Mac this book was written on (an Apple M2 Max), measured one after another while the machine was busy with other work:

| Size | Samples | Bake stage | Lightmap file | Cm per texel |
| ---- | ------- | ---------- | ------------- | ------------ |
| 512 | 16 | 3.91 s | 739,499 bytes | 14.5 |
| 1024 | 16 | 6.21 s | 2,659,856 bytes | 7.3 |
| 2048 | 16 | 13.36 s | 9,727,087 bytes | 3.6 |
| 1024 | 64 | 10.29 s | 2,689,086 bytes | 7.3 |

On the same Mac with nothing else running, the 1024 and 16 bake took 2.62 s and the whole pipeline 4.31 s. Your times will be different. The pattern will not be: doubling the size makes four times the texels, and more samples cost more time for every one of them.

The game's bake is 4096 and 192. That is 16 times the texels of the 1024 row and 12 times its samples. Now you can see where "minutes" comes from, and why you do not want to wait for it each time you move a crate.

> **Try it:** `make SIZE=512 SAMPLES=4`. Then open `out/assets/lightmap.png` in Preview. How bad can a bake look and still show you where the light falls?

To render the figures yourself:

```
make figs
```

It writes Figures 1, 2, 4 and 5 into `img/`. It takes longer than the bake, because it renders three full pictures.

---

## Part 13: The Same Bake by Hand in the Blender Window

A script gives the same result every time. But you should know which buttons the script is pressing. Here is the whole bake, click by click, for Blender 5. Start from a file that holds your finished level from Week 16, and save it under a new name first.

> **Watch out:** Blender's window treats **Z** as up and this project treats **Y** as up. Type the numbers exactly as they are given here. In Blender's view the level will look as if it is standing on one of its walls. That is correct.

### Step 1: join the level

1. Move the mouse over the 3D view. Press **A** to select everything.
2. Press **Ctrl+J**. The boxes become one object. (`bpy.ops.object.join()`)
3. Press **Ctrl+A** and choose **All Transforms**. (`transform_apply`) Do not skip this.
4. Press **F2**, type `Level`, and press **Return**.

### Step 2: remove the faces nobody can see

1. Press **Tab** to enter Edit Mode. Press **3** for face select.
2. Orbit the view to the outside of the level. Click the outer face of an outer wall, then **Shift+click** the other outer faces: the four outer wall faces, the top of the ceiling slab, the underside of the floor slab, and the edges of both slabs.
3. Press **X** and choose **Faces**.
4. Press **Tab** to leave Edit Mode.

By hand you will only catch the big ones. That is fine. The script's `hidden_face` also finds the small ones, such as the bottoms of the walls.

### Step 3: the second UV set

1. In the **Properties** editor on the right, click the green triangle icon (**Data**).
2. Open **UV Maps**. You see one entry, `UVMap`, with a small camera icon lit beside it. That icon is `active_render`. Leave it on `UVMap`.
3. Click **+**. Double-click the new entry and name it `Light`. Click it once so it is highlighted. That highlight is `active`.
4. In the 3D view press **Tab**, then **A** to select every face.
5. Press **U** and choose **Smart UV Project**. Set **Angle Limit** to `66°` and **Island Margin** to `0.002`. Click **Unwrap**.
6. Press **Tab**.

To see the islands, change any editor to the **UV Editor** while in Edit Mode.

### Step 4: the lamps

For room A:

1. Press **Shift+A** and choose **Light > Area**.
2. Press **N** for the side panel, **Item** tab. Set **Location** to X `0`, Y `3.8125`, Z `0`. Set **Rotation** X to `-90°`.
3. In the Properties editor click the green light-bulb icon (**Data**). Set **Power** to `700 W`. Set **Shape** to **Square** and **Size** to `1 m`. Click **Color** and set R `1.0`, G `0.93`, B `0.82`.
4. Press **Shift+D** then **Esc** to make a copy in the same place. Set its **Rotation** X to `90°` and its **Power** to `70 W`. This is the `Up` lamp.

Do the same for the other three rooms, with these locations:

| Room | Location X | Location Y | Location Z |
| ---- | ---------- | ---------- | ---------- |
| A | 0 | 3.8125 | 0 |
| B | 0 | 3.8125 | -12.5 |
| C | 12.5 | 3.8125 | -12.5 |
| D | 12.5 | 3.8125 | 0 |

### Step 5: Cycles

1. Choose **Edit > Preferences > System**. Under **Cycles Render Devices** click **Metal** and tick every device. Close the window.
2. In the Properties editor click the **Render** tab (the icon like the back of a camera).
3. Set **Render Engine** to **Cycles** and **Device** to **GPU Compute**.
4. Open **Sampling > Render**. Set **Max Samples** to `192` and tick **Denoise**.
5. Open **Light Paths > Max Bounces** and set **Total** to `8`.
6. Click the **World** tab (the red globe icon). Set **Strength** to `0`.

### Step 6: the picture to bake into

1. Change the editor at the bottom to the **Shader Editor**. Click the level.
2. Press **Shift+A** and choose **Texture > Image Texture**. Click to drop the node in an empty space. Do **not** connect it to anything.
3. On the node click **New**. Name it `Lightmap`, set **Width** and **Height** to `4096`, tick **32-bit Float**, and click **New Image**.
4. Click the node once so it has a white outline. That outline means it is the active node.
5. In the **Material** tab (the red ball icon) click the next material in the list. Add an Image Texture node again, but this time click the picture icon on the node and pick the existing `Lightmap`. Click the node to make it active.
6. Repeat step 5 until all eight materials have an active node showing `Lightmap`.

> **Watch out:** this is the step people get wrong. One material without the node, or with the wrong node active, and the bake fails or paints over a texture. Check all eight.

### Step 7: the Bake panel

1. Click the level in the 3D view.
2. In the **Render** tab scroll down and open **Bake**.
3. Set **Bake Type** to **Diffuse**.
4. Under **Influence**, in the row **Contributions**, tick **Direct** and **Indirect** and **untick Color**.
5. Open **Margin** and set **Size** to `8 px`.
6. Click **Bake**. A bar at the bottom of the window shows the progress. This is the wait.

### Step 8: scale and save

There is no button for dividing a picture by 4. Use one small piece of script. Change an editor to the **Python Console** and type these lines, pressing Return after each:

```python
import numpy as np
img = bpy.data.images["Lightmap"]
px = np.empty(4096 * 4096 * 4, dtype=np.float32)
img.pixels.foreach_get(px)
px.reshape(-1, 4)[:, :3] /= 4.0
img.pixels.foreach_set(px)
```

They are the heart of `save_light`. Then change an editor to the **Image Editor**, pick `Lightmap` from the list at the top, and choose **Image > Save As**. Set the **File Format** to **PNG** and save it as `lightmap_mine.png`.

### Step 9: export

1. Choose **File > Export > glTF 2.0 (.glb/.gltf)**.
2. Set **Format** to **glTF Binary (.glb)**.
3. Open **Transform** and **untick +Y Up**.
4. Open **Data > Mesh** and tick **UVs**, **Normals** and **Tangents**.
5. Name the file `level_mine.glb` and click **Export glTF 2.0**.

| By hand | In the script |
| ------- | ------------- |
| A, Ctrl+J, Ctrl+A All Transforms | `join_level` (first half) |
| Select outer faces, X, Faces | `hidden_face` and `bmesh.ops.delete` |
| UV Maps +, U, Smart UV Project | `light_uv` |
| Shift+A, Light, Area, eight times | `add_lamps` |
| Render tab, Cycles, GPU Compute, samples, bounces | `setup_cycles` |
| An active Image Texture node in every material | the `for mat` loop in `bake_light` |
| Bake panel: Diffuse, Direct, Indirect, no Color, Bake | `bpy.ops.object.bake(...)` |
| Six lines in the Python Console, Image, Save As | `save_light` |
| File, Export, glTF 2.0 | `export` |

> **Look deeper:** count the clicks in Steps 4 and 6. Eight lamps and eight materials, each set up by hand, each a chance to mistype a number. The script does both with a loop of a few lines. This is the best argument in the whole book for scripting your tools.

---

## Part 14: Watch It Run

This week's program opens no window, so there is no game to watch yet. The three pictures below were taken in the **finished** game at the end of the book. They also show things you have not built: the red drones, the gold gear, the doors, the gun and the text at the top left. Look past those. Look at the **light on the room**. All of it comes from `lightmap.png`, the picture this week's code bakes.

![The start of the finished game: a room with a checkered floor, a bright square lamp panel in a dark ceiling, pale walls, crates in the far corners and a steel door ahead.](img/WEEK017-FIG06.png)

**Figure 6.** The finished game, at the start, looking across room A. Look for:

- **The lamp panel.** The white square in the ceiling is the brightest thing in the room. It is not a light in the game. It is a box whose lightmap texels were clipped at the top of the range, thanks to the little `Up` lamp.
- **The ceiling.** It is dark and brown, far dimmer than the walls. No direct light reaches it. Everything you see up there bounced off something first. Compare it with the black ceiling of Figure 1.
- **The floor.** The pale tiles are brighter in the middle of the room and dimmer toward the walls and the far corners. That is the pool of light under the lamp, from the bright squares of the lightmap.
- **The white glare on the floor** in front of you and to the right is **not** baked. A shiny highlight moves when you move, so it cannot be in a lightmap. The shader adds it each frame. That is Week 18.

![Closer to the far wall of the room: a steel door in a black frame, a stone pedestal with a gold gear above it, and a crate stack with a drone in each corner.](img/WEEK017-FIG07.png)

**Figure 7.** The finished game, closer to the far wall. Look for:

- **The floor beside the crates.** The pale tiles next to each crate stack, and along the foot of the wall, are dimmer than the tiles out in the room. There is no hard line where the dimmer floor begins. That soft falling-off is a baked soft shadow from a lamp one meter wide.
- **The corners.** The square pilaster in each corner, and the wall beside it, are the darkest parts of the wall. Corners get the least light, as Figure 4 showed from above.
- **The pedestal.** It never moves, so it is part of the level mesh and its light is baked like the walls' light.

![Two drones hovering over the checkered floor in the middle of the room, with the door and crates behind them.](img/WEEK017-FIG08.png)

**Figure 8.** The finished game, with two drones in the room. This picture is here to show the limit. Look for:

- **The floor under the drones.** There is no shadow there. The tiles under each drone are as bright as the tiles beside it. A drone is a moving prop. It was not in Blender when the light was baked, so the lightmap knows nothing about it.
- **The door and the gear** cast no shadow on the floor or the wall either, for the same reason.
- **The crates,** which never move, do sit in their own dimmer patch of floor.

That is the bargain from Part 3, in one picture: the things that hold still have rich, soft, bounced light, and the things that move do not shade the room at all.

---

## Your Turn

**1. Easy: read the health report.** Run `make` and find the line that starts `lightmap lit texels`. Write down the five percentile numbers. Which one tells you whether the level is too dark? Which one tells you how much will be clipped?

**2. Easy: a rougher bake.** Run `make SIZE=512 SAMPLES=4`. Predict first: which lines of the output will change a lot, and which will hardly change? Open `out/assets/lightmap.png` in Preview and compare it with Figure 5.

**3. Medium: direct light only.** In `light_figs.py`, the calls `shot(1, 0)` and `shot(2, 8)` render with 0 and 8 bounces. Change the second to `shot(2, 1)` and run `make figs`. What can exactly one bounce light that zero bounces cannot? What is still darker than in the 8-bounce picture? Put the 8 back when you are done.

**4. Medium: a cooler lamp.** Copy `bake_light.py` to `bake_cool.py`. In its `main`, just before `bl.build()`, add one line that makes the lamps half as strong by changing `bl.LAMP_WATTS`. Run it. What happens to the 50th percentile, and why by that amount?

**5. Medium: how much is clipped?** Add a function `report_clipped` to your copy that loads the lightmap as `report_png` does and prints what percentage of the lit pixels have a brightest colour of 3.99 or more after multiplying by `LIGHT_RANGE`. Call it at the end of `main`.

**6. Hard: break it on purpose.** In your copy, write your own `join_level_broken` that is the engine's `join_level` without the `transform_apply` line, and put it in place with `bl.join_level = join_level_broken` before the `timed` loop. Predict the `lightmap faces` line and the percentiles before you run it. Were you right?

**7. Game: a darker corner.** A crate stack is 1 m wide. Using the table in Part 3, how many texels wide is the top of a crate in a 512 lightmap, and how many in the game's 4096 lightmap? What does that tell you about the smallest shadow a 512 lightmap could show?

---

## Review

1. What does it mean to bake light, and what does the game gain from it?
2. What is the difference between direct light and indirect light? Give one surface in the level that is lit only by indirect light.
3. Why does a lamp with a size make a shadow with a soft edge?
4. Why can the lightmap not use the Week 16 UV set?
5. What do `active_render` and `active` mean for a UV layer, and which layer has each when `light_uv` has finished?
6. What does `transform_apply` do, and what went wrong when hidden faces were removed without it?
7. `hidden_face` keeps the floor's top face and deletes a wall's bottom face. Both are at y = 0. How does it tell them apart?
8. Why does each room have a second, weaker lamp that shines up?
9. How does the bake know which picture to write into?
10. Why is the baked light divided by `LIGHT_RANGE` before it is saved, and what does the shader do about it?

The answers are at the end of the book.

---

## Key Takeaways

1. Light on things that never move never changes. Work it out once with a slow, correct method and store the answer in a picture.
2. Direct light comes straight from the lamp. Indirect light has bounced at least once, growing weaker and picking up colour. Without it, anything the lamp cannot see is black.
3. A lamp with a size gives shadows with soft edges. Soft shadows are what make objects look as if they stand on the floor.
4. A lightmap is a texture that holds light, not colour. The game multiplies the surface colour by it.
5. A lightmap needs its own UV set, between 0 and 1, in which no two faces overlap. The tiling UVs stay for the textures. One mesh carries both.
6. Join the level into one mesh so that one unwrap can lay every face on one picture, and delete the faces nobody can see.
7. Apply an object's transforms before you compare its corners with numbers in the world. Local space and world space are not the same until you do.
8. The bake writes into the picture of the active Image Texture node of every material. All of them must point at the same picture.
9. Bake diffuse light with direct and indirect, and leave colour out.
10. A PNG cannot hold values above 1. Divide by a range before saving, and multiply by the same range in the shader. The two numbers must match.
11. Low samples and a small picture make a noisy, blurry bake with the right amount of light. Use them to preview in seconds.
12. Baked light cannot move. Doors, drones and other props cast no baked shadows.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Active object** | The one selected object that Blender's tools act on or join into. |
| **Alpha** | The fourth number of a pixel: how solid it is. |
| **Apply a transform** | Move an object's origin to the world's zero point and rewrite its corners so nothing moves. |
| **Area light** | A lamp with a size; it gives soft shadows. |
| **Atlas** | One picture holding many islands packed together. |
| **Bake** | Work something out once, ahead of time, and save the answer in a picture. |
| **BMesh** | Blender's tool kit for editing a mesh from a script. |
| **Bounce** | One trip of light from a surface on to another. |
| **Clipping** | Cutting every value above a limit down to that limit. |
| **Cycles** | Blender's path tracer. |
| **Default value** | The value a parameter takes when the caller gives none. |
| **Denoising** | A clean-up step that smooths away the speckles of a path-traced picture. |
| **Diffuse** | The soft, even light a matt surface scatters in all directions. |
| **Direct light** | Light that travels from a lamp straight to a surface. |
| **Edit Mode** | The Blender mode for working on the faces inside one object. |
| **Epsilon** | A number small enough not to matter, used when comparing decimals. |
| **F-string** | A Python string with `f` before the quotes; parts in curly braces are replaced by values. |
| **Float buffer** | A picture that stores each colour as a decimal number with no top limit. |
| **GPU** | The graphics chip, which does thousands of small sums at once. |
| **Indirect light** | Light that has bounced off at least one surface; also called bounced light. |
| **Island** | One flat piece of an unwrapped mesh. |
| **JSON** | A plain-text way of writing lists and tables that many programs share. |
| **Lightmap** | A texture in which each texel holds how much light lands on one patch of the level. |
| **List comprehension** | A short way to build a Python list by walking another and keeping what passes a test. |
| **Local space** | Positions measured from an object's own origin. |
| **Margin** | The gap between islands, and the band of edge colour the bake spreads into it. |
| **Median** | The middle value: the 50th percentile. |
| **Metal** | Apple's way for a program to use the GPU on a Mac. |
| **Noise** | The speckles in a path-traced picture made with too few samples. |
| **Normal** | An arrow one unit long that points straight out of the front of a face. |
| **NumPy** | A Python library for doing arithmetic on millions of numbers at once. |
| **Object Mode** | The Blender mode for moving whole objects. |
| **Origin** | The point that says where a Blender object is. |
| **Orthographic** | A camera with no perspective, like a map. |
| **Path tracer** | A program that works out light by following rays as they bounce. |
| **Percentile** | Where a value stands among all the others; the 90th is the value that 90 in 100 are below. |
| **Primitive** | One piece of a mesh in a glTF file, with one material. |
| **Prop** | A separate model the game moves, such as a door or a drone. |
| **Radian** | An angle unit; a half turn is about 3.14159 radians. |
| **Raw string** | A Python string with `r` before the quotes, in which a backslash is just a backslash. |
| **Ray** | A straight line of light. |
| **Real-time** | Worked out again for every picture the game draws. |
| **Render engine** | The part of Blender that turns a scene into a picture. |
| **Sample** | One ray followed to its end; many are averaged for each texel. |
| **Scene** | The world Blender is working on, with its objects and render settings. |
| **Set** | A Python group of values with no order and no repeats, written in curly braces. |
| **Shader** | A small program that runs on the graphics card for every pixel. |
| **Shadow** | A place light cannot reach because something is in the way. |
| **Shebang** | The first line of a script, starting `#!`, that names the program to run it. |
| **Shoelace formula** | A way to get the area of a flat shape from its corners. |
| **Smart UV Project** | A Blender tool that unwraps a mesh automatically by the direction its faces point. |
| **Soft shadow** | A shadow whose edge fades gradually, made by a lamp with a size. |
| **sRGB** | The standard curve that picture files use, which spends more steps on dark values. |
| **Tangent** | An arrow that lies along a surface, used with normal maps. |
| **Texel** | One pixel of a texture. |
| **Tiling** | Repeating one small picture across a large surface. |
| **Unwrap** | Cut a mesh's surface into flat pieces and lay them out on a picture. |
| **UV layer** | Blender's name for one UV set of a mesh. |
| **View** | In NumPy, a second way of looking at the same memory, not a copy. |
| **World** | Blender's sky: light that comes from everywhere. |
| **World space** | Positions measured from the one fixed zero point of the scene. |

---

Next: [Week 17a — Every Line and Every Step in LLDB](WEEK017a.md).
