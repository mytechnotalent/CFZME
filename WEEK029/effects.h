/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: effects.h
 * Desc: The fire blasts left when a drone is destroyed: a short pool of
 *       expanding, fading spheres the game spawns, ticks and draws.
 * Created: 2026-12-30
 */

#ifndef EFFECTS_H
#define EFFECTS_H

#include <raylib.h>

/** The most fire blasts that can burn at once. */
#define BLAST_MAX 8
/** How long one blast lasts, in seconds. */
#define BLAST_LIFE 0.55f

/** @brief One expanding ball of fire. */
typedef struct Blast {
    Vector3 pos;  // Where the blast burns, in world space.
    float life;   // Seconds of life left; zero or less means free.
} Blast;

/**
 * @brief Clear the whole blast pool so every slot is free.
 * @param blasts The pool to clear, BLAST_MAX long.
 * @return Nothing.
 */
void blasts_init(Blast blasts[]);

/**
 * @brief Light a new blast at a point, reusing a free slot if there is one.
 * @param blasts The blast pool.
 * @param pos Where the blast should burn.
 * @return Nothing.
 */
void blast_spawn(Blast blasts[], Vector3 pos);

/**
 * @brief Age every burning blast toward going out.
 * @param blasts The blast pool.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void blasts_update(Blast blasts[], float dt);

/**
 * @brief Draw every burning blast as expanding, fading fire spheres.
 * @param blasts The blast pool.
 * @return Nothing.
 */
void blasts_draw(const Blast blasts[]);

#endif /* EFFECTS_H */
