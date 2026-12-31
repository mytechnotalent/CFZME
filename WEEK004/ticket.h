/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: ticket.h
 * Desc: The list of decision functions: ticket prices, the exit and game over.
 * Created: 2026-12-30
 */

#ifndef TICKET_H
#define TICKET_H

/** Visitors younger than this get in free. */
#define TICKET_FREE_AGE 5
/** Visitors this old or older pay an adult price. */
#define TICKET_ADULT_AGE 18
/** Visitors this old or older pay the senior price. */
#define TICKET_SENIOR_AGE 65
/** The price of a child ticket, in dollars. */
#define TICKET_CHILD_PRICE 8
/** The price of an adult ticket, in dollars. */
#define TICKET_ADULT_PRICE 12
/** The price of a senior ticket, in dollars. */
#define TICKET_SENIOR_PRICE 6
/** How near the player must be to use the exit, in meters. */
#define TICKET_REACH 2.6f
/** How many pieces the player must collect to open the exit. */
#define TICKET_PIECES 3

/**
 * @brief Choose between the adult price and the senior price.
 * @param age The age of a visitor who is 18 or older, in years.
 * @return The ticket price in dollars.
 */
int ticket_adult_price(int age);

/**
 * @brief Work out the ticket price for any age.
 * @param age The age of the visitor, in years.
 * @return The ticket price in dollars; zero means free.
 */
int ticket_price(int age);

/**
 * @brief Print the ticket line for one age.
 * @param age The age of the visitor, in years.
 * @return Nothing.
 */
void ticket_show(int age);

/**
 * @brief Say whether the exit is close enough to use.
 * @param distance How far the player is from the exit, in meters.
 * @return One if the exit is in reach, else zero.
 */
int ticket_in_reach(float distance);

/**
 * @brief Say whether the player has collected every piece.
 * @param pieces How many pieces the player has collected.
 * @return One if no piece is missing, else zero.
 */
int ticket_has_all(int pieces);

/**
 * @brief Say whether the exit will open: in reach and every piece collected.
 * @param distance How far the player is from the exit, in meters.
 * @param pieces How many pieces the player has collected.
 * @return One if the exit will open, else zero.
 */
int ticket_can_exit(float distance, int pieces);

/**
 * @brief Turn a number of missing pieces into words.
 * @param left How many pieces are still missing.
 * @return A short piece of text that describes the number.
 */
const char *ticket_left_text(int left);

/**
 * @brief Print the reason the exit stays shut.
 * @param distance How far the player is from the exit, in meters.
 * @param pieces How many pieces the player has collected.
 * @return Nothing.
 */
void ticket_why_shut(float distance, int pieces);

/**
 * @brief Try the exit and print what happens.
 * @param distance How far the player is from the exit, in meters.
 * @param pieces How many pieces the player has collected.
 * @return Nothing.
 */
void ticket_exit(float distance, int pieces);

/**
 * @brief Say whether the player has run out of health.
 * @param health The health the player has left.
 * @return One if the health is zero or less, else zero.
 */
int ticket_is_down(int health);

/**
 * @brief Say whether the game has ended, by a win or by a loss.
 * @param health The health the player has left.
 * @param won One if the player has won, else zero.
 * @return One if the game is over, else zero.
 */
int ticket_game_over(int health, int won);

/**
 * @brief Print whether the game goes on for one health and one win flag.
 * @param health The health the player has left.
 * @param won One if the player has won, else zero.
 * @return Nothing.
 */
void ticket_status(int health, int won);

#endif /* TICKET_H */
