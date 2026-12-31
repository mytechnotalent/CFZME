/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: item.c
 * Desc: The inventory pieces scattered through the rooms: the player must
 *       gather every one before the exit will open.
 * Created: 2026-12-30
 */

#include "item.h"

#include <raymath.h>

/** The pieces as they start: one in room A, one in B, one in C. */
static const Item ITEM_START[] = {
    { { 0.0f, 1.25f, -3.0f }, 0 },   // over the plinth in room A
    { { 0.0f, 1.25f, -12.5f }, 0 },  // over the plinth in room B
    { { 12.5f, 1.25f, 0.0f }, 0 },   // over the plinth in room D
};

/**
 * @brief Collect one piece if it is uncollected and close enough.
 * @param item The piece to try.
 * @param player The player position.
 * @return One if this piece was just collected, else zero.
 */
static int item_grab(Item *item, Vector3 player)
{
    if (item->taken) return 0;
    if (Vector3Distance(item->pos, player) > ITEM_RANGE) return 0;
    item->taken = 1;
    return 1;
}

void items_init(Item items[], int *count)
{
    *count = (int)(sizeof(ITEM_START) / sizeof(ITEM_START[0]));
    for (int i = 0; i < *count; i++) {
        items[i] = ITEM_START[i];
    }
}

int items_collect(Item items[], int count, Vector3 player)
{
    for (int i = 0; i < count; i++) {
        if (item_grab(&items[i], player)) return 1;
    }
    return 0;
}

int items_taken(Item items[], int count)
{
    int taken = 0;
    for (int i = 0; i < count; i++) {
        taken += items[i].taken;
    }
    return taken;
}
