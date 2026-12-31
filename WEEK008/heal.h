/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: heal.h
 * Desc: A hero with health, and the functions that heal it through pointers.
 * Created: 2026-12-30
 */

#ifndef HEAL_H
#define HEAL_H

/** The most health a hero can have. */
#define HEAL_MAX 100
/** How much health one potion gives back. */
#define HEAL_POTION 30
/** How many heroes are in the squad. */
#define HEAL_SQUAD 3

/** @brief One hero: how healthy they are and what they carry. */
typedef struct Hero {
    int health;   // Health points, from zero to HEAL_MAX.
    int potions;  // Healing potions left in the bag.
} Hero;

/**
 * @brief Print a title line above one part of the output.
 * @param text The words of the title.
 * @return Nothing.
 */
void heal_title(const char *text);

/**
 * @brief Print one hero's health and potions.
 * @param hero The hero to show; only read, never changed.
 * @return Nothing.
 */
void heal_show(const Hero *hero);

/**
 * @brief Try to heal a hero that was passed as a copy. The caller sees no change.
 * @param hero A copy of the caller's hero.
 * @param points How much health to add.
 * @return Nothing.
 */
void heal_copy(Hero hero, int points);

/**
 * @brief Heal the caller's real hero, never past HEAL_MAX.
 * @param hero The hero to heal.
 * @param points How much health to add.
 * @return Nothing.
 */
void heal_real(Hero *hero, int points);

/**
 * @brief Drink one potion, if there is a hero and the hero has a potion.
 * @param hero The hero who drinks, or NULL for no hero.
 * @return One if a potion was used, else zero.
 */
int heal_potion(Hero *hero);

/**
 * @brief Heal every hero in a squad by the same amount.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @param points How much health to add to each.
 * @return Nothing.
 */
void heal_squad(Hero squad[], int count, int points);

/**
 * @brief Print every hero in a squad.
 * @param squad The heroes; only read, never changed.
 * @param count How many heroes there are.
 * @return Nothing.
 */
void heal_list(const Hero *squad, int count);

/**
 * @brief Work out the lowest health and the total health of a squad.
 * @param squad The heroes; only read, never changed.
 * @param count How many heroes there are.
 * @param lowest Set to the lowest health found.
 * @param total Set to all the health added together.
 * @return Nothing.
 */
void heal_stats(const Hero *squad, int count, int *lowest, int *total);

#endif /* HEAL_H */
