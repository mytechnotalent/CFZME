/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: values.h
 * Desc: The list of what the values module can do: show numbers and letters.
 * Created: 2026-12-30
 */

#ifndef VALUES_H
#define VALUES_H

/**
 * @brief Make two whole numbers, print them, then change one of them.
 * @return Nothing.
 */
void values_ints(void);

/**
 * @brief Make numbers with a fraction and print them in several ways.
 * @return Nothing.
 */
void values_floats(void);

/**
 * @brief Make one letter and print it as a letter and as a number.
 * @return Nothing.
 */
void values_chars(void);

/**
 * @brief Add, subtract and multiply game values and print the answers.
 * @return Nothing.
 */
void values_math(void);

/**
 * @brief Divide whole numbers and numbers with a fraction, and print both.
 * @return Nothing.
 */
void values_divide(void);

/**
 * @brief Print how many bytes of memory each type of value takes.
 * @return Nothing.
 */
void values_sizes(void);

/**
 * @brief Fill a small box to its limit, add one, and print what happens.
 * @return Nothing.
 */
void values_overflow(void);

#endif /* VALUES_H */
