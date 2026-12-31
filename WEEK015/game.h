/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 15: a viewer that loads one model file
 *       and lets the player walk round it, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** The model file to show when none is named on the command line. */
#define GAME_MODEL "out/rooms.glb"

/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model model;    // The model file being walked round.
} Game;

/**
 * @brief Pick the model file: the first command-line word, or the default.
 * @param argc How many words were on the command line.
 * @param argv The words of the command line; the first is the program.
 * @return The path of the model file to load.
 */
const char *game_model_path(int argc, char *argv[]);

/**
 * @brief Open the window, load the model file, and reset the player.
 * @param game The game to start.
 * @param path The glTF file to load, such as "out/rooms.glb".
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
