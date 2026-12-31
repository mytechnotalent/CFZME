/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: greet.c
 * Desc: The bodies of the greeting and score functions listed in greet.h.
 * Created: 2026-12-30
 */

#include "greet.h"

#include <stdio.h>

void greet_line(void)
{
    printf("------------------------------\n");
}

void greet_hello(const char *name)
{
    printf("Hello, %s! Welcome to C.\n", name);
}

int greet_bonus(int coins)
{
    return coins * GREET_COIN_POINTS;
}

int greet_total(int points, int coins)
{
    int bonus = greet_bonus(coins);
    return points + bonus;
}

void greet_score(const char *name, int total)
{
    printf("Score for %s: %d\n", name, total);
}

void greet_player(const char *name, int points, int coins)
{
    int total = greet_total(points, coins);
    greet_line();
    greet_hello(name);
    greet_score(name, total);
}
