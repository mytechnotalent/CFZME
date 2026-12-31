/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 16: a viewer that loads one model
 *       file and lets the player walk round it.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** @brief Everything the running viewer holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model level;    // The model loaded from the file named on the command line.
} Game;

/**
 * @brief Open the window, load the model and set the player at the start.
 * @param game The game to start.
 * @param path The glTF file to load, such as "out/textured.glb".
 * @return Nothing.
 */
void game_start(Game *game, const char *path);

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
