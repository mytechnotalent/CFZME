/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: ticket.c
 * Desc: The bodies of the decision functions listed in ticket.h.
 * Created: 2026-12-30
 */

#include "ticket.h"

#include <stdio.h>

int ticket_adult_price(int age)
{
    if (age < TICKET_SENIOR_AGE) {
        return TICKET_ADULT_PRICE;
    }
    else {
        return TICKET_SENIOR_PRICE;
    }
}

int ticket_price(int age)
{
    if (age < TICKET_FREE_AGE) {
        return 0;
    }
    else if (age < TICKET_ADULT_AGE) {
        return TICKET_CHILD_PRICE;
    }
    return ticket_adult_price(age);
}

void ticket_show(int age)
{
    int price = ticket_price(age);
    if (price == 0) {
        printf("Age %d: free\n", age);
    }
    else {
        printf("Age %d: $%d\n", age, price);
    }
}

int ticket_in_reach(float distance)
{
    return distance <= TICKET_REACH;
}

int ticket_has_all(int pieces)
{
    return pieces >= TICKET_PIECES;
}

int ticket_can_exit(float distance, int pieces)
{
    return ticket_in_reach(distance) && ticket_has_all(pieces);
}

const char *ticket_left_text(int left)
{
    switch (left) {
    case 1:
        return "one piece to go";
    case 2:
        return "two pieces to go";
    default:
        return "every piece to go";
    }
}

void ticket_why_shut(float distance, int pieces)
{
    if (!ticket_in_reach(distance)) {
        printf("too far away\n");
    }
    else {
        printf("locked, %s\n", ticket_left_text(TICKET_PIECES - pieces));
    }
}

void ticket_exit(float distance, int pieces)
{
    printf("Distance %.1f, pieces %d: ", distance, pieces);
    if (ticket_can_exit(distance, pieces)) {
        printf("open, you win\n");
        return;
    }
    ticket_why_shut(distance, pieces);
}

int ticket_is_down(int health)
{
    return health <= 0;
}

int ticket_game_over(int health, int won)
{
    return won || ticket_is_down(health);
}

void ticket_status(int health, int won)
{
    const char *text = ticket_game_over(health, won) ? "game over" : "keep playing";
    printf("Health %d, won %d: %s\n", health, won, text);
}
