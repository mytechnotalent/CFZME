/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 11: a 3D camera that orbits a small
 *       scene of cubes, a sphere, a grid and the three axes, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

/** How fast the camera goes round the scene, in degrees each second. */
#define ORBIT_TURN 64.0f
/** How fast the camera rises and sinks, in meters each second. */
#define ORBIT_LIFT 4.0f
/** How fast the camera moves in and out, in meters each second. */
#define ORBIT_ZOOM 8.0f
/** The lowest the camera may sink, in meters above the floor. */
#define ORBIT_LOW 0.5f
/** The highest the camera may rise, in meters above the floor. */
#define ORBIT_HIGH 16.0f
/** The nearest the camera may come to the middle, in meters. */
#define ORBIT_NEAR 2.0f
/** The farthest the camera may go from the middle, in meters. */
#define ORBIT_FAR 32.0f

/** @brief Everything the running game holds. */
typedef struct Game {
    float angle;     // How far round the circle the camera is, in degrees.
    float height;    // How high the camera is above the floor, in meters.
    float distance;  // How far the camera is from the middle, in meters.
} Game;

/**
 * @brief Open the window and put the camera at its starting place.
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
 * @brief Close the window.
 * @param game The game to stop.
 * @return Nothing.
 */
void game_stop(Game *game);

#endif /* GAME_H */
