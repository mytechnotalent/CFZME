/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 31 program: step into the engine folder for the
 *       assets, open the modded game, run frames until the window closes,
 *       then clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 31 game: the engine with five mods.
 * @return Zero when the program ends well.
 */
int main(void)
{
    Game game;
    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
}
