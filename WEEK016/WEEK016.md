# Week 16: Surfaces: Materials, Textures, UV Maps and Bevels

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

- Say what a **material** is, and what each of the four **PBR** maps (base colour, roughness, metalness, normal) does to light
- Find a free **CC0** texture set, put it in `engine/textures/`, and credit it
- Read every line of the code that turns a folder of pictures into a Blender material: `tex_path`, `image_node`, `wire_metal`, `wire_normal`, `make_material`
- Explain why a tint has to be multiplied into the pixels with `tint_material`, and not left as a node
- Explain **UV mapping** from zero: what U and V are, what **texel density** is, and why a texture stretches
- Read `uv_box` line by line, and say why the floor's checker is centered on every room
- Round the edges of the trim and props with `bevel_all`, and say why the floor, walls and ceiling are left square
- Load the textured level in your C `viewer`, and say honestly what is still missing

This week belongs to **Chapter 16: Materials and textures** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 15

Last week you finished the **shape** of the level.

- A **moulding** is a long thin box that runs along a wall: the baseboard, the wainscot, the chair rail and the crown. The table `MOULDINGS` holds each one's height and how far it stands **proud** of the wall. `moulding` runs it along one side of a room and stops it at the corner pilasters and at the door casings.
- `room_finish` adds the four mouldings to all four sides of a room, then the four corner **pilasters**, two ceiling **beams**, and a lamp panel with its rim.
- `build_furniture` puts a stack of two crates toward every corner of every room, and the three pedestals.
- `check_coplanar` is the proof. It compares every pair of boxes. If two boxes show the same plane to the viewer, they would **z-fight** (flicker), and it stops the build. On the whole level it prints one line:

```
coplanar check: 194 boxes, 0 visible coplanar pairs
```

So you have 194 boxes that fit together exactly. And every one of them is the same flat grey.

![The corner of room A in plain grey: two stacked boxes in front of two blank walls.](img/WEEK016-FIG06.png)

**Figure 6.** The corner of room A as Week 15 left it. You can see the two stacked crates and the corner pilaster behind them. Look hard and you can find the chair rail as a faint line on each wall. Everything is one pale grey, so the shapes almost vanish into each other. (The figures of this week are numbered in the order the scripts make them, so this one is Figure 6. Figures 1 to 5 come in Part 2.)

Shape is half of what you see. The other half is **surface**. This week every box gets one.

---

## Part 1: What Is a Material?

### Shape and surface

Hold a wooden block and a steel block of the same size. Close your eyes and they are the same shape. Open them and you would never mix them up. What your eyes use is the way each surface treats **light**.

A **mesh** is the shape of an object: its corners, edges and faces. A **material** is a description of the surface of a mesh: what colour it is, how shiny, whether it is metal, how bumpy. One mesh has one shape. Its material decides whether that shape looks like wood, stone, or steel.

```
        MESH (shape)                MATERIAL (surface)             WHAT YOU SEE

     +-------------+           +---------------------+          +-------------+
     |             |           | colour:    brown    |          |=============|
     |   a box     |     +     | shine:     dull     |    =     |==a wooden===|
     |             |           | metal:     no       |          |===crate=====|
     +-------------+           | bumps:     planks   |          +-------------+
                               +---------------------+
```

### What is a texture?

A **texture** is a picture that is wrapped onto a mesh. A material could give a whole box one single colour. But a real plank is not one colour. It has grain, knots and gaps. So in place of one colour, the material looks the colour up in a picture, a different value for every point on the surface.

One point of a texture is called a **texel**. It is the same idea as a pixel. The word pixel is kept for a point on your screen, and the word texel for a point in a texture.

### What does a material do with light?

When light lands on a surface, only two things can happen to it.

```
          light in                    light in
              \                           \       /  mirror bounce
               \     scattered             \     /   (a highlight)
                \   / | \                   \   /
     ------------\-/--|--\------    ---------\ /----------------
        ROUGH or DULL surface           SMOOTH or SHINY surface
        light scatters all ways         light bounces one way
```

1. It goes a little way **into** the surface, picks up the surface's colour, and scatters back out in all directions. This is why a brick looks red from every side.
2. It bounces **off** the top of the surface like a ball off a wall. This is the bright **highlight** you see on a wet road or a polished floor.

Every material in this book is a recipe for those two things. Four numbers, or four pictures, control the recipe. They are the subject of Part 2.

---

## Part 2: PBR in Plain Words

### What is PBR?

**PBR** stands for **physically based rendering**. To **render** is to work out a picture of a 3D scene. "Physically based" means the material is described by things you could measure on a real surface, not by tricks that only look right in one kind of light. The good news is that a PBR material needs just four things. Each one can be a single value for the whole surface, or a picture with a different value at every texel. Such a picture is called a **map**.

| Map | The question it answers | Kind of picture |
| --- | ----------------------- | --------------- |
| **Base colour** | What colour is the surface here? | A colour picture |
| **Roughness** | How rough is the surface here? | A grey picture: black is 0, white is 1 |
| **Metalness** | Is the surface metal here? | A grey picture: black is no, white is yes |
| **Normal** | Which way does the surface lean here? | A mostly blue picture |

The five pictures below are real files from `engine/textures/`, made smaller for the page.

### Map 1: base colour

![A checkerboard of beige and black marble squares, six squares a side.](img/WEEK016-FIG01.png)

**Figure 1.** `Tiles074_1K-JPG_Color.png`, the base colour map of the floor. It is a checker of beige and black marble, six squares along each side.

The **base colour** map is the colour of the surface with no light and no shadow in it. It is the picture you would expect. Notice that it is evenly lit. There is no highlight and no shadow painted in. Light is the job of the renderer, not of the picture.

### Map 2: roughness

![A very dark grey picture of the same squares; each square is a slightly different dark grey.](img/WEEK016-FIG02.png)

**Figure 2.** `Tiles074_1K-JPG_Roughness.png`, the roughness map of the same floor. It is almost black everywhere, and each square is a slightly different dark grey. Thin lighter lines mark the joints between the tiles.

**Roughness** says how much the surface scatters the light that bounces off it. It runs from 0 to 1.

| Roughness | Looks like | Highlight |
| --------- | ---------- | --------- |
| 0.0 (black) | A mirror, still water | Small and sharp |
| 0.5 (mid grey) | A painted wall | Wide and soft |
| 1.0 (white) | Chalk, dry plaster | Spread so wide you do not see one |

Figure 2 is nearly black. So the marble is nearly a mirror: polished stone. The joints are lighter, so they are rougher and will stay dull. A single number could not say that. A map can.

### Map 3: metalness

![A flat blue-grey picture divided into a grid of small square plates with a dark dot at each corner.](img/WEEK016-FIG04.png)

**Figure 4.** `MetalPlates004_1K-JPG_Color.png`, the base colour of the level's trim. It is a blue-grey sheet of square plates, eight along each side, with a dark rivet dot where four plates meet.

![An almost pure white picture with a grid of tiny dark dots.](img/WEEK016-FIG05.png)

**Figure 5.** `MetalPlates004_1K-JPG_Metalness.png`, the metalness map of the same set. It is white all over, except for a tiny dark dot at each rivet.

**Metalness** answers a yes-or-no question for each texel: is this metal? White (1) is metal. Black (0) is not. Metal and non-metal treat light very differently:

| | Non-metal (0) | Metal (1) |
| --- | --- | --- |
| Light that goes in | Scatters back out in the base colour | Is swallowed. None comes back. |
| Light that bounces off | Stays the colour of the light | Takes on the base colour |
| So it looks like | Coloured, with a white shine | A coloured mirror: all shine, no body colour |

Figure 5 is white, so every plate is metal. The dark dots say that the rivet holes are not, because they are filled with dirt.

> **Watch out:** a metal only shows what it reflects. Put polished steel in a room with nothing bright to reflect and it looks flat and dead. Keep this in mind for Part 12.

### Map 4: normal

![A flat lilac-blue picture with very faint outlines of the tile squares.](img/WEEK016-FIG03.png)

**Figure 3.** `Tiles074_1K-JPG_NormalGL.png`, the normal map of the floor. It is one even lilac-blue, with the edges of the tiles showing as very faint lines.

A **normal** is an arrow that sticks straight out of a surface. It says which way the surface faces. A renderer uses the normal to work out how much light a point catches: a face turned toward the lamp is bright, a face turned away is dark.

A flat floor has the same normal everywhere: straight up. A **normal map** stores a slightly different normal for every texel, so that a perfectly flat face can be **lit as if** it had dents, grooves and bumps. No extra corners are added to the mesh. Only the lighting changes.

```
   the real mesh: flat             what the normal map tells the light

   ^   ^   ^   ^   ^   ^           ^   ^  \   /  ^   ^
   |   |   |   |   |   |           |   |   \ /   |   |
  -------------------------       -----------v-----------
       every arrow straight up        a "groove" that is not there
```

Why is it blue? The three colour channels of the picture hold the three parts of the arrow:

| Channel | Holds | A flat surface has |
| ------- | ----- | ------------------ |
| Red | Lean to the left or right | 0.5 (no lean) |
| Green | Lean up or down the picture | 0.5 (no lean) |
| Blue | Straight out of the surface | 1.0 (all of it) |

Red 0.5, green 0.5, blue 1.0 is exactly the lilac-blue of Figure 3. Where a tile edge dips, the colour shifts a little toward red or green. The marble is flat, so the map is nearly one colour.

> **Look deeper:** the file is called `NormalGL`, and each set you download also has a `NormalDX`. They differ only in which way "up" is in the green channel. **GL** is the OpenGL way, which Blender, the glTF file format and this game all use. Pick the wrong one and every bump looks like a dent.

### All four together

Here is the same corner three times.

![The corner with coloured surfaces: checker floor, grey concrete wainscot, pale blue-grey trim, wooden crates. Nothing shines.](img/WEEK016-FIG07.png)

**Figure 7.** Base colour only. Roughness is a flat 0.5 everywhere, nothing is metal, and there is no normal map. Now you can tell marble from concrete from wood. But look at the trim: the baseboard and the chair rail are a flat pale blue-grey, like plastic. And the floor has no shine at all.

![The same corner with a mirror-like floor that reflects the walls, and near-black glossy trim.](img/WEEK016-FIG08.png)

**Figure 8.** All four maps. Three things changed. The floor became polished: the black squares now shine, with pale reflections of the room in them. The trim turned from pale blue-grey to dark, glossy metal, because a metal shows only what it reflects, and this room is mostly dark above. And the crates and the plaster picked up fine shading from their normal maps: the gaps between the planks now look cut in.

Nothing about the shapes changed between Figure 6 and Figure 8. They are the same 194 boxes.

---

## Part 3: Where the Textures Come From

### ambientCG and CC0

You do not have to photograph a marble floor. The pictures come from **ambientCG** (https://ambientcg.com), a website that gives away PBR texture sets. A **texture set** is a group of maps that were made together for one surface: its colour, its roughness, its normal map and, for metals, its metalness.

Every ambientCG set is released under **CC0**. CC0 is short for "Creative Commons Zero". It is a public-domain dedication: the maker has given up their rights to the work. You may use it for anything, change it, and ship it in a game you sell, and you do not have to ask or to give credit.

| License idea | May you use it in a game you sell? | Must you credit the maker? |
| ------------ | ---------------------------------- | -------------------------- |
| "All rights reserved" (the default for anything you find online) | No | You may not use it at all |
| CC BY | Yes | Yes |
| **CC0** | **Yes** | **No, but it is polite** |

> **Watch out:** "I found it on the internet" is not a license. Before you put any picture, sound or model into a project, find the words that say what you may do with it. If you cannot find them, do not use it.

### The credits file

Credit is not required for CC0, but the game gives it anyway, in `engine/assets/CREDITS.md`:

```
## Textures
PBR material textures (colour, roughness, metalness, normal) are from
**ambientCG** (https://ambientcg.com), released under **CC0 1.0 (public
domain)** — no attribution required. Sets used: Tiles074, Plaster001,
Concrete044C, MetalPlates001, MetalPlates004, PaintedMetal004, Metal007,
Metal032, Wood062, Planks020.
```

A credits file does two jobs. It thanks the people whose work you used. And it is your own record: a year from now, when someone asks "are we allowed to ship this floor?", the answer is written down.

### How a set is laid out on disk

Each set has its own folder in `engine/textures/`, named after the set. The level uses five of them:

```
engine/textures/
├── Tiles074/
│   ├── Tiles074_1K-JPG_Color.png
│   ├── Tiles074_1K-JPG_NormalGL.png
│   └── Tiles074_1K-JPG_Roughness.png
├── Plaster001/          (Color, NormalGL, Roughness)
├── Concrete044C/        (Color, NormalGL, Roughness)
├── MetalPlates004/      (Color, Metalness, NormalGL, Roughness)
└── Planks020/           (AmbientOcclusion, Color, Metalness, NormalGL, Roughness)
```

Read one file name from left to right:

| Piece | Meaning |
| ----- | ------- |
| `Tiles074` | The set's name on ambientCG |
| `1K-JPG` | The version that was downloaded: 1K means 1024 texels a side |
| `Color` | Which map this is: `Color`, `Roughness`, `Metalness` or `NormalGL` |
| `.png` | The file type the copies in this repo are stored as |

Notice that only `MetalPlates004` and `Planks020` ship a `Metalness` map. Stone, plaster and concrete are never metal, so ambientCG leaves that map out. The code has to cope with that, and in Part 4 you will see how.

### Download a set yourself

1. Open https://ambientcg.com in a browser and type the set's name, such as `Bricks066`, in the search box.
2. On the set's page, choose the **1K-JPG** download. You get a zip file.
3. Unzip it. Make a folder `engine/textures/Bricks066/` and move the pictures into it.
4. The pictures in the zip end in `.jpg`. The code of this book looks for `.png`. Convert each one. On a Mac, the tool `sips` does it from the Terminal:

```
sips -s format png Bricks066_1K-JPG_Color.jpg --out Bricks066_1K-JPG_Color.png
```

5. Add the set's name to `engine/assets/CREDITS.md`.

> **Try it:** the zip also holds maps this book does not use, such as `Displacement` and `NormalDX`. You can leave them out of the folder. `tex_path` only ever asks for the four maps in the table above.

---

## Part 4: A Material in Code

All the code in Parts 4 to 7 is in `engine/build_level.py`. You read the first third of that file in Weeks 13 to 15. This week you read the middle.

### What is a node?

In Blender a material is not a list of settings. It is a small **graph**: boxes joined by wires. Each box is called a **node**. A node takes values in through **sockets** on its left side, does one job, and gives values out through sockets on its right side. A wire from one node's output to another node's input is called a **link**.

```
  +-----------------+                         +---------------------+
  | Image Texture   |                         |  Principled BSDF    |
  |  Color.png   Color o--------------------->o Base Color          |
  +-----------------+                         |                     |     +----------+
  +-----------------+                         |                BSDF o---->o Material |
  | Image Texture   |                         |                     |     |  Output  |
  |  Roughness   Color o--------------------->o Roughness           |     +----------+
  +-----------------+                         |                     |
  +-----------------+                         |                     |
  | Image Texture   |                         |                     |
  |  Metalness   Color o--------------------->o Metallic            |
  +-----------------+     +------------+      |                     |
  +-----------------+     | Normal Map |      |                     |
  | Image Texture   |     |            |      |                     |
  |  NormalGL    Color o->o Color   Normal o->o Normal              |
  +-----------------+     +------------+      +---------------------+
```

The big node on the right is the **Principled BSDF**. It is Blender's one PBR material node. "BSDF" is the mathematical name for "the rule that says how a surface scatters light". "Principled" means it follows the PBR principles of Part 2. It has an input socket for each of the four maps: **Base Color**, **Roughness**, **Metallic** and **Normal**.

That diagram is the whole plan. Four pictures, five wires, and one small helper node. The five functions below build exactly that.

### The constants

```python
#: Where the ambientCG texture sets live, one folder per set.
TEX_DIR: Path = Path(__file__).resolve().parent / "textures"
#: How many meters of surface one texture tile covers, unless overridden.
TILE: float = 2.0
```

```python
TEX_DIR: Path = Path(__file__).resolve().parent / "textures"
```

`__file__` is the path of the script that is running. `Path(__file__)` wraps it as a `Path` object, which knows how to work with folders. `.resolve()` turns it into a full path from the top of the disk. `.parent` is the folder that holds the script: `engine`. The `/` between a `Path` and a string joins them, so the result is `.../engine/textures`. Because the path is built from where the script **is**, it works whichever folder you run Blender from.

```python
TILE: float = 2.0
```

How many meters of surface one copy of a texture covers. One whole picture is spread over 2 m, then it repeats. You will use this in Part 6. The `#:` lines above each constant are comments that a documentation tool can pick up.

### `tex_path`

```python
def tex_path(set_name: str, map_name: str) -> Path:
    """Return the path to one map image of an ambientCG set.

    Args:
        set_name: The set's folder name, such as ``Metal032``.
        map_name: The map, such as ``Color`` or ``NormalGL``.

    Returns:
        The full path to that map's 1K JPEG.
    """
    return TEX_DIR / set_name / f"{set_name}_1K-JPG_{map_name}.png"
```

### Breaking Down `tex_path`

```python
def tex_path(set_name: str, map_name: str) -> Path:
```

A function with two parameters, both strings, that hands back a `Path`. `set_name` is the folder, such as `"Tiles074"`. `map_name` is the map, such as `"Color"`.

```python
    """Return the path to one map image of an ambientCG set.
    ...
    """
```

The docstring. It says what goes in and what comes out. It calls the file a "1K JPEG" because that is the name of the ambientCG download; the copy on disk is a PNG.

```python
    return TEX_DIR / set_name / f"{set_name}_1K-JPG_{map_name}.png"
```

The one working line. An **f-string** is a string with an `f` in front of the opening quote. Inside it, anything in curly braces is replaced by that variable's value. So with `set_name = "Tiles074"` and `map_name = "Color"` the f-string becomes `Tiles074_1K-JPG_Color.png`. The two `/` join the textures folder, the set's folder and the file name into one path:

```
.../engine/textures/Tiles074/Tiles074_1K-JPG_Color.png
```

Without this function every other function would have to spell out that long name itself. With it, the naming rule lives in one place. If you ever switch to 2K textures, this is the only line to change.

### `image_node`

```python
def image_node(
    nodes: bpy.types.Nodes, path: Path, non_color: bool
) -> bpy.types.ShaderNodeTexImage:
    """Add an image-texture node for one map, in the right colour space.

    Args:
        nodes: The material's node collection to add to.
        path: The image file to load.
        non_color: True for data maps (roughness, metal, normal), which must
            not be read as sRGB colour.

    Returns:
        The new image-texture node.
    """
    node = nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(path), check_existing=True)
    if non_color:
        node.image.colorspace_settings.name = "Non-Color"
    return node
```

### Breaking Down `image_node`

```python
def image_node(
    nodes: bpy.types.Nodes, path: Path, non_color: bool
) -> bpy.types.ShaderNodeTexImage:
```

Three parameters. `nodes` is the collection of nodes of one material. `path` is the picture to load. `non_color` is a `bool`: `True` or `False`. The function hands back the new node.

```python
    node = nodes.new("ShaderNodeTexImage")
```

Adds a new node to the material. `"ShaderNodeTexImage"` is Blender's internal name for the **Image Texture** node: the node that looks a value up in a picture.

```python
    node.image = bpy.data.images.load(str(path), check_existing=True)
```

Loads the picture from disk and gives it to the node. `str(path)` turns the `Path` back into plain text, which is what Blender wants. `check_existing=True` says: if this same file was loaded before, hand back that copy and do not load it again. The wainscot, the ceiling and the stone pilasters all use `Concrete044C`. Without this switch its pictures would be loaded three times.

```python
    if non_color:
        node.image.colorspace_settings.name = "Non-Color"
```

These two lines matter more than they look. A **colour space** is the rule for turning the numbers stored in a picture into amounts of light. A photograph stores its colours in a bent scale called **sRGB**, which gives more of its numbers to the dark shades, where your eye is most sensitive. Blender unbends that scale when it reads a colour picture. That is right for the base colour.

But a roughness map is not a photograph. Its grey values are **data**: a stored 0.5 means "roughness 0.5", exactly. If Blender unbent it like a photo, 0.5 would turn into about 0.21 and every surface would come out shinier than its maker meant. `"Non-Color"` tells Blender to use the numbers as they are.

| Map | `non_color` | Why |
| --- | ----------- | --- |
| Color | `False` | It is a colour for the eye, stored in sRGB |
| Roughness | `True` | It is a measurement from 0 to 1 |
| Metalness | `True` | It is a measurement from 0 to 1 |
| NormalGL | `True` | It is a direction packed into three numbers |

```python
    return node
```

Hands the node back, so the caller can wire it to something.

### `wire_metal`

```python
def wire_metal(
    tree: bpy.types.NodeTree,
    bsdf: bpy.types.ShaderNode,
    set_name: str,
    metallic: float,
) -> None:
    """Drive the Principled BSDF metallic from the set's map or a flat value.

    Args:
        tree: The material's node tree.
        bsdf: The Principled BSDF node to drive.
        set_name: The texture set's folder name.
        metallic: The flat metalness to use when the set has no metal map.

    Returns:
        None.
    """
    path = tex_path(set_name, "Metalness")
    if path.exists():
        node = image_node(tree.nodes, path, True)
        tree.links.new(bsdf.inputs["Metallic"], node.outputs["Color"])
    else:
        bsdf.inputs["Metallic"].default_value = metallic
```

### Breaking Down `wire_metal`

```python
def wire_metal(
    tree: bpy.types.NodeTree,
    bsdf: bpy.types.ShaderNode,
    set_name: str,
    metallic: float,
) -> None:
```

Four parameters. `tree` is the material's **node tree**: all of its nodes and all of its links together. `bsdf` is the Principled BSDF node inside that tree. `set_name` is the texture set. `metallic` is a number to fall back on.

```python
    path = tex_path(set_name, "Metalness")
    if path.exists():
```

Builds the path a metalness map **would** have, then asks the disk whether that file is really there. `path.exists()` gives `True` or `False`. This is how the code copes with the sets that ship no metalness map.

```python
        node = image_node(tree.nodes, path, True)
        tree.links.new(bsdf.inputs["Metallic"], node.outputs["Color"])
```

If the file is there: make an Image Texture node for it, as data (`True`). Then `tree.links.new` draws one wire. It takes the socket the wire goes **to** first, and the socket it comes **from** second. So this wire runs from the picture's `Color` output into the BSDF's `Metallic` input.

```python
    else:
        bsdf.inputs["Metallic"].default_value = metallic
```

If there is no file: no node and no wire. A socket with nothing plugged in uses its `default_value`, so the code sets that to the flat number that was passed in. The whole surface is then that metal, or that not-metal, everywhere.

| Set | Has a `Metalness` file? | What `wire_metal` does |
| --- | ----------------------- | ---------------------- |
| `Tiles074` | No | Sets the flat value |
| `Plaster001` | No | Sets the flat value |
| `Concrete044C` | No | Sets the flat value |
| `MetalPlates004` | Yes | Wires the map; the flat value is ignored |
| `Planks020` | Yes | Wires the map; the flat value is ignored |

So the `0.0` written beside `crate` in the `SURFACES` table of Part 5 is never used, and neither is the `1.0` beside `trim`.

> **Stop and predict:** `Planks020` is wood, and wood is not metal. What do you expect its metalness map to look like?

![A black picture with a scatter of tiny white dots.](img/WEEK016-FIG17.png)

**Figure 17.** `Planks020_1K-JPG_Metalness.png`. It is black, with tiny white dots in pairs.

Almost black, but not quite. The white dots are the heads of the nails that hold the planks down. The wood is not metal; the nails are. A flat 0 could never say that, which is why the map wins when there is one.

### `wire_normal`

```python
def wire_normal(
    tree: bpy.types.NodeTree, bsdf: bpy.types.ShaderNode, set_name: str
) -> None:
    """Plug the set's OpenGL normal map through a Normal Map node.

    Args:
        tree: The material's node tree.
        bsdf: The Principled BSDF node to drive.
        set_name: The texture set's folder name.

    Returns:
        None.
    """
    node = image_node(tree.nodes, tex_path(set_name, "NormalGL"), True)
    nmap = tree.nodes.new("ShaderNodeNormalMap")
    tree.links.new(nmap.inputs["Color"], node.outputs["Color"])
    tree.links.new(bsdf.inputs["Normal"], nmap.outputs["Normal"])
```

### Breaking Down `wire_normal`

```python
def wire_normal(
    tree: bpy.types.NodeTree, bsdf: bpy.types.ShaderNode, set_name: str
) -> None:
```

The same first three parameters as `wire_metal`. There is no fallback number, because every set has a normal map.

```python
    node = image_node(tree.nodes, tex_path(set_name, "NormalGL"), True)
```

Makes the Image Texture node for the normal map. It is data, so `non_color` is `True`. This is the line that chooses `NormalGL` over `NormalDX`.

```python
    nmap = tree.nodes.new("ShaderNodeNormalMap")
```

Adds a second node, a **Normal Map** node. The picture holds colours. The BSDF wants a direction. The Normal Map node does the conversion: it turns the red, green and blue of each texel back into an arrow, and tilts that arrow to match the face it is on.

```python
    tree.links.new(nmap.inputs["Color"], node.outputs["Color"])
    tree.links.new(bsdf.inputs["Normal"], nmap.outputs["Normal"])
```

Two wires. The first runs from the picture into the Normal Map node. The second runs from the Normal Map node into the BSDF's `Normal` input. Leave out the middle node and plug the picture straight into `Normal`, and Blender would read the lilac colour itself as a direction. Every face would be lit as if it leaned the same odd way.

### `make_material`

```python
def make_material(
    name: str, set_name: str, metallic: float
) -> bpy.types.Material:
    """Make a PBR material dressed in one ambientCG texture set.

    Args:
        name: The material's name, as it appears in the glTF.
        set_name: The texture set's folder name.
        metallic: The flat metalness for sets without a metalness map.

    Returns:
        The new material, with colour, roughness, metal and normal wired in.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    color = image_node(tree.nodes, tex_path(set_name, "Color"), False)
    tree.links.new(bsdf.inputs["Base Color"], color.outputs["Color"])
    rough = image_node(tree.nodes, tex_path(set_name, "Roughness"), True)
    tree.links.new(bsdf.inputs["Roughness"], rough.outputs["Color"])
    wire_metal(tree, bsdf, set_name, metallic)
    wire_normal(tree, bsdf, set_name)
    return mat
```

### Breaking Down `make_material`

```python
def make_material(
    name: str, set_name: str, metallic: float
) -> bpy.types.Material:
```

Three parameters: the name to give the material, the texture set to dress it in, and the flat metalness for `wire_metal`. It hands back the finished material.

```python
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
```

`bpy.data.materials.new` makes a new, empty material in the Blender file. `use_nodes = True` asks for a node tree, and Blender fills it with two starter nodes: a Principled BSDF, already wired to a Material Output.

> **Watch out:** when this line runs, Blender 5 prints a `DeprecationWarning` that says `use_nodes` is expected to be removed in Blender 6.0. A **deprecation warning** means "this still works, but one day it will not". It is not an error and the build carries on.

```python
    tree = mat.node_tree
    bsdf = tree.nodes["Principled BSDF"]
```

Two short names for things used several times below. `tree` is the material's node tree. `bsdf` is the starter Principled BSDF, looked up by its name.

```python
    color = image_node(tree.nodes, tex_path(set_name, "Color"), False)
    tree.links.new(bsdf.inputs["Base Color"], color.outputs["Color"])
```

The base colour. An Image Texture node for the `Color` file, read as colour (`False`), and one wire into `Base Color`.

```python
    rough = image_node(tree.nodes, tex_path(set_name, "Roughness"), True)
    tree.links.new(bsdf.inputs["Roughness"], rough.outputs["Color"])
```

The roughness. The same two steps, but read as data (`True`) and wired into `Roughness`. Even a grey picture comes out of the node's `Color` socket. Blender turns it into one number when it reaches a socket that wants one.

```python
    wire_metal(tree, bsdf, set_name, metallic)
    wire_normal(tree, bsdf, set_name)
```

The two helpers you just read do the metalness and the normal map.

```python
    return mat
```

Hands back the material. Count what was built: up to four Image Texture nodes, one Normal Map node and five wires. That is the diagram at the top of this part.

---

## Part 5: The Surfaces of the Level

### `SURFACES`

`make_material` can dress any surface. The table `SURFACES` says which surfaces the level has:

```python
#: Each surface: its ambientCG set, the metalness to use when the set ships no
#: metalness map, and a tint multiplied onto the colour map.
SURFACES: dict[str, tuple[str, float, tuple[float, float, float]]] = {
    "floor": ("Tiles074", 0.0, (1.0, 1.0, 1.0)),
    "wall": ("Plaster001", 0.0, (0.74, 0.72, 0.68)),
    "wainscot": ("Concrete044C", 0.0, (0.8, 0.8, 0.84)),
    "trim": ("MetalPlates004", 1.0, (1.0, 1.0, 1.0)),
    "ceiling": ("Concrete044C", 0.0, (0.7, 0.7, 0.72)),
    "lamp": ("Plaster001", 0.0, (1.0, 0.98, 0.92)),
    "crate": ("Planks020", 0.0, (1.0, 1.0, 1.0)),
    "stone": ("Concrete044C", 0.0, (1.0, 1.0, 1.0)),
}
```

### Breaking Down `SURFACES`

```python
SURFACES: dict[str, tuple[str, float, tuple[float, float, float]]] = {
```

A **dictionary**: a table that looks things up by name. The long type hint reads from the outside in. Each **key** is a string (`str`). Each value is a tuple of three things: a string, a float, and a tuple of three floats. In plain words: a set name, a metalness, and a red, green, blue tint.

A **tint** is a colour that another colour is multiplied by. A tint of (1, 1, 1) changes nothing, because anything times 1 is itself. A tint of (0.7, 0.7, 0.72) makes the picture 30 percent darker and a touch bluer.

| Key | Set | Flat metal | Tint | Where it is used, and why |
| --- | --- | ---------- | ---- | ------------------------- |
| `floor` | `Tiles074` | 0.0 | none | The floor slab. A polished marble checker: it gives the eye a grid to judge distance by. |
| `wall` | `Plaster001` | 0.0 | (0.74, 0.72, 0.68) | The walls. Plain plaster, toned down to a warm off-white so it does not glare. |
| `wainscot` | `Concrete044C` | 0.0 | (0.8, 0.8, 0.84) | The lower band of each wall. Dark concrete, a little cool, to set off the pale plaster above. |
| `trim` | `MetalPlates004` | 1.0 | none | Baseboard, chair rail, crown, beams, door casings, lamp rims, pedestal feet and caps. One dark metal ties the room together. |
| `ceiling` | `Concrete044C` | 0.0 | (0.7, 0.7, 0.72) | The ceiling slab. The same concrete, darker, so the room feels closed in overhead. |
| `lamp` | `Plaster001` | 0.0 | (1.0, 0.98, 0.92) | The lamp panels. Smooth plaster, almost white, a little warm. |
| `crate` | `Planks020` | 0.0 | none | The crates. Wooden planks. |
| `stone` | `Concrete044C` | 0.0 | none | The corner pilasters and the pedestal shafts. The concrete as it comes. |

Three things to notice.

1. **Eight surfaces, five sets.** `Concrete044C` is used three times, with three tints, and `Plaster001` twice. A tint is a cheap way to get a new surface out of a set you already have.
2. **The `1.0` on `trim` is never used.** `MetalPlates004` ships a metalness map, so `wire_metal` wires the map and ignores the number. The number is still written honestly, in case the set is ever swapped for one without a map.
3. **Every tint is grey or nearly grey.** The colour of the level comes from the pictures. The tints only make them lighter or darker.

### Why `tint_material` exists

Blender has a node for multiplying a picture by a colour. It is called **Mix** (older versions call it **MixRGB**), set to **Multiply**. You could put one between the Color picture and the `Base Color` input and the tint would show in Blender's own renders.

But the level does not stay in Blender. It is **exported** to a `.glb` file, and the game loads that. A `.glb` is a **glTF** file, and glTF has no idea what a Blender node is. Its materials are simple: one picture for the colour, one for roughness and metal, one for the normal. Blender's exporter looks at the node tree and tries to find those pictures. When it meets a multiply node between the picture and `Base Color`, it does not carry the multiply into the file. The game would get the picture without the tint, and the walls would be the wrong colour.

```
   IN BLENDER (works)                           IN THE .glb (the tint is lost)

   Color.png --> [ Multiply by tint ] --> Base Color        Color.png --> baseColorTexture
```

The fix is simple and it always works: do the multiply **yourself**, on the pixels, and save the result as a new picture. Then the material holds a plain picture again, and the exporter understands it.

```
   Color.png --> ( multiply every pixel by the tint ) --> wall_tinted.png --> Base Color
```

### `tint_material`

```python
def tint_material(mat: bpy.types.Material, rgb: tuple[float, float, float]) -> None:
    """Tint a material by baking a colour into a copy of its colour map.

    The glTF exporter drops a multiply node between a texture and the Base
    Color input, so a node-based tint never reaches the game. Baking the tint
    into the pixels of a new image makes it part of the exported texture.

    Args:
        mat: The material to tint.
        rgb: The linear red, green, blue factor to multiply the colour map by.

    Returns:
        None.
    """
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    node = bsdf.inputs["Base Color"].links[0].from_node
    src = node.image
    px = np.empty(src.size[0] * src.size[1] * 4, dtype=np.float32)
    src.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    px[:, :3] *= np.array([c ** (1.0 / 2.2) for c in rgb], dtype=np.float32)
    out = bpy.data.images.new(f"{mat.name}_tinted", src.size[0], src.size[1])
    out.pixels.foreach_set(px.ravel())
    out.filepath_raw = str(Path(tempfile.mkdtemp()) / f"{mat.name}_tinted.png")
    out.file_format = "PNG"
    out.save()
    node.image = out
```

### Breaking Down `tint_material`

```python
def tint_material(mat: bpy.types.Material, rgb: tuple[float, float, float]) -> None:
```

Takes a finished material and a tint. It hands nothing back. It changes the material it was given.

```python
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    node = bsdf.inputs["Base Color"].links[0].from_node
    src = node.image
```

Finds the colour picture by following the wire backward. `bsdf.inputs["Base Color"]` is the socket. `.links` is the list of wires plugged into it; there is one, so `[0]` is it. `.from_node` is the node at the other end of that wire: the Image Texture node that `make_material` made. `src` is the picture inside that node.

```python
    px = np.empty(src.size[0] * src.size[1] * 4, dtype=np.float32)
```

`np` is **numpy**, a Python library for doing arithmetic on huge lists of numbers at once. It comes with Blender. `src.size` is the picture's width and height. Each texel has four numbers: red, green, blue and **alpha** (how solid it is). So a 1024 by 1024 picture needs 1024 × 1024 × 4 = 4,194,304 numbers. `np.empty` makes an array that long. `dtype=np.float32` says each one is a 32-bit float, the same as a C `float`.

```python
    src.pixels.foreach_get(px)
```

Copies every number of the picture into the array in one go. A plain Python loop over four million values would take seconds. This takes a blink.

```python
    px = px.reshape(-1, 4)
```

The array is one long row: r, g, b, a, r, g, b, a ... `reshape(-1, 4)` views the same numbers as a table with 4 columns, one row for each texel. The `-1` means "work out the number of rows yourself".

```python
    px[:, :3] *= np.array([c ** (1.0 / 2.2) for c in rgb], dtype=np.float32)
```

The multiply. Read it in three pieces.

- `px[:, :3]` is a **slice**: all rows (`:`), and the first three columns (`:3`). That is the red, green and blue of every texel. The alpha column is left alone.
- `[c ** (1.0 / 2.2) for c in rgb]` makes a list of three numbers, one from each part of the tint. `**` is "to the power of".
- `*=` multiplies in place. numpy lines the three numbers up with the three columns and multiplies all million rows at once.

Why the power? The tint in `SURFACES` is an amount of **light**: 0.74 means "74 percent as much light". But the numbers in a colour picture are on the bent sRGB scale you met in `image_node`. To take away 26 percent of the light, you must multiply the stored number by the tint bent the same way. Raising to the power 1/2.2 is a close, simple version of that bend.

| Tint (light) | Multiplier used on the stored pixels |
| ------------ | ------------------------------------ |
| 1.0 | 1.0 |
| 0.84 | 0.9238 |
| 0.74 | 0.8721 |
| 0.70 | 0.8503 |

```python
    out = bpy.data.images.new(f"{mat.name}_tinted", src.size[0], src.size[1])
    out.pixels.foreach_set(px.ravel())
```

Makes a new, blank picture of the same size, named after the material, such as `wall_tinted`. `px.ravel()` flattens the table back into one long row, and `foreach_set` copies it into the new picture. The original picture is not touched, which matters: `Concrete044C` is shared by three materials, and each needs its own tint.

```python
    out.filepath_raw = str(Path(tempfile.mkdtemp()) / f"{mat.name}_tinted.png")
    out.file_format = "PNG"
    out.save()
```

A picture that exists only in memory cannot be put into the exported file, so it is saved to disk. `tempfile.mkdtemp()` makes a fresh, empty folder in the system's place for temporary files and hands back its name. The picture is saved there as a PNG. It is a scratch copy: the exporter will pack the pixels **inside** the `.glb`, so the temporary file is never needed again.

```python
    node.image = out
```

The last line swaps the picture inside the Image Texture node. The wire is unchanged. The material now reads the tinted picture, and no multiply node was ever added.

### `build_materials`

```python
def build_materials() -> dict[str, bpy.types.Material]:
    """Make every textured material once, so all the rooms share them.

    Returns:
        A mapping from a short key to its material, one per entry in SURFACES.
    """
    mats = {}
    for key, (set_name, metal, tint) in SURFACES.items():
        mats[key] = make_material(key, set_name, metal)
        if tint != (1.0, 1.0, 1.0):
            tint_material(mats[key], tint)
    return mats
```

### Breaking Down `build_materials`

```python
def build_materials() -> dict[str, bpy.types.Material]:
```

No parameters. It hands back a dictionary from a surface key to its material. This is the `mat` that every builder function of Weeks 14 and 15 was given.

```python
    mats = {}
```

Starts with an empty dictionary.

```python
    for key, (set_name, metal, tint) in SURFACES.items():
```

`SURFACES.items()` gives each key with its value, one pair at a time. The value is a tuple of three, and the brackets **unpack** it into three names on the spot. On the first pass `key` is `"floor"`, `set_name` is `"Tiles074"`, `metal` is `0.0` and `tint` is `(1.0, 1.0, 1.0)`.

```python
        mats[key] = make_material(key, set_name, metal)
```

Builds the material and stores it under its key. The material's own name is the key too, so in the exported file the floor's material is called `floor`.

```python
        if tint != (1.0, 1.0, 1.0):
            tint_material(mats[key], tint)
```

`!=` means "is not equal to". A tint of all ones changes nothing, so the slow pixel work is skipped for it. Only four of the eight surfaces are tinted.

```python
    return mats
```

The eight materials, made **once**. All four rooms share them. That is why `build_materials` is called before any box is built, and why the same `mat` is passed down to every builder.

---

## Part 6: UV Mapping from Zero

A material says **what** picture to use. It does not yet say **where** on the box each part of the picture goes. That is the job of a UV map.

### What are U and V?

A texture is flat. It has two directions, across and up. A mesh lives in 3D, where the letters X, Y and Z are already taken. So the two directions of a texture get the next letters back in the alphabet: **U** for across and **V** for up.

```
     V
   1 +---------------------+
     |                     |      (0, 0) is the bottom left corner
     |     the picture     |      (1, 1) is the top right corner
     |                     |      (0.5, 0.5) is the exact middle
     |                     |
   0 +---------------------+  U
     0                     1
```

U and V do not count texels. They run from 0 to 1 whatever the size of the picture. That way the same UV numbers work for a 1K picture and a 4K one.

A **UV map** gives every corner of every face of a mesh a (U, V) pair. It says "this corner of the box sits at this point of the picture". The graphics card fills in the rest of the face by sliding smoothly between the corners.

### Unwrapping a box

Finding the UVs for a mesh is called **unwrapping**. Think of a cardboard box. Cut along some edges, fold it flat, and lay it on the picture:

```
            +------+
            | top  |
     +------+------+------+------+
     | left | front| right| back |
     +------+------+------+------+
            |bottom|
            +------+
```

Each flat piece is called a **UV island**. This cross is the classic way to unwrap a box, and it is right when a picture was painted for one special object, like a dice.

The level's textures are not like that. Marble, plaster and planks are **tiling** textures: the right edge matches the left edge and the top matches the bottom, so copies can sit side by side with no seam, like bathroom tiles. For a tiling texture you do not need a careful cross. You need one simple rule that works for every box.

### What happens outside 0 to 1?

The picture repeats. A U of 1.25 lands on the same texel as a U of 0.25. A U of -0.5 lands where 0.5 does.

```
     V
   2 +----------+----------+
     |  copy    |  copy    |
   1 +----------+----------+
     | picture  |  copy    |
   0 +----------+----------+  U
     0          1          2
```

So a wall whose U runs from 0 to 6 shows the picture six times, side by side.

### Texel density

**Texel density** is how many texels cover one meter of surface. It decides how sharp a surface looks.

| Surface | Picture | Covers | Texel density |
| ------- | ------- | ------ | ------------- |
| Most of the level | 1024 texels | 2 m (`TILE`) | 512 texels a meter |
| The floor | 1024 texels | 3 m | about 341 texels a meter |

The rule that matters most is: **keep it the same everywhere**. If the crate had 512 texels a meter and the wall beside it had 50, the crate would look sharp and the wall would look like a blurred photo. Your eye spots that at once.

### Why a texture stretches

A texture stretches when the UVs give a face a different shape from the one it really has.

```
   the face is 4 m wide, 1 m tall        the face is 4 m wide, 1 m tall
   UVs: 2 across, 0.5 up                 UVs: 1 across, 1 up
   (both are meters / 2)                 (the whole picture, squeezed on)

   +--------+--------+                   +-----------------+
   |[][][][]|[][][][]|   square tiles    |[  ][  ][  ][  ] |   tiles four times
   +--------+--------+                   +-----------------+   wider than tall
        RIGHT                                 STRETCHED
```

On the left, both directions use the same scale: one unit of UV for every 2 m. On the right, 4 m was squeezed into the same UV range as 1 m. The cure is always the same: **the UVs must be in the same proportion as the real face.**

### World projection: the level's one rule

The level uses the simplest rule there is. For every corner of every face:

> Take the corner's position in the world, in meters. Throw away the axis the face looks along. Divide the other two by the tile size. Those are U and V.

A floor face looks along Y (up). Throw Y away. U is X / 2 and V is Z / 2. A wall that faces along Z keeps X and Y. This is called **world projection**, because the texture is projected straight along a world axis, like a slide projector aimed square at a wall.

It gives three things for free:

1. **No stretch.** Both directions are divided by the same number.
2. **The same texel density everywhere**, whatever the size of the box.
3. **Neighbours line up.** Two wall boxes that butt end to end get their UVs from the same world positions, so the plaster runs across the joint with no seam. This is why the walls could be built from several boxes in Week 14 and still look like one wall.

### `UV_LAYOUT`

```python
#: Per-material UV layout: meters per texture tile and a shift in meters. The
#: marble set holds six squares a side, so 3 m per tile gives half-meter
#: squares, and the quarter-meter shift centers a square on each room center so
#: the checker mirrors exactly about both center lines of every room.
UV_LAYOUT: dict[str, tuple[float, float]] = {"floor": (3.0, 0.25)}
```

A dictionary from a material key to two numbers: the meters one tile covers, and a **shift** in meters. Only the floor is listed. Every other surface uses `TILE` (2 m) and no shift.

Why does the floor get its own numbers? Look at Figure 1 again. The marble picture holds six squares a side.

| Tile size | One square is | Good? |
| --------- | ------------- | ----- |
| 2 m | 2 / 6 = 0.3333... m | No. A third of a meter cannot be stored exactly, and it fits nothing else in the level. |
| 3 m | 3 / 6 = 0.5 m | Yes. Half a meter is a binary fraction, like every other size in the level. |

Now the shift. With no shift, the lines between squares fall at X = 0, 0.5, 1.0 and so on. Room A's center is at X = 0, so a **line** would run through the middle of the room. The shift of 0.25 m slides the whole checker a quarter of a meter, so that the lines fall at X = -0.25, 0.25, 0.75 ... and a **square** is centered on X = 0.

```
   no shift: a joint line on the center       shift 0.25: a square on the center

        -0.5    0    0.5                          -0.25   0.25
     ----+------+------+----                   ------+------+------
         |      |      |                             |      |
                ^                                       ^
           room center                             room center
```

The same is true for all four rooms. Their centers are 12.5 m apart, and 12.5 m is exactly 25 squares, so if a square is centered in room A, one is centered in B, C and D too. And each wall is 6 m from its room's center, which is 11.5 squares from the center square's edge. So the checker meets the left wall and the right wall in the same way: with half a square. Each room is a mirror image of itself, left to right and front to back.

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
```

Takes one object and gives its mesh UVs. It hands nothing back.

```python
    mesh = obj.data
    if obj.get("own_uv"):
        return
```

`obj.data` is the object's mesh. Then comes an early way out. In Blender you can hang your own named values on any object, like a luggage tag. `obj.get("own_uv")` reads the tag called `own_uv`, and gives `None` if there is no such tag. If the tag is there and true, the function returns at once and leaves the object's UVs alone. You will see who sets that tag, and why, in Part 8.

```python
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
```

A mesh can hold several UV maps, called **UV layers**. If this mesh has none, add one named `UVMap`. (A cube made by Blender already has one, so for the level's boxes this is a safety net.)

```python
    uvs = mesh.uv_layers.active.data
    world = obj.matrix_world
```

`uvs` is the list of (U, V) pairs of the active layer, the one about to be filled in. `world` is the object's **world matrix**: the piece of maths that turns a position measured from the object's own center into a position in the world. A crate's corner is at (0.5, 0.5, 0.5) from the crate's center, but at something like (-4, 1, 5) in the level. The UVs need the second kind.

```python
    key = material_key(obj)
    tile, shift = UV_LAYOUT.get(key, (TILE, 0.0))
```

`material_key` (Part 7) gives the short name of the object's material, such as `"floor"`. `UV_LAYOUT.get(key, (TILE, 0.0))` looks that key up, and if it is not in the table, uses the second argument in its place. So the floor gets `(3.0, 0.25)` and everything else gets `(2.0, 0.0)`. The pair is unpacked into `tile` and `shift`.

```python
    for poly in mesh.polygons:
```

Go through every face of the mesh. Blender calls a face a **polygon**.

```python
        axis = max(range(3), key=lambda k: abs(poly.normal[k]))
```

Finds the axis the face looks along. `poly.normal` is the face's normal: three numbers, for X, Y and Z. `range(3)` is 0, 1, 2. `max(..., key=...)` picks the one of those three for which the key is biggest. The key is a **lambda**, a tiny function with no name: given `k`, it returns the size of the normal's part `k`, with the sign dropped by `abs`. A floor face has the normal (0, 1, 0). The biggest part is number 1. So `axis` is 1, which is Y.

```python
        u_ax, v_ax = (k for k in range(3) if k != axis)
```

The other two axes, in order. If `axis` is 1, this gives `u_ax = 0` (X) and `v_ax = 2` (Z).

| The face looks along | `axis` | U comes from | V comes from |
| -------------------- | ------ | ------------ | ------------ |
| X (a wall face) | 0 | Y | Z |
| Y (a floor or a top) | 1 | X | Z |
| Z (a wall face) | 2 | X | Y |

```python
        for li in poly.loop_indices:
```

Go through the corners of this face. Blender calls a corner of a face a **loop**. A box has 8 corners in space but 24 loops, because each of its 6 faces has its own 4. UVs are stored for each loop, not for each corner in space. That is what lets one corner of a crate sit at one place in the picture for the top face and another place for the side face.

```python
            co = world @ mesh.vertices[mesh.loops[li].vertex_index].co
```

Finds where this corner is in the world. Read it from the inside: `mesh.loops[li]` is the loop. `.vertex_index` says which corner in space it uses. `mesh.vertices[...]` is that corner, and `.co` is its position measured from the object's center. `world @` multiplies by the world matrix (`@` is Python's sign for matrix multiply), which gives the position in the level, in meters.

```python
            uvs[li].uv = ((co[u_ax] + shift) / tile, (co[v_ax] + shift) / tile)
```

The whole rule in one line. Take the two world coordinates that were kept, add the shift, divide by the tile size, and store the pair as this loop's UV.

Try it on the middle of room A's floor, the point X = 0, Z = 0:

| Step | U | V |
| ---- | - | - |
| World coordinate | 0 | 0 |
| Add the shift 0.25 | 0.25 | 0.25 |
| Divide by the tile 3.0 | 0.0833 | 0.0833 |

One square of the marble is 1/6 = 0.1667 wide in UV. And 0.0833 is exactly half of that: the middle of the first square. The room's center is the center of a square.

> **Look deeper:** look at the crates in Figure 8. On one side the planks lie flat. On the next side they stand up. That is the table above at work. A face that looks along Z takes U from X, which runs **across** the face. A face that looks along X takes U from Y, which runs **up** the face. So the picture is turned a quarter turn on those sides. On plaster and concrete you cannot tell. On planks you can, and it makes the crate look built from boards nailed both ways.

### `uv_all`

```python
def uv_all() -> None:
    """World-project UVs onto every mesh object in the scene.

    Returns:
        None.
    """
    bpy.context.view_layer.update()
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            uv_box(obj)
```

### Breaking Down `uv_all`

```python
    bpy.context.view_layer.update()
```

Blender is lazy. When an object is moved, its world matrix is not worked out again until something needs it. This line says "work them all out now". Without it, `obj.matrix_world` could still hold an old value, and the UVs would be computed for where a box used to be.

```python
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            uv_box(obj)
```

Every object in the file, one at a time. Cameras and lamps are objects too, and they have no faces, so the `if` lets only meshes through.

### See a UV layout

![The dark plank texture with a red square outlined at the lower left and a green square at the lower right.](img/WEEK016-FIG12.png)

**Figure 12.** The UV layout of the big crate in room A's corner, drawn over the crate's own colour map by this week's script. The plank picture is darkened so the lines show. There is a red square at the lower left and a green square at the lower right. Each outline is a double line.

Read the figure with the code beside it. The crate is 1 m on a side and the tile is 2 m, so each face covers half of the picture each way: a quarter of it. That is the size of each square.

| Line colour | Faces | Where they land |
| ----------- | ----- | --------------- |
| Red | The two faces that look along X | The lower left quarter |
| Green | The top and the bottom, which look along Y | The lower right quarter |
| Blue, dashed | The two faces that look along Z | The lower right quarter too, under the green. You can just see the dashes along its bottom edge. |

The double line is the bevel of Part 7: a thin strip of extra faces round the edge of each side.

So six faces share two quarters of the picture. They lie **on top of each other** in UV space. For a tiling texture that is fine. It only means the left side and the right side of the crate show the same planks.

> **Watch out:** remember this picture. Next week you will bake the level's light into a picture called a **lightmap**, and for that, no two faces may share a texel, because the left side of a crate is not lit like the right side. The level will need a **second** UV map, laid out by a different rule. That is Week 17.

---

## Part 7: Bevels

### Why real edges are never razor sharp

Pick up any solid thing near you: a phone, a book, a table edge. Run a finger along an edge. It is rounded, even if only a little. Nothing made of real stuff has an edge that is perfectly sharp.

A box in a computer does. Its two faces meet in a line with no width at all. A line with no width cannot catch any light.

```
   SHARP corner (side view)              BEVELLED corner (side view)

        light                                 light
          \                                     \     a strip that faces
           \                                     \    half way catches it
   ---------+                            ---------.
            |                                      \
            |                                       |
            |                                       |
     two faces, no highlight              a thin bright line along the edge
```

A **bevel** replaces a sharp edge with a narrow strip of faces. To bevel is to cut that strip. The strip faces half way between its two neighbours, so somewhere along it there is nearly always a spot that bounces a lamp straight into your eye. That thin bright line along every edge is one of the strongest signs that tells your eye "this is a solid object".

![A close view of the crates with hard, sharp corners.](img/WEEK016-FIG10.png)

**Figure 10.** The crate stack close up, with square edges. Each corner is a hard line where two faces of different brightness meet. The crates look like paper models.

![The same close view with every corner of the crates slightly rounded.](img/WEEK016-FIG11.png)

**Figure 11.** The same view after `bevel_all`. Every edge of both crates is now a narrow rounded strip. Look at the near corner of the big crate and the front edge of its top: the planks appear to turn the corner.

### The constants

```python
#: How wide the rounded edge on every trim piece and prop is, in meters.
BEVEL: float = 0.015625
#: The shell surfaces that keep square edges, so their butt joints stay hidden.
SQUARE: tuple[str, ...] = ("floor", "wall", "ceiling")
```

`BEVEL` is 0.015625 m, which is 1/64 of a meter, about 1.6 cm. That is a believable worn edge on a crate or a steel rail. It is also a binary fraction, like every size in the level.

`SQUARE` is a tuple of the three material keys whose objects are **not** bevelled: the floor, the walls and the ceiling.

Why leave those out? A wall is not one box. In Week 14, `wall` built each wall from several boxes that **butt** together end to end: the stretches on each side of a doorway and the piece above it. Their faces are flush, so the joint is invisible. Bevel each box, and every joint would become a V-shaped groove running up the wall. The same goes for where the walls meet the floor and the ceiling. And nobody ever sees the outside corners of the shell anyway. So the shell stays square, and only the things that stand **in** the room are rounded: the mouldings, the casings, the pilasters, the beams, the lamps, the crates and the pedestals.

### `material_key`

```python
def material_key(obj: bpy.types.Object) -> str:
    """Return the short key of an object's first material, without a suffix.

    Args:
        obj: The mesh object to ask.

    Returns:
        The material name before any ``.001`` Blender adds, or an empty string.
    """
    mats = obj.data.materials
    return mats[0].name.split(".")[0] if mats else ""
```

### Breaking Down `material_key`

```python
    mats = obj.data.materials
    return mats[0].name.split(".")[0] if mats else ""
```

`obj.data.materials` is the list of materials on the object's mesh. The second line is a **conditional expression**, Python's version of C's `test ? a : b`. It reads: if `mats` is not empty, give the first part; otherwise give the empty string `""`.

The first part is `mats[0].name.split(".")[0]`. `mats[0].name` is the first material's name. `.split(".")` cuts a string into pieces at every dot, and `[0]` keeps the first piece.

Why cut at a dot? No two materials in a Blender file may share a name. If you make a second one called `trim`, Blender quietly renames it `trim.001`. That happens whenever the materials are built more than once in one run, which this week's script and `build_props.py` both do. Cutting at the dot turns `trim.001` back into `trim`, so the lookups in `SQUARE` and `UV_LAYOUT` still work.

| Material name | `.split(".")` | `[0]` |
| ------------- | ------------- | ----- |
| `floor` | `["floor"]` | `floor` |
| `trim.001` | `["trim", "001"]` | `trim` |

### `bevel_all`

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

Two parameters, and both have a **default value** after the `=`. If the caller leaves one out, the default is used. `skip` is the keys to leave square, by default none. `width` is the bevel's width, by default `BEVEL`.

```python
    todo = [o for o in bpy.data.objects if o.type == "MESH" and material_key(o) not in skip]
```

A **list comprehension**: a list built by a loop written inside square brackets. It reads "every object `o` in the file, if it is a mesh and its material key is not in `skip`". For the level, that is every box except the floor, the ceiling and the wall pieces.

```python
    for obj in todo:
        bevel = obj.modifiers.new("Bevel", "BEVEL")
```

A **modifier** is a step that Blender applies to a mesh without changing the mesh itself, like a filter on a photo. You can stack several. This adds a Bevel modifier to the object. The first string is a name for it and the second is its kind.

```python
        bevel.width, bevel.segments, bevel.limit_method = width, 2, "ANGLE"
        bevel.angle_limit = math.radians(40.0)
```

Four settings.

| Setting | Value | Meaning |
| ------- | ----- | ------- |
| `width` | 0.015625 | How wide the cut is, in meters |
| `segments` | 2 | How many strips the cut is made of. One would be a flat chamfer. Two bends in the middle, which reads as round. |
| `limit_method` | `"ANGLE"` | Only bevel the edges where the faces meet at more than a set angle |
| `angle_limit` | 40 degrees, in radians | That angle. A box's faces meet at 90 degrees, so every edge of a box is bevelled. The many small bends round a cylinder are less than 40 degrees, so they are left alone. |

`math.radians` turns degrees into **radians**, the unit Blender measures angles in. 180 degrees is π radians.

```python
        obj.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = False
```

Adds a second modifier, **Weighted Normal**, and sets one switch on it in the same line.

To see what it does, you need one more idea. When a mesh is **shaded smooth**, each corner gets one normal that is the average of the faces round it, and the light is blended across the faces. That makes a ball of flat faces look round. But on a bevelled box it has a bad side effect: the big flat sides get blended toward their bevels, so they look puffed up, like a pillow.

A **weighted normal** fixes it. The average is weighted by the **area** of each face. A big flat side is enormous next to a 1.6 cm bevel strip, so it wins: the corner's normal points almost exactly the way the flat side faces. The flat sides stay flat, and only the strip itself bends.

```
   plain smooth shading                 weighted normals

    \   |   /                             |   |  /
     \  |  /   normals lean               |   | /   normals stay straight
   ---------.   over the flat face      ---------.  on the flat face and
             \  = looks puffed                    \ turn only on the bevel
```

`keep_sharp = False` tells it not to treat any edge specially.

```python
        obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
```

Turns on smooth shading for every face of the mesh. `[True] * n` makes a list of `n` copies of `True`, and `foreach_set` writes them all in one go. Without this, each little bevel strip would be lit as its own flat face and the edge would look cut, not rounded.

```python
    deps = bpy.context.evaluated_depsgraph_get()
```

So far the modifiers are only instructions. The **dependency graph** (Blender shortens it to **depsgraph**) is the part of Blender that works out what every object looks like **after** its modifiers. This line asks for it. Notice that it is outside the loop: one graph is worked out for all the objects together.

```python
    for obj in todo:
        mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
        obj.modifiers.clear()
        obj.data = mesh
```

A second loop that makes the bevel permanent. `obj.evaluated_get(deps)` is the object as it looks with its modifiers. `new_from_object` copies that into a brand new mesh, with the bevel as real faces. `obj.modifiers.clear()` removes the modifiers, since their work is now done. `obj.data = mesh` gives the object the new mesh.

Why make it permanent? Because `uv_all` runs next, and `uv_box` walks the real faces of the mesh. It has to give UVs to the bevel strips too. If the bevel were still only a modifier, `uv_box` would never see those faces.

> **Stop and predict:** a plain box has 6 faces, each made of 2 triangles: 12 triangles. Will a bevelled box have a few more, or many more?

Many more. In the companion notebook you will ask the debugger, and it will say 108 triangles for a bevelled box against 12 for the floor slab. Round edges are paid for in triangles, which is one more reason not to bevel what nobody sees.

---

## Part 8: A First Look at a Prop

The level is not the only thing that needs surfaces. The game also has **props**: the doors, the drones, the gear you collect, the exit pillar and the gun. They are built by a second script, `engine/build_props.py`. Later weeks build each prop. This week, look only at how they get their materials, because it is the same code.

### `PROP_SETS` and `prop_materials`

```python
#: ship a metalness map.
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

### Breaking Down the Prop Materials

```python
PROP_SETS: dict[str, tuple[str, tuple[float, float, float]]] = {
```

The props' version of `SURFACES`. Each value is a tuple of **two** things, not three: a set name and a tint. There is no metalness number, because, as the comment says, every one of these sets ships a metalness map.

| Key | Set | Tint | What it is for |
| --- | --- | ---- | -------------- |
| `body` | `MetalPlates004` | none | The gun's dark steel |
| `plates` | `MetalPlates001` | none | The door slab's riveted steel |
| `trim` | `MetalPlates004` | none | Dark raised panels and caps |
| `motor` | `MetalPlates004` | (0.4, 0.4, 0.42) | Near-black drone booms and blades |
| `shell` | `PaintedMetal004` | none | The drone's worn red hull |
| `eye` | `PaintedMetal004` | none | Red lenses, lights and the door's lock plate |
| `gear` | `Metal007` | none | Gold: the piece you collect |
| `prop` | `Metal032` | none | Brushed steel motors |
| `beacon` | `Metal032` | none | The exit column |
| `wood` | `Wood062` | none | The gun's wooden parts |

Notice `trim`. It is the same set as the level's `trim`, so a door panel matches the baseboard beside it. And notice `motor`: the same set again, with a dark tint. One set, three looks.

```python
def prop_materials() -> dict[str, bpy.types.Material]:
```

The props' version of `build_materials`. It hands back the same kind of dictionary.

```python
    mats = {}
    for key, (set_name, tint) in PROP_SETS.items():
```

An empty dictionary, then a loop that unpacks each key with its set name and tint.

```python
        mats[key] = bl.make_material(key, set_name, 1.0 if key != "wood" else 0.0)
```

`bl` is `build_level`, imported as a module at the top of `build_props.py`. So this is the very `make_material` you read in Part 4. The third argument is a conditional expression: `1.0` for every key except `"wood"`, which gets `0.0`. Props are metal; wood is not.

```python
        if tint != (1.0, 1.0, 1.0):
            bl.tint_material(mats[key], tint)
    return mats
```

The same tint step as the level, with the same `tint_material`. Only `motor` is tinted.

This is why the material code was written as small functions. The level and the props do not copy each other's code. They **call** the same five functions with different tables.

### Round props and `own_uv`

World projection suits boxes. It does not suit round things. Project a texture straight along an axis onto a cylinder and it is fine where the surface faces the projector, but it smears into long streaks where the surface curves away.

Blender's own round shapes already come with good UVs: a cylinder's side is unrolled into a strip, the way a label peels off a can. So `build_props.py` keeps those. Here is how it adds a cylinder:

```python
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=location, vertices=24)
    cyl = bpy.context.active_object
    cyl.name = name
    if vertical:
        cyl.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    cyl.data.materials.append(material)
    cyl["own_uv"] = True
    return cyl
```

| Line | What it does |
| ---- | ------------ |
| `bpy.ops.mesh.primitive_cylinder_add(...)` | Adds a cylinder with 24 sides, of the given radius and length, at the given place. |
| `cyl = bpy.context.active_object` | The object just added is the active one. Keep it in `cyl`. |
| `cyl.name = name` | Give it its name. |
| `if vertical:` and `cyl.rotation_euler = (math.pi / 2.0, 0.0, 0.0)` | A new cylinder's axis lies along Z. A quarter turn about X stands it up along Y, this project's up. |
| `cyl.data.materials.append(material)` | Give it its material. |
| `cyl["own_uv"] = True` | Hang the tag `own_uv` on the object. |
| `return cyl` | Hand the cylinder back. |

That last-but-one line is the other half of the early `return` in `uv_box`. `add_cyl`, `add_ring` and `add_ball` all set the tag. When `uv_all` comes round, `uv_box` sees the tag and leaves those objects' UVs as Blender made them.

![A gold gear with eight square teeth and a dark round hub, standing on a grey floor.](img/WEEK016-FIG13.png)

**Figure 13.** The gear the player collects, built by the real `build_item` and rendered by this week's script. Three things from this week are in it:

- The rim and the teeth use `gear`, the gold `Metal007`. It is a metal, so it has no colour of its own: what you see is the studio's lamps and floor reflected in gold. The bright spots are highlights.
- The eight teeth are boxes. They got world-projected UVs from `uv_box`, and a bevel: each tooth has rounded edges with a bright line along them.
- The round rim and the dark hub are cylinders made by `add_cyl`, so they carry the `own_uv` tag and kept Blender's own UVs. The fine scratches on the rim's face come from the set's maps.

---

## Part 9: The Order of the Build

### `build` in the engine

Here is the function that builds the finished game's level, from the bottom of `engine/build_level.py`:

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

The order of these lines is not an accident. Each step needs the one before it.

| Step | Call | Why it is here |
| ---- | ---- | -------------- |
| 1 | `clear_scene()` | Start from nothing. |
| 2 | `build_materials()` | Materials first: every box is given one as it is made. |
| 3 | `build_shell` ... `build_furniture` | All 194 boxes (Weeks 14 and 15). |
| 4 | `check_coplanar()` | Prove the boxes before anything changes their shape. The check works on the exact corners that `add_box` wrote down. |
| 5 | `bevel_all(SQUARE)` | Round the edges. It must come after the check, because the check knows nothing about bevels. |
| 6 | `uv_all()` | Lay out the UVs. It must come after the bevel, so the new strips get UVs too. |
| 7 | `join_level()` to `bake_light(level)` | The baked lighting. **This is Week 17.** |

This week's script runs steps 1 to 6 and stops.

### `build_textured.py`

Here is the whole script of this week. It never changes the engine. It imports the engine's script as a module and calls its real functions.

```python
#!/usr/bin/env python3
r"""Build the textured level for Week 16 and render the week's figures.

The week dresses the grey level of Weeks 13 to 15 in real surfaces: a PBR
material for every surface, a UV layout that says where each texture lands,
and a small bevel on every trim piece and prop. This script calls the real
functions of ``engine/build_level.py`` in the same order its ``build`` does,
and stops before the lighting bake, which belongs to Week 17.

It builds the level four times, one stage richer each time, and renders the
same corner of room A after each stage. The last stage is the full one, and
that is the one it exports. It also draws the UV layout of one crate stack
over the crate's own texture, and renders one prop from
``engine/build_props.py`` as a first look at how the props are dressed.

Run it headless, with no Blender window, from the ``WEEK016`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_textured.py

It writes ``out/textured.glb`` and ``img/WEEK016-FIG06.png`` through
``img/WEEK016-FIG13.png``. It never writes into ``engine/``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
import numpy as np

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402
import build_props as bp  # noqa: E402

#: Where the figures are written.
IMG: Path = HERE / "img"
#: Where the textured level is written.
OUT: Path = HERE / "out"

#: The wide view of room A's corner: where the camera stands and looks.
WIDE: tuple[tuple[float, float, float], tuple[float, float, float]] = (
    (-1.25, 1.5, 1.0),
    (-5.25, 0.75, 5.25),
)
#: The close view of the crate stack's edge, for the bevel figures.
CLOSE: tuple[tuple[float, float, float], tuple[float, float, float]] = (
    (-3.375, 1.375, 3.5),
    (-4.0, 1.0, 4.0),
)
#: The figure lamps of room A as position, watts and size in meters.
LAMPS: tuple[tuple[tuple[float, float, float], float, float], ...] = (
    ((-2.0, 3.5, 3.0), 500.0, 1.5),
    ((-4.5, 2.5, 0.5), 200.0, 1.0),
)
#: The crate whose UV layout is drawn: the big crate in room A's corner.
UV_OBJECT: str = "R0Crate-1.01.0Big"
#: The width and height of the UV figure in pixels.
UV_SIZE: int = 1024
#: The line colour for faces that look along X, along Y and along Z.
UV_COLORS: tuple[tuple[float, float, float], ...] = (
    (1.0, 0.25, 0.2),
    (0.2, 1.0, 0.35),
    (0.3, 0.6, 1.0),
)


def figure(number: int) -> str:
    """Return the path of one numbered figure of the week.

    Args:
        number: The figure number, from 1 up.

    Returns:
        The full path of the PNG file, as text.
    """
    return str(IMG / f"WEEK016-FIG{number:02d}.png")


def grey_materials() -> dict[str, bpy.types.Material]:
    """Make one plain grey material for every surface key in ``bl.SURFACES``.

    This is the level as Week 15 left it: shape, but no surface.

    Returns:
        A mapping from each surface key to its own flat grey material.
    """
    mats = {}
    for key in bl.SURFACES:
        mats[key] = bpy.data.materials.new(key)
        mats[key].use_nodes = True
        bsdf = mats[key].node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.5
    return mats


def color_only(mats: dict[str, bpy.types.Material]) -> None:
    """Unplug every map but the colour map from a set of materials.

    Each material keeps its Base Color picture. Roughness goes back to a flat
    0.5, metalness to 0, and the normal map is disconnected, so the figure
    shows what the colour map does on its own.

    Args:
        mats: The materials to strip, as ``bl.build_materials`` made them.

    Returns:
        None.
    """
    for mat in mats.values():
        tree = mat.node_tree
        bsdf = tree.nodes["Principled BSDF"]
        for name in ("Roughness", "Metallic", "Normal"):
            for link in list(bsdf.inputs[name].links):
                tree.links.remove(link)
        bsdf.inputs["Roughness"].default_value = 0.5
        bsdf.inputs["Metallic"].default_value = 0.0


def build_geometry(mat: dict[str, bpy.types.Material]) -> None:
    """Build every box of the level, then prove it free of z-fighting.

    These are the same calls, in the same order, as the first half of
    ``build`` in ``engine/build_level.py``.

    Args:
        mat: The materials to build the boxes with.

    Returns:
        None.
    """
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
    for r, (cx, cz) in enumerate(bl.ROOMS):
        bl.room_finish(r, cx, cz, mat)
    bl.build_furniture(mat)
    bl.check_coplanar()


def build_stage(stage: str) -> None:
    """Build the level up to one stage of the week.

    Args:
        stage: ``grey`` for plain grey boxes, ``color`` for colour maps only,
            ``pbr`` for the full materials, or ``bevel`` for the full
            materials with rounded edges.

    Returns:
        None.
    """
    bl.clear_scene()
    mat = grey_materials() if stage == "grey" else bl.build_materials()
    if stage == "color":
        color_only(mat)
    build_geometry(mat)
    if stage == "bevel":
        bl.bevel_all(bl.SQUARE)
    bl.uv_all()


def export_level() -> None:
    """Write the whole scene to ``out/textured.glb`` in this week's folder.

    The options are the same ones ``export`` in ``build_level.py`` uses. Only
    the destination is different, so the game's own level is left alone.

    Returns:
        None.
    """
    out = OUT / "textured.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        export_yup=False,
        export_tangents=True,
        export_normals=True,
        export_texcoords=True,
    )
    print(f"wrote {out}")


def add_lamp(location: tuple[float, float, float], watts: float, size: float) -> None:
    """Add one round area lamp that shines straight down, for a figure.

    A new Blender light shines along its own -Z. The scene's up is Y, so the
    lamp is tipped a quarter turn about X to make it shine along -Y.

    Args:
        location: The lamp's position as x, y, z in meters.
        watts: The lamp's power in watts.
        size: The lamp's diameter in meters; bigger gives softer shadows.

    Returns:
        None.
    """
    data = bpy.data.lights.new("FigureLamp", "AREA")
    data.shape, data.size, data.energy = "DISK", size, watts
    lamp = bpy.data.objects.new("FigureLamp", data)
    lamp.location = location
    lamp.rotation_euler = (-math.pi / 2.0, 0.0, 0.0)
    bpy.context.scene.collection.objects.link(lamp)


def light_room() -> None:
    """Light room A for the figures: a soft world and two lamps.

    Returns:
        None.
    """
    br.set_world(0.05)
    for location, watts, size in LAMPS:
        add_lamp(location, watts, size)


def shot(number: int, view: tuple[tuple[float, float, float], tuple[float, float, float]]) -> None:
    """Render one numbered figure from one of the two views.

    Args:
        number: The figure number, from 1 up.
        view: The camera position and the point it looks at.

    Returns:
        None.
    """
    br.add_camera(view[0], view[1])
    bpy.context.scene.camera.data.lens = 24.0
    br.render(figure(number))


def draw_line(
    canvas: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    rgb: tuple[float, float, float],
    dashed: bool,
) -> None:
    """Draw one straight line onto the canvas, three pixels thick.

    Args:
        canvas: The picture as rows, columns and red, green, blue, alpha.
        a: The start of the line as column, row in pixels.
        b: The end of the line as column, row in pixels.
        rgb: The line's colour.
        dashed: True to leave a gap after every dash, so a line drawn
            underneath still shows through.

    Returns:
        None.
    """
    steps = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 2
    for i, t in enumerate(np.linspace(0.0, 1.0, steps)):
        if dashed and (i // 12) % 2:
            continue
        col, row = (a + (b - a) * t).astype(int)
        lo_r, lo_c = max(row - 1, 0), max(col - 1, 0)
        canvas[lo_r : row + 2, lo_c : col + 2, :3] = rgb


def draw_uv_faces(canvas: np.ndarray, obj: bpy.types.Object) -> None:
    """Outline every face of one object in UV space on the canvas.

    The texture repeats, so each face is slid by a whole number of tiles until
    it sits inside the one picture. The line colour says which way the face
    looks: red along X, green along Y (up or down), blue along Z. The blue
    lines are dashed, because they land on top of the green ones.

    Args:
        canvas: The picture to draw on.
        obj: The mesh object whose UV layout to draw.

    Returns:
        None.
    """
    mesh = obj.data
    uvs = mesh.uv_layers.active.data
    for poly in mesh.polygons:
        axis = max(range(3), key=lambda k: abs(poly.normal[k]))
        pts = np.array([uvs[li].uv[:] for li in poly.loop_indices])
        pts = (pts - np.floor(pts.min(axis=0) + 1e-6)) * (UV_SIZE - 1)
        for i in range(len(pts)):
            draw_line(canvas, pts[i], pts[(i + 1) % len(pts)], UV_COLORS[axis], axis == 2)


def uv_figure(number: int) -> None:
    """Draw one crate's UV layout over the crate's own colour map.

    Args:
        number: The figure number to write.

    Returns:
        None.
    """
    src = bpy.data.images.load(str(bl.tex_path("Planks020", "Color")), check_existing=True)
    px = np.empty(UV_SIZE * UV_SIZE * 4, dtype=np.float32)
    src.pixels.foreach_get(px)
    canvas = px.reshape(UV_SIZE, UV_SIZE, 4)
    canvas[:, :, :3] *= 0.75
    draw_uv_faces(canvas, bpy.data.objects[UV_OBJECT])
    out = bpy.data.images.new("UVFigure", UV_SIZE, UV_SIZE)
    out.pixels.foreach_set(canvas.ravel())
    out.filepath_raw, out.file_format = figure(number), "PNG"
    out.save()
    print(f"drew {out.filepath_raw}")


def prop_figure(number: int) -> None:
    """Build the inventory gear as the engine does and render it in a studio.

    Args:
        number: The figure number to write.

    Returns:
        None.
    """
    bl.clear_scene()
    bp.build_item(bp.prop_materials())
    bl.bevel_all()
    bl.uv_all()
    br.studio((0.0, 0.0, 0.0), -0.375, 1.0)
    br.render(figure(number))


def main() -> None:
    """Build, export and render everything the week needs.

    The full stage is built first, so its materials keep their clean names
    (``floor``, not ``floor.001``) in the exported file.

    Returns:
        None.
    """
    IMG.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    build_stage("bevel")
    export_level()
    uv_figure(12)
    light_room()
    shot(9, WIDE)
    shot(11, CLOSE)
    for number, stage in ((6, "grey"), (7, "color"), (8, "pbr")):
        build_stage(stage)
        light_room()
        shot(number, WIDE)
    shot(10, CLOSE)
    prop_figure(13)


if __name__ == "__main__":
    main()
```

### Breaking Down `build_textured.py`

**The top of the file.**

```python
#!/usr/bin/env python3
r"""Build the textured level for Week 16 and render the week's figures.
...
"""
```

The first line is the **shebang**: it says this file is a Python 3 script. Then the module's docstring, which says what the script does and how to run it. The `r` in front makes it a **raw** string, so the backslash in the run command is kept as a backslash.

```python
from __future__ import annotations
```

Lets the type hints use newer, shorter forms such as `dict[str, ...]`. Every Python file in this book starts with it.

```python
import math
import sys
from pathlib import Path

import bpy
import numpy as np
```

The imports. `math` for π. `sys` for Python's module search path. `Path` for file paths. `bpy` is Blender itself. `numpy` is the number library, given the short name `np`.

```python
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
```

`HERE` is the folder this script is in: `WEEK016`. `HERE.parent` is the folder above it, and `/ "engine"` steps down into the engine. `sys.path` is the list of folders Python searches when you `import` something. `insert(0, ...)` puts the engine folder at the front of that list.

```python
import book_render as br  # noqa: E402 (needs the path line above first)
import build_level as bl  # noqa: E402
import build_props as bp  # noqa: E402
```

Now those three engine scripts can be imported as modules, with short names. `bl.build_materials` is the engine's own function, not a copy. The `# noqa: E402` comment tells a style checker not to complain that these imports are not at the very top. They cannot be: they need the line above them to run first.

At the bottom of each engine script is `if __name__ == "__main__": main()`. That test is true only when a script is run directly. When it is imported, the test is false, so importing `build_level` does **not** build the level. It only makes its functions available.

```python
IMG: Path = HERE / "img"
OUT: Path = HERE / "out"
```

Where the figures and the level go: both inside `WEEK016`. Nothing is written into `engine/`.

```python
WIDE: tuple[...] = ((-1.25, 1.5, 1.0), (-5.25, 0.75, 5.25))
CLOSE: tuple[...] = ((-3.375, 1.375, 3.5), (-4.0, 1.0, 4.0))
```

Two camera views, each a pair: where the camera stands and the point it looks at, in meters. `WIDE` stands 1.5 m up in room A and looks into the corner near X = -6, Z = 6. `CLOSE` stands beside the crate stack. (The type hints are shortened here; the full listing has them.)

```python
LAMPS: tuple[...] = (
    ((-2.0, 3.5, 3.0), 500.0, 1.5),
    ((-4.5, 2.5, 0.5), 200.0, 1.0),
)
```

Two lamps for the figures, each a position, a power in watts and a size in meters. These are **figure lamps only**. They light the pictures in this chapter. They are not exported and they are not the game's lighting.

```python
UV_OBJECT: str = "R0Crate-1.01.0Big"
UV_SIZE: int = 1024
UV_COLORS: tuple[...] = ((1.0, 0.25, 0.2), (0.2, 1.0, 0.35), (0.3, 0.6, 1.0))
```

The settings of Figure 12. `UV_OBJECT` is the name of the big crate in room A's corner. `build_furniture` named it from `f"R{r}Crate{sx}{sz}"` with `r = 0`, `sx = -1.0` and `sz = 1.0`, plus `"Big"`. `UV_SIZE` is the figure's size in pixels. `UV_COLORS` holds a red, a green and a blue, one for each axis a face can look along.

**`figure`.**

```python
def figure(number: int) -> str:
    return str(IMG / f"WEEK016-FIG{number:02d}.png")
```

Builds a figure's file name. In the f-string, `{number:02d}` prints the number as a whole number (`d`) at least 2 digits wide, padded with zeros. So 6 gives `WEEK016-FIG06.png`.

**`grey_materials`.**

```python
    mats = {}
    for key in bl.SURFACES:
        mats[key] = bpy.data.materials.new(key)
        mats[key].use_nodes = True
```

Looping over a dictionary gives its keys. For each of the eight surface keys, make a new material with nodes. Using the same eight keys matters: the builder functions ask for `mat["floor"]`, `mat["trim"]` and so on, and each must be there.

```python
        bsdf = mats[key].node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.5
    return mats
```

No pictures and no wires. Nothing is plugged into the sockets, so each uses its default value, and the code sets those: a mid grey (red, green, blue and alpha) and a middling roughness. This is the level as Week 15 left it, in Figure 6.

**`color_only`.**

```python
    for mat in mats.values():
        tree = mat.node_tree
        bsdf = tree.nodes["Principled BSDF"]
```

`mats.values()` gives the materials without their keys. For each, get its tree and its BSDF.

```python
        for name in ("Roughness", "Metallic", "Normal"):
            for link in list(bsdf.inputs[name].links):
                tree.links.remove(link)
```

For three of the four inputs, pull out every wire plugged into it. `list(...)` takes a copy of the list of wires first, because removing things from a list while you are walking it is a classic bug.

```python
        bsdf.inputs["Roughness"].default_value = 0.5
        bsdf.inputs["Metallic"].default_value = 0.0
```

With the wires gone, the sockets fall back to their default values. Set them to a middling roughness and no metal. The `Base Color` wire is left in. This is Figure 7.

**`build_geometry`.**

```python
    bl.build_shell(mat)
    bl.build_walls(mat)
    for i, (cx, cz, along_x) in enumerate(bl.DOORWAYS):
        bl.casing(i, cx, cz, along_x, mat["trim"])
    for r, (cx, cz) in enumerate(bl.ROOMS):
        bl.room_finish(r, cx, cz, mat)
    bl.build_furniture(mat)
    bl.check_coplanar()
```

Compare these eight lines with step 3 and step 4 of `build` above. They are the same calls in the same order, with `bl.` in front. The floor and ceiling, the walls, a casing for each of the four doorways, the finish of each of the four rooms, the crates and pedestals, and then the proof. `enumerate` gives each item with its number: 0, 1, 2, 3.

**`build_stage`.**

```python
    bl.clear_scene()
    mat = grey_materials() if stage == "grey" else bl.build_materials()
```

Empty the scene. Then choose the materials: the plain grey ones for the stage called `"grey"`, and the engine's real ones for every other stage.

```python
    if stage == "color":
        color_only(mat)
    build_geometry(mat)
```

For the `"color"` stage, unplug all but the colour. Then build the boxes with whichever materials were chosen.

```python
    if stage == "bevel":
        bl.bevel_all(bl.SQUARE)
    bl.uv_all()
```

Only the last stage bevels, and it passes `bl.SQUARE` so the shell stays square, just as the engine does. Every stage gets UVs. The order is the engine's: bevel, then UVs.

| Stage | Materials | Bevel | Figure |
| ----- | --------- | ----- | ------ |
| `grey` | Plain grey | No | 6 |
| `color` | Colour maps only | No | 7 |
| `pbr` | All four maps | No | 8 and 10 |
| `bevel` | All four maps | Yes | 9 and 11, and the exported file |

**`export_level`.**

```python
    out = OUT / "textured.glb"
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

The same export call you met in Week 13, with the same options as the engine's `export`. Only the destination differs.

| Option | Meaning |
| ------ | ------- |
| `filepath` | Where to write: `WEEK016/out/textured.glb` |
| `export_format="GLB"` | One binary file with the pictures packed inside |
| `export_yup=False` | Do not turn the axes. The level was built with Y up already. |
| `export_tangents=True` | Save the **tangents**: one more arrow at each corner that the game's shader will need to use the normal map. That is Week 18. |
| `export_normals=True` | Save the normals, including the weighted ones on the bevels |
| `export_texcoords=True` | Save the UVs. "Texture coordinates" is another name for them. |

**`add_lamp` and `light_room`.**

```python
    data = bpy.data.lights.new("FigureLamp", "AREA")
    data.shape, data.size, data.energy = "DISK", size, watts
```

A light in Blender is two things: the light's settings, and an object that puts those settings somewhere in the scene. The first line makes the settings for an **area light**, one that shines from a flat shape and so gives soft shadows. The second sets its shape to a disk, its diameter and its power.

```python
    lamp = bpy.data.objects.new("FigureLamp", data)
    lamp.location = location
    lamp.rotation_euler = (-math.pi / 2.0, 0.0, 0.0)
    bpy.context.scene.collection.objects.link(lamp)
```

Makes the object, puts it in place, and turns it. A new light shines along its own -Z. A quarter turn backward about X aims it along -Y, which is straight down in this project. The last line adds the object to the scene. An object that is not linked to a scene is not drawn.

```python
    br.set_world(0.05)
    for location, watts, size in LAMPS:
        add_lamp(location, watts, size)
```

`light_room` sets a very dim grey background with the render studio's `set_world`, then adds the two lamps of the `LAMPS` table.

**`shot`.**

```python
    br.add_camera(view[0], view[1])
    bpy.context.scene.camera.data.lens = 24.0
    br.render(figure(number))
```

`br.add_camera` places a camera at the first point of the view, aims it at the second with Y kept as up, and makes it the scene's camera. The second line gives it a 24 mm lens, which is a wide angle, so a whole corner fits in. `br.render` renders the scene to the figure's file.

**`draw_line`.**

```python
    steps = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 2
```

How many dots the line needs: its longer side in pixels, plus two to be safe. `a` and `b` are the line's ends as (column, row).

```python
    for i, t in enumerate(np.linspace(0.0, 1.0, steps)):
        if dashed and (i // 12) % 2:
            continue
```

`np.linspace(0.0, 1.0, steps)` gives `steps` evenly spaced numbers from 0 to 1. `t` is how far along the line this dot is. For a dashed line, `i // 12` is the dot's number divided by 12 with the remainder dropped, so it goes up by one every 12 dots. `% 2` is the remainder after dividing by 2: 0, then 1, then 0. So 12 dots are drawn, 12 are skipped by `continue`, and so on.

```python
        col, row = (a + (b - a) * t).astype(int)
        lo_r, lo_c = max(row - 1, 0), max(col - 1, 0)
        canvas[lo_r : row + 2, lo_c : col + 2, :3] = rgb
```

`a + (b - a) * t` is the point a fraction `t` of the way from `a` to `b`. `.astype(int)` rounds it down to a whole pixel. The last line paints a small square of three by three pixels round that point with the line's colour. The `max(..., 0)` keeps the square from running off the low edge of the picture.

**`draw_uv_faces`.**

```python
    mesh = obj.data
    uvs = mesh.uv_layers.active.data
    for poly in mesh.polygons:
        axis = max(range(3), key=lambda k: abs(poly.normal[k]))
```

The same opening as `uv_box`: the mesh, its UVs, each face, and the axis the face looks along. Here the axis is only used to pick a line colour.

```python
        pts = np.array([uvs[li].uv[:] for li in poly.loop_indices])
        pts = (pts - np.floor(pts.min(axis=0) + 1e-6)) * (UV_SIZE - 1)
```

The first line collects the face's UVs into a small table, one row for each corner. The second slides the face into the picture. The crate's UVs are far outside 0 to 1, because it stands several meters from the world's origin. `pts.min(axis=0)` is the face's lowest U and lowest V. `np.floor` rounds those down to whole numbers, and subtracting them moves the face a whole number of tiles, which changes nothing about what it shows. The tiny `1e-6` (one millionth) guards against a value like 1.9999999 that should have been 2. Then the UVs are scaled up to pixels.

```python
        for i in range(len(pts)):
            draw_line(canvas, pts[i], pts[(i + 1) % len(pts)], UV_COLORS[axis], axis == 2)
```

Draws the face's outline: a line from each corner to the next. `(i + 1) % len(pts)` wraps round, so the last corner joins back to the first. The last argument is `True` only for faces that look along Z, so those are the dashed ones.

**`uv_figure`.**

```python
    src = bpy.data.images.load(str(bl.tex_path("Planks020", "Color")), check_existing=True)
    px = np.empty(UV_SIZE * UV_SIZE * 4, dtype=np.float32)
    src.pixels.foreach_get(px)
```

Loads the crate's colour map with the engine's own `tex_path`, and copies its pixels into a numpy array. These are the same three moves as the start of `tint_material`.

```python
    canvas = px.reshape(UV_SIZE, UV_SIZE, 4)
    canvas[:, :, :3] *= 0.75
    draw_uv_faces(canvas, bpy.data.objects[UV_OBJECT])
```

Views the numbers as rows, columns and four channels. Darkens the colours to three quarters so the lines stand out. Then draws the crate's faces on top. `bpy.data.objects[UV_OBJECT]` looks the crate up by its name.

```python
    out = bpy.data.images.new("UVFigure", UV_SIZE, UV_SIZE)
    out.pixels.foreach_set(canvas.ravel())
    out.filepath_raw, out.file_format = figure(number), "PNG"
    out.save()
    print(f"drew {out.filepath_raw}")
```

Makes a new picture, copies the canvas into it, and saves it as a PNG. Again the same moves as the end of `tint_material`. You have now seen that pattern twice: get the pixels, change them with numpy, save a new picture.

**`prop_figure`.**

```python
    bl.clear_scene()
    bp.build_item(bp.prop_materials())
    bl.bevel_all()
    bl.uv_all()
```

Empty the scene, then build the gear exactly as `build_props.py` does: the prop materials, the gear itself, a bevel on everything (no `skip` this time), and the UVs.

```python
    br.studio((0.0, 0.0, 0.0), -0.375, 1.0)
    br.render(figure(number))
```

`br.studio` sets up a whole small photo studio round the origin: a grey background, a floor at Y = -0.375 m, three lamps and a camera 1 m back. Then render. This is Figure 13.

**`main`.**

```python
    IMG.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
```

Make the two output folders. `exist_ok=True` means "do not complain if it is already there".

```python
    build_stage("bevel")
    export_level()
    uv_figure(12)
```

The **full** stage is built first, exported at once, and used for the UV figure. Why first, when it is the last stage of the story? Because of the renaming you met in `material_key`. The first time the materials are made they get their clean names: `floor`, `trim`. Any later build in the same run gets `floor.001`. The exported file should have the clean names, so it is made first, before any lamp or camera is added.

```python
    light_room()
    shot(9, WIDE)
    shot(11, CLOSE)
```

Now add the figure lamps and take the two pictures of the finished stage.

```python
    for number, stage in ((6, "grey"), (7, "color"), (8, "pbr")):
        build_stage(stage)
        light_room()
        shot(number, WIDE)
```

The three earlier stages, each with its figure number. `build_stage` starts with `clear_scene`, which deletes the lamps and cameras along with the boxes, so `light_room` is called again each time.

```python
    shot(10, CLOSE)
    prop_figure(13)
```

When the loop ends, the scene still holds the `"pbr"` stage, so the close-up without bevels is taken from it. Then the gear.

```python
if __name__ == "__main__":
    main()
```

Run `main` when the script is run directly.

### The finished corner

![The corner of room A fully textured, with a reflective checker floor, dark metal trim and wooden crates with rounded edges.](img/WEEK016-FIG09.png)

**Figure 9.** The last stage: all four maps, and bevels. At this distance it is close to Figure 8, because a 1.6 cm bevel is small in a 12 m room. The difference is on the crates and along the top of the baseboard and the chair rail, where the edges are now soft. Figure 11 shows it close up.

Put Figures 6, 7, 8 and 9 side by side. Same boxes, same camera, same lamps. Everything that changed is surface.

---

## Part 10: The Same Steps by Hand in the Blender Window

The script is quick and gives the same result every time. You should also know where each step lives in Blender's window. Here is one wall trim piece, done by hand. Start from a file that holds one box, such as a baseboard 4 m long, 0.25 m tall and 0.0625 m thick.

> **Watch out:** Blender's window treats **Z** as up and this project treats **Y** as up, so a box typed with these sizes will look as if it lies on its back. That is correct, as you saw in Week 13.

### Step 1: a material and the Principled BSDF

1. Click the box to select it.
2. At the top of the window is a row of **workspace** tabs: Layout, Modeling, Sculpting and so on. Click **Shading**. The window splits: a 3D view on top showing materials, and a **Shader Editor** below it. The Shader Editor is where nodes live.
3. In the Shader Editor's header, click **New**. A material is made and two nodes appear: **Principled BSDF**, wired to **Material Output**.
4. Double-click the material's name in the header and type `trim`.

That is `bpy.data.materials.new("trim")` and `use_nodes = True`.

### Step 2: the base colour

1. With the mouse over the Shader Editor, press **Shift+A**. Choose **Texture > Image Texture**. Click to drop the node to the left of the Principled BSDF.
2. On the new node, click **Open**. Go to `engine/textures/MetalPlates004/` and choose `MetalPlates004_1K-JPG_Color.png`.
3. Drag from the node's yellow **Color** dot on its right side to the **Base Color** dot on the left of the Principled BSDF. A wire appears, and the box turns blue-grey in the view above.

That is the `color` node and its link in `make_material`.

### Step 3: roughness and metalness

1. **Shift+A > Texture > Image Texture** again. Open `MetalPlates004_1K-JPG_Roughness.png`.
2. On the node, find the **Color Space** menu. It says **sRGB**. Change it to **Non-Color**.
3. Drag from its **Color** dot to **Roughness** on the Principled BSDF.
4. Do the same once more with `MetalPlates004_1K-JPG_Metalness.png`: set **Non-Color**, and drag **Color** to **Metallic**.

That is `image_node(..., True)` twice, and `wire_metal`. For a set with no metalness picture, skip the node and type the number into the **Metallic** box on the Principled BSDF.

### Step 4: the normal map

1. **Shift+A > Texture > Image Texture**. Open `MetalPlates004_1K-JPG_NormalGL.png`. Set **Non-Color**.
2. **Shift+A > Vector > Normal Map**. Drop the node between the picture and the Principled BSDF.
3. Drag the picture's **Color** dot to the Normal Map node's **Color** dot.
4. Drag the Normal Map node's **Normal** dot to **Normal** on the Principled BSDF.

That is `wire_normal`. Your node tree now matches the diagram in Part 4.

### Step 5: a tint

To see a tint in Blender, press **Shift+A > Color > Mix**, set its type menu to **Color** and its blend menu to **Multiply**, set **Factor** to 1, and drop it on the wire between the Color picture and **Base Color**. Set the second colour to the tint.

> **Watch out:** this is the node that does **not** survive the export, as Part 5 explained. Use it to choose a tint by eye. Then delete it, and put the tint into the `SURFACES` table so `tint_material` bakes it into the pixels.

### Step 6: the UV Editing workspace

1. Click the **UV Editing** workspace tab at the top. The window splits again: a **UV Editor** on the left, showing the picture, and the 3D view on the right, in **Edit Mode**.
2. With the mouse over the 3D view, press **A** to select every face. The faces appear in the UV Editor as outlines laid over the picture.
3. Press **U**. A menu of ways to unwrap opens. Choose **Cube Projection**. This projects each face along its nearest axis, which is the idea of `uv_box`.
4. In the small panel that opens at the bottom left of the 3D view, find **Cube Size**. This is the size of the cube the texture is projected from. For a 2 m tile, set it to `2`.
5. In the UV Editor, press **A**, then **G** to move the outlines, **S** to scale them and **R** to turn them. Watch the texture slide on the box in the 3D view.

Scale the outlines up in the UV Editor and the texture gets **smaller** on the box, because the face now covers more of the picture. That is texel density, under your mouse.

> **Look deeper:** Cube Projection works from the object's own center, not from the world. So two boxes side by side will not line up their textures by themselves. Lining them up by hand, box after box, is slow and easy to get wrong. That is the real reason the level's UVs are written by `uv_box`.

### Step 7: Ctrl+B, the bevel tool

1. Click the **Layout** workspace tab. Select the box. Press **Tab** to enter Edit Mode.
2. Press **2** to switch to edge select. Press **A** to select every edge.
3. Press **Ctrl+B**. Move the mouse a little: the edges split into strips. Do not click yet.
4. Type `0.015625` for the width. Roll the mouse wheel up one notch to make **2 segments**. Press **Return**.
5. Press **Tab** to leave Edit Mode. Right-click the box and choose **Shade Smooth**.
6. In the **Properties** editor on the right, click the blue wrench (**Modifiers**). Choose **Add Modifier > Normals > Weighted Normal**.

Ctrl+B cuts the bevel into the mesh at once. The script does it another way, with a **Bevel modifier** (Add Modifier > Generate > Bevel, **Amount** `0.015625 m`, **Segments** `2`, **Limit Method** set to **Angle** at `40°`) and then makes it permanent. Both end at the same mesh. If you bevel after you unwrap, unwrap again: the new strips need UVs.

| By hand | In the script |
| ------- | ------------- |
| Shading workspace, New | `bpy.data.materials.new` and `use_nodes = True` |
| Shift+A, Texture, Image Texture, Open | `image_node` |
| Color Space: Non-Color | `image_node(..., True)` |
| Drag a wire between two dots | `tree.links.new(to, from)` |
| Shift+A, Vector, Normal Map | `wire_normal` |
| A Mix node set to Multiply | `tint_material`, which survives the export |
| UV Editing workspace, U, Cube Projection | `uv_box` |
| Ctrl+B, type the width, wheel for segments | `bevel_all` |

---

## Part 11: The Viewer in C

In Week 13 you wrote a small C program, the `viewer`. It loads a model file named on the command line and lets you walk round it. Here is this week's copy. The code is the same idea as Week 13's. What is new is the file you feed it, and what you now know about what is inside that file.

It has five files. `player.h` and `player.c` are unchanged copies of the engine's. The other three follow.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 16: a viewer that loads one model
 *       file and lets the player walk round it.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** @brief Everything the running viewer holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model level;    // The model loaded from the file named on the command line.
} Game;

/**
 * @brief Open the window, load the model and set the player at the start.
 * @param game The game to start.
 * @param path The glTF file to load, such as "out/textured.glb".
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
| The `/* ... */` block at the top | The file header every C file in this book carries: who wrote it, the file's name and its job. |
| `#ifndef GAME_H`, `#define GAME_H`, and `#endif` at the bottom | The header guard. If this file is included twice, the second copy is skipped. |
| `#include <raylib.h>` | Brings in raylib's types. This file needs `Model`. |
| `#include "player.h"` | Brings in the `Player` struct. |

```c
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model level;    // The model loaded from the file named on the command line.
} Game;
```

Everything the program holds, in one struct with two fields. `player` is the walker you wrote earlier. `level` is a raylib `Model`. A `Model` is raylib's name for a whole loaded 3D file: all of its meshes, all of its materials, and a list that says which material each mesh uses. Everything this week's Blender script made ends up inside that one field.

```c
void game_start(Game *game, const char *path);
void game_run(Game *game);
void game_stop(Game *game);
```

The three public functions, each with its comment above it. `game_start` takes a second parameter: `path`, the name of the file to load. `const char *` is a string that the function promises not to change.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 16: a viewer that loads one model
 *       file and lets the player walk round it.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 16: Viewer");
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
 * @brief Turn and walk the player.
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
 * @brief Draw the whole 3D scene: the loaded model, where Blender put it.
 * @param game The game to draw.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    DrawModel(game->level, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    EndMode3D();
}

/**
 * @brief Draw the screen overlay: the one-line controls hint.
 * @return Nothing.
 */
static void game_hud(void)
{
    DrawText("Mouse aim, WASD move, Esc to quit", 20, 20, 18, GRAY);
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

void game_start(Game *game, const char *path)
{
    game_open_window();
    game->level = LoadModel(path);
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
    UnloadModel(game->level);
    CloseWindow();
}
```

### Breaking Down `game.c`

```c
#include "game.h"
```

The file's own header first. This file needs no other header: `game.h` already brings in raylib and the player.

**`game_open_window`.**

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT);
```

Must be called before the window is opened. It asks for **MSAA**, multisample anti-aliasing, at four samples for each pixel. That smooths the jagged steps along slanted edges.

```c
    InitWindow(1600, 900, "C From Zero - Week 16: Viewer");
    SetTargetFPS(60);
    DisableCursor();
```

Opens a window 1600 pixels wide and 900 tall, with a title. Asks raylib to hold a steady 60 frames a second. Hides the mouse pointer and locks it to the window, so moving the mouse turns the player without the pointer ever reaching the edge of the screen.

**`game_reset`.**

```c
    player_init(&game->player);
```

Puts the player at the start: the center of room A, eyes 1.7 m up, facing along negative Z. `game->player` is the player field of the struct that `game` points at, and `&` takes its address, because `player_init` wants a pointer.

**`game_move`.**

```c
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
```

Turn with the mouse or the arrow keys, then walk with W, A, S and D. `dt` is the time since the last frame, in seconds, so that speed is the same on a fast Mac and a slow one. Notice what is **not** here: nothing stops the player at a wall. You can walk straight through everything. Collision comes in a later week.

**`game_update`.**

```c
    game_move(game, dt);
```

Everything that changes in one frame. This week that is only the player moving. The function is kept, short as it is, because every later week adds a line to it.

**`game_draw_world`.**

```c
    BeginMode3D(camera);
```

Tells raylib to draw in 3D from now on, as seen through this camera.

```c
    DrawModel(game->level, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
```

Draws the whole model. The four arguments are: the model, where to put its origin, how much to scale it, and a tint.

| Argument | Value | Meaning |
| -------- | ----- | ------- |
| The model | `game->level` | All 194 meshes of the level |
| Position | `(Vector3){ 0.0f, 0.0f, 0.0f }` | The world's origin. The level was built in world meters in Blender, so it is not moved. |
| Scale | `1.0f` | True size |
| Tint | `WHITE` | Multiply every colour by white, which changes nothing. It is the same idea as a tint of (1, 1, 1) in `SURFACES`. |

`(Vector3){ ... }` is a **compound literal**: a way to write a struct value on the spot without declaring a variable for it.

This one line is where the two halves of the week meet. For every mesh, raylib looks up its material, takes that material's base colour picture, and uses each corner's U and V to find the right texel for every pixel it fills.

```c
    EndMode3D();
```

Back to flat, 2D drawing, for the text.

**`game_hud`.**

```c
    DrawText("Mouse aim, WASD move, Esc to quit", 20, 20, 18, GRAY);
```

One line of text, 20 pixels in from the left and 20 down from the top, 18 pixels tall, in grey.

**`game_draw`.**

```c
    Camera3D camera = player_camera(&game->player);
```

Builds this frame's camera from where the player stands and the way they face.

```c
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
```

Starts the frame, and fills the window with a colour that is nearly black with a touch of blue. The four numbers are red, green, blue and alpha, each from 0 to 255.

```c
    game_draw_world(game, camera);
    game_hud();
    EndDrawing();
```

The 3D scene first, then the text over it, then the finished frame is shown. `EndDrawing` is also where raylib waits, if it must, to hold 60 frames a second.

**`game_frame`.**

```c
    game_update(game, GetFrameTime());
    game_draw(game);
```

One whole frame: move things, then draw them. `GetFrameTime()` is the `dt`.

**`game_start`.**

```c
    game_open_window();
    game->level = LoadModel(path);
    game_reset(game);
```

The order matters. The window comes first, because loading a model sends its pictures to the graphics card, and there is no graphics card to talk to until a window is open. Then `LoadModel` reads the `.glb`: it unpacks every mesh, with its positions, normals and UVs, and every picture inside the file. Then the player is put at the start.

**`game_run`.**

```c
    while (!WindowShouldClose()) {
        game_frame(game);
    }
```

The game loop. `WindowShouldClose()` becomes true when you press Esc or click the window's close button. `!` means "not". So: as long as the window should not close, run another frame.

**`game_stop`.**

```c
    UnloadModel(game->level);
    CloseWindow();
```

Give back what was taken, in the opposite order: the model first, with all its meshes and pictures, then the window.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 16 viewer: take the name of a model file from
 *       the command line, open the game, run frames, then clean up.
 * Created: 2026-12-30
 */

#include "game.h"

#include <stdio.h>

/**
 * @brief Say how to start the viewer when no model file was named.
 * @param name The name the program was started with.
 * @return One, the exit code for "something went wrong".
 */
static int main_usage(const char *name)
{
    printf("usage: %s model.glb\n", name);
    return 1;
}

/**
 * @brief Program entry point for the Week 16 viewer: walk round one model.
 * @param argc How many words were on the command line.
 * @param argv The words; argv[1] is the model file to load.
 * @return Zero when the program ends well, one if no file was named.
 */
int main(int argc, char *argv[])
{
    Game game;
    if (argc < 2) return main_usage(argv[0]);
    game_start(&game, argv[1]);
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

### Breaking Down `main.c`

```c
#include "game.h"

#include <stdio.h>
```

The game's header, a blank line, then the system header for `printf`.

```c
static int main_usage(const char *name)
{
    printf("usage: %s model.glb\n", name);
    return 1;
}
```

A small helper for the case when you forget to name a file. It prints one line that shows how to run the program, and returns 1. `%s` is replaced by the string `name`. Keeping this in its own function keeps `main` inside the eight-line rule.

```c
int main(int argc, char *argv[])
```

This `main` takes the command line. `argc` is the count of words you typed. `argv` is the words themselves, as an array of strings. `argv[0]` is the program's own name, and `argv[1]` is the first word after it.

| You type | `argc` | `argv[0]` | `argv[1]` |
| -------- | ------ | --------- | --------- |
| `./viewer` | 1 | `./viewer` | (nothing) |
| `./viewer out/textured.glb` | 2 | `./viewer` | `out/textured.glb` |

```c
    Game game;
    if (argc < 2) return main_usage(argv[0]);
```

The one variable that holds the whole program. Then a check: if fewer than two words were typed, there is no file name. Print the usage line and end with the 1 that `main_usage` returns. Without this check, `argv[1]` would be an empty pointer and `LoadModel` would be handed nothing.

```c
    game_start(&game, argv[1]);
    game_run(&game);
    game_stop(&game);
    return 0;
```

Start with the file that was named, run until the window closes, stop, and return 0 for success.

> **Look deeper:** the game weeks later in the book start `main` by changing into the `engine` folder to find the game's assets. The viewer does not. It loads whatever path you give it, measured from the folder you are standing in. That is what makes it a tool: point it at any `.glb`.

---

## Part 12: The Build Files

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

# Every C file of the game as it stands this week
SOURCES := main.c game.c player.c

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
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | The compiler's switches: use the C17 standard, turn on every warning, and look for headers such as `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs for windows, input, sound and graphics. The `\` at the end of the first line joins it to the next. |
| `SOURCES := main.c game.c player.c` | Every C file of the week. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `viewer`. |
| `$(PROGRAM): $(SOURCES)` | `viewer` depends on the three C files. If any is newer than `viewer`, rebuild. |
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
# Build the program of this week: the model viewer.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, viewer.
# Give the word run to view the textured level after the build.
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
SOURCES="main.c game.c player.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o viewer
echo "Built: viewer"

# View the textured level if asked to
if [ "${1:-}" = "run" ]; then
    ./viewer out/textured.glb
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
| `if [ "${1:-}" = "run" ]; then ./viewer out/textured.glb; fi` | If you typed `./build.sh run`, open the textured level in the viewer after building it. `${1:-}` is the first word after the script's name, or nothing if there was none. |

---

## Part 13: Build and Run It

### Build the textured level

From the `WEEK016` folder, run the Blender script headless, with no window:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_textured.py
```

It takes several minutes, nearly all of it spent rendering the figures.

> **Stop and predict:** the script builds the level four times. `clear_scene` empties the list of boxes each time. How many times will the line that starts `coplanar check:` be printed, and will the number of boxes ever differ?

Blender prints hundreds of lines of its own. Among them are these, from the script:

```
coplanar check: 194 boxes, 0 visible coplanar pairs
wrote .../CFZME/WEEK016/out/textured.glb
drew .../CFZME/WEEK016/img/WEEK016-FIG12.png
rendered .../CFZME/WEEK016/img/WEEK016-FIG09.png
rendered .../CFZME/WEEK016/img/WEEK016-FIG11.png
coplanar check: 194 boxes, 0 visible coplanar pairs
rendered .../CFZME/WEEK016/img/WEEK016-FIG06.png
coplanar check: 194 boxes, 0 visible coplanar pairs
rendered .../CFZME/WEEK016/img/WEEK016-FIG07.png
coplanar check: 194 boxes, 0 visible coplanar pairs
rendered .../CFZME/WEEK016/img/WEEK016-FIG08.png
rendered .../CFZME/WEEK016/img/WEEK016-FIG10.png
rendered .../CFZME/WEEK016/img/WEEK016-FIG13.png
```

(The start of each path is different on every Mac, so it is cut here to `...`. Blender may not print the lines in exactly this order, because it holds some of them back before showing them.)

| Line | What it proves |
| ---- | -------------- |
| `coplanar check: 194 boxes, 0 ...`, four times | Four builds, one for each stage, and the same 194 boxes every time. Materials and bevels do not change how many boxes there are. |
| `wrote .../out/textured.glb` | The level was exported into this week's folder, not into `engine/`. |
| `drew ... FIG12.png` | The UV figure was drawn. |
| `rendered ...`, seven times | The seven rendered figures. |

You will also see the `DeprecationWarning` about `use_nodes` from Part 4. It is harmless.

The file `out/textured.glb` is about 25 MB. Nearly all of that is the texture pictures, which are packed inside the file.

### Build the viewer

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c player.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o viewer
```

First run it with no file name:

```
./viewer
```

```
usage: ./viewer model.glb
```

No window opens. `main_usage` printed its line and `main` returned 1.

### Run it

```
./viewer out/textured.glb
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

raylib prints a long log as it loads. Here are the lines that matter:

```
INFO: FILEIO: [out/textured.glb] File loaded successfully
INFO: MODEL: [out/textured.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 194
INFO:     > Materials count: 8 (+1 default)
```

| Line | What it proves |
| ---- | -------------- |
| `File loaded successfully` | The path on the command line reached `LoadModel`, and the file was found. |
| `Meshes count: 194` | One mesh for each box. 194 boxes in Blender became 194 meshes in C. |
| `Materials count: 8 (+1 default)` | The eight entries of `SURFACES`. raylib always adds one plain material of its own in front, which this level does not use. |

After those come many lines that begin `INFO: TEXTURE:`, one for each picture that was unpacked from the file and sent to the graphics card.

Now walk. **W** goes forward, the mouse turns. Walk up to a wall and keep going: you pass straight through, because nothing in this program knows what a wall is yet.

---

## Part 14: Watch It Run

These three pictures were taken from this week's `viewer`, loading this week's `out/textured.glb`.

![The view across room A in the viewer: checker floor, plaster walls, wooden crates on each side, a doorway ahead and a pedestal in front.](img/WEEK016-FIG14.png)

**Figure 14.** The first frame, standing in the middle of room A. Look for:

- **The floor.** The marble checker runs away from you, and a column of squares is centered exactly under you. That is the 0.25 m shift in `UV_LAYOUT`. Count from the center to the left and to the right: the pattern is a mirror image.
- **The pedestal** straight ahead, and through the open doorway beyond it, the floor of room B. The checker carries on through the doorway without a break, because it is one slab with world-projected UVs.
- **The crate stacks** at the left and right edges, with planks lying flat on one face and standing up on the next.
- **The trim.** The baseboard, chair rail, crown, beams and door casing are all a flat pale blue-grey. You can see the grid of small plates on them.

![The corner of room A in the viewer: the same corner as the Blender renders, but evenly bright with no shadows.](img/WEEK016-FIG15.png)

**Figure 15.** The same corner as Figures 6 to 9, seen in the viewer. Now be honest about what you see. Compare it with Figure 9, which is the same level rendered in Blender:

| | Blender, Figure 9 | The viewer, Figure 15 |
| --- | --- | --- |
| The floor | Polished. The black squares shine with reflections. | Flat. No reflection at all. |
| The trim | Dark, glossy metal | Flat pale blue-grey |
| The crate | Each plank has shading in its gaps | The planks are a flat picture |
| Brightness | Changes gently across each surface, as it does under a real lamp | Exactly the same everywhere. No shadow, no bright side, no dark side. |
| The two walls | Lit by the lamps | Two flat pale sheets. Only the pilaster shows where the corner is. |

![A close view of the crate stack in the viewer. The wood is evenly bright on every face.](img/WEEK016-FIG16.png)

**Figure 16.** The crate stack close up, from above. Look for:

- The top of each crate and its sides are **equally bright**. In a real room the top would catch the lamp and one side would be in shade. Here the only thing that tells the faces apart is the direction of the planks.
- The rounded edges are in the mesh. You paid 108 triangles a box for them. But you can hardly see them, because a bevel only shows when it catches a highlight, and there is no light to catch.

### Why does it look flat?

Because the viewer has no lighting. raylib's default way of drawing does one thing for each pixel: it looks up the **base colour** texel and puts it on the screen. That is all. It never asks where a lamp is. It never reads the roughness map, the metalness map or the normal map. Drawing a surface in its own colour with no lighting is called **unlit** drawing.

```
   what this week's files hold                 what the viewer uses

   base colour map      ------------------>   yes
   roughness map        ------------------>   loaded, never read
   metalness map        ------------------>   loaded, never read
   normal map           ------------------>   loaded, never read
   normals and tangents ------------------>   loaded, never read
   UVs                  ------------------>   yes
```

This is also why the trim is pale blue-grey. Remember the warning in Part 2: a metal has no colour of its own, only reflections. With nothing to reflect, the viewer shows the raw base colour picture, the one in Figure 4.

Nothing is wrong with your level. Three of the four maps are sitting in the file, waiting. Two things are missing, and they are the next two weeks:

1. **Light.** Week 17 puts a lamp in every room and bakes its light and shadows into one picture, the lightmap.
2. **A shader.** Week 18 writes the small program that runs on the graphics card and finally uses all four maps, with the light.

---

## Your Turn

**1. Easy: read a file name.** Without running anything, write down the full path that `tex_path("Concrete044C", "Roughness")` returns, starting from `engine/`. Then check that the file is really there.

**2. Easy: what does each stage skip?** Open `build_textured.py` and find `color_only`. Change the tuple `("Roughness", "Metallic", "Normal")` to `("Normal",)` and run the script again. Look at the new Figure 7. Which of the differences between Figure 7 and Figure 8 is now gone, and which is left? Put the tuple back.

**3. Medium: a new look for the walls.** `engine/textures/` holds sets the level does not use, such as `Bricks066`. You may not edit the engine, but you can change a table from your own script. In `build_stage`, just before `bl.build_materials()` is called, add the line `bl.SURFACES["wall"] = ("Bricks066", 0.0, (1.0, 1.0, 1.0))`. Run the script and look at Figure 9. Then open `out/textured.glb` in the viewer.

**4. Medium: do the UV sum.** Room D's center is at X = 12.5, Z = 0. Use the last line of `uv_box`, with the floor's tile of 3.0 and shift of 0.25, to work out U at X = 12.5. One marble square is 1/6 wide in U. Show that X = 12.5 is the middle of a square.

**5. Medium: big bevels.** In `build_stage`, change `bl.bevel_all(bl.SQUARE)` to `bl.bevel_all(bl.SQUARE, 0.0625)`. That is a bevel of 1/16 m, four times as wide. Run the script and compare Figure 11 with the old one. Is bigger better? Then try `bl.bevel_all()` with no arguments, so the walls are bevelled too, and walk round the result in the viewer. Find a place where two wall boxes meet. What do you see?

**6. Hard: count the meshes.** Add a function `game_hud_count` to `game.c` that draws a second line of text under the first: `Meshes: N, Materials: M`, using `game->level.meshCount` and `game->level.materialCount`. Use raylib's `TextFormat`, which works like `printf` but hands the text back. You will need to pass the game to `game_hud`. Keep every function to eight lines.

**7. Game: your own surface.** Download a CC0 set from ambientCG that is not in the repo, following Part 3. Put it in `engine/textures/` in its own folder, as PNG files. Use the trick from exercise 3 to put it on the crates. Add the set's name to a credits note of your own. Then explain to a friend what CC0 lets you do with it.

---

## Review

1. What is the difference between a mesh and a material?
2. Name the four PBR maps and say in one sentence what each does to light.
3. Why is `"Non-Color"` set on the roughness, metalness and normal pictures but not on the colour picture?
4. `Tiles074` has no metalness map. What does `wire_metal` do for it, and how does it know?
5. Why does `tint_material` multiply the pixels of a picture, when Blender has a node that can multiply a picture by a colour?
6. What are U and V, and why do they run from 0 to 1 and not from 0 to 1024?
7. What is texel density, and what is the rule about it?
8. Why is the floor's tile 3 m with a shift of 0.25 m, when every other surface uses 2 m and no shift?
9. Why does `bevel_all` skip the floor, the walls and the ceiling?
10. In the viewer, the trim is pale blue-grey and the crates have no shadows. Why, and which two weeks fix it?

The answers are at the end of the book.

---

## Key Takeaways

1. A mesh is shape. A material is surface. The same 194 boxes look like nothing in grey and like a room once they have surfaces.
2. A PBR material is four things: base colour, roughness, metalness and a normal map. Each can be one value or a picture.
3. Colour pictures are for the eye and are stored in sRGB. Roughness, metalness and normal pictures are data and must be read as Non-Color.
4. Use only assets whose license you have read. CC0 lets you do anything. Credit the maker anyway.
5. Small functions with tables beat copied code. The level and the props both call `make_material`; only `SURFACES` and `PROP_SETS` differ.
6. A file format only carries what it understands. A multiply node does not survive the glTF export, so `tint_material` bakes the tint into the pixels.
7. A UV map gives each corner of each face a place in the picture. Keep the UVs in proportion to the real face, and keep the texel density the same everywhere.
8. World projection, meters divided by the tile size, gives no stretch, one texel density, and textures that line up across neighbouring boxes.
9. A shift of a quarter of a meter centers a marble square on every room, so every room is its own mirror image.
10. Real edges are never razor sharp. A 1/64 m bevel with weighted normals catches a highlight on every edge, and it costs triangles, so bevel only what is seen.
11. Order matters: materials, boxes, the coplanar proof, bevels, then UVs.
12. Without lighting, only the base colour reaches the screen. The level is ready for light, and that is next week.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Alpha** | The fourth number of a texel, after red, green and blue: how solid it is. |
| **ambientCG** | A website that gives away PBR texture sets under CC0. |
| **Area light** | A light that shines from a flat shape and gives soft shadows. |
| **Base colour** | The colour of a surface with no light or shadow in it. |
| **Bevel** | A narrow strip of faces in place of a sharp edge; also, to cut one. |
| **Butt** | To meet end to end with flush faces, as two wall boxes do. |
| **CC0** | Creative Commons Zero: a public-domain dedication. Use the work for anything, with no credit required. |
| **Colour space** | The rule for turning the numbers stored in a picture into amounts of light. |
| **Compound literal** | In C, a struct value written on the spot, such as `(Vector3){ 0, 0, 0 }`. |
| **Conditional expression** | Python's `a if test else b`: gives `a` if the test is true, and `b` if not. |
| **Default value** | The value a parameter or a node socket uses when nothing else is given. |
| **Dependency graph (depsgraph)** | The part of Blender that works out what each object looks like after its modifiers. |
| **Deprecation warning** | A message that a feature still works but will be removed one day. |
| **Dictionary** | A Python table that looks values up by a key. |
| **f-string** | A Python string with an `f` in front, in which `{name}` is replaced by a value. |
| **glTF / .glb** | The file format the level is exported to. A `.glb` is one binary file with the pictures packed inside. |
| **Highlight** | The bright spot where a surface bounces a lamp straight at your eye. |
| **Key** | The name a dictionary looks a value up by. |
| **Lambda** | A tiny Python function with no name. |
| **Link** | A wire from one node's output socket to another node's input socket. |
| **List comprehension** | A list built by a loop written inside square brackets. |
| **Loop (Blender)** | One corner of one face. UVs are stored for each loop. |
| **Map** | A picture that holds one value of a material for every texel. |
| **Material** | A description of the surface of a mesh: its colour, shine, metal and bumps. |
| **Mesh** | The shape of an object: its corners, edges and faces. |
| **Metalness** | Whether a surface is metal (1) or not (0). |
| **Modifier** | A step Blender applies to a mesh without changing the mesh itself. |
| **MSAA** | Multisample anti-aliasing: smoothing of jagged edges. |
| **Node** | One box in a material's graph. It takes values in, does one job, and gives values out. |
| **Node tree** | All the nodes and links of one material. |
| **Non-Color** | The colour space setting that tells Blender to use a picture's numbers as they are. |
| **Normal** | An arrow that sticks straight out of a surface and says which way it faces. |
| **Normal map** | A picture that stores a normal for every texel, so a flat face is lit as if it had bumps. |
| **numpy** | A Python library for arithmetic on huge arrays of numbers. |
| **PBR** | Physically based rendering: describing a surface by things you could measure on a real one. |
| **Polygon** | Blender's word for a face. |
| **Principled BSDF** | Blender's one PBR material node. |
| **Prop** | An object placed in the level that is not part of the walls and floor. |
| **Radian** | The unit Blender measures angles in. 180 degrees is π radians. |
| **Render** | To work out a picture of a 3D scene. |
| **Roughness** | How much a surface scatters the light that bounces off it, from 0 (mirror) to 1 (chalk). |
| **Shade smooth** | To blend the light across faces by averaging the normals at each corner. |
| **Shift** | A distance the UVs are slid by before they are divided by the tile size. |
| **Slice** | A part of an array picked out with colons, such as `px[:, :3]`. |
| **Socket** | A dot on a node where a link plugs in. |
| **sRGB** | The bent scale that colour pictures are stored in. |
| **Tangent** | One more arrow at each corner, which a shader needs to use a normal map. |
| **Texel** | One point of a texture. |
| **Texel density** | How many texels cover one meter of surface. |
| **Texture** | A picture that is wrapped onto a mesh. |
| **Texture set** | A group of maps made together for one surface. |
| **Tiling texture** | A texture whose opposite edges match, so copies sit side by side with no seam. |
| **Tint** | A colour that another colour is multiplied by. |
| **U and V** | The across and up directions of a texture, each running from 0 to 1. |
| **Unlit** | Drawn in the surface's own colour, with no lighting. |
| **Unpack** | To split a tuple into separate names in one step. |
| **Unwrapping** | Working out the UVs of a mesh. |
| **UV island** | One flat piece of an unwrapped mesh. |
| **UV layer** | One of the UV maps a mesh holds. |
| **UV map** | The (U, V) pair of every corner of every face: where the mesh sits on the picture. |
| **Weighted normal** | A corner normal averaged by the area of the faces round it, so big flat faces stay flat. |
| **Workspace** | One of Blender's saved window layouts, such as Shading or UV Editing. |
| **World matrix** | The maths that turns a position measured from an object's center into a position in the world. |
| **World projection** | Taking UVs straight from world positions, along the axis a face looks along. |

---

Next: [Week 16a — Every Line and Every Step in LLDB](WEEK016a.md).
