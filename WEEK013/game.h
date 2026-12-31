/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The model viewer of Week 13: the player and one model loaded from a
 *       glTF file, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** The model file to show when none is named on the command line. */
#define GAME_MODEL "out/box.glb"
/** How far back from the middle of the model the player starts, in meters. */
#define GAME_BACK 3.0f

/** @brief Everything the running viewer holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model model;    // The model loaded from the glTF file.
} Game;

/**
 * @brief Pick the model file: the first command-line word, or the default.
 * @param argc How many words were on the command line.
 * @param argv The words of the command line; the first is the program.
 * @return The path of the model file to load.
 */
const char *game_model_path(int argc, char *argv[]);

/**
 * @brief Open the window, load the model, and reset the player.
 * @param game The game to start.
 * @param path The glTF file to load, such as "out/box.glb".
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
 * @brief Unload the model and close the window.
 * @param game The game to stop.
 * @return Nothing.
 */
void game_stop(Game *game);

#endif /* GAME_H */
