/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: door.c
 * Desc: The sliding doors in the doorways: toggled with E, animated open and
 *       shut, and solid to the player while they are closed.
 * Created: 2026-12-30
 */

#include "door.h"

#include <raymath.h>
#include <math.h>

/** The doors as they start: all shut, in the four inner doorways. */
static const Door DOOR_START[] = {
    { { 6.25f, 0.0f, 0.0f }, 0, 0.0f, 0 },    // between rooms A and D
    { { 6.25f, 0.0f, -12.5f }, 0, 0.0f, 0 },  // between rooms B and C
    { { 0.0f, 0.0f, -6.25f }, 1, 0.0f, 0 },   // between rooms A and B
    { { 12.5f, 0.0f, -6.25f }, 1, 0.0f, 0 },  // between rooms D and C
};

/**
 * @brief Give the floor box a shut door fills in its doorway.
 * @param door The door.
 * @return The box the door blocks while closed.
 */
static Box door_box(Door door)
{
    float ax = door.along_x ? DOOR_W / 2.0f : 0.25f;
    float az = door.along_x ? 0.25f : DOOR_W / 2.0f;
    Box box = { door.center.x - ax, door.center.z - az,
                door.center.x + ax, door.center.z + az };
    return box;
}

/**
 * @brief Note one door as the nearest so far, if it is closer.
 * @param doors The doors.
 * @param i The door to weigh.
 * @param player The player position.
 * @param best The index of the nearest door so far; may be set.
 * @param best_dist The distance of the nearest so far; may be set.
 * @return Nothing.
 */
static void door_weigh(Door doors[], int i, Vector3 player, int *best,
                       float *best_dist)
{
    float d = Vector3Distance(doors[i].center, player);
    if (d < *best_dist) {
        *best_dist = d;
        *best = i;
    }
}

/**
 * @brief Find the door nearest the player within reach.
 * @param doors The doors.
 * @param count How many doors there are.
 * @param player The player position.
 * @return The nearest door's index, or -1 if none is in reach.
 */
static int door_nearest(Door doors[], int count, Vector3 player)
{
    int best = -1;
    float best_dist = DOOR_RANGE;
    for (int i = 0; i < count; i++) {
        door_weigh(doors, i, player, &best, &best_dist);
    }
    return best;
}

/**
 * @brief Slide one door a step toward its target.
 * @param door The door to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void door_step(Door *door, float dt)
{
    float goal = (float)door->target;
    door->open += (goal - door->open) * fminf(1.0f, dt * 4.0f);
}

void doors_init(Door doors[], int *count)
{
    *count = (int)(sizeof(DOOR_START) / sizeof(DOOR_START[0]));
    for (int i = 0; i < *count; i++) {
        doors[i] = DOOR_START[i];
    }
}

int door_toggle_near(Door doors[], int count, Vector3 player)
{
    int n = door_nearest(doors, count, player);
    if (n < 0) return 0;
    doors[n].target = doors[n].target ? 0 : 1;
    return 1;
}

void doors_update(Door doors[], int count, float dt)
{
    for (int i = 0; i < count; i++) {
        door_step(&doors[i], dt);
    }
}

void doors_collide(Door doors[], int count, Vector3 *pos, float radius)
{
    for (int i = 0; i < count; i++) {
        if (doors[i].open < 0.5f) box_push(door_box(doors[i]), pos, radius);
    }
}

int doors_block(const Door doors[], int count, Vector3 from, Vector3 to)
{
    for (int i = 0; i < count; i++) {
        if (doors[i].open < 0.5f && box_crosses(door_box(doors[i]), from, to)) return 1;
    }
    return 0;
}

Vector3 door_slab_pos(Door door)
{
    float slide = door.open * DOOR_W;
    float dx = door.along_x ? slide : 0.0f;
    float dz = door.along_x ? 0.0f : slide;
    return (Vector3){ door.center.x + dx, DOOR_SLAB_Y, door.center.z + dz };
}
