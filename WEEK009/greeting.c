/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: greeting.c
 * Desc: The bodies of the string functions listed in greeting.h.
 * Created: 2026-12-30
 */

#include "greeting.h"

#include <stdio.h>
#include <string.h>

/**
 * @brief Cut the new-line character off the end of a string, if there is one.
 * @param text The string to trim in place.
 * @return Nothing.
 */
static void greeting_trim(char *text)
{
    int length = greeting_length(text);
    if (length > 0 && text[length - 1] == '\n') text[length - 1] = '\0';
}

int greeting_length(const char *text)
{
    int count = 0;
    while (text[count] != '\0') {
        count++;
    }
    return count;
}

int greeting_same(const char *a, const char *b)
{
    return strcmp(a, b) == 0;
}

void greeting_copy(char *dest, int size, const char *src)
{
    strncpy(dest, src, size - 1);
    dest[size - 1] = '\0';
}

char greeting_upper_char(char c)
{
    if (c >= 'a' && c <= 'z') return c - 'a' + 'A';
    return c;
}

void greeting_upper(char *text)
{
    for (int i = 0; text[i] != '\0'; i++) {
        text[i] = greeting_upper_char(text[i]);
    }
}

void greeting_bytes(const char *text)
{
    int length = greeting_length(text);
    for (int i = 0; i < length; i++) {
        printf("  [%d] '%c' = %d\n", i, text[i], text[i]);
    }
    printf("  [%d] '\\0' = %d\n", length, text[length]);
}

void greeting_hud(char *line, int size, int have, int total, int drones)
{
    snprintf(line, size, "Pieces: %d / %d   Drones: %d", have, total, drones);
}

void greeting_ask(char *name, int size)
{
    printf("What is your name? ");
    if (fgets(name, size, stdin) == NULL) name[0] = '\0';
    greeting_trim(name);
}

void greeting_hello(const char *name)
{
    printf("Hello, %s! Welcome to C.\n", name);
}
