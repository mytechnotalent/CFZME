/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: run every part of the values module in turn.
 * Created: 2026-12-30
 */

#include "values.h"

/**
 * @brief Program entry point. Shows each kind of value, one part at a time.
 * @return Zero when the program ends well.
 */
int main(void)
{
    values_ints();
    values_floats();
    values_chars();
    values_math();
    values_divide();
    values_sizes();
    values_overflow();
    return 0;
}
