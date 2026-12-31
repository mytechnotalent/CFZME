/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 22: the player, the doors, the
 *       inventory pieces, the exit pillar and the win state, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "door.h"
#include "item.h"
#include "player.h"

/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;         // Where the player is and the way they face.
    Door doors[DOOR_MAX];  // The sliding doors in the doorways.
    int door_count;        // How many doors are in use.
    Item items[ITEM_MAX];  // The inventory pieces to gather.
    int item_count;        // How many pieces are in use.
    Model door_model;      // The textured sliding blast-door leaf.
    Model item_model;      // The textured inventory gear.
    Model exit_model;      // The textured exit pillar, tinted by state.
    int won;               // One once the exit has been reached.
} Game;

/**
 * @brief Open the window, load the level and the prop models, and reset.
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
 * @brief Unload everything and close the window.
 * @param game The game to stop.
 * @return Nothing.
 */
void game_stop(Game *game);

#endif /* GAME_H */
