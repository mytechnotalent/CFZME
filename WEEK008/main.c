/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: five short scenes that show what pointers do.
 * Created: 2026-12-30
 */

#include "heal.h"

#include <stdio.h>

/**
 * @brief Scene 1. Show a variable's address and change it through a pointer.
 * @return Nothing.
 */
static void main_address(void)
{
    int health = 50;
    int *ptr = &health;
    heal_title("1. Every variable has an address");
    printf("health holds %d\n", health);
    printf("health lives at %p\n", (void *)&health);
    printf("ptr holds %p and points at %d\n", (void *)ptr, *ptr);
    *ptr = 75;
    printf("health holds %d\n", health);
}

/**
 * @brief Scenes 2 and 3. Heal a copy, which fails, then the real hero.
 * @return Nothing.
 */
static void main_copy(void)
{
    Hero hero = { 40, 2 };
    heal_title("2. A copy cannot heal");
    heal_show(&hero);
    heal_copy(hero, 25);
    heal_show(&hero);
    heal_title("3. A pointer can");
    heal_real(&hero, 25);
    heal_show(&hero);
}

/**
 * @brief Scene 4. Drink potions: one that works, one bag empty, one with no hero.
 * @return Nothing.
 */
static void main_potion(void)
{
    Hero hero = { 90, 1 };
    heal_title("4. Potions and NULL");
    printf("potion used: %d\n", heal_potion(&hero));
    printf("potion used: %d\n", heal_potion(&hero));
    printf("potion used: %d\n", heal_potion(NULL));
    heal_show(&hero);
}

/**
 * @brief Scene 5. Heal a whole squad, then get two answers from one call.
 * @return Nothing.
 */
static void main_squad(void)
{
    Hero squad[HEAL_SQUAD] = { { 40, 2 }, { 15, 0 }, { 90, 1 } };
    int lowest;
    int total;
    heal_title("5. A squad, and two answers");
    heal_squad(squad, HEAL_SQUAD, 20);
    heal_list(squad, HEAL_SQUAD);
    heal_stats(squad, HEAL_SQUAD, &lowest, &total);
    printf("lowest %d, total %d\n", lowest, total);
}

/**
 * @brief Program entry point. Runs the five scenes in order.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_address();
    main_copy();
    main_potion();
    main_squad();
    return 0;
}
