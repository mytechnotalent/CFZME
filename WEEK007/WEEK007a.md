# Week 7a: Every Line and Every Step in LLDB

This is the second notebook of [Week 7](WEEK007.md), *Keeping Things Together: Structs*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**. This time you will see a whole struct on one screen, reach into it with the dot, watch a function work on a **copy** while the original stays the same, look at an **array of structs**, and read the very bytes a hero is made of.

---

## The source code

The comment blocks (the file headers and the Doxygen comments) are left out here to keep the listings short. The comments on the struct fields are kept. The line numbers on the left are the **real** line numbers in the full files, comments included, so they match what LLDB prints.

### `hero.h`

```c
11  #ifndef HERO_H
12  #define HERO_H
13
15  #define HERO_SQUAD 3
17  #define HERO_HEALTH_MAX 100
19  #define HERO_COIN_POINTS 10
20
22  typedef struct Vec3 {
23      float x;  // How far left or right, in meters.
24      float y;  // How far up or down, in meters.
25      float z;  // How far forward or back, in meters.
26  } Vec3;
27
29  typedef struct Hero {
30      Vec3 position;  // Where the hero stands, in world space.
31      int health;     // Health points, from HERO_HEALTH_MAX down to zero.
32      int score;      // Points earned so far.
33      char rank;      // One letter that names the hero, such as 'A'.
34  } Hero;
35
43  Hero hero_make(char rank, float x, float z);
44
52  Hero hero_move(Hero hero, float dx, float dz);
53
60  Hero hero_hurt(Hero hero, int damage);
61
68  Hero hero_reward(Hero hero, int coins);
69
75  int hero_alive(Hero hero);
76
82  void hero_show(Hero hero);
83
90  void hero_squad_show(const Hero squad[], int count);
91
98  int hero_squad_score(const Hero squad[], int count);
99
106  int hero_squad_alive(const Hero squad[], int count);
107
112  void hero_sizes(void);
113
114  #endif /* HERO_H */
```

### `hero.c`

```c
10  #include "hero.h"
11
12  #include <stdio.h>
13
14  Hero hero_make(char rank, float x, float z)
15  {
16      Hero hero = {
17          .position = { .x = x, .y = 0.0f, .z = z },
18          .health = HERO_HEALTH_MAX,
19          .score = 0,
20          .rank = rank,
21      };
22      return hero;
23  }
24
25  Hero hero_move(Hero hero, float dx, float dz)
26  {
27      hero.position.x = hero.position.x + dx;
28      hero.position.z = hero.position.z + dz;
29      return hero;
30  }
31
32  Hero hero_hurt(Hero hero, int damage)
33  {
34      hero.health = hero.health - damage;
35      if (hero.health < 0) {
36          hero.health = 0;
37      }
38      return hero;
39  }
40
41  Hero hero_reward(Hero hero, int coins)
42  {
43      hero.score = hero.score + coins * HERO_COIN_POINTS;
44      return hero;
45  }
46
47  int hero_alive(Hero hero)
48  {
49      return hero.health > 0;
50  }
51
52  void hero_show(Hero hero)
53  {
54      printf("Hero %c at (%.1f, %.1f, %.1f)", hero.rank, hero.position.x, hero.position.y, hero.position.z);
55      printf(" health %d score %d\n", hero.health, hero.score);
56  }
57
58  void hero_squad_show(const Hero squad[], int count)
59  {
60      for (int i = 0; i < count; i++) {
61          hero_show(squad[i]);
62      }
63  }
64
65  int hero_squad_score(const Hero squad[], int count)
66  {
67      int total = 0;
68      for (int i = 0; i < count; i++) {
69          total = total + squad[i].score;
70      }
71      return total;
72  }
73
74  int hero_squad_alive(const Hero squad[], int count)
75  {
76      int alive = 0;
77      for (int i = 0; i < count; i++) {
78          if (hero_alive(squad[i])) {
79              alive = alive + 1;
80          }
81      }
82      return alive;
83  }
84
85  void hero_sizes(void)
86  {
87      printf("A Vec3 takes %zu bytes\n", sizeof(Vec3));
88      printf("A Hero takes %zu bytes\n", sizeof(Hero));
89      printf("A squad of %d takes %zu bytes\n", HERO_SQUAD, sizeof(Hero) * HERO_SQUAD);
90  }
```

### `main.c`

```c
11  #include "hero.h"
12
13  #include <stdio.h>
14
19  static Hero main_solo(void)
20  {
21      Hero hero = hero_make('A', 3.0f, 5.0f);
22      hero_show(hero);
23      hero_hurt(hero, 25);
24      hero_show(hero);
25      hero = hero_hurt(hero, 25);
26      hero = hero_move(hero, 1.0f, -2.0f);
27      hero_show(hero);
28      return hero;
29  }
30
36  static void main_squad(Hero leader)
37  {
38      Hero squad[HERO_SQUAD] = { leader, hero_make('B', 0.0f, 2.0f), hero_make('C', -4.0f, 6.0f) };
39      squad[1] = hero_hurt(squad[1], 120);
40      squad[2] = hero_reward(squad[2], 5);
41      squad[0] = hero_reward(squad[0], 2);
42      hero_squad_show(squad, HERO_SQUAD);
43      printf("Squad score: %d\n", hero_squad_score(squad, HERO_SQUAD));
44      printf("Heroes alive: %d of %d\n", hero_squad_alive(squad, HERO_SQUAD), HERO_SQUAD);
45  }
46
52  int main(void)
53  {
54      Hero leader = main_solo();
55      printf("------------------------------\n");
56      main_squad(leader);
57      printf("------------------------------\n");
58      hero_sizes();
59      return 0;
60  }
```

---

## Every line in words

### `hero.h`

- **`#ifndef HERO_H`** If the name `HERO_H` has not been defined yet, keep reading. If it has, skip to `#endif`.
- **`#define HERO_H`** Define the name `HERO_H`, so that a second paste of this header is skipped.
- **`#define HERO_SQUAD 3`** From now on, swap the name `HERO_SQUAD` for the number `3`: the size of the squad.
- **`#define HERO_HEALTH_MAX 100`** Swap the name `HERO_HEALTH_MAX` for `100`: the health of a new hero.
- **`#define HERO_COIN_POINTS 10`** Swap the name `HERO_COIN_POINTS` for `10`: the worth of one coin.
- **`typedef struct Vec3 {`** Begins the definition of a struct with the tag `Vec3`.
- **`float x;`** The first field: a number with a fraction, for left and right.
- **`float y;`** The second field: for up and down.
- **`float z;`** The third field: for forward and back.
- **`} Vec3;`** Ends the list of fields, and makes `Vec3` a one-word name for the type.
- **`typedef struct Hero {`** Begins the definition of a struct with the tag `Hero`.
- **`Vec3 position;`** The first field is a whole `Vec3`: a struct inside a struct.
- **`int health;`** The second field: a whole number for health.
- **`int score;`** The third field: a whole number for score.
- **`char rank;`** The fourth field: one letter that names the hero.
- **`} Hero;`** Ends the list of fields, and makes `Hero` a one-word name for the type.
- **`Hero hero_make(char rank, float x, float z);`** Declares a function that takes a letter and two numbers and hands back a `Hero`.
- **`Hero hero_move(Hero hero, float dx, float dz);`** Declares a function that takes a `Hero` and two numbers and hands back a `Hero`.
- **`Hero hero_hurt(Hero hero, int damage);`** Declares a function that takes a `Hero` and a whole number and hands back a `Hero`.
- **`Hero hero_reward(Hero hero, int coins);`** Declares a function that takes a `Hero` and a whole number and hands back a `Hero`.
- **`int hero_alive(Hero hero);`** Declares a function that takes a `Hero` and hands back a whole number: one or zero.
- **`void hero_show(Hero hero);`** Declares a function that takes a `Hero` and hands back nothing.
- **`void hero_squad_show(const Hero squad[], int count);`** Declares a function that takes an array of `Hero`, which it will only read, and the number of heroes in it. It hands back nothing.
- **`int hero_squad_score(const Hero squad[], int count);`** Declares a function that takes an array of `Hero` and its count, and hands back a whole number.
- **`int hero_squad_alive(const Hero squad[], int count);`** Declares a function that takes an array of `Hero` and its count, and hands back a whole number.
- **`void hero_sizes(void);`** Declares a function that takes nothing and hands back nothing.
- **`#endif /* HERO_H */`** Ends the part that the include guard can skip.

### `hero.c`

- **`#include "hero.h"`** Pastes in this module's own header: the two structs, the three constants and the ten declarations.
- **`#include <stdio.h>`** Pastes in the system header that declares `printf`.
- **`Hero hero_make(char rank, float x, float z)`** Begins the definition of `hero_make`.
- **`{`** Begins its body.
- **`Hero hero = {`** Makes a local `Hero` called `hero` and opens the list that fills it.
- **`.position = { .x = x, .y = 0.0f, .z = z },`** Fills the nested `position`: its `x` from the parameter `x`, its `y` with zero, its `z` from the parameter `z`.
- **`.health = HERO_HEALTH_MAX,`** Sets the field `health` to 100.
- **`.score = 0,`** Sets the field `score` to zero.
- **`.rank = rank,`** Sets the field `rank` from the parameter `rank`.
- **`};`** Closes the list and ends the statement.
- **`return hero;`** Ends the function and hands the whole hero back.
- **`}`** Ends the body.
- **`Hero hero_move(Hero hero, float dx, float dz)`** Begins the definition of `hero_move`. Its parameter `hero` is a copy of the caller's hero.
- **`hero.position.x = hero.position.x + dx;`** Adds `dx` to the `x` of the copy's position.
- **`hero.position.z = hero.position.z + dz;`** Adds `dz` to the `z` of the copy's position.
- **`return hero;`** Hands the moved copy back.
- **`Hero hero_hurt(Hero hero, int damage)`** Begins the definition of `hero_hurt`. Its parameter `hero` is a copy.
- **`hero.health = hero.health - damage;`** Takes `damage` away from the copy's health.
- **`if (hero.health < 0) {`** Asks whether the copy's health went below zero.
- **`hero.health = 0;`** If it did, sets it to exactly zero.
- **`}`** Ends the `if`.
- **`return hero;`** Hands the hurt copy back.
- **`Hero hero_reward(Hero hero, int coins)`** Begins the definition of `hero_reward`. Its parameter `hero` is a copy.
- **`hero.score = hero.score + coins * HERO_COIN_POINTS;`** Multiplies the coins by 10 and adds the answer to the copy's score.
- **`return hero;`** Hands the rewarded copy back.
- **`int hero_alive(Hero hero)`** Begins the definition of `hero_alive`.
- **`return hero.health > 0;`** Hands back one if the health is above zero, and zero if it is not.
- **`void hero_show(Hero hero)`** Begins the definition of `hero_show`.
- **`printf("Hero %c at (%.1f, %.1f, %.1f)", hero.rank, hero.position.x, hero.position.y, hero.position.z);`** Prints the rank and the three numbers of the position, and stays on the same line.
- **`printf(" health %d score %d\n", hero.health, hero.score);`** Prints the health and the score, and ends the line.
- **`void hero_squad_show(const Hero squad[], int count)`** Begins the definition of `hero_squad_show`.
- **`for (int i = 0; i < count; i++) {`** Counts `i` from zero up to one less than `count`.
- **`hero_show(squad[i]);`** Passes a copy of hero number `i` to `hero_show`.
- **`}`** Ends the loop.
- **`int hero_squad_score(const Hero squad[], int count)`** Begins the definition of `hero_squad_score`.
- **`int total = 0;`** Makes the running sum and starts it at zero.
- **`for (int i = 0; i < count; i++) {`** Counts `i` over every hero.
- **`total = total + squad[i].score;`** Adds the score of hero number `i` to the sum.
- **`return total;`** Hands the sum back.
- **`int hero_squad_alive(const Hero squad[], int count)`** Begins the definition of `hero_squad_alive`.
- **`int alive = 0;`** Makes the counter and starts it at zero.
- **`for (int i = 0; i < count; i++) {`** Counts `i` over every hero.
- **`if (hero_alive(squad[i])) {`** Asks `hero_alive` about hero number `i`.
- **`alive = alive + 1;`** If the answer was one, adds one to the counter.
- **`return alive;`** Hands the count back.
- **`void hero_sizes(void)`** Begins the definition of `hero_sizes`.
- **`printf("A Vec3 takes %zu bytes\n", sizeof(Vec3));`** Prints the size of a `Vec3` in bytes.
- **`printf("A Hero takes %zu bytes\n", sizeof(Hero));`** Prints the size of a `Hero` in bytes.
- **`printf("A squad of %d takes %zu bytes\n", HERO_SQUAD, sizeof(Hero) * HERO_SQUAD);`** Prints the squad size, and the size of one hero times that number.

### `main.c`

- **`#include "hero.h"`** Pastes in the structs, the constants and the declarations.
- **`#include <stdio.h>`** Pastes in the declaration of `printf`, which `main.c` calls itself.
- **`static Hero main_solo(void)`** Begins a helper that only this file may call. It takes nothing and hands back a `Hero`.
- **`Hero hero = hero_make('A', 3.0f, 5.0f);`** Makes hero A at `x` 3 and `z` 5, and stores it in the local variable `hero`.
- **`hero_show(hero);`** Prints the hero.
- **`hero_hurt(hero, 25);`** Hurts a copy of the hero. The hurt copy that comes back is not stored, so it is lost.
- **`hero_show(hero);`** Prints the hero again. It has not changed.
- **`hero = hero_hurt(hero, 25);`** Hurts a copy of the hero and stores the hurt copy over the original.
- **`hero = hero_move(hero, 1.0f, -2.0f);`** Moves a copy of the hero and stores the moved copy over the original.
- **`hero_show(hero);`** Prints the changed hero.
- **`return hero;`** Hands the hero back to `main`.
- **`static void main_squad(Hero leader)`** Begins a second helper. It takes one `Hero` and hands back nothing.
- **`Hero squad[HERO_SQUAD] = { leader, hero_make('B', 0.0f, 2.0f), hero_make('C', -4.0f, 6.0f) };`** Makes an array of three heroes: a copy of the leader, and two new ones.
- **`squad[1] = hero_hurt(squad[1], 120);`** Hurts a copy of the second hero by 120 and stores the copy back.
- **`squad[2] = hero_reward(squad[2], 5);`** Gives a copy of the third hero 5 coins and stores the copy back.
- **`squad[0] = hero_reward(squad[0], 2);`** Gives a copy of the first hero 2 coins and stores the copy back.
- **`hero_squad_show(squad, HERO_SQUAD);`** Prints every hero of the squad.
- **`printf("Squad score: %d\n", hero_squad_score(squad, HERO_SQUAD));`** Works out the squad's total score and prints it.
- **`printf("Heroes alive: %d of %d\n", hero_squad_alive(squad, HERO_SQUAD), HERO_SQUAD);`** Counts the living heroes and prints the count and the squad size.
- **`int main(void)`** Begins `main`, the function the computer calls first.
- **`Hero leader = main_solo();`** Runs the one-hero part and keeps the hero it hands back.
- **`printf("------------------------------\n");`** Prints a line of dashes.
- **`main_squad(leader);`** Runs the squad part, passing a copy of the leader.
- **`printf("------------------------------\n");`** Prints another line of dashes.
- **`hero_sizes();`** Prints the three sizes.
- **`return 0;`** Ends `main` and hands zero back to macOS, which means the program ended well.

### `Makefile`

- **`PROGRAM := hero`** The name of the program to build.
- **`CC := cc`** The compiler to use.
- **`CFLAGS := -std=c17 -Wall -Wextra`** The options for the compiler: the C17 rules, and the warnings turned on.
- **`SOURCES := main.c hero.c`** Every `.c` file of the program.
- **`HEADERS := hero.h`** The header that holds the structs and the declarations.
- **`all: $(PROGRAM)`** Typing `make` builds `hero`.
- **`$(PROGRAM): $(SOURCES) $(HEADERS)`** `hero` must be rebuilt when any of the three files is newer than it.
- **`$(CC) $(CFLAGS) $(SOURCES) -o $@`** The command: compile both `.c` files and link them into `hero`.
- **`clean:`** and **`rm -f $(PROGRAM)`** Typing `make clean` deletes the built program.
- **`.PHONY: all clean`** Says that `all` and `clean` are jobs, not files.

### `build.sh`

- **`#!/bin/bash`** Run this script with `bash`.
- **`set -euo pipefail`** Stop at the first command that fails.
- **`HERE="$(cd "$(dirname "$0")" && pwd)"`** Work out the folder this script lives in.
- **`PROGRAM="hero"`** The name of the program to build.
- **`SOURCES="main.c hero.c"`** Every `.c` file of the program.
- **`cd "$HERE"`** Move into that folder.
- **`cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"`** Compile both `.c` files and link them into `hero`.
- **`echo "Built: $PROGRAM"`** Print a line to say the build worked.

---

## How to open the program in LLDB

LLDB needs extra notes inside the program that tie each piece of machine code back to a line of your source, and that describe your structs and their fields. The `-g` flag tells the compiler to add those notes. From the `WEEK007` folder, build both `.c` files with `-g`:

```
cc -g -std=c17 -Wall -Wextra main.c hero.c -o hero
```

Then open the program in LLDB:

```
lldb ./hero
```

LLDB answers with its prompt, `(lldb)`. Nothing is running yet.

Things to know before you start:

- LLDB prints the full path of your program. In the output below, that path is cut short to `...`.
- The process number after the word `Process`, and the long numbers that start with `0x`, will be different on your Mac.
- The five parts below were each recorded in a fresh LLDB session, so the breakpoint numbers start again at 1. If you do them all in one session, your numbers will be higher. Type `breakpoint list` to see yours.
- Your program's own output and LLDB's messages share one screen, so a line that the program prints may show up a line earlier or later than it does here.
- Building with `-g` also leaves a folder called `hero.dSYM` next to the program. When you have finished, remove both with `rm -rf hero hero.dSYM`.

---

## The commands you will use

| Command | Short form | What it does |
| ------- | ---------- | ------------ |
| `breakpoint set --name main_solo` | `b main_solo` | Stop when the function `main_solo` starts |
| `breakpoint set --file main.c --line 42` | `b main.c:42` | Stop at one line of one file |
| `run` | `r` | Start the program |
| `next` | `n` | Run one line, stepping over any call |
| `finish` | | Run to the end of this function |
| `frame variable` | `fr v` | Show the parameters and local variables of this function |
| `frame variable hero` | `fr v hero` | Show one variable, with every field if it is a struct |
| `p hero.health` | | Print one value: here, one field of a struct |
| `p squad[1]` | | Print one element of an array: here, a whole struct |
| `bt` | | Show the call stack |
| `frame select 1` | `f 1` | Look at a function further down the call stack |
| `expr squad[1].health = 50` | | Run a small piece of C: here, change one field |
| `memory read` | `x` | Show the raw bytes at a place in memory |
| `continue` | `c` | Run until the next breakpoint, or the end |
| `kill` | | Stop the program |
| `quit` | `q` | Leave LLDB |

The big idea of this notebook: LLDB understands your structs. Everything you can write in C with a dot or an index, you can type after `p`.

---

## Every step, part 1: a struct on one screen

**1. Set a breakpoint on `main_solo`.**

```
(lldb) breakpoint set --name main_solo
Breakpoint 1: where = hero`main_solo + 24 at main.c:21:17, address = 0x00000001000004dc
```

LLDB will stop at `main.c`, line 21: the first line of the body of `main_solo`.

**2. Run.**

```
(lldb) run
Process 31495 launched: '.../hero' (arm64)
Process 31495 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000004dc hero`main_solo at main.c:21:17
   18  	 */
   19  	static Hero main_solo(void)
   20  	{
-> 21  	    Hero hero = hero_make('A', 3.0f, 5.0f);
    	                ^
   22  	    hero_show(hero);
   23  	    hero_hurt(hero, 25);
   24  	    hero_show(hero);
Target 0: (hero) stopped.
```

The arrow is on line 21. It has **not run yet**. The variable `hero` exists, because the function has started, but nothing has been stored in it.

**3. Look at a struct that has not been filled.**

> **Stop and predict:** line 21 has not run. What will the fields of `hero` hold?

```
(lldb) frame variable
(Hero) hero = {
  position = (x = 1.40129846E-45, y = 1.40129846E-45, z = 1.40129846E-45)
  health = 93356416
  score = 2
  rank = '\xd8'
}
```

Junk. A health of `93356416`, a score of `2` that nobody earned, and a rank that is not even a letter. (`1.40129846E-45` is a tiny number just above zero.) These are whatever bytes were left in that part of memory by something else.

Look at the shape of the output, though. LLDB printed the type, `(Hero)`, then the name, then **every field by name**, with the nested `position` on a line of its own showing its three fields. LLDB knows your struct.

> **Watch out:** your junk will be different from this junk. That is what junk means. Never read a struct before you have filled it.

**4. Run line 21.**

```
(lldb) next
Process 31495 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004ec hero`main_solo at main.c:22:5
   19  	static Hero main_solo(void)
   20  	{
   21  	    Hero hero = hero_make('A', 3.0f, 5.0f);
-> 22  	    hero_show(hero);
    	    ^
   23  	    hero_hurt(hero, 25);
   24  	    hero_show(hero);
   25  	    hero = hero_hurt(hero, 25);
Target 0: (hero) stopped.
```

`next` ran the whole of `hero_make` and stored the struct it returned.

**5. Look at the struct again.**

```
(lldb) frame variable hero
(Hero) hero = {
  position = (x = 3, y = 0, z = 5)
  health = 100
  score = 0
  rank = 'A'
}
```

Every field now holds what `hero_make` put there. The position is `(3, 0, 5)`: `x` and `z` came from the arguments, and `y` is the `0.0f` in the initializer. Health is `HERO_HEALTH_MAX`. This is the character sheet from the main notebook, printed by the computer.

Giving `frame variable` a name shows just that one variable.

**6. Read one field with the dot.**

```
(lldb) p hero.health
(int) 100
```

```
(lldb) p hero.rank
(char) 'A'
```

The same dot as in your code. LLDB shows the **type of the field** in brackets: `health` is an `int`, and `rank` is a `char`.

**7. Read the nested struct, then one field inside it.**

```
(lldb) p hero.position
(Vec3)  (x = 3, y = 0, z = 5)
```

```
(lldb) p hero.position.z
(float) 5
```

One dot gives you the whole inner struct, and its type is `Vec3`. Two dots give you one `float`. This is the table from Part 4 of the main notebook, checked by LLDB.

**8. Ask for the sizes.**

```
(lldb) p sizeof(hero)
(unsigned long) 24
```

```
(lldb) p sizeof(Hero)
(unsigned long) 24
```

```
(lldb) p sizeof(hero.position)
(unsigned long) 12
```

`sizeof` works on a variable and on a type, and gives the same answer for both. The hero takes 24 bytes, and 12 of them are its position. The type in brackets, `unsigned long`, is the "bigger kind of whole number made for sizes" from the main notebook. That is why `printf` needs `%zu` for it.

**9. Do math with a field.**

```
(lldb) p hero.health - 30
(int) 70
```

This changed nothing. It only worked the answer out.

> **Try it:** type `p hero.position.x + hero.position.z`. Work the answer out first.

**10. Stop the program.**

```
(lldb) kill
Process 31495 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 2: watch the copy

This is the most important part of the notebook. You will stand inside `hero_hurt`, change the copy, and then look back at the original.

**11. Set a breakpoint on `hero_hurt`.** If you are still in the same session, remove the old one first with `breakpoint delete 1`.

```
(lldb) breakpoint set --name hero_hurt
Breakpoint 1: where = hero`hero_hurt + 24 at hero.c:34:24, address = 0x000000010000082c
```

**12. Run.**

```
(lldb) run
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Process 31500 launched: '.../hero' (arm64)
Process 31500 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x000000010000082c hero`hero_hurt(hero=Hero @ 0x000000016fdfe540, damage=25) at hero.c:34:24
   31  	
   32  	Hero hero_hurt(Hero hero, int damage)
   33  	{
-> 34  	    hero.health = hero.health - damage;
    	                       ^
   35  	    if (hero.health < 0) {
   36  	        hero.health = 0;
   37  	    }
Target 0: (hero) stopped.
```

The first `hero_show` line has been printed. The program is now inside `hero_hurt`, called from line 23 of `main.c`: the call whose result is thrown away.

Read the `frame #0` line: `hero_hurt(hero=Hero @ 0x000000016fdfe540, damage=25)`. A struct is too big to print on that line, so LLDB shows `Hero @` and then a long number. That number is the place in memory where **this function's copy** of the hero lives.

**13. Look at the parameters.**

```
(lldb) frame variable
(Hero) hero = {
  position = (x = 3, y = 0, z = 5)
  health = 100
  score = 0
  rank = 'A'
}
(int) damage = 25
```

The parameter `hero` holds the same values as the hero in `main_solo`. Every field was copied in by the call.

**14. Run the line that takes the health away.**

```
(lldb) next
Process 31500 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000083c hero`hero_hurt(hero=Hero @ 0x000000016fdfe540, damage=25) at hero.c:35:14
   32  	Hero hero_hurt(Hero hero, int damage)
   33  	{
   34  	    hero.health = hero.health - damage;
-> 35  	    if (hero.health < 0) {
    	             ^
   36  	        hero.health = 0;
   37  	    }
   38  	    return hero;
Target 0: (hero) stopped.
```

```
(lldb) p hero.health
(int) 75
```

The `hero` in this function now has 75 health.

**15. See who is waiting.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
   * frame #0: 0x000000010000083c hero`hero_hurt(hero=Hero @ 0x000000016fdfe540, damage=25) at hero.c:35:14
     frame #1: 0x000000010000052c hero`main_solo at main.c:23:5
     frame #2: 0x0000000100000480 hero`main at main.c:54:19
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

`main` called `main_solo` at line 54. `main_solo` called `hero_hurt` at line 23, and is waiting for it.

**16. Look at the original.**

> **Stop and predict:** the `hero` in `hero_hurt` has 75 health. What is the health of the `hero` in `main_solo` right now?

```
(lldb) frame select 1
frame #1: 0x000000010000052c hero`main_solo at main.c:23:5
   20  	{
   21  	    Hero hero = hero_make('A', 3.0f, 5.0f);
   22  	    hero_show(hero);
-> 23  	    hero_hurt(hero, 25);
    	    ^
   24  	    hero_show(hero);
   25  	    hero = hero_hurt(hero, 25);
   26  	    hero = hero_move(hero, 1.0f, -2.0f);
```

```
(lldb) p hero.health
(int) 100
```

**100.** The same command, `p hero.health`, gave `75` in frame 0 and `100` in frame 1. There are two heroes in memory at this moment, both called `hero`. The function changed its own. The original has not been touched.

This is "a function gets a copy", on your screen.

```
   frame #1  main_solo                   frame #0  hero_hurt
   +--------------------+                +--------------------+
   | hero.health   100  |                | hero.health   75   |
   +--------------------+                +--------------------+
   the original                          the copy
```

**17. Go back to the top frame and finish the function.**

```
(lldb) frame select 0
frame #0: 0x000000010000083c hero`hero_hurt(hero=Hero @ 0x000000016fdfe540, damage=25) at hero.c:35:14
   32  	Hero hero_hurt(Hero hero, int damage)
   33  	{
   34  	    hero.health = hero.health - damage;
-> 35  	    if (hero.health < 0) {
    	             ^
   36  	        hero.health = 0;
   37  	    }
   38  	    return hero;
```

```
(lldb) finish
Process 31500 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x000000010000052c hero`main_solo at main.c:23:5
   20  	{
   21  	    Hero hero = hero_make('A', 3.0f, 5.0f);
   22  	    hero_show(hero);
-> 23  	    hero_hurt(hero, 25);
    	    ^
   24  	    hero_show(hero);
   25  	    hero = hero_hurt(hero, 25);
   26  	    hero = hero_move(hero, 1.0f, -2.0f);
Target 0: (hero) stopped.
```

`hero_hurt` has returned. In Week 3a, `finish` printed a `Return value` line for an `int`. Here it prints none: this LLDB does not show the returned value for a struct of this size. The hurt copy did come back. Line 23 simply does nothing with it.

**18. Step past line 23 and check the original once more.**

```
(lldb) next
Process 31500 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000530 hero`main_solo at main.c:24:5
   21  	    Hero hero = hero_make('A', 3.0f, 5.0f);
   22  	    hero_show(hero);
   23  	    hero_hurt(hero, 25);
-> 24  	    hero_show(hero);
    	    ^
   25  	    hero = hero_hurt(hero, 25);
   26  	    hero = hero_move(hero, 1.0f, -2.0f);
   27  	    hero_show(hero);
Target 0: (hero) stopped.
```

```
(lldb) p hero.health
(int) 100
```

Line 23 is over, and the hero still has 100 health. The call changed nothing that lasts.

**19. Continue to the second call.**

```
(lldb) continue
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Process 31500 resuming
Process 31500 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x000000010000082c hero`hero_hurt(hero=Hero @ 0x000000016fdfe4f0, damage=25) at hero.c:34:24
   31  	
   32  	Hero hero_hurt(Hero hero, int damage)
   33  	{
-> 34  	    hero.health = hero.health - damage;
    	                       ^
   35  	    if (hero.health < 0) {
   36  	        hero.health = 0;
   37  	    }
Target 0: (hero) stopped.
```

Line 24 printed the hero, unchanged. Then line 25 called `hero_hurt` again, and the breakpoint stopped the program a second time. This is the call that **stores** its result.

Compare the number after `Hero @` with the one in step 12. It was `0x000000016fdfe540`. Now it is `0x000000016fdfe4f0`. This call got a fresh copy, in a different place.

**20. Finish, and store the result.**

```
(lldb) finish
Process 31500 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x000000010000056c hero`main_solo at main.c:25:12
   22  	    hero_show(hero);
   23  	    hero_hurt(hero, 25);
   24  	    hero_show(hero);
-> 25  	    hero = hero_hurt(hero, 25);
    	           ^
   26  	    hero = hero_move(hero, 1.0f, -2.0f);
   27  	    hero_show(hero);
   28  	    return hero;
Target 0: (hero) stopped.
```

The function has returned, but the arrow is still on line 25. The `hero =` part has not happened yet.

```
(lldb) next
Process 31500 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000580 hero`main_solo at main.c:26:12
   23  	    hero_hurt(hero, 25);
   24  	    hero_show(hero);
   25  	    hero = hero_hurt(hero, 25);
-> 26  	    hero = hero_move(hero, 1.0f, -2.0f);
    	           ^
   27  	    hero_show(hero);
   28  	    return hero;
   29  	}
Target 0: (hero) stopped.
```

```
(lldb) p hero.health
(int) 75
```

Now the original has 75 health. The only difference between line 23 and line 25 is the `hero =` at the front. That is what made the change stick.

**21. Look at the whole hero, and stop.**

```
(lldb) p hero
(Hero) {
  position = (x = 3, y = 0, z = 5)
  health = 75
  score = 0
  rank = 'A'
}
```

Only `health` changed. The position is still `(3, 0, 5)`, because line 26, the move, has not run yet.

```
(lldb) kill
Process 31500 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 3: an array of structs

**22. Set a breakpoint on line 42 of `main.c`.** Remove the old breakpoint first, as before.

```
(lldb) breakpoint set --file main.c --line 42
Breakpoint 1: where = hero`main_squad + 272 at main.c:42:5, address = 0x00000001000006f0
```

Line 42 is `hero_squad_show(squad, HERO_SQUAD);`. By then the squad has been built and changed, but nothing about it has been printed.

**23. Run.**

```
(lldb) run
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Hero A at (4.0, 0.0, 3.0) health 75 score 0
------------------------------
Process 31595 launched: '.../hero' (arm64)
Process 31595 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000006f0 hero`main_squad(leader=Hero @ 0x000000016fdfe5c0) at main.c:42:5
   39  	    squad[1] = hero_hurt(squad[1], 120);
   40  	    squad[2] = hero_reward(squad[2], 5);
   41  	    squad[0] = hero_reward(squad[0], 2);
-> 42  	    hero_squad_show(squad, HERO_SQUAD);
    	    ^
   43  	    printf("Squad score: %d\n", hero_squad_score(squad, HERO_SQUAD));
   44  	    printf("Heroes alive: %d of %d\n", hero_squad_alive(squad, HERO_SQUAD), HERO_SQUAD);
   45  	}
Target 0: (hero) stopped.
```

The whole of `main_solo` has run, and the first line of dashes is out.

**24. Look at the whole array.**

```
(lldb) frame variable squad
(Hero[3]) squad = {
  [0] = {
    position = (x = 4, y = 0, z = 3)
    health = 75
    score = 20
    rank = 'A'
  }
  [1] = {
    position = (x = 0, y = 0, z = 2)
    health = 0
    score = 0
    rank = 'B'
  }
  [2] = {
    position = (x = -4, y = 0, z = 6)
    health = 100
    score = 50
    rank = 'C'
  }
}
```

The type is `Hero[3]`: an array of three `Hero`. LLDB shows each element with its index in square brackets, and inside each element, every field. Three complete heroes, in order. This is the drawing of the squad from Part 6 of the main notebook.

Check it against what lines 39 to 41 did: hero B was hit for 120 and is at `0`, hero C has 50 points from 5 coins, and hero A has 20 points from 2 coins.

**25. Print one element.**

```
(lldb) p squad[1]
(Hero) {
  position = (x = 0, y = 0, z = 2)
  health = 0
  score = 0
  rank = 'B'
}
```

`squad[1]` is a whole `Hero`. The type in brackets says so.

**26. Index first, then dot.**

```
(lldb) p squad[1].health
(int) 0
```

```
(lldb) p squad[2].position
(Vec3)  (x = -4, y = 0, z = 6)
```

```
(lldb) p squad[2].position.x
(float) -4
```

Each step to the right narrows it down: the array, one hero, that hero's position, one number.

**27. Add up the scores yourself.**

```
(lldb) p squad[0].score + squad[1].score + squad[2].score
(int) 70
```

That is the number `hero_squad_score` is about to work out with its loop.

**28. Ask for the sizes.**

```
(lldb) p sizeof(squad)
(unsigned long) 72
```

```
(lldb) p sizeof(squad[0])
(unsigned long) 24
```

```
(lldb) p sizeof(squad) / sizeof(squad[0])
(unsigned long) 3
```

The whole array is 72 bytes. One element is 24. Divide one by the other and you get the number of elements. That last line is a trick you will see in the finished game: the size of an array, divided by the size of one element, is how many elements it has.

**29. Call your own function on one element.**

```
(lldb) p hero_alive(squad[1])
(int) 0
```

LLDB passed a copy of `squad[1]` to your `hero_alive` function and printed what it returned. Hero B has no health, so the answer is `0`.

**30. Change one field of one hero.**

```
(lldb) expr squad[1].health = 50
(int) $0 = 50
```

`expr` runs a small piece of C. This one reaches into the array, picks hero B, and sets its health to 50. You have brought a hero back without touching the source code.

```
(lldb) p squad[1]
(Hero) {
  position = (x = 0, y = 0, z = 2)
  health = 50
  score = 0
  rank = 'B'
}
```

```
(lldb) p hero_alive(squad[1])
(int) 1
```

One field changed. The same question now gets a different answer.

> **Stop and predict:** the program is about to print the squad and count the living heroes. What will the line for hero B say? What will the "Heroes alive" line say?

**31. Let the program finish.**

```
(lldb) continue
Hero A at (4.0, 0.0, 3.0) health 75 score 20
Hero B at (0.0, 0.0, 2.0) health 50 score 0
Hero C at (-4.0, 0.0, 6.0) health 100 score 50
Squad score: 70
Heroes alive: 3 of 3
------------------------------
A Vec3 takes 12 bytes
A Hero takes 24 bytes
A squad of 3 takes 72 bytes
Process 31595 resuming
Process 31595 exited with status = 0 (0x00000000)
```

Hero B shows `health 50`, and the count is `3 of 3`, where the normal run says `2 of 3`. `hero_squad_alive` did nothing new. It read the field you changed.

---

## Every step, part 4: a loop over the squad

**32. Set a breakpoint inside the loop of `hero_squad_score`.** Remove the old breakpoint first, as before. Line 69 of `hero.c` is the line that adds one hero's score.

```
(lldb) breakpoint set --file hero.c --line 69
Breakpoint 1: where = hero`hero_squad_score + 44 at hero.c:69:17, address = 0x0000000100000a0c
```

**33. Run.**

```
(lldb) run
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Hero A at (4.0, 0.0, 3.0) health 75 score 0
------------------------------
Hero A at (4.0, 0.0, 3.0) health 75 score 20
Hero B at (0.0, 0.0, 2.0) health 0 score 0
Hero C at (-4.0, 0.0, 6.0) health 100 score 50
Process 31628 launched: '.../hero' (arm64)
Process 31628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000a0c hero`hero_squad_score(squad=0x000000016fdfe550, count=3) at hero.c:69:17
   66  	{
   67  	    int total = 0;
   68  	    for (int i = 0; i < count; i++) {
-> 69  	        total = total + squad[i].score;
    	                ^
   70  	    }
   71  	    return total;
   72  	}
Target 0: (hero) stopped.
```

The squad has been printed already. The program is now in the first pass of the loop.

**34. Look at the variables.**

```
(lldb) frame variable
(const Hero *) squad = 0x000000016fdfe550
(int) count = 3
(int) total = 0
(int) i = 0
```

`count` is 3, `total` is 0 and `i` is 0. All as expected.

But look at `squad`. In `main_squad`, LLDB printed it as `(Hero[3])` with three heroes inside. Here it is `(const Hero *)` and one long number. That is the "Watch out" from Part 6 of the main notebook. The array was **not copied** into this function. What arrived is the place in memory where the caller's array lives. The `*` in the type is how C writes that, and it is the whole subject of Week 8.

**35. Read the hero this pass is looking at.**

```
(lldb) p squad[i]
(const Hero) {
  position = (x = 4, y = 0, z = 3)
  health = 75
  score = 20
  rank = 'A'
}
```

```
(lldb) p squad[i].score
(const int) 20
```

The index still works, and it reaches the caller's real heroes. With `i` at 0, `squad[i]` is hero A. The word `const` in the types is the promise from the signature: this function may read, but not change.

**36. Go around the loop.**

```
(lldb) continue
Process 31628 resuming
Process 31628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000a0c hero`hero_squad_score(squad=0x000000016fdfe550, count=3) at hero.c:69:17
   66  	{
   67  	    int total = 0;
   68  	    for (int i = 0; i < count; i++) {
-> 69  	        total = total + squad[i].score;
    	                ^
   70  	    }
   71  	    return total;
   72  	}
Target 0: (hero) stopped.
```

```
(lldb) frame variable i total
(int) i = 1
(int) total = 20
```

Second pass. `i` is 1, and `total` holds hero A's 20.

```
(lldb) continue
Process 31628 resuming
Process 31628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000a0c hero`hero_squad_score(squad=0x000000016fdfe550, count=3) at hero.c:69:17
   66  	{
   67  	    int total = 0;
   68  	    for (int i = 0; i < count; i++) {
-> 69  	        total = total + squad[i].score;
    	                ^
   70  	    }
   71  	    return total;
   72  	}
Target 0: (hero) stopped.
```

```
(lldb) frame variable i total
(int) i = 2
(int) total = 20
```

Third pass. `total` is still 20, because hero B's score was 0.

```
(lldb) p squad[i]
(const Hero) {
  position = (x = -4, y = 0, z = 6)
  health = 100
  score = 50
  rank = 'C'
}
```

The same expression as in step 35, `squad[i]`, now names hero C, because `i` has moved on. One line of code, a different hero on every pass. That is what "loop over an array of structs" means.

**37. Remove the breakpoint and catch the answer.**

```
(lldb) breakpoint delete 1
1 breakpoints deleted; 0 breakpoint locations disabled.
(lldb) finish
Process 31628 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $0 = 70

       frame #0: 0x0000000100000700 hero`main_squad(leader=Hero @ 0x000000016fdfe5d0) at main.c:43:5
   40  	    squad[2] = hero_reward(squad[2], 5);
   41  	    squad[0] = hero_reward(squad[0], 2);
   42  	    hero_squad_show(squad, HERO_SQUAD);
-> 43  	    printf("Squad score: %d\n", hero_squad_score(squad, HERO_SQUAD));
    	    ^
   44  	    printf("Heroes alive: %d of %d\n", hero_squad_alive(squad, HERO_SQUAD), HERO_SQUAD);
   45  	}
   46  	
Target 0: (hero) stopped.
```

`Return value: (int) $0 = 70`. This function returns an `int`, so LLDB shows it: 20 + 0 + 50.

```
(lldb) kill
Process 31628 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 5: the bytes of a hero

In Part 7 of the main notebook you drew a hero as 24 bytes in a row. Now look at the real ones.

**38. Stop at the end of `main_solo`.** Remove any old breakpoint, then:

```
(lldb) breakpoint set --file main.c --line 28
Breakpoint 1: where = hero`main_solo + 268 at main.c:28:5, address = 0x00000001000005d0
(lldb) run
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Hero A at (4.0, 0.0, 3.0) health 75 score 0
Process 31663 launched: '.../hero' (arm64)
Process 31663 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000005d0 hero`main_solo at main.c:28:5
   25  	    hero = hero_hurt(hero, 25);
   26  	    hero = hero_move(hero, 1.0f, -2.0f);
   27  	    hero_show(hero);
-> 28  	    return hero;
    	    ^
   29  	}
   30  	
   31  	/**
Target 0: (hero) stopped.
```

```
(lldb) p hero
(Hero) {
  position = (x = 4, y = 0, z = 3)
  health = 75
  score = 0
  rank = 'A'
}
```

The hero has been hurt and moved: `(4, 0, 3)`, health 75.

**39. Read the hero's memory as six 4-byte numbers.**

```
(lldb) memory read --size 4 --format x --count 6 &hero
0x16fdfe5f4: 0x40800000 0x00000000 0x40400000 0x0000004b
0x16fdfe604: 0x00000000 0x00000041
```

`memory read` shows raw memory. `--size 4 --count 6` asks for six numbers of 4 bytes each, which is all 24 bytes of the hero. `--format x` prints them in **hexadecimal**, a way of writing numbers that uses sixteen digits: `0` to `9` and then `a` to `f`. The `0x` at the front marks a number written that way. `&hero` means "the place where `hero` lives". The `&` is next week's topic. For now, read it as "start at `hero`".

The long number at the start of each line is where in memory that line begins. The six numbers after it are the hero.

| Bytes | Number shown | Field | What it means |
| ----- | ------------ | ----- | ------------- |
| 0 to 3 | `0x40800000` | `position.x` | The `float` 4.0, as the computer stores it |
| 4 to 7 | `0x00000000` | `position.y` | The `float` 0.0 |
| 8 to 11 | `0x40400000` | `position.z` | The `float` 3.0, as the computer stores it |
| 12 to 15 | `0x0000004b` | `health` | `4b` in hexadecimal is 75 |
| 16 to 19 | `0x00000000` | `score` | 0 |
| 20 to 23 | `0x00000041` | `rank` and the padding | `41` is the letter `A`. The other three bytes are the padding. |

Six numbers, in exactly the order of the fields in `hero.h`. A struct is its fields, side by side, and nothing else. There is no label in memory that says "this is the health". The compiler simply knows that `health` is the 4 bytes that start 12 bytes in.

**40. Check the three floats.**

A `float` is stored in a special pattern, so `0x40800000` does not look like 4. Ask LLDB to read the first three numbers as floats instead:

```
(lldb) memory read --size 4 --format f --count 3 &hero
0x16fdfe5f4: 4
0x16fdfe5f8: 0
0x16fdfe5fc: 3
```

4, 0 and 3: the position. Notice the three places in memory: they end in `f4`, `f8` and `fc`. Each one is 4 further on than the last. The fields really are 4 bytes apart.

**41. Find the padding.**

Read the same 24 bytes one byte at a time:

```
(lldb) memory read --size 1 --format x --count 24 &hero
0x16fdfe5f4: 0x00 0x00 0x80 0x40 0x00 0x00 0x00 0x00
0x16fdfe5fc: 0x00 0x00 0x40 0x40 0x4b 0x00 0x00 0x00
0x16fdfe604: 0x00 0x00 0x00 0x00 0x41 0x00 0x00 0x00
```

Three rows of eight bytes. Look at the last row. Its first four bytes are the `score`, all zero. Then comes `0x41`.

```
(lldb) p (char)0x41
(char) 'A'
```

`0x41` is the letter `A`: the `rank`, in byte 20. The three bytes after it, bytes 21, 22 and 23, belong to no field. They are the **padding**. You have now seen it.

```
   byte:   0         4         8        12        16        20   21  22  23
           +---------+---------+---------+---------+---------+----+---+---+---+
   hero    | 4.0     | 0.0     | 3.0     | 75      | 0       |'A' |   padding  |
           +---------+---------+---------+---------+---------+----+---+---+---+
```

> **Look deeper:** the bytes of `health` read `0x4b 0x00 0x00 0x00`, with the `4b` first, but as one number it was shown as `0x0000004b`. Your Mac stores the smallest part of a number in the first byte. It does not matter for writing C. It only shows up when you look at single bytes.

> **Watch out:** the padding bytes happen to be zero here. Nothing promises that. They are not a field, so nothing ever sets them. This is one reason `==` does not work on structs: two heroes with the same fields could still differ in bytes that mean nothing.

**42. Stop the program and leave.**

```
(lldb) kill
Process 31663 exited with status = 9 (0x00000009) killed
(lldb) quit
```

---

## What you saw

| You typed | You saw |
| --------- | ------- |
| `frame variable` before line 21 ran | A struct full of junk |
| `frame variable hero` | A whole struct, every field by name |
| `p hero.health` | One field, with its type |
| `p hero.position.z` | A field of a struct inside a struct |
| `p hero.health` in frame 0 and in frame 1 | 75 in the copy, 100 in the original |
| `frame variable squad` | An array of structs: three whole heroes |
| `p squad[1]` and `p squad[1].health` | One element, then one field of it |
| `expr squad[1].health = 50` | One field changed, and the program's answer changed with it |
| `frame variable` inside `hero_squad_score` | An array that was not copied |
| `memory read ... &hero` | The fields side by side in memory, and three bytes of padding |

Nothing about a struct is hidden any more. It is a run of bytes with a name for each part. A function gets its own copy of that run of bytes, and an array is many such runs, one after another. Every door, drone and item in the game is kept the same way.

Clean up before you go:

```
rm -rf hero hero.dSYM
```

---

Next: [Week 8](../WEEK008/WEEK008.md).
