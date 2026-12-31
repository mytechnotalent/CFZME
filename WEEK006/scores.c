/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: scores.c
 * Desc: The bodies of the array functions listed in scores.h.
 * Created: 2026-12-30
 */

#include "scores.h"

#include <stdio.h>

void scores_line(void)
{
    printf("------------------------------\n");
}

void scores_print(const int scores[], int count)
{
    for (int i = 0; i < count; i++) {
        printf("scores[%d] = %d\n", i, scores[i]);
    }
}

int scores_total(const int scores[], int count)
{
    int total = 0;
    for (int i = 0; i < count; i++) {
        total += scores[i];
    }
    return total;
}

int scores_highest(const int scores[], int count)
{
    int best = scores[0];
    for (int i = 1; i < count; i++) {
        if (scores[i] > best) {
            best = scores[i];
        }
    }
    return best;
}

int scores_above(const int scores[], int count, int limit)
{
    int found = 0;
    for (int i = 0; i < count; i++) {
        if (scores[i] > limit) {
            found++;
        }
    }
    return found;
}

void scores_add(int scores[], int count, int bonus)
{
    for (int i = 0; i < count; i++) {
        scores[i] += bonus;
    }
}

void scores_report(const int scores[], int count)
{
    scores_line();
    scores_print(scores, count);
    printf("Total:    %d\n", scores_total(scores, count));
    printf("Highest:  %d\n", scores_highest(scores, count));
    printf("Above %d: %d\n", SCORES_PASS, scores_above(scores, count, SCORES_PASS));
}

void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS])
{
    scores_line();
    for (int p = 0; p < SCORES_PLAYERS; p++) {
        printf("Player %d:", p);
        for (int r = 0; r < SCORES_ROUNDS; r++) {
            printf("%4d", grid[p][r]);
        }
        printf("  = %d\n", scores_total(grid[p], SCORES_ROUNDS));
    }
}
