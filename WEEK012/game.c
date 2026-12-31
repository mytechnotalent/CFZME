/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 12: a first-person player who walks
 *       an open grid with the keys and looks around with the mouse.
 * Created: 2026-12-30
 */

#include "game.h"

/** How many landmark cubes stand on the grid. */
#define MARK_COUNT 4

/** How long each edge of a landmark cube is, in meters. */
#define MARK_SIZE 2.0f

/** Where each landmark cube stands, by its center. */
static const Vector3 MARK_SPOTS[MARK_COUNT] = {
    { 0.0f, 1.0f, -8.0f },  // red: straight ahead of the start
    { 8.0f, 1.0f, 0.0f },   // blue: to the right of the start
    { 0.0f, 1.0f, 8.0f },   // green: behind the start
    { -8.0f, 1.0f, 0.0f },  // yellow: to the left of the start
};

/** The color of each landmark cube: red, green, blue and alpha. */
static const Color MARK_COLORS[MARK_COUNT] = {
    { 230, 41, 55, 255 },  // red
    { 0, 121, 241, 255 },  // blue
    { 0, 228, 48, 255 },   // green
    { 253, 249, 0, 255 },  // yellow
};

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 12: The Player");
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
 * @brief Draw one landmark cube, solid with a dark outline.
 * @param i Which landmark to draw, from zero.
 * @return Nothing.
 */
static void game_draw_mark(int i)
{
    DrawCube(MARK_SPOTS[i], MARK_SIZE, MARK_SIZE, MARK_SIZE, MARK_COLORS[i]);
    DrawCubeWires(MARK_SPOTS[i], MARK_SIZE, MARK_SIZE, MARK_SIZE, BLACK);
}

/**
 * @brief Draw every landmark cube.
 * @return Nothing.
 */
static void game_draw_marks(void)
{
    for (int i = 0; i < MARK_COUNT; i++) {
        game_draw_mark(i);
    }
}

/**
 * @brief Draw the whole 3D scene: the floor grid, then the landmarks.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    DrawGrid(40, 1.0f);
    game_draw_marks();
    EndMode3D();
}

/**
 * @brief Draw where the player stands, the way they face, and the controls hint.
 * @param game The game to read the player from.
 * @return Nothing.
 */
static void game_hud_play(Game *game)
{
    Vector3 at = game->player.position;
    float yaw = game->player.yaw * RAD2DEG;
    DrawText(TextFormat("X: %.1f   Z: %.1f   Yaw: %.0f deg", at.x, at.z, yaw), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, Esc to quit", 20, 54, 18, GRAY);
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
 * @brief Draw the screen overlay: the crosshair, then the text.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    game_crosshair();
    game_hud_play(game);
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
