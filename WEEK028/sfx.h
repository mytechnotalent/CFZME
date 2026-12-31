/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: sfx.h
 * Desc: The game's sound effects, loaded from the .wav files that
 *       build_sounds.py generates, and the audio device they play on.
 * Created: 2026-12-30
 */

#ifndef SFX_H
#define SFX_H

#include <raylib.h>

/** @brief Every sound effect the game plays. */
typedef struct Sfx {
    Sound pickup;     // A piece of inventory is collected.
    Sound door;       // A door slides open or shut.
    Sound locked;     // The exit is tried before the inventory is full.
    Sound step;       // A footstep while the player walks.
    Sound win;        // The level is won.
    Sound shotgun;    // The shotgun fires.
    Sound explosion;  // A drone bursts into fire.
} Sfx;

/**
 * @brief Start the audio device and load every sound effect.
 * @param sfx The set of sounds to fill.
 * @return Nothing.
 */
void sfx_load(Sfx *sfx);

/**
 * @brief Unload every sound effect and close the audio device.
 * @param sfx The set of sounds to free.
 * @return Nothing.
 */
void sfx_unload(Sfx *sfx);

#endif /* SFX_H */
