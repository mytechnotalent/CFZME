/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: count.c
 * Desc: The bodies of the loop functions listed in count.h.
 * Created: 2026-12-30
 */

#include "count.h"

#include <stdio.h>

void count_up(int last)
{
    printf("up:    ");
    for (int i = 1; i <= last; i++) {
        printf("%d ", i);
    }
    printf("\n");
}

void count_down(int first)
{
    int n = first;
    printf("down:  ");
    while (n >= 1) {
        printf("%d ", n);
        n--;
    }
    printf("liftoff\n");
}

void count_once(int first)
{
    int n = first;
    printf("once:  ");
    do {
        printf("%d ", n);
        n--;
    } while (n >= 1);
    printf("\n");
}

void count_skip(int last, int skip)
{
    printf("skip:  ");
    for (int i = 1; i <= last; i++) {
        if (i == skip) continue;
        printf("%d ", i);
    }
    printf("\n");
}

void count_stop(int last, int stop)
{
    printf("stop:  ");
    for (int i = 1; i <= last; i++) {
        if (i == stop) break;
        printf("%d ", i);
    }
    printf("\n");
}

int count_sum(int last)
{
    int total = 0;
    for (int i = 1; i <= last; i++) {
        total += i;
    }
    return total;
}

int count_hits(int health, int damage)
{
    int hits = 0;
    while (health > 0) {
        health -= damage;
        hits++;
    }
    return hits;
}

void count_grid(int rows, int cols)
{
    for (int row = 0; row < rows; row++) {
        for (int col = 0; col < cols; col++) {
            printf("# ");
        }
        printf("\n");
    }
}

/**
 * @brief Work out where the dot is after one more frame.
 * @param x Where the dot is now.
 * @return Where the dot is one frame later.
 */
static int count_update(int x)
{
    return x + COUNT_SPEED;
}

/**
 * @brief Print one frame: its number, the dot's position, and the dot.
 * @param frame The number of the frame.
 * @param x Where the dot is, in spaces from the left wall.
 * @return Nothing.
 */
static void count_draw(int frame, int x)
{
    printf("frame %d  x = %d  |", frame, x);
    for (int i = 0; i < x; i++) {
        printf(" ");
    }
    printf("@\n");
}

void count_frames(int frames)
{
    int x = 0;
    for (int frame = 1; frame <= frames; frame++) {
        x = count_update(x);
        count_draw(frame, x);
    }
}
