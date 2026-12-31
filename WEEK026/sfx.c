/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: sfx.c
 * Desc: The game's sound effects, loaded from the .wav files that
 *       build_sounds.py generates, and the audio device they play on.
 * Created: 2026-12-30
 */

#include "sfx.h"

void sfx_load(Sfx *sfx)
{
    InitAudioDevice();
    sfx->pickup = LoadSound("assets/sounds/pickup.wav");
    sfx->door = LoadSound("assets/sounds/door.wav");
    sfx->locked = LoadSound("assets/sounds/locked.wav");
    sfx->step = LoadSound("assets/sounds/step.wav");
    sfx->win = LoadSound("assets/sounds/win.wav");
    sfx->shotgun = LoadSound("assets/sounds/shotgun.wav");
    sfx->explosion = LoadSound("assets/sounds/explosion.wav");
}

void sfx_unload(Sfx *sfx)
{
    UnloadSound(sfx->pickup);
    UnloadSound(sfx->door);
    UnloadSound(sfx->locked);
    UnloadSound(sfx->step);
    UnloadSound(sfx->win);
    UnloadSound(sfx->shotgun);
    UnloadSound(sfx->explosion);
    CloseAudioDevice();
}
