## Week 16

### Review answers

1. A **mesh** is the shape of an object: its corners, edges and faces. A **material** is a description of the mesh's surface: its colour, how shiny it is, whether it is metal, and how bumpy. The same mesh can look like wood or steel, depending only on its material.
2. **Base colour** is the colour that light picks up when it goes into the surface and scatters back out. **Roughness** says how much the surface scatters the light that bounces off it: 0 gives a sharp mirror highlight, 1 spreads it so wide you see none. **Metalness** says whether a texel is metal: a metal swallows the light that goes in and tints the light that bounces off. The **normal** map says which way the surface leans at each texel, so a flat face is lit as if it had grooves and bumps.
3. A colour picture is stored on the bent **sRGB** scale, and Blender unbends it when it reads it, which is right for a colour. The other three pictures are **data**: a stored 0.5 must be used as exactly 0.5. `"Non-Color"` tells Blender to leave those numbers alone. Without it, a roughness of 0.5 would be read as about 0.21 and every surface would come out too shiny.
4. It sets the Principled BSDF's `Metallic` socket to the flat value from `SURFACES`, which is `0.0` for the floor, and adds no node and no wire. It knows because it builds the path the metalness file would have with `tex_path` and asks the disk with `path.exists()`. For `Tiles074` that is `False`, so the `else` branch runs.
5. Because the level is exported to a glTF file, and glTF's materials have no multiply node: just one picture for the colour. Blender's exporter does not carry a multiply node between the picture and `Base Color` into the file, so a node tint would be lost and the game would show the untinted picture. Multiplying the pixels and saving a new picture makes the tint part of the picture itself, which every program understands.
6. U is the across direction of a texture and V is the up direction. A UV pair says where on the picture a corner of a face sits. They run from 0 to 1 so that they do not depend on the size of the picture: the same UVs work for a 1K picture and a 4K one.
7. Texel density is how many texels cover one meter of surface. The rule is to keep it the same everywhere, so that no surface looks sharp next to a blurred one. In the level it is 512 texels a meter (1024 texels over 2 m), and about 341 on the floor (1024 over 3 m).
8. The marble picture holds six squares a side. With a 3 m tile each square is 3 / 6 = 0.5 m, a binary fraction like every other size in the level; with 2 m it would be a third of a meter. The 0.25 m shift slides the checker a quarter of a meter so that a **square**, not a joint line, is centered on each room's center. The rooms are 12.5 m apart, which is exactly 25 squares, so it works for all four, and each room's floor is a mirror image of itself.
9. Their material keys are in `SQUARE`. Each wall is built from several boxes that butt together end to end with flush faces, and the walls butt against the floor and the ceiling. A bevel on each box would turn every one of those hidden joints into a visible groove. Nobody sees the outer corners of the shell, and a bevel costs triangles (108 for a box against 12), so the shell is left square.
10. The viewer has no lighting. raylib's default drawing only looks up the base colour texel for each pixel. It never reads the roughness, metalness or normal maps and never asks where a lamp is. A metal has no colour of its own, only reflections, so with nothing to reflect the trim shows its raw base colour picture, which is pale blue-grey. With no lamp there is no shadow and no bright or dark side. **Week 17** bakes the light into a lightmap, and **Week 18** writes the shader that uses all four maps with that light.

### Your Turn: worked solutions

**1. Easy: read a file name.** `TEX_DIR` is `engine/textures`. The set's folder is `Concrete044C`. The f-string gives `Concrete044C_1K-JPG_Roughness.png`. So:

```
engine/textures/Concrete044C/Concrete044C_1K-JPG_Roughness.png
```

Check it from the `CFZME` folder with `ls engine/textures/Concrete044C/`. The file is in the list.

**2. Easy: what does each stage skip?** The changed line in `color_only`:

```python
        for name in ("Normal",):
```

The comma matters: `("Normal",)` is a tuple with one item, while `("Normal")` is just a string in brackets, and looping over a string gives its letters. Now only the normal map is unplugged. But look at the two lines after the loop: they still set `Roughness` and `Metallic` to flat defaults. A default is only used when nothing is plugged in, and the roughness and metalness wires are still in, so those two lines now do nothing for the sets that have the maps. In the new Figure 7 the floor is polished and the trim is dark metal, as in Figure 8. What is missing is the fine shading of the normal maps: the gaps between the planks and the grain of the plaster look painted on, not cut in.

**3. Medium: a new look for the walls.** In `build_stage`:

```python
    bl.clear_scene()
    bl.SURFACES["wall"] = ("Bricks066", 0.0, (1.0, 1.0, 1.0))
    mat = grey_materials() if stage == "grey" else bl.build_materials()
```

`bl.SURFACES` is the engine's own dictionary, living in memory for this one run of Blender. Changing an entry there changes what `build_materials` builds, without touching the file `engine/build_level.py`. `Bricks066` has `Color`, `Roughness` and `NormalGL` files and no `Metalness`, so `wire_metal` uses the flat `0.0`. The tint is all ones, so `tint_material` is skipped. The bricks get the default 2 m tile from `uv_box`, and because the UVs are world-projected they run across the joints between the wall boxes with no seam.

**4. Medium: do the UV sum.**

| Step | Value |
| ---- | ----- |
| World X | 12.5 |
| Add the shift 0.25 | 12.75 |
| Divide by the tile 3.0 | U = 4.25 |
| One square in U | 1 / 6 |
| U counted in squares | 4.25 × 6 = 25.5 |

25.5 squares means 25 whole squares and then half of the next one. So X = 12.5 is exactly the middle of a square. Room A's center gave 0.5 squares (U = 0.0833). The two differ by exactly 25 squares, which is the 12.5 m between the rooms divided by 0.5 m.

**5. Medium: big bevels.**

```python
    if stage == "bevel":
        bl.bevel_all(bl.SQUARE, 0.0625)
```

A 1/16 m bevel is 6 cm wide. On a 1 m crate it reads as a heavy, moulded edge, like a plastic toy box, and on thin pieces it is far too much: the baseboard stands only 0.0625 m proud of the wall, so a bevel that wide eats its whole thickness. Bigger is not better. A bevel should be about as big as the wear on the real thing.

With `bl.bevel_all()` and no arguments, `skip` is the empty tuple, so the floor, the ceiling and every wall box are bevelled too. Each wall box now has its own rounded ends. Where two wall boxes butt together, the two rounded ends meet and leave a thin V-shaped groove running up the wall, where before the faces were flush and the joint could not be seen. Look beside any doorway, where the wall stretches meet the piece above the door. That groove is the reason for `SQUARE`.

**6. Hard: count the meshes.** Replace `game_hud` in `game.c` with two functions, and pass the game to it from `game_draw`:

```c
/**
 * @brief Draw how many meshes and materials the loaded model holds.
 * @param game The game whose model to count.
 * @return Nothing.
 */
static void game_hud_count(Game *game)
{
    const char *text = TextFormat("Meshes: %d, Materials: %d", game->level.meshCount,
                                  game->level.materialCount);
    DrawText(text, 20, 44, 18, GRAY);
}

/**
 * @brief Draw the screen overlay: the controls hint and the model's counts.
 * @param game The game to describe.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    DrawText("Mouse aim, WASD move, Esc to quit", 20, 20, 18, GRAY);
    game_hud_count(game);
}
```

In `game_draw`, change `game_hud();` to `game_hud(game);`. `TextFormat` fills in the two `%d` places and hands back the finished text. The second line is drawn at y = 44, which is 24 pixels under the first. For `out/textured.glb` the counts are 194 meshes and 9 materials: the eight surfaces plus raylib's default material. Every function is still eight lines or fewer, and `python3 tools/check_standard.py WEEK016` still prints `standard: all clean`.

**7. Game: your own surface.** Suppose you chose a set called `Wood049`. After downloading the 1K-JPG zip and converting each picture you need, the folder is:

```
engine/textures/Wood049/
├── Wood049_1K-JPG_Color.png
├── Wood049_1K-JPG_NormalGL.png
└── Wood049_1K-JPG_Roughness.png
```

Those three are the least a set needs: `make_material` always loads `Color`, `Roughness` and `NormalGL`, and `wire_metal` copes when `Metalness` is missing. Then, in `build_stage`:

```python
    bl.SURFACES["crate"] = ("Wood049", 0.0, (1.0, 1.0, 1.0))
```

If Blender stops with an error that says it cannot find a file, compare the name in the error, letter by letter, with the name on disk: the set name must be the same in the folder, in the file names and in the table, and the files must end in `.png`.

Your credits note is one line: the set's name, "from ambientCG (https://ambientcg.com), CC0 1.0". What CC0 lets you do: use the pictures in anything, including a game you sell; change them; and pass them on. You do not have to ask, pay, or give credit. Giving credit anyway is good manners and a useful record.
