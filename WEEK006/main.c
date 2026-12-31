/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: report on a row of scores and a grid of rounds.
 * Created: 2026-12-30
 */

#include "scores.h"

/**
 * @brief Make the grid of rounds, three players by four rounds, and print it.
 * @return Nothing.
 */
static void main_rounds(void)
{
    const int rounds[SCORES_PLAYERS][SCORES_ROUNDS] = {
        { 10, 20, 30, 40 },
        { 5, 5, 5, 5 },
        { 0, 50, 0, 50 },
    };
    scores_grid(rounds);
}

/**
 * @brief Program entry point. Reports on five scores, adds a bonus, reports again.
 * @return Zero when the program ends well.
 */
int main(void)
{
    int scores[] = { 90, 72, 85, 60, 100 };
    int count = (int)(sizeof(scores) / sizeof(scores[0]));
    scores_report(scores, count);
    scores_add(scores, count, SCORES_BONUS);
    scores_report(scores, count);
    main_rounds();
    scores_line();
    return 0;
}
