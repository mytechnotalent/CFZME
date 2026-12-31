# Week 24a: Every Line and Every Step in LLDB

This is the second notebook of [Week 24](WEEK024.md), *Building the Enemy: A Quadcopter Drone in Blender*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will count the meshes that came out of Blender, check that the drone and the rotor share one shader, catch all four rotors as they are placed, and watch two bits turn into two signs.

---

## The source code

The C code written for this week is in three files. `player`, `world` and `box` are unchanged copies from `engine/`. The Python of the week is in `build_drone_steps.py`, and in the drone functions of `engine/build_props.py`.

*(The comment blocks are left out of the C listings here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

#define VIEW_MOTOR_OFF 0.4375f
#define VIEW_ROTOR_Y 0.1640625f
#define VIEW_ROTOR_TURN 45.0f

typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model drone;    // The textured hunter-drone body.
    Model rotor;    // The textured rotor, drawn on each motor.
} Game;

void game_start(Game *game);

void game_run(Game *game);

void game_stop(Game *game);

#endif
```

### `game.c`

```c
#include "game.h"

#include "world.h"

static const Vector3 VIEW_SPOT = { 0.0f, 1.0f, -3.0f };

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 24: The Drone Model");
    SetTargetFPS(60);
    DisableCursor();
}

static void game_crisp_tex(Texture2D *t)
{
    if (t->id == 0) return;
    GenTextureMipmaps(t);
    SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);
}

static void game_crisp(Model model)
{
    for (int i = 0; i < model.materialCount; i++) {
        for (int m = 0; m < 12; m++)
            game_crisp_tex(&model.materials[i].maps[m].texture);
    }
}

static Model game_prop_model(const char *path)
{
    Model model = LoadModel(path);
    game_crisp(model);
    for (int i = 0; i < model.materialCount; i++)
        model.materials[i].shader = world_textured_shader();
    world_mute_metal(model);
    return model;
}

static void game_make_models(Game *game)
{
    game->drone = game_prop_model("assets/drone.glb");
    game->rotor = game_prop_model("assets/rotor.glb");
}

static void game_reset(Game *game)
{
    player_init(&game->player);
}

static void game_update(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
}

static void game_set_view(Camera3D camera)
{
    Shader shader = world_textured_shader();
    float eye[3] = { camera.position.x, camera.position.y, camera.position.z };
    SetShaderValue(shader, GetShaderLocation(shader, "viewPos"), eye, SHADER_UNIFORM_VEC3);
}

static void game_draw_floor(void)
{
    DrawPlane((Vector3){ 0.0f, -0.03125f, 0.0f }, (Vector2){ 24.0f, 24.0f },
              (Color){ 38, 42, 50, 255 });
    DrawGrid(24, 1.0f);
}

static void game_draw_rotor(Game *game, float sx, float sz)
{
    Vector3 at = { VIEW_SPOT.x + sx * VIEW_MOTOR_OFF, VIEW_SPOT.y + VIEW_ROTOR_Y,
                   VIEW_SPOT.z + sz * VIEW_MOTOR_OFF };
    DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, VIEW_ROTOR_TURN * sx * sz,
                (Vector3){ 1, 1, 1 }, WHITE);
}

static void game_draw_drone(Game *game)
{
    DrawModelEx(game->drone, VIEW_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);
    for (int i = 0; i < 4; i++)
        game_draw_rotor(game, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);
}

static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    game_set_view(camera);
    game_draw_floor();
    game_draw_drone(game);
    EndMode3D();
}

static void game_hud(void)
{
    DrawText("Mouse aim, WASD move: walk round the drone", 20, 20, 18, GRAY);
}

static void game_draw(Game *game)
{
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(game, camera);
    game_hud();
    EndDrawing();
}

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

### `main.c`

```c
#include "game.h"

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

### The drone in `engine/build_props.py`

These are the four functions that build the two models. The docstrings are left out here; they are in full in the notebook.

```python
MOTOR_OFF: float = 0.4375


def add_boom(name: str, sx: float, sz: float, material: bpy.types.Material) -> None:
    mid = MOTOR_OFF / 2.0
    boom = bl.add_box(name, (sx * mid, 0.0, sz * mid), (0.625, 0.0625, 0.09375), material)
    boom.rotation_euler = (0.0, -sx * sz * math.pi / 4.0, 0.0)


def drone_corner(mats: dict[str, bpy.types.Material], sx: float, sz: float) -> None:
    name = f"C{sx}{sz}"
    mx, mz = sx * MOTOR_OFF, sz * MOTOR_OFF
    add_boom(name + "Boom", sx, sz, mats["motor"])
    add_cyl(name + "Motor", (mx, 0.03125, mz), 0.078125, 0.15625, mats["prop"])
    add_cyl(name + "Bell", (mx, 0.125, mz), 0.0625, 0.03125, mats["gear"])
    add_cyl(name + "Leg", (mx, -0.140625, mz), 0.015625, 0.1875, mats["motor"])
    add_cyl(name + "Foot", (mx, -0.25, mz), 0.046875, 0.03125, mats["motor"])
    add_cyl(name + "Led", (mx, -0.0625, mz), 0.046875, 0.03125, mats["gear"])


def build_drone(mats: dict[str, bpy.types.Material]) -> None:
    add_cyl("Hull", (0.0, 0.0, 0.0), 0.25, 0.125, mats["shell"])
    add_cyl("Lid", (0.0, 0.078125, 0.0), 0.15625, 0.03125, mats["motor"])
    add_cyl("Puck", (0.0, 0.109375, 0.0), 0.0625, 0.03125, mats["gear"])
    add_cyl("Belly", (0.0, -0.078125, 0.0), 0.125, 0.03125, mats["motor"])
    add_ball("Camera", (0.0, -0.15625, 0.0), 0.09375, mats["motor"])
    add_cyl("Lens", (0.0, -0.25, 0.0), 0.046875, 0.03125, mats["prop"])
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            drone_corner(mats, sx, sz)


def build_rotor(mats: dict[str, bpy.types.Material]) -> None:
    add_cyl("Hub", (0.0, 0.0, 0.0), 0.03125, 0.046875, mats["gear"])
    bl.add_box("Blades", (0.0, 0.0, 0.0), (0.5625, 0.015625, 0.0625), mats["motor"])
```

---

## Every line in words

### `game.h`

- **`#ifndef GAME_H`, `#define GAME_H`, `#endif`** The header guard: include this file twice and the second copy is skipped.
- **`#include <raylib.h>`** Brings in the `Model` type.
- **`#include "player.h"`** Brings in the `Player` type.
- **`#define VIEW_MOTOR_OFF 0.4375f`** How far each motor is from the drone's center along X and along Z. It must match `MOTOR_OFF` in `build_props.py`.
- **`#define VIEW_ROTOR_Y 0.1640625f`** How high a rotor's center is above the drone's center: the bell's top plus half the hub.
- **`#define VIEW_ROTOR_TURN 45.0f`** How many degrees each still rotor is turned.
- **`typedef struct Game {`** Begins the struct that holds the whole viewer.
- **`Player player;`** The player: a position, a yaw and a pitch.
- **`Model drone;`** The drone body, loaded from `drone.glb`.
- **`Model rotor;`** One rotor, loaded from `rotor.glb` and drawn four times.
- **`} Game;`** Ends the struct and names the type `Game`.
- **`void game_start(Game *game);`** Declares the function that opens and loads everything.
- **`void game_run(Game *game);`** Declares the function that runs the frames.
- **`void game_stop(Game *game);`** Declares the function that unloads and closes.

### `game.c`

- **`#include "game.h"` and `#include "world.h"`** The file's own header, then the level's, for the shader.
- **`static const Vector3 VIEW_SPOT = { 0.0f, 1.0f, -3.0f };`** Where the drone hangs: 3 m ahead of the start and 1 m up. Private to this file and never changed.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 24: The Drone Model");`** Opens the window.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`DisableCursor();`** Hides the pointer and keeps it in the window for mouse look.
- **`if (t->id == 0) return;`** No texture in this slot: leave.
- **`GenTextureMipmaps(t);`** Makes smaller copies of the texture for distance.
- **`SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);`** Picks the sharpest filtering for slanted views.
- **`for (int i = 0; i < model.materialCount; i++) {`** For every material of the model.
- **`for (int m = 0; m < 12; m++)`** For each of its 12 texture slots.
- **`game_crisp_tex(&model.materials[i].maps[m].texture);`** Sharpen that slot's texture.
- **`Model model = LoadModel(path);`** Reads the `.glb` file: meshes, materials, textures.
- **`game_crisp(model);`** Sharpens all its textures.
- **`for (int i = 0; i < model.materialCount; i++)`** For every material again.
- **`model.materials[i].shader = world_textured_shader();`** Gives it the game's shader.
- **`world_mute_metal(model);`** Gives each material that is not a metal the black metalness picture (Week 18).
- **`return model;`** Hands the finished model back.
- **`game->drone = game_prop_model("assets/drone.glb");`** Loads the body and keeps it.
- **`game->rotor = game_prop_model("assets/rotor.glb");`** Loads the rotor and keeps it.
- **`player_init(&game->player);`** Puts the player at the start.
- **`player_turn(&game->player, dt);`** Aims the player with the mouse or the arrow keys.
- **`player_walk(&game->player, dt);`** Moves the player with W, A, S and D.
- **`Shader shader = world_textured_shader();`** Gets the game's shader.
- **`float eye[3] = { camera.position.x, camera.position.y, camera.position.z };`** Copies the camera's position into an array of three floats.
- **`SetShaderValue(shader, GetShaderLocation(shader, "viewPos"), eye, SHADER_UNIFORM_VEC3);`** Finds the shader's `viewPos` and writes the eye position into it.
- **`DrawPlane((Vector3){ 0.0f, -0.03125f, 0.0f }, (Vector2){ 24.0f, 24.0f }, (Color){ 38, 42, 50, 255 });`** Draws a dark floor 24 m square, 1/32 m below zero.
- **`DrawGrid(24, 1.0f);`** Draws 24 by 24 one-meter squares of lines at Y = 0.
- **`Vector3 at = { VIEW_SPOT.x + sx * VIEW_MOTOR_OFF, VIEW_SPOT.y + VIEW_ROTOR_Y, VIEW_SPOT.z + sz * VIEW_MOTOR_OFF };`** Works out where this rotor goes: the drone's center, moved out to one motor and up onto its bell.
- **`DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, VIEW_ROTOR_TURN * sx * sz, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the rotor there, turned +45 or -45 degrees about Y, full size, untinted.
- **`DrawModelEx(game->drone, VIEW_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);`** Draws the body at its spot, not turned.
- **`for (int i = 0; i < 4; i++)`** Four times, with `i` = 0, 1, 2, 3.
- **`game_draw_rotor(game, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);`** Draw one rotor. The right-hand bit of `i` picks `sx`; the left-hand bit picks `sz`.
- **`BeginMode3D(camera);`** Starts 3D drawing.
- **`game_set_view(camera);`** Tells the shader where the eye is.
- **`game_draw_floor();`** Draws the floor and grid.
- **`game_draw_drone(game);`** Draws the body and the four rotors.
- **`EndMode3D();`** Ends 3D drawing.
- **`DrawText("Mouse aim, WASD move: walk round the drone", 20, 20, 18, GRAY);`** The one-line hint.
- **`Camera3D camera = player_camera(&game->player);`** The camera for this frame.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near black.
- **`game_draw_world(game, camera);` and `game_hud();`** The 3D scene, then the text.
- **`EndDrawing();`** Shows the frame.
- **`game_update(game, GetFrameTime());`** Updates with the seconds since the last frame.
- **`game_draw(game);`** Draws.
- **`game_open_window(); world_load(); game_make_models(game); game_reset(game);`** Start-up, in the order that works: window, shader and level, the two models, reset.
- **`while (!WindowShouldClose()) { game_frame(game); }`** The game loop.
- **`UnloadModel(game->drone);` and `UnloadModel(game->rotor);`** Gives the two models back.
- **`game_drop_models(game); world_unload(); CloseWindow();`** Gives everything back and closes the window.

### `main.c`

- **`#include "game.h"`** Brings in `Game` and the three functions.
- **`Game game;`** The one variable that holds the whole viewer.
- **`ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));`** Steps from the program's folder into `../engine`, where the assets and shaders are.
- **`game_start(&game);`** Opens and loads everything.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Unloads and closes.
- **`return 0;`** Ends the program with success.

### The drone in `build_props.py`

- **`MOTOR_OFF: float = 0.4375`** How far each motor is from the hull's center along X and along Z.
- **`def add_boom(name, sx, sz, material) -> None:`** Begins the function that adds one boom.
- **`mid = MOTOR_OFF / 2.0`** Halfway out to the motor: the boom's own center.
- **`boom = bl.add_box(name, (sx * mid, 0.0, sz * mid), (0.625, 0.0625, 0.09375), material)`** Adds a box 0.625 long at that halfway point, lying along X, and keeps hold of it.
- **`boom.rotation_euler = (0.0, -sx * sz * math.pi / 4.0, 0.0)`** Turns it 45 degrees about Y, one way or the other, to lie along its diagonal.
- **`def drone_corner(mats, sx, sz) -> None:`** Begins the function that builds one corner.
- **`name = f"C{sx}{sz}"`** A name for the corner, such as `C1.0-1.0`.
- **`mx, mz = sx * MOTOR_OFF, sz * MOTOR_OFF`** The motor's X and Z for this corner.
- **`add_boom(name + "Boom", sx, sz, mats["motor"])`** The black boom.
- **`add_cyl(name + "Motor", (mx, 0.03125, mz), 0.078125, 0.15625, mats["prop"])`** The steel motor can.
- **`add_cyl(name + "Bell", (mx, 0.125, mz), 0.0625, 0.03125, mats["gear"])`** The gold bell on top of it.
- **`add_cyl(name + "Leg", (mx, -0.140625, mz), 0.015625, 0.1875, mats["motor"])`** The thin black leg under it.
- **`add_cyl(name + "Foot", (mx, -0.25, mz), 0.046875, 0.03125, mats["motor"])`** The black foot at the leg's lower end.
- **`add_cyl(name + "Led", (mx, -0.0625, mz), 0.046875, 0.03125, mats["gear"])`** The gold LED under the motor.
- **`def build_drone(mats) -> None:`** Begins the function that builds the whole body.
- **`add_cyl("Hull", (0.0, 0.0, 0.0), 0.25, 0.125, mats["shell"])`** The red hull at the center.
- **`add_cyl("Lid", (0.0, 0.078125, 0.0), 0.15625, 0.03125, mats["motor"])`** The black lid on top.
- **`add_cyl("Puck", (0.0, 0.109375, 0.0), 0.0625, 0.03125, mats["gear"])`** The gold puck on the lid.
- **`add_cyl("Belly", (0.0, -0.078125, 0.0), 0.125, 0.03125, mats["motor"])`** The black plate underneath.
- **`add_ball("Camera", (0.0, -0.15625, 0.0), 0.09375, mats["motor"])`** The black camera ball, its top sunk into the belly.
- **`add_cyl("Lens", (0.0, -0.25, 0.0), 0.046875, 0.03125, mats["prop"])`** The steel lens at the bottom of the ball.
- **`for sx in (-1.0, 1.0):`** For the -X side, then the +X side.
- **`for sz in (-1.0, 1.0):`** For the -Z side, then the +Z side.
- **`drone_corner(mats, sx, sz)`** Build that corner. Four calls in all.
- **`def build_rotor(mats) -> None:`** Begins the function that builds one rotor.
- **`add_cyl("Hub", (0.0, 0.0, 0.0), 0.03125, 0.046875, mats["gear"])`** The gold hub, exactly at the center so the rotor spins about it.
- **`bl.add_box("Blades", (0.0, 0.0, 0.0), (0.5625, 0.015625, 0.0625), mats["motor"])`** Both blades as one thin black bar through the hub.

### `build_drone_steps.py`

- **`#!/usr/bin/env python3`** The shebang: this is a Python 3 script.
- **`r"""Build the hunter drone step by step ..."""`** The module's docstring.
- **`from __future__ import annotations`** Lets the type hints use the newest style.
- **`import sys`, `from collections.abc import Callable`, `from pathlib import Path`, `import bpy`** The search-path list, the type hint for a function, the path tool, and Blender.
- **`HERE: Path = Path(__file__).resolve().parent`** The folder this script is in.
- **`sys.path.insert(0, str(HERE.parent / "engine"))`** Adds `../engine` to the front of Python's search list.
- **`import book_render as br`, `import build_level as bl`, `import build_props as bp`** The three engine modules, under short names.
- **`IMG: Path = HERE / "img"` and `OUT: Path = HERE / "out"`** Where figures and models are written.
- **`FLOOR_Y: float = -0.625`** The height of the studio floor.
- **`REACH: float = 1.0` and `ROTOR_REACH: float = 0.5`** Rough sizes for placing the lights.
- **`ROTOR_BEVEL: float = 0.00390625`** The rotor's 1/256 m bevel.
- **`HIGH`, `LOW`, `FRONT`, `ABOVE`, `BELOW`, `ROTOR_AT`** Six camera positions, each an x, y, z in meters.
- **`LENS: float = 35.0`** The focal length of every camera, in millimeters.
- **`NEAR: str = "C1.0-1.0"`** The name of the corner nearest the camera.
- **`CLAY: dict[...] = {...}`** One plain colour for each of the four material keys.
- **`STAGES: tuple[...] = (...)`** Six rows: the name prefixes to show, and the camera to use.
- **`def clay(name, rgb)`** Begins the function that makes one clay material.
- **`mat = bpy.data.materials.new(name)`** Makes a new material.
- **`mat.use_nodes = True`** Turns on its nodes.
- **`bsdf = mat.node_tree.nodes["Principled BSDF"]`** Finds the surface node.
- **`bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)`** Sets its colour, fully solid.
- **`bsdf.inputs["Roughness"].default_value = 0.55`** Makes it matte.
- **`return mat`** Hands the material back.
- **`return {key: clay(f"Clay{key}", rgb) for key, rgb in CLAY.items()}`** One clay material for each key, stored under that same key.
- **`return [obj for obj in bpy.data.objects if obj.type == "MESH"]`** Every mesh object in the scene.
- **`br.set_world()`** A soft grey background.
- **`if floor:` and `br.add_ground(FLOOR_Y)`** Lay the floor, if asked.
- **`k = (reach / 1.3) ** 2`** A scale for the lights' power.
- **The three `br.add_area(...)` lines** A main light, a softer light on the other side, and a light from below.
- **`br.add_camera(camera_at, (0.0, 0.0, 0.0))`** Places a camera aimed at the center.
- **`bpy.context.scene.camera.data.lens = LENS`** Sets its focal length.
- **`br.render(str(IMG / f"WEEK024-FIG{number:02d}.png"))`** Renders to a numbered file.
- **`for part in parts:` and `part.hide_render = not part.name.startswith(prefixes)`** Hides every part whose name does not begin with one of the prefixes.
- **`bl.clear_scene()`** Empties the scene.
- **`bp.build_drone(clay_materials())`** Builds the whole drone in clay with the engine's function.
- **`parts = meshes()`** Lists the drone's parts, before the floor exists.
- **`studio(REACH, True)`** Sets up the lights and the floor.
- **`for number, (prefixes, camera_at) in enumerate(STAGES, start=1):`** For each stage, counted from 1.
- **`show_only(parts, prefixes)` and `shot(number, camera_at)`** Show that stage's parts and take the picture.
- **`out = OUT / f"{name}.glb"`** The file to write, in this week's `out` folder.
- **`bpy.ops.export_scene.gltf(...)`** Exports one `.glb` with Y kept as up, with tangents, normals and UVs.
- **`print(f"wrote {out}")`** Says the file was written.
- **`builder(bp.prop_materials())`** Makes the real materials and calls the builder.
- **`bl.bevel_all(width=bevel)`** Rounds the edges and shades smooth.
- **`bl.uv_all()`** Lays out the UVs, skipping parts marked `own_uv`.
- **`print(f"{name}: {len(meshes())} meshes")`** Prints how many parts were built.
- **`export(name)`** Writes the model.
- **`build("drone", bp.build_drone, bl.BEVEL)`** Builds and exports the real drone.
- **`shot(7, FRONT)`, `shot(8, ABOVE)`** Two pictures with the floor.
- **`bpy.data.objects["Plane"].hide_render = True`** Hides the floor.
- **`shot(9, BELOW)`** A picture from underneath.
- **`build("rotor", bp.build_rotor, ROTOR_BEVEL)`** Builds and exports the real rotor with its finer bevel.
- **`studio(ROTOR_REACH, True)` and `shot(10, ROTOR_AT)`** Lights it and takes its picture.
- **`wrong = bp.add_cyl("Wrong", (0.3125, 0.0, 0.0), 0.25, 0.125, mats["shell"])`** A hull to one side.
- **`del wrong["own_uv"]`** Takes its mark away, so it will be laid out like a box.
- **`bp.add_cyl("Right", (-0.3125, 0.0, 0.0), 0.25, 0.125, mats["shell"])`** A second hull that keeps its mark.
- **`bl.bevel_all()`, `bl.uv_all()`, `studio(REACH, True)`, `shot(11, (0.0, 0.75, -1.25))`** Finish both and take the picture.
- **`IMG.mkdir(parents=True, exist_ok=True)` and `OUT.mkdir(parents=True, exist_ok=True)`** Make the two folders if they are missing.
- **`clay_stages()`, `real_drone()`, `real_rotor()`, `smeared_hull()`** The four jobs, in order.
- **`if __name__ == "__main__":` and `main()`** Run `main` when the file is run as a script.

---

## How to open the program in LLDB

A program that grabs the mouse is awkward to debug. When it stops at a breakpoint its window freezes, still holding the pointer. So, as in Week 20, make a **debug copy** that keeps its window hidden and leaves the mouse alone. You are going to read numbers, not look at the picture.

From the `CFZME` folder, copy the week to a folder beside it, so that `../engine` and `../lib` still lead to the same places:

```
cp -R WEEK024 WEEK024dbg
cd WEEK024dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 24: The Drone Model");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o viewer
lldb ./viewer
```

Every piece of output below is real. It was captured from exactly such a hidden-window copy. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK024dbg` folder when you are done.

---

## Every step

**1. Stop at the first frame.**

```
(lldb) breakpoint set --name game_frame
Breakpoint 1: where = viewer`game_frame + 16 at game.c:199:17, address = 0x00000001000011cc
(lldb) run
```

raylib prints its loading log, and then:

```
Process 77140 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000011cc viewer`game_frame(game=0x000000016fdfe4c0) at game.c:199:17
   196 	 */
   197 	static void game_frame(Game *game)
   198 	{
-> 199 	    game_update(game, GetFrameTime());
    	                ^
   200 	    game_draw(game);
   201 	}
   202 	
Target 0: (viewer) stopped.
```

Everything is loaded and `game_reset` has run. No frame has been drawn yet.

> **Stop and predict:** the body has 30 parts and uses 4 materials. The loading log said `Materials count: 4 (+1 default)`. What will `meshCount` and `materialCount` be?

**2. Count what came out of Blender.**

```
(lldb) frame variable game->drone.meshCount game->drone.materialCount
(int) game->drone.meshCount = 30
(int) game->drone.materialCount = 5
(lldb) frame variable game->rotor.meshCount game->rotor.materialCount
(int) game->rotor.meshCount = 2
(int) game->rotor.materialCount = 3
```

30 meshes: the 6 middle parts and 4 corners of 6. The material count is 5, not 4: raylib counts its own default material as well. The same goes for the rotor: 2 meshes, and 2 materials plus the default.

**3. Where is the player, and where is the drone?**

```
(lldb) p game->player.position
(Vector3)  (x = 0, y = 1.70000005, z = 0)
(lldb) p VIEW_SPOT
(const Vector3)  (x = 0, y = 1, z = -3)
```

The player is at the start with the eye 1.7 m up. (The `1.70000005` is the nearest `float` to 1.7.) The drone is 3 m ahead and 0.7 m below the eye. LLDB shows `VIEW_SPOT` as a `const Vector3`: the `const` you wrote is part of its type.

**4. Look inside one mesh.**

```
(lldb) p game->drone.meshes[0].vertexCount
(int) 196
(lldb) p game->drone.meshes[0].triangleCount
(int) 284
(lldb) p game->drone.meshMaterial[0]
(int) 1
```

`meshes` is an array of 30 meshes, and this is the first. It has 196 corner points joined into 284 triangles. A graphics card draws only triangles, so every flat strip and every rounded rim you made in Blender has been cut into them. `meshMaterial` is a second array that says which material each mesh uses. Mesh 0 uses material 1. Material 0 is raylib's default, so the four from Blender are numbers 1 to 4.

**5. Do the drone and the rotor share one shader?**

```
(lldb) p game->drone.materials[1].shader.id
(unsigned int) 6
(lldb) p game->rotor.materials[1].shader.id
(unsigned int) 6
```

Both say 6. Look back at the loading log in Part 11 of the notebook: `SHADER: [ID 6] Program shader loaded successfully`. That is the shader `world_load` built. The loop in `game_prop_model` gave it to the materials of both models, so the body and the rotors are lit by the same code as the level.

**6. Stop where a rotor is drawn.** This breakpoint is set by **file and line**, not by name:

```
(lldb) breakpoint disable 1
1 breakpoints disabled.
(lldb) breakpoint set --file game.c --line 137
Breakpoint 2: where = viewer`game_draw_rotor + 92 at game.c:137:17, address = 0x00000001000018ac
(lldb) continue
Process 77140 resuming
Process 77140 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000018ac viewer`game_draw_rotor(game=0x000000016fdfe4c0, sx=-1, sz=-1) at game.c:137:17
   134 	{
   135 	    Vector3 at = { VIEW_SPOT.x + sx * VIEW_MOTOR_OFF, VIEW_SPOT.y + VIEW_ROTOR_Y,
   136 	                   VIEW_SPOT.z + sz * VIEW_MOTOR_OFF };
-> 137 	    DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, VIEW_ROTOR_TURN * sx * sz,
    	                ^
   138 	                (Vector3){ 1, 1, 1 }, WHITE);
   139 	}
   140 	
Target 0: (viewer) stopped.
```

The arrow is on line 137. Lines 135 and 136 have already run, so `at` is ready to read.

> **Watch out:** a breakpoint set with `--name game_draw_rotor` stops at line 135, **before** `at` is filled in. When this session was first tried that way, one `next` later `frame variable at` printed `(x = -0.4375, y = 1.1640625, z = 2.80259693E-45)`. The x and y were ready and the z was still whatever happened to be in memory. A variable is only worth reading after the whole statement that sets it has run. Stopping on the next line makes sure of that.

**7. Read the first rotor.**

```
(lldb) frame variable sx sz at
(float) sx = -1
(float) sz = -1
(Vector3) at = (x = -0.4375, y = 1.1640625, z = -3.4375)
```

`sx` and `sz` are both -1: this is `i` = 0, the corner at (-X, -Z). Check `at` by hand. x = 0 + (-1 × 0.4375) = -0.4375. y = 1 + 0.1640625 = 1.1640625. z = -3 + (-1 × 0.4375) = -3.4375. All three are exact, with no stray digits: every one of these numbers is a binary fraction.

**8. How did the program get here?**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x00000001000018ac viewer`game_draw_rotor(game=0x000000016fdfe4c0, sx=-1, sz=-1) at game.c:137:17
     frame #1: 0x0000000100001830 viewer`game_draw_drone(game=0x000000016fdfe4c0) at game.c:150:9
     frame #2: 0x0000000100001590 viewer`game_draw_world(game=0x000000016fdfe4c0, camera=Camera3D @ 0x000000016fdfe3e4) at game.c:164:5
     frame #3: 0x000000010000151c viewer`game_draw(game=0x000000016fdfe4c0) at game.c:187:5
     frame #4: 0x00000001000011e8 viewer`game_frame(game=0x000000016fdfe4c0) at game.c:200:5
     frame #5: 0x00000001000011ac viewer`game_run(game=0x000000016fdfe4c0) at game.c:214:9
     frame #6: 0x0000000100001054 viewer`main at main.c:22:5
     frame #7: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom up: `main`, `game_run`, `game_frame`, `game_draw`, `game_draw_world`, `game_draw_drone`, `game_draw_rotor`. That is the drawing half of the frame diagram in Part 9 of the notebook. The same `game` pointer, `0x000000016fdfe4c0`, is handed down through every call.

> **Stop and predict:** the loop runs `i` = 0, 1, 2, 3. You have just seen `i` = 0 give (-1, -1). Use the bit table in Part 9 to write down the next three pairs of signs before you look.

**9. Catch the other three rotors.** Each `continue` runs to the next rotor. LLDB prints where it stopped each time; those printouts are left out here.

```
(lldb) continue
(lldb) frame variable sx sz at
(float) sx = 1
(float) sz = -1
(Vector3) at = (x = 0.4375, y = 1.1640625, z = -3.4375)
(lldb) continue
(lldb) frame variable sx sz at
(float) sx = -1
(float) sz = 1
(Vector3) at = (x = -0.4375, y = 1.1640625, z = -2.5625)
(lldb) continue
(lldb) frame variable sx sz at
(float) sx = 1
(float) sz = 1
(Vector3) at = (x = 0.4375, y = 1.1640625, z = -2.5625)
```

| `i` | `sx` | `sz` | `at.x` | `at.y` | `at.z` |
| --- | ---- | ---- | ------ | ------ | ------ |
| 0 | -1 | -1 | -0.4375 | 1.1640625 | -3.4375 |
| 1 | 1 | -1 | 0.4375 | 1.1640625 | -3.4375 |
| 2 | -1 | 1 | -0.4375 | 1.1640625 | -2.5625 |
| 3 | 1 | 1 | 0.4375 | 1.1640625 | -2.5625 |

Four rotors at the four corners of a square 0.875 m on a side, all at the same height. `at.x` is only ever ±0.4375. `at.z` is only ever -3 ± 0.4375. This is symmetry by construction, seen in the debugger: one number, two signs.

**10. Work out this rotor's angle.** You are stopped at the last rotor, where both signs are +1:

```
(lldb) p 45.0f * sx * sz
(float) 45
```

+45 degrees, because the signs match. For the two rotors where the signs differ, the same sum gives -45.

**11. Go up to the loop and look at the bits.**

```
(lldb) up
frame #1: 0x0000000100001830 viewer`game_draw_drone(game=0x000000016fdfe4c0) at game.c:150:9
   147 	{
   148 	    DrawModelEx(game->drone, VIEW_SPOT, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);
   149 	    for (int i = 0; i < 4; i++)
-> 150 	        game_draw_rotor(game, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);
    	        ^
   151 	}
   152 	
   153 	/**
(lldb) frame variable i
(int) i = 3
(lldb) p i & 1
(int) 1
(lldb) p i & 2
(int) 2
(lldb) p 2 & 1
(int) 0
```

`up` moves to the function that called this one. There `i` is 3, which is `11` in binary. `i & 1` is 1 and `i & 2` is 2. Neither is 0, so both tests are true and both signs are +1, just as step 9 showed.

Notice that `i & 2` gives **2**, not 1. Bitwise AND keeps the bit where it is. That is fine for the `?` operator, which only asks "is it zero or not?".

The last line is a test you can do on any numbers. 2 is `10` and 1 is `01`. They have no 1 in the same place, so `2 & 1` is 0. That is why `i` = 2 gave `sx` = -1.

**12. Watch the eye position go to the shader.**

```
(lldb) breakpoint disable 2
1 breakpoints disabled.
(lldb) breakpoint set --name game_set_view
Breakpoint 3: where = viewer`game_set_view + 36 at game.c:110:21, address = 0x0000000100001618
(lldb) continue
Process 77140 resuming
Process 77140 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x0000000100001618 viewer`game_set_view(camera=Camera3D @ 0x000000016fdfe348) at game.c:110:21
   107 	 */
   108 	static void game_set_view(Camera3D camera)
   109 	{
-> 110 	    Shader shader = world_textured_shader();
    	                    ^
   111 	    float eye[3] = { camera.position.x, camera.position.y, camera.position.z };
   112 	    SetShaderValue(shader, GetShaderLocation(shader, "viewPos"), eye, SHADER_UNIFORM_VEC3);
   113 	}
Target 0: (viewer) stopped.
```

This is the start of the **next** frame. Step over two lines, so that `eye` is filled in. (The printouts after each `next` are left out.)

```
(lldb) next
(lldb) next
(lldb) frame variable eye
(float[3]) eye = ([0] = 0, [1] = 1.70000005, [2] = 0)
```

After the two `next` commands the arrow is on line 112. `eye` is an array of three floats, and it holds the player's position from step 3: (0, 1.7, 0). Nobody has touched the mouse or the keys in this hidden copy, so the eye has not moved. On line 112 these three numbers are about to be sent to the shader's `viewPos`.

**13. Stop the viewer and leave.**

```
(lldb) kill
Process 77140 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the program at once, and its hidden window with it.

You counted 30 meshes that began as a dozen lines of Python and two loops. You saw two models share one shader. And you watched two bits of a loop counter put four rotors on four motors, each one exact to the last digit. The drone is ready. Next week it flies.

---

Next: [Week 25](../WEEK025/WEEK025.md).
