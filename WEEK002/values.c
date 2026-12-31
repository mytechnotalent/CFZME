/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: values.c
 * Desc: The bodies of the functions listed in values.h.
 * Created: 2026-12-30
 */

#include "values.h"

#include <stdio.h>

void values_ints(void)
{
    int health = 100;
    int score;
    score = 250;
    printf("--- Whole numbers ---\n");
    printf("Health: %d\n", health);
    printf("Score: %d\n", score);
    health = health - 35;
    printf("Health after a hit: %d\n", health);
}

void values_floats(void)
{
    float speed = 4.5f;
    float pi_small = 3.141592653589793f;
    double pi_big = 3.141592653589793;
    printf("--- Numbers with a fraction ---\n");
    printf("Speed: %f\n", speed);
    printf("Speed with two places: %.2f\n", speed);
    printf("Pi in a float:  %.15f\n", pi_small);
    printf("Pi in a double: %.15f\n", pi_big);
}

void values_chars(void)
{
    char grade = 'A';
    printf("--- Letters ---\n");
    printf("Grade: %c\n", grade);
    printf("Grade as a number: %d\n", grade);
    grade = grade + 1;
    printf("Next grade: %c\n", grade);
}

void values_math(void)
{
    const int coin_points = 10;
    int score = 250;
    int coins = 7;
    printf("--- Math ---\n");
    printf("Coins are worth: %d\n", coins * coin_points);
    printf("Score plus coins: %d\n", score + coins * coin_points);
    printf("With brackets: %d\n", (score + coins) * coin_points);
    printf("Score after a penalty: %d\n", score - 75);
}

void values_divide(void)
{
    int coins = 7;
    int players = 2;
    float meters = 7.0f;
    float seconds = 2.0f;
    printf("--- Division ---\n");
    printf("Coins each: %d\n", coins / players);
    printf("Coins left over: %d\n", coins % players);
    printf("Speed: %.2f\n", meters / seconds);
}

void values_sizes(void)
{
    int health = 100;
    printf("--- Sizes ---\n");
    printf("char: %zu byte\n", sizeof(char));
    printf("int: %zu bytes\n", sizeof(int));
    printf("float: %zu bytes\n", sizeof(float));
    printf("double: %zu bytes\n", sizeof(double));
    printf("health: %zu bytes\n", sizeof(health));
}

void values_overflow(void)
{
    char small = 127;
    int big = 2147483647;
    printf("--- Limits ---\n");
    printf("Biggest char: %d\n", small);
    small = small + 1;
    printf("One more: %d\n", small);
    printf("Biggest int: %d\n", big);
}
