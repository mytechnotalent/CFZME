## Week 13

### Review answers

1. The **3D Viewport**, where you see and build the scene. The **Outliner**, which lists every object by name. The **Properties** editor, which shows the settings of the selected object and the scene. The **Timeline**, for things that move over time, which this book does not use.
2. **Orbit** swings your view round the scene. **Pan** slides it sideways or up and down. **Zoom** moves it nearer or further away. None of them changes the scene. They only move you, the viewer.
3. **G** grabs (moves). **S** scales. **R** rotates. Each can be followed by an axis letter and a typed number. **X** deletes what is selected. **N** opens the side panel with Location, Rotation, Scale and Dimensions. **Tab** switches between Object Mode and Edit Mode.
4. After `S 0.5` the mesh is still 2 m, and the object carries a note, Scale 0.5, that says "show me at half size". Applying the scale bakes the stretch into the mesh, so the vertices really move, and sets Scale back to 1. The level script uses `box.data.transform(...)` because it changes the vertices directly and leaves the object's scale at (1, 1, 1). Later tools that measure the mesh, such as the edge rounding and the texture layout, then work in true meters and are not stretched.
5. A fraction made by halving, such as 1/2, 1/4 or 1/8, or a sum of those, such as 0.375. A computer stores numbers in binary, so these fit a `float` exactly, while a number such as 0.1 can only be stored as something close to it. With exact numbers, a place worked out in two different ways comes out the same both times. Faces that should touch do touch, and the two halves of a mirrored room match exactly.
6. **Z** is up in Blender's window. **Y** is up in raylib and in glTF. This project builds with Y as up from the start, so a number is the same in Blender, in the file and in C. That depends on exporting with **+Y Up** unticked, which in a script is `export_yup=False`. The price is that the scene looks tipped on its side in Blender's window.
7. **Indentation.** The lines of a block are set in by four spaces under a line that ends with a colon. The block ends where the indentation ends. There are no braces.
8. It is true only when the file is the one being run, and false when the file is imported by another file. So `main()` runs in the first case and not in the second. `build_box.py` imports `build_level.py` to borrow `clear_scene` and `add_box`. Because `build_level.py` ends with those two lines, the import defines its functions without building and exporting the whole game level.
9. `LoadModel` reads a model file, fills memory with its meshes and materials, copies the meshes to the graphics card, and returns a `Model`. `DrawModel` draws every mesh of a model at a position, a scale and a tint. `UnloadModel` gives back the memory and the copies on the graphics card. `LoadModel` must come after `InitWindow` because the connection to the graphics card does not exist until the window is open.
10. `argc` is 2. `argv[0]` is `"./viewer"`, the program itself. `argv[1]` is `"out/level.glb"`. `game_model_path` tests `argc` first because `argv[1]` only holds a word when `argc` is more than 1. With no word typed, `argv[1]` is a null pointer, and passing it on as a file name would be a bug.

### Your Turn: worked solutions

**1. Easy: a bigger lid.** One row of `PARTS` changes:

```python
    ("Lid", (0.0, 1.125, 0.0), (0.75, 0.25, 0.75), (0.15, 0.45, 0.80)),
```

Half of 0.75 is 0.375, so the lid reaches 0.375 each way on X and Z. Its height did not change, so its Y values did not either. The script prints:

```
Lid: low (-0.375, 1.0, -0.375) high (0.375, 1.25, 0.375)
```

0.75 is 1/2 + 1/4 and 0.375 is 1/4 + 1/8, so both are binary fractions and the numbers are exact.

**2. Easy: a different colour.** Only the last tuple of the crate's row changes. Green is little red, a lot of green, little blue:

```python
    ("Crate", (0.0, 0.5, 0.0), (1.0, 1.0, 1.0), (0.10, 0.60, 0.20)),
```

Any three numbers from 0 to 1 work. The center and the size are untouched, so the `Crate:` line that `report` prints is the same as before.

**3. Medium: break the rule and see it.**

```python
    ("Lid", (0.0, 1.15, 0.0), (0.5, 0.3, 0.5), (0.15, 0.45, 0.80)),
```

The script prints:

```
Crate: low (-0.5, 0.0, -0.5) high (0.5, 1.0, 0.5)
Lid: low (-0.25, 0.9999999999999999, -0.25) high (0.25, 1.2999999999999998, 0.25)
```

The lid's bottom is at 0.9999999999999999, not 1.0. Neither 1.15 nor 0.3 is a binary fraction, so each is stored a little wrong, and `1.15 - 0.3 / 2.0` does not land on 1.0. The crate's top is at exactly 1.0, so the lid now sinks a tiny way **into** the crate. You cannot see so small an overlap in this scene. But a level has hundreds of such joins, and a check that asks "are these two faces at the same height?" would now answer no. The X and Z values are still clean, because 0.5 and 0.25 are binary fractions.

**4. Medium: a second crate.** One crate to the left and its mirror image to the right:

```python
    ("CrateL", (-2.5, 0.5, 0.0), (1.0, 1.0, 1.0), (0.80, 0.40, 0.10)),
    ("CrateR", (2.5, 0.5, 0.0), (1.0, 1.0, 1.0), (0.80, 0.40, 0.10)),
```

The two rows differ only in the sign of X, which is what makes them mirror images. The script prints two more lines:

```
CrateL: low (-3.0, 0.0, -0.5) high (-2.0, 1.0, 0.5)
CrateR: low (2.0, 0.0, -0.5) high (3.0, 1.0, 0.5)
```

Each box in the table is one mesh and has one material of its own, so the viewer's log now says:

```
INFO:     > Meshes count: 5
INFO:     > Materials count: 5 (+1 default)
```

No line of the script below the table changed. The `for` loop in `build` runs five times now.

**5. Medium: say what is loaded.** `game_hud` needs the game, so its signature, its comment and its one call all change:

```c
/**
 * @brief Draw the screen overlay: the controls hint and the mesh count.
 * @param game The game to read the model from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);
    DrawText(TextFormat("Meshes: %d", game->model.meshCount), 20, 44, 18, GRAY);
}
```

and in `game_draw`:

```c
    game_hud(game);
```

`TextFormat` works like `printf` but hands back the finished text. `%d` is filled with `meshCount`. The second line is drawn 24 pixels below the first so that they do not overlap.

**6. Hard: one model, drawn twice.** The two draws of one copy move into a helper that takes the three things that differ:

```c
/**
 * @brief Draw one copy of the model, solid and then as black lines.
 * @param game The game that owns the model.
 * @param at Where to put the copy's origin, in meters.
 * @param scale How much bigger or smaller to draw it.
 * @param tint The colour to multiply the model's colours by.
 * @return Nothing.
 */
static void game_draw_copy(Game *game, Vector3 at, float scale, Color tint)
{
    DrawModel(game->model, at, scale, tint);
    DrawModelWires(game->model, at, scale, BLACK);
}
```

`game_draw_world` then calls it twice:

```c
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    game_draw_copy(game, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    game_draw_copy(game, (Vector3){ 10.0f, 0.0f, 0.0f }, 0.5f, RED);
    EndMode3D();
}
```

The model was loaded once and is drawn twice. The second copy's origin is 10 m along +X, which is to your right at the start. Its scale is 0.5, so its crate is half a meter on each edge. The tint multiplies: red times the crate's orange leaves a darker red, and red times the lid's blue leaves almost black, because the lid has very little red in it. This is how the finished game draws one door model in four doorways.

**7. Game: by hand, start to finish.** One table that works, with Y as up. The top is 1 m by 0.5 m and 0.125 m thick, and its upper face is at 0.75 m. Each leg is 0.125 m square and 0.625 m tall.

| Object | Location (X, Y, Z) | Dimensions (X, Y, Z) |
| ------ | ------------------ | -------------------- |
| `Top` | 0, 0.6875, 0 | 1, 0.125, 0.5 |
| `LegA` | -0.4375, 0.3125, -0.1875 | 0.125, 0.625, 0.125 |
| `LegB` | 0.4375, 0.3125, -0.1875 | 0.125, 0.625, 0.125 |
| `LegC` | -0.4375, 0.3125, 0.1875 | 0.125, 0.625, 0.125 |
| `LegD` | 0.4375, 0.3125, 0.1875 | 0.125, 0.625, 0.125 |

For each box: **Shift+A**, **Mesh > Cube**, type the Dimensions and the Location in the N panel, press **Ctrl+A** and choose **Scale**, then **F2** to name it.

Check the numbers the way the chapter did. A leg's top is its center plus half its height: 0.3125 + 0.3125 = 0.625. The table top's bottom is 0.6875 - 0.0625 = 0.625. They meet exactly. A leg's outer face is at 0.4375 + 0.0625 = 0.5, which is the edge of the 1 m top. The four legs differ only in the signs of X and Z, so the table is symmetric both ways. Every number is a binary fraction: 0.4375 is 7/16 and 0.6875 is 11/16.

Export with **File > Export > glTF 2.0**, **Format** set to **glTF Binary (.glb)** and **+Y Up** unticked, to `WEEK013/out/table.glb`. Then, from the `WEEK013` folder:

```
./viewer out/table.glb
```

The table stands at the origin, so you start 3 m back from it, looking over its top. There is no floor in this file unless you added one, and you will not fall: the viewer has no gravity.
