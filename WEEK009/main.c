/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: seven short demos of strings and text.
 * Created: 2026-12-30
 */

#include "greeting.h"

#include <stdio.h>
#include <string.h>

/**
 * @brief Show a string as the row of bytes it really is, and measure it twice.
 * @return Nothing.
 */
static void main_bytes(void)
{
    char name[GREETING_NAME_SIZE] = "Ada";
    printf("== A string is bytes ==\n");
    printf("Text: %s\n", name);
    greeting_bytes(name);
    printf("Length by hand: %d\n", greeting_length(name));
    printf("Length by strlen: %zu\n", strlen(name));
}

/**
 * @brief Show a pointer to a string literal next to an array you may change.
 * @return Nothing.
 */
static void main_kinds(void)
{
    const char *title = "C From Zero";
    char name[GREETING_NAME_SIZE] = "ada";
    name[0] = 'A';
    printf("== Two kinds of string ==\n");
    printf("Pointer to a literal: %s\n", title);
    printf("Array you may change: %s\n", name);
}

/**
 * @brief Compare strings the right way, with strcmp.
 * @return Nothing.
 */
static void main_compare(void)
{
    char typed[GREETING_NAME_SIZE] = "open";
    printf("== Comparing ==\n");
    printf("open and open the same? %d\n", greeting_same(typed, "open"));
    printf("open and Open the same? %d\n", greeting_same(typed, "Open"));
    printf("strcmp of apple and banana: %d\n", strcmp("apple", "banana"));
}

/**
 * @brief Copy a short name and a too-long name into the same small buffer.
 * @return Nothing.
 */
static void main_copy(void)
{
    char name[GREETING_NAME_SIZE];
    printf("== Copying safely ==\n");
    greeting_copy(name, GREETING_NAME_SIZE, "Grace");
    printf("Short name: %s\n", name);
    greeting_copy(name, GREETING_NAME_SIZE, "Bartholomew Maximilian");
    printf("Long name:  %s (%d kept)\n", name, greeting_length(name));
}

/**
 * @brief Build the game's status line twice, from two sets of numbers.
 * @return Nothing.
 */
static void main_hud(void)
{
    char line[GREETING_LINE_SIZE];
    printf("== Building text from numbers ==\n");
    greeting_hud(line, GREETING_LINE_SIZE, 0, 3, 8);
    printf("%s\n", line);
    greeting_hud(line, GREETING_LINE_SIZE, 2, 3, 5);
    printf("%s\n", line);
}

/**
 * @brief Do math on letters, and turn a message into capitals.
 * @return Nothing.
 */
static void main_letters(void)
{
    char shout[GREETING_NAME_SIZE] = "you win";
    printf("== Letters are numbers ==\n");
    printf("'A' is %d, and 'A' + 1 is '%c'\n", 'A', 'A' + 1);
    printf("'a' - 'A' is %d\n", 'a' - 'A');
    greeting_upper(shout);
    printf("Shouted: %s\n", shout);
}

/**
 * @brief Read a name from the keyboard and greet it.
 * @return Nothing.
 */
static void main_ask(void)
{
    char name[GREETING_NAME_SIZE];
    printf("== Reading a line ==\n");
    greeting_ask(name, GREETING_NAME_SIZE);
    greeting_hello(name);
}

/**
 * @brief Program entry point. Runs the seven demos in order.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_bytes();
    main_kinds();
    main_compare();
    main_copy();
    main_hud();
    main_letters();
    main_ask();
    return 0;
}
