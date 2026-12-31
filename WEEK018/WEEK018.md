# Week 18: The Level in C: Loading the World and Writing a Shader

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

- Say what is inside `level.glb` and `lightmap.png`, and what raylib turns them into: a `Model` with meshes, materials and material maps
- Explain what a **shader** is, and what the graphics card does once per **vertex** and once per **pixel**
- Read **GLSL**, the small C-like language shaders are written in
- Read the level's vertex shader `level.vs` and fragment shader `level.fs`, every line
- Explain the two lighting paths of the game: the **baked** path for the level and the **dynamic** four-lamp path for moving things
- Explain how raylib ties a texture in a material to a name in a shader, and why the lightmap rides in the EMISSION slot
- Read every line of the real `world` module that loads, sharpens and draws the level
- Walk through your lit, textured level in first person (and, for one more week, straight through its walls)

This week belongs to **Chapter 18: Loading the level** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 17

Last week you baked the level's light in Blender.

- Lighting a room properly is slow. The light leaves a lamp, hits a wall, bounces to the floor, bounces again. Blender's Cycles renderer follows millions of such paths. A game cannot do that sixty times a second.
- So you did it **once**, ahead of time, and saved the answer in a picture. That is **baking**. The picture is the **lightmap**: `engine/assets/lightmap.png`, 4096 pixels wide and 4096 tall.
- Every surface of the level owns its own small patch of that picture. A second set of texture coordinates, the **lightmap UVs**, says which patch. It is stored in the `.glb` file as `TEXCOORD_1`. The first set, `TEXCOORD_0`, still tiles the colour textures.
- Baked light can be brighter than 1.0, but a PNG can only hold 0.0 to 1.0. So `save_light` divided every value by `LIGHT_RANGE`, which is 4.0, before saving.

```
   in Blender (Week 17)                         in the game (this week)

   baked light  0.0 ........ 4.0                 lightmap.png  0.0 ... 1.0
        |                                              |
        |   divide by LIGHT_RANGE (4.0)                |   multiply by LIGHT_RANGE (4.0)
        v                                              v
   lightmap.png 0.0 ........ 1.0                 light again   0.0 ........ 4.0
```

Until now you have looked at the level in a plain `viewer` with raylib's default shading. It showed the colours but ignored the lightmap, the normal maps and the roughness maps completely. This week you write the code that uses all of them. The right-hand half of the diagram above is one line of this week's shader.

---

## Part 1: What Is in the Two Files

### What does the game load?

Two files, both built by `engine/build_level.py`:

| File | What it holds | Built in |
| ---- | ------------- | -------- |
| `engine/assets/level.glb` | The shape of the whole level, eight materials, and their texture pictures | Weeks 13 to 16 |
| `engine/assets/lightmap.png` | The baked light for every surface | Week 17 |

### What is in a vertex?

A **mesh** is a list of triangles. Each corner of a triangle is a **vertex** (the plural is **vertices**). A vertex is more than a point. In `level.glb` every vertex carries five things. Each one is called a **vertex attribute**:

| glTF name | What it is | Size | Used for |
| --------- | ---------- | ---- | -------- |
| `POSITION` | Where the corner is, in meters | 3 numbers | Putting it on the screen |
| `NORMAL` | The direction the surface faces | 3 numbers | Lighting |
| `TEXCOORD_0` | The tiling UVs | 2 numbers | Looking up colour, normal and roughness pictures |
| `TEXCOORD_1` | The lightmap UVs | 2 numbers | Looking up the baked light |
| `TANGENT` | A direction that lies along the surface | 4 numbers | Normal maps |

A **normal** is an arrow of length one that sticks straight out of a surface. A floor's normal points up. A **tangent** is an arrow of length one that lies flat in the surface, pointing the way the texture's U coordinate grows. You will see what both are for in Part 5.

### What does raylib make of it?

`LoadModel` reads the `.glb` and fills a raylib `Model`:

```
   +------------------------------ Model -------------------------------+
   |                                                                    |
   |  meshes[0] ... meshes[7]        one mesh for each material:        |
   |     vertices, normals,          trim, floor, ceiling, wall,        |
   |     texcoords, texcoords2,      wainscot, stone, lamp, crate       |
   |     tangents                                                       |
   |                                                                    |
   |  materials[0] ... materials[8]  eight from the file, one default   |
   |     shader                      the program that draws it          |
   |     maps[0] ... maps[11]        twelve slots for pictures          |
   |                                                                    |
   |  meshMaterial[]                 which material each mesh uses      |
   +--------------------------------------------------------------------+
```

A **material** describes what a surface is made of. In raylib a material is a shader plus twelve **material maps**. A material map is one slot that can hold one texture picture. The slots have fixed names. These are the first six:

| Slot number | raylib name | What the level puts there |
| ----------- | ----------- | ------------------------- |
| 0 | `MATERIAL_MAP_ALBEDO` | The colour picture |
| 1 | `MATERIAL_MAP_METALNESS` | The metalness picture |
| 2 | `MATERIAL_MAP_NORMAL` | The normal map |
| 3 | `MATERIAL_MAP_ROUGHNESS` | The roughness picture |
| 4 | `MATERIAL_MAP_OCCLUSION` | Nothing |
| 5 | `MATERIAL_MAP_EMISSION` | **The lightmap** (you put it there this week) |

**Albedo** is the plain colour of a surface with no light or shadow on it. **Roughness** says how rough or polished a surface is, from 0.0 (a mirror) to 1.0 (chalk). **Metalness** says whether it is a metal, from 0.0 (no) to 1.0 (yes). A **normal map** is a picture whose colours are really directions; it fakes small bumps, such as rivets and the grain of wood, on a surface that is truly flat. Describing a surface with these pictures is called **PBR**, physically based rendering. You met all of them as Blender nodes in Week 16.

> **Look deeper:** the file says it has one mesh, and the log will print `Meshes count: 1`. But that one mesh has eight parts, one per material, and raylib makes a separate `Mesh` from each part. So `Model.meshCount` is 8. You will read that number in LLDB in Week 18a.

---

## Part 2: What a Shader Is

### Who draws the picture?

Your Mac has two processors. The **CPU** runs your C program. The **GPU**, the graphics processor, draws. The GPU is not clever, but it is wide: it can do the same small sum for millions of pixels at once.

A **shader** is a small program that runs on the GPU. Your C program does not draw triangles itself. It hands the GPU three things: the vertices, the textures, and a shader. The GPU does the rest.

### The two shaders

Drawing a mesh takes two shaders, and they run at very different rates.

```
   vertices            VERTEX SHADER             the GPU's own work           FRAGMENT SHADER
   (from the .glb)     runs once per VERTEX      (you do not write it)        runs once per PIXEL

   +-----------+       +-----------------+       +--------------------+       +------------------+
   | position  |       | Where on the    |       | Join the corners   |       | What colour is   |
   | normal    | ----> | screen is this  | ----> | into triangles.    | ----> | this one pixel?  |
   | uv, uv2   |       | corner?         |       | Find every pixel   |       |                  |
   | tangent   |       |                 |       | each one covers.   |       |                  |
   +-----------+       +-----------------+       | Blend the corner   |       +------------------+
                                                 | values across it.  |                |
                                                 +--------------------+                v
                                                                                   the screen
```

| | Vertex shader | Fragment shader |
| - | ------------- | --------------- |
| File | `engine/shaders/level.vs` | `engine/shaders/level.fs` |
| Runs once for each | Vertex | Pixel that a triangle covers |
| Its one required job | Say where the vertex lands on the screen | Say what colour the pixel is |
| How often, each frame | Many thousands of times | About a million and a half times (1600 × 900 pixels, and more where surfaces overlap) |

A **fragment** is one pixel of one triangle. "Fragment shader" and "pixel shader" mean the same thing.

The step in the middle is called **rasterizing**: turning a triangle into the list of pixels it covers. The GPU does that itself.

### What does "blend across" mean?

The vertex shader produces values only at the three corners of a triangle. The fragment shader needs a value at every pixel inside. The GPU fills the gap by **interpolating**: mixing the three corner values in proportion to how close the pixel is to each corner.

```
        corner A: uv = (0, 0)
              /\
             /  \
            / .P \          P is halfway down the left edge
           /      \         and a little way in.
          /________\        The GPU gives P a uv that is
   corner B         corner C     a weighted mix of A's, B's and C's.
   uv = (0, 1)      uv = (1, 1)
```

So a vertex shader can hand any value it likes to the fragment shader, and the fragment shader receives it smoothly blended. Such a value is called a **varying**, because it varies across the triangle.

> **Stop and predict:** the floor of one room is two big triangles. Its four corners have four UVs. How does every one of the thousands of floor pixels know which bit of the checker texture to show?

By interpolation. The vertex shader passes each corner's UV along. The GPU blends them, and each pixel receives its own UV.

---

## Part 3: GLSL in Ten Minutes

### What is GLSL?

**GLSL** is the OpenGL Shading Language. It looks like C on purpose: it has `float`, `int`, `if`, `for`, functions, `{` and `}` and `;`. If you can read the C of the last seventeen weeks you can read GLSL. It adds a few things C does not have.

### Vector and matrix types

Graphics is full of groups of two, three and four numbers, so GLSL has types for them built in.

| Type | What it holds | Example |
| ---- | ------------- | ------- |
| `float` | One number | `float rough = 0.5;` |
| `int` | One whole number | `int baked;` |
| `vec2` | Two floats | A UV coordinate |
| `vec3` | Three floats | A position, a direction, or a colour (red, green, blue) |
| `vec4` | Four floats | A colour with alpha, or a position with a fourth number |
| `mat3`, `mat4` | A 3 × 3 or 4 × 4 grid of floats | A **matrix**: a rotation, a move, or a whole camera |
| `sampler2D` | A texture you can look things up in | The albedo picture |

You build one by writing the type like a function: `vec3(0.0, 1.0, 0.0)`. One number fills every slot: `vec3(2.2)` is `(2.2, 2.2, 2.2)`.

Arithmetic works on whole vectors at once. `a + b` adds slot by slot. `a * 2.0` doubles every slot. `a * b` multiplies slot by slot, which is how a colour is tinted.

> **Watch out:** GLSL is strict about numbers. `2` is an `int` and `2.0` is a `float`, and older versions refuse to mix them. That is why every number in the shaders has a decimal point.

### Picking parts out

You reach inside a vector with a dot and letters. `c.r`, `c.g`, `c.b` and `c.a` are its four slots as a colour. `p.x`, `p.y`, `p.z` and `p.w` are **the same four slots** as a position. You may take several at once: `c.rgb` is a `vec3` of the first three. This is called **swizzling**.

### `in`, `out` and `uniform`

A shader's global variables are marked with one of three words. They are the shader's only way to talk to the world.

| Word | In the vertex shader | In the fragment shader |
| ---- | -------------------- | ---------------------- |
| `in` | A vertex attribute, read from the mesh | A varying, received blended from the vertex shader |
| `out` | A varying, sent on to the fragment shader | The pixel's final colour |
| `uniform` | A value set from your C program. It is the same for every vertex and every pixel of one draw. | The same |

A **uniform** is how C talks to a shader. The camera's position, the lamp positions and the `baked` switch are all uniforms.

```
   C program                 vertex shader                fragment shader
   ---------                 -------------                ---------------
   mesh  ----- attributes --->  in                              
                                out  ------- varyings ------->  in
   SetShaderValue ----------->  uniform                         uniform  <--- SetShaderValue
   textures ------------------------------------------------->  sampler2D
                                                                out  ------> the screen
```

### The built-in functions you will meet

| Function | What it gives |
| -------- | ------------- |
| `texture(sampler, uv)` | The colour of a texture at a UV, as a `vec4` |
| `dot(a, b)` | The dot product of two vectors: one number (Part 4) |
| `cross(a, b)` | A vector at right angles to both `a` and `b` |
| `normalize(v)` | `v` rescaled to length one, same direction |
| `length(v)` | How long `v` is |
| `max(a, b)`, `min(a, b)` | The larger, the smaller |
| `clamp(x, lo, hi)` | `x`, but never below `lo` or above `hi` |
| `mix(a, b, t)` | A blend: `a` when `t` is 0, `b` when `t` is 1, halfway at 0.5 |
| `pow(x, p)` | `x` raised to the power `p` |
| `reflect(i, n)` | The direction `i` bounces off a surface whose normal is `n` |

### What is different from C?

- A shader's `main` takes nothing and returns nothing: `void main()`. Its results leave through `out` variables.
- There are no pointers. A function that must hand back several values marks parameters with `out`. An `out` parameter is filled in by the function and copied back to the caller.
- There is no `printf`. A shader cannot print. The only thing it can produce is a colour. To debug a shader you paint the number you are curious about onto the screen as a colour. You will do that in the exercises.

---

## Part 4: The Ideas Behind the Lighting

The fragment shader is about sixty lines of sums. Four ideas explain almost all of them. Learn them here in words, and the code in Part 6 will read easily.

### Idea 1: the dot product measures "how much facing"

Take two arrows of length one. Their **dot product** is a single number that says how well they line up:

```
    same way            at right angles          opposite

     ^  ^                  ^                        ^
     |  |                  |                        |
     |  |                  +---->                   |
                                                    v
    dot = 1.0            dot = 0.0               dot = -1.0
```

Now let one arrow be the surface's normal, `n`, and the other the direction from the surface to a lamp, `l`. Then `dot(n, l)` says how squarely the lamp's light lands:

- 1.0: the lamp is straight overhead. Full light.
- 0.5: the light comes in at a slant. Half as much lands on each patch.
- 0.0 or less: the lamp is level with the surface or behind it. No light.

That one number, written `ndl` in the code ("n dot l"), is the heart of all lighting. The shader uses `max(dot(n, l), 0.0)` so a lamp behind a surface gives zero, never negative light.

### Idea 2: two kinds of reflected light

Light bounces off a surface in two ways.

```
        DIFFUSE                              SPECULAR

      light in                           light in      eye
          \                                  \         /
           \    scattered every way           \       /   bounced like a mirror,
            \   | / /                          \     /    in one direction
             v \|/ /                            v   /
   ---------------------------          ---------------------------
   chalk, plaster, wood                 polished stone, metal
```

- **Diffuse** light soaks in a little way, picks up the surface's colour, and comes out scattered in every direction. It looks the same from wherever you stand.
- **Specular** light bounces off the top like a ball off a wall. You only see it if your eye is in the right place. It makes the bright **highlight** on a shiny thing, and it moves when you move.

A rough surface is nearly all diffuse. A polished one has a strong specular part. A metal is nearly all specular, and its highlight is tinted with the metal's own colour.

This is why the shader needs to know where your eye is. Diffuse light does not care. Specular light does.

### Idea 3: pictures are stored bent, sums must be done straight

Your eye notices small changes in dark tones much more than in bright ones. So image files do not store "half as much light" as the number 0.5. They store brightness on a bent scale, called **sRGB**, that spends more of its 256 steps on the dark end. On that scale a surface reflecting about one fifth of the light is stored as about 0.5.

That is fine for storing and for showing. It is wrong for sums. Adding two lamps, or multiplying a colour by a light, only works on a straight scale, where twice the number means twice the light. That straight scale is called **linear**.

So the shader does three steps:

```
   texture (sRGB)  --- pow(x, 2.2) --->  linear  --- all the light sums --->  linear  --- pow(x, 1/2.2) --->  screen (sRGB)
        decode                                                                     encode
```

Raising to the power 2.2 straightens the scale. Raising to the power 1/2.2 bends it back. This bend is called **gamma**.

> **Look deeper:** 2.2 is an approximation. The real sRGB curve is a short straight piece joined to a curve with the power 2.4. The simple 2.2 version is within about a percent of it nearly everywhere, and almost every small engine uses it.

### Idea 4: light has no top, a screen does

Add up a lightmap worth up to 4.0, a highlight and a reflection, and a pixel's light can come to 3 or 5 or more. A screen can only show 0.0 to 1.0. If you simply cut off everything above 1.0, every bright area becomes a flat white patch with no detail.

**Tone mapping** is a smooth squeeze. It leaves dark and middle values nearly alone and bends bright values gently toward 1.0, so 2.0 still looks brighter than 1.0 and nothing is cut off. It is what a camera's film does, which is why the curve the shader uses is called a **filmic** curve.

---

## Part 5: The Vertex Shader, `level.vs`

Here is the whole file. It is 35 lines.

```glsl
#version 330

// The level vertex shader: pass world position, both texture coordinate sets
// and a tangent frame to the fragment shader. The first set tiles the colour,
// roughness, metal and normal maps; the second addresses the baked lightmap.

in vec3 vertexPosition;
in vec2 vertexTexCoord;
in vec2 vertexTexCoord2;
in vec3 vertexNormal;
in vec4 vertexTangent;

uniform mat4 mvp;
uniform mat4 matModel;
uniform mat4 matNormal;

out vec3 fragPosition;
out vec2 fragTexCoord;
out vec2 fragTexCoord2;
out vec3 fragNormal;
out vec3 fragTangent;
out vec3 fragBitangent;

void main()
{
    fragPosition = vec3(matModel * vec4(vertexPosition, 1.0));
    fragTexCoord = vertexTexCoord;
    fragTexCoord2 = vertexTexCoord2;
    vec3 n = normalize(vec3(matNormal * vec4(vertexNormal, 0.0)));
    vec3 t = normalize(vec3(matNormal * vec4(vertexTangent.xyz, 0.0)));
    fragNormal = n;
    fragTangent = t;
    fragBitangent = cross(n, t) * vertexTangent.w;
    gl_Position = mvp * vec4(vertexPosition, 1.0);
}
```

### Breaking Down `level.vs`

```glsl
#version 330
```

This must be the first line. It says the file is written in GLSL version 3.30, the version that goes with OpenGL 3.3, which is what raylib uses on a Mac. Without it the compiler assumes a very old GLSL in which `in` and `out` do not exist, and nothing below would compile.

```glsl
// The level vertex shader: pass world position, both texture coordinate sets
// and a tangent frame to the fragment shader. The first set tiles the colour,
// roughness, metal and normal maps; the second addresses the baked lightmap.
```

A comment, written as in C. It states the file's whole job: this shader mostly **passes things along**.

```glsl
in vec3 vertexPosition;
in vec2 vertexTexCoord;
in vec2 vertexTexCoord2;
in vec3 vertexNormal;
in vec4 vertexTangent;
```

The five vertex attributes from Part 1. `in` in a vertex shader means "read this from the mesh". The names are not free choices. raylib looks for exactly these names when it loads a shader, and wires each to the right mesh data:

| Name raylib looks for | Mesh data | glTF name |
| --------------------- | --------- | --------- |
| `vertexPosition` | `mesh.vertices` | `POSITION` |
| `vertexTexCoord` | `mesh.texcoords` | `TEXCOORD_0` |
| `vertexTexCoord2` | `mesh.texcoords2` | `TEXCOORD_1` |
| `vertexNormal` | `mesh.normals` | `NORMAL` |
| `vertexTangent` | `mesh.tangents` | `TANGENT` |

Spell one of them differently and that attribute silently arrives as zeros. The tangent is a `vec4`: three numbers of direction and a fourth, `w`, that is either +1 or -1. You will see what `w` is for in a moment.

```glsl
uniform mat4 mvp;
uniform mat4 matModel;
uniform mat4 matNormal;
```

Three matrices, set by raylib itself before every draw. Again raylib looks for these exact names.

| Uniform | What it does to a vertex |
| ------- | ------------------------ |
| `matModel` | Moves it from the model's own space to its place in the world. The **model matrix**. |
| `matNormal` | Does the same for a direction such as a normal, keeping it at right angles to the surface. |
| `mvp` | Does everything at once: model, then view (the camera), then projection (perspective). Takes a vertex all the way to the screen. |

A **matrix** is a grid of numbers that moves, turns or scales a point when you multiply the point by it. You do not need to do the multiplying yourself. Read `M * p` as "p, after the change M".

```glsl
out vec3 fragPosition;
out vec2 fragTexCoord;
out vec2 fragTexCoord2;
out vec3 fragNormal;
out vec3 fragTangent;
out vec3 fragBitangent;
```

The six varyings. Whatever `main` writes into these at each corner, the GPU blends across the triangle and delivers to the fragment shader, which must declare `in` variables with the same names and types.

```glsl
void main()
{
```

A shader's `main`. The GPU calls it once for every vertex.

```glsl
    fragPosition = vec3(matModel * vec4(vertexPosition, 1.0));
```

Where is this vertex in the world? `vec4(vertexPosition, 1.0)` adds a fourth number, 1.0, because a 4 × 4 matrix needs a four-number vector. The 1.0 means "this is a **point**, so moving applies to it". The matrix moves it into the world, and `vec3(...)` drops the fourth number again. The fragment shader needs the world position to measure the direction and distance to each lamp and to your eye.

The level is drawn at the origin with no turn and no scale, so for the level `matModel` changes nothing. It matters next week and after, when the same shader draws a door that slides and a drone that flies.

```glsl
    fragTexCoord = vertexTexCoord;
    fragTexCoord2 = vertexTexCoord2;
```

Both UV sets go through untouched. The first will look up the tiling colour, normal and roughness pictures. The second will look up the lightmap. Without the second line every pixel would read the lightmap at (0, 0), and the whole level would have the light of one single spot.

```glsl
    vec3 n = normalize(vec3(matNormal * vec4(vertexNormal, 0.0)));
    vec3 t = normalize(vec3(matNormal * vec4(vertexTangent.xyz, 0.0)));
```

The normal and the tangent, turned into world space. Notice the fourth number is `0.0` this time, not 1.0. A zero means "this is a **direction**, so turning applies but moving does not". An arrow that points up still points up after you carry it across the room. `normalize` makes sure the result has length exactly one, because the dot-product trick of Part 4 only works on arrows of length one. `vertexTangent.xyz` is a swizzle: the first three of the tangent's four numbers.

```glsl
    fragNormal = n;
    fragTangent = t;
```

Send both to the fragment shader.

```glsl
    fragBitangent = cross(n, t) * vertexTangent.w;
```

The **bitangent** is the third arrow. The normal sticks out of the surface. The tangent lies in the surface along the texture's U. The bitangent lies in the surface along the texture's V. `cross(n, t)` builds an arrow at right angles to both, which is exactly that. There are two such arrows, pointing opposite ways. The tangent's `w`, +1 or -1, picks the right one. It is -1 where a texture has been laid on mirrored.

```
            n  (out of the surface)
            ^
            |
            |
            +--------> t  (along the texture's U)
           /
          /
         v
        b  (along the texture's V)
```

Together the three arrows are called the **tangent frame**, or **TBN**. A normal map stores its bumps relative to this frame. Without the frame the fragment shader could not turn a normal map's colours into real directions.

```glsl
    gl_Position = mvp * vec4(vertexPosition, 1.0);
}
```

The one job a vertex shader must do. `gl_Position` is a variable GLSL provides. Writing to it tells the GPU where this vertex lands on the screen. `mvp` takes the vertex from the model, through the world, through the camera's view, and through perspective, in one multiply. Leave this line out and the GPU has no idea where anything is; nothing is drawn.

> **Try it:** count the lines of `main` that do arithmetic the fragment shader could not do for itself. There is really only one: the last. Everything else prepares values so that they can be interpolated. That is typical. The vertex shader is the cheap one. The fragment shader does the work.

---

## Part 6: The Fragment Shader, `level.fs`

This is the file that makes the game look the way it does. Here it is whole: 114 lines.

```glsl
#version 330

// The level fragment shader. The static level is lit by a lightmap baked in
// Blender: every lamp's direct light, its soft shadows and the light bounced
// between surfaces. Moving props have no lightmap, so they are lit by the four
// room lamps directly. Both share one Cook-Torrance highlight, a filmic tone
// map, and the colour, roughness/metal and normal maps raylib bound from glTF.

in vec3 fragPosition;
in vec2 fragTexCoord;
in vec2 fragTexCoord2;
in vec3 fragNormal;
in vec3 fragTangent;
in vec3 fragBitangent;

uniform sampler2D texture0; // albedo (sRGB)
uniform sampler2D texture1; // metalness
uniform sampler2D texture2; // normal (OpenGL)
uniform sampler2D texture3; // roughness
uniform sampler2D lightmap; // baked light (sRGB, scaled by LIGHT_RANGE)
uniform int baked;          // 1 while drawing the lightmapped level
uniform vec4 colDiffuse;
uniform vec3 viewPos;
uniform vec3 lightPos[4];
uniform vec3 lightColor[4];

out vec4 finalColor;

const float PI = 3.14159265359;
const float LIGHT_RANGE = 4.0; // must match build_level.py

float distribution_ggx(float ndh, float rough)
{
    float a = rough * rough;
    float a2 = a * a;
    float d = ndh * ndh * (a2 - 1.0) + 1.0;
    return a2 / (PI * d * d + 0.0001);
}

float geometry_smith(float ndv, float ndl, float rough)
{
    float k = (rough + 1.0) * (rough + 1.0) / 8.0;
    return (ndv / (ndv * (1.0 - k) + k)) * (ndl / (ndl * (1.0 - k) + k));
}

vec3 fresnel(float ct, vec3 f0)
{
    return f0 + (1.0 - f0) * pow(clamp(1.0 - ct, 0.0, 1.0), 5.0);
}

vec3 surface_normal()
{
    vec3 m = texture(texture2, fragTexCoord).rgb * 2.0 - 1.0;
    mat3 tbn = mat3(normalize(fragTangent), normalize(fragBitangent), normalize(fragNormal));
    return normalize(tbn * m);
}

// One lamp's diffuse and highlight, and how much relief the normal map adds.
void one_light(int i, vec3 n, vec3 v, vec3 f0, float rough, out vec3 diff, out vec3 spec, out vec2 relief)
{
    vec3 ld = lightPos[i] - fragPosition;
    float dist = length(ld);
    vec3 l = ld / dist;
    vec3 h = normalize(v + l);
    float ndl = max(dot(n, l), 0.0);
    float ndv = max(dot(n, v), 0.001);
    float atten = 1.0 / (1.0 + 0.035 * dist * dist);
    vec3 fr = fresnel(max(dot(h, v), 0.0), f0);
    vec3 radiance = lightColor[i] * 4.0 * atten;
    spec = distribution_ggx(max(dot(n, h), 0.0), rough) * geometry_smith(ndv, ndl, rough) * fr
           / (4.0 * ndv * ndl + 0.001) * radiance * ndl;
    diff = (1.0 - fr) / PI * radiance * ndl;
    relief = vec2(ndl, max(dot(normalize(fragNormal), l), 0.0)) * atten;
}

vec3 tone_map(vec3 x)
{
    return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

void main()
{
    vec3 albedo = pow(texture(texture0, fragTexCoord).rgb, vec3(2.2)) * colDiffuse.rgb;
    vec4 orm = texture(texture3, fragTexCoord);
    float rough = clamp(orm.g, 0.3, 1.0);
    float metal = texture(texture1, fragTexCoord).r;
    vec3 n = surface_normal();
    vec3 v = normalize(viewPos - fragPosition);
    vec3 f0 = mix(vec3(0.04), albedo, metal);
    vec3 diff = vec3(0.0);
    vec3 spec = vec3(0.0);
    vec2 relief = vec2(0.0);
    for (int i = 0; i < 4; i++) {
        vec3 d, s;
        vec2 r;
        one_light(i, n, v, f0, rough, d, s, r);
        diff += d;
        spec += s;
        relief += r;
    }
    vec3 sky = mix(vec3(0.05, 0.05, 0.06), vec3(0.32, 0.31, 0.29), reflect(-v, n).y * 0.5 + 0.5);
    vec3 color;
    vec3 base = albedo * (1.0 - metal * 0.45);
    vec3 gloss = sky * f0 * (1.0 - rough * 0.7);
    if (baked == 1) {
        vec3 light = pow(texture(lightmap, fragTexCoord2).rgb, vec3(2.2)) * LIGHT_RANGE;
        float shade = clamp(dot(light, vec3(0.333)) * 2.0, 0.0, 1.0);
        float bump = mix(1.0, clamp(relief.x / max(relief.y, 0.02), 0.5, 1.5), 0.6);
        color = base * light * bump + spec * shade + gloss * (0.3 + light);
    } else {
        color = base * (diff * PI * 0.22 + 0.06) + spec * 0.5 + gloss * 0.5;
    }
    finalColor = vec4(pow(tone_map(color), vec3(1.0 / 2.2)), 1.0);
}
```

### The plan of the file

Before the lines, the shape. Every pixel goes through the same six steps:

```
   +-------------------------------- one pixel ---------------------------------+
   |  1. Read the surface      albedo, rough, metal, the bumped normal n        |
   |  2. Find the eye          v, the direction from the surface to the camera  |
   |  3. Ask the four lamps    diff, spec, relief  (one_light, four times)      |
   |  4. Fake a reflection     sky, gloss                                       |
   |  5. Choose a path         baked == 1 : use the lightmap     (the level)    |
   |                           baked == 0 : use the four lamps   (moving props) |
   |  6. Squeeze and encode    tone_map, then gamma, into finalColor            |
   +----------------------------------------------------------------------------+
```

### Breaking Down `level.fs`: the declarations

```glsl
#version 330
```

The same first line as the vertex shader, for the same reason.

```glsl
// The level fragment shader. The static level is lit by a lightmap baked in
// ...
// map, and the colour, roughness/metal and normal maps raylib bound from glTF.
```

The comment names the two lighting paths. **Static** means "never moves": the walls, floor, ceiling and crates. A static thing can have its light baked. A **prop** that moves cannot, because its light changes as it moves. **Cook-Torrance** is the name of the highlight formula used below, after the two people who published it in 1982.

```glsl
in vec3 fragPosition;
in vec2 fragTexCoord;
in vec2 fragTexCoord2;
in vec3 fragNormal;
in vec3 fragTangent;
in vec3 fragBitangent;
```

The six varyings, with the same names and types as the vertex shader's `out` list. By the time they arrive here they have been interpolated: each holds the value for **this** pixel.

```glsl
uniform sampler2D texture0; // albedo (sRGB)
uniform sampler2D texture1; // metalness
uniform sampler2D texture2; // normal (OpenGL)
uniform sampler2D texture3; // roughness
uniform sampler2D lightmap; // baked light (sRGB, scaled by LIGHT_RANGE)
```

Five textures. A `sampler2D` is a texture the shader can look colours up in. To **sample** a texture is to read its colour at a UV. The numbers in the names match raylib's slot numbers from Part 1: slot 0 is albedo, slot 1 is metalness, slot 2 is normal, slot 3 is roughness. Part 7 shows how each name gets tied to its picture.

"OpenGL" on the normal line names one of two conventions for normal maps, which differ in whether green means up or down. The textures in `engine/textures` are the OpenGL kind.

```glsl
uniform int baked;          // 1 while drawing the lightmapped level
```

The switch between the two paths. Your C code sets it to 1 just before drawing the level and back to 0 just after.

```glsl
uniform vec4 colDiffuse;
```

A tint colour. raylib sets it for every draw from the material's own colour and the tint you pass to `DrawModel`. The level is drawn with `WHITE`, which is (1, 1, 1, 1), so it changes nothing here.

```glsl
uniform vec3 viewPos;
```

Where the camera is, in the world. Your C code sends it every frame. The specular highlight needs it (Idea 2).

```glsl
uniform vec3 lightPos[4];
uniform vec3 lightColor[4];
```

Two arrays of four `vec3`: where each room's lamp is, and its colour. GLSL arrays are written as in C. Your C code sets them once, when the shader is loaded.

```glsl
out vec4 finalColor;
```

The fragment shader's one output: this pixel's colour, as red, green, blue and alpha.

```glsl
const float PI = 3.14159265359;
const float LIGHT_RANGE = 4.0; // must match build_level.py
```

Two constants. `const` means the same as in C. `LIGHT_RANGE` is the same 4.0 that `build_level.py` divided by in Week 17. The comment is a warning worth obeying: change one without the other and the whole level becomes too dark or too bright.

### Breaking Down `level.fs`: the three highlight helpers

The highlight uses a model of a surface as a sheet of microscopic mirrors, each tilted a slightly different way. They are called **microfacets**. A polished surface has nearly all its mirrors lying flat. A rough one has them tilted every which way. The highlight formula asks three questions about those tiny mirrors, and each helper answers one.

```glsl
float distribution_ggx(float ndh, float rough)
{
    float a = rough * rough;
    float a2 = a * a;
    float d = ndh * ndh * (a2 - 1.0) + 1.0;
    return a2 / (PI * d * d + 0.0001);
}
```

**Question 1: how many of the tiny mirrors are tilted exactly right to bounce this lamp into your eye?**

The right tilt is halfway between the direction to the lamp and the direction to your eye. That halfway direction is the **half vector**, `h`. The parameter `ndh` is `dot(n, h)`: 1.0 when the surface as a whole faces that perfect way, and less as it turns from it.

| Line | In words |
| ---- | -------- |
| `float a = rough * rough;` | Square the roughness. Artists find the squared scale more even to work with, so nearly every engine does this. |
| `float a2 = a * a;` | Square it again. The formula uses this value twice. |
| `float d = ndh * ndh * (a2 - 1.0) + 1.0;` | The bottom of the fraction. When `ndh` is 1 this equals `a2`, which is tiny for a smooth surface. |
| `return a2 / (PI * d * d + 0.0001);` | The answer. The `+ 0.0001` stops a divide by zero. |

Try it with numbers. Look straight down the perfect direction, so `ndh` is 1:

| `rough` | `a2` | Result | Meaning |
| ------- | ---- | ------ | ------- |
| 0.3 | 0.0081 | about 39 | A small, very bright highlight |
| 1.0 | 1.0 | about 0.32 | A wide, faint glow |

A smooth surface packs the same light into a tiny spot, so the spot is bright. This particular formula is called **GGX**. It was chosen by its inventors because it matches measurements of real materials well. It is a model, not a law of nature.

```glsl
float geometry_smith(float ndv, float ndl, float rough)
{
    float k = (rough + 1.0) * (rough + 1.0) / 8.0;
    return (ndv / (ndv * (1.0 - k) + k)) * (ndl / (ndl * (1.0 - k) + k));
}
```

**Question 2: how many of those mirrors are hidden behind their neighbours?**

On a rough surface seen at a low angle, the tiny bumps hide each other, and shadow each other from the lamp. `ndv` is `dot(n, v)`, how squarely you look at the surface. `ndl` is `dot(n, l)`, how squarely the lamp does.

- `k` turns the roughness into "how much hiding". For `rough` 0.5 it is 1.5 × 1.5 / 8 = 0.28.
- The first fraction is the share of mirrors your eye can see. The second is the share the lamp can reach. Each is 1.0 when looking straight on and falls toward 0 at a grazing angle. Multiplying them gives the share that passes both tests.

This is an approximation by two researchers, Smith and Schlick. The real surface is far too complicated to work out per pixel.

```glsl
vec3 fresnel(float ct, vec3 f0)
{
    return f0 + (1.0 - f0) * pow(clamp(1.0 - ct, 0.0, 1.0), 5.0);
}
```

**Question 3: how mirror-like is the surface at this angle?**

Look straight down at a pond and you see the bottom. Look across it at a low angle and it is a mirror. Every surface does this. It is called the **Fresnel effect** (say "freh-NEL").

`f0` is how much the surface reflects when you look straight at it. `ct` is the cosine of the viewing angle: 1.0 straight on, 0.0 at a grazing angle.

| `ct` | `pow(1 - ct, 5)` | Result when `f0` is 0.04 |
| ---- | ---------------- | ------------------------ |
| 1.0 (straight on) | 0 | 0.04 |
| 0.5 | 0.03125 | 0.07 |
| 0.0 (grazing) | 1 | 1.0 |

So the result climbs from `f0` to full reflection as the angle gets lower, slowly at first and then steeply. The fifth power is **Schlick's approximation**. The true Fresnel equations are much longer; this fits them closely and is cheap. `clamp` keeps the base of the power from going negative. The function returns a `vec3` because `f0` is a colour: a gold surface reflects more red than blue.

### Breaking Down `level.fs`: the bumped normal

```glsl
vec3 surface_normal()
{
    vec3 m = texture(texture2, fragTexCoord).rgb * 2.0 - 1.0;
    mat3 tbn = mat3(normalize(fragTangent), normalize(fragBitangent), normalize(fragNormal));
    return normalize(tbn * m);
}
```

This gives the normal the lighting will really use: the flat surface's normal, tilted by the normal map.

- **Line 1.** Sample the normal map at this pixel's tiling UV. A colour's parts run from 0 to 1, but a direction's parts run from -1 to 1. `* 2.0 - 1.0` stretches one range onto the other: 0 becomes -1, 0.5 becomes 0, 1 becomes 1. That is why normal maps look pale blue. "Straight out, no tilt" is the direction (0, 0, 1), which is stored as the colour (0.5, 0.5, 1.0).
- **Line 2.** Build a 3 × 3 matrix from the tangent frame of Part 5. The three varyings are normalized again because interpolating two arrows of length one gives an arrow slightly shorter than one.
- **Line 3.** Multiply. The map's direction `m` is "so much along U, so much along V, so much outward". The matrix turns that into a real direction in the world. `normalize` tidies its length.

Without this function every surface would be lit as perfectly flat. The rivets on the trim and the grain of the crates would be only painted on, with no light catching their edges.

### Breaking Down `level.fs`: one lamp

```glsl
// One lamp's diffuse and highlight, and how much relief the normal map adds.
void one_light(int i, vec3 n, vec3 v, vec3 f0, float rough, out vec3 diff, out vec3 spec, out vec2 relief)
```

This function works out what lamp number `i` does to this pixel. It takes five inputs: the lamp's index, the bumped normal `n`, the direction to the eye `v`, the straight-on reflectance `f0` and the roughness. It hands back three results through `out` parameters, because a GLSL function can return only one value.

```glsl
    vec3 ld = lightPos[i] - fragPosition;
    float dist = length(ld);
    vec3 l = ld / dist;
```

`ld` is the arrow from this pixel's place in the world to the lamp. `dist` is its length in meters. Dividing the arrow by its own length gives `l`, the same direction with length one. (That is what `normalize` does; here the length was wanted anyway.)

```glsl
    vec3 h = normalize(v + l);
```

The half vector: add the direction to the eye and the direction to the lamp, and rescale. It points exactly halfway between them.

```glsl
    float ndl = max(dot(n, l), 0.0);
    float ndv = max(dot(n, v), 0.001);
```

The two "how much facing" numbers of Idea 1. `ndl` is how squarely the lamp lights the surface, never below zero. `ndv` is how squarely you see it. Its floor is 0.001, not 0, because it is about to be used on the bottom of a fraction.

```glsl
    float atten = 1.0 / (1.0 + 0.035 * dist * dist);
```

**Attenuation**: light gets weaker with distance. `atten` is 1.0 at the lamp and falls away:

| `dist` | `atten` |
| ------ | ------- |
| 0 m | 1.00 |
| 3.5 m (lamp to the floor below it) | 0.70 |
| 6 m | 0.44 |

> **Look deeper:** this is an honest fake. Real light falls off as 1 / (distance × distance), which is infinite at distance zero. The `1.0 +` removes the infinity, and the 0.035 was picked by eye to suit rooms 12 m across. It is tuned to look right, not derived from physics.

```glsl
    vec3 fr = fresnel(max(dot(h, v), 0.0), f0);
```

How mirror-like the surface is for this lamp and this eye: Question 3.

```glsl
    vec3 radiance = lightColor[i] * 4.0 * atten;
```

**Radiance** is the light arriving from this lamp: its colour, times a brightness of 4.0, times the falloff. The 4.0 is another hand-picked number.

```glsl
    spec = distribution_ggx(max(dot(n, h), 0.0), rough) * geometry_smith(ndv, ndl, rough) * fr
           / (4.0 * ndv * ndl + 0.001) * radiance * ndl;
```

The highlight. This is the **Cook-Torrance** formula:

```
            D  ×  G  ×  F
   spec = ------------------- × radiance × ndl
            4 × ndv × ndl
```

| Piece | Which question | From |
| ----- | -------------- | ---- |
| D | How many tiny mirrors are tilted right? | `distribution_ggx` |
| G | How many of them are not hidden? | `geometry_smith` |
| F | How mirror-like is it at this angle? | `fresnel`, stored in `fr` |
| 4 × ndv × ndl | A correction that comes out of the geometry of the tiny mirrors | The `+ 0.001` stops a divide by zero |
| radiance × ndl | The light arriving, and how squarely it lands | |

```glsl
    diff = (1.0 - fr) / PI * radiance * ndl;
```

The diffuse light from this lamp. `radiance * ndl` is Idea 1: the light arriving times how squarely it lands. `(1.0 - fr)` takes out the share that was reflected as a highlight: light that bounced off the top cannot also soak in. Dividing by `PI` is the standard scaling for a surface that scatters light evenly in all directions. Notice the surface's colour is **not** in this line. `main` multiplies by the albedo later.

```glsl
    relief = vec2(ndl, max(dot(normalize(fragNormal), l), 0.0)) * atten;
}
```

Two numbers packed in a `vec2`. The first is `ndl` again: how much light lands **with** the normal map's bumps. The second is the same sum done with `fragNormal`, the plain flat normal, **without** the bumps. `main` will compare the two to find how much the bumps change the light at this pixel. **Relief** is a sculptor's word for how far details stand out from a surface.

### Breaking Down `level.fs`: the tone map

```glsl
vec3 tone_map(vec3 x)
{
    return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}
```

Idea 4 as one line. `x` is a colour in linear light, with no upper limit. The result is always between 0 and 1.

| Light in | Light out |
| -------- | --------- |
| 0.0 | 0.00 |
| 0.18 | 0.27 |
| 0.5 | 0.62 |
| 1.0 | 0.80 |
| 4.0 | 0.97 |

Light of 1.0 comes out as 0.80, leaving room above it. Light of 4.0, the brightest the lightmap can hold, comes out as 0.97, still below pure white. Nothing is cut off flat.

> **Look deeper:** the five odd numbers are not physics. The film industry has a standard look called **ACES**. Its real curve is long. In 2015 the programmer Krzysztof Narkowicz fitted this short fraction to it, and these are his five numbers. So this is an approximation of an artistic standard. It is very widely used because it is cheap and looks good.

### Breaking Down `level.fs`: `main`

```glsl
void main()
{
    vec3 albedo = pow(texture(texture0, fragTexCoord).rgb, vec3(2.2)) * colDiffuse.rgb;
```

**Step 1, the surface's colour.** Sample the albedo picture at the tiling UV. Take its red, green and blue. Raise them to the power 2.2 to decode from sRGB to linear (Idea 3). Multiply by the tint.

```glsl
    vec4 orm = texture(texture3, fragTexCoord);
    float rough = clamp(orm.g, 0.3, 1.0);
    float metal = texture(texture1, fragTexCoord).r;
```

The first two lines sample the roughness picture. Roughness is read from its green part, and kept between 0.3 and 1.0. The floor of 0.3 is deliberate: below it, highlights shrink to tiny, fierce dots that sparkle as you move.

The third line samples the metalness picture in slot 1 and takes its red part. The picture is grey, so red, green and blue are all the same number. White means metal and black means not a metal.

No `pow(..., 2.2)` here. Roughness and metalness are not colours. They are plain data and were never stored on the bent scale.

> **Look deeper:** why two grey pictures? The glTF file packs roughness and metalness into **one** picture, roughness in green and metalness in blue. The letters `orm` come from that habit of packing (occlusion, roughness, metalness). But raylib 6.2, the version this book uses, splits the packed picture into two grey ones when it loads a `.glb`. It puts roughness in slot 3 and metalness in slot 1. You can see this in the loading log: two `GRAYSCALE` textures for every material. So each one is read through its own sampler. There is one catch, and `world.c` takes care of it: see `world_mute_metal` in Part 8.

```glsl
    vec3 n = surface_normal();
    vec3 v = normalize(viewPos - fragPosition);
```

The bumped normal, and **step 2**: `v`, the direction from this pixel's place in the world to the camera, at length one.

```glsl
    vec3 f0 = mix(vec3(0.04), albedo, metal);
```

How much the surface reflects straight on. Nearly everything that is not a metal, such as plaster, wood, stone and plastic, reflects about 4 percent, with no tint: `vec3(0.04)`. A metal reflects much more, tinted with its own colour: `albedo`. `mix` slides between the two by `metal`.

```glsl
    vec3 diff = vec3(0.0);
    vec3 spec = vec3(0.0);
    vec2 relief = vec2(0.0);
```

Three running totals, started at zero.

```glsl
    for (int i = 0; i < 4; i++) {
        vec3 d, s;
        vec2 r;
        one_light(i, n, v, f0, rough, d, s, r);
        diff += d;
        spec += s;
        relief += r;
    }
```

**Step 3.** For each of the four lamps, call `one_light`. `d`, `s` and `r` receive its three `out` results, and each is added to its total. Light simply adds: two lamps give twice the light. This is the sum that only works in linear (Idea 3).

> **Watch out:** this loop knows nothing about walls. Every pixel asks all four lamps, including the three in other rooms, as if the walls were glass. For the level that is fine, because the next lines mostly replace this light with the lightmap, which does know about walls. For a moving prop it is a real approximation: a prop is lit faintly through walls and never falls into shadow.

```glsl
    vec3 sky = mix(vec3(0.05, 0.05, 0.06), vec3(0.32, 0.31, 0.29), reflect(-v, n).y * 0.5 + 0.5);
```

**Step 4, a fake reflection.** A shiny thing should reflect the room around it. Reflecting the real room is expensive, so this line invents a stand-in. `reflect(-v, n)` is the direction your line of sight bounces off the surface. Its `.y` says how far up that bounce points, from -1 to 1. `* 0.5 + 0.5` moves that to the range 0 to 1. `mix` then picks a colour: nearly black if the bounce points down at the floor, a warm grey if it points up at the lamps. It is a two-colour room. It is not the real room, but the eye accepts it.

```glsl
    vec3 color;
    vec3 base = albedo * (1.0 - metal * 0.45);
    vec3 gloss = sky * f0 * (1.0 - rough * 0.7);
```

`color` will hold the answer. `base` is the colour that diffuse light will be multiplied by: the albedo, darkened by up to 45 percent as `metal` rises, because a metal scatters little diffuse light. (A strict PBR shader would darken a full metal to zero. 0.45 is a softer, hand-tuned choice.) `gloss` is the fake reflection, scaled by how reflective the surface is (`f0`) and dimmed by up to 70 percent as roughness rises, because a rough surface blurs its reflections away.

```glsl
    if (baked == 1) {
        vec3 light = pow(texture(lightmap, fragTexCoord2).rgb, vec3(2.2)) * LIGHT_RANGE;
```

**Step 5, the baked path.** This is the line the whole of Week 17 was for. Sample the lightmap, with the **second** UV set. Decode it from sRGB with the power 2.2. Multiply by `LIGHT_RANGE` to undo the divide of Week 17. `light` is now the light that Blender worked out for this exact spot: direct light, soft shadow and bounced light together.

```glsl
        float shade = clamp(dot(light, vec3(0.333)) * 2.0, 0.0, 1.0);
```

`dot(light, vec3(0.333))` adds a third of the red, a third of the green and a third of the blue: the average brightness of the baked light. Doubled and clamped, it is 1.0 anywhere reasonably lit and falls to 0.0 in deep shadow. It is used on the next-but-one line to switch highlights off in shadows. Remember that the four-lamp loop cannot see walls or crates. Without `shade`, a lamp would put a bright highlight on a floor that the lightmap says is in shadow.

```glsl
        float bump = mix(1.0, clamp(relief.x / max(relief.y, 0.02), 0.5, 1.5), 0.6);
```

The lightmap gives each spot one smooth amount of light. A 4096-pixel picture spread over four rooms is far too coarse to hold the shading of every rivet. So the shader adds the small bumps back. `relief.x / relief.y` is the light **with** the normal map divided by the light **without** it: above 1 where a bump tilts toward the lamps, below 1 where it tilts away. `max(..., 0.02)` stops a divide by zero. `clamp` keeps the ratio between 0.5 and 1.5. `mix(1.0, ..., 0.6)` applies it at 60 percent strength. This is a trick, not physics, and it is a good one: baked soft shadows and crisp surface detail at once.

```glsl
        color = base * light * bump + spec * shade + gloss * (0.3 + light);
```

The baked answer, three parts added:

| Part | In words |
| ---- | -------- |
| `base * light * bump` | The surface's colour, times the baked light, times the bump correction. This is nearly all of what you see. |
| `spec * shade` | The four lamps' highlights, switched off in shadow. |
| `gloss * (0.3 + light)` | The fake reflection: a little always, more where the surface is well lit. |

```glsl
    } else {
        color = base * (diff * PI * 0.22 + 0.06) + spec * 0.5 + gloss * 0.5;
    }
```

**Step 5, the dynamic path.** **Dynamic** lighting is worked out fresh every frame, with no baking. It is used for things that move. Here the four-lamp totals do all the work.

| Part | In words |
| ---- | -------- |
| `diff * PI * 0.22` | The lamps' diffuse light. `* PI` cancels the `/ PI` inside `one_light`, and 0.22 is a brightness picked by eye so props match the baked level around them. |
| `+ 0.06` | A small amount of light everywhere. With no lightmap there is no bounced light, so the side of a prop facing away from every lamp would be pure black. This floor is called **ambient** light. |
| `spec * 0.5` and `gloss * 0.5` | The highlight and the fake reflection, at half strength. |

Nothing is drawn through this path in this week's program. It is here for the door next week. You can see what it does to the level in Figure 4.

```glsl
    finalColor = vec4(pow(tone_map(color), vec3(1.0 / 2.2)), 1.0);
}
```

**Step 6.** Squeeze the light into 0 to 1 with the tone map (Idea 4). Encode it back to sRGB with the power 1/2.2 (Idea 3). Add an alpha of 1.0, fully solid. Write it to `finalColor`. The pixel is done.

### Which parts are real and which are tricks?

You should know which is which.

| Line or idea | Status |
| ------------ | ------ |
| `ndl`, light adding up, working in linear | Real physics |
| The lightmap | Real light transport, worked out by Cycles, then frozen and stored in 8 bits |
| GGX, Smith, Schlick's Fresnel | Well-tested approximations that the whole industry uses |
| `pow(x, 2.2)` | A close approximation of the sRGB curve |
| The tone map | A short fit to an artistic standard |
| `atten`, the `4.0`, `0.22`, `0.06`, `0.45`, `0.5` | Numbers tuned by eye |
| `sky`, `shade`, `bump` | Tricks that stand in for things too costly to do properly |
| The four lamps shining through walls | A known shortcut |

Every game shader is a mix like this. The skill is knowing where a trick will not be noticed.

---

## Part 7: How raylib Feeds the Shader

A shader has names: `texture0`, `lightmap`, `viewPos`. Your C program has textures and numbers. Something must join the two.

### What is a location?

When the GPU compiles a shader, it gives every uniform a small whole number, its **location**. To set a uniform from C you need that number. You ask for it by name:

```c
int loc = GetShaderLocation(shader, "viewPos");
```

If the shader has no uniform of that name, the answer is -1. Then you set the value:

```c
SetShaderValue(shader, loc, &value, SHADER_UNIFORM_VEC3);
```

| Argument | Meaning |
| -------- | ------- |
| `shader` | Which shader |
| `loc` | The location you looked up |
| `&value` | A pointer to the data to copy in |
| `SHADER_UNIFORM_VEC3` | What kind of data it is: here three floats. `SHADER_UNIFORM_INT` is one `int`. |

`SetShaderValueV` is the same with one more argument, a count, for setting a whole array.

> **Watch out:** setting a uniform at location -1 does nothing and gives no error. A misspelled name costs you an hour of staring at a level that is the wrong brightness. Look the name up, and look at what came back.

### How does a texture reach a `sampler2D`?

A raylib `Shader` holds a table of locations called `locs`. It has one entry for each of the twelve material map slots:

```
   Material                         Shader                          level.fs
   --------                         ------                          --------
   maps[0]  albedo picture     -->  locs[SHADER_LOC_MAP_ALBEDO]     -->  uniform sampler2D texture0;
   maps[1]  metalness picture  -->  locs[SHADER_LOC_MAP_METALNESS]  -->  uniform sampler2D texture1;
   maps[2]  normal map         -->  locs[SHADER_LOC_MAP_NORMAL]     -->  uniform sampler2D texture2;
   maps[3]  roughness picture  -->  locs[SHADER_LOC_MAP_ROUGHNESS]  -->  uniform sampler2D texture3;
   maps[5]  THE LIGHTMAP       -->  locs[SHADER_LOC_MAP_EMISSION]   -->  uniform sampler2D lightmap;
```

Every time raylib draws a mesh it walks the twelve slots. For each slot that holds a real texture, it hands the texture to the GPU and points the sampler at `locs[that slot]` to it. So the join has two halves, and you do both in `world.c`:

1. Put the texture in a slot of the material. `LoadModel` does this for the four pictures that come from the `.glb`. You do it by hand for the lightmap.
2. Tell the shader which of its names belongs to that slot, by storing the name's location in `locs`.

raylib fills in a few `locs` entries by itself when it loads a shader, by looking for well-known names: `texture0`, `texture1` and `texture2` among them, and also the `mvp`, `matModel`, `matNormal` and `colDiffuse` you saw. It does not know `texture3` or `lightmap`. Those you must set.

### Why does the lightmap ride in the EMISSION slot?

Because there is no slot called "lightmap". raylib's material has a fixed list of twelve slots with fixed names, and the lightmap needs one of them. Three things make EMISSION the right one to borrow:

- The level does not use it. None of the level's materials has an emission picture, so the slot is empty.
- It needs no special handling. A few slots (`CUBEMAP`, `IRRADIANCE`, `PREFILTER`) are treated as six-sided textures. EMISSION is an ordinary flat one.
- The meaning is close. **Emission** is light a surface gives off by itself. A lightmap is light, too.

The slot's name means nothing to the GPU. It is only an index. What matters is that slot 5 of the material and `locs[SHADER_LOC_MAP_EMISSION]` of the shader agree, so the picture in one arrives at the name in the other.

---

## Part 8: The `world` Module

This is the real code of the finished game, copied unchanged from `engine/`. One thing to know before you read it:

> `world.c` does two jobs. It loads and draws the level, and it keeps the player out of the walls. **The collision half is Week 19.** It is shown here because the file is one file, and you will get a short note on each collision line with a pointer forward. This week's lesson is the loading and drawing half.

### `world.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: world.h
 * Desc: The static level: the Blender model and its textured PBR shader, the
 *       solid walls and crates to stay out of, and the shared prop shader.
 * Created: 2026-12-30
 */

#ifndef WORLD_H
#define WORLD_H

#include <raylib.h>

/**
 * @brief Load the level model, the PBR shader, and set the one light.
 * @return Nothing.
 */
void world_load(void);

/**
 * @brief Unload the level model and the shader.
 * @return Nothing.
 */
void world_unload(void);

/**
 * @brief Push the player out of every solid wall and crate.
 * @param pos The player position to keep clear; X and Z may change.
 * @param radius How wide the player is, in meters.
 * @return Nothing.
 */
void world_collide(Vector3 *pos, float radius);

/**
 * @brief Draw the whole level, each mesh with its own metallic look.
 * @param camera The camera to view from, for the shader's eye position.
 * @return Nothing.
 */
void world_draw(Camera3D camera);

/**
 * @brief Give the textured PBR shader, so props can be drawn with it too.
 * @return The loaded shader.
 */
Shader world_textured_shader(void);

/**
 * @brief Give every non-metal material of a model a black metalness picture.
 *        Call it after world_load, and after the model's mipmaps are made.
 * @param model The model whose materials to set.
 * @return Nothing.
 */
void world_mute_metal(Model model);

#endif /* WORLD_H */
```

### Breaking Down `world.h`

| Lines | What they do |
| ----- | ------------ |
| The `/* ... */` block | The file header. Its description names all three jobs of the module. |
| `#ifndef WORLD_H`, `#define WORLD_H`, `#endif` | The header guard. A second include of this file is skipped. |
| `#include <raylib.h>` | Brings in `Vector3`, `Camera3D` and `Shader`, which the declarations use. |
| `void world_load(void);` | Load everything. Call it once, after the window is open. |
| `void world_unload(void);` | Give everything back. Call it once, before the window closes. |
| `void world_collide(Vector3 *pos, float radius);` | **Week 19.** Declared here, defined in `world.c`, and not called by this week's game. |
| `void world_draw(Camera3D camera);` | Draw the level. Call it once a frame, between `BeginMode3D` and `EndMode3D`. |
| `Shader world_textured_shader(void);` | Hand the shader to another module. **Week 20** uses it to draw the door. |
| `void world_mute_metal(Model model);` | Give every material of a model that is not a metal a black metalness picture. Call it after `world_load`, which makes that picture, and after the model's mipmaps are made. The level uses it now; **Week 20** uses it for the door too. |

Six functions are the whole public face of the level. Notice what is **not** here: no model, no shader, no texture. A caller cannot touch them. All of that is private to `world.c`.

### `world.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: world.c
 * Desc: The static level: the Blender model dressed in CC0 PBR textures, the
 *       one textured shader that lights the level and every prop, and the
 *       solid walls and crates the player must stay out of.
 * Created: 2026-12-30
 */

#include "world.h"

#include "box.h"

/** The solid walls, crates and plinths, as printed by build_level.py. */
static const Box WORLD_BOXES[] = {
    { -6.5f, 6.0f, 19.0f, 6.5f },       // outer wall, near side
    { -6.5f, -19.0f, 19.0f, -18.5f },   // outer wall, far side
    { -6.5f, -18.5f, -6.0f, 6.0f },     // outer wall, left side
    { 18.5f, -18.5f, 19.0f, 6.0f },     // outer wall, right side
    { 6.0f, -18.5f, 6.5f, -13.625f },   // inner wall between B and C
    { 6.0f, -11.375f, 6.5f, -1.125f },  // inner wall, middle run
    { 6.0f, 1.125f, 6.5f, 6.0f },       // inner wall between A and D
    { -6.0f, -6.5f, -1.125f, -6.0f },   // inner wall between A and B
    { 1.125f, -6.5f, 6.0f, -6.0f },     // inner wall between A and B
    { 6.5f, -6.5f, 11.375f, -6.0f },    // inner wall between D and C
    { 13.625f, -6.5f, 18.5f, -6.0f },   // inner wall between D and C
    { -5.0f, -5.0f, -4.0f, -4.0f },     // crates, room A
    { -5.0f, 4.0f, -4.0f, 5.0f },
    { 4.0f, -5.0f, 5.0f, -4.0f },
    { 4.0f, 4.0f, 5.0f, 5.0f },
    { -5.0f, -17.5f, -4.0f, -16.5f },  // crates, room B
    { -5.0f, -8.5f, -4.0f, -7.5f },
    { 4.0f, -17.5f, 5.0f, -16.5f },
    { 4.0f, -8.5f, 5.0f, -7.5f },
    { 7.5f, -17.5f, 8.5f, -16.5f },  // crates, room C
    { 7.5f, -8.5f, 8.5f, -7.5f },
    { 16.5f, -17.5f, 17.5f, -16.5f },
    { 16.5f, -8.5f, 17.5f, -7.5f },
    { 7.5f, -5.0f, 8.5f, -4.0f },  // crates, room D
    { 7.5f, 4.0f, 8.5f, 5.0f },
    { 16.5f, -5.0f, 17.5f, -4.0f },
    { 16.5f, 4.0f, 17.5f, 5.0f },
    { -0.5f, -3.5f, 0.5f, -2.5f },             // pedestal, room A
    { -0.5f, -13.0f, 0.5f, -12.0f },           // pedestal, room B
    { 12.0f, -0.5f, 13.0f, 0.5f },             // pedestal, room D
    { 11.875f, -13.125f, 13.125f, -11.875f },  // exit pillar, room C
};

/** How many solid boxes the level holds. */
static const int WORLD_BOX_COUNT = sizeof(WORLD_BOXES) / sizeof(WORLD_BOXES[0]);

// The level model, its textured PBR shader, and the shader's eye-position slot.
static Model g_level;
static Shader g_level_shader;
static int g_level_view;

// The lightmap baked in Blender, and the shader switch that turns it on.
static Texture2D g_lightmap;
static int g_level_baked;

// A black 1 by 1 picture, the metalness of everything that is not a metal.
static Texture2D g_black;

/** One warm lamp set high in each of the four rooms. */
static const float WORLD_LIGHT_POS[12] = {
    0.0f,
    3.5f,
    0.0f,  // room A
    0.0f,
    3.5f,
    -12.5f,  // room B
    12.5f,
    3.5f,
    -12.5f,  // room C
    12.5f,
    3.5f,
    0.0f,  // room D
};

/** The colour of each of the four room lamps, a warm near-white. */
static const float WORLD_LIGHT_COLOR[12] = {
    1.0f,
    0.96f,
    0.88f,
    1.0f,
    0.96f,
    0.88f,
    1.0f,
    0.96f,
    0.88f,
    1.0f,
    0.96f,
    0.88f,
};

/**
 * @brief Give a shader the four room lights, one lamp over each room.
 * @param shader The shader whose light uniforms to set.
 * @return Nothing.
 */
static void world_light(Shader shader)
{
    int pos = GetShaderLocation(shader, "lightPos");
    int color = GetShaderLocation(shader, "lightColor");
    SetShaderValueV(shader, pos, WORLD_LIGHT_POS, SHADER_UNIFORM_VEC3, 4);
    SetShaderValueV(shader, color, WORLD_LIGHT_COLOR, SHADER_UNIFORM_VEC3, 4);
}

/**
 * @brief Load the level shader and bind its colour, metal, normal and light maps.
 * @return Nothing.
 */
static void world_load_level_shader(void)
{
    g_level_shader = LoadShader("shaders/level.vs", "shaders/level.fs");
    g_level_shader.locs[SHADER_LOC_MAP_ALBEDO] = GetShaderLocation(g_level_shader, "texture0");
    g_level_shader.locs[SHADER_LOC_MAP_NORMAL] = GetShaderLocation(g_level_shader, "texture2");
    g_level_shader.locs[SHADER_LOC_MAP_ROUGHNESS] = GetShaderLocation(g_level_shader, "texture3");
    g_level_shader.locs[SHADER_LOC_MAP_EMISSION] = GetShaderLocation(g_level_shader, "lightmap");
    g_level_view = GetShaderLocation(g_level_shader, "viewPos");
    g_level_baked = GetShaderLocation(g_level_shader, "baked");
    world_light(g_level_shader);
}

/**
 * @brief Give every level texture mipmaps and anisotropic filtering.
 * @return Nothing.
 */
static void world_crisp(void)
{
    for (int i = 0; i < g_level.materialCount; i++)
        for (int m = 0; m < 12; m++) {
            Texture2D *t = &g_level.materials[i].maps[m].texture;
            if (t->id == 0) continue;
            GenTextureMipmaps(t);
            SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);
        }
}

/**
 * @brief Make the black 1 by 1 picture that stands for "not a metal".
 * @return Nothing.
 */
static void world_load_black(void)
{
    Image dot = GenImageColor(1, 1, BLACK);
    g_black = LoadTextureFromImage(dot);
    UnloadImage(dot);
}

void world_mute_metal(Model model)
{
    for (int i = 0; i < model.materialCount; i++) {
        MaterialMap *map = &model.materials[i].maps[MATERIAL_MAP_METALNESS];
        if (map->value == 0.0f) map->texture = g_black;
    }
}

/**
 * @brief Load the level model and give every material the textured shader.
 * @return Nothing.
 */
static void world_load_model(void)
{
    g_level = LoadModel("assets/level.glb");
    world_crisp();
    world_mute_metal(g_level);
    for (int i = 0; i < g_level.materialCount; i++) {
        g_level.materials[i].shader = g_level_shader;
    }
}

/**
 * @brief Load the baked lightmap and hand it to every level material.
 * @return Nothing.
 */
static void world_load_lightmap(void)
{
    g_lightmap = LoadTexture("assets/lightmap.png");
    SetTextureFilter(g_lightmap, TEXTURE_FILTER_BILINEAR);
    for (int i = 0; i < g_level.materialCount; i++) {
        g_level.materials[i].maps[MATERIAL_MAP_EMISSION].texture = g_lightmap;
    }
}

void world_load(void)
{
    world_load_level_shader();
    world_load_black();
    world_load_model();
    world_load_lightmap();
}

void world_unload(void)
{
    UnloadModel(g_level);
    UnloadTexture(g_lightmap);
    UnloadTexture(g_black);
    UnloadShader(g_level_shader);
}

void world_collide(Vector3 *pos, float radius)
{
    for (int i = 0; i < WORLD_BOX_COUNT; i++) {
        box_push(WORLD_BOXES[i], pos, radius);
    }
}

/**
 * @brief Send the camera position to the shader for its specular light.
 * @param camera The camera the level is seen through.
 * @return Nothing.
 */
static void world_set_view(Camera3D camera)
{
    float eye[3] = { camera.position.x, camera.position.y, camera.position.z };
    SetShaderValue(g_level_shader, g_level_view, eye, SHADER_UNIFORM_VEC3);
}

/**
 * @brief Tell the shader whether the next draws use the baked lightmap.
 * @param on One for the lightmapped level, zero for the moving props.
 * @return Nothing.
 */
static void world_set_baked(int on)
{
    SetShaderValue(g_level_shader, g_level_baked, &on, SHADER_UNIFORM_INT);
}

void world_draw(Camera3D camera)
{
    world_set_view(camera);
    world_set_baked(1);
    DrawModel(g_level, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    world_set_baked(0);
}

Shader world_textured_shader(void)
{
    return g_level_shader;
}
```

### Breaking Down `world.c`

```c
#include "world.h"

#include "box.h"
```

The file's own header first, then a blank line, then the others. `box.h` brings in the `Box` type and `box_push`. Both belong to Week 19.

```c
/** The solid walls, crates and plinths, as printed by build_level.py. */
static const Box WORLD_BOXES[] = {
    { -6.5f, 6.0f, 19.0f, 6.5f },       // outer wall, near side
    ...
    { 11.875f, -13.125f, 13.125f, -11.875f },  // exit pillar, room C
};
```

**Week 19.** A table of 31 rectangles on the floor, one for every solid thing: 11 pieces of wall, 16 crates, 3 pedestals and the pillar in room C. Each row is `min_x`, `min_z`, `max_x`, `max_z`. `static` keeps the table private to this file and `const` forbids changing it. That is all you need this week. The table is not read by anything your program calls.

```c
/** How many solid boxes the level holds. */
static const int WORLD_BOX_COUNT = sizeof(WORLD_BOXES) / sizeof(WORLD_BOXES[0]);
```

**Week 19.** The size of the whole table in bytes divided by the size of one row: the number of rows. Add a row and the count follows by itself.

```c
// The level model, its textured PBR shader, and the shader's eye-position slot.
static Model g_level;
static Shader g_level_shader;
static int g_level_view;
```

Now this week's half. Three variables that live for the whole run of the program. They are declared outside every function, so every function in this file can use them. `static` means no other file can. The `g_` at the front is this book's mark for such a file-wide variable.

| Variable | Holds |
| -------- | ----- |
| `g_level` | The loaded model: meshes, materials and maps |
| `g_level_shader` | The compiled shader pair, `level.vs` and `level.fs` |
| `g_level_view` | The location of the `viewPos` uniform |

The location is looked up once and kept, because it is needed every frame and looking up a name is slower than reading an `int`.

```c
// The lightmap baked in Blender, and the shader switch that turns it on.
static Texture2D g_lightmap;
static int g_level_baked;
```

The lightmap texture, and the location of the `baked` uniform, kept for the same reason.

```c
// A black 1 by 1 picture, the metalness of everything that is not a metal.
static Texture2D g_black;
```

One more texture, and a very small one: a single black dot. `world_load_black` makes it, and `world_mute_metal` hands it out. Why it is needed is explained there.

```c
/** One warm lamp set high in each of the four rooms. */
static const float WORLD_LIGHT_POS[12] = {
    0.0f,
    3.5f,
    0.0f,  // room A
    0.0f,
    3.5f,
    -12.5f,  // room B
    12.5f,
    3.5f,
    -12.5f,  // room C
    12.5f,
    3.5f,
    0.0f,  // room D
};
```

Twelve floats that are really four positions: x, y, z, four times over. Read them three at a time. Each lamp is at the center of its room and 3.5 m up, half a meter below the 4 m ceiling. The shader's `uniform vec3 lightPos[4]` wants exactly this: twelve floats in a row. The one-number-per-line layout is the code formatter's doing; the comments mark where each lamp ends.

| Lamp | x | y | z | Room center (x, z) |
| ---- | - | - | - | ------------------ |
| 0 | 0.0 | 3.5 | 0.0 | A (0, 0) |
| 1 | 0.0 | 3.5 | -12.5 | B (0, -12.5) |
| 2 | 12.5 | 3.5 | -12.5 | C (12.5, -12.5) |
| 3 | 12.5 | 3.5 | 0.0 | D (12.5, 0) |

```c
/** The colour of each of the four room lamps, a warm near-white. */
static const float WORLD_LIGHT_COLOR[12] = {
    1.0f,
    0.96f,
    0.88f,
    ...
};
```

Four colours, each red 1.0, green 0.96, blue 0.88. Full red, a little less green, less blue again: white leaning toward yellow. That is the colour of a warm light bulb. All four lamps are the same.

```c
static void world_light(Shader shader)
{
    int pos = GetShaderLocation(shader, "lightPos");
    int color = GetShaderLocation(shader, "lightColor");
```

`world_light` gives a shader its four lamps. First it asks for the locations of the two array uniforms by name.

```c
    SetShaderValueV(shader, pos, WORLD_LIGHT_POS, SHADER_UNIFORM_VEC3, 4);
    SetShaderValueV(shader, color, WORLD_LIGHT_COLOR, SHADER_UNIFORM_VEC3, 4);
}
```

Then it copies the two tables in. The `V` version of the call sets an array. The last two arguments say "each item is a `vec3`, and there are 4 of them", so raylib copies 4 × 3 = 12 floats. An array's name is already a pointer to its first item, so no `&` is needed. The lamps never move, so this is done once at load time and never again. Without these two lines every lamp would sit at (0, 0, 0) with the colour black, and the highlights would vanish.

```c
static void world_load_level_shader(void)
{
    g_level_shader = LoadShader("shaders/level.vs", "shaders/level.fs");
```

`LoadShader` reads the two text files, hands them to the GPU's compiler, and links the results into one shader. Yes: your shaders are compiled **when the game starts**, every time. If one has a mistake, raylib prints a `WARNING` with the GPU compiler's message and line number, and falls back to its plain default shader. The two paths are relative, so they are looked up from the working directory. `main.c` deals with that.

```c
    g_level_shader.locs[SHADER_LOC_MAP_ALBEDO] = GetShaderLocation(g_level_shader, "texture0");
    g_level_shader.locs[SHADER_LOC_MAP_NORMAL] = GetShaderLocation(g_level_shader, "texture2");
    g_level_shader.locs[SHADER_LOC_MAP_ROUGHNESS] = GetShaderLocation(g_level_shader, "texture3");
    g_level_shader.locs[SHADER_LOC_MAP_EMISSION] = GetShaderLocation(g_level_shader, "lightmap");
```

The second half of the join from Part 7. Each line says "the picture in **this** material slot belongs to **this** name in the shader".

| Line | Slot | Shader name | Needed? |
| ---- | ---- | ----------- | ------- |
| 1 | ALBEDO (0) | `texture0` | raylib would have found this name itself. Writing it out makes the join plain to read. |
| 2 | NORMAL (2) | `texture2` | The same. |
| 3 | ROUGHNESS (3) | `texture3` | **Yes.** raylib does not look for this name. |
| 4 | EMISSION (5) | `lightmap` | **Yes.** This is the line that sends the lightmap to the shader. |

Delete the fourth line and `locs[SHADER_LOC_MAP_EMISSION]` stays at -1. The lightmap texture is still loaded, but no sampler is ever pointed at it.

```c
    g_level_view = GetShaderLocation(g_level_shader, "viewPos");
    g_level_baked = GetShaderLocation(g_level_shader, "baked");
```

Look up and keep the two locations that are needed every frame.

```c
    world_light(g_level_shader);
}
```

Set the four lamps. The shader is now complete.

```c
static void world_crisp(void)
{
    for (int i = 0; i < g_level.materialCount; i++)
        for (int m = 0; m < 12; m++) {
```

`world_crisp` makes every texture of the level look sharp and steady at a distance. Two loops, one inside the other: `i` walks the materials and `m` walks the twelve map slots of each.

```c
            Texture2D *t = &g_level.materials[i].maps[m].texture;
            if (t->id == 0) continue;
```

`t` points at the texture in slot `m` of material `i`. A texture's `id` is the number the GPU knows it by. An `id` of 0 means the slot is empty. `continue` skips the rest of this turn of the loop and goes on to the next slot.

```c
            GenTextureMipmaps(t);
            SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);
        }
}
```

These two lines cure two different faults. Both are explained just below.

### What shimmering do mipmaps cure?

Stand at one end of a room and look at the far end of the checker floor. Out there, one pixel of your screen covers many pixels of the texture. (A pixel of a texture is called a **texel**.) Which one of those texels should the screen pixel show? Without help, the GPU picks just one. Take one step, and it picks a different one. A black texel, then a cream one, then black. The far floor sparkles and crawls as you move. That fault is called **aliasing**.

A **mipmap** is a chain of smaller copies of a texture, each half the width of the one before, each made by averaging the one before:

```
   1024 -> 512 -> 256 -> 128 -> 64 -> 32 -> 16 -> 8 -> 4 -> 2 -> 1
   level 0                                                     level 10

   eleven pictures in all
```

`GenTextureMipmaps` makes that chain. Now when a screen pixel covers 8 × 8 texels, the GPU reads the copy that is one eighth the size, where one texel already **is** the average of those 64. The far floor goes calm. The cost is one third more memory.

### What does anisotropic filtering cure?

Mipmaps bring a fault of their own. A floor seen at a low angle is squashed in one direction only: a screen pixel covers a patch of texture that is long and thin. A mipmap can only shrink both directions together, so the GPU must pick a small copy to suit the long direction, and the floor turns to a blur a few meters ahead of you.

**Anisotropic filtering** fixes that. ("Anisotropic" means "not the same in every direction".) Instead of one read from a small copy, the GPU takes several reads from a sharper copy, spread along the long thin patch, and averages them. `TEXTURE_FILTER_ANISOTROPIC_16X` allows up to 16 reads. The floor stays sharp into the distance and still does not shimmer.

| Setting | Far floor |
| ------- | --------- |
| Neither | Sharp, but sparkles and crawls |
| Mipmaps only | Steady, but blurred at low angles |
| Mipmaps and anisotropic filtering | Steady and sharp |

### Why do some materials need a black picture?

A material in a `.glb` file says how metallic it is in two ways: a **number** and a **picture**. The two are meant to be multiplied. raylib keeps the number in the slot's `value` and the picture in the slot's `texture`.

| Material | Number (`value`) | Picture raylib puts in slot 1 |
| -------- | ---------------- | ----------------------------- |
| floor, ceiling, wall, wainscot, stone, lamp | 0 | plain white |
| trim, crate | 1 | its own grey metalness map |

The shader reads only the picture. It never sees the number. For the trim and the crate that is fine: the number is 1, and multiplying by 1 changes nothing. (The crate's map is black: wood is not a metal.) For the other six, the number says "not a metal at all" but the white picture says "fully metal". The cure is to make the picture agree with the number: where the number is 0, put a black picture in the slot.

```c
static void world_load_black(void)
{
    Image dot = GenImageColor(1, 1, BLACK);
    g_black = LoadTextureFromImage(dot);
    UnloadImage(dot);
}
```

`GenImageColor` makes a picture in memory: 1 texel wide, 1 texel high, black. An `Image` lives in ordinary memory, where the CPU is. `LoadTextureFromImage` copies it to the GPU as a `Texture2D`, which a shader can sample. `UnloadImage` then frees the copy in ordinary memory, which is no longer needed. One texel is enough, because every UV reads the same black.

```c
void world_mute_metal(Model model)
{
    for (int i = 0; i < model.materialCount; i++) {
        MaterialMap *map = &model.materials[i].maps[MATERIAL_MAP_METALNESS];
```

Walk every material of the model. `map` points at that material's slot 1. There is no `static` here: the function is declared in `world.h`, because other modules load models of their own and need it too. `model` is passed by value, but `materials` and `maps` are pointers, so writing through `map` changes the real material.

```c
        if (map->value == 0.0f) map->texture = g_black;
    }
}
```

If the material's number is 0, put the black dot in its slot. A material with any other number keeps its own picture. Leave this function out and the floor and walls are shaded as if they were metal: `base` darkens them, and `f0` takes on their own colour.

```c
static void world_load_model(void)
{
    g_level = LoadModel("assets/level.glb");
    world_crisp();
    world_mute_metal(g_level);
```

`LoadModel` reads the `.glb`, sends the eight meshes to the GPU, and loads every texture into its material slot. Then `world_crisp` sharpens those textures. Then `world_mute_metal` swaps in the black picture where it is needed. It comes after `world_crisp` so that no mipmaps are made for the dot, which has no smaller sizes to make.

```c
    for (int i = 0; i < g_level.materialCount; i++) {
        g_level.materials[i].shader = g_level_shader;
    }
}
```

Every material comes out of `LoadModel` with raylib's plain default shader. This loop swaps in yours. This is the moment the level stops being the flat viewer picture of Weeks 13 to 16. Notice that the shader must already be loaded when this runs.

```c
static void world_load_lightmap(void)
{
    g_lightmap = LoadTexture("assets/lightmap.png");
    SetTextureFilter(g_lightmap, TEXTURE_FILTER_BILINEAR);
```

Load the lightmap, and set its filter to **bilinear**: when a spot falls between four texels, blend the four. That makes baked shadows soft-edged instead of blocky.

The lightmap gets no mipmaps, on purpose. It is an **atlas**: thousands of unrelated patches packed side by side, the floor of room A next to the side of a crate in room C. A mipmap averages neighbours. Averaged across a patch edge, a bright floor would leak into a dark crate. Baked light also changes slowly from texel to texel, so it does not shimmer in the first place.

```c
    for (int i = 0; i < g_level.materialCount; i++) {
        g_level.materials[i].maps[MATERIAL_MAP_EMISSION].texture = g_lightmap;
    }
}
```

The first half of the join from Part 7. Put the one lightmap into the EMISSION slot of **every** material. All eight materials share it, because the lightmap UVs of the whole level were packed into one square.

```c
void world_load(void)
{
    world_load_level_shader();
    world_load_black();
    world_load_model();
    world_load_lightmap();
}
```

The public loader: four steps, and their order matters.

| Step | Must come after | Why |
| ---- | --------------- | --- |
| Shader | The window is open | Only an open window has a GPU to compile for |
| Black picture | The window is open | It is a texture, and a texture lives on the GPU |
| Model | The shader and the black picture | Each material is given the shader, and some are given the black picture |
| Lightmap | The model | The lightmap is put into the model's materials. It also must come after `world_crisp`, or it would be given mipmaps too. |

```c
void world_unload(void)
{
    UnloadModel(g_level);
    UnloadTexture(g_lightmap);
    UnloadTexture(g_black);
    UnloadShader(g_level_shader);
}
```

Give back what was loaded: the model with its meshes, then the lightmap and the black picture, then the shader. `UnloadModel` does not free the textures in the material slots, because two models may share one. The lightmap and the black picture were made by you, so you free them.

```c
void world_collide(Vector3 *pos, float radius)
{
    for (int i = 0; i < WORLD_BOX_COUNT; i++) {
        box_push(WORLD_BOXES[i], pos, radius);
    }
}
```

**Week 19.** For every box in the table, push the player out of it. That is the whole of the game's wall collision, and you will take it apart line by line next week. This week nothing calls it, which is why you can walk through walls.

```c
static void world_set_view(Camera3D camera)
{
    float eye[3] = { camera.position.x, camera.position.y, camera.position.z };
    SetShaderValue(g_level_shader, g_level_view, eye, SHADER_UNIFORM_VEC3);
}
```

Send the camera's position to the shader's `viewPos`. The three parts are copied into a plain array of three floats, because that is the shape `SHADER_UNIFORM_VEC3` expects. The player moves, so this runs every frame. Without it `viewPos` would stay at (0, 0, 0), and the highlights on the floor would behave as if your eye were buried at the middle of room A however far you walked.

```c
static void world_set_baked(int on)
{
    SetShaderValue(g_level_shader, g_level_baked, &on, SHADER_UNIFORM_INT);
}
```

Set the shader's `baked` switch to 1 or 0. `&on` is the address of the parameter: `SetShaderValue` always takes a pointer to the data, even for one `int`.

```c
void world_draw(Camera3D camera)
{
    world_set_view(camera);
    world_set_baked(1);
    DrawModel(g_level, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    world_set_baked(0);
}
```

The public draw, four lines:

| Line | What it does |
| ---- | ------------ |
| `world_set_view(camera);` | Tell the shader where the eye is. |
| `world_set_baked(1);` | Switch the lightmap path on. |
| `DrawModel(g_level, ...);` | Draw all eight meshes at the origin, at scale 1.0, with no tint. For each mesh raylib sets `mvp`, `matModel`, `matNormal` and `colDiffuse`, binds the material's textures as in Part 7, and tells the GPU to draw. |
| `world_set_baked(0);` | Switch the lightmap path off again. |

The last line looks pointless this week, since nothing else is drawn. It is a courtesy to whoever draws next. From Week 20 a door is drawn with this same shader, and a door has no lightmap. Leaving the switch at 0 means a prop is lit correctly without having to ask.

```c
Shader world_textured_shader(void)
{
    return g_level_shader;
}
```

Hand the shader to another file. `g_level_shader` is `static`, so no other file can name it. This small function is the one door through which it can be borrowed. A function like this, that only returns a private value, is called a **getter**. Nothing calls it this week.

### `box.h` and `box.c`

`world.c` includes `box.h` and calls `box_push`, so both files must be in the folder for the program to build. They are copied unchanged from `engine/`. Here they are in full. **They are Week 19's lesson.** Read them now if you like; next week walks every line.

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: box.h
 * Desc: A flat, axis-aligned box on the floor, and the one job it does:
 *       push a walking circle back out of itself.
 * Created: 2026-12-30
 */

#ifndef BOX_H
#define BOX_H

#include <raylib.h>

/** @brief A rectangle on the floor, given by its low and high X and Z. */
typedef struct Box {
    float min_x;  // The smaller X edge, in meters.
    float min_z;  // The smaller Z edge, in meters.
    float max_x;  // The larger X edge, in meters.
    float max_z;  // The larger Z edge, in meters.
} Box;

/**
 * @brief Push a circle out of the box, the short way, if it is inside.
 * @param box The solid box to stay out of.
 * @param pos The circle center; its X and Z are moved, its Y left alone.
 * @param radius How far the circle reaches, in meters.
 * @return Nothing.
 */
void box_push(Box box, Vector3 *pos, float radius);

#endif /* BOX_H */
```

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: box.c
 * Desc: A flat, axis-aligned box on the floor, and the one job it does:
 *       push a walking circle back out of itself.
 * Created: 2026-12-30
 */

#include "box.h"

#include <math.h>

/**
 * @brief Move the point to the nearer edge of the grown box.
 * @param pos The point to move; its X and Z may change.
 * @param lx The low X edge of the grown box.
 * @param hx The high X edge of the grown box.
 * @param lz The low Z edge of the grown box.
 * @param hz The high Z edge of the grown box.
 * @return Nothing.
 */
static void box_resolve(Vector3 *pos, float lx, float hx, float lz, float hz)
{
    float px = fminf(pos->x - lx, hx - pos->x);
    float pz = fminf(pos->z - lz, hz - pos->z);
    if (px < pz) {
        pos->x = (pos->x - lx < hx - pos->x) ? lx : hx;
    }
    else {
        pos->z = (pos->z - lz < hz - pos->z) ? lz : hz;
    }
}

void box_push(Box box, Vector3 *pos, float radius)
{
    float lx = box.min_x - radius, hx = box.max_x + radius;
    float lz = box.min_z - radius, hz = box.max_z + radius;
    if (pos->x <= lx || pos->x >= hx || pos->z <= lz || pos->z >= hz) {
        return;
    }
    box_resolve(pos, lx, hx, lz, hz);
}
```

| Piece | In one line (Week 19 has the rest) |
| ----- | ---------------------------------- |
| `Box` | A rectangle on the floor: four floats. One row of `WORLD_BOXES` is one `Box`. |
| `box_push` | Grow the box by the player's radius. If the player's center is outside the grown box, do nothing. If inside, call `box_resolve`. |
| `box_resolve` | Move the center to whichever edge of the grown box is nearest. |

`player.h` and `player.c` are also in the folder, unchanged since Week 12. They are not printed again.

---

## Part 9: The Game That Uses It

### What does a frame do this week?

```
   +------------------------- one frame --------------------------+
   |  UPDATE                                                      |
   |    player_turn                  aim with the mouse           |
   |    player_walk                  walk with W, A, S, D         |
   |    (world_collide)              NOT YET: Week 19             |
   |  DRAW                                                        |
   |    world_draw                   the lit level           NEW  |
   |    game_hud                     hint text and crosshair NEW  |
   +--------------------------------------------------------------+
```

`game.h`, `game.c` and `main.c` are cut down from the finished game in `engine/`. Every function that is here has the same name, and the same place in the file, that it has in the finished game. Each later week only adds.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 18: the player walking the lit,
 *       textured level, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
} Game;

/**
 * @brief Open the window, load the level, and reset.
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
| `#include <raylib.h>` | raylib's types and functions, for every file that includes `game.h`. |
| `#include "player.h"` | The struct below holds a `Player`, so it must know the type. |
| `typedef struct Game {` ... `} Game;` | The one struct that holds the whole game. This week it has one field. By the end of the book it has more than twenty. |
| `Player player;` | The player from Week 12: a position, a yaw and a pitch. |
| `game_start`, `game_run`, `game_stop` | Begin, loop, end. `main` calls only these three. |

Notice the level is **not** in the `Game` struct. It lives in `world.c`, in the `g_` variables. The game cannot change the level. It can only ask for it to be loaded and drawn.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 18: the player walking the lit,
 *       textured level, run as one loop.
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
    InitWindow(1600, 900, "C From Zero - Week 18: The Level");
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
 * @brief Draw the whole 3D scene: the level.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    EndMode3D();
}

/**
 * @brief Draw a clean crosshair at the center of the screen.
 * @return Nothing.
 */
static void game_crosshair(void)
{
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
    Color c = (Color){ 240, 240, 240, 230 };
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
}

/**
 * @brief Draw the screen overlay: the controls hint, then the crosshair.
 * @return Nothing.
 */
static void game_hud(void)
{
    DrawText("Mouse aim, WASD move", 20, 20, 18, GRAY);
    game_crosshair();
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
    game_draw_world(camera);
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
    world_unload();
    CloseWindow();
}
```

### Breaking Down `game.c`

Each function is named in bold, in the order it appears in the file.

**The includes**

```c
#include "game.h"

#include "world.h"
```

The file's own header, then `world.h` for the level's five functions. `game.h` already brought in `player.h` and `raylib.h`.

**`game_open_window`**

| Line | What it does |
| ---- | ------------ |
| `SetConfigFlags(FLAG_MSAA_4X_HINT);` | Asks for smoother edges on every triangle. It must come before the window opens. |
| `InitWindow(1600, 900, "...");` | Opens a window 1600 pixels wide and 900 tall, with this title. From this line on there is a GPU to talk to. |
| `SetTargetFPS(60);` | Asks for 60 frames a second, so `dt` is near 1/60. |
| `DisableCursor();` | Hides the mouse pointer and keeps it inside the window, so the mouse can aim. |

**`game_reset`**

```c
    player_init(&game->player);
```

Put the player at the start: the middle of room A, eyes 1.7 m up, facing toward negative Z. It is a function of its own, with one line, because the finished game resets far more than the player here.

**`game_move`**

```c
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
```

Aim, then walk. Both are Week 12's functions, unchanged. In the finished game the very next line is:

```c
    world_collide(&game->player.position, PLAYER_RADIUS);
```

That one call is what keeps the player out of the walls. It is left out this week on purpose. Week 19 adds it, and takes it apart.

**`game_update`**

```c
    game_move(game, dt);
```

The update half of a frame. This week it is one call. Later weeks add the E key, pick-ups and combat below it.

**`game_draw_world`**

```c
    BeginMode3D(camera);
    world_draw(camera);
    EndMode3D();
```

Everything between `BeginMode3D` and `EndMode3D` is drawn in 3D through the camera. The camera is used twice, for two different things. `BeginMode3D` uses it to build the matrices that become `mvp`. `world_draw` uses its position for `viewPos`.

**`game_crosshair`**

A **crosshair** is the small mark at the middle of the screen that shows where you are aiming.

```c
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
```

The center of the screen, in pixels: (800, 450) for this window.

```c
    Color c = (Color){ 240, 240, 240, 230 };
```

A near-white colour. The fourth number is alpha: 230 out of 255, so it is very slightly see-through.

```c
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
```

Four short lines: left, right, up and down. Each starts 5 pixels from the center and ends 13 pixels from it, so there is a gap in the middle.

```c
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
```

A dot of radius 2 in the gap. `DrawCircleV` takes the center as a `Vector2` of floats, so the two `int` values are cast.

```
                |
                |
          ----  .  ----        each arm is 8 pixels long
                |              and starts 5 pixels out
                |
```

**`game_hud`**

```c
    DrawText("Mouse aim, WASD move", 20, 20, 18, GRAY);
    game_crosshair();
```

A **HUD** (heads-up display) is the flat text and shapes drawn on top of the 3D view. One grey line of help, 20 pixels in and 20 down, 18 pixels tall, and then the crosshair.

**`game_draw`**

| Line | What it does |
| ---- | ------------ |
| `Camera3D camera = player_camera(&game->player);` | Build the camera from the player's position, yaw and pitch (Week 12). |
| `BeginDrawing();` | Start the frame. |
| `ClearBackground((Color){ 8, 10, 14, 255 });` | Wipe it to a very dark blue-grey. You only see this colour where no level is drawn. |
| `game_draw_world(camera);` | The 3D level. |
| `game_hud();` | The flat overlay, on top. It comes after the 3D, so it is never hidden by it. |
| `EndDrawing();` | Show the finished frame, and wait so the game holds 60 frames a second. |

**`game_frame`**

```c
    game_update(game, GetFrameTime());
    game_draw(game);
```

One frame: update, then draw. `GetFrameTime` gives `dt`, the seconds the last frame took.

**`game_start`**

```c
    game_open_window();
    world_load();
    game_reset(game);
```

The order is not a choice. `world_load` compiles a shader and sends meshes and textures to the GPU, and none of that can happen until `InitWindow` has run.

**`game_run`**

```c
    while (!WindowShouldClose()) {
        game_frame(game);
    }
```

The game loop from Week 10: run frames until the window is closed or Esc is pressed.

**`game_stop`**

```c
    (void)game;
    world_unload();
    CloseWindow();
```

Give back the level, then close the window, the reverse of the order they were made. The first line is new. This week `game_stop` has nothing in the `Game` struct to free, so its parameter `game` is not used, and `-Wextra` warns about a parameter that is never used. `(void)game;` uses it in a way that does nothing: it reads the value and throws it away. It tells the compiler, and the reader, "yes, I know". The parameter stays because `game.h` promises it, and from Week 20 the function needs it to unload the door model.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 18 game: step into the engine folder for the
 *       assets, open the game, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 18 game: walk the lit level.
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

The one `Game` variable. It lives in `main` for the whole run of the program.

```c
    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
```

`world.c` asks for four files by **relative paths**: `shaders/level.vs`, `shaders/level.fs`, `assets/level.glb` and `assets/lightmap.png`. A relative path has no leading `/` and is looked up from the **working directory**, the folder the program is "standing in". Those files are not in `WEEK018`. They are next door, in `engine`. Read the line from the inside out:

| Piece | What it gives |
| ----- | ------------- |
| `GetApplicationDirectory()` | The folder that holds the program itself, ending in a slash: `.../CFZME/WEEK018/` |
| `TextFormat("%s../engine", ...)` | Works like `printf` but hands the text back instead of printing it: `.../CFZME/WEEK018/../engine` |
| `ChangeDirectory(...)` | Makes that folder the working directory |

In a path, `..` means "the folder above". So `WEEK018/../engine` is "up out of `WEEK018`, then down into `engine`". After this line, `assets/level.glb` means `engine/assets/level.glb`. Without it every load would fail and you would see an empty dark window. And because the line starts from where the **program** is, not from where **you** are, it works whichever folder you launch from.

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
# Build the program of this week: the player walking the lit level.
#
# BRIEF:
# make        builds level, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := level

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week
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
| `PROGRAM := level` | The name of the program to build. |
| `CC := cc` | The compiler: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on every warning, and look for headers such as `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS raylib needs for windows, input, sound and graphics. The `\` joins the first line to the next. |
| `SOURCES := main.c game.c world.c player.c box.c` | Every C file of the week. `world.c` and `box.c` are new. Leave `box.c` out and the linker says `box_push` is an undefined symbol, even though nothing you run calls it: `world.c` mentions it, so it must exist. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `level`. |
| `$(PROGRAM): $(SOURCES)` | `level` depends on the five C files. If any is newer than `level`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the rule's target, `level`. This line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says `all` and `clean` are names of jobs, not of files. |

> **Look deeper:** the two shader files are not in `SOURCES`. `cc` never sees them. They are plain text that your running program reads and hands to the GPU's own compiler. Change a shader and you do not need `make` at all: just run `./level` again.

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the player walking the lit level.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, level.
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
SOURCES="main.c game.c world.c player.c box.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o level
echo "Built: level"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./level
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="..."` and `FRAMEWORKS="..."` | The same two lists as in the `Makefile`. |
| `cc -std=c17 ... -o level` | The same compile-and-link command, written out in full. |
| `echo "Built: level"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./level; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 11: Build and Run It

From the `WEEK018` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o level
```

Now run it:

```
./level
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** `world_load` does three things in order. Which file names do you expect to see in the log, and in which order?

raylib prints about 150 lines as it loads. Here are the ones that matter, in order. The start of the folder path is different on every Mac, so it is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../CFZME/WEEK018/../engine
INFO: FILEIO: [shaders/level.vs] Text file loaded successfully
INFO: FILEIO: [shaders/level.fs] Text file loaded successfully
INFO: SHADER: [ID 4] Vertex shader compiled successfully
INFO: SHADER: [ID 5] Fragment shader compiled successfully
INFO: SHADER: [ID 6] Program shader loaded successfully
INFO: TEXTURE: [ID 3] Texture loaded successfully (1x1 | R8G8B8A8 | 1 mipmaps)
INFO: FILEIO: [assets/level.glb] File loaded successfully
INFO: MODEL: [assets/level.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 1
INFO:     > Materials count: 8 (+1 default)
INFO: TEXTURE: [ID 4] Texture loaded successfully (1024x1024 | R8G8B8 | 1 mipmaps)
INFO: TEXTURE: [ID 5] Texture loaded successfully (1024x1024 | GRAYSCALE | 1 mipmaps)
INFO: TEXTURE: [ID 6] Texture loaded successfully (1024x1024 | GRAYSCALE | 1 mipmaps)
INFO: TEXTURE: [ID 7] Texture loaded successfully (1024x1024 | R8G8B8 | 1 mipmaps)
INFO: TEXTURE: [ID 4] Mipmaps generated automatically, total: 11
INFO: FILEIO: [assets/lightmap.png] File loaded successfully
INFO: TEXTURE: [ID 36] Texture loaded successfully (4096x4096 | R8G8B8 | 1 mipmaps)
```

| Line | What it proves |
| ---- | -------------- |
| `Working Directory: .../WEEK018/../engine` | The `ChangeDirectory` line in `main.c` ran, and ran first. |
| `[shaders/level.vs]` and `[shaders/level.fs]` | `world_load_level_shader` found both files. |
| `Vertex shader compiled`, `Fragment shader compiled` | The GPU's compiler accepted your GLSL, just now, at run time. |
| `Program shader loaded` | The two were linked into one shader. |
| `[assets/level.glb]` ... `Materials count: 8 (+1 default)` | `world_load_model` ran. Eight materials from Blender, plus one raylib always adds. |
| `[ID 3]` ... `1x1` | `world_load_black` made the black dot. |
| Texture IDs 4 to 7 | The first material's four pictures: colour, then two `GRAYSCALE` ones (roughness and metalness, split as the note in Part 6 said), then the normal map. The pattern repeats for the other materials. |
| `Mipmaps generated automatically, total: 11` | `world_crisp` ran. Eleven sizes, from 1024 down to 1, as the diagram in Part 8 showed. |
| `[assets/lightmap.png]` ... `4096x4096` ... `1 mipmaps` | `world_load_lightmap` ran last. One mipmap means only the full-size picture: no chain, on purpose. |

Every line says `INFO`. A line that says `WARNING` and names a file means the file was not found. A `WARNING` that names a shader means the GLSL did not compile, and the lines after it carry the GPU compiler's own error message.

Now walk:

1. You start in the middle of room A. Look around with the mouse. The floor shines where a lamp reflects in it, and the shine slides as you turn. That is the specular term, and `viewPos`.
2. Look up. The lamp panel is bright, and the ceiling is brightest around it.
3. Walk to a crate in a corner. The floor darkens softly around its base. That is the lightmap.
4. Walk at a wall and keep going. You pass straight through. There is no collision yet.
5. The four doorways are open holes with a frame. Doors come in Week 20.

---

## Part 12: Watch It Run

These five pictures are of **this week's program**. Each was taken by a copy of it that keeps its window hidden, places the player at a chosen spot, and saves a frame to a file.

![The start of the game: a checker floor, a pedestal, an open framed doorway ahead and wooden crates left and right.](img/WEEK018-FIG01.png)

**Figure 1.** The view at the start, from the middle of room A. Look for:

- The grey hint text at the top left and the small white crosshair in the exact middle. That is all of `game_hud`.
- The checkered floor running away from you. It stays sharp into the distance, through the doorway and across the next room. `world_crisp` is there so that it also stays steady while you move.
- The pedestal just in front of you, with a dark riveted top, and two stacked wooden crates in each far corner.
- The open doorway straight ahead, in a black frame. There is no door in it yet. Through it you can see room B, its ceiling lamp as a small white bar, and its own pedestal.
- The bright patch on the floor at the lower right. It is a highlight: lamp light bouncing off the polished floor toward your eye.
- The walls are pale plaster above a darker band, and the ceiling is dark with black beams across it.

![Looking up at a square glowing lamp panel in a dark ceiling crossed by black beams.](img/WEEK018-FIG02.png)

**Figure 2.** Looking up from a corner of room A. Look for:

- The lamp: a square white panel in a black frame. It is the brightest thing in the picture, bright enough that the tone map has taken it to plain white.
- The ceiling is lighter in a pool around the lamp and darker toward the edges. Nothing in the shader works that out. It is baked into the lightmap.
- The black beams crossing the ceiling, with small pale rivets along them. The rivets are not modeled. They come from the textures.
- The tops of two framed doorways at the bottom of the picture.

![Two stacked wooden crates in the corner of a room on a checker floor.](img/WEEK018-FIG03.png)

**Figure 3.** The crates in a corner of room A. Look for:

- The planks of the crates. Each crate shows its boards running one way on one face and the other way on the next. The colour is the albedo picture.
- The floor and the lower wall get darker as they near the crates and the corner. There is no hard edge to the darkness. That is a **soft shadow**, and it comes entirely from the lightmap: the crates block part of the lamp's light from reaching the floor behind them.
- The wall above the dark rail is evenly lit, with a fine speckled texture.
- The crosshair resting on the lower crate.

![The same starting view with the lightmap switched off: flat even light and blue-grey steel frames.](img/WEEK018-FIG04.png)

**Figure 4.** The same spot as Figure 1, with one change in a scratch copy of `world.c`: `world_set_baked(1)` was changed to `world_set_baked(0)`. The level is now lit by the dynamic four-lamp path, the one meant for props. Compare it with Figure 1 and look for:

- The light is flat. The ceiling is one even tone. In Figure 1 it is darker and uneven.
- The corners behind the crates are as bright as the middle of the wall. The soft shadows are gone, because this path has no idea that anything blocks a lamp.
- The door frame, the rails along the walls, the beams and the pedestal top are blue-grey steel tiles here. In Figure 1 they are almost black.
- The floor highlight at the lower right is still there. It comes from the four lamps in both paths.

Figure 4 is not wrong, but it is the look of an older game. The difference between the two pictures is what Week 17's bake bought you.

> **Look deeper:** why is the steel trim almost black in Figure 1? In the baked path nearly all of a surface's light is `base * light`, and `light` comes from the lightmap. The lightmap records only diffuse light, and where it is dark, the surface is dark. I checked by painting the lightmap alone onto the screen, which is Exercise 3: on the floor and walls it is nearly white, and on the trim it is black except for small pale dots where the rivets are. So the bake recorded almost no light for the trim. The most likely reason is that the trim is a metal in Blender. A metal reflects almost no diffuse light, and a diffuse bake records only diffuse light. That last step is my reading of the result, not something I traced through Cycles.

![A view from inside a wall: a tall black shape close by on the left and a lit room beyond.](img/WEEK018-FIG05.png)

**Figure 5.** This one was taken with the player placed **inside** the wall between rooms A and B, looking into room B. Nothing stopped that. Look for:

- The room beyond is drawn perfectly well: its lamp at the top right, its pedestal, its crates.
- The tall black shape on the left is very close to the camera. From where the camera stands, a post of the doorway's frame is about a meter and a half away in that direction, and that is most likely what it is.
- The wall you are standing in is not in the way. raylib does not draw the back of a triangle, which is called **back-face culling**. From inside a wall you see only the backs of its faces, so you see none of it.

Next week `world_collide` makes this picture impossible to take.

---

## Your Turn

Several exercises change a shader. Do not edit the files in `engine/shaders`. Copy `engine/shaders/level.fs` to `WEEK018/my.fs`, and in your `WEEK018/world.c` change the second path in `LoadShader` to `"../WEEK018/my.fs"`. (The working directory is `engine`, so `..` climbs out of it.) After a change to `my.fs` you only need to run `./level` again.

**1. Easy: your own crosshair.** In `game_crosshair`, change the colour to a bright green and make each arm 12 pixels long instead of 8. Which numbers did you change?

**2. Easy: no tone map.** In `my.fs`, change the last line of `main` so it skips `tone_map`: `finalColor = vec4(pow(color, vec3(1.0 / 2.2)), 1.0);`. Predict first: which parts of Figure 1 will change most? Run it and look at the floor highlight and at a lamp.

**3. Medium: see the lightmap.** In `my.fs`, inside the `if (baked == 1)` block, add `color = light;` as the last line of the block. You are now painting the baked light alone, with no textures. Walk round. Where is it brightest? Where is it darkest? What colour is it on the steel trim?

**4. Medium: the switch.** Put `my.fs` aside and use the real shader again. In `world_draw`, change `world_set_baked(1)` to `world_set_baked(0)`. You should get Figure 4. Then walk into room B and look back. Name two things that are wrong with the light now.

**5. Medium: no mipmaps.** In `world_load_model`, comment out the call `world_crisp();`. Rebuild. Stand at the start and look at the far end of the floor through the doorway, then walk slowly forward. What do you see out there? Put the line back.

**6. Hard: paint the metalness.** In `my.fs`, change the last line of `main` to `finalColor = vec4(vec3(metal), 1.0);`. Each pixel is now as bright as its metalness: white is metal, black is not. Predict which surfaces will be white, then run it. Next, in `world_load_model`, comment out the call `world_mute_metal(g_level);`, rebuild, and run again. Which surfaces changed colour, and why did the others stay as they were? Put the line back.

**7. Game: where am I?** Add a second line to the HUD that shows the player's X and Z, to one decimal place, such as `x 3.2  z -6.1`. `game_hud` will need the game passed to it. Then walk into the middle of a wall and read the numbers. Find that wall's row in `WORLD_BOXES`. You have just done by hand what `box_push` does next week.

---

## Review

1. What five things does every vertex of `level.glb` carry?
2. How often does the vertex shader run, and how often does the fragment shader? What is the one job each must do?
3. What is a varying, and what does the GPU do to it between the two shaders?
4. What is a uniform? Name three that your C code sets in `world.c`.
5. Why does the shader raise the albedo and the lightmap to the power 2.2, and raise the final colour to the power 1/2.2?
6. What does `dot(n, l)` tell you, and why is it wrapped in `max(..., 0.0)`?
7. The lightmap line ends `* LIGHT_RANGE`. Why, and what must it always match?
8. What is the difference between the baked path and the dynamic path, and which kind of object is each for?
9. Two things join the lightmap texture to the name `lightmap` in the shader. What are they, and why is the EMISSION slot used?
10. What fault do mipmaps cure, what fault does anisotropic filtering cure, and why does the lightmap get neither?

The answers are at the end of the book.

---

## Key Takeaways

1. A model is meshes plus materials. A material is a shader plus slots for pictures.
2. A shader is a program for the GPU. The vertex shader places each corner. The fragment shader colours each pixel.
3. Values pass from vertex shader to fragment shader as varyings, and the GPU blends them across each triangle.
4. C talks to a shader through uniforms: look up the location by name once, then set the value.
5. A texture reaches a shader in two steps: put it in a material slot, and tell the shader which name belongs to that slot.
6. Do light sums in linear. Decode pictures with the power 2.2 on the way in, and encode with 1/2.2 on the way out.
7. The dot product of the normal and the direction to a lamp is the heart of lighting.
8. Static things can use baked light: slow to make, free to use, with soft shadows and bounced light. Moving things need dynamic light: worked out each frame, and much simpler.
9. A game shader is a mix of real physics, good approximations and plain tricks. Know which is which.
10. Mipmaps stop far textures shimmering. Anisotropic filtering keeps them sharp at low angles.
11. Keep a module's data private and offer a few functions. The game cannot break the level; it can only load it and draw it.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **ACES** | A film-industry standard look; the shader's tone map is a short fit to its curve. |
| **Albedo** | The plain colour of a surface, with no light or shadow on it. |
| **Aliasing** | Sparkling or crawling when one screen pixel covers many texels and shows only one. |
| **Ambient** | A small amount of light added everywhere so nothing is pure black. |
| **Anisotropic filtering** | Several texture reads spread along a slanted patch, so low-angle surfaces stay sharp. |
| **Atlas** | One picture holding many unrelated patches side by side. |
| **Attenuation** | Light getting weaker with distance. |
| **Back-face culling** | Not drawing triangles that face away from the camera. |
| **Baking** | Working light out once, ahead of time, and storing it in a picture. |
| **Bilinear** | Blending the four nearest texels when a spot falls between them. |
| **Bitangent** | An arrow in the surface along the texture's V, at right angles to the normal and the tangent. |
| **Cook-Torrance** | The highlight formula: D × G × F over 4 × ndv × ndl. |
| **CPU** | The processor that runs your C program. |
| **Crosshair** | The small mark at the middle of the screen that shows where you aim. |
| **Diffuse** | Light that soaks in, takes the surface's colour and scatters every way. |
| **Dot product** | One number that says how well two arrows line up. |
| **Dynamic** | Lighting worked out fresh every frame. |
| **Emission** | Light a surface gives off by itself; also the material slot the lightmap borrows. |
| **Filmic** | Behaving like camera film: bright values are squeezed, not cut off. |
| **Fragment** | One pixel of one triangle. |
| **Fresnel effect** | Surfaces reflect more at low angles. |
| **Gamma** | The bend between the stored sRGB scale and the linear one; here the power 2.2. |
| **Getter** | A function that only returns a private value. |
| **GGX** | The formula used for how the tiny mirrors of a surface are tilted. |
| **GLSL** | The OpenGL Shading Language, the C-like language shaders are written in. |
| **GPU** | The graphics processor, which runs shaders. |
| **Half vector** | The direction halfway between the eye and the lamp. |
| **Highlight** | The bright spot of specular light on a shiny surface. |
| **HUD** | Heads-up display: flat text and shapes drawn over the 3D view. |
| **Interpolating** | Blending corner values across a triangle. |
| **Lightmap** | A picture that stores baked light. |
| **Lightmap UVs** | The second set of texture coordinates, giving each surface its own patch of the lightmap. |
| **Linear** | A brightness scale on which twice the number means twice the light. |
| **Location** | The number the GPU gives a uniform, used to set it from C. |
| **Material** | What a surface is made of: in raylib, a shader plus twelve material maps. |
| **Material map** | One slot of a material that can hold one texture. |
| **Matrix** | A grid of numbers that moves, turns or scales a point. |
| **Mesh** | A list of triangles. |
| **Metalness** | Whether a surface is a metal, from 0.0 to 1.0. |
| **Microfacets** | The microscopic mirrors a surface is modeled as. |
| **Mipmap** | A chain of smaller, averaged copies of a texture. |
| **Model matrix** | The matrix that places a model in the world. |
| **Normal** | An arrow of length one sticking straight out of a surface. |
| **Normal map** | A picture whose colours are directions, faking small bumps. |
| **PBR** | Physically based rendering: describing surfaces by albedo, roughness, metalness and normal. |
| **Prop** | An object in the level that is not part of the walls and floor. |
| **Radiance** | The light arriving from a lamp. |
| **Rasterizing** | Turning a triangle into the pixels it covers. |
| **Relative path** | A file path with no leading slash, looked up from the working directory. |
| **Relief** | How far small details stand out from a surface. |
| **Roughness** | How rough or polished a surface is, from 0.0 to 1.0. |
| **Sample** | To read a texture's colour at a UV. |
| **Schlick's approximation** | A cheap fifth-power formula for the Fresnel effect. |
| **Shader** | A small program that runs on the GPU. |
| **Soft shadow** | A shadow with no hard edge. |
| **Specular** | Light bounced off the top of a surface like a mirror. |
| **sRGB** | The bent brightness scale image files use. |
| **Static** | Never moving. |
| **Swizzling** | Picking parts of a vector with letters, such as `.rgb`. |
| **Tangent** | An arrow of length one lying in the surface along the texture's U. |
| **Tangent frame (TBN)** | The tangent, bitangent and normal together. |
| **Texel** | One pixel of a texture. |
| **Tone mapping** | Smoothly squeezing unlimited light into the 0 to 1 a screen can show. |
| **Uniform** | A shader value set from C, the same for every vertex and pixel of one draw. |
| **Varying** | A value passed from the vertex shader to the fragment shader, blended across the triangle. |
| **Vertex** | One corner of a triangle, with its attributes. |
| **Vertex attribute** | One of the values a vertex carries, such as its position or normal. |
| **Working directory** | The folder a running program looks in for relative paths. |

---

Next: [Week 18a — Every Line and Every Step in LLDB](WEEK018a.md).
