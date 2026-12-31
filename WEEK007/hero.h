/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: hero.h
 * Desc: The Vec3 and Hero structs, and the list of hero functions that other
 *       files may call.
 * Created: 2026-12-30
 */

#ifndef HERO_H
#define HERO_H

/** How many heroes are in the squad. */
#define HERO_SQUAD 3
/** The health a hero starts with. */
#define HERO_HEALTH_MAX 100
/** How many points one coin is worth. */
#define HERO_COIN_POINTS 10

/** @brief One place in the 3D world. */
typedef struct Vec3 {
    float x;  // How far left or right, in meters.
    float y;  // How far up or down, in meters.
    float z;  // How far forward or back, in meters.
} Vec3;

/** @brief One hero of the squad. */
typedef struct Hero {
    Vec3 position;  // Where the hero stands, in world space.
    int health;     // Health points, from HERO_HEALTH_MAX down to zero.
    int score;      // Points earned so far.
    char rank;      // One letter that names the hero, such as 'A'.
} Hero;

/**
 * @brief Make a new hero standing on the floor with full health and no score.
 * @param rank The letter that names the hero.
 * @param x Where the hero stands, left or right.
 * @param z Where the hero stands, forward or back.
 * @return The new hero.
 */
Hero hero_make(char rank, float x, float z);

/**
 * @brief Move a copy of a hero across the floor and hand the copy back.
 * @param hero The hero to move.
 * @param dx How far to move along X, in meters.
 * @param dz How far to move along Z, in meters.
 * @return The moved hero.
 */
Hero hero_move(Hero hero, float dx, float dz);

/**
 * @brief Take health from a copy of a hero, never below zero.
 * @param hero The hero to hurt.
 * @param damage How many health points to take away.
 * @return The hurt hero.
 */
Hero hero_hurt(Hero hero, int damage);

/**
 * @brief Add the points for some coins to a copy of a hero.
 * @param hero The hero to reward.
 * @param coins How many coins the hero picked up.
 * @return The rewarded hero.
 */
Hero hero_reward(Hero hero, int coins);

/**
 * @brief Test whether a hero still has health left.
 * @param hero The hero to test.
 * @return One if the hero is alive, else zero.
 */
int hero_alive(Hero hero);

/**
 * @brief Print one line that shows every field of one hero.
 * @param hero The hero to show.
 * @return Nothing.
 */
void hero_show(Hero hero);

/**
 * @brief Print one line for every hero in a squad.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return Nothing.
 */
void hero_squad_show(const Hero squad[], int count);

/**
 * @brief Add up the score of every hero in a squad.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return The total score of the squad.
 */
int hero_squad_score(const Hero squad[], int count);

/**
 * @brief Count how many heroes in a squad are still alive.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return The number still alive.
 */
int hero_squad_alive(const Hero squad[], int count);

/**
 * @brief Print how many bytes a Vec3, a Hero and a whole squad take.
 * @return Nothing.
 */
void hero_sizes(void);

#endif /* HERO_H */
