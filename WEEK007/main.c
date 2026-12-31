/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: make one hero, change it, then build a squad of
 *       heroes in an array and report on it.
 * Created: 2026-12-30
 */

#include "hero.h"

#include <stdio.h>

/**
 * @brief Make one hero, show that a function gets a copy, then change it.
 * @return The hero after one hit and one move.
 */
static Hero main_solo(void)
{
    Hero hero = hero_make('A', 3.0f, 5.0f);
    hero_show(hero);
    hero_hurt(hero, 25);
    hero_show(hero);
    hero = hero_hurt(hero, 25);
    hero = hero_move(hero, 1.0f, -2.0f);
    hero_show(hero);
    return hero;
}

/**
 * @brief Build a squad around a leader, change two heroes, and report.
 * @param leader The hero to put first in the squad.
 * @return Nothing.
 */
static void main_squad(Hero leader)
{
    Hero squad[HERO_SQUAD] = { leader, hero_make('B', 0.0f, 2.0f), hero_make('C', -4.0f, 6.0f) };
    squad[1] = hero_hurt(squad[1], 120);
    squad[2] = hero_reward(squad[2], 5);
    squad[0] = hero_reward(squad[0], 2);
    hero_squad_show(squad, HERO_SQUAD);
    printf("Squad score: %d\n", hero_squad_score(squad, HERO_SQUAD));
    printf("Heroes alive: %d of %d\n", hero_squad_alive(squad, HERO_SQUAD), HERO_SQUAD);
}

/**
 * @brief Program entry point. Runs the one-hero part, the squad part, and
 *        the sizes.
 * @return Zero when the program ends well.
 */
int main(void)
{
    Hero leader = main_solo();
    printf("------------------------------\n");
    main_squad(leader);
    printf("------------------------------\n");
    hero_sizes();
    return 0;
}
