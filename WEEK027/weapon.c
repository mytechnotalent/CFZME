/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: weapon.c
 * Desc: The player's shotgun: its fire rate and the brief muzzle flash, kept
 *       as plain timers that the game ticks down each frame.
 * Created: 2026-12-30
 */

#include "weapon.h"

/**
 * @brief Count one timer down toward zero without going past it.
 * @param timer The timer to lower.
 * @param dt The seconds to subtract.
 * @return The lowered timer, never below zero.
 */
static float weapon_lower(float timer, float dt)
{
    timer -= dt;
    return timer < 0.0f ? 0.0f : timer;
}

void weapon_init(Weapon *weapon)
{
    weapon->cooldown = 0.0f;
    weapon->muzzle = 0.0f;
}

void weapon_tick(Weapon *weapon, float dt)
{
    weapon->cooldown = weapon_lower(weapon->cooldown, dt);
    weapon->muzzle = weapon_lower(weapon->muzzle, dt);
}

int weapon_ready(const Weapon *weapon)
{
    return weapon->cooldown <= 0.0f;
}

void weapon_shoot(Weapon *weapon)
{
    weapon->cooldown = WEAPON_COOLDOWN;
    weapon->muzzle = WEAPON_MUZZLE;
}
