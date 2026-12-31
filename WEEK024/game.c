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
