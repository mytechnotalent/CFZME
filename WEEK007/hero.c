/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: hero.c
 * Desc: The bodies of the hero functions listed in hero.h.
 * Created: 2026-12-30
 */

#include "hero.h"

#include <stdio.h>

Hero hero_make(char rank, float x, float z)
{
    Hero hero = {
        .position = { .x = x, .y = 0.0f, .z = z },
        .health = HERO_HEALTH_MAX,
        .score = 0,
        .rank = rank,
    };
    return hero;
}

Hero hero_move(Hero hero, float dx, float dz)
{
    hero.position.x = hero.position.x + dx;
    hero.position.z = hero.position.z + dz;
    return hero;
}

Hero hero_hurt(Hero hero, int damage)
{
    hero.health = hero.health - damage;
    if (hero.health < 0) {
        hero.health = 0;
    }
    return hero;
}

Hero hero_reward(Hero hero, int coins)
{
    hero.score = hero.score + coins * HERO_COIN_POINTS;
    return hero;
}

int hero_alive(Hero hero)
{
    return hero.health > 0;
}

void hero_show(Hero hero)
{
    printf("Hero %c at (%.1f, %.1f, %.1f)", hero.rank, hero.position.x, hero.position.y, hero.position.z);
    printf(" health %d score %d\n", hero.health, hero.score);
}

void hero_squad_show(const Hero squad[], int count)
{
    for (int i = 0; i < count; i++) {
        hero_show(squad[i]);
    }
}

int hero_squad_score(const Hero squad[], int count)
{
    int total = 0;
    for (int i = 0; i < count; i++) {
        total = total + squad[i].score;
    }
    return total;
}

int hero_squad_alive(const Hero squad[], int count)
{
    int alive = 0;
    for (int i = 0; i < count; i++) {
        if (hero_alive(squad[i])) {
            alive = alive + 1;
        }
    }
    return alive;
}

void hero_sizes(void)
{
    printf("A Vec3 takes %zu bytes\n", sizeof(Vec3));
    printf("A Hero takes %zu bytes\n", sizeof(Hero));
    printf("A squad of %d takes %zu bytes\n", HERO_SQUAD, sizeof(Hero) * HERO_SQUAD);
}
