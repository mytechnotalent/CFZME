/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: item.h
 * Desc: The inventory pieces scattered through the rooms: the player must
 *       gather every one before the exit will open.
 * Created: 2026-12-30
 */

#ifndef ITEM_H
#define ITEM_H

#include <raylib.h>

/** The most inventory pieces the level can hold. */
#define ITEM_MAX 8
/** How near the player must be to pick a piece up, in meters. */
#define ITEM_RANGE 1.4f

/** @brief One inventory piece waiting in a room. */
typedef struct Item {
    Vector3 pos;  // Where the piece floats, in world space.
    int taken;    // One once the player has collected it.
} Item;

/**
 * @brief Fill in the level's inventory pieces and report how many.
 * @param items The array to fill, at least ITEM_MAX long.
 * @param count Set to the number of pieces placed.
 * @return Nothing.
 */
void items_init(Item items[], int *count);

/**
 * @brief Collect the nearest uncollected piece the player is standing on.
 * @param items The pieces.
 * @param count How many pieces there are.
 * @param player The player position.
 * @return One if a piece was collected this call, else zero.
 */
int items_collect(Item items[], int count, Vector3 player);

/**
 * @brief Count how many pieces have been collected.
 * @param items The pieces.
 * @param count How many pieces there are.
 * @return The number collected so far.
 */
int items_taken(Item items[], int count);

#endif /* ITEM_H */
