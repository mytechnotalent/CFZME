/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 10: a window, a game loop, and one
 *       square that the keyboard moves.
 * Created: 2026-12-30
 */

#include "game.h"

#include <stdio.h>

/** The color the window is wiped to at the start of every frame. */
static const Color GAME_BG = { 10, 14, 20, 255 };

/** The color of the square as it starts. */
static const Color GAME_CYAN = { 25, 227, 255, 255 };

/** The color of the square after the space bar is pressed. */
static const Color GAME_PINK = { 255, 46, 139, 255 };

/** The color of the text on the screen. */
static const Color GAME_GREEN = { 47, 255, 138, 255 };

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(GAME_WIDTH, GAME_HEIGHT, "C From Zero - Week 10: A Window");
    SetTargetFPS(60);
}

/**
 * @brief Put the square back in the middle of the window, cyan, at frame zero.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    game->x = (GAME_WIDTH - SQUARE_SIZE) / 2.0f;
    game->y = (GAME_HEIGHT - SQUARE_SIZE) / 2.0f;
    game->pink = 0;
    game->frames = 0;
}

/**
 * @brief Read two pairs of opposite keys as one direction.
 * @param back_a The first key that means the negative direction.
 * @param back_b The second key that means the negative direction.
 * @param on_a The first key that means the positive direction.
 * @param on_b The second key that means the positive direction.
 * @return Minus one, zero or plus one.
 */
static float game_axis(int back_a, int back_b, int on_a, int on_b)
{
    float axis = 0.0f;
    if (IsKeyDown(back_a) || IsKeyDown(back_b)) axis -= 1.0f;
    if (IsKeyDown(on_a) || IsKeyDown(on_b)) axis += 1.0f;
    return axis;
}

/**
 * @brief Hold a value between a lowest and a highest value.
 * @param value The value to hold.
 * @param low The lowest value allowed.
 * @param high The highest value allowed.
 * @return The value, or the nearer limit if it was outside them.
 */
static float game_clamp(float value, float low, float high)
{
    if (value < low) return low;
    if (value > high) return high;
    return value;
}

/**
 * @brief Move the square with the arrow keys or WASD, then hold it in the window.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_move(Game *game, float dt)
{
    float step = SQUARE_SPEED * dt;
    game->x += game_axis(KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D) * step;
    game->y += game_axis(KEY_UP, KEY_W, KEY_DOWN, KEY_S) * step;
    game->x = game_clamp(game->x, 0.0f, GAME_WIDTH - SQUARE_SIZE);
    game->y = game_clamp(game->y, 0.0f, GAME_HEIGHT - SQUARE_SIZE);
}

/**
 * @brief On the space bar, swap the square between cyan and pink.
 * @param game The game to act on.
 * @return Nothing.
 */
static void game_use(Game *game)
{
    if (!IsKeyPressed(KEY_SPACE)) return;
    game->pink = !game->pink;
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
    game_use(game);
    game->frames++;
}

/**
 * @brief Draw the square where it is now, in the color it has now.
 * @param game The game holding the square.
 * @return Nothing.
 */
static void game_draw_square(Game *game)
{
    Color color = GAME_CYAN;
    if (game->pink) color = GAME_PINK;
    DrawRectangle((int)game->x, (int)game->y, SQUARE_SIZE, SQUARE_SIZE, color);
}

/**
 * @brief Draw the screen overlay: the controls, the numbers and the frame rate.
 * @param game The game to read the numbers from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    DrawText("Arrows or WASD move, Space changes color, Esc quits", 20, 20, 20, GAME_GREEN);
    DrawText(TextFormat("x: %.0f  y: %.0f  frame: %d", game->x, game->y, game->frames),
             20, 50, 20, GAME_GREEN);
    DrawFPS(20, 80);
}

/**
 * @brief Draw one whole frame: the background, the square, then the text.
 * @param game The game to draw.
 * @return Nothing.
 */
static void game_draw(Game *game)
{
    BeginDrawing();
    ClearBackground(GAME_BG);
    game_draw_square(game);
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
    CloseWindow();
    printf("Frames run: %d\n", game->frames);
}
