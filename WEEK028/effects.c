/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: effects.c
 * Desc: The fire blasts left when a drone is destroyed: a short pool of
 *       expanding, fading spheres the game spawns, ticks and draws.
 * Created: 2026-12-30
 */

#include "effects.h"

/**
 * @brief Draw one blast as an outer orange and inner yellow fire sphere.
 * @param blast The blast to draw.
 * @return Nothing.
 */
static void blast_draw(const Blast *blast)
{
    float p = 1.0f - blast->life / BLAST_LIFE;  // 0 at birth, 1 at the end
    float r = 0.35f + p * 1.0f;
    // The core first: the see-through shell drawn after it blends over it.
    DrawSphere(blast->pos, r * 0.6f, Fade((Color){ 255, 230, 120, 255 }, 1.0f - p));
    DrawSphere(blast->pos, r, Fade((Color){ 255, 140, 30, 255 }, 1.0f - p));
}

void blasts_init(Blast blasts[])
{
    for (int i = 0; i < BLAST_MAX; i++) {
        blasts[i].life = 0.0f;
    }
}

void blast_spawn(Blast blasts[], Vector3 pos)
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) continue;
        blasts[i].pos = pos;
        blasts[i].life = BLAST_LIFE;
        return;
    }
}

void blasts_update(Blast blasts[], float dt)
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) blasts[i].life -= dt;
    }
}

void blasts_draw(const Blast blasts[])
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) blast_draw(&blasts[i]);
    }
}
