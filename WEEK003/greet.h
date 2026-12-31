/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: greet.h
 * Desc: The list of greeting and score functions that other files may call.
 * Created: 2026-12-30
 */

#ifndef GREET_H
#define GREET_H

/** How many points one coin is worth. */
#define GREET_COIN_POINTS 10

/**
 * @brief Print a line of dashes to split the output into parts.
 * @return Nothing.
 */
void greet_line(void);

/**
 * @brief Print a greeting for one name.
 * @param name The name to greet.
 * @return Nothing.
 */
void greet_hello(const char *name);

/**
 * @brief Work out the bonus points that a number of coins is worth.
 * @param coins How many coins the player picked up.
 * @return The bonus points for those coins.
 */
int greet_bonus(int coins);

/**
 * @brief Work out a final score from points and coins.
 * @param points The points the player earned.
 * @param coins How many coins the player picked up.
 * @return The points plus the bonus for the coins.
 */
int greet_total(int points, int coins);

/**
 * @brief Print the score line for one player.
 * @param name The name of the player.
 * @param total The final score to show.
 * @return Nothing.
 */
void greet_score(const char *name, int total);

/**
 * @brief Greet one player and print their final score.
 * @param name The name of the player.
 * @param points The points the player earned.
 * @param coins How many coins the player picked up.
 * @return Nothing.
 */
void greet_player(const char *name, int points, int coins);

#endif /* GREET_H */
