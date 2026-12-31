/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 10: a window, a game loop, and one
 *       square that the keyboard moves.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

/** How wide the window is, in pixels. */
#define GAME_WIDTH 1600
/** How tall the window is, in pixels. */
#define GAME_HEIGHT 900
/** How long each side of the square is, in pixels. */
#define SQUARE_SIZE 80
/** How fast the square moves, in pixels per second. */
#define SQUARE_SPEED 400.0f

/** @brief Everything the running game holds. */
typedef struct Game {
    float x;     // The square's left edge, in pixels from the window's left.
    float y;     // The square's top edge, in pixels from the window's top.
    int pink;    // One while the square is pink, zero while it is cyan.
    int frames;  // How many frames have been run so far.
} Game;

/**
 * @brief Open the window and put the square at its start.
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
 * @brief Close the window and print how many frames were run.
 * @param game The game to stop.
 * @return Nothing.
 */
void game_stop(Game *game);

#endif /* GAME_H */
