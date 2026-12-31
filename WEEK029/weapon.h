/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: weapon.h
 * Desc: The player's shotgun: its fire rate and the brief muzzle flash, kept
 *       as plain timers that the game ticks down each frame.
 * Created: 2026-12-30
 */

#ifndef WEAPON_H
#define WEAPON_H

/** The seconds that must pass between two shots. */
#define WEAPON_COOLDOWN 0.55f
/** How long the muzzle flash shows after a shot, in seconds. */
#define WEAPON_MUZZLE 0.06f

/** @brief The shotgun's two countdown timers. */
typedef struct Weapon {
    float cooldown;  // Seconds left before the gun can fire again.
    float muzzle;    // Seconds left of the muzzle flash.
} Weapon;

/**
 * @brief Set the shotgun ready to fire, with no flash showing.
 * @param weapon The shotgun to clear.
 * @return Nothing.
 */
void weapon_init(Weapon *weapon);

/**
 * @brief Count both timers down toward zero.
 * @param weapon The shotgun to tick.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void weapon_tick(Weapon *weapon, float dt);

/**
 * @brief Ask whether the shotgun has cooled down enough to fire.
 * @param weapon The shotgun.
 * @return One if it can fire, else zero.
 */
int weapon_ready(const Weapon *weapon);

/**
 * @brief Fire the shotgun: start the cooldown and the muzzle flash.
 * @param weapon The shotgun to fire.
 * @return Nothing.
 */
void weapon_shoot(Weapon *weapon);

#endif /* WEAPON_H */
