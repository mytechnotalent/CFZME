/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The final game's start: open the game, run frames until the window
 *       closes, then clean up. Gather every inventory piece, open the doors
 *       with E, and reach the exit to win.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the final game.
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
