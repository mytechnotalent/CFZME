## Week 17

### Review answers

1. To **bake** light is to work it out once, ahead of time, with a slow and correct method (the Cycles path tracer), and to save the answer in a picture. The game gains soft shadows and bounced light that it could never work out 60 times a second, and at play time it pays only the tiny cost of reading a pixel from a picture.
2. **Direct light** travels from the lamp straight to a surface. **Indirect light** has bounced off at least one surface first; each bounce makes it weaker and gives it some of that surface's colour. The ceiling is lit only by indirect light, because the lamps shine down. The side of a crate that faces away from the lamp is another.
3. A lamp with a size can be partly hidden. From some places on the floor you see the whole lamp past the edge of an object, from some you see none of it, and in a strip between them you see part of it and get part of its light. That strip is the soft edge. A lamp that was a single point would be either seen or not seen, and the edge would be sharp.
4. The Week 16 UVs **tile**: they run far past 1.0, so thousands of places on the level share one pixel of a texture. A lightmap must hold a different brightness for every place, so each bit of surface needs its own private patch of the picture, between 0 and 1, with no two faces overlapping.
5. `active_render` marks the UV layer the textures use when the mesh is drawn, and the one written first into the glTF. `active` marks the layer that tools write to and that the bake uses. When `light_uv` has finished, `UVMap` has `active_render` and `Light` has `active`.
6. `transform_apply` moves an object's origin to the world's zero point and rewrites every corner so nothing visibly moves. After it, the stored numbers are true world positions. Without it, the joined level's origin was the origin of the first box, `Case0Head`, at height 3.0625. The floor's top face was stored at height -3.0625, `hidden_face` compared that with the world-space limit 0.0, judged the floor to be outside the rooms and deleted it, along with most of the level. The bake came out black.
7. By the face's **normal**. Both faces have their center on the boundary y = 0. The floor's top face has a normal that points up, into the room (y is +1), so the test `face.normal[k] < -0.5` is false and the face stays. The wall's bottom face has a normal that points down, out of the room (y is -1), so the test is true and the face is deleted.
8. The main lamp hangs just under the lamp panel and shines down, away from it, so no direct light touches the panel. The weak `Up` lamp, one tenth as strong, shines onto the panel's underside so that the panel bakes bright and looks like a glowing light fitting.
9. The bake writes into the picture of the **active Image Texture node** of each material. `bake_light` adds a node holding the lightmap picture to every material and makes it the active node. All eight materials point at the same picture.
10. A PNG cannot hold a value above 1.0, and the baked light goes well above it; saved as it is, everything from 1.0 up would be clipped to the same value. Dividing by `LIGHT_RANGE` (4.0) fits light from 0 to 4 into the file's 0 to 1. The shader reads a texel, undoes the file's sRGB curve with `pow(..., 2.2)`, and multiplies by its own `LIGHT_RANGE` of 4.0 to get the light back. The two constants must be equal.

### Your Turn: worked solutions

**1. Easy: read the health report.** The line from a quick bake:

```
lightmap lit texels 447518 percentiles 10/50/90/99/max [0.0328, 0.2409, 1.1189, 4.5566, 43.7256]
```

The **50th percentile** (0.2409) tells you whether the level is too dark: it is the middle value of all the light. The **99th percentile** (4.5566) tells you about clipping: it is a little above `LIGHT_RANGE`, which is 4.0, so a little more than one value in a hundred will be clipped. The last number (43.7256) is the single brightest texel, a lamp panel.

**2. Easy: a rougher bake.**

```
make SIZE=512 SAMPLES=4
```

The lines that mattered, from a real run:

```
quick bake: 512 pixels a side, 4 samples
lightmap faces 9433
lightmap lit texels 115254 percentiles 10/50/90/99/max [0.024, 0.2399, 1.0696, 6.5128, 73.0939]
stage bake_light      0.72 s
density 6.9 pixels per meter, 14.5 cm per pixel
lit pixels 115240 of 262144 (44.0%)
light read back: median 0.2399, brightest 4.0001
```

What changed a lot: the number of lit texels (about a quarter of the 1024 bake's), the density (half), and the bake time. What hardly changed: the face count (the level is the same) and the middle value of the light, 0.2399 against 0.2409. The top percentiles jump about (6.5 and 73), because with only 4 samples a single lucky ray can make one texel far too bright. In Preview the picture has the same layout as Figure 5 but is much grainier and blockier. You can still see the pool of light in each floor square, so even this bake shows where the light falls.

**3. Medium: direct light only.** In `main` of `light_figs.py`:

```python
    shot(1, 0)
    shot(2, 1)
```

With exactly one bounce the ceiling, its beams and the far side of the crate all appear. They are lit by light that hit the floor or a wall once and came back. So most of what the eye misses in Figure 1 is restored by the **first** bounce. Compared with the 8-bounce picture, the ceiling and the shaded side of the crate are a little darker, because light that needs two or more bounces to arrive is still missing. Each later bounce adds less than the one before.

**4. Medium: a cooler lamp.** In the copy's `main`:

```python
    bl.LAMP_WATTS = bl.LAMP_WATTS / 2.0
    start = time.perf_counter()
    bl.build()
```

`add_lamps` reads `LAMP_WATTS` from the module when it runs, so the lamps are made with 350 and 35 watts. A real run printed:

```
lightmap lit texels 447388 percentiles 10/50/90/99/max [0.0164, 0.1205, 0.5595, 2.2789, 21.8628]
light read back: median 0.1205, brightest 4.0001
```

The 50th percentile went from 0.2409 to 0.1205: exactly half. Every number in the list halved. Light adds up in a straight line: half the power from every lamp means half the direct light on every surface, so half the light to bounce, at every bounce. The 99th percentile is now 2.28, below the range, so far fewer texels are clipped.

**5. Medium: how much is clipped?**

```python
def report_clipped(path: Path) -> None:
    """Print the share of lit pixels that were clipped at the range.

    Args:
        path: The lightmap PNG to read.

    Returns:
        None.
    """
    image = bpy.data.images.load(str(path))
    px = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    top = px.reshape(-1, 4)[:, :3].max(axis=1) * bl.LIGHT_RANGE
    lit = top[top > 1e-5]
    clipped = lit[lit >= 3.99]
    print(f"clipped {len(clipped)} of {len(lit)} lit pixels ({100.0 * len(clipped) / len(lit):.2f}%)")
```

Call it as the last line of `main`:

```python
    report_clipped(OUT / "assets" / "lightmap.png")
```

A real run of the quick bake printed:

```
clipped 8045 of 447486 lit pixels (1.80%)
```

`top` is the brightest of the three colours of each pixel, turned back into light. The test is `>= 3.99` and not `== 4.0` because stored decimals are never exact. The same count on the game's own 4096 lightmap gives 92,670 of 6,284,633 lit pixels, which is 1.47%.

**6. Hard: break it on purpose.** Add `import bmesh` at the top of the copy, then:

```python
def join_level_broken() -> bpy.types.Object:
    """Join the level as the engine does, but forget to apply the transforms.

    Returns:
        The joined level, with most of its faces wrongly deleted.
    """
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    level = bpy.context.active_object
    level.name = "Level"
    lo = (-bl.HALF, 0.0, -bl.PITCH - bl.HALF)
    hi = (bl.PITCH + bl.HALF, bl.WALL_H, bl.HALF)
    bm = bmesh.new()
    bm.from_mesh(level.data)
    dead = [f for f in bm.faces if bl.hidden_face(f, lo, hi)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(level.data)
    bm.free()
    return level
```

and in `main`, after the `bl.setup_cycles = quick_cycles` line:

```python
    bl.join_level = join_level_broken
```

A real run printed:

```
lightmap faces 1777
lightmap lit texels 169091 percentiles 10/50/90/99/max [0.0001, 0.001, 0.026, 7.9875, 23.4891]
surface 1554.1 square meters on 59.2% of the image
light read back: median 0.0010, brightest 4.0001
```

Only 1,777 faces survive: 9,660 less the 7,883 that Week 17a counted. The middle value of the light is 0.001, against 0.2409 for a healthy bake. The picture is black, apart from a few bright texels near the lamps. The script gave no error. Only the numbers show that anything is wrong, which is why `save_light` prints them. Note that the line must go **before** the `timed` loop, so the stopwatch wraps your function and not the engine's.

**7. Game: a darker corner.** A crate is 1 m wide. From the table in Part 3, a 512 lightmap has 6.9 texels per meter, so the top of a crate is about **7 texels** wide. The game's 4096 lightmap has about 55 texels per meter, so the same crate top is about **55 texels** wide. One texel of the 512 lightmap covers 14.5 cm, so it cannot show a shadow detail smaller than about 15 cm: the thin dark line where a moulding meets a wall, or the soft edge of a crate's shadow, would be smeared across one or two blocky texels. That is why the quick bake is for checking where the light falls, and the full-size bake is for the game.
