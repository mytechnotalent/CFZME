## Week 7

### Review answers

1. An **array** holds many values of the **same** type, and you reach one with a number: `scores[2]`. A **struct** holds values that may be of **different** types, and you reach one with a name: `hero.health`. An array is for a list of things. A struct is for the different details of one thing.
2. `typedef` gives the type a second, one-word name. `typedef struct Hero { ... } Hero;` defines `struct Hero` and also makes the single word `Hero` mean the same type. Without it you would have to write both words every time: `struct Hero hero;`.
3. A list in braces that fills a struct by **field name**, such as `{ .x = 3.0f, .z = 5.0f }`. Reasons to prefer it: a reader can see which value goes to which field; the order of the fields in the header no longer matters, so reordering them cannot silently send values to the wrong fields; and any field you leave out is set to zero.
4. `hero.position` is a `Vec3`, the whole inner struct. `hero.position.x` is a `float`, one number.
5. No. The call copied `hero` into the function's parameter, the function took 25 from the **copy** and returned the copy, and nothing stored what came back. To make the change stick, store the returned struct over the original: `hero = hero_hurt(hero, 25);`.
6. `squad[2].score`. The third hero has index 2, because the first index is 0. Index first, then dot.
7. Because the function cannot find out from the array itself how many elements it has. The caller must say. A count also lets a program use only some of the slots of an array, as the game does with `door_count` and `DOOR_MAX`.
8. They are **padding**: three unused bytes that the compiler adds after `rank`. The computer wants an `int` or a `float` to start at a byte number that is a multiple of 4. Rounding the struct up from 21 to 24 bytes makes sure that when heroes sit one after another in an array, every hero, and so every `float` and `int` inside it, starts on a multiple of 4.
9. A plain value, such as `int score;` or `float health;`. A struct inside the struct, such as `Player player;` or `Weapon weapon;`. An array of structs, such as `Door doors[DOOR_MAX];` or `Drone drones[DRONE_MAX];`. (The counts `door_count`, `item_count` and `drone_count` are plain values that travel with those arrays.)
10. Any two of these: every call would copy all 1776 bytes in; every change the function made would be to the copy and would be lost unless all 1776 bytes were copied back out; and a function can return only one value. So the game passes the place where the one real `Game` lives, with `&game`. That is Week 8.

### Your Turn: worked solutions

The exercises build on each other, so each solution starts from the one before it.

**1. Easy: change the leader.** One line of `main_solo` changes:

```c
    Hero hero = hero_make('Z', 1.0f, 1.0f);
```

The prediction: the hero starts at `(1, 0, 1)` with 100 health. The call that throws its result away changes nothing. Then the hero is hurt to 75 and moved by `(1, -2)` to `(2, 0, -1)`. In the squad it picks up 2 coins, worth 20. The output:

```
Hero Z at (1.0, 0.0, 1.0) health 100 score 0
Hero Z at (1.0, 0.0, 1.0) health 100 score 0
Hero Z at (2.0, 0.0, -1.0) health 75 score 0
------------------------------
Hero Z at (2.0, 0.0, -1.0) health 75 score 20
Hero B at (0.0, 0.0, 2.0) health 0 score 0
Hero C at (-4.0, 0.0, 6.0) health 100 score 50
Squad score: 70
Heroes alive: 2 of 3
------------------------------
A Vec3 takes 12 bytes
A Hero takes 24 bytes
A squad of 3 takes 72 bytes
```

A `z` of `-1.0` is fine. A `float` can be negative.

**2. Easy: `hero_heal`.** Add the declaration to `hero.h`:

```c
/**
 * @brief Put the health of a copy of a hero back to full.
 * @param hero The hero to heal.
 * @return The healed hero.
 */
Hero hero_heal(Hero hero);
```

Add the definition to `hero.c`:

```c
Hero hero_heal(Hero hero)
{
    hero.health = HERO_HEALTH_MAX;
    return hero;
}
```

Add one line to `main_squad`, right after the hit:

```c
    squad[1] = hero_hurt(squad[1], 120);
    squad[1] = hero_heal(squad[1]);
```

The squad part of the output is now:

```
Hero Z at (2.0, 0.0, -1.0) health 75 score 20
Hero B at (0.0, 0.0, 2.0) health 100 score 0
Hero C at (-4.0, 0.0, 6.0) health 100 score 50
Squad score: 70
Heroes alive: 3 of 3
```

Hero B went down to 0 and back up to 100, so all three are alive. `main_squad` now has eight lines in its body: exactly at the limit. If you wrote `hero_heal(squad[1]);` without `squad[1] =` in front, hero B stays at 0, because the healed copy is thrown away.

**3. Medium: pass the inner struct on its own.** Add the declaration to `hero.h`, above `hero_move`:

```c
/**
 * @brief Slide a place across the floor and hand the new place back.
 * @param position The place to start from.
 * @param dx How far to move along X, in meters.
 * @param dz How far to move along Z, in meters.
 * @return The new place.
 */
Vec3 hero_step(Vec3 position, float dx, float dz);
```

In `hero.c`, add `hero_step` and shorten `hero_move`:

```c
Vec3 hero_step(Vec3 position, float dx, float dz)
{
    position.x = position.x + dx;
    position.z = position.z + dz;
    return position;
}

Hero hero_move(Hero hero, float dx, float dz)
{
    hero.position = hero_step(hero.position, dx, dz);
    return hero;
}
```

The output is exactly the same as in exercise 2. Look at the one working line of `hero_move`. `hero.position` is a whole `Vec3`, so it can be passed to a function that takes a `Vec3`. The function gets a copy of just those 12 bytes, changes the copy and returns it, and the returned `Vec3` is stored back in the field. It is "copy in, change the copy, copy back" again, on a struct inside a struct. `hero_step` knows nothing about heroes, so the enemy module in exercise 6 could use it too.

**4. Medium: break it on purpose.**

With the semicolon after `} Hero` deleted, the first error is:

```
./hero.h:34:2: error: expected ';' after struct
   34 | } Hero
      |  ^
```

Many more errors follow it, because the compiler can no longer make sense of the lines after the struct. Fix the first one and they all go.

With `hero.armor = 5;` added to `main_solo`:

```
main.c:22:10: error: no member named 'armor' in 'struct Hero'
   22 |     hero.armor = 5;
      |     ~~~~ ^
```

"Member" is another word for field. A `Hero` has no field called `armor`, and the compiler checks every dot against the struct's definition.

With the two arguments of `hero_hurt` swapped:

```
main.c:23:15: error: passing 'int' to parameter of incompatible type 'Hero' (aka 'struct Hero')
   23 |     hero_hurt(25, hero);
      |               ^~
./hero.h:60:21: note: passing argument to parameter 'hero' here
   60 | Hero hero_hurt(Hero hero, int damage);
      |                     ^
```

The first parameter is a `Hero`, and `25` is an `int`. A struct type cannot be mixed up with a number, so the compiler catches the swap. (Your line number in `hero.h` will be higher than 60 if you have done exercises 2 and 3, because the header has grown.)

**5. Medium: the best hero.** Add the declaration to `hero.h`:

```c
/**
 * @brief Find the hero with the highest score in a squad.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return The index of the hero with the highest score.
 */
int hero_squad_best(const Hero squad[], int count);
```

Add the definition to `hero.c`:

```c
int hero_squad_best(const Hero squad[], int count)
{
    int best = 0;
    for (int i = 1; i < count; i++) {
        if (squad[i].score > squad[best].score) {
            best = i;
        }
    }
    return best;
}
```

`best` holds the index of the best hero seen so far. It starts at 0, so the loop can start at 1. Each pass compares one hero's score with the best one's, and remembers the index if it is higher.

`main_squad` was at eight lines, so the reporting moves into a new private helper in `main.c`. It must be written **above** `main_squad`, because the compiler reads from top to bottom and a `static` helper has no declaration in a header:

```c
/**
 * @brief Print every hero of a squad, its totals and its best hero.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return Nothing.
 */
static void main_report(const Hero squad[], int count)
{
    hero_squad_show(squad, count);
    printf("Squad score: %d\n", hero_squad_score(squad, count));
    printf("Heroes alive: %d of %d\n", hero_squad_alive(squad, count), count);
    printf("Best: ");
    hero_show(squad[hero_squad_best(squad, count)]);
}
```

And `main_squad` becomes:

```c
static void main_squad(Hero leader)
{
    Hero squad[HERO_SQUAD] = { leader, hero_make('B', 0.0f, 2.0f), hero_make('C', -4.0f, 6.0f) };
    squad[1] = hero_hurt(squad[1], 120);
    squad[1] = hero_heal(squad[1]);
    squad[2] = hero_reward(squad[2], 5);
    squad[0] = hero_reward(squad[0], 2);
    main_report(squad, HERO_SQUAD);
}
```

The squad part of the output:

```
Hero Z at (2.0, 0.0, -1.0) health 75 score 20
Hero B at (0.0, 0.0, 2.0) health 100 score 0
Hero C at (-4.0, 0.0, 6.0) health 100 score 50
Squad score: 70
Heroes alive: 3 of 3
Best: Hero C at (-4.0, 0.0, 6.0) health 100 score 50
```

In the last line of `main_report`, the call `hero_squad_best(squad, count)` runs first and hands back `2`. That `2` is used as the index, so `squad[2]` is passed to `hero_show`.

**6. Game: an enemy module.** The new header, `enemy.h` (with the usual file header comment above it):

```c
#ifndef ENEMY_H
#define ENEMY_H

#include "hero.h"

/** The most enemies the level can hold. */
#define ENEMY_MAX 4

/** @brief One enemy in the level. */
typedef struct Enemy {
    Vec3 pos;   // Where the enemy hovers, in world space.
    int alive;  // One while the enemy is still flying.
} Enemy;

/**
 * @brief Make a living enemy hovering at a place.
 * @param x Where the enemy hovers, left or right.
 * @param z Where the enemy hovers, forward or back.
 * @return The new enemy.
 */
Enemy enemy_make(float x, float z);

/**
 * @brief Count how many enemies are still flying.
 * @param enemies The enemies.
 * @param count How many enemies there are.
 * @return The number still alive.
 */
int enemies_alive(const Enemy enemies[], int count);

#endif /* ENEMY_H */
```

`enemy.h` includes `hero.h` because the field `Vec3 pos;` needs the definition of `Vec3`. `main.c` will now receive `hero.h` twice: once directly, and once through `enemy.h`. The include guard in `hero.h` is what stops `Vec3` and `Hero` from being defined twice.

The new source file, `enemy.c` (with the file header comment above it):

```c
#include "enemy.h"

Enemy enemy_make(float x, float z)
{
    Enemy enemy = { .pos = { .x = x, .y = 1.4f, .z = z }, .alive = 1 };
    return enemy;
}

int enemies_alive(const Enemy enemies[], int count)
{
    int alive = 0;
    for (int i = 0; i < count; i++) {
        if (enemies[i].alive) {
            alive = alive + 1;
        }
    }
    return alive;
}
```

In `main.c`, include the new header and add a helper:

```c
#include "hero.h"

#include "enemy.h"

#include <stdio.h>
```

```c
/**
 * @brief Make four enemies, destroy one, and count the rest.
 * @return Nothing.
 */
static void main_enemies(void)
{
    Enemy enemies[ENEMY_MAX] = { enemy_make(-3.0f, -5.0f), enemy_make(3.0f, -5.0f), enemy_make(-3.0f, -12.5f), enemy_make(3.0f, -12.5f) };
    printf("Enemies alive: %d\n", enemies_alive(enemies, ENEMY_MAX));
    enemies[2].alive = 0;
    printf("Enemies alive: %d\n", enemies_alive(enemies, ENEMY_MAX));
    printf("An Enemy takes %zu bytes\n", sizeof(Enemy));
}
```

Call it from `main`, after `hero_sizes();`:

```c
    hero_sizes();
    main_enemies();
    return 0;
```

The `Makefile` and `build.sh` list the new files:

```makefile
SOURCES := main.c hero.c enemy.c
HEADERS := hero.h enemy.h
```

```bash
SOURCES="main.c hero.c enemy.c"
```

The new lines at the end of the output:

```
Enemies alive: 4
Enemies alive: 3
An Enemy takes 16 bytes
```

An `Enemy` is a `Vec3` (12 bytes) and an `int` (4 bytes): 16 bytes, with no padding needed. The line `enemies[2].alive = 0;` is index first, then dot, used to **write** a field. Compare your `Enemy` and `enemies_alive` with `Drone` and `drones_alive` in `engine/drone.h`. They have the same shape.

**7. Hard: a struct that holds an array of structs.** Add the struct to `hero.h`, below `Hero`:

```c
/** @brief A whole squad: the heroes and how many are in use. */
typedef struct Squad {
    Hero heroes[HERO_SQUAD];  // The heroes of the squad.
    int count;                // How many heroes are in use.
} Squad;
```

Add a helper to `main.c`:

```c
/**
 * @brief Keep a squad and its count together in one struct, and show it.
 * @param leader The hero to put first in the squad.
 * @return Nothing.
 */
static void main_team(Hero leader)
{
    Squad team = { .heroes = { leader, hero_make('B', 0.0f, 2.0f), hero_make('C', -4.0f, 6.0f) }, .count = HERO_SQUAD };
    team.heroes[1] = hero_hurt(team.heroes[1], 120);
    hero_squad_show(team.heroes, team.count);
    printf("A Squad takes %zu bytes\n", sizeof(Squad));
}
```

Call it from `main`, after `main_enemies();`:

```c
    main_enemies();
    main_team(leader);
    return 0;
```

`main` now has eight lines in its body. The new lines at the end of the output:

```
Hero Z at (2.0, 0.0, -1.0) health 75 score 0
Hero B at (0.0, 0.0, 2.0) health 0 score 0
Hero C at (-4.0, 0.0, 6.0) health 100 score 0
A Squad takes 76 bytes
```

The size by hand: three heroes of 24 bytes are 72, and the `int` count is 4 more: 76. That is already a multiple of 4, so no padding is added.

Three things to notice:

- `team.heroes[1].health` is a dot, an index and a dot. `team` is a `Squad`, `team.heroes` is its array, `team.heroes[1]` is one `Hero`, and `.health` is one `int`. The game reads `game.drones[2].alive` in exactly the same way.
- The array and its count now travel as one value. `Squad` is a small `Game`.
- Hero Z shows `score 0` here, although it showed `score 20` in the squad part. The 2 coins were given to `squad[0]`, which was a **copy** of the leader inside `main_squad`. The `leader` in `main` never changed. Passing by value protected it.
