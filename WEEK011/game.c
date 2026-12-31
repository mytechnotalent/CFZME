/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 11: a 3D camera that orbits a small
 *       scene of cubes, a sphere, a grid and the three axes, run as one loop.
 * Created: 2026-12-30
 */

#include "game.h"

#include <raymath.h>
#include <math.h>

/** The point the camera always looks at: half a meter above the origin. */
static const Vector3 SCENE_CENTER = { 0.0f, 0.5f, 0.0f };

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 11: The 3D Camera");
    SetTargetFPS(60);
}

/**
 * @brief Put the camera back to the start: straight in front of the scene.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    game->angle = 0.0f;
    game->height = 4.0f;
    game->distance = 12.0f;
}

/**
 * @brief Turn a pair of keys into a push of minus one, zero or plus one.
 * @param minus The key that pushes the value down.
 * @param plus The key that pushes the value up.
 * @return Minus one, zero or plus one.
 */
static float game_axis(int minus, int plus)
{
    float push = 0.0f;
    if (IsKeyDown(minus)) push -= 1.0f;
    if (IsKeyDown(plus)) push += 1.0f;
    return push;
}

/**
 * @brief Hold a value between a low limit and a high limit.
 * @param value The value to hold.
 * @param low The least it may be.
 * @param high The most it may be.
 * @return The value, or the limit it went past.
 */
static float game_clamp(float value, float low, float high)
{
    if (value < low) return low;
    if (value > high) return high;
    return value;
}

/**
 * @brief Keep an angle in the range from 0 up to 360 degrees.
 * @param angle The angle to wrap, in degrees.
 * @return The same direction as an angle from 0 up to 360.
 */
static float game_wrap(float angle)
{
    if (angle >= 360.0f) return angle - 360.0f;
    if (angle < 0.0f) return angle + 360.0f;
    return angle;
}

/**
 * @brief Advance the game one frame: the keys move the camera.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_update(Game *game, float dt)
{
    game->angle += game_axis(KEY_LEFT, KEY_RIGHT) * ORBIT_TURN * dt;
    game->height += game_axis(KEY_DOWN, KEY_UP) * ORBIT_LIFT * dt;
    game->distance += game_axis(KEY_Z, KEY_X) * ORBIT_ZOOM * dt;
    game->angle = game_wrap(game->angle);
    game->height = game_clamp(game->height, ORBIT_LOW, ORBIT_HIGH);
    game->distance = game_clamp(game->distance, ORBIT_NEAR, ORBIT_FAR);
}

/**
 * @brief Work out where the camera is from the angle, height and distance.
 * @param game The game to read.
 * @return The camera position in world space.
 */
static Vector3 game_eye(const Game *game)
{
    float turn = game->angle * DEG2RAD;
    Vector3 ring = { sinf(turn), 0.0f, cosf(turn) };
    Vector3 flat = Vector3Scale(ring, game->distance);
    return Vector3Add(flat, (Vector3){ 0.0f, game->height, 0.0f });
}

/**
 * @brief Build the orbit camera that looks at the middle of the scene.
 * @param game The game to read.
 * @return The camera for this frame.
 */
static Camera3D game_camera(const Game *game)
{
    Camera3D camera = { 0 };
    camera.position = game_eye(game);
    camera.target = SCENE_CENTER;
    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
    camera.fovy = 70.0f;
    camera.projection = CAMERA_PERSPECTIVE;
    return camera;
}

/**
 * @brief Draw the three axes from the origin: X red, Y green, Z blue.
 * @return Nothing.
 */
static void game_draw_axes(void)
{
    Vector3 origin = { 0.0f, 0.0f, 0.0f };
    DrawLine3D(origin, (Vector3){ 4.0f, 0.0f, 0.0f }, RED);
    DrawLine3D(origin, (Vector3){ 0.0f, 4.0f, 0.0f }, GREEN);
    DrawLine3D(origin, (Vector3){ 0.0f, 0.0f, 4.0f }, BLUE);
}

/**
 * @brief Draw one cube standing on the floor, with its edges outlined.
 * @param x Where the middle of the cube is on X, in meters.
 * @param z Where the middle of the cube is on Z, in meters.
 * @param size How long each edge is, in meters.
 * @param color The color of the faces.
 * @return Nothing.
 */
static void game_draw_cube(float x, float z, float size, Color color)
{
    Vector3 center = { x, size / 2.0f, z };
    DrawCube(center, size, size, size, color);
    DrawCubeWires(center, size, size, size, BLACK);
}

/**
 * @brief Draw three cubes side by side, each half the size of the last.
 * @return Nothing.
 */
static void game_draw_sizes(void)
{
    game_draw_cube(1.5f, -2.0f, 1.0f, ORANGE);
    game_draw_cube(3.0f, -2.0f, 0.5f, PURPLE);
    game_draw_cube(4.0f, -2.0f, 0.25f, PINK);
}

/**
 * @brief Draw four cubes of one size in a row that runs away along Z.
 * @return Nothing.
 */
static void game_draw_row(void)
{
    for (int i = 0; i < 4; i++) {
        game_draw_cube(-3.0f, 2.0f - 2.0f * (float)i, 0.5f, SKYBLUE);
    }
}

/**
 * @brief Draw the whole 3D scene: grid, axes, cubes and a sphere.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    DrawGrid(16, 1.0f);
    game_draw_axes();
    game_draw_sizes();
    game_draw_row();
    DrawSphere((Vector3){ 2.0f, 0.5f, 2.0f }, 0.5f, GOLD);
    EndMode3D();
}

/**
 * @brief Draw the camera's place, its range and the way it looks, as text.
 * @param eye The camera position.
 * @return Nothing.
 */
static void game_hud_camera(Vector3 eye)
{
    Vector3 to = Vector3Subtract(SCENE_CENTER, eye);
    Vector3 look = Vector3Normalize(to);
    DrawText(TextFormat("camera (%.2f, %.2f, %.2f)", eye.x, eye.y, eye.z), 20, 68, 18, RAYWHITE);
    DrawText(TextFormat("range %.2f m", Vector3Length(to)), 20, 92, 18, RAYWHITE);
    DrawText(TextFormat("look (%.2f, %.2f, %.2f)", look.x, look.y, look.z), 20, 116, 18, RAYWHITE);
}

/**
 * @brief Draw the screen overlay: the controls hint and the camera numbers.
 * @param game The game to read.
 * @return Nothing.
 */
static void game_hud(const Game *game)
{
    DrawText("Left/Right orbit, Up/Down height, Z/X zoom", 20, 20, 18, GRAY);
    DrawText(TextFormat("angle %.0f deg  height %.2f m  distance %.2f m", game->angle,
                        game->height, game->distance),
             20, 44, 18, RAYWHITE);
    game_hud_camera(game_eye(game));
}

/**
 * @brief Draw one whole frame: the 3D scene, then the screen text.
 * @param game The game to draw.
 * @return Nothing.
 */
static void game_draw(Game *game)
{
    Camera3D camera = game_camera(game);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(camera);
    game_hud(game);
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
    CloseWindow();
}
