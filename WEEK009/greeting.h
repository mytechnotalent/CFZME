/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: greeting.h
 * Desc: The list of string functions that other files may call.
 * Created: 2026-12-30
 */

#ifndef GREETING_H
#define GREETING_H

/** How many bytes a name may use, counting the zero byte at its end. */
#define GREETING_NAME_SIZE 16

/** How many bytes a line of game text may use, counting the zero byte. */
#define GREETING_LINE_SIZE 48

/**
 * @brief Count the characters in a string by walking it to its zero byte.
 * @param text The string to measure.
 * @return How many characters come before the zero byte.
 */
int greeting_length(const char *text);

/**
 * @brief Say whether two strings hold the same characters.
 * @param a The first string.
 * @param b The second string.
 * @return One if the two strings match, zero if they do not.
 */
int greeting_same(const char *a, const char *b);

/**
 * @brief Copy a string into a buffer without ever writing past its end.
 * @param dest The buffer to copy into.
 * @param size How many bytes the buffer holds.
 * @param src The string to copy from.
 * @return Nothing.
 */
void greeting_copy(char *dest, int size, const char *src);

/**
 * @brief Turn one small letter into its capital letter.
 * @param c The character to change.
 * @return The capital letter, or the same character if it was not a small letter.
 */
char greeting_upper_char(char c);

/**
 * @brief Turn every small letter of a string into a capital letter.
 * @param text The string to change in place.
 * @return Nothing.
 */
void greeting_upper(char *text);

/**
 * @brief Print every byte of a string as a character and as a number.
 * @param text The string to show, zero byte included.
 * @return Nothing.
 */
void greeting_bytes(const char *text);

/**
 * @brief Build the game's status line from three numbers.
 * @param line The buffer to build the text in.
 * @param size How many bytes the buffer holds.
 * @param have How many pieces the player has picked up.
 * @param total How many pieces there are in the level.
 * @param drones How many drones are still flying.
 * @return Nothing.
 */
void greeting_hud(char *line, int size, int have, int total, int drones);

/**
 * @brief Ask for a name and read one line that the user types.
 * @param name The buffer to put the name in.
 * @param size How many bytes the buffer holds.
 * @return Nothing.
 */
void greeting_ask(char *name, int size);

/**
 * @brief Print a greeting for one name.
 * @param name The name to greet.
 * @return Nothing.
 */
void greeting_hello(const char *name);

#endif /* GREETING_H */
