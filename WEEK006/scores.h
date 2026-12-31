/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: scores.h
 * Desc: The list of array functions that total, search and print scores.
 * Created: 2026-12-30
 */

#ifndef SCORES_H
#define SCORES_H

/** A score must be higher than this to count as a pass. */
#define SCORES_PASS 80
/** How many points the bonus adds to every score. */
#define SCORES_BONUS 5
/** How many players the grid of rounds holds: its rows. */
#define SCORES_PLAYERS 3
/** How many rounds each player played: the grid's columns. */
#define SCORES_ROUNDS 4

/**
 * @brief Print a line of dashes to split the output into parts.
 * @return Nothing.
 */
void scores_line(void);

/**
 * @brief Print every score in an array, one on each line, with its index.
 * @param scores The array of scores to print.
 * @param count How many scores the array holds.
 * @return Nothing.
 */
void scores_print(const int scores[], int count);

/**
 * @brief Add up every score in an array.
 * @param scores The array of scores to add up.
 * @param count How many scores the array holds.
 * @return The sum of all the scores.
 */
int scores_total(const int scores[], int count);

/**
 * @brief Find the highest score in an array.
 * @param scores The array of scores to search; it must hold at least one.
 * @param count How many scores the array holds.
 * @return The highest score found.
 */
int scores_highest(const int scores[], int count);

/**
 * @brief Count the scores in an array that are higher than a limit.
 * @param scores The array of scores to search.
 * @param count How many scores the array holds.
 * @param limit The number a score must be higher than to be counted.
 * @return How many scores are higher than the limit.
 */
int scores_above(const int scores[], int count, int limit);

/**
 * @brief Add a bonus to every score in the caller's own array.
 * @param scores The array of scores to change.
 * @param count How many scores the array holds.
 * @param bonus The points to add to each score.
 * @return Nothing.
 */
void scores_add(int scores[], int count, int bonus);

/**
 * @brief Print an array of scores, then its total, highest and pass count.
 * @param scores The array of scores to report on.
 * @param count How many scores the array holds.
 * @return Nothing.
 */
void scores_report(const int scores[], int count);

/**
 * @brief Print a grid of scores, one player on each line, with a total.
 * @param grid The grid: one row for each player, one column for each round.
 * @return Nothing.
 */
void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS]);

#endif /* SCORES_H */
