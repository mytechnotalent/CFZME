/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: sell tickets, try the exit and check for game over.
 * Created: 2026-12-30
 */

#include "ticket.h"

#include <stdio.h>

/**
 * @brief Print the ticket line for five visitors of different ages.
 * @return Nothing.
 */
void main_tickets(void)
{
    printf("--- Tickets ---\n");
    ticket_show(3);
    ticket_show(5);
    ticket_show(10);
    ticket_show(30);
    ticket_show(70);
}

/**
 * @brief Try the exit from far away and then with one, two and three pieces.
 * @return Nothing.
 */
void main_exit(void)
{
    printf("--- The exit ---\n");
    ticket_exit(9.0f, 3);
    ticket_exit(2.0f, 0);
    ticket_exit(2.0f, 1);
    ticket_exit(2.0f, 2);
    ticket_exit(2.0f, 3);
}

/**
 * @brief Check for game over with four mixes of health and winning.
 * @return Nothing.
 */
void main_status(void)
{
    printf("--- Game over? ---\n");
    ticket_status(80, 0);
    ticket_status(0, 0);
    ticket_status(-5, 0);
    ticket_status(80, 1);
}

/**
 * @brief Program entry point. Runs the three parts of the program in order.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_tickets();
    main_exit();
    main_status();
    return 0;
}
