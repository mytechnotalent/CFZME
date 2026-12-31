# Week 8a: Every Line and Every Step in LLDB

This is the second notebook of [Week 8](WEEK008.md), *Reaching the Real Thing: Pointers*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**. This time you will print an address, see a pointer hold that same address, follow it, watch a value change through it, stand inside a function that got a copy and inside one that got a pointer, see an array arrive as a pointer, watch two out parameters being filled, and catch a `NULL` crash at the exact line.

---

## The source code

The comment blocks (the file headers and the Doxygen comments) are left out here to keep the listings short. The line numbers on the left are the **real** line numbers in the full files, comments included, so they match what LLDB prints.

### `heal.h`

```c
10  #ifndef HEAL_H
11  #define HEAL_H
12
14  #define HEAL_MAX 100
16  #define HEAL_POTION 30
18  #define HEAL_SQUAD 3
19
21  typedef struct Hero {
22      int health;   // Health points, from zero to HEAL_MAX.
23      int potions;  // Healing potions left in the bag.
24  } Hero;
25
31  void heal_title(const char *text);
38  void heal_show(const Hero *hero);
46  void heal_copy(Hero hero, int points);
54  void heal_real(Hero *hero, int points);
61  int heal_potion(Hero *hero);
70  void heal_squad(Hero squad[], int count, int points);
78  void heal_list(const Hero *squad, int count);
88  void heal_stats(const Hero *squad, int count, int *lowest, int *total);
89
90  #endif /* HEAL_H */
```

### `heal.c`

```c
10  #include "heal.h"
11
12  #include <stdio.h>
13
19  static void heal_clamp(int *health)
20  {
21      if (*health > HEAL_MAX) {
22          *health = HEAL_MAX;
23      }
24  }
25
33  static void heal_weigh(const Hero *hero, int *lowest, int *total)
34  {
35      *total = *total + hero->health;
36      if (hero->health < *lowest) {
37          *lowest = hero->health;
38      }
39  }
40
41  void heal_title(const char *text)
42  {
43      printf("--- %s ---\n", text);
44  }
45
46  void heal_show(const Hero *hero)
47  {
48      printf("Hero: %d health, %d potions\n", hero->health, hero->potions);
49  }
50
51  void heal_copy(Hero hero, int points)
52  {
53      hero.health = hero.health + points;
54      printf("  inside heal_copy: %d health\n", hero.health);
55  }
56
57  void heal_real(Hero *hero, int points)
58  {
59      hero->health = hero->health + points;
60      heal_clamp(&hero->health);
61  }
62
63  int heal_potion(Hero *hero)
64  {
65      if (hero == NULL) return 0;
66      if (hero->potions == 0) return 0;
67      hero->potions = hero->potions - 1;
68      heal_real(hero, HEAL_POTION);
69      return 1;
70  }
71
72  void heal_squad(Hero squad[], int count, int points)
73  {
74      for (int i = 0; i < count; i++) {
75          heal_real(&squad[i], points);
76      }
77  }
78
79  void heal_list(const Hero *squad, int count)
80  {
81      for (int i = 0; i < count; i++) {
82          heal_show(squad + i);
83      }
84  }
85
86  void heal_stats(const Hero *squad, int count, int *lowest, int *total)
87  {
88      *lowest = HEAL_MAX;
89      *total = 0;
90      for (int i = 0; i < count; i++) {
91          heal_weigh(squad + i, lowest, total);
92      }
93  }
```

### `main.c`

```c
10  #include "heal.h"
11
12  #include <stdio.h>
13
18  static void main_address(void)
19  {
20      int health = 50;
21      int *ptr = &health;
22      heal_title("1. Every variable has an address");
23      printf("health holds %d\n", health);
24      printf("health lives at %p\n", (void *)&health);
25      printf("ptr holds %p and points at %d\n", (void *)ptr, *ptr);
26      *ptr = 75;
27      printf("health holds %d\n", health);
28  }
29
34  static void main_copy(void)
35  {
36      Hero hero = { 40, 2 };
37      heal_title("2. A copy cannot heal");
38      heal_show(&hero);
39      heal_copy(hero, 25);
40      heal_show(&hero);
41      heal_title("3. A pointer can");
42      heal_real(&hero, 25);
43      heal_show(&hero);
44  }
45
50  static void main_potion(void)
51  {
52      Hero hero = { 90, 1 };
53      heal_title("4. Potions and NULL");
54      printf("potion used: %d\n", heal_potion(&hero));
55      printf("potion used: %d\n", heal_potion(&hero));
56      printf("potion used: %d\n", heal_potion(NULL));
57      heal_show(&hero);
58  }
59
64  static void main_squad(void)
65  {
66      Hero squad[HEAL_SQUAD] = { { 40, 2 }, { 15, 0 }, { 90, 1 } };
67      int lowest;
68      int total;
69      heal_title("5. A squad, and two answers");
70      heal_squad(squad, HEAL_SQUAD, 20);
71      heal_list(squad, HEAL_SQUAD);
72      heal_stats(squad, HEAL_SQUAD, &lowest, &total);
73      printf("lowest %d, total %d\n", lowest, total);
74  }
75
80  int main(void)
81  {
82      main_address();
83      main_copy();
84      main_potion();
85      main_squad();
86      return 0;
87  }
```

---

## Every line in words

### `heal.h`

- **`#ifndef HEAL_H`** If the name `HEAL_H` has not been defined yet, keep reading. If it has, skip to `#endif`.
- **`#define HEAL_H`** Define the name `HEAL_H`, so that a second paste of this header is skipped.
- **`#define HEAL_MAX 100`** From now on, swap the name `HEAL_MAX` for `100`: the most health a hero can have.
- **`#define HEAL_POTION 30`** Swap the name `HEAL_POTION` for `30`: the health one potion gives.
- **`#define HEAL_SQUAD 3`** Swap the name `HEAL_SQUAD` for `3`: how many heroes are in the squad.
- **`typedef struct Hero {`** Begins a struct type and, with `typedef`, gets ready to give it a short name.
- **`int health;`** The first field: a whole number of health points.
- **`int potions;`** The second field: a whole number of potions.
- **`} Hero;`** Ends the struct and names the type `Hero`.
- **`void heal_title(const char *text);`** Declares a function that takes a pointer to text it will only read, and hands back nothing.
- **`void heal_show(const Hero *hero);`** Declares a function that takes a pointer to a hero it will only read.
- **`void heal_copy(Hero hero, int points);`** Declares a function that takes a whole hero **by value** (a copy) and a whole number.
- **`void heal_real(Hero *hero, int points);`** Declares a function that takes a pointer to a hero it may change, and a whole number.
- **`int heal_potion(Hero *hero);`** Declares a function that takes a pointer to a hero (or `NULL`) and hands back one or zero.
- **`void heal_squad(Hero squad[], int count, int points);`** Declares a function that takes a pointer to the first hero of an array, how many heroes there are, and a whole number.
- **`void heal_list(const Hero *squad, int count);`** Declares a function that takes a pointer to the first of some heroes it will only read, and how many there are.
- **`void heal_stats(const Hero *squad, int count, int *lowest, int *total);`** Declares a function that reads some heroes and writes two answers through two `int` pointers.
- **`#endif /* HEAL_H */`** Ends the part that the include guard can skip.

### `heal.c`

- **`#include "heal.h"`** Pastes in this module's own header: the constants, the `Hero` type and the eight declarations.
- **`#include <stdio.h>`** Pastes in the system header that declares `printf` and defines `NULL`.
- **`static void heal_clamp(int *health)`** Begins a private helper. Its one parameter is a pointer to an `int`.
- **`if (*health > HEAL_MAX) {`** Follow the pointer and read the number there. Is it more than 100?
- **`*health = HEAL_MAX;`** If so, follow the pointer again and write 100 there.
- **`}`** and **`}`** End the `if`, then end the function.
- **`static void heal_weigh(const Hero *hero, int *lowest, int *total)`** Begins a private helper that reads one hero and may write through two `int` pointers.
- **`*total = *total + hero->health;`** Read the total through its pointer, read the hero's health through its pointer, add them, and write the sum back through the total's pointer.
- **`if (hero->health < *lowest) {`** Is this hero's health less than the lowest seen so far?
- **`*lowest = hero->health;`** If so, write this hero's health through the pointer as the new lowest.
- **`void heal_title(const char *text)`** Begins the definition of `heal_title`.
- **`printf("--- %s ---\n", text);`** Prints the text with three dashes on each side.
- **`void heal_show(const Hero *hero)`** Begins the definition of `heal_show`. `hero` is a pointer that may only be read through.
- **`printf("Hero: %d health, %d potions\n", hero->health, hero->potions);`** Follows the pointer twice, once for each field, and prints both numbers.
- **`void heal_copy(Hero hero, int points)`** Begins the definition of `heal_copy`. `hero` is a whole struct: the function's own copy.
- **`hero.health = hero.health + points;`** Adds the points to the health of the **copy**. A dot is used, because `hero` is a struct here.
- **`printf("  inside heal_copy: %d health\n", hero.health);`** Prints the copy's new health, to prove the sum was done.
- **`}`** Ends the function. The copy is thrown away.
- **`void heal_real(Hero *hero, int points)`** Begins the definition of `heal_real`. `hero` is a pointer to the caller's hero.
- **`hero->health = hero->health + points;`** Follows the pointer, reads the real health, adds the points, and writes the answer back to the real hero. An arrow is used, because `hero` is a pointer here.
- **`heal_clamp(&hero->health);`** Passes the address of the real hero's `health` field to the helper that keeps it at 100 or below.
- **`int heal_potion(Hero *hero)`** Begins the definition of `heal_potion`.
- **`if (hero == NULL) return 0;`** If there is no hero, end now and hand back zero. Nothing below this line runs.
- **`if (hero->potions == 0) return 0;`** If the hero's bag is empty, end now and hand back zero.
- **`hero->potions = hero->potions - 1;`** Take one potion out of the real hero's bag.
- **`heal_real(hero, HEAL_POTION);`** Pass the same pointer along, with no `&`, to heal the hero by 30.
- **`return 1;`** Hand back one: a potion was used.
- **`void heal_squad(Hero squad[], int count, int points)`** Begins the definition of `heal_squad`. `squad` is a pointer to the first hero.
- **`for (int i = 0; i < count; i++) {`** Count `i` from 0 up to, but not including, `count`.
- **`heal_real(&squad[i], points);`** Pass the address of hero number `i` to `heal_real`.
- **`void heal_list(const Hero *squad, int count)`** Begins the definition of `heal_list`.
- **`heal_show(squad + i);`** Pass the address of hero number `i`, written as "the first hero's address, moved on by `i` heroes."
- **`void heal_stats(const Hero *squad, int count, int *lowest, int *total)`** Begins the definition of `heal_stats`.
- **`*lowest = HEAL_MAX;`** Write 100 into the caller's `lowest`, through the pointer.
- **`*total = 0;`** Write 0 into the caller's `total`, through the pointer.
- **`heal_weigh(squad + i, lowest, total);`** Pass the address of hero `i`, and pass both out pointers along as they are.

### `main.c`

- **`#include "heal.h"`** Pastes in the `Hero` type, the constants and the declarations.
- **`#include <stdio.h>`** Pastes in `printf` and `NULL`, which this file uses itself.
- **`static void main_address(void)`** Begins scene 1, a function private to this file.
- **`int health = 50;`** Makes an `int` that holds 50.
- **`int *ptr = &health;`** Makes a pointer to an `int` and stores the address of `health` in it.
- **`heal_title("1. Every variable has an address");`** Prints the scene's title.
- **`printf("health holds %d\n", health);`** Prints the value of `health`.
- **`printf("health lives at %p\n", (void *)&health);`** Takes the address of `health`, casts it to a plain pointer, and prints it.
- **`printf("ptr holds %p and points at %d\n", (void *)ptr, *ptr);`** Prints the address stored in `ptr`, then follows `ptr` and prints the `int` it points at.
- **`*ptr = 75;`** Follows `ptr` and stores 75 in the place it points at, which is `health`.
- **`printf("health holds %d\n", health);`** Prints `health` again. It is now 75.
- **`static void main_copy(void)`** Begins scenes 2 and 3.
- **`Hero hero = { 40, 2 };`** Makes a hero with 40 health and 2 potions.
- **`heal_title("2. A copy cannot heal");`** Prints the title of scene 2.
- **`heal_show(&hero);`** Passes the hero's address to the function that prints a hero.
- **`heal_copy(hero, 25);`** Passes a **copy** of the hero. The copy is healed, then lost.
- **`heal_show(&hero);`** Prints the real hero: still 40 health.
- **`heal_title("3. A pointer can");`** Prints the title of scene 3.
- **`heal_real(&hero, 25);`** Passes the hero's **address**. The real hero is healed.
- **`heal_show(&hero);`** Prints the real hero: now 65 health.
- **`static void main_potion(void)`** Begins scene 4.
- **`Hero hero = { 90, 1 };`** Makes a hero with 90 health and 1 potion.
- **`heal_title("4. Potions and NULL");`** Prints the title of scene 4.
- **`printf("potion used: %d\n", heal_potion(&hero));`** Calls `heal_potion` on the hero and prints what it returns: 1.
- **`printf("potion used: %d\n", heal_potion(&hero));`** The same call again. The bag is empty now, so it returns 0.
- **`printf("potion used: %d\n", heal_potion(NULL));`** Calls it with no hero. The guard returns 0.
- **`heal_show(&hero);`** Prints the hero: 100 health and 0 potions.
- **`static void main_squad(void)`** Begins scene 5.
- **`Hero squad[HEAL_SQUAD] = { { 40, 2 }, { 15, 0 }, { 90, 1 } };`** Makes an array of three heroes and fills each one.
- **`int lowest;`** Makes an `int` with no value yet.
- **`int total;`** Makes another `int` with no value yet.
- **`heal_title("5. A squad, and two answers");`** Prints the title of scene 5.
- **`heal_squad(squad, HEAL_SQUAD, 20);`** Passes the address of the first hero and the count, and heals each hero by 20.
- **`heal_list(squad, HEAL_SQUAD);`** Prints all three heroes.
- **`heal_stats(squad, HEAL_SQUAD, &lowest, &total);`** Passes the squad and the addresses of `lowest` and `total`, to be filled in.
- **`printf("lowest %d, total %d\n", lowest, total);`** Prints the two answers.
- **`int main(void)`** Begins `main`, the function the computer calls first.
- **`main_address();`** Runs scene 1.
- **`main_copy();`** Runs scenes 2 and 3.
- **`main_potion();`** Runs scene 4.
- **`main_squad();`** Runs scene 5.
- **`return 0;`** Ends `main` and hands zero back to macOS: the program ended well.

### `Makefile`

- **`PROGRAM := heal`** The name of the program to build.
- **`CC := cc`** The compiler to use.
- **`CFLAGS := -std=c17 -Wall -Wextra`** The options for the compiler: the C17 rules, and the warnings turned on.
- **`SOURCES := main.c heal.c`** Every `.c` file of the program.
- **`HEADERS := heal.h`** The header that the `.c` files share.
- **`all: $(PROGRAM)`** Typing `make` builds `heal`.
- **`$(PROGRAM): $(SOURCES) $(HEADERS)`** `heal` must be rebuilt when any of the three files is newer than it.
- **`$(CC) $(CFLAGS) $(SOURCES) -o $@`** The command: compile both `.c` files and link them into `heal`.
- **`clean:`** and **`rm -f $(PROGRAM)`** Typing `make clean` deletes the built program.
- **`.PHONY: all clean`** Says that `all` and `clean` are jobs, not files.

### `build.sh`

- **`#!/bin/bash`** Run this script with `bash`.
- **`set -euo pipefail`** Stop at the first command that fails.
- **`HERE="$(cd "$(dirname "$0")" && pwd)"`** Work out the folder this script lives in.
- **`PROGRAM="heal"`** The name of the program to build.
- **`SOURCES="main.c heal.c"`** Every `.c` file of the program.
- **`cd "$HERE"`** Move into that folder.
- **`cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"`** Compile both `.c` files and link them into `heal`.
- **`echo "Built: $PROGRAM"`** Print a line to say the build worked.

---

## How to open the program in LLDB

LLDB needs notes inside the program that tie the machine code back to the lines of your source. The `-g` flag adds them. From the `WEEK008` folder:

```
cc -g -std=c17 -Wall -Wextra main.c heal.c -o heal
```

Then open the program in LLDB:

```
lldb ./heal
```

LLDB answers with its prompt, `(lldb)`. Nothing is running yet.

Things to know before you start:

- **Your addresses will be different from the ones printed here.** Every long number that starts with `0x` depends on your Mac and your version of macOS. What must match is the **pattern**: which two addresses are equal, and how far apart two addresses are.
- LLDB prints the full path of your program. In the output below, that path is cut short to `...`.
- The process number after the word `Process` will be different on your Mac.
- Parts 1, 2, 3 and 5 below were each recorded in a fresh LLDB session, so the breakpoint numbers start again at 1. Part 4 carries on from part 3. To do the same, type `quit` where a part tells you to, and open LLDB again.
- Your program's own output and LLDB's messages share one screen, so a line that the program prints may show up a line earlier or later than it does here.
- Building with `-g` also leaves a folder called `heal.dSYM` next to the program. When you have finished, remove both with `rm -rf heal heal.dSYM`.

---

## The commands you will use

| Command | Short form | What it does |
| ------- | ---------- | ------------ |
| `breakpoint set --name main_address` | `b main_address` | Stop when that function starts |
| `breakpoint set --file main.c --line 39` | `b main.c:39` | Stop at one line of one file |
| `run` | `r` | Start the program |
| `next` | `n` | Run one line, stepping **over** any call |
| `step` | `s` | Run one line, stepping **into** a call |
| `finish` | | Run to the end of this function |
| `frame variable` | `fr v` | Show this function's parameters and local variables |
| `p health` | | Print a value |
| `p &health` | | Print the **address** of a variable |
| `p *ptr` | | Follow a pointer and print what it points at |
| `p hero->health` | | Follow a pointer to a struct and print one field |
| `memory read` | `x` | Show the raw contents of memory at an address |
| `watchpoint set variable health` | `w s v health` | Stop when a variable's value changes |
| `expr *ptr = 99` | | Run a small piece of C, such as storing a value |
| `bt` | | Show the call stack |
| `frame select 1` | `f 1` | Look at a function further down the call stack |
| `continue` | `c` | Run until the next stop, or the end |
| `kill` | | Stop the program |
| `quit` | `q` | Leave LLDB |

The new ones this week are `p &`, `p *`, `p ->`, `memory read` and `watchpoint`. In LLDB, `&`, `*` and `->` mean exactly what they mean in C.

---

## Every step, part 1: an address and a pointer

**1. Set a breakpoint on scene 1.**

```
(lldb) breakpoint set --name main_address
Breakpoint 1: where = heal`main_address + 20 at main.c:20:9, address = 0x00000001000004fc
```

LLDB will stop at `main.c` line 20, the first line of the body of `main_address`.

**2. Run.**

```
(lldb) run
Process 32099 launched: '.../heal' (arm64)
Process 32099 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000004fc heal`main_address at main.c:20:9
   17  	 */
   18  	static void main_address(void)
   19  	{
-> 20  	    int health = 50;
    	        ^
   21  	    int *ptr = &health;
   22  	    heal_title("1. Every variable has an address");
   23  	    printf("health holds %d\n", health);
Target 0: (heal) stopped.
```

The arrow is on line 20. It has not run yet, so `health` has not been given its 50.

**3. Run line 20, then look at `health` and its address.**

```
(lldb) next
Process 32099 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000504 heal`main_address at main.c:21:10
   18  	static void main_address(void)
   19  	{
   20  	    int health = 50;
-> 21  	    int *ptr = &health;
    	         ^
   22  	    heal_title("1. Every variable has an address");
   23  	    printf("health holds %d\n", health);
   24  	    printf("health lives at %p\n", (void *)&health);
Target 0: (heal) stopped.
```

```
(lldb) p health
(int) 50
(lldb) p &health
(int *) 0x000000016fdfe5dc
```

Two different questions, two different answers. `p health` asks "what is in the box?" and the answer is an `int`: 50. `p &health` asks "where is the box?" and the answer has the type `int *`, a pointer to an `int`, with a long hex number. That number is the address of `health`. On your Mac the number will be different.

**4. Look at `ptr` before it is set.** The arrow is on line 21, so `int *ptr = &health;` has not run yet.

```
(lldb) frame variable
(int) health = 50
(int *) ptr = 0x0000000040000000
```

`ptr` already exists, and it already holds something: `0x0000000040000000`. That is **junk**, whatever happened to be left in that box. It is not the address of `health`. It is not the address of anything you own. On your Mac the junk may be a different number.

> **Watch out:** this is why you never follow a pointer you have not set. At this moment `*ptr` would go to a place nobody chose.

**5. Run line 21 and look again.**

```
(lldb) next
Process 32099 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000508 heal`main_address at main.c:22:5
   19  	{
   20  	    int health = 50;
   21  	    int *ptr = &health;
-> 22  	    heal_title("1. Every variable has an address");
    	    ^
   23  	    printf("health holds %d\n", health);
   24  	    printf("health lives at %p\n", (void *)&health);
   25  	    printf("ptr holds %p and points at %d\n", (void *)ptr, *ptr);
Target 0: (heal) stopped.
```

```
(lldb) frame variable
(int) health = 50
(int *) ptr = 0x000000016fdfe5dc
```

> **Stop and predict:** before you read on, compare the number in `ptr` with the answer to `p &health` in step 3.

They are the same number. `ptr` now holds the address of `health`. That is all "points at" means.

**6. Follow the pointer.**

```
(lldb) p ptr
(int *) 0x000000016fdfe5dc
(lldb) p *ptr
(int) 50
```

`p ptr` shows what the pointer **holds**: an address. `p *ptr` follows that address and shows what is **there**: the `int` 50. Look at the types LLDB prints in brackets. `ptr` is an `int *`. `*ptr` is an `int`. The star took one star off the type.

**7. A pointer has an address too.**

```
(lldb) p &ptr
(int **) 0x000000016fdfe5d0
```

`ptr` is a variable, so it lives somewhere. The type of its address is `int **`: a pointer to a pointer to an `int`. You will not need that this week. The thing to see is that `ptr` and `health` are two separate boxes at two separate addresses.

**8. Measure the boxes.**

```
(lldb) p sizeof(health)
(unsigned long) 4
(lldb) p sizeof(ptr)
(unsigned long) 8
```

`sizeof` gives the size of a thing in bytes. The `int` takes 4 bytes. The pointer takes 8. Every pointer on your Mac takes 8 bytes, whatever it points at.

**9. Read the memory directly.** `memory read` shows the raw contents of memory at an address you give it.

```
(lldb) memory read --size 4 --format d --count 1 ptr
0x16fdfe5dc: 50
```

Read the command as: "start at the address held in `ptr`, and show me 1 item that is 4 bytes big, as a decimal number." LLDB prints the address on the left and what is stored there on the right: 50. You have just looked at the box itself, without using the name `health` at all.

Now read the pointer's own box:

```
(lldb) memory read --size 8 --format x --count 1 &ptr
0x16fdfe5d0: 0x000000016fdfe5dc
```

"Start at the address of `ptr`, and show me 1 item that is 8 bytes big, in hex." On the left is where `ptr` lives. On the right is what `ptr` holds: the address of `health`. This one line is the two-box diagram from Part 2 of the main notebook:

```
   where ptr lives          what ptr holds  =  where health lives
        |                         |
        v                         v
   0x16fdfe5d0:          0x000000016fdfe5dc
```

**10. Set a watchpoint on `health`.** A watchpoint stops the program when a variable's value changes, whichever line changes it.

```
(lldb) watchpoint set variable health
Watchpoint created: Watchpoint 1: addr = 0x16fdfe5dc size = 4 state = enabled type = m
    declare @ '.../main.c:20'
    watchpoint spec = 'health'
    watchpoint resources:
       #0: addr = 0x16fdfe5dc size = 4
Watchpoint 1 hit:
    
new value: 50
```

LLDB confirms the watchpoint. `addr` is the address it is watching, which is the address of `health`, and `size = 4` is the four bytes of the `int`. The last lines report the value the watch starts from, 50. (Your LLDB may not print those last lines.)

**11. Let the program run until `health` changes.**

> **Stop and predict:** which line of `main_address` will trip the watchpoint? Is the word `health` on that line?

```
(lldb) continue
--- 1. Every variable has an address ---
health holds 50
health lives at 0x16fdfe5dc
ptr holds 0x16fdfe5dc and points at 50

Watchpoint 1 hit:
old value: 50
new value: 75
Process 32099 resuming
Process 32099 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = watchpoint 1
       frame #0: 0x000000010000057c heal`main_address at main.c:27:33
   24  	    printf("health lives at %p\n", (void *)&health);
   25  	    printf("ptr holds %p and points at %d\n", (void *)ptr, *ptr);
   26  	    *ptr = 75;
-> 27  	    printf("health holds %d\n", health);
    	                                ^
   28  	}
   29  	
   30  	/**
Target 0: (heal) stopped.
```

The program printed four lines and then stopped by itself. LLDB reports `old value: 50` and `new value: 75`. The arrow is on line 27, so the line that just ran was line 26: `*ptr = 75;`. That line does not contain the word `health`. It wrote through the pointer, and the write landed in `health`, because that is the address the pointer holds.

**12. Check both names for the one box.**

```
(lldb) frame variable
(int) health = 75
(int *) ptr = 0x000000016fdfe5dc
(lldb) p *ptr
(int) 75
```

`health` is 75 and `*ptr` is 75, because they are the same place. `ptr` itself did not change. It holds the same address as before.

**13. Change the value through the pointer yourself.**

```
(lldb) watchpoint delete 1
1 watchpoints deleted.
(lldb) expr *ptr = 99
(int) $2 = 99
(lldb) p health
(int) 99
```

`expr` runs a small piece of C. You stored 99 through the pointer, and `health` is 99. In step 3 the same command said 50.

**14. Let the program finish.**

```
(lldb) continue
health holds 99
--- 2. A copy cannot heal ---
Hero: 40 health, 2 potions
  inside heal_copy: 65 health
Hero: 40 health, 2 potions
--- 3. A pointer can ---
Hero: 65 health, 2 potions
--- 4. Potions and NULL ---
potion used: 1
potion used: 0
potion used: 0
Hero: 100 health, 0 potions
--- 5. A squad, and two answers ---
Hero: 60 health, 2 potions
Hero: 35 health, 0 potions
Hero: 100 health, 1 potions
lowest 35, total 195
Process 32099 resuming
Process 32099 exited with status = 0 (0x00000000)
```

The first line of that output is line 27 printing `health holds 99`. Your change through the pointer is in the program's own output. The other scenes ran as usual.

Type `quit` to leave LLDB.

---

## Every step, part 2: a copy and a pointer, from the inside

Open LLDB again with `lldb ./heal`.

**15. Stop just before the call that fails.**

```
(lldb) breakpoint set --file main.c --line 39
Breakpoint 1: where = heal`main_copy + 56 at main.c:39:5, address = 0x00000001000005d0
(lldb) run
--- 1. Every variable has an address ---
health holds 50
health lives at 0x16fdfe5dc
ptr holds 0x16fdfe5dc and points at 50
health holds 75
--- 2. A copy cannot heal ---
Hero: 40 health, 2 potions
Process 32114 launched: '.../heal' (arm64)
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000005d0 heal`main_copy at main.c:39:5
   36  	    Hero hero = { 40, 2 };
   37  	    heal_title("2. A copy cannot heal");
   38  	    heal_show(&hero);
-> 39  	    heal_copy(hero, 25);
    	    ^
   40  	    heal_show(&hero);
   41  	    heal_title("3. A pointer can");
   42  	    heal_real(&hero, 25);
Target 0: (heal) stopped.
```

The arrow is on line 39, `heal_copy(hero, 25);`. Scene 1 has run, and the hero has been shown once.

**16. Look at the caller's hero and where it lives.**

```
(lldb) p hero
(Hero)  (health = 40, potions = 2)
(lldb) p &hero
(Hero *) 0x000000016fdfe5d8
(lldb) p sizeof(hero)
(unsigned long) 8
```

LLDB prints a whole struct as a list of its fields. The hero has 40 health and 2 potions. Its address ends in `5d8` here. Remember the last three digits of yours. It is 8 bytes big: two `int` fields of 4 bytes each.

**17. Step INTO `heal_copy`.**

```
(lldb) step
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100000818 heal`heal_copy(hero=(health = 40, potions = 2), points=25) at heal.c:53:24
   50  	
   51  	void heal_copy(Hero hero, int points)
   52  	{
-> 53  	    hero.health = hero.health + points;
    	                       ^
   54  	    printf("  inside heal_copy: %d health\n", hero.health);
   55  	}
   56  	
Target 0: (heal) stopped.
```

Read the `frame #0` line. LLDB shows the parameter as `hero=(health = 40, potions = 2)`: a whole struct with its fields. The function has been handed a hero, not an address.

**18. Find out where the function's hero lives.**

```
(lldb) frame variable
(Hero) hero = (health = 40, potions = 2)
(int) points = 25
(lldb) p &hero
(Hero *) 0x000000016fdfe5a8
```

> **Stop and predict:** is this the same address as in step 16?

No. In step 16 the address ended in `5d8`. This one ends in `5a8`. There are **two heroes** in memory right now, in two different places. This one is the copy.

**19. Run the line that heals, and compare the two heroes.**

```
(lldb) next
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000828 heal`heal_copy(hero=(health = 65, potions = 2), points=25) at heal.c:54:52
   51  	void heal_copy(Hero hero, int points)
   52  	{
   53  	    hero.health = hero.health + points;
-> 54  	    printf("  inside heal_copy: %d health\n", hero.health);
    	                                                   ^
   55  	}
   56  	
   57  	void heal_real(Hero *hero, int points)
Target 0: (heal) stopped.
(lldb) p hero.health
(int) 65
```

The copy now has 65 health. Now look at the caller's hero. `frame select 1` moves your view down the call stack to `main_copy`, without running anything:

```
(lldb) frame select 1
frame #1: 0x00000001000005e0 heal`main_copy at main.c:39:5
   36  	    Hero hero = { 40, 2 };
   37  	    heal_title("2. A copy cannot heal");
   38  	    heal_show(&hero);
-> 39  	    heal_copy(hero, 25);
    	    ^
   40  	    heal_show(&hero);
   41  	    heal_title("3. A pointer can");
   42  	    heal_real(&hero, 25);
(lldb) p hero.health
(int) 40
```

Still 40. The same command, `p hero.health`, gives two different answers in two frames, because each frame has its own `hero`. This is the photocopy from Part 3 of the main notebook, on your screen.

**20. Go back up and let `heal_copy` end.**

```
(lldb) frame select 0
frame #0: 0x0000000100000828 heal`heal_copy(hero=(health = 65, potions = 2), points=25) at heal.c:54:52
   51  	void heal_copy(Hero hero, int points)
   52  	{
   53  	    hero.health = hero.health + points;
-> 54  	    printf("  inside heal_copy: %d health\n", hero.health);
    	                                                   ^
   55  	}
   56  	
   57  	void heal_real(Hero *hero, int points)
(lldb) finish
  inside heal_copy: 65 health
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x00000001000005e0 heal`main_copy at main.c:39:5
   36  	    Hero hero = { 40, 2 };
   37  	    heal_title("2. A copy cannot heal");
   38  	    heal_show(&hero);
-> 39  	    heal_copy(hero, 25);
    	    ^
   40  	    heal_show(&hero);
   41  	    heal_title("3. A pointer can");
   42  	    heal_real(&hero, 25);
Target 0: (heal) stopped.
```

The function printed its line, `inside heal_copy: 65 health`, and returned. Its hero, with the 65 in it, is gone.

**21. Walk on to the call that works.**

```
(lldb) next
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005e4 heal`main_copy at main.c:40:5
   37  	    heal_title("2. A copy cannot heal");
   38  	    heal_show(&hero);
   39  	    heal_copy(hero, 25);
-> 40  	    heal_show(&hero);
    	    ^
   41  	    heal_title("3. A pointer can");
   42  	    heal_real(&hero, 25);
   43  	    heal_show(&hero);
Target 0: (heal) stopped.
(lldb) next
Hero: 40 health, 2 potions
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005e8 heal`main_copy at main.c:41:5
   38  	    heal_show(&hero);
   39  	    heal_copy(hero, 25);
   40  	    heal_show(&hero);
-> 41  	    heal_title("3. A pointer can");
    	    ^
   42  	    heal_real(&hero, 25);
   43  	    heal_show(&hero);
   44  	}
Target 0: (heal) stopped.
(lldb) next
--- 3. A pointer can ---
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005fc heal`main_copy at main.c:42:5
   39  	    heal_copy(hero, 25);
   40  	    heal_show(&hero);
   41  	    heal_title("3. A pointer can");
-> 42  	    heal_real(&hero, 25);
    	    ^
   43  	    heal_show(&hero);
   44  	}
   45  	
Target 0: (heal) stopped.
```

The second of those printed `Hero: 40 health, 2 potions`: the real hero, unchanged. The arrow is now on line 42, `heal_real(&hero, 25);`.

**22. Step INTO `heal_real`.**

```
(lldb) step
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100000860 heal`heal_real(hero=0x000000016fdfe5d8, points=25) at heal.c:59:20
   56  	
   57  	void heal_real(Hero *hero, int points)
   58  	{
-> 59  	    hero->health = hero->health + points;
    	                   ^
   60  	    heal_clamp(&hero->health);
   61  	}
   62  	
Target 0: (heal) stopped.
```

Compare this `frame #0` line with the one in step 17. There, LLDB showed `hero=(health = 40, potions = 2)`. Here it shows `hero=0x000000016fdfe5d8`. This time the parameter is an **address**. And it is the address from step 16: the caller's hero.

**23. Look through the pointer.**

```
(lldb) frame variable
(Hero *) hero = 0x000000016fdfe5d8
(int) points = 25
(lldb) p hero
(Hero *) 0x000000016fdfe5d8
(lldb) p *hero
(Hero)  (health = 40, potions = 2)
```

`p hero` prints the pointer: an address, of type `Hero *`. `p *hero` follows it and prints the struct it points at, of type `Hero`.

```
(lldb) p hero->health
(int) 40
(lldb) p (*hero).health
(int) 40
```

The arrow and the long form give the same answer, because they are the same thing.

**24. Look at the addresses of the fields.**

```
(lldb) p &hero->health
(int *) 0x000000016fdfe5d8
(lldb) p &hero->potions
(int *) 0x000000016fdfe5dc
```

The `health` field is at the very start of the hero, so its address is the hero's address. The `potions` field is 4 bytes further on: `5d8` plus 4 is `5dc`. Both are of type `int *`.

```
(lldb) memory read --size 4 --format d --count 2 hero
0x16fdfe5d8: 40
0x16fdfe5dc: 2
```

"Start at the address held in `hero`, and show 2 items of 4 bytes each, as decimal numbers." There is the whole struct, as it sits in memory: 40, then 2. A struct is nothing more than its fields, one after the other.

**25. Ask who called.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
   * frame #0: 0x0000000100000860 heal`heal_real(hero=0x000000016fdfe5d8, points=25) at heal.c:59:20
     frame #1: 0x0000000100000600 heal`main_copy at main.c:42:5
     frame #2: 0x00000001000004d0 heal`main at main.c:83:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

`main` line 83 called `main_copy`, and `main_copy` line 42 called `heal_real`. LLDB shows the pointer argument in the `frame #0` line.

**26. Run the healing line.**

> **Stop and predict:** after this line, what will `p hero->health` say here, and what will the hero in `main_copy` hold?

```
(lldb) next
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000878 heal`heal_real(hero=0x000000016fdfe5d8, points=25) at heal.c:60:17
   57  	void heal_real(Hero *hero, int points)
   58  	{
   59  	    hero->health = hero->health + points;
-> 60  	    heal_clamp(&hero->health);
    	                ^
   61  	}
   62  	
   63  	int heal_potion(Hero *hero)
Target 0: (heal) stopped.
(lldb) p hero->health
(int) 65
```

65. And there is no second hero to check this time. There is only the one.

**27. Step INTO `heal_clamp`.**

```
(lldb) step
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100000894 heal`heal_clamp(health=0x000000016fdfe5d8) at heal.c:21:10
   18  	 */
   19  	static void heal_clamp(int *health)
   20  	{
-> 21  	    if (*health > HEAL_MAX) {
    	         ^
   22  	        *health = HEAL_MAX;
   23  	    }
   24  	}
Target 0: (heal) stopped.
(lldb) frame variable
(int *) health = 0x000000016fdfe5d8
(lldb) p *health
(int) 65
```

`heal_clamp` got an `int *`. Look at the address it holds: it is the address of the hero's `health` field from step 24. Following it gives 65. This function has no idea it is working inside a hero.

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
   * frame #0: 0x0000000100000894 heal`heal_clamp(health=0x000000016fdfe5d8) at heal.c:21:10
     frame #1: 0x0000000100000880 heal`heal_real(hero=0x000000016fdfe5d8, points=25) at heal.c:60:5
     frame #2: 0x0000000100000600 heal`main_copy at main.c:42:5
     frame #3: 0x00000001000004d0 heal`main at main.c:83:5
     frame #4: 0x0000000198774f90 dyld`start + 6652
```

Four of your functions are on the stack, and the same address has been handed down through two of them.

**28. Come back out, twice.**

```
(lldb) finish
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x0000000100000880 heal`heal_real(hero=0x000000016fdfe5d8, points=25) at heal.c:61:1
   58  	{
   59  	    hero->health = hero->health + points;
   60  	    heal_clamp(&hero->health);
-> 61  	}
    	^
   62  	
   63  	int heal_potion(Hero *hero)
   64  	{
Target 0: (heal) stopped.
(lldb) finish
Process 32114 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x0000000100000600 heal`main_copy at main.c:42:5
   39  	    heal_copy(hero, 25);
   40  	    heal_show(&hero);
   41  	    heal_title("3. A pointer can");
-> 42  	    heal_real(&hero, 25);
    	    ^
   43  	    heal_show(&hero);
   44  	}
   45  	
Target 0: (heal) stopped.
```

65 is not above 100, so `heal_clamp` changed nothing. You are back in `main_copy`, on line 42.

**29. Look at the caller's hero.**

```
(lldb) p hero
(Hero)  (health = 65, potions = 2)
```

65 health. The function is over, its pointer is gone, and the change is still here. Compare that with step 19.

```
(lldb) kill
Process 32114 exited with status = 9 (0x00000009) killed
```

Type `quit` to leave LLDB.

---

## Every step, part 3: an array arrives as a pointer

Open LLDB again with `lldb ./heal`.

**30. Stop in scene 5, before the squad is healed.**

```
(lldb) breakpoint set --file main.c --line 70
Breakpoint 1: where = heal`main_squad + 84 at main.c:70:5, address = 0x0000000100000710
(lldb) run
--- 1. Every variable has an address ---
health holds 50
health lives at 0x16fdfe5dc
ptr holds 0x16fdfe5dc and points at 50
health holds 75
--- 2. A copy cannot heal ---
Hero: 40 health, 2 potions
  inside heal_copy: 65 health
Hero: 40 health, 2 potions
--- 3. A pointer can ---
Hero: 65 health, 2 potions
--- 4. Potions and NULL ---
potion used: 1
potion used: 0
potion used: 0
Hero: 100 health, 0 potions
--- 5. A squad, and two answers ---
Process 31914 launched: '.../heal' (arm64)
Process 31914 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000710 heal`main_squad at main.c:70:5
   67  	    int lowest;
   68  	    int total;
   69  	    heal_title("5. A squad, and two answers");
-> 70  	    heal_squad(squad, HEAL_SQUAD, 20);
    	    ^
   71  	    heal_list(squad, HEAL_SQUAD);
   72  	    heal_stats(squad, HEAL_SQUAD, &lowest, &total);
   73  	    printf("lowest %d, total %d\n", lowest, total);
Target 0: (heal) stopped.
```

**31. Look at the array.**

```
(lldb) p squad
(Hero[3]) {
  [0] = (health = 40, potions = 2)
  [1] = (health = 15, potions = 0)
  [2] = (health = 90, potions = 1)
}
```

In `main_squad`, `squad` is a real array. LLDB shows its type as `Hero[3]` and prints all three heroes with their indexes.

**32. Where does each hero live?**

```
(lldb) p &squad[0]
(Hero *) 0x000000016fdfe5c0
(lldb) p &squad[1]
(Hero *) 0x000000016fdfe5c8
(lldb) p &squad[2]
(Hero *) 0x000000016fdfe5d0
```

Look at the last three digits: `5c0`, `5c8`, `5d0`. Each hero is 8 further on than the one before. (In hex, `c8` plus 8 is `d0`.)

```
(lldb) p sizeof(Hero)
(unsigned long) 8
(lldb) p sizeof(squad)
(unsigned long) 24
```

One `Hero` is 8 bytes, which is why the addresses step by 8. The whole array is 24 bytes: three heroes.

**33. Square brackets and pointer arithmetic.**

```
(lldb) p squad[1]
(Hero)  (health = 15, potions = 0)
(lldb) p *(squad + 1)
(Hero)  (health = 15, potions = 0)
```

The same hero, both ways. `squad[1]` **is** `*(squad + 1)`.

```
(lldb) p squad + 1
(Hero *) 0x000000016fdfe5c8
```

`squad + 1` is an address, and it is the same address as `&squad[1]` in step 32. Adding 1 to the pointer moved it on by 8 bytes: one whole `Hero`.

**34. See the whole squad as raw memory.**

```
(lldb) memory read --size 4 --format d --count 6 &squad[0]
0x16fdfe5c0: 40
0x16fdfe5c4: 2
0x16fdfe5c8: 15
0x16fdfe5cc: 0
0x16fdfe5d0: 90
0x16fdfe5d4: 1
```

Six `int` values in a row, 4 bytes apart: health, potions, health, potions, health, potions. An array of structs is just the structs, one after the other, with nothing in between.

**35. Step INTO `heal_squad`.**

```
(lldb) step
Process 31914 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100000950 heal`heal_squad(squad=0x000000016fdfe5c0, count=3, points=20) at heal.c:74:14
   71  	
   72  	void heal_squad(Hero squad[], int count, int points)
   73  	{
-> 74  	    for (int i = 0; i < count; i++) {
    	             ^
   75  	        heal_real(&squad[i], points);
   76  	    }
   77  	}
Target 0: (heal) stopped.
```

Look at the `frame #0` line: `squad=0x000000016fdfe5c0`. The array did not arrive. An **address** did, and it is the address of `squad[0]` from step 32.

**36. Look at what the function has.**

```
(lldb) frame variable
(Hero *) squad = 0x000000016fdfe5c0
(int) count = 3
(int) points = 20
(int) i = 1
```

The parameter was written `Hero squad[]`, but LLDB shows its real type: `Hero *`. A pointer. (`i` holds junk here, because the loop has not set it yet.)

```
(lldb) p sizeof(squad)
(unsigned long) 8
```

> **Stop and predict:** in step 32, `p sizeof(squad)` said 24. Why does it say 8 now?

Because inside the function `squad` is a pointer, and a pointer is 8 bytes. The fact that there are three heroes was not passed along. That is why `count` is a separate parameter.

```
(lldb) p squad[1]
(Hero)  (health = 15, potions = 0)
(lldb) p *squad
(Hero)  (health = 40, potions = 2)
```

The pointer still reaches every hero. `squad[1]` works on a pointer exactly as it does on an array. And `*squad` is the first hero, the same as `squad[0]`.

**37. Let the function finish and look at the caller's array.**

```
(lldb) finish
Process 31914 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x0000000100000718 heal`main_squad at main.c:70:5
   67  	    int lowest;
   68  	    int total;
   69  	    heal_title("5. A squad, and two answers");
-> 70  	    heal_squad(squad, HEAL_SQUAD, 20);
    	    ^
   71  	    heal_list(squad, HEAL_SQUAD);
   72  	    heal_stats(squad, HEAL_SQUAD, &lowest, &total);
   73  	    printf("lowest %d, total %d\n", lowest, total);
Target 0: (heal) stopped.
(lldb) p squad
(Hero[3]) {
  [0] = (health = 60, potions = 2)
  [1] = (health = 35, potions = 0)
  [2] = (health = 100, potions = 1)
}
```

60, 35 and 100. The function changed the caller's real array, through the pointer. The third hero went from 90 to 110 and was clamped to 100.

---

## Every step, part 4: two answers through out parameters

Carry on in the same session.

**38. Stop at the start of `heal_stats`.**

```
(lldb) breakpoint set --name heal_stats
Breakpoint 2: where = heal`heal_stats + 28 at heal.c:88:6, address = 0x0000000100000a1c
(lldb) continue
Hero: 60 health, 2 potions
Hero: 35 health, 0 potions
Hero: 100 health, 1 potions
Process 31914 resuming
Process 31914 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100000a1c heal`heal_stats(squad=0x000000016fdfe5c0, count=3, lowest=0x000000016fdfe5bc, total=0x000000016fdfe5b8) at heal.c:88:6
   85  	
   86  	void heal_stats(const Hero *squad, int count, int *lowest, int *total)
   87  	{
-> 88  	    *lowest = HEAL_MAX;
    	     ^
   89  	    *total = 0;
   90  	    for (int i = 0; i < count; i++) {
   91  	        heal_weigh(squad + i, lowest, total);
Target 0: (heal) stopped.
```

`heal_list` printed the three heroes on the way. Now read the `frame #0` line: `lowest` and `total` are both addresses.

**39. Look at the out parameters before they are set.**

```
(lldb) frame variable
(const Hero *) squad = 0x000000016fdfe5c0
(int) count = 3
(int *) lowest = 0x000000016fdfe5bc
(int *) total = 0x000000016fdfe5b8
(lldb) p *lowest
(int) 1
```

`lowest` is an `int *`. Following it shows what is in the caller's `lowest` right now: junk. (On your Mac it may be a different number.) `main_squad` made that variable and never gave it a value.

**40. Run the two lines that set them.**

```
(lldb) next
Process 31914 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000a28 heal`heal_stats(squad=0x000000016fdfe5c0, count=3, lowest=0x000000016fdfe5bc, total=0x000000016fdfe5b8) at heal.c:89:6
   86  	void heal_stats(const Hero *squad, int count, int *lowest, int *total)
   87  	{
   88  	    *lowest = HEAL_MAX;
-> 89  	    *total = 0;
    	     ^
   90  	    for (int i = 0; i < count; i++) {
   91  	        heal_weigh(squad + i, lowest, total);
   92  	    }
Target 0: (heal) stopped.
(lldb) next
Process 31914 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000a30 heal`heal_stats(squad=0x000000016fdfe5c0, count=3, lowest=0x000000016fdfe5bc, total=0x000000016fdfe5b8) at heal.c:90:14
   87  	{
   88  	    *lowest = HEAL_MAX;
   89  	    *total = 0;
-> 90  	    for (int i = 0; i < count; i++) {
    	             ^
   91  	        heal_weigh(squad + i, lowest, total);
   92  	    }
   93  	}
Target 0: (heal) stopped.
```

```
(lldb) p *lowest
(int) 100
(lldb) p *total
(int) 0
```

100 and 0. The junk is gone.

**41. Check in the caller's frame.**

```
(lldb) frame select 1
frame #1: 0x0000000100000738 heal`main_squad at main.c:72:5
   69  	    heal_title("5. A squad, and two answers");
   70  	    heal_squad(squad, HEAL_SQUAD, 20);
   71  	    heal_list(squad, HEAL_SQUAD);
-> 72  	    heal_stats(squad, HEAL_SQUAD, &lowest, &total);
    	    ^
   73  	    printf("lowest %d, total %d\n", lowest, total);
   74  	}
   75
(lldb) frame variable lowest total
(int) lowest = 100
(int) total = 0
```

In `main_squad`, `lowest` and `total` are plain `int` variables, and they already hold 100 and 0. `heal_stats` has not returned yet. It wrote into the caller's variables from the inside.

```
(lldb) p &lowest
(int *) 0x000000016fdfe5bc
(lldb) p &total
(int *) 0x000000016fdfe5b8
```

Compare these two addresses with the values of `lowest` and `total` in step 39. They match. The pointers in `heal_stats` hold the addresses of the variables in `main_squad`.

```
(lldb) frame select 0
frame #0: 0x0000000100000a30 heal`heal_stats(squad=0x000000016fdfe5c0, count=3, lowest=0x000000016fdfe5bc, total=0x000000016fdfe5b8) at heal.c:90:14
   87  	{
   88  	    *lowest = HEAL_MAX;
   89  	    *total = 0;
-> 90  	    for (int i = 0; i < count; i++) {
    	             ^
   91  	        heal_weigh(squad + i, lowest, total);
   92  	    }
   93  	}
```

**42. Stop in the helper.**

```
(lldb) breakpoint set --name heal_weigh
Breakpoint 3: where = heal`heal_weigh + 16 at heal.c:35:15, address = 0x0000000100000a94
(lldb) continue
Process 31914 resuming
Process 31914 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x0000000100000a94 heal`heal_weigh(hero=0x000000016fdfe5c0, lowest=0x000000016fdfe5bc, total=0x000000016fdfe5b8) at heal.c:35:15
   32  	 */
   33  	static void heal_weigh(const Hero *hero, int *lowest, int *total)
   34  	{
-> 35  	    *total = *total + hero->health;
    	              ^
   36  	    if (hero->health < *lowest) {
   37  	        *lowest = hero->health;
   38  	    }
Target 0: (heal) stopped.
```

```
(lldb) frame variable
(const Hero *) hero = 0x000000016fdfe5c0
(int *) lowest = 0x000000016fdfe5bc
(int *) total = 0x000000016fdfe5b8
(lldb) p *hero
(const Hero)  (health = 60, potions = 2)
```

Three pointers. `hero` holds the address of `squad[0]`. `lowest` and `total` hold the **same two addresses** as in `heal_stats`: they were passed along with no `&`. Notice the type LLDB prints for `*hero`: `const Hero`. The `const` is part of the type.

**43. Look at the whole chain.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
   * frame #0: 0x0000000100000a94 heal`heal_weigh(hero=0x000000016fdfe5c0, lowest=0x000000016fdfe5bc, total=0x000000016fdfe5b8) at heal.c:35:15
     frame #1: 0x0000000100000a64 heal`heal_stats(squad=0x000000016fdfe5c0, count=3, lowest=0x000000016fdfe5bc, total=0x000000016fdfe5b8) at heal.c:91:9
     frame #2: 0x0000000100000738 heal`main_squad at main.c:72:5
     frame #3: 0x00000001000004d8 heal`main at main.c:85:5
     frame #4: 0x0000000198774f90 dyld`start + 6652
```

The same two addresses appear in frame 0 and frame 1. Two functions deep, the pointers still lead back to the two variables in `main_squad`, which is frame 2.

**44. Let the helper weigh the first hero.**

```
(lldb) finish
Process 31914 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x0000000100000a64 heal`heal_stats(squad=0x000000016fdfe5c0, count=3, lowest=0x000000016fdfe5bc, total=0x000000016fdfe5b8) at heal.c:92:5
   89  	    *total = 0;
   90  	    for (int i = 0; i < count; i++) {
   91  	        heal_weigh(squad + i, lowest, total);
-> 92  	    }
    	    ^
   93  	}
Target 0: (heal) stopped.
(lldb) p *total
(int) 60
```

The total went from 0 to 60: the first hero's health.

**45. Let `heal_stats` finish.**

```
(lldb) breakpoint delete 3
1 breakpoints deleted; 0 breakpoint locations disabled.
(lldb) finish
Process 31914 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x0000000100000738 heal`main_squad at main.c:73:37
   70  	    heal_squad(squad, HEAL_SQUAD, 20);
   71  	    heal_list(squad, HEAL_SQUAD);
   72  	    heal_stats(squad, HEAL_SQUAD, &lowest, &total);
-> 73  	    printf("lowest %d, total %d\n", lowest, total);
    	                                    ^
   74  	}
   75  	
   76  	/**
Target 0: (heal) stopped.
(lldb) frame variable lowest total
(int) lowest = 35
(int) total = 195
```

There is no `Return value` line, because `heal_stats` is `void`. But it handed back two answers all the same: 35 and 195 are sitting in the caller's variables.

**46. Let the program end.**

```
(lldb) continue
lowest 35, total 195
Process 31914 resuming
Process 31914 exited with status = 0 (0x00000000)
```

Type `quit` to leave LLDB.

---

## Every step, part 5: catch a `NULL` crash

For this part you break the program on purpose.

**47. Make the bug.** In `main.c`, change line 42 from

```c
    heal_real(&hero, 25);
```

to

```c
    heal_real(NULL, 25);
```

Build it with `-g` again. There are no errors and no warnings:

```
cc -g -std=c17 -Wall -Wextra main.c heal.c -o heal
```

**48. Run it in LLDB, with no breakpoints.**

```
lldb ./heal
```

```
(lldb) run
--- 1. Every variable has an address ---
health holds 50
health lives at 0x16fdfe5bc
ptr holds 0x16fdfe5bc and points at 50
health holds 75
--- 2. A copy cannot heal ---
Hero: 40 health, 2 potions
  inside heal_copy: 65 health
Hero: 40 health, 2 potions
--- 3. A pointer can ---
Process 32137 launched: '.../heal' (arm64)
Process 32137 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = EXC_BAD_ACCESS (code=1, address=0x0)
       frame #0: 0x0000000100000864 heal`heal_real(hero=0x0000000000000000, points=25) at heal.c:59:26
   56  	
   57  	void heal_real(Hero *hero, int points)
   58  	{
-> 59  	    hero->health = hero->health + points;
    	                         ^
   60  	    heal_clamp(&hero->health);
   61  	}
   62  	
Target 0: (heal) stopped.
```

You set no breakpoint, but the program stopped anyway. LLDB caught it at the moment macOS refused to let it go on.

| LLDB says | It means |
| --------- | -------- |
| `stop reason = EXC_BAD_ACCESS` | The program touched memory it may not touch |
| `address=0x0` | The address it touched was zero |
| `hero=0x0000000000000000` | The parameter `hero` holds zero: it is `NULL` |
| `heal.c:59:26` | The file, the line and the column |
| The `^` under the line | It points at the second `hero->health`, the one being **read** |

**49. Look at the variables.**

```
(lldb) frame variable
(Hero *) hero = NULL
(int) points = 25
```

LLDB prints the word `NULL`. There is no hero at the end of this pointer.

**50. Find the real culprit.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = EXC_BAD_ACCESS (code=1, address=0x0)
   * frame #0: 0x0000000100000864 heal`heal_real(hero=0x0000000000000000, points=25) at heal.c:59:26
     frame #1: 0x0000000100000600 heal`main_copy at main.c:42:5
     frame #2: 0x00000001000004d0 heal`main at main.c:83:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

`heal_real` is where the program died. But `heal_real` did nothing wrong: it was given a bad pointer. Frame 1 shows who gave it: `main_copy`, at `main.c` line 42.

```
(lldb) frame select 1
frame #1: 0x0000000100000600 heal`main_copy at main.c:42:5
   39  	    heal_copy(hero, 25);
   40  	    heal_show(&hero);
   41  	    heal_title("3. A pointer can");
-> 42  	    heal_real(NULL, 25);
    	    ^
   43  	    heal_show(&hero);
   44  	}
   45
```

There is the bug, with an arrow on it. When a pointer crash happens, the line that crashes is rarely the line that is wrong. `bt` and `frame select` take you from one to the other.

**51. Stop, and put it right.**

```
(lldb) kill
Process 32137 exited with status = 9 (0x00000009) killed
```

Type `quit`. Change line 42 of `main.c` back to `heal_real(&hero, 25);`.

---

## What you saw

| You typed | You saw |
| --------- | ------- |
| `p &health` | The address of a variable |
| `frame variable` before line 21 ran | The junk in a pointer that has not been set |
| `p ptr` and `p *ptr` | What a pointer holds, and what it points at |
| `memory read` | The raw boxes: a value at an address, and an address at an address |
| `watchpoint set variable health` | The program stopping when `*ptr = 75;` changed `health` |
| `p &hero` in two frames | Two addresses: the caller's hero and the function's copy |
| `step` into `heal_real` | A parameter that holds the caller's own address |
| `p hero->health` and `p (*hero).health` | The same field, written two ways |
| `p sizeof(squad)` in two frames | 24 for the array, 8 for the pointer it arrived as |
| `p *(squad + 1)` | The same hero as `squad[1]` |
| `frame select 1` inside `heal_stats` | The caller's variables already filled in, before the function returned |
| `run` on the broken program | `EXC_BAD_ACCESS` at address zero, on the exact line |
| `bt` after the crash | The caller that passed `NULL` |

A pointer is not magic, and nothing about it is hidden. It is a box with an address in it. You have now seen the box, read the address, walked to the place, and watched a value change there.

Clean up before you go:

```
rm -rf heal heal.dSYM
```

---

Next: [Week 9](../WEEK009/WEEK009.md).
