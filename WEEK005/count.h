/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: count.h
 * Desc: The list of loop functions that other files may call.
 * Created: 2026-12-30
 */

#ifndef COUNT_H
#define COUNT_H

/** How far the dot moves in one simulated frame. */
#define COUNT_SPEED 2

/**
 * @brief Count up from one with a for loop and print each number.
 * @param last The last number to print.
 * @return Nothing.
 */
void count_up(int last);

/**
 * @brief Count down to one with a while loop and print each number.
 * @param first The first number to print.
 * @return Nothing.
 */
void count_down(int first);

/**
 * @brief Count down with a do-while loop, which always runs at least once.
 * @param first The first number to print.
 * @return Nothing.
 */
void count_once(int first);

/**
 * @brief Count up from one but leave one number out, using continue.
 * @param last The last number to print.
 * @param skip The number to leave out.
 * @return Nothing.
 */
void count_skip(int last, int skip);

/**
 * @brief Count up from one but leave the loop early, using break.
 * @param last The last number the loop could reach.
 * @param stop The number at which the loop ends early.
 * @return Nothing.
 */
void count_stop(int last, int stop);

/**
 * @brief Add up every whole number from one to a last number.
 * @param last The last number to add.
 * @return The sum of the numbers from one to last.
 */
int count_sum(int last);

/**
 * @brief Count the hits it takes to bring health down to zero.
 * @param health The health at the start.
 * @param damage The health one hit takes away. It must be more than zero.
 * @return The number of hits.
 */
int count_hits(int health, int damage);

/**
 * @brief Print a grid of marks with one loop inside another.
 * @param rows How many rows the grid has.
 * @param cols How many marks each row has.
 * @return Nothing.
 */
void count_grid(int rows, int cols);

/**
 * @brief Run a small pretend game loop that moves a dot each frame.
 * @param frames How many frames to run.
 * @return Nothing.
 */
void count_frames(int frames);

#endif /* COUNT_H */
