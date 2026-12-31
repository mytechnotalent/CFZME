/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: player.h
 * Desc: The player: where they stand, the way they face, how they walk and
 *       turn, and the first-person camera built from them.
 * Created: 2026-12-30
 */

#ifndef PLAYER_H
#define PLAYER_H

#include <raylib.h>

/** The eye height of the player, in meters. */
#define PLAYER_EYE 1.7f
/** How fast the player walks, in meters each second. */
#define PLAYER_SPEED 4.0f
/** How many times faster the player moves while Shift is held. */
#define PLAYER_SPRINT 1.75f
/** How fast the player turns with the arrow keys, in radians each second. */
#define PLAYER_TURN 2.0f
/** How far the mouse turns the player, in radians for each pixel moved. */
#define PLAYER_MOUSE 0.0025f
/** How far up or down the player can look, in radians from level. */
#define PLAYER_PITCH 1.3f
/** How wide the player is, for staying clear of walls, in meters. */
#define PLAYER_RADIUS 0.35f

/** @brief The player walking the level. */
typedef struct Player {
    Vector3 position;  // Where the player stands; the eye height is on Y.
    float yaw;         // The way the player faces left and right, in radians.
    float pitch;       // The way the player looks up and down, in radians.
} Player;

/**
 * @brief Set the player at the start of the first room, facing forward.
 * @param player The player to set.
 * @return Nothing.
 */
void player_init(Player *player);

/**
 * @brief Get the way the player faces, including the up or down look.
 * @param player The player.
 * @return A vector of length one pointing where the player aims.
 */
Vector3 player_forward(const Player *player);

/**
 * @brief Get the way to the player's right, flat on the floor.
 * @param player The player.
 * @return A vector of length one pointing right.
 */
Vector3 player_right(const Player *player);

/**
 * @brief Aim the player with the mouse, or the arrow keys, up down left right.
 * @param player The player to turn.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void player_turn(Player *player, float dt);

/**
 * @brief Walk the player with the W, A, S and D keys; Shift sprints.
 * @param player The player to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void player_walk(Player *player, float dt);

/**
 * @brief Build the first-person camera that sees through the player.
 * @param player The player to see through.
 * @return The camera for this frame.
 */
Camera3D player_camera(const Player *player);

#endif /* PLAYER_H */
