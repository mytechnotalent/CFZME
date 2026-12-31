/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 15 viewer: pick the model file, open the game,
 *       run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 15 viewer: walk round a model file.
 * @param argc How many words were on the command line.
 * @param argv The words of the command line; the first is the program.
 * @return Zero when the program ends well.
 */
int main(int argc, char *argv[])
{
    Game game;
    game_start(&game, game_model_path(argc, argv));
    game_run(&game);
    game_stop(&game);
    return 0;
}
