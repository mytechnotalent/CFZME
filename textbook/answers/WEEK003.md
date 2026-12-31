## Week 3

### Review answers

1. A **return type**, a **name**, a list of **parameters** in round brackets, and a **body** in braces. The first three together are the function's signature.
2. A **parameter** is the variable in the function's signature that receives a value, such as `int coins`. An **argument** is the value given in a call, such as `3`. At the call, each argument is copied into its parameter, in order.
3. As a return type, `void` means the function hands nothing back. In a parameter list, `(void)` means the function takes nothing in.
4. It ends the function at once, and it hands a value back to the caller.
5. A **declaration** is the signature followed by a semicolon; it says the function exists and how to call it. A **definition** is the signature with a body; it says what the function does. The declaration goes in the header (`.h`). The definition goes in the `.c` file.
6. `#ifndef GREET_H` asks whether the name `GREET_H` is not yet defined; `#define GREET_H` defines it; `#endif` ends the guarded part. The first time the header is pasted into a file, its text is used. Any later time, the name is already defined, so the text is skipped. Every header has one because headers include other headers, so the same header can easily arrive twice, and some things (such as a `struct`) may be written only once.
7. The **compiler**. It reached a call to a function it has seen no declaration for. The usual fix is to `#include` the header that declares the function (or to correct a misspelled name).
8. The **linker**. A function was declared and called, but no definition of it was found. The usual fix is to add the `.c` file that defines it to the build (to `SOURCES` in the Makefile).
9. Listing `greet.h` after the colon tells `make` to rebuild the program when the header changes. It is not given to the compiler because a header is never compiled on its own; it reaches the compiler by `#include` inside the `.c` files.
10. Any one of these: the code is written once, so a change is made in one place and every call gets it; a bug can be fixed once; each small function has a name that says what it does, so the place to change is easy to find.

### Your Turn: worked solutions

**1. Easy: a fourth player.** `main.c` becomes:

```c
int main(void)
{
    greet_player("Ada", 120, 3);
    greet_player("Linus", 80, 5);
    greet_player("Grace", 200, 0);
    greet_player("You", 50, 2);
    greet_line();
    return 0;
}
```

The prediction: 50 + 2 × 10 = 70. The new lines of output:

```
------------------------------
Hello, You! Welcome to C.
Score for You: 70
------------------------------
```

`main` now has six lines in its body, which is still within the eight-line rule.

**2. Easy: change the greeting.** One line of `greet.c` changes:

```c
void greet_hello(const char *name)
{
    printf("Hello, %s! Welcome to the game.\n", name);
}
```

```
------------------------------
Hello, Ada! Welcome to the game.
Score for Ada: 150
------------------------------
Hello, Linus! Welcome to the game.
Score for Linus: 130
------------------------------
Hello, Grace! Welcome to the game.
Score for Grace: 200
------------------------------
```

Three lines of output changed. One line of code changed. That is the point of a function.

**3. Medium: `greet_double`.** Add the declaration to `greet.h`:

```c
/**
 * @brief Double a number of points.
 * @param points The points to double.
 * @return Two times the points.
 */
int greet_double(int points);
```

Add the definition to `greet.c`:

```c
int greet_double(int points)
{
    return points * 2;
}
```

Add the call to `main`, after the last `greet_line();`:

```c
    greet_line();
    greet_score("Ada", greet_double(150));
    return 0;
```

The last lines of output:

```
Score for Grace: 200
------------------------------
Score for Ada: 300
```

`greet_double(150)` runs first and hands back `300`. That `300` then becomes the second argument of `greet_score`.

**4. Medium: break it on purpose.**

With `#include "greet.h"` deleted from `main.c`, the **compiler** complains:

```
main.c:17:5: error: call to undeclared function 'greet_player'; ISO C99 and later do not support implicit function declarations [-Wimplicit-function-declaration]
```

It has no declaration for `greet_player` or `greet_line`, so it cannot check the calls.

With `greet.c` removed from `SOURCES`, the compiler is satisfied (the header is included) but the **linker** complains:

```
Undefined symbols for architecture arm64:
  "_greet_line", referenced from:
  ...
  "_greet_player", referenced from:
  ...
ld: symbol(s) not found for architecture arm64
```

The functions are declared but their definitions were never compiled, so the linker cannot find them.

**5. Game: health.** Add to `greet.h`, above `#endif`:

```c
/**
 * @brief Work out the health left after one hit.
 * @param health The health before the hit.
 * @param hit How much health the hit takes away.
 * @return The health that is left.
 */
int greet_damage(int health, int hit);

/**
 * @brief Print the health line for one player.
 * @param name The name of the player.
 * @param health The health to show.
 * @return Nothing.
 */
void greet_health(const char *name, int health);
```

Add to `greet.c`:

```c
int greet_damage(int health, int hit)
{
    return health - hit;
}

void greet_health(const char *name, int health)
{
    printf("Health for %s: %d\n", name, health);
}
```

Add to `main`, after the last `greet_line();`:

```c
    greet_health("Ada", greet_damage(100, 35));
```

The last lines of output:

```
Score for Grace: 200
------------------------------
Health for Ada: 65
```

One function answers (`greet_damage`) and one function shows (`greet_health`). The game keeps the same split.

**6. Hard: change a signature.** In `greet.h`, add the constant and the new declaration, and change two declarations:

```c
/** How many points one coin is worth. */
#define GREET_COIN_POINTS 10
/** How many points one spare life is worth. */
#define GREET_LIFE_POINTS 50
```

```c
/**
 * @brief Work out the bonus points that a number of spare lives is worth.
 * @param lives How many lives the player has left.
 * @return The bonus points for those lives.
 */
int greet_lives_bonus(int lives);

/**
 * @brief Work out a final score from points, coins and lives.
 * @param points The points the player earned.
 * @param coins How many coins the player picked up.
 * @param lives How many lives the player has left.
 * @return The points plus the bonus for the coins and the lives.
 */
int greet_total(int points, int coins, int lives);
```

```c
/**
 * @brief Greet one player and print their final score.
 * @param name The name of the player.
 * @param points The points the player earned.
 * @param coins How many coins the player picked up.
 * @param lives How many lives the player has left.
 * @return Nothing.
 */
void greet_player(const char *name, int points, int coins, int lives);
```

In `greet.c`:

```c
int greet_lives_bonus(int lives)
{
    return lives * GREET_LIFE_POINTS;
}

int greet_total(int points, int coins, int lives)
{
    int bonus = greet_bonus(coins);
    int extra = greet_lives_bonus(lives);
    return points + bonus + extra;
}
```

```c
void greet_player(const char *name, int points, int coins, int lives)
{
    int total = greet_total(points, coins, lives);
    greet_line();
    greet_hello(name);
    greet_score(name, total);
}
```

In `main.c`:

```c
    greet_player("Ada", 120, 3, 2);
    greet_player("Linus", 80, 5, 1);
    greet_player("Grace", 200, 0, 3);
```

The output:

```
------------------------------
Hello, Ada! Welcome to C.
Score for Ada: 250
------------------------------
Hello, Linus! Welcome to C.
Score for Linus: 180
------------------------------
Hello, Grace! Welcome to C.
Score for Grace: 350
------------------------------
```

Check: Ada 120 + 30 + 100 = 250. Linus 80 + 50 + 50 = 180. Grace 200 + 0 + 150 = 350. A change to a signature has to be made in the declaration, the definition and every call. If you miss one, the compiler tells you which, with an error such as `too few arguments to function call, expected 3, have 2`.

**7. Hard: a second module.** The new header, `health.h` (with the usual file header comment above it):

```c
#ifndef HEALTH_H
#define HEALTH_H

/**
 * @brief Work out the health left after one hit.
 * @param health The health before the hit.
 * @param hit How much health the hit takes away.
 * @return The health that is left.
 */
int health_damage(int health, int hit);

/**
 * @brief Print the health line for one player.
 * @param name The name of the player.
 * @param health The health to show.
 * @return Nothing.
 */
void health_show(const char *name, int health);

#endif /* HEALTH_H */
```

The new source file, `health.c` (with the file header comment above it):

```c
#include "health.h"

#include <stdio.h>

int health_damage(int health, int hit)
{
    return health - hit;
}

void health_show(const char *name, int health)
{
    printf("Health for %s: %d\n", name, health);
}
```

`main.c` includes both headers and calls the new names:

```c
#include "greet.h"
#include "health.h"
```

```c
    greet_line();
    health_show("Ada", health_damage(100, 35));
    return 0;
```

The `Makefile` lists the new files:

```makefile
SOURCES := main.c greet.c health.c
HEADERS := greet.h health.h
```

And `build.sh`:

```bash
SOURCES="main.c greet.c health.c"
```

`make` now prints:

```
cc -std=c17 -Wall -Wextra main.c greet.c health.c -o greet
```

and the last lines of output are the same as in exercise 5:

```
------------------------------
Health for Ada: 65
```

The program does the same thing, but the health code now has a home of its own. This is how the game grows: one module at a time.
