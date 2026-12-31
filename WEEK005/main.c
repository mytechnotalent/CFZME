/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: run every loop of the week and print the results.
 * Created: 2026-12-30
 */

#include "count.h"

#include <stdio.h>

/**
 * @brief Run the five loops that print a row of numbers.
 * @return Nothing.
 */
static void main_counts(void)
{
    count_up(5);
    count_down(5);
    count_once(0);
    count_skip(6, 3);
    count_stop(6, 4);
}

/**
 * @brief Print the answers of the two loops that work a number out.
 * @return Nothing.
 */
static void main_totals(void)
{
    printf("sum:   %d\n", count_sum(10));
    printf("hits:  %d\n", count_hits(100, 35));
}

/**
 * @brief Program entry point. Runs the counts, the totals, the grid and the frames.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_counts();
    main_totals();
    count_grid(3, 5);
    count_frames(4);
    return 0;
}
