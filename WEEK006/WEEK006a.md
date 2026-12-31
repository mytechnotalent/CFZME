# Week 6a: Every Line and Every Step in LLDB

This is the second notebook of [Week 6](WEEK006.md), *Many Values, One Name: Arrays*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**. This time you will see an array sitting in memory with its values side by side, read the addresses of its elements, look past its end, prove that a function works on the caller's own array, and watch a loop change that array one element at a time.

---

## The source code

The comment blocks (the file headers and the Doxygen comments) are left out here to keep the listings short. The line numbers on the left are the **real** line numbers in the full files, comments included, so they match what LLDB prints.

### `scores.h`

```c
10  #ifndef SCORES_H
11  #define SCORES_H
12
14  #define SCORES_PASS 80
16  #define SCORES_BONUS 5
18  #define SCORES_PLAYERS 3
20  #define SCORES_ROUNDS 4
21
26  void scores_line(void);
34  void scores_print(const int scores[], int count);
42  int scores_total(const int scores[], int count);
50  int scores_highest(const int scores[], int count);
59  int scores_above(const int scores[], int count, int limit);
68  void scores_add(int scores[], int count, int bonus);
76  void scores_report(const int scores[], int count);
83  void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS]);
84
85  #endif /* SCORES_H */
```

### `scores.c`

```c
10  #include "scores.h"
11
12  #include <stdio.h>
13
14  void scores_line(void)
15  {
16      printf("------------------------------\n");
17  }
18
19  void scores_print(const int scores[], int count)
20  {
21      for (int i = 0; i < count; i++) {
22          printf("scores[%d] = %d\n", i, scores[i]);
23      }
24  }
25
26  int scores_total(const int scores[], int count)
27  {
28      int total = 0;
29      for (int i = 0; i < count; i++) {
30          total += scores[i];
31      }
32      return total;
33  }
34
35  int scores_highest(const int scores[], int count)
36  {
37      int best = scores[0];
38      for (int i = 1; i < count; i++) {
39          if (scores[i] > best) {
40              best = scores[i];
41          }
42      }
43      return best;
44  }
45
46  int scores_above(const int scores[], int count, int limit)
47  {
48      int found = 0;
49      for (int i = 0; i < count; i++) {
50          if (scores[i] > limit) {
51              found++;
52          }
53      }
54      return found;
55  }
56
57  void scores_add(int scores[], int count, int bonus)
58  {
59      for (int i = 0; i < count; i++) {
60          scores[i] += bonus;
61      }
62  }
63
64  void scores_report(const int scores[], int count)
65  {
66      scores_line();
67      scores_print(scores, count);
68      printf("Total:    %d\n", scores_total(scores, count));
69      printf("Highest:  %d\n", scores_highest(scores, count));
70      printf("Above %d: %d\n", SCORES_PASS, scores_above(scores, count, SCORES_PASS));
71  }
72
73  void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS])
74  {
75      scores_line();
76      for (int p = 0; p < SCORES_PLAYERS; p++) {
77          printf("Player %d:", p);
78          for (int r = 0; r < SCORES_ROUNDS; r++) {
79              printf("%4d", grid[p][r]);
80          }
81          printf("  = %d\n", scores_total(grid[p], SCORES_ROUNDS));
82      }
83  }
```

### `main.c`

```c
10  #include "scores.h"
11
16  static void main_rounds(void)
17  {
18      const int rounds[SCORES_PLAYERS][SCORES_ROUNDS] = {
19          { 10, 20, 30, 40 },
20          { 5, 5, 5, 5 },
21          { 0, 50, 0, 50 },
22      };
23      scores_grid(rounds);
24  }
25
30  int main(void)
31  {
32      int scores[] = { 90, 72, 85, 60, 100 };
33      int count = (int)(sizeof(scores) / sizeof(scores[0]));
34      scores_report(scores, count);
35      scores_add(scores, count, SCORES_BONUS);
36      scores_report(scores, count);
37      main_rounds();
38      scores_line();
39      return 0;
40  }
```

---

## Every line in words

### `scores.h`

- **`#ifndef SCORES_H`** If the name `SCORES_H` has not been defined yet, keep reading. If it has, skip to `#endif`.
- **`#define SCORES_H`** Define the name `SCORES_H`, so that a second paste of this header is skipped.
- **`#define SCORES_PASS 80`** From now on, swap the name `SCORES_PASS` for `80`: the pass mark.
- **`#define SCORES_BONUS 5`** Swap the name `SCORES_BONUS` for `5`: the points added to every score.
- **`#define SCORES_PLAYERS 3`** Swap the name `SCORES_PLAYERS` for `3`: the number of rows in the grid.
- **`#define SCORES_ROUNDS 4`** Swap the name `SCORES_ROUNDS` for `4`: the number of columns in the grid.
- **`void scores_line(void);`** Declares a function that takes nothing and hands back nothing.
- **`void scores_print(const int scores[], int count);`** Declares a function that takes an array of `int` it will only read, and the number of elements, and hands back nothing.
- **`int scores_total(const int scores[], int count);`** Declares a function that takes a read-only array and its count and hands back a whole number.
- **`int scores_highest(const int scores[], int count);`** Declares a function with the same parameters that hands back a whole number.
- **`int scores_above(const int scores[], int count, int limit);`** Declares a function that takes a read-only array, its count and a limit, and hands back a whole number.
- **`void scores_add(int scores[], int count, int bonus);`** Declares a function that takes an array it **may change**, its count and a bonus, and hands back nothing.
- **`void scores_report(const int scores[], int count);`** Declares a function that takes a read-only array and its count and hands back nothing.
- **`void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS]);`** Declares a function that takes a read-only grid of 3 rows by 4 columns and hands back nothing.
- **`#endif /* SCORES_H */`** Ends the part that the include guard can skip.

### `scores.c`

- **`#include "scores.h"`** Pastes in this module's own header: the four constants and the eight declarations.
- **`#include <stdio.h>`** Pastes in the system header that declares `printf`.
- **`void scores_line(void)`** Begins the definition of `scores_line`.
- **`printf("------------------------------\n");`** Prints thirty dashes and moves to a new line.
- **`void scores_print(const int scores[], int count)`** Begins the definition of `scores_print`. Its parameters are the array and its count.
- **`for (int i = 0; i < count; i++) {`** Makes `i` and sets it to 0. Keeps looping while `i` is less than `count`. Adds 1 to `i` after each pass.
- **`printf("scores[%d] = %d\n", i, scores[i]);`** Prints the index, then the element at that index.
- **`}`** Ends the loop body. Control goes back up to the step and the test.
- **`int scores_total(const int scores[], int count)`** Begins the definition of `scores_total`.
- **`int total = 0;`** Makes the running sum and starts it at zero.
- **`for (int i = 0; i < count; i++) {`** Walks the array from index 0 to index `count - 1`.
- **`total += scores[i];`** Adds the element at index `i` to the running sum.
- **`return total;`** Ends the function and hands the sum back.
- **`int scores_highest(const int scores[], int count)`** Begins the definition of `scores_highest`.
- **`int best = scores[0];`** Takes the first element as the best so far.
- **`for (int i = 1; i < count; i++) {`** Walks the rest of the array, starting at index 1.
- **`if (scores[i] > best) {`** Asks whether this element is bigger than the best so far.
- **`best = scores[i];`** If it is, makes it the new best.
- **`return best;`** Ends the function and hands the highest value back.
- **`int scores_above(const int scores[], int count, int limit)`** Begins the definition of `scores_above`.
- **`int found = 0;`** Makes a counter and starts it at zero.
- **`for (int i = 0; i < count; i++) {`** Walks the whole array.
- **`if (scores[i] > limit) {`** Asks whether this element is higher than the limit.
- **`found++;`** If it is, adds one to the counter.
- **`return found;`** Ends the function and hands the counter back.
- **`void scores_add(int scores[], int count, int bonus)`** Begins the definition of `scores_add`. Its array has no `const`.
- **`for (int i = 0; i < count; i++) {`** Walks the whole array.
- **`scores[i] += bonus;`** Reads the element at index `i`, adds the bonus, and stores the answer back in the same element of the caller's array.
- **`void scores_report(const int scores[], int count)`** Begins the definition of `scores_report`.
- **`scores_line();`** Prints the dashes.
- **`scores_print(scores, count);`** Passes the array and its count on to `scores_print`, which prints every element.
- **`printf("Total:    %d\n", scores_total(scores, count));`** Calls `scores_total` and prints the sum it hands back.
- **`printf("Highest:  %d\n", scores_highest(scores, count));`** Calls `scores_highest` and prints the value it hands back.
- **`printf("Above %d: %d\n", SCORES_PASS, scores_above(scores, count, SCORES_PASS));`** Prints the pass mark in the label, then calls `scores_above` with the pass mark as the limit and prints the count it hands back.
- **`void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS])`** Begins the definition of `scores_grid`. Its one parameter is the grid.
- **`scores_line();`** Prints the dashes.
- **`for (int p = 0; p < SCORES_PLAYERS; p++) {`** The outer loop: `p` is the row, from 0 to 2.
- **`printf("Player %d:", p);`** Prints the label for this row and stays on the same line.
- **`for (int r = 0; r < SCORES_ROUNDS; r++) {`** The inner loop: `r` is the column, from 0 to 3.
- **`printf("%4d", grid[p][r]);`** Prints the element at row `p`, column `r`, in a space four characters wide.
- **`printf("  = %d\n", scores_total(grid[p], SCORES_ROUNDS));`** Passes row `p`, which is an array of four `int`s, to `scores_total`, prints the sum, and ends the line.

### `main.c`

- **`#include "scores.h"`** Pastes in the constants and declarations, so the compiler knows how each `scores` function is called.
- **`static void main_rounds(void)`** Begins a helper that only this file may call. It takes nothing and hands back nothing.
- **`const int rounds[SCORES_PLAYERS][SCORES_ROUNDS] = {`** Makes a read-only grid of 3 rows by 4 columns and begins its initializer list.
- **`{ 10, 20, 30, 40 },`** Row 0: player 0's four rounds.
- **`{ 5, 5, 5, 5 },`** Row 1: player 1's four rounds.
- **`{ 0, 50, 0, 50 },`** Row 2: player 2's four rounds.
- **`};`** Ends the initializer list and the declaration.
- **`scores_grid(rounds);`** Passes the grid to `scores_grid`, which prints it.
- **`int main(void)`** Begins `main`, the function the computer calls first.
- **`int scores[] = { 90, 72, 85, 60, 100 };`** Makes an array of `int`. The compiler counts five values, so it makes five elements and fills them.
- **`int count = (int)(sizeof(scores) / sizeof(scores[0]));`** Divides the 20 bytes of the whole array by the 4 bytes of one element, turns the answer into an `int`, and stores 5 in `count`.
- **`scores_report(scores, count);`** Prints the five scores, their total, their highest and the number above 80.
- **`scores_add(scores, count, SCORES_BONUS);`** Adds 5 to every element of this array.
- **`scores_report(scores, count);`** Prints the report again, now with the changed scores.
- **`main_rounds();`** Makes the grid and prints it.
- **`scores_line();`** Prints one last line of dashes.
- **`return 0;`** Ends `main` and hands zero back to macOS, which means the program ended well.

### `Makefile`

- **`PROGRAM := scores`** The name of the program to build.
- **`CC := cc`** The compiler to use.
- **`CFLAGS := -std=c17 -Wall -Wextra`** The options for the compiler: the C17 rules, and the warnings turned on.
- **`SOURCES := main.c scores.c`** Every `.c` file of the program.
- **`HEADERS := scores.h`** The header that the `.c` files share.
- **`all: $(PROGRAM)`** Typing `make` builds `scores`.
- **`$(PROGRAM): $(SOURCES) $(HEADERS)`** `scores` must be rebuilt when any of the three files is newer than it.
- **`$(CC) $(CFLAGS) $(SOURCES) -o $@`** The command: compile both `.c` files and link them into `scores`.
- **`clean:`** and **`rm -f $(PROGRAM)`** Typing `make clean` deletes the built program.
- **`.PHONY: all clean`** Says that `all` and `clean` are jobs, not files.

### `build.sh`

- **`#!/bin/bash`** Run this script with `bash`.
- **`set -euo pipefail`** Stop at the first command that fails.
- **`HERE="$(cd "$(dirname "$0")" && pwd)"`** Work out the folder this script lives in.
- **`PROGRAM="scores"`** The name of the program to build.
- **`SOURCES="main.c scores.c"`** Every `.c` file of the program.
- **`cd "$HERE"`** Move into that folder.
- **`cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"`** Compile both `.c` files and link them into `scores`.
- **`echo "Built: $PROGRAM"`** Print a line to say the build worked.

---

## How to open the program in LLDB

LLDB needs extra notes inside the program that tie each piece of machine code back to a line of your source. The `-g` flag tells the compiler to add those notes. From the `WEEK006` folder, build both `.c` files with `-g`:

```
cc -g -std=c17 -Wall -Wextra main.c scores.c -o scores
```

Then open the program in LLDB:

```
lldb ./scores
```

LLDB answers with its prompt, `(lldb)`. Nothing is running yet. LLDB is waiting for you.

Things to know before you start:

- LLDB prints the full path of your program. In the output below, that path is cut short to `...`.
- The process number after the word `Process` will be different on your Mac. So may the long numbers that start with `0x`. Those are **addresses**: places in memory. What matters is not the numbers themselves but how far apart they are.
- The seven parts below were each recorded in a fresh LLDB session, so the breakpoint numbers start again at 1. If you do them all in one session, your numbers will be higher. Type `breakpoint list` to see yours.
- Your program's own output and LLDB's messages share one screen, so a line that the program prints may show up a line earlier or later than it does here.
- Building with `-g` also leaves a folder called `scores.dSYM` next to the program. When you have finished, remove both with `rm -rf scores scores.dSYM`.

---

## The commands you will use

| Command | Short form | What it does |
| ------- | ---------- | ------------ |
| `breakpoint set --name main` | `b main` | Stop when the function `main` starts |
| `breakpoint set --file scores.c --line 30` | `b scores.c:30` | Stop at one line of one file |
| `run` | `r` | Start the program |
| `next` | `n` | Run one line |
| `finish` | | Run to the end of this function and show what it returns |
| `frame variable` | `fr v` | Show the parameters and local variables of this function |
| `frame variable scores` | `fr v scores` | Show one variable. For an array, show every element. |
| `p scores[2]` | | Print one element |
| `p &scores[2]` | | Print the **address** of one element: where it is in memory |
| `p sizeof(scores)` | | Print how many bytes a thing takes up |
| `memory read` | `x` | Show what is in memory at an address |
| `bt` | | Show the call stack |
| `frame select 1` | `f 1` | Look at a function further down the call stack |
| `expr scores[3] = 1000` | | Run a small piece of C, such as a change to an element |
| `continue` | `c` | Run until the next breakpoint, or the end |
| `kill` | | Stop the program |
| `quit` | `q` | Leave LLDB |

Two of these are new this week. The `&` in `p &scores[2]` means "the address of". Week 8 is about that sign. Here you only use it to ask LLDB where an element lives. And `memory read` shows raw memory, which is the closest you can get to seeing the boxes themselves.

---

## Every step, part 1: the array in memory

**1. Set a breakpoint on `main`.**

```
(lldb) breakpoint set --name main
Breakpoint 1: where = scores`main + 40 at main.c:32:9, address = 0x00000001000004d8
```

LLDB will stop at `main.c`, line 32: the line that makes the array.

**2. Run.**

```
(lldb) run
Process 32015 launched: '.../scores' (arm64)
Process 32015 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000004d8 scores`main at main.c:32:9
   29  	 */
   30  	int main(void)
   31  	{
-> 32  	    int scores[] = { 90, 72, 85, 60, 100 };
    	        ^
   33  	    int count = (int)(sizeof(scores) / sizeof(scores[0]));
   34  	    scores_report(scores, count);
   35  	    scores_add(scores, count, SCORES_BONUS);
Target 0: (scores) stopped.
```

The arrow `->` marks the line that will run **next**. Line 32 has not run yet. The array has its memory, but nothing has been put in it.

**3. Look at the array before it is filled.**

```
(lldb) frame variable
(int[5]) scores = ([0] = -129309408, [1] = 1, [2] = 1, [3] = 1, [4] = 93356416)
(int) count = -1736747736
```

Read the first line. `(int[5])` is the type: an array of five `int`. Then come the five elements, each with its index in square brackets. And they are junk: whatever was left in that memory. So is `count`.

> **Watch out:** this is what an array with no initializer looks like for its whole life. Your junk will be different from this junk. Never read an element before it has been given a value.

**4. Run line 32.**

```
(lldb) next
Process 32015 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004f8 scores`main at main.c:33:9
   30  	int main(void)
   31  	{
   32  	    int scores[] = { 90, 72, 85, 60, 100 };
-> 33  	    int count = (int)(sizeof(scores) / sizeof(scores[0]));
    	        ^
   34  	    scores_report(scores, count);
   35  	    scores_add(scores, count, SCORES_BONUS);
   36  	    scores_report(scores, count);
Target 0: (scores) stopped.
```

**5. Look at the array again.**

```
(lldb) frame variable scores
(int[5]) scores = ([0] = 90, [1] = 72, [2] = 85, [3] = 60, [4] = 100)
```

There they are: five values, with the indexes 0 to 4. This is the picture from Part 1 of the main notebook, drawn by the computer. The initializer list has been copied into the five boxes, in order.

**6. Read one element at a time.**

> **Stop and predict:** what will `p scores[2]` print? Count from zero.

```
(lldb) p scores[0]
(int) 90
(lldb) p scores[2]
(int) 85
(lldb) p scores[4]
(int) 100
```

`scores[0]` is the first element, `scores[2]` is the third, and `scores[4]` is the fifth and last.

**7. Ask where the elements are.**

```
(lldb) p &scores[0]
(int *) 0x000000016fdfe5e0
(lldb) p &scores[1]
(int *) 0x000000016fdfe5e4
(lldb) p &scores[2]
(int *) 0x000000016fdfe5e8
```

`&scores[0]` means "the address of element 0". LLDB answers with a number written in hexadecimal. Look only at the last two digits of each: `e0`, `e4`, `e8`. They go up by **4** each time, because one `int` is 4 bytes and the elements sit side by side with nothing between them.

| Element | Address ends in | Steps from the start |
| ------- | --------------- | -------------------- |
| `scores[0]` | `e0` | 0 bytes |
| `scores[1]` | `e4` | 4 bytes |
| `scores[2]` | `e8` | 8 bytes |

This is the sum from Part 3 of the main notebook: start + index × 4.

**8. Read the memory itself.**

```
(lldb) memory read --size 4 --format d --count 5 &scores
0x16fdfe5e0: 90
0x16fdfe5e4: 72
0x16fdfe5e8: 85
0x16fdfe5ec: 60
0x16fdfe5f0: 100
```

This command says: starting at the address of `scores`, read 5 values (`--count 5`), each 4 bytes in size (`--size 4`), and show them as ordinary numbers (`--format d`, for decimal). On the left is the address of each one. On the right is what is stored there.

Five addresses, 4 apart, holding 90, 72, 85, 60 and 100. This is the array, and there is nothing else to it. There is no hidden list of indexes and no stored length. There are only five numbers in a row.

**9. Look deeper: the bytes.**

```
(lldb) memory read --count 20 &scores
0x16fdfe5e0: 5a 00 00 00 48 00 00 00 55 00 00 00 3c 00 00 00  Z...H...U...<...
0x16fdfe5f0: 64 00 00 00                                      d...
```

Without `--size` and `--format`, LLDB shows the 20 bytes one at a time, in hexadecimal. Each `int` is four of them. The first four are `5a 00 00 00`. In hexadecimal, `5a` is 90. Then `48` is 72, `55` is 85, `3c` is 60 and `64` is 100. Your five scores, 4 bytes each, 20 bytes in all. (The letters on the right are LLDB showing each byte as a character, where it can: 90 happens to be the code for `Z`.)

**10. Ask for the sizes.**

```
(lldb) p sizeof(scores)
(unsigned long) 20
(lldb) p sizeof(scores[0])
(unsigned long) 4
(lldb) p sizeof(scores) / sizeof(scores[0])
(unsigned long) 5
```

The whole array is 20 bytes. One element is 4 bytes. 20 ÷ 4 is 5 elements. `unsigned long` is how LLDB names the `size_t` type that `sizeof` answers with.

**11. Run line 33 and look at `count`.**

```
(lldb) next
Process 32015 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004fc scores`main at main.c:34:27
   31  	{
   32  	    int scores[] = { 90, 72, 85, 60, 100 };
   33  	    int count = (int)(sizeof(scores) / sizeof(scores[0]));
-> 34  	    scores_report(scores, count);
    	                          ^
   35  	    scores_add(scores, count, SCORES_BONUS);
   36  	    scores_report(scores, count);
   37  	    main_rounds();
Target 0: (scores) stopped.
```

```
(lldb) frame variable
(int[5]) scores = ([0] = 90, [1] = 72, [2] = 85, [3] = 60, [4] = 100)
(int) count = 5
```

`count` is 5. The program has worked the number of elements out for itself, with the very sum you just typed.

**12. Stop the program.**

```
(lldb) kill
Process 32015 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 2: past the end

The array has five elements. What is at index 5? LLDB will go and look, just as C does.

**13. Stop on line 34 of `main.c`.** This is the first line after the array and its count are ready.

```
(lldb) breakpoint set --file main.c --line 34
Breakpoint 1: where = scores`main + 76 at main.c:34:27, address = 0x00000001000004fc
```

```
(lldb) run
Process 36185 launched: '.../scores' (arm64)
Process 36185 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000004fc scores`main at main.c:34:27
   31  	{
   32  	    int scores[] = { 90, 72, 85, 60, 100 };
   33  	    int count = (int)(sizeof(scores) / sizeof(scores[0]));
-> 34  	    scores_report(scores, count);
    	                          ^
   35  	    scores_add(scores, count, SCORES_BONUS);
   36  	    scores_report(scores, count);
   37  	    main_rounds();
Target 0: (scores) stopped.
```

**14. Ask for the element that is not there.**

```
(lldb) p scores[5]
(int) 2
```

LLDB did not refuse. It did the sum, start + 5 × 4, went to that address, and read the 4 bytes it found. On this run they held 2. That 2 is not a score. Nobody put it there on purpose. It is the same stray 2 that showed up as `scores[5] = 2` in Experiment 2 of the main notebook.

**15. Read eight values where there are only five.**

```
(lldb) memory read --size 4 --format d --count 8 &scores
0x16fdfe5e0: 90
0x16fdfe5e4: 72
0x16fdfe5e8: 85
0x16fdfe5ec: 60
0x16fdfe5f0: 100
0x16fdfe5f4: 2
0x16fdfe5f8: -2075983720
0x16fdfe5fc: 1921761238
```

The first five lines are the array. The last three are whatever comes next in memory. The 2 is there at the address ending `f4`. The two numbers after it are the guard value from Experiment 4 of the main notebook, the one the program checks before `main` returns. They change on every run, so yours will be different.

```
   0x16fdfe5e0   90  \
   0x16fdfe5e4   72   |
   0x16fdfe5e8   85   |  the array: yours
   0x16fdfe5ec   60   |
   0x16fdfe5f0  100  /
   0x16fdfe5f4    2  \
   0x16fdfe5f8    ?   |  NOT the array: not yours
   0x16fdfe5fc    ?  /
```

Memory does not stop where your array stops. Nothing marks the end. The only thing that keeps a loop inside the array is the count that you pass with it.

**16. Try an index below zero.**

```
(lldb) p scores[-1]
(int) 0
```

A negative index goes the other way: 4 bytes **before** the start of the array. Something was there too. It is out of bounds in the other direction, and it is just as wrong.

**17. Stop the program.**

```
(lldb) kill
Process 36185 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 3: the function gets the real array

The main notebook said that a function is handed the caller's own array, not a copy. Here is the proof.

**18. Stop inside `scores_total`.**

```
(lldb) breakpoint set --name scores_total
Breakpoint 1: where = scores`scores_total + 12 at scores.c:28:9, address = 0x0000000100000664
```

```
(lldb) run
------------------------------
scores[0] = 90
scores[1] = 72
scores[2] = 85
scores[3] = 60
scores[4] = 100
Process 32037 launched: '.../scores' (arm64)
Process 32037 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000664 scores`scores_total(scores=0x000000016fdfe5e0, count=5) at scores.c:28:9
   25  	
   26  	int scores_total(const int scores[], int count)
   27  	{
-> 28  	    int total = 0;
    	        ^
   29  	    for (int i = 0; i < count; i++) {
   30  	        total += scores[i];
   31  	    }
Target 0: (scores) stopped.
```

The program ran until `scores_total` was called. The dashes and the five scores are already printed. Read the `frame #0` line: `scores_total(scores=0x000000016fdfe5e0, count=5)`.

**19. Look at the parameters.**

```
(lldb) frame variable
(const int *) scores = 0x000000016fdfe5e0
(int) count = 5
(int) total = 1876944304
```

Compare this with step 5. In `main`, `scores` was shown as `(int[5])` with five values. Here, inside the function, `scores` is shown as a single number: `0x000000016fdfe5e0`.

That number is an address. It is the address of `main`'s element 0, the one you saw in step 7. The function was not given five `int`s. It was given the place where they start. (The type LLDB prints, `const int *`, is the pointer type that Week 8 explains. `const int scores[]` in a parameter list is another way of writing it.)

`count` is 5, copied in the ordinary way. `total` is junk, because line 28 has not run yet.

**20. Use the array through the parameter.**

```
(lldb) p scores[2]
(const int) 85
```

```
(lldb) memory read --size 4 --format d --count 5 scores
0x16fdfe5e0: 90
0x16fdfe5e4: 72
0x16fdfe5e8: 85
0x16fdfe5ec: 60
0x16fdfe5f0: 100
```

Even though `scores` is only an address here, `scores[2]` works exactly as before: start + 2 × 4. And reading memory at that address shows the five scores, at the very same addresses as in step 8.

**21. Compare with the array in `main`.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x0000000100000664 scores`scores_total(scores=0x000000016fdfe5e0, count=5) at scores.c:28:9
     frame #1: 0x0000000100000850 scores`scores_report(scores=0x000000016fdfe5e0, count=5) at scores.c:68:30
     frame #2: 0x0000000100000504 scores`main at main.c:34:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

The call stack: `main` called `scores_report`, which called `scores_total`. Now move your view to `main`, which is frame 2, and ask for the address of its element 0:

```
(lldb) frame select 2
frame #2: 0x0000000100000504 scores`main at main.c:34:5
   31  	{
   32  	    int scores[] = { 90, 72, 85, 60, 100 };
   33  	    int count = (int)(sizeof(scores) / sizeof(scores[0]));
-> 34  	    scores_report(scores, count);
    	    ^
   35  	    scores_add(scores, count, SCORES_BONUS);
   36  	    scores_report(scores, count);
   37  	    main_rounds();
```

```
(lldb) p &scores[0]
(int *) 0x000000016fdfe5e0
```

`0x000000016fdfe5e0`. It is the same number that the parameter holds in step 19. There is **one** array. `main` owns it, and `scores_total` has been told where it is. Look back at the `bt` output: `scores_report` was handed that same address too, and passed it on.

Go back to the function that is running:

```
(lldb) frame select 0
frame #0: 0x0000000100000664 scores`scores_total(scores=0x000000016fdfe5e0, count=5) at scores.c:28:9
   25  	
   26  	int scores_total(const int scores[], int count)
   27  	{
-> 28  	    int total = 0;
    	        ^
   29  	    for (int i = 0; i < count; i++) {
   30  	        total += scores[i];
   31  	    }
```

**22. Notice what the function cannot know.** The parameter is one address. There is no length in it anywhere. That is why `count` has to be passed alongside, and why `sizeof` gives the wrong answer in here.

**23. Watch the total grow.** Set a second breakpoint on line 30, the line inside the loop, and continue.

```
(lldb) breakpoint set --file scores.c --line 30
Breakpoint 2: where = scores`scores_total + 44 at scores.c:30:18, address = 0x0000000100000684
```

```
(lldb) continue
Process 32037 resuming
Process 32037 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100000684 scores`scores_total(scores=0x000000016fdfe5e0, count=5) at scores.c:30:18
   27  	{
   28  	    int total = 0;
   29  	    for (int i = 0; i < count; i++) {
-> 30  	        total += scores[i];
    	                 ^
   31  	    }
   32  	    return total;
   33  	}
Target 0: (scores) stopped.
```

```
(lldb) frame variable total i
(int) total = 0
(int) i = 0
```

Stopped on line 30, which has not run yet. `i` is 0 and `total` is 0.

> **Stop and predict:** the next two stops are at the same line. What will `total` and `i` be each time?

```
(lldb) continue
Process 32037 resuming
Process 32037 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100000684 scores`scores_total(scores=0x000000016fdfe5e0, count=5) at scores.c:30:18
   27  	{
   28  	    int total = 0;
   29  	    for (int i = 0; i < count; i++) {
-> 30  	        total += scores[i];
    	                 ^
   31  	    }
   32  	    return total;
   33  	}
Target 0: (scores) stopped.
```

```
(lldb) frame variable total i
(int) total = 90
(int) i = 1
```

`i` is 1 and `total` is 90. The first pass added `scores[0]`.

```
(lldb) continue
Process 32037 resuming
Process 32037 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100000684 scores`scores_total(scores=0x000000016fdfe5e0, count=5) at scores.c:30:18
   27  	{
   28  	    int total = 0;
   29  	    for (int i = 0; i < count; i++) {
-> 30  	        total += scores[i];
    	                 ^
   31  	    }
   32  	    return total;
   33  	}
Target 0: (scores) stopped.
```

```
(lldb) frame variable total i
(int) total = 162
(int) i = 2
```

`i` is 2 and `total` is 162, which is 90 + 72. Each pass, the index moves on by one and the accumulator takes in one more element. Compare these numbers with the table for Pattern 1 in Part 4 of the main notebook.

**24. Let the loop finish and catch the answer.** Remove the breakpoint in the loop first, or `finish` will stop there again.

```
(lldb) breakpoint delete 2
1 breakpoints deleted; 0 breakpoint locations disabled.
```

```
(lldb) finish
Process 32037 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $1 = 407

       frame #0: 0x0000000100000850 scores`scores_report(scores=0x000000016fdfe5e0, count=5) at scores.c:68:5
   65  	{
   66  	    scores_line();
   67  	    scores_print(scores, count);
-> 68  	    printf("Total:    %d\n", scores_total(scores, count));
    	    ^
   69  	    printf("Highest:  %d\n", scores_highest(scores, count));
   70  	    printf("Above %d: %d\n", SCORES_PASS, scores_above(scores, count, SCORES_PASS));
   71  	}
Target 0: (scores) stopped.
```

`Return value: (int) $1 = 407`. The total of the five scores, caught on its way back to `scores_report`, which is about to print it on line 68.

**25. Stop the program.**

```
(lldb) kill
Process 32037 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 4: a function changes the caller's array

`scores_total` only read the array. `scores_add` writes to it. Watch `main`'s array change while `main` is not even running.

**26. Stop inside `scores_add`.**

```
(lldb) breakpoint set --name scores_add
Breakpoint 1: where = scores`scores_add + 16 at scores.c:59:14, address = 0x00000001000007d0
```

```
(lldb) run
------------------------------
scores[0] = 90
scores[1] = 72
scores[2] = 85
scores[3] = 60
scores[4] = 100
Total:    407
Highest:  100
Above 80: 3
Process 32047 launched: '.../scores' (arm64)
Process 32047 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000007d0 scores`scores_add(scores=0x000000016fdfe5e0, count=5, bonus=5) at scores.c:59:14
   56  	
   57  	void scores_add(int scores[], int count, int bonus)
   58  	{
-> 59  	    for (int i = 0; i < count; i++) {
    	             ^
   60  	        scores[i] += bonus;
   61  	    }
   62  	}
Target 0: (scores) stopped.
```

The whole first report has been printed. The program is stopped on line 59, at the start of the loop in `scores_add`.

**27. Look at the parameters.**

```
(lldb) frame variable
(int *) scores = 0x000000016fdfe5e0
(int) count = 5
(int) bonus = 5
(int) i = 1
```

`scores` holds the same address as before: `main`'s array. This time its type is `int *`, with no `const`, because this function is allowed to write. `bonus` is 5. (`i` shows a leftover value, because the loop has not set it to 0 yet.)

**28. Look at `main`'s array before anything changes.**

```
(lldb) frame select 1
frame #1: 0x0000000100000514 scores`main at main.c:35:5
   32  	    int scores[] = { 90, 72, 85, 60, 100 };
   33  	    int count = (int)(sizeof(scores) / sizeof(scores[0]));
   34  	    scores_report(scores, count);
-> 35  	    scores_add(scores, count, SCORES_BONUS);
    	    ^
   36  	    scores_report(scores, count);
   37  	    main_rounds();
   38  	    scores_line();
```

```
(lldb) frame variable scores
(int[5]) scores = ([0] = 90, [1] = 72, [2] = 85, [3] = 60, [4] = 100)
```

`frame select 1` moved your view to `main`, which is waiting on line 35. Its array still holds the five values that were typed in.

```
(lldb) frame select 0
frame #0: 0x00000001000007d0 scores`scores_add(scores=0x000000016fdfe5e0, count=5, bonus=5) at scores.c:59:14
   56  	
   57  	void scores_add(int scores[], int count, int bonus)
   58  	{
-> 59  	    for (int i = 0; i < count; i++) {
    	             ^
   60  	        scores[i] += bonus;
   61  	    }
   62  	}
```

**29. Run exactly one pass of the loop.**

```
(lldb) next
Process 32047 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000007ec scores`scores_add(scores=0x000000016fdfe5e0, count=5, bonus=5) at scores.c:60:22
   57  	void scores_add(int scores[], int count, int bonus)
   58  	{
   59  	    for (int i = 0; i < count; i++) {
-> 60  	        scores[i] += bonus;
    	                     ^
   61  	    }
   62  	}
   63  	
Target 0: (scores) stopped.
```

```
(lldb) next
Process 32047 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000804 scores`scores_add(scores=0x000000016fdfe5e0, count=5, bonus=5) at scores.c:61:5
   58  	{
   59  	    for (int i = 0; i < count; i++) {
   60  	        scores[i] += bonus;
-> 61  	    }
    	    ^
   62  	}
   63  	
   64  	void scores_report(const int scores[], int count)
Target 0: (scores) stopped.
```

```
(lldb) next
Process 32047 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000808 scores`scores_add(scores=0x000000016fdfe5e0, count=5, bonus=5) at scores.c:59:33
   56  	
   57  	void scores_add(int scores[], int count, int bonus)
   58  	{
-> 59  	    for (int i = 0; i < count; i++) {
    	                                ^
   60  	        scores[i] += bonus;
   61  	    }
   62  	}
Target 0: (scores) stopped.
```

Three `next` commands: onto line 60, through it to the closing brace on line 61, and back up to line 59. The line `scores[i] += bonus;` has now run once, with `i` at 0.

**30. Look at `main`'s array again.**

> **Stop and predict:** `main` has not run a single line since step 28. Will its array be the same?

```
(lldb) frame select 1
frame #1: 0x0000000100000514 scores`main at main.c:35:5
   32  	    int scores[] = { 90, 72, 85, 60, 100 };
   33  	    int count = (int)(sizeof(scores) / sizeof(scores[0]));
   34  	    scores_report(scores, count);
-> 35  	    scores_add(scores, count, SCORES_BONUS);
    	    ^
   36  	    scores_report(scores, count);
   37  	    main_rounds();
   38  	    scores_line();
```

```
(lldb) frame variable scores
(int[5]) scores = ([0] = 95, [1] = 72, [2] = 85, [3] = 60, [4] = 100)
```

`[0] = 95`. Element 0 of `main`'s array went from 90 to 95, and the other four are still as they were. `main` did nothing. The line that changed it is in `scores_add`, in another file. This is the picture labeled "Moment 2" in Part 12 of the main notebook.

A function that is handed an array can change the caller's data. That is what `const` protects against in every function that should only look.

```
(lldb) frame select 0
frame #0: 0x0000000100000808 scores`scores_add(scores=0x000000016fdfe5e0, count=5, bonus=5) at scores.c:59:33
   56  	
   57  	void scores_add(int scores[], int count, int bonus)
   58  	{
-> 59  	    for (int i = 0; i < count; i++) {
    	                                ^
   60  	        scores[i] += bonus;
   61  	    }
   62  	}
```

**31. Let `scores_add` finish.**

```
(lldb) finish
Process 32047 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x0000000100000514 scores`main at main.c:35:5
   32  	    int scores[] = { 90, 72, 85, 60, 100 };
   33  	    int count = (int)(sizeof(scores) / sizeof(scores[0]));
   34  	    scores_report(scores, count);
-> 35  	    scores_add(scores, count, SCORES_BONUS);
    	    ^
   36  	    scores_report(scores, count);
   37  	    main_rounds();
   38  	    scores_line();
Target 0: (scores) stopped.
```

There is no `Return value` line, because `scores_add` is `void`. You are back in `main`.

**32. Look at the array one last time.**

```
(lldb) frame variable scores
(int[5]) scores = ([0] = 95, [1] = 77, [2] = 90, [3] = 65, [4] = 105)
```

Every element is 5 higher. The function handed nothing back, and it did not need to. Its result is in the array.

**33. Stop the program.**

```
(lldb) kill
Process 32047 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 5: catch the new best

A breakpoint on a line inside an `if` stops only when the `if` is true. Use that to catch the moment `scores_highest` finds a bigger score.

**34. Stop on line 40 of `scores.c`.** This is the line `best = scores[i];`.

> **Stop and predict:** the scores are 90, 72, 85, 60 and 100, and `best` starts as 90. On which pass will this line run? What will `i` be?

```
(lldb) breakpoint set --file scores.c --line 40
Breakpoint 1: where = scores`scores_highest + 84 at scores.c:40:20, address = 0x0000000100000710
```

```
(lldb) run
------------------------------
scores[0] = 90
scores[1] = 72
scores[2] = 85
scores[3] = 60
scores[4] = 100
Total:    407
Process 32058 launched: '.../scores' (arm64)
Process 32058 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000710 scores`scores_highest(scores=0x000000016fdfe5e0, count=5) at scores.c:40:20
   37  	    int best = scores[0];
   38  	    for (int i = 1; i < count; i++) {
   39  	        if (scores[i] > best) {
-> 40  	            best = scores[i];
    	                   ^
   41  	        }
   42  	    }
   43  	    return best;
Target 0: (scores) stopped.
```

**35. Look at the variables.**

```
(lldb) frame variable
(const int *) scores = 0x000000016fdfe5e0
(int) count = 5
(int) best = 90
(int) i = 4
```

`i` is 4 and `best` is still 90. The loop went through indexes 1, 2 and 3 (72, 85 and 60) without stopping here once, because none of them is bigger than 90. Only at index 4, where the score is 100, was the `if` true. Line 40 is about to store that 100 in `best`.

**36. Continue to the next time it happens.**

```
(lldb) continue
Highest:  100
Above 80: 3
------------------------------
scores[0] = 95
scores[1] = 77
scores[2] = 90
scores[3] = 65
scores[4] = 105
Total:    432
Process 32058 resuming
Process 32058 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000710 scores`scores_highest(scores=0x000000016fdfe5e0, count=5) at scores.c:40:20
   37  	    int best = scores[0];
   38  	    for (int i = 1; i < count; i++) {
   39  	        if (scores[i] > best) {
-> 40  	            best = scores[i];
    	                   ^
   41  	        }
   42  	    }
   43  	    return best;
Target 0: (scores) stopped.
```

```
(lldb) frame variable
(const int *) scores = 0x000000016fdfe5e0
(int) count = 5
(int) best = 95
(int) i = 4
```

The first report finished with `Highest:  100`. Then `scores_add` ran, and the second report began. The program has stopped on line 40 again, in the second call to `scores_highest`. Now `best` is 95 (the new `scores[0]`), and again `i` is 4, where the score is now 105.

In eight passes of this loop, across two calls, the line ran twice. In an array that was sorted from lowest to highest, it would run on every pass.

**37. Stop the program.**

```
(lldb) kill
Process 32058 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 6: the grid in memory

**38. Stop inside `scores_grid`.**

```
(lldb) breakpoint set --name scores_grid
Breakpoint 1: where = scores`scores_grid + 16 at scores.c:75:5, address = 0x00000001000008d8
```

```
(lldb) run
------------------------------
scores[0] = 90
scores[1] = 72
scores[2] = 85
scores[3] = 60
scores[4] = 100
Total:    407
Highest:  100
Above 80: 3
------------------------------
scores[0] = 95
scores[1] = 77
scores[2] = 90
scores[3] = 65
scores[4] = 105
Total:    432
Highest:  105
Above 80: 3
Process 32070 launched: '.../scores' (arm64)
Process 32070 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000008d8 scores`scores_grid(grid=0x000000016fdfe578) at scores.c:75:5
   72  	
   73  	void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS])
   74  	{
-> 75  	    scores_line();
    	    ^
   76  	    for (int p = 0; p < SCORES_PLAYERS; p++) {
   77  	        printf("Player %d:", p);
   78  	        for (int r = 0; r < SCORES_ROUNDS; r++) {
Target 0: (scores) stopped.
```

Both reports have been printed. The program is stopped at the top of `scores_grid`.

**39. Look at the parameter.**

```
(lldb) frame variable
(const int (*)[4]) grid = 0x000000016fdfe578
```

Once more, the function has been given an address and not a copy. (The type, `const int (*)[4]`, says "the place where rows of 4 `int`s start". This is why the function has to be told the number of columns.)

**40. Look at the grid in the function that made it.** `main_rounds` is frame 1.

```
(lldb) frame select 1
frame #1: 0x0000000100000594 scores`main_rounds at main.c:23:5
   20  	        { 5, 5, 5, 5 },
   21  	        { 0, 50, 0, 50 },
   22  	    };
-> 23  	    scores_grid(rounds);
    	    ^
   24  	}
   25  	
   26  	/**
```

```
(lldb) frame variable rounds
(const int[3][4]) rounds = {
  [0] = ([0] = 10, [1] = 20, [2] = 30, [3] = 40)
  [1] = ([0] = 5, [1] = 5, [2] = 5, [3] = 5)
  [2] = ([0] = 0, [1] = 50, [2] = 0, [3] = 50)
}
```

The type is `const int[3][4]`: 3 rows of 4. LLDB shows it as three rows, each with its own indexes 0 to 3. It is an array of arrays.

**41. Read one element, then one whole row.**

```
(lldb) p rounds[2][1]
(const int) 50
```

```
(lldb) p rounds[1]
(const int[4])  ([0] = 5, [1] = 5, [2] = 5, [3] = 5)
```

`rounds[2][1]` is row 2, column 1: 50. `rounds[1]`, with only one index, is the whole of row 1, and its type is `const int[4]`: an array of four `int`s. This is what `scores_grid` passes to `scores_total` on line 81.

**42. Ask for the size.**

```
(lldb) p sizeof(rounds)
(unsigned long) 48
```

48 bytes: 12 `int`s of 4 bytes each.

**43. Read the memory.**

```
(lldb) memory read --size 4 --format d --count 12 &rounds
0x16fdfe578: 10
0x16fdfe57c: 20
0x16fdfe580: 30
0x16fdfe584: 40
0x16fdfe588: 5
0x16fdfe58c: 5
0x16fdfe590: 5
0x16fdfe594: 5
0x16fdfe598: 0
0x16fdfe59c: 50
0x16fdfe5a0: 0
0x16fdfe5a4: 50
```

Twelve numbers in one straight line. There are no rows here and no columns. There is row 0 (10, 20, 30, 40), then at once row 1 (5, 5, 5, 5), then row 2 (0, 50, 0, 50). The "grid" is an idea that C keeps for you. In memory it is one long row, as the drawing in Part 8 of the main notebook showed.

**44. See where one row ends and the next begins.**

```
(lldb) p &rounds[0][0]
(const int *) 0x000000016fdfe578
(lldb) p &rounds[0][3]
(const int *) 0x000000016fdfe584
(lldb) p &rounds[1][0]
(const int *) 0x000000016fdfe588
```

The last element of row 0, `rounds[0][3]`, is at the address ending `84`. The first element of row 1, `rounds[1][0]`, is at `88`: the very next `int`. Nothing lies between the rows.

**45. Read the grid through the parameter.**

```
(lldb) frame select 0
frame #0: 0x00000001000008d8 scores`scores_grid(grid=0x000000016fdfe578) at scores.c:75:5
   72  	
   73  	void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS])
   74  	{
-> 75  	    scores_line();
    	    ^
   76  	    for (int p = 0; p < SCORES_PLAYERS; p++) {
   77  	        printf("Player %d:", p);
   78  	        for (int r = 0; r < SCORES_ROUNDS; r++) {
```

```
(lldb) p grid[2][1]
(const int) 50
```

Back in `scores_grid`, `grid[2][1]` gives the same 50. It is the same memory, reached through the address that was passed in.

**46. Stop the program.**

```
(lldb) kill
Process 32070 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 7: change an element while it runs

**47. Stop on line 34 of `main.c` and change one score.**

```
(lldb) breakpoint set --file main.c --line 34
Breakpoint 1: where = scores`main + 76 at main.c:34:27, address = 0x00000001000004fc
```

```
(lldb) run
Process 32076 launched: '.../scores' (arm64)
Process 32076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000004fc scores`main at main.c:34:27
   31  	{
   32  	    int scores[] = { 90, 72, 85, 60, 100 };
   33  	    int count = (int)(sizeof(scores) / sizeof(scores[0]));
-> 34  	    scores_report(scores, count);
    	                          ^
   35  	    scores_add(scores, count, SCORES_BONUS);
   36  	    scores_report(scores, count);
   37  	    main_rounds();
Target 0: (scores) stopped.
```

```
(lldb) expr scores[3] = 1000
(int) $0 = 1000
```

`expr` runs a small piece of C. This one stores 1000 in element 3, the box that held 60. (`$0` is a name LLDB gives the result so that you can use it again.)

```
(lldb) frame variable scores
(int[5]) scores = ([0] = 90, [1] = 72, [2] = 85, [3] = 1000, [4] = 100)
```

Only `[3]` changed.

> **Stop and predict:** the first report is about to run. What will it print for the total, the highest and the count above 80? What will `scores[3]` be in the second report?

**48. Remove the breakpoint and let the program run to the end.**

```
(lldb) breakpoint delete 1
1 breakpoints deleted; 0 breakpoint locations disabled.
```

```
(lldb) continue
------------------------------
scores[0] = 90
scores[1] = 72
scores[2] = 85
scores[3] = 1000
scores[4] = 100
Total:    1347
Highest:  1000
Above 80: 4
------------------------------
scores[0] = 95
scores[1] = 77
scores[2] = 90
scores[3] = 1005
scores[4] = 105
Total:    1372
Highest:  1005
Above 80: 4
------------------------------
Player 0:  10  20  30  40  = 100
Player 1:   5   5   5   5  = 20
Player 2:   0  50   0  50  = 100
------------------------------
Process 32076 resuming
Process 32076 exited with status = 0 (0x00000000)
```

The total is 1347, which is 407 − 60 + 1000. The highest is 1000. The count above 80 went from 3 to 4. And in the second report `scores[3]` is 1005, because `scores_add` added its bonus to your number too. You changed one box in memory, and every function that walked the array saw the new value, because they all walk the same array.

`exited with status = 0` is the `0` from `return 0;` in `main`.

Leave LLDB:

```
(lldb) quit
```

---

## What you saw

| You typed | You saw |
| --------- | ------- |
| `frame variable scores` before line 32 | An array holds junk until it is filled |
| `frame variable scores` after line 32 | Five elements, indexed 0 to 4 |
| `p &scores[0]`, `p &scores[1]` | Addresses 4 bytes apart: the elements sit side by side |
| `memory read` | The array is nothing but its values in a row |
| `p scores[5]` | C will read past the end and hand you whatever is there |
| `frame variable` in `scores_total` | The parameter is the address of `main`'s array, not a copy |
| `frame select 1` inside `scores_add` | The caller's array changing while the caller waits |
| `memory read` on the grid | A 2D array is one long row in memory |
| `expr scores[3] = 1000` | One changed element, seen by every function |

An array is a row of values in memory and nothing more. The name tells the computer where the row starts. The index tells it how far along to go. The count, which only you keep track of, tells your loops where to stop.

Clean up before you go:

```
rm -rf scores scores.dSYM
```

---

Next: [Week 7](../WEEK007/WEEK007.md).
