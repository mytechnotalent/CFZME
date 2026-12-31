/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: door.h
 * Desc: The sliding doors in the doorways: toggled with E, animated open and
 *       shut, and solid to the player while they are closed.
 * Created: 2026-12-30
 */

#ifndef DOOR_H
#define DOOR_H

#include <raylib.h>

#include "box.h"

/** The most doors the level can hold. */
#define DOOR_MAX 8
/** How wide a door is, matching the doorway, in meters. */
#define DOOR_W 2.5f
/** How tall a door stands, in meters. */
#define DOOR_HEIGHT 3.0f
/** The height of the door slab's center: the middle of the frame's clear opening. */
#define DOOR_SLAB_Y 1.5f
/** How near the player must be to toggle a door, in meters. */
#define DOOR_RANGE 2.6f

/** @brief One sliding door in a doorway. */
typedef struct Door {
    Vector3 center;  // The middle of the doorway, on the floor.
    int along_x;     // One if the door slides along X, else along Z.
    float open;      // Zero when shut, one when fully open.
    int target;      // One while opening, zero while closing.
} Door;

/**
 * @brief Fill in the level's doors and report how many there are.
 * @param doors The array to fill, at least DOOR_MAX long.
 * @param count Set to the number of doors placed.
 * @return Nothing.
 */
void doors_init(Door doors[], int *count);

/**
 * @brief Toggle the door nearest the player, if one is in reach.
 * @param doors The doors.
 * @param count How many doors there are.
 * @param player The player position.
 * @return One if a door was toggled, else zero.
 */
int door_toggle_near(Door doors[], int count, Vector3 player);

/**
 * @brief Slide every door a little toward its open or shut target.
 * @param doors The doors.
 * @param count How many doors there are.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void doors_update(Door doors[], int count, float dt);

/**
 * @brief Push the player out of every door that is still shut.
 * @param doors The doors.
 * @param count How many doors there are.
 * @param pos The player position; X and Z may change.
 * @param radius How wide the player is, in meters.
 * @return Nothing.
 */
void doors_collide(Door doors[], int count, Vector3 *pos, float radius);

/**
 * @brief Give the center of a door's slab, slid by how far it is open.
 * @param door The door.
 * @return The slab center in world space.
 */
Vector3 door_slab_pos(Door door);

/**
 * @brief Test whether a shut door stands between two points.
 * @param doors The doors.
 * @param count How many doors there are.
 * @param from One point.
 * @param to The other point.
 * @return One if a shut door is in the way, else zero.
 */
int doors_block(const Door doors[], int count, Vector3 from, Vector3 to);

#endif /* DOOR_H */
