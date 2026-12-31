# Week 2a: Every Line and Every Step in LLDB

This is the second notebook of [Week 2](WEEK002.md), *Numbers and Words: Variables, Types, and Printing Values*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**. This time you will watch a box hold junk, watch it fill, read the bytes inside it, change a value while the program runs, and see a box roll over.

---

## The source code

The comment blocks (the file headers and the `/** ... */` comments) are left out here to keep the listings short. The line numbers on the left are the **real** line numbers in the full files, comments included, so they match what LLDB prints.

### `values.h`

```c
10  #ifndef VALUES_H
11  #define VALUES_H
12
17  void values_ints(void);
23  void values_floats(void);
29  void values_chars(void);
35  void values_math(void);
41  void values_divide(void);
47  void values_sizes(void);
53  void values_overflow(void);
54
55  #endif /* VALUES_H */
```

### `values.c`

```c
10  #include "values.h"
11
12  #include <stdio.h>
13
14  void values_ints(void)
15  {
16      int health = 100;
17      int score;
18      score = 250;
19      printf("--- Whole numbers ---\n");
20      printf("Health: %d\n", health);
21      printf("Score: %d\n", score);
22      health = health - 35;
23      printf("Health after a hit: %d\n", health);
24  }
25
26  void values_floats(void)
27  {
28      float speed = 4.5f;
29      float pi_small = 3.141592653589793f;
30      double pi_big = 3.141592653589793;
31      printf("--- Numbers with a fraction ---\n");
32      printf("Speed: %f\n", speed);
33      printf("Speed with two places: %.2f\n", speed);
34      printf("Pi in a float:  %.15f\n", pi_small);
35      printf("Pi in a double: %.15f\n", pi_big);
36  }
37
38  void values_chars(void)
39  {
40      char grade = 'A';
41      printf("--- Letters ---\n");
42      printf("Grade: %c\n", grade);
43      printf("Grade as a number: %d\n", grade);
44      grade = grade + 1;
45      printf("Next grade: %c\n", grade);
46  }
47
48  void values_math(void)
49  {
50      const int coin_points = 10;
51      int score = 250;
52      int coins = 7;
53      printf("--- Math ---\n");
54      printf("Coins are worth: %d\n", coins * coin_points);
55      printf("Score plus coins: %d\n", score + coins * coin_points);
56      printf("With brackets: %d\n", (score + coins) * coin_points);
57      printf("Score after a penalty: %d\n", score - 75);
58  }
59
60  void values_divide(void)
61  {
62      int coins = 7;
63      int players = 2;
64      float meters = 7.0f;
65      float seconds = 2.0f;
66      printf("--- Division ---\n");
67      printf("Coins each: %d\n", coins / players);
68      printf("Coins left over: %d\n", coins % players);
69      printf("Speed: %.2f\n", meters / seconds);
70  }
71
72  void values_sizes(void)
73  {
74      int health = 100;
75      printf("--- Sizes ---\n");
76      printf("char: %zu byte\n", sizeof(char));
77      printf("int: %zu bytes\n", sizeof(int));
78      printf("float: %zu bytes\n", sizeof(float));
79      printf("double: %zu bytes\n", sizeof(double));
80      printf("health: %zu bytes\n", sizeof(health));
81  }
82
83  void values_overflow(void)
84  {
85      char small = 127;
86      int big = 2147483647;
87      printf("--- Limits ---\n");
88      printf("Biggest char: %d\n", small);
89      small = small + 1;
90      printf("One more: %d\n", small);
91      printf("Biggest int: %d\n", big);
92  }
```

### `main.c`

```c
10  #include "values.h"
11
16  int main(void)
17  {
18      values_ints();
19      values_floats();
20      values_chars();
21      values_math();
22      values_divide();
23      values_sizes();
24      values_overflow();
25      return 0;
26  }
```

---

## Every line in words

### `values.h`

- **`#ifndef VALUES_H`** If the name `VALUES_H` has not been seen yet, keep reading. If it has, skip to `#endif`.
- **`#define VALUES_H`** Mark the name `VALUES_H` as seen, so that a second paste of this header is skipped.
- **`void values_ints(void);`** Says there is a function called `values_ints` that takes nothing and hands back nothing.
- **`void values_floats(void);`** Says the same for `values_floats`.
- **`void values_chars(void);`** Says the same for `values_chars`.
- **`void values_math(void);`** Says the same for `values_math`.
- **`void values_divide(void);`** Says the same for `values_divide`.
- **`void values_sizes(void);`** Says the same for `values_sizes`.
- **`void values_overflow(void);`** Says the same for `values_overflow`.
- **`#endif /* VALUES_H */`** Ends the part that can be skipped.

### `values.c`

- **`#include "values.h"`** Pastes in this module's own header: the list of the seven functions.
- **`#include <stdio.h>`** Pastes in the system header that tells the compiler about `printf`.

`values_ints`:

- **`void values_ints(void)`** Begins the function `values_ints`.
- **`{`** Begins its body.
- **`int health = 100;`** Makes an `int` box called `health` and stores `100` in it.
- **`int score;`** Makes an `int` box called `score`. Nothing is stored yet, so it holds junk.
- **`score = 250;`** Stores `250` in `score`.
- **`printf("--- Whole numbers ---\n");`** Prints the title of this part and moves to a new line.
- **`printf("Health: %d\n", health);`** Prints `Health: ` and then the value of `health` as a whole number.
- **`printf("Score: %d\n", score);`** Prints `Score: ` and then the value of `score` as a whole number.
- **`health = health - 35;`** Reads `health`, subtracts 35, and stores the answer back in `health`.
- **`printf("Health after a hit: %d\n", health);`** Prints the new value of `health`.
- **`}`** Ends the body. The computer goes back to `main`. The boxes `health` and `score` are given up.

`values_floats`:

- **`void values_floats(void)`** Begins the function `values_floats`.
- **`float speed = 4.5f;`** Makes a `float` box called `speed` and stores `4.5` in it.
- **`float pi_small = 3.141592653589793f;`** Makes a `float` box and stores the nearest value to pi that a `float` can hold.
- **`double pi_big = 3.141592653589793;`** Makes a `double` box and stores pi in it, far more exactly.
- **`printf("--- Numbers with a fraction ---\n");`** Prints the title of this part.
- **`printf("Speed: %f\n", speed);`** Prints `speed` with six places after the point.
- **`printf("Speed with two places: %.2f\n", speed);`** Prints `speed` with two places after the point.
- **`printf("Pi in a float:  %.15f\n", pi_small);`** Prints the `float` copy of pi with fifteen places.
- **`printf("Pi in a double: %.15f\n", pi_big);`** Prints the `double` copy of pi with fifteen places.

`values_chars`:

- **`void values_chars(void)`** Begins the function `values_chars`.
- **`char grade = 'A';`** Makes a `char` box called `grade` and stores the character `A`, which is the number 65.
- **`printf("--- Letters ---\n");`** Prints the title of this part.
- **`printf("Grade: %c\n", grade);`** Prints `grade` as a character.
- **`printf("Grade as a number: %d\n", grade);`** Prints the same box as a whole number.
- **`grade = grade + 1;`** Reads `grade`, adds 1, and stores the answer back. 65 becomes 66.
- **`printf("Next grade: %c\n", grade);`** Prints `grade` as a character again. 66 is `B`.

`values_math`:

- **`void values_math(void)`** Begins the function `values_math`.
- **`const int coin_points = 10;`** Makes a locked `int` box called `coin_points` that holds `10`.
- **`int score = 250;`** Makes an `int` box called `score` with `250` in it. It is a new box, not the one from `values_ints`.
- **`int coins = 7;`** Makes an `int` box called `coins` with `7` in it.
- **`printf("--- Math ---\n");`** Prints the title of this part.
- **`printf("Coins are worth: %d\n", coins * coin_points);`** Multiplies 7 by 10 and prints the answer.
- **`printf("Score plus coins: %d\n", score + coins * coin_points);`** Multiplies first, then adds 250, and prints the answer.
- **`printf("With brackets: %d\n", (score + coins) * coin_points);`** Adds first, because of the brackets, then multiplies, and prints the answer.
- **`printf("Score after a penalty: %d\n", score - 75);`** Subtracts 75 from 250 and prints the answer. `score` itself is not changed.

`values_divide`:

- **`void values_divide(void)`** Begins the function `values_divide`.
- **`int coins = 7;`** Makes an `int` box called `coins` with `7` in it.
- **`int players = 2;`** Makes an `int` box called `players` with `2` in it.
- **`float meters = 7.0f;`** Makes a `float` box called `meters` with `7.0` in it.
- **`float seconds = 2.0f;`** Makes a `float` box called `seconds` with `2.0` in it.
- **`printf("--- Division ---\n");`** Prints the title of this part.
- **`printf("Coins each: %d\n", coins / players);`** Divides two `int` values, throws the fraction away, and prints the answer.
- **`printf("Coins left over: %d\n", coins % players);`** Works out what is left over from that division and prints it.
- **`printf("Speed: %.2f\n", meters / seconds);`** Divides two `float` values, keeps the fraction, and prints the answer with two places.

`values_sizes`:

- **`void values_sizes(void)`** Begins the function `values_sizes`.
- **`int health = 100;`** Makes an `int` box called `health`, to have a variable to measure.
- **`printf("--- Sizes ---\n");`** Prints the title of this part.
- **`printf("char: %zu byte\n", sizeof(char));`** Prints how many bytes a `char` takes.
- **`printf("int: %zu bytes\n", sizeof(int));`** Prints how many bytes an `int` takes.
- **`printf("float: %zu bytes\n", sizeof(float));`** Prints how many bytes a `float` takes.
- **`printf("double: %zu bytes\n", sizeof(double));`** Prints how many bytes a `double` takes.
- **`printf("health: %zu bytes\n", sizeof(health));`** Prints how many bytes the variable `health` takes.

`values_overflow`:

- **`void values_overflow(void)`** Begins the function `values_overflow`.
- **`char small = 127;`** Makes a `char` box called `small` and stores `127`, the biggest value it can hold.
- **`int big = 2147483647;`** Makes an `int` box called `big` and stores the biggest value an `int` can hold.
- **`printf("--- Limits ---\n");`** Prints the title of this part.
- **`printf("Biggest char: %d\n", small);`** Prints `small` as a whole number.
- **`small = small + 1;`** Reads `small`, adds 1, and stores the answer back. It does not fit, so the box rolls over.
- **`printf("One more: %d\n", small);`** Prints `small` again.
- **`printf("Biggest int: %d\n", big);`** Prints `big`.
- **`}`** Ends the body. The computer goes back to `main`.

### `main.c`

- **`#include "values.h"`** Pastes in the list of the seven functions, so the compiler knows they exist.
- **`int main(void)`** Begins `main`, the function the computer runs first.
- **`values_ints();`** Runs `values_ints`, then comes back.
- **`values_floats();`** Runs `values_floats`, then comes back.
- **`values_chars();`** Runs `values_chars`, then comes back.
- **`values_math();`** Runs `values_math`, then comes back.
- **`values_divide();`** Runs `values_divide`, then comes back.
- **`values_sizes();`** Runs `values_sizes`, then comes back.
- **`values_overflow();`** Runs `values_overflow`, then comes back.
- **`return 0;`** Ends `main` and hands zero back to macOS, which means the program ended well.

### `Makefile`

- **`PROGRAM := values`** The name of the program to build.
- **`CC := cc`** The compiler to use.
- **`CFLAGS := -std=c17 -Wall -Wextra`** The options for the compiler: the C17 rules, and the warnings turned on.
- **`SOURCES := main.c values.c`** Every `.c` file of the program.
- **`HEADERS := values.h`** The header that the `.c` files share.
- **`all: $(PROGRAM)`** Typing `make` builds `values`.
- **`$(PROGRAM): $(SOURCES) $(HEADERS)`** `values` must be rebuilt when any of the three files is newer than it.
- **`$(CC) $(CFLAGS) $(SOURCES) -o $@`** The command: build both `.c` files into one program called `values`.
- **`clean:`** and **`rm -f $(PROGRAM)`** Typing `make clean` deletes the built program.
- **`.PHONY: all clean`** Says that `all` and `clean` are jobs, not files.

### `build.sh`

- **`#!/bin/bash`** Run this script with `bash`.
- **`set -euo pipefail`** Stop at the first command that fails.
- **`HERE="$(cd "$(dirname "$0")" && pwd)"`** Work out the folder this script lives in.
- **`PROGRAM="values"`** The name of the program to build.
- **`SOURCES="main.c values.c"`** Every `.c` file of the program.
- **`cd "$HERE"`** Move into that folder.
- **`cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"`** Build both `.c` files into one program called `values`.
- **`echo "Built: $PROGRAM"`** Print a line to say the build worked.

---

## How to open the program in LLDB

**LLDB** is the debugger that came with your tools in Week 1. A **debugger** is a program that runs your program one line at a time and lets you look inside it.

LLDB needs extra notes inside the program that tie each piece of machine code back to a line of your source, and that record the name and the type of every variable. The `-g` flag tells the compiler to add those notes. From the `WEEK002` folder, build both `.c` files with `-g`:

```
cc -g -std=c17 -Wall -Wextra main.c values.c -o values
```

Then open the program in LLDB:

```
lldb ./values
```

LLDB answers with its prompt, `(lldb)`. Nothing is running yet. LLDB is waiting for you.

Things to know before you start:

- LLDB prints the full path of your program. In the output below, that path is cut short to `...`.
- The process number after the word `Process`, and the long numbers that start with `0x`, will be different on your Mac.
- The junk values in boxes that have not been filled yet may be different on your Mac too. That is the nature of junk.
- Parts 2 and 3 share one LLDB session. Every other part was recorded in a fresh session, so the breakpoint numbers start again at 1. To do the same, type `quit` at the end of a part and `lldb ./values` to start the next one.
- Your program's own output and LLDB's messages share one screen, so a line that the program prints may show up a line earlier or later than it does here.
- Building with `-g` also leaves a folder called `values.dSYM` next to the program. When you have finished, remove both with `rm -rf values values.dSYM`.

---

## The commands you will use

| Command | Short form | What it does |
| ------- | ---------- | ------------ |
| `breakpoint set --name values_ints` | `b values_ints` | Stop when the function `values_ints` starts |
| `breakpoint set --file values.c --line 31` | `b values.c:31` | Stop at one line of one file |
| `run` | `r` | Start the program |
| `next` | `n` | Run one line, then stop again |
| `frame variable` | `fr v` | Show every variable of the function you are in |
| `p health` | | Print one value, or the answer to a sum |
| `p/d grade` | | Print a value as a whole number |
| `p/x health` | | Print a value in hexadecimal |
| `p/t small` | | Print a value as bits |
| `p &health` | | Print the address of a variable |
| `x/4xb &health` | | Show 4 bytes of memory, starting at `health` |
| `memory read ...` | | The long form of `x`, with more choices |
| `expr health = 1` | | Change a variable while the program is stopped |
| `continue` | `c` | Run until the next breakpoint, or the end |
| `kill` | | Stop the program |
| `quit` | `q` | Leave LLDB |

---

## Every step, part 1: one line of `main` at a time

**1. Set a breakpoint on `main`.** A **breakpoint** is a mark that tells LLDB "stop here."

```
(lldb) breakpoint set --name main
Breakpoint 1: where = values`main + 24 at main.c:18:5, address = 0x0000000100000478
```

LLDB has found `main` and tells you where it will stop: `main.c`, line 18, column 5. That is the first line of the body of `main`.

**2. Run.**

```
(lldb) run
Process 33998 launched: '.../values' (arm64)
Process 33998 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000478 values`main at main.c:18:5
   15  	 */
   16  	int main(void)
   17  	{
-> 18  	    values_ints();
    	    ^
   19  	    values_floats();
   20  	    values_chars();
   21  	    values_math();
Target 0: (values) stopped.
```

The arrow `->` marks the line that will run **next**. It has not run yet. Nothing has been printed.

**3. Run one line.**

> **Stop and predict:** `next` runs the whole of line 18, `values_ints();`. How many lines of output will appear?

```
(lldb) next
--- Whole numbers ---
Health: 100
Score: 250
Health after a hit: 65
Process 33998 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000047c values`main at main.c:19:5
   16  	int main(void)
   17  	{
   18  	    values_ints();
-> 19  	    values_floats();
    	    ^
   20  	    values_chars();
   21  	    values_math();
   22  	    values_divide();
Target 0: (values) stopped.
```

Four lines came out at once. One `next` ran all of `values_ints`: every variable was made, changed and printed. You saw the result, but not the boxes. The arrow is now on line 19.

**4. Run the next line.**

```
(lldb) next
--- Numbers with a fraction ---
Speed: 4.500000
Speed with two places: 4.50
Pi in a float:  3.141592741012573
Pi in a double: 3.141592653589793
Process 33998 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000480 values`main at main.c:20:5
   17  	{
   18  	    values_ints();
   19  	    values_floats();
-> 20  	    values_chars();
    	    ^
   21  	    values_math();
   22  	    values_divide();
   23  	    values_sizes();
Target 0: (values) stopped.
```

All of `values_floats` ran. Stepping through `main` shows you the order of the program, but to see the variables you have to stop **inside** a function. That is what the other parts do.

**5. Stop the program.**

```
(lldb) kill
Process 33998 exited with status = 9 (0x00000009) killed
```

`kill` ends the program at once. Type `quit` to leave LLDB.

---

## Every step, part 2: watch the boxes fill

Start a fresh session with `lldb ./values`.

**6. Set a breakpoint on `values_ints` and run.**

```
(lldb) breakpoint set --name values_ints
Breakpoint 1: where = values`values_ints + 12 at values.c:16:9, address = 0x00000001000004b0
(lldb) run
Process 33993 launched: '.../values' (arm64)
Process 33993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000004b0 values`values_ints at values.c:16:9
   13  	
   14  	void values_ints(void)
   15  	{
-> 16  	    int health = 100;
    	        ^
   17  	    int score;
   18  	    score = 250;
   19  	    printf("--- Whole numbers ---\n");
Target 0: (values) stopped.
```

You are inside `values_ints`, stopped on line 16. The arrow is on `int health = 100;`. That line has **not run yet**.

**7. Look at the variables before anything has run.**

> **Stop and predict:** no line of this function has run. What do you think `health` and `score` hold?

```
(lldb) frame variable
(int) health = 1
(int) score = -1736747736
```

Each line shows a type, a name and a value. Both boxes already exist: the computer made room for them the moment the function started. But nothing has been stored in them. `health` shows `1` and `score` shows `-1736747736`. Nobody typed those numbers. They are whatever was left in that memory. This is the junk from Part 1 of the main notebook, on your screen.

> **Watch out:** your Mac may show different junk. That is the whole problem with junk: you cannot count on it.

**8. Run line 16 and look again.**

```
(lldb) next
Process 33993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004b8 values`values_ints at values.c:18:11
   15  	{
   16  	    int health = 100;
   17  	    int score;
-> 18  	    score = 250;
    	          ^
   19  	    printf("--- Whole numbers ---\n");
   20  	    printf("Health: %d\n", health);
   21  	    printf("Score: %d\n", score);
Target 0: (values) stopped.
(lldb) frame variable
(int) health = 100
(int) score = -1736747736
```

`health` is now `100`. Line 16 initialized it. `score` is still junk.

Look at where the arrow went: from line 16 straight to line 18. It skipped line 17, `int score;`. A declaration with no value does not *do* anything when the program runs. The box was already there. There is nothing to run, so the debugger does not stop on it.

**9. Run line 18 and look again.**

```
(lldb) next
Process 33993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004c0 values`values_ints at values.c:19:5
   16  	    int health = 100;
   17  	    int score;
   18  	    score = 250;
-> 19  	    printf("--- Whole numbers ---\n");
    	    ^
   20  	    printf("Health: %d\n", health);
   21  	    printf("Score: %d\n", score);
   22  	    health = health - 35;
Target 0: (values) stopped.
(lldb) frame variable
(int) health = 100
(int) score = 250
```

The junk is gone. `score` is `250`. You have now watched both ways of giving a box its first value: in one step (`health`) and in two (`score`).

**10. Print one value, and do a sum.**

```
(lldb) p health
(int) 100
(lldb) p health + score
(int) 350
```

`p` is short for *print*. Give it a name and it shows the type and the value. Give it an expression and it works the answer out. `p health + score` did not change either box. It only showed you the sum.

---

## Every step, part 3: look inside the boxes

You are still stopped on line 19, in the same session.

**11. Ask how big a box is.**

```
(lldb) p sizeof(health)
(unsigned long) 4
```

LLDB understands `sizeof` too. `health` takes 4 bytes, the same answer the program prints.

**12. Ask where the boxes are.**

```
(lldb) p &health
(int *) 0x000000016fdfe5dc
(lldb) p &score
(int *) 0x000000016fdfe5d8
```

The `&` in front of a name means "the address of". LLDB shows the address in hexadecimal. `health` starts at the byte whose address ends in `dc`. `score` starts at the one that ends in `d8`. Count `d8`, `d9`, `da`, `db`, `dc`: the two boxes are 4 bytes apart, and `score` comes first. This is the picture from Part 3 of the main notebook.

**13. Read the bytes of each box.**

```
(lldb) x/4xb &health
0x16fdfe5dc: 0x64 0x00 0x00 0x00
(lldb) x/4xb &score
0x16fdfe5d8: 0xfa 0x00 0x00 0x00
```

`x` is short for *examine*. The part after the slash says what to show: `4` things, in he`x`adecimal, each one `b`yte in size. So `x/4xb &health` means "show 4 bytes, in hexadecimal, starting at the address of `health`."

Here are the 4 bytes of `health`, drawn as a box:

```
      address:   ...5dc    ...5dd    ...5de    ...5df
               +---------+---------+---------+---------+
     health    |  0x64   |  0x00   |  0x00   |  0x00   |
               +---------+---------+---------+---------+
```

Hexadecimal counts in sixteens. `0x64` means 6 sixteens and 4 ones: 6 × 16 + 4 = **100**. That is your health. The other three bytes are zero, because 100 is small enough to fit in the first byte.

For `score`, `0xfa` is 15 sixteens and 10 ones (`f` is 15 and `a` is 10): 15 × 16 + 10 = **250**.

> **Look deeper:** the byte that holds the small end of the number comes **first** in memory. Your Mac stores numbers this way round. It is called **little-endian**.

**14. Read the same memory as whole numbers.**

```
(lldb) memory read --size 4 --format decimal --count 2 &score
0x16fdfe5d8: 250
0x16fdfe5dc: 100
```

This is the long form of `x`. It says: read `2` things, each `4` bytes in size, and show them as ordinary decimal numbers, starting at `score`. The first 4 bytes are `250`. The next 4 bytes, at the address ending in `dc`, are `100`. Those are your two variables, read straight out of memory with no names at all. The names are only for you.

**15. Print a value in hexadecimal.**

```
(lldb) p/x health
(int) 0x00000064
```

`p/x` prints a value in hexadecimal. It matches the bytes you just read: `64`, then zeros.

**16. Run down to the hit.**

```
(lldb) next
--- Whole numbers ---
Process 33993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004cc values`values_ints at values.c:20:28
   17  	    int score;
   18  	    score = 250;
   19  	    printf("--- Whole numbers ---\n");
-> 20  	    printf("Health: %d\n", health);
    	                           ^
   21  	    printf("Score: %d\n", score);
   22  	    health = health - 35;
   23  	    printf("Health after a hit: %d\n", health);
Target 0: (values) stopped.
(lldb) next
Health: 100
Process 33993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004e4 values`values_ints at values.c:21:27
   18  	    score = 250;
   19  	    printf("--- Whole numbers ---\n");
   20  	    printf("Health: %d\n", health);
-> 21  	    printf("Score: %d\n", score);
    	                          ^
   22  	    health = health - 35;
   23  	    printf("Health after a hit: %d\n", health);
   24  	}
Target 0: (values) stopped.
(lldb) next
Score: 250
Process 33993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004fc values`values_ints at values.c:22:14
   19  	    printf("--- Whole numbers ---\n");
   20  	    printf("Health: %d\n", health);
   21  	    printf("Score: %d\n", score);
-> 22  	    health = health - 35;
    	             ^
   23  	    printf("Health after a hit: %d\n", health);
   24  	}
   25  	
Target 0: (values) stopped.
```

Three `next` commands ran the three `printf` lines, and each printed its line. The arrow is now on line 22, `health = health - 35;`.

**17. Take the hit and look at the box.**

> **Stop and predict:** what will `health` be after line 22? What will the first byte of its box be? (65 is 4 sixteens and 1 one.)

```
(lldb) next
Process 33993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000508 values`values_ints at values.c:23:40
   20  	    printf("Health: %d\n", health);
   21  	    printf("Score: %d\n", score);
   22  	    health = health - 35;
-> 23  	    printf("Health after a hit: %d\n", health);
    	                                       ^
   24  	}
   25  	
   26  	void values_floats(void)
Target 0: (values) stopped.
(lldb) frame variable
(int) health = 65
(int) score = 250
```

```
(lldb) x/4xb &health
0x16fdfe5dc: 0x41 0x00 0x00 0x00
```

`health` is `65`, and the first byte of its box is `0x41`: 4 × 16 + 1 = 65. The old `0x64` is gone. The same box, at the same address, now holds a different value. That is all that "changing a variable" means.

**18. Change a value yourself.**

```
(lldb) expr health = 1
(int) $4 = 1
```

`expr` runs a small piece of C. This one assigns `1` to `health`. You have just changed a variable in a running program without touching the source code. (`$4` is a name LLDB gives the answer so that you can use it again.)

**19. Print it.**

```
(lldb) next
Health after a hit: 1
Process 33993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000520 values`values_ints at values.c:24:1
   21  	    printf("Score: %d\n", score);
   22  	    health = health - 35;
   23  	    printf("Health after a hit: %d\n", health);
-> 24  	}
    	^
   25  	
   26  	void values_floats(void)
   27  	{
Target 0: (values) stopped.
```

`Health after a hit: 1`. The program printed the value **you** put in the box. Line 23 does not know or care how the value got there. It reads the box and prints what it finds.

**20. Stop the program.**

```
(lldb) kill
Process 33993 exited with status = 9 (0x00000009) killed
```

Type `quit` to leave LLDB.

---

## Every step, part 4: a `float`, a `double` and a `char`

Start a fresh session with `lldb ./values`.

**21. Stop on line 31 of `values.c` and run.** Line 31 is the first `printf` of `values_floats`, so the three variables above it have been filled by the time you stop.

```
(lldb) breakpoint set --file values.c --line 31
Breakpoint 1: where = values`values_floats + 60 at values.c:31:5, address = 0x0000000100000568
(lldb) run
--- Whole numbers ---
Health: 100
Score: 250
Health after a hit: 65
Process 33901 launched: '.../values' (arm64)
Process 33901 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000568 values`values_floats at values.c:31:5
   28  	    float speed = 4.5f;
   29  	    float pi_small = 3.141592653589793f;
   30  	    double pi_big = 3.141592653589793;
-> 31  	    printf("--- Numbers with a fraction ---\n");
    	    ^
   32  	    printf("Speed: %f\n", speed);
   33  	    printf("Speed with two places: %.2f\n", speed);
   34  	    printf("Pi in a float:  %.15f\n", pi_small);
Target 0: (values) stopped.
```

The whole-numbers part has been printed already, because `values_ints` ran before the breakpoint was reached.

**22. Look at the variables.**

```
(lldb) frame variable
(float) speed = 4.5
(float) pi_small = 3.14159274
(double) pi_big = 3.1415926535897931
```

Three boxes, two types. Look at the two copies of pi. The `float` shows `3.14159274`. The `double` shows `3.1415926535897931`. LLDB prints more digits for the `double`, because the `double` keeps about twice as many.

**23. Ask how big they are.**

```
(lldb) p sizeof(speed)
(unsigned long) 4
(lldb) p sizeof(pi_big)
(unsigned long) 8
```

A `float` takes 4 bytes. A `double` takes 8.

**24. Read the bytes of the `float`.**

```
(lldb) x/4xb &speed
0x16fdfe5dc: 0x00 0x00 0x90 0x40
```

These are the 4 bytes that hold `4.5`. They look nothing like the number 4.5, and nothing like the bytes of an `int`. A `float` uses its own way of packing a number into 32 bits.

**25. Read those same bytes in two ways.**

```
(lldb) memory read --size 4 --format float --count 1 &speed
0x16fdfe5dc: 4.5
(lldb) memory read --size 4 --format decimal --count 1 &speed
0x16fdfe5dc: 1083179008
```

This is the most important step in this notebook. Both commands read the **same 4 bytes** at the **same address**. The first reads them as a `float` and gets `4.5`. The second reads them as a whole number and gets `1083179008`.

The bytes did not change. Only the way of reading them changed. **This is what a type is for.** The type tells the computer how to read the box. It is also why a wrong format specifier prints nonsense: it makes `printf` read a value the wrong way.

**26. Read the bytes of the `double`.**

```
(lldb) x/8xb &pi_big
0x16fdfe5d0: 0x18 0x2d 0x44 0x54 0xfb 0x21 0x09 0x40
```

Eight bytes: twice as many as the `float`. That is where the extra digits live.

**27. Do math with a `float`.**

```
(lldb) p speed * 2
(float) 9
```

4.5 times 2 is 9. LLDB says the answer is a `float`, because one side of the `*` was a `float`.

**28. Set a second breakpoint, on `values_chars`, and go on.**

```
(lldb) breakpoint set --name values_chars
Breakpoint 2: where = values`values_chars + 12 at values.c:40:10, address = 0x00000001000005f8
(lldb) continue
--- Numbers with a fraction ---
Speed: 4.500000
Speed with two places: 4.50
Pi in a float:  3.141592741012573
Pi in a double: 3.141592653589793
Process 33901 resuming
Process 33901 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000005f8 values`values_chars at values.c:40:10
   37  	
   38  	void values_chars(void)
   39  	{
-> 40  	    char grade = 'A';
    	         ^
   41  	    printf("--- Letters ---\n");
   42  	    printf("Grade: %c\n", grade);
   43  	    printf("Grade as a number: %d\n", grade);
Target 0: (values) stopped.
```

`continue` let the program run until it reached the next breakpoint. On the way it printed the whole fractions part. Compare the two pi lines with what LLDB showed you in step 22. You are now on line 40, `char grade = 'A';`, which has not run yet.

**29. Look at the `char` before and after it is filled.**

```
(lldb) frame variable
(char) grade = '@'
```

Junk again. This time the junk happens to be a byte that prints as `@`.

```
(lldb) next
Process 33901 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000600 values`values_chars at values.c:41:5
   38  	void values_chars(void)
   39  	{
   40  	    char grade = 'A';
-> 41  	    printf("--- Letters ---\n");
    	    ^
   42  	    printf("Grade: %c\n", grade);
   43  	    printf("Grade as a number: %d\n", grade);
   44  	    grade = grade + 1;
Target 0: (values) stopped.
(lldb) frame variable
(char) grade = 'A'
```

Now it is `'A'`. LLDB shows a `char` as a character, in single quotes, just as you write it in C.

**30. See the number behind the letter.**

```
(lldb) p grade
(char) 'A'
(lldb) p/d grade
(char) 65
```

`p/d` means "print as a decimal whole number." The box that shows as `'A'` holds `65`. It is the same pair of views that `%c` and `%d` give you in `printf`.

**31. Look at the box itself.**

```
(lldb) p sizeof(grade)
(unsigned long) 1
(lldb) x/1xb &grade
0x16fdfe5df: 0x41
```

A `char` takes 1 byte, so there is only one byte to read. It holds `0x41`: 4 × 16 + 1 = 65. There is no letter in memory. There is the number 65, and an agreement that 65 means `A`.

```
      address:   ...5df
               +---------+
     grade     |  0x41   |   = 65 = 'A'
               +---------+
```

**32. Run down to the line that changes the grade, and run it.**

```
(lldb) next
--- Letters ---
Process 33901 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000060c values`values_chars at values.c:42:27
   39  	{
   40  	    char grade = 'A';
   41  	    printf("--- Letters ---\n");
-> 42  	    printf("Grade: %c\n", grade);
    	                          ^
   43  	    printf("Grade as a number: %d\n", grade);
   44  	    grade = grade + 1;
   45  	    printf("Next grade: %c\n", grade);
Target 0: (values) stopped.
(lldb) next
Grade: A
Process 33901 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000628 values`values_chars at values.c:43:39
   40  	    char grade = 'A';
   41  	    printf("--- Letters ---\n");
   42  	    printf("Grade: %c\n", grade);
-> 43  	    printf("Grade as a number: %d\n", grade);
    	                                      ^
   44  	    grade = grade + 1;
   45  	    printf("Next grade: %c\n", grade);
   46  	}
Target 0: (values) stopped.
(lldb) next
Grade as a number: 65
Process 33901 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000644 values`values_chars at values.c:44:13
   41  	    printf("--- Letters ---\n");
   42  	    printf("Grade: %c\n", grade);
   43  	    printf("Grade as a number: %d\n", grade);
-> 44  	    grade = grade + 1;
    	            ^
   45  	    printf("Next grade: %c\n", grade);
   46  	}
   47  	
Target 0: (values) stopped.
```

Three `next` commands, three lines printed. The arrow is on line 44, `grade = grade + 1;`.

> **Stop and predict:** what will the byte in the box be after line 44?

```
(lldb) next
Process 33901 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000650 values`values_chars at values.c:45:32
   42  	    printf("Grade: %c\n", grade);
   43  	    printf("Grade as a number: %d\n", grade);
   44  	    grade = grade + 1;
-> 45  	    printf("Next grade: %c\n", grade);
    	                               ^
   46  	}
   47  	
   48  	void values_math(void)
Target 0: (values) stopped.
(lldb) frame variable
(char) grade = 'B'
(lldb) x/1xb &grade
0x16fdfe5df: 0x42
```

`0x42` is 66, and 66 is `B`. You added 1 to a letter and got the next letter, because letters are numbers.

**33. Change the grade yourself and let the program finish.**

```
(lldb) expr grade = 'Z'
(char) $6 = 'Z'
(lldb) continue
Next grade: Z
--- Math ---
Coins are worth: 70
Score plus coins: 320
With brackets: 2570
Score after a penalty: 175
--- Division ---
Coins each: 3
Coins left over: 1
Speed: 3.50
--- Sizes ---
char: 1 byte
int: 4 bytes
float: 4 bytes
double: 8 bytes
health: 4 bytes
--- Limits ---
Biggest char: 127
One more: -128
Biggest int: 2147483647
Process 33901 resuming
Process 33901 exited with status = 0 (0x00000000)
```

The program printed `Next grade: Z`, the character you put in the box. Then it ran on to the end, because there were no more breakpoints. `exited with status = 0` is the `0` from `return 0;` in `main`.

Type `quit` to leave LLDB.

---

## Every step, part 5: math, and a box that is locked

Start a fresh session with `lldb ./values`.

**34. Stop on line 53 of `values.c` and run.** Line 53 is the first `printf` of `values_math`.

```
(lldb) breakpoint set --file values.c --line 53
Breakpoint 1: where = values`values_math + 40 at values.c:53:5, address = 0x00000001000006a0
(lldb) run
--- Whole numbers ---
Health: 100
Score: 250
Health after a hit: 65
--- Numbers with a fraction ---
Speed: 4.500000
Speed with two places: 4.50
Pi in a float:  3.141592741012573
Pi in a double: 3.141592653589793
--- Letters ---
Grade: A
Grade as a number: 65
Next grade: B
Process 33974 launched: '.../values' (arm64)
Process 33974 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000006a0 values`values_math at values.c:53:5
   50  	    const int coin_points = 10;
   51  	    int score = 250;
   52  	    int coins = 7;
-> 53  	    printf("--- Math ---\n");
    	    ^
   54  	    printf("Coins are worth: %d\n", coins * coin_points);
   55  	    printf("Score plus coins: %d\n", score + coins * coin_points);
   56  	    printf("With brackets: %d\n", (score + coins) * coin_points);
Target 0: (values) stopped.
```

**35. Look at the variables.**

```
(lldb) frame variable
(const int) coin_points = 10
(int) score = 250
(int) coins = 7
```

Look at the type of the first one: `(const int)`. LLDB knows that the box is locked.

Notice also that `score` is here, with `250` in it, and there is no `health`. You are in `values_math` now. This `score` is the box that `values_math` made. The `health` and `score` from `values_ints` were given up when that function ended.

**36. Use LLDB as a calculator.** Work each answer out before you press `Return`.

```
(lldb) p coins * coin_points
(int) 70
(lldb) p score + coins * coin_points
(int) 320
(lldb) p (score + coins) * coin_points
(int) 2570
```

The same three answers the program will print: `70`, `320` and `2570`. LLDB follows the same precedence rules as C, and the same brackets.

**37. Try the two kinds of division, and the remainder.**

```
(lldb) p 7 / 2
(int) 3
(lldb) p 7 % 2
(int) 1
(lldb) p 7.0f / 2.0f
(float) 3.5
```

You do not need variables to ask a question. `7 / 2` is `int / int`, so LLDB says `(int) 3`. `7 % 2` is the `1` that was left over. `7.0f / 2.0f` is `float / float`, so the fraction is kept: `(float) 3.5`. LLDB even shows you the type of each answer.

> **Try it:** type `p 7 / 2.0f`. One side is an `int` and one is a `float`. Which type will the answer be?

**38. Give the player 100 coins.**

```
(lldb) expr coins = 100
(int) $0 = 100
```

`coins` was `7`. Now it is `100`.

> **Stop and predict:** what will the line `Coins are worth:` say now?

```
(lldb) next
--- Math ---
Process 33974 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000006b0 values`values_math at values.c:54:37
   51  	    int score = 250;
   52  	    int coins = 7;
   53  	    printf("--- Math ---\n");
-> 54  	    printf("Coins are worth: %d\n", coins * coin_points);
    	                                    ^
   55  	    printf("Score plus coins: %d\n", score + coins * coin_points);
   56  	    printf("With brackets: %d\n", (score + coins) * coin_points);
   57  	    printf("Score after a penalty: %d\n", score - 75);
Target 0: (values) stopped.
(lldb) next
Coins are worth: 1000
Process 33974 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000006d4 values`values_math at values.c:55:38
   52  	    int coins = 7;
   53  	    printf("--- Math ---\n");
   54  	    printf("Coins are worth: %d\n", coins * coin_points);
-> 55  	    printf("Score plus coins: %d\n", score + coins * coin_points);
    	                                     ^
   56  	    printf("With brackets: %d\n", (score + coins) * coin_points);
   57  	    printf("Score after a penalty: %d\n", score - 75);
   58  	}
Target 0: (values) stopped.
```

`Coins are worth: 1000`. That is 100 × 10. The expression `coins * coin_points` read the box and found your new value in it.

**39. Now try to change the locked box.**

```
(lldb) expr coin_points = 25
                        ˄
                        ╰─ error: cannot assign to variable 'coin_points' with const-qualified type 'const int &'
note: Expression evaluation in pure C not supported. Ran expression as 'ISO C++'.
note: note: variable 'coin_points' declared const here
```

LLDB refuses, for the same reason the compiler does: `cannot assign to variable 'coin_points'`. The box was declared `const`, and the debugger respects that too. (LLDB checks your expression with its C++ rules, which is why the message mentions C++ and prints the type with an `&`. The meaning is the same.)

Type `kill` to stop the program and `quit` to leave LLDB.

---

## Every step, part 6: watch a box roll over

Start a fresh session with `lldb ./values`.

**40. Set a breakpoint on `values_overflow` and run.**

```
(lldb) breakpoint set --name values_overflow
Breakpoint 1: where = values`values_overflow + 12 at values.c:85:10, address = 0x00000001000008c0
(lldb) run
--- Whole numbers ---
Health: 100
Score: 250
Health after a hit: 65
--- Numbers with a fraction ---
Speed: 4.500000
Speed with two places: 4.50
Pi in a float:  3.141592741012573
Pi in a double: 3.141592653589793
--- Letters ---
Grade: A
Grade as a number: 65
Next grade: B
--- Math ---
Coins are worth: 70
Score plus coins: 320
With brackets: 2570
Score after a penalty: 175
--- Division ---
Coins each: 3
Coins left over: 1
Speed: 3.50
--- Sizes ---
char: 1 byte
int: 4 bytes
float: 4 bytes
double: 8 bytes
health: 4 bytes
Process 33968 launched: '.../values' (arm64)
Process 33968 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000008c0 values`values_overflow at values.c:85:10
   82  	
   83  	void values_overflow(void)
   84  	{
-> 85  	    char small = 127;
    	         ^
   86  	    int big = 2147483647;
   87  	    printf("--- Limits ---\n");
   88  	    printf("Biggest char: %d\n", small);
Target 0: (values) stopped.
```

Six of the seven parts have printed. You are stopped on line 85, at the start of the last function.

**41. Look at the junk, then fill both boxes.**

```
(lldb) frame variable
(char) small = '\0'
(int) big = 2
```

```
(lldb) next
Process 33968 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000008c8 values`values_overflow at values.c:86:9
   83  	void values_overflow(void)
   84  	{
   85  	    char small = 127;
-> 86  	    int big = 2147483647;
    	        ^
   87  	    printf("--- Limits ---\n");
   88  	    printf("Biggest char: %d\n", small);
   89  	    small = small + 1;
Target 0: (values) stopped.
(lldb) next
Process 33968 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000008d0 values`values_overflow at values.c:87:5
   84  	{
   85  	    char small = 127;
   86  	    int big = 2147483647;
-> 87  	    printf("--- Limits ---\n");
    	    ^
   88  	    printf("Biggest char: %d\n", small);
   89  	    small = small + 1;
   90  	    printf("One more: %d\n", small);
Target 0: (values) stopped.
```

```
(lldb) frame variable
(char) small = '\x7f'
(int) big = 2147483647
```

`big` holds the biggest `int`. `small` shows as `'\x7f'`. LLDB shows a `char` as a character, and the value 127 is not a letter, digit or sign, so LLDB writes it as a hexadecimal code instead: `7f`.

**42. Look at `small` three ways.**

```
(lldb) p/d small
(char) 127
(lldb) p/t small
(char) 0b01111111
(lldb) x/1xb &small
0x16fdfe5df: 0x7f
```

As a decimal number: `127`. As bits, with `p/t`: `0b01111111`. As a byte in memory: `0x7f`. They are three ways of writing the same value.

Look at the bits: one `0`, then seven `1`s. Every switch except the first is on. This box is **full**.

```
               +---+---+---+---+---+---+---+---+
     small     | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |   = 127
               +---+---+---+---+---+---+---+---+
```

**43. Look at the bytes of the biggest `int`.**

```
(lldb) x/4xb &big
0x16fdfe5d8: 0xff 0xff 0xff 0x7f
```

The same shape, four bytes wide: every switch is on except the very first one of the last byte. This box is full too.

**44. Run down to the line that adds one, and run it.**

```
(lldb) next
--- Limits ---
Process 33968 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000008dc values`values_overflow at values.c:88:34
   85  	    char small = 127;
   86  	    int big = 2147483647;
   87  	    printf("--- Limits ---\n");
-> 88  	    printf("Biggest char: %d\n", small);
    	                                 ^
   89  	    small = small + 1;
   90  	    printf("One more: %d\n", small);
   91  	    printf("Biggest int: %d\n", big);
Target 0: (values) stopped.
(lldb) next
Biggest char: 127
Process 33968 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000008f8 values`values_overflow at values.c:89:13
   86  	    int big = 2147483647;
   87  	    printf("--- Limits ---\n");
   88  	    printf("Biggest char: %d\n", small);
-> 89  	    small = small + 1;
    	            ^
   90  	    printf("One more: %d\n", small);
   91  	    printf("Biggest int: %d\n", big);
   92  	}
Target 0: (values) stopped.
```

The arrow is on line 89, `small = small + 1;`.

```
(lldb) next
Process 33968 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000904 values`values_overflow at values.c:90:30
   87  	    printf("--- Limits ---\n");
   88  	    printf("Biggest char: %d\n", small);
   89  	    small = small + 1;
-> 90  	    printf("One more: %d\n", small);
    	                             ^
   91  	    printf("Biggest int: %d\n", big);
   92  	}
Target 0: (values) stopped.
```

**45. Look at `small` again.**

```
(lldb) frame variable
(char) small = '\x80'
(int) big = 2147483647
```

```
(lldb) p/d small
(char) -128
(lldb) p/t small
(char) 0b10000000
(lldb) x/1xb &small
0x16fdfe5df: 0x80
```

As a decimal number: `-128`. As bits: `0b10000000`. As a byte: `0x80`.

```
               +---+---+---+---+---+---+---+---+
     before    | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |   = 127
               +---+---+---+---+---+---+---+---+

               +---+---+---+---+---+---+---+---+
     after     | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |   = -128
               +---+---+---+---+---+---+---+---+
```

This is the car's mile counter from Part 6 of the main notebook. Adding one made every `1` roll over to `0`, and the carry landed in the first switch. In a `char`, the first switch is the one that marks a number as negative. So the box went from its biggest value to its smallest in one step.

`big` was not touched. It still holds `2147483647`.

**46. Let the program finish.**

```
(lldb) continue
One more: -128
Biggest int: 2147483647
Process 33968 resuming
Process 33968 exited with status = 0 (0x00000000)
```

`One more: -128`, exactly as the box said. Type `quit` to leave LLDB.

---

## What you saw

| You typed | You saw |
| --------- | ------- |
| `frame variable` at the start of a function | Boxes that exist but hold junk |
| `next`, then `frame variable` | One box at a time getting its value |
| `p health + score` | LLDB working out an expression without changing anything |
| `p sizeof(health)` and `p &health` | How big a box is and where it lives |
| `x/4xb &health` | The 4 bytes inside an `int` box |
| `memory read` on a `float`, two ways | The same bytes read as `4.5` and as `1083179008` |
| `p/d grade` and `x/1xb &grade` | The number 65 behind the letter `A` |
| `expr health = 1` | A value changed while the program was running |
| `expr coin_points = 25` | A `const` box that refuses to change |
| `p/t small`, before and after | A full box rolling over from 127 to -128 |

A variable is not a mystery any more. It is a few bytes at an address. The type says how many bytes there are and how to read them. Everything a program does with a value, it does by reading and writing those bytes.

Clean up before you go:

```
rm -rf values values.dSYM
```

---

Next: [Week 3](../WEEK003/WEEK003.md).
