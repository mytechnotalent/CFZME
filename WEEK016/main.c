/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 16 viewer: take the name of a model file from
 *       the command line, open the game, run frames, then clean up.
 * Created: 2026-12-30
 */

#include "game.h"

#include <stdio.h>

/**
 * @brief Say how to start the viewer when no model file was named.
 * @param name The name the program was started with.
 * @return One, the exit code for "something went wrong".
 */
static int main_usage(const char *name)
{
    printf("usage: %s model.glb\n", name);
    return 1;
}

/**
 * @brief Program entry point for the Week 16 viewer: walk round one model.
 * @param argc How many words were on the command line.
 * @param argv The words; argv[1] is the model file to load.
 * @return Zero when the program ends well, one if no file was named.
 */
int main(int argc, char *argv[])
{
    Game game;
    if (argc < 2) return main_usage(argv[0]);
    game_start(&game, argv[1]);
    game_run(&game);
    game_stop(&game);
    return 0;
}
