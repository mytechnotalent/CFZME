/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: heal.c
 * Desc: The bodies of the healing functions listed in heal.h.
 * Created: 2026-12-30
 */

#include "heal.h"

#include <stdio.h>

/**
 * @brief Pull one health number back down to HEAL_MAX if it is above it.
 * @param health The health number to check; may be set.
 * @return Nothing.
 */
static void heal_clamp(int *health)
{
    if (*health > HEAL_MAX) {
        *health = HEAL_MAX;
    }
}

/**
 * @brief Add one hero to the total, and note it if it is the weakest so far.
 * @param hero The hero to weigh; only read, never changed.
 * @param lowest The lowest health so far; may be set.
 * @param total The total health so far; is set.
 * @return Nothing.
 */
static void heal_weigh(const Hero *hero, int *lowest, int *total)
{
    *total = *total + hero->health;
    if (hero->health < *lowest) {
        *lowest = hero->health;
    }
}

void heal_title(const char *text)
{
    printf("--- %s ---\n", text);
}

void heal_show(const Hero *hero)
{
    printf("Hero: %d health, %d potions\n", hero->health, hero->potions);
}

void heal_copy(Hero hero, int points)
{
    hero.health = hero.health + points;
    printf("  inside heal_copy: %d health\n", hero.health);
}

void heal_real(Hero *hero, int points)
{
    hero->health = hero->health + points;
    heal_clamp(&hero->health);
}

int heal_potion(Hero *hero)
{
    if (hero == NULL) return 0;
    if (hero->potions == 0) return 0;
    hero->potions = hero->potions - 1;
    heal_real(hero, HEAL_POTION);
    return 1;
}

void heal_squad(Hero squad[], int count, int points)
{
    for (int i = 0; i < count; i++) {
        heal_real(&squad[i], points);
    }
}

void heal_list(const Hero *squad, int count)
{
    for (int i = 0; i < count; i++) {
        heal_show(squad + i);
    }
}

void heal_stats(const Hero *squad, int count, int *lowest, int *total)
{
    *lowest = HEAL_MAX;
    *total = 0;
    for (int i = 0; i < count; i++) {
        heal_weigh(squad + i, lowest, total);
    }
}
