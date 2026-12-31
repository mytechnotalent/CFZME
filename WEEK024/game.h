/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The Week 24 model viewer: the player walking round the drone model,
 *       which hangs still over a plain floor with a rotor on each motor.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** How far each motor sits from the drone's center along X and Z, in meters. */
#define VIEW_MOTOR_OFF 0.4375f
/** How high the rotors sit above the drone's center, in meters. */
#define VIEW_ROTOR_Y 0.1640625f
/** How far each still rotor is turned to lie across its boom, in degrees. */
#define VIEW_ROTOR_TURN 45.0f

/** @brief Everything the running viewer holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model drone;    // The textured hunter-drone body.
    Model rotor;    // The textured rotor, drawn on each motor.
} Game;

/**
 * @brief Open the window, load the shader and the two models, and reset.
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
