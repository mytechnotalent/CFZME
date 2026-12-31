/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: greet three players and print their scores.
 * Created: 2026-12-30
 */

#include "greet.h"

/**
 * @brief Program entry point. Greets three players, then draws a last line.
 * @return Zero when the program ends well.
 */
int main(void)
{
    greet_player("Ada", 120, 3);
    greet_player("Linus", 80, 5);
    greet_player("Grace", 200, 0);
    greet_line();
    return 0;
}
