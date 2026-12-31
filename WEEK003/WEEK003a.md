# Week 3a: Every Line and Every Step in LLDB

This is the second notebook of [Week 3](WEEK003.md), *Your Own Functions: Define Once, Call Many Times*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**. This time you will **step into** your own functions, watch an argument become a parameter, see the call stack with your own eyes, and catch a return value on its way back.

---

## The source code

The comment blocks (the file headers and the Doxygen comments) are left out here to keep the listings short. The line numbers on the left are the **real** line numbers in the full files, comments included, so they match what LLDB prints.

### `greet.h`

```c
10  #ifndef GREET_H
11  #define GREET_H
12
14  #define GREET_COIN_POINTS 10
15
20  void greet_line(void);
27  void greet_hello(const char *name);
34  int greet_bonus(int coins);
42  int greet_total(int points, int coins);
50  void greet_score(const char *name, int total);
59  void greet_player(const char *name, int points, int coins);
60
61  #endif /* GREET_H */
```

### `greet.c`

```c
10  #include "greet.h"
11
12  #include <stdio.h>
13
14  void greet_line(void)
15  {
16      printf("------------------------------\n");
17  }
18
19  void greet_hello(const char *name)
20  {
21      printf("Hello, %s! Welcome to C.\n", name);
22  }
23
24  int greet_bonus(int coins)
25  {
26      return coins * GREET_COIN_POINTS;
27  }
28
29  int greet_total(int points, int coins)
30  {
31      int bonus = greet_bonus(coins);
32      return points + bonus;
33  }
34
35  void greet_score(const char *name, int total)
36  {
37      printf("Score for %s: %d\n", name, total);
38  }
39
40  void greet_player(const char *name, int points, int coins)
41  {
42      int total = greet_total(points, coins);
43      greet_line();
44      greet_hello(name);
45      greet_score(name, total);
46  }
```

### `main.c`

```c
10  #include "greet.h"
11
16  int main(void)
17  {
18      greet_player("Ada", 120, 3);
19      greet_player("Linus", 80, 5);
20      greet_player("Grace", 200, 0);
21      greet_line();
22      return 0;
23  }
```

---

## Every line in words

### `greet.h`

- **`#ifndef GREET_H`** If the name `GREET_H` has not been defined yet, keep reading. If it has, skip to `#endif`.
- **`#define GREET_H`** Define the name `GREET_H`, so that a second paste of this header is skipped.
- **`#define GREET_COIN_POINTS 10`** From now on, swap the name `GREET_COIN_POINTS` for the number `10`.
- **`void greet_line(void);`** Declares a function that takes nothing and hands back nothing.
- **`void greet_hello(const char *name);`** Declares a function that takes one piece of text and hands back nothing.
- **`int greet_bonus(int coins);`** Declares a function that takes one whole number and hands back a whole number.
- **`int greet_total(int points, int coins);`** Declares a function that takes two whole numbers and hands back a whole number.
- **`void greet_score(const char *name, int total);`** Declares a function that takes a piece of text and a whole number and hands back nothing.
- **`void greet_player(const char *name, int points, int coins);`** Declares a function that takes a piece of text and two whole numbers and hands back nothing.
- **`#endif /* GREET_H */`** Ends the part that the include guard can skip.

### `greet.c`

- **`#include "greet.h"`** Pastes in this module's own header: the constant and the six declarations.
- **`#include <stdio.h>`** Pastes in the system header that declares `printf`.
- **`void greet_line(void)`** Begins the definition of `greet_line`.
- **`{`** Begins its body.
- **`printf("------------------------------\n");`** Prints thirty dashes and moves to a new line.
- **`}`** Ends the body. Control goes back to the caller.
- **`void greet_hello(const char *name)`** Begins the definition of `greet_hello`. Its one parameter is `name`.
- **`printf("Hello, %s! Welcome to C.\n", name);`** Prints the greeting, with the text in `name` where the `%s` is.
- **`int greet_bonus(int coins)`** Begins the definition of `greet_bonus`. Its one parameter is `coins`.
- **`return coins * GREET_COIN_POINTS;`** Multiplies `coins` by 10, ends the function, and hands the answer back.
- **`int greet_total(int points, int coins)`** Begins the definition of `greet_total`. Its parameters are `points` and `coins`.
- **`int bonus = greet_bonus(coins);`** Calls `greet_bonus` with this function's `coins` and stores the answer in the local variable `bonus`.
- **`return points + bonus;`** Adds the two numbers, ends the function, and hands the sum back.
- **`void greet_score(const char *name, int total)`** Begins the definition of `greet_score`. Its parameters are `name` and `total`.
- **`printf("Score for %s: %d\n", name, total);`** Prints the score line: `name` goes where the `%s` is, and `total` goes where the `%d` is.
- **`void greet_player(const char *name, int points, int coins)`** Begins the definition of `greet_player`. It has three parameters.
- **`int total = greet_total(points, coins);`** Calls `greet_total` and stores the answer in the local variable `total`.
- **`greet_line();`** Calls `greet_line` to print the dashes.
- **`greet_hello(name);`** Calls `greet_hello`, passing this function's `name` along.
- **`greet_score(name, total);`** Calls `greet_score` with the name and the total that was just worked out.
- **`}`** Ends `greet_player`. Control goes back to `main`.

### `main.c`

- **`#include "greet.h"`** Pastes in the declarations, so the compiler knows how each `greet` function is called.
- **`int main(void)`** Begins `main`, the function the computer calls first.
- **`greet_player("Ada", 120, 3);`** Calls `greet_player`. `"Ada"` is copied into `name`, `120` into `points` and `3` into `coins`.
- **`greet_player("Linus", 80, 5);`** Calls it again with a second set of values.
- **`greet_player("Grace", 200, 0);`** Calls it a third time.
- **`greet_line();`** Prints one last line of dashes.
- **`return 0;`** Ends `main` and hands zero back to macOS, which means the program ended well.

### `Makefile`

- **`PROGRAM := greet`** The name of the program to build.
- **`CC := cc`** The compiler to use.
- **`CFLAGS := -std=c17 -Wall -Wextra`** The options for the compiler: the C17 rules, and the warnings turned on.
- **`SOURCES := main.c greet.c`** Every `.c` file of the program.
- **`HEADERS := greet.h`** The header that the `.c` files share.
- **`all: $(PROGRAM)`** Typing `make` builds `greet`.
- **`$(PROGRAM): $(SOURCES) $(HEADERS)`** `greet` must be rebuilt when any of the three files is newer than it.
- **`$(CC) $(CFLAGS) $(SOURCES) -o $@`** The command: compile both `.c` files and link them into `greet`.
- **`clean:`** and **`rm -f $(PROGRAM)`** Typing `make clean` deletes the built program.
- **`.PHONY: all clean`** Says that `all` and `clean` are jobs, not files.

### `build.sh`

- **`#!/bin/bash`** Run this script with `bash`.
- **`set -euo pipefail`** Stop at the first command that fails.
- **`HERE="$(cd "$(dirname "$0")" && pwd)"`** Work out the folder this script lives in.
- **`PROGRAM="greet"`** The name of the program to build.
- **`SOURCES="main.c greet.c"`** Every `.c` file of the program.
- **`cd "$HERE"`** Move into that folder.
- **`cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"`** Compile both `.c` files and link them into `greet`.
- **`echo "Built: $PROGRAM"`** Print a line to say the build worked.

---

## How to open the program in LLDB

LLDB needs extra notes inside the program that tie each piece of machine code back to a line of your source. The `-g` flag tells the compiler to add those notes. From the `WEEK003` folder, build both `.c` files with `-g`:

```
cc -g -std=c17 -Wall -Wextra main.c greet.c -o greet
```

Then open the program in LLDB:

```
lldb ./greet
```

LLDB answers with its prompt, `(lldb)`. Nothing is running yet. LLDB is waiting for you.

Things to know before you start:

- LLDB prints the full path of your program. In the output below, that path is cut short to `...`.
- The process number after the word `Process`, and the long numbers that start with `0x`, will be different on your Mac.
- The five parts below were each recorded in a fresh LLDB session, so the breakpoint numbers start again at 1. If you do them all in one session, your numbers will be higher. Type `breakpoint list` to see yours.
- Your program's own output and LLDB's messages share one screen, so a line that the program prints may show up a line earlier or later than it does here.
- Building with `-g` also leaves a folder called `greet.dSYM` next to the program. When you have finished, remove both with `rm -rf greet greet.dSYM`.

---

## The commands you will use

| Command | Short form | What it does |
| ------- | ---------- | ------------ |
| `breakpoint set --name main` | `b main` | Stop when the function `main` starts |
| `breakpoint set --file greet.c --line 37` | `b greet.c:37` | Stop at one line of one file |
| `run` | `r` | Start the program |
| `next` | `n` | Run one line. If the line calls a function, run the **whole** function. |
| `step` | `s` | Run one line. If the line calls a function, go **into** it. |
| `finish` | | Run to the end of this function and show what it returns |
| `frame variable` | `fr v` | Show the parameters and local variables of this function |
| `p total` | | Print one value |
| `bt` | | Show the call stack ("backtrace") |
| `frame select 1` | `f 1` | Look at a function further down the call stack |
| `continue` | `c` | Run until the next breakpoint, or the end |
| `kill` | | Stop the program |
| `quit` | `q` | Leave LLDB |

The big idea of this notebook is the difference between `next` and `step`. `next` steps **over** a call. `step` steps **into** it.

---

## Every step, part 1: step over with `next`

**1. Set a breakpoint on `main`.** A **breakpoint** is a mark that tells LLDB "stop here."

```
(lldb) breakpoint set --name main
Breakpoint 1: where = greet`main + 24 at main.c:18:5, address = 0x0000000100000478
```

LLDB has found `main` and tells you where it will stop: `main.c`, line 18, column 5. That is the first line of the body of `main`.

**2. Run.**

```
(lldb) run
Process 28585 launched: '.../greet' (arm64)
Process 28585 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000478 greet`main at main.c:18:5
   15  	 */
   16  	int main(void)
   17  	{
-> 18  	    greet_player("Ada", 120, 3);
    	    ^
   19  	    greet_player("Linus", 80, 5);
   20  	    greet_player("Grace", 200, 0);
   21  	    greet_line();
Target 0: (greet) stopped.
```

The arrow `->` marks the line that will run **next**. It has not run yet. Nothing has been printed.

**3. Step over the first call.**

> **Stop and predict:** `next` runs the whole of line 18. How many lines of output will appear?

```
(lldb) next
------------------------------
Hello, Ada! Welcome to C.
Score for Ada: 150
Process 28585 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000048c greet`main at main.c:19:5
   16  	int main(void)
   17  	{
   18  	    greet_player("Ada", 120, 3);
-> 19  	    greet_player("Linus", 80, 5);
    	    ^
   20  	    greet_player("Grace", 200, 0);
   21  	    greet_line();
   22  	    return 0;
Target 0: (greet) stopped.
```

Three lines came out at once. One `next` ran `greet_player` and every function it calls: `greet_total`, `greet_bonus`, `greet_line`, `greet_hello` and `greet_score`. You saw the result but not the journey. The arrow is now on line 19.

**4. Step over the other calls.**

```
(lldb) next
------------------------------
Hello, Linus! Welcome to C.
Score for Linus: 130
Process 28585 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004a4 greet`main at main.c:20:5
   17  	{
   18  	    greet_player("Ada", 120, 3);
   19  	    greet_player("Linus", 80, 5);
-> 20  	    greet_player("Grace", 200, 0);
    	    ^
   21  	    greet_line();
   22  	    return 0;
   23  	}
Target 0: (greet) stopped.
```

```
(lldb) next
------------------------------
Hello, Grace! Welcome to C.
Score for Grace: 200
Process 28585 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004b4 greet`main at main.c:21:5
   18  	    greet_player("Ada", 120, 3);
   19  	    greet_player("Linus", 80, 5);
   20  	    greet_player("Grace", 200, 0);
-> 21  	    greet_line();
    	    ^
   22  	    return 0;
   23  	}
Target 0: (greet) stopped.
```

```
(lldb) next
------------------------------
Process 28585 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004bc greet`main at main.c:22:5
   19  	    greet_player("Linus", 80, 5);
   20  	    greet_player("Grace", 200, 0);
   21  	    greet_line();
-> 22  	    return 0;
    	    ^
   23  	}
Target 0: (greet) stopped.
```

Line 21 printed only the dashes, because `greet_line` does only that. The arrow is on `return 0;`. The program's work is done.

**5. Stop the program.**

```
(lldb) kill
Process 28585 exited with status = 9 (0x00000009) killed
```

`kill` ends the program at once. LLDB stays open, and your breakpoint on `main` is still set.

---

## Every step, part 2: step into with `step`

Now take the journey that `next` skipped.

**6. Run again.** The breakpoint on `main` is still there.

```
(lldb) run
Process 28575 launched: '.../greet' (arm64)
Process 28575 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000478 greet`main at main.c:18:5
   15  	 */
   16  	int main(void)
   17  	{
-> 18  	    greet_player("Ada", 120, 3);
    	    ^
   19  	    greet_player("Linus", 80, 5);
   20  	    greet_player("Grace", 200, 0);
   21  	    greet_line();
Target 0: (greet) stopped.
```

**7. Step INTO `greet_player`.**

```
(lldb) step
Process 28575 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x00000001000005c4 greet`greet_player(name="Ada", points=120, coins=3) at greet.c:42:29
   39  	
   40  	void greet_player(const char *name, int points, int coins)
   41  	{
-> 42  	    int total = greet_total(points, coins);
    	                            ^
   43  	    greet_line();
   44  	    greet_hello(name);
   45  	    greet_score(name, total);
Target 0: (greet) stopped.
```

You have left `main.c`. You are now in `greet.c`, on the first line of `greet_player`. Read the `frame #0` line: `greet_player(name="Ada", points=120, coins=3)`. The three arguments from the call have been copied into the three parameters.

**8. Look at the variables.**

```
(lldb) frame variable
(const char *) name = 0x0000000100000604 "Ada"
(int) points = 120
(int) coins = 3
(int) total = 2
```

Each line shows a type, a name and a value. The three parameters hold what `main` passed in. (The long number before `"Ada"` is the place in memory where the text is kept. You will learn about that in the chapter on pointers.)

But look at `total`. It says `2`. Line 42 has **not run yet**, so `total` has not been given a value. What you see is whatever happened to be left in that box.

> **Watch out:** a local variable holds junk until you give it a value. On your Mac, `total` may show a different number here. Never read a variable before you have set it.

**9. Step INTO `greet_total`.**

```
(lldb) step
Process 28575 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100000548 greet`greet_total(points=120, coins=3) at greet.c:31:29
   28  	
   29  	int greet_total(int points, int coins)
   30  	{
-> 31  	    int bonus = greet_bonus(coins);
    	                            ^
   32  	    return points + bonus;
   33  	}
   34  	
Target 0: (greet) stopped.
```

One level deeper. `greet_total` has its own `points` and its own `coins`, with the values copied from `greet_player`.

**10. Step INTO `greet_bonus`.**

```
(lldb) step
Process 28575 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100000520 greet`greet_bonus(coins=3) at greet.c:26:12
   23  	
   24  	int greet_bonus(int coins)
   25  	{
-> 26  	    return coins * GREET_COIN_POINTS;
    	           ^
   27  	}
   28  	
   29  	int greet_total(int points, int coins)
Target 0: (greet) stopped.
```

```
(lldb) frame variable
(int) coins = 3
```

This is the bottom of the chain. `greet_bonus` can see one variable only: its own `coins`. It cannot see `points`, `name` or `total`. Those belong to other functions. This is **scope**, on your screen.

**11. Step back out to `greet_total`.**

> **Stop and predict:** line 26 is the only line of `greet_bonus`. Where will the arrow be after one more `step`?

```
(lldb) step
Process 28575 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100000550 greet`greet_total(points=120, coins=3) at greet.c:31:9
   28  	
   29  	int greet_total(int points, int coins)
   30  	{
-> 31  	    int bonus = greet_bonus(coins);
    	        ^
   32  	    return points + bonus;
   33  	}
   34  	
Target 0: (greet) stopped.
```

You are back on line 31 of `greet_total`, the line that made the call. Look closely at the small `^` under the line. Before, it pointed at `greet_bonus`. Now it points at `bonus`. The call is finished. The answer has come back, but it has not been stored in `bonus` yet.

```
(lldb) frame variable
(int) points = 120
(int) coins = 3
(int) bonus = 2
```

`bonus` still holds junk, exactly as `total` did.

**12. Show the call stack.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
   * frame #0: 0x0000000100000550 greet`greet_total(points=120, coins=3) at greet.c:31:9
     frame #1: 0x00000001000005d0 greet`greet_player(name="Ada", points=120, coins=3) at greet.c:42:17
     frame #2: 0x000000010000048c greet`main at main.c:18:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

`bt` is short for **backtrace**. This is the call stack from Part 4 of the main notebook, printed by the computer itself. Each line is called a **frame**: one function that is running or waiting. Read it from the bottom up:

| Frame | Function | What it is doing |
| ----- | -------- | ---------------- |
| `#3` | `start` | The part of macOS that calls your `main`. It is not your code. |
| `#2` | `main` | Waiting at `main.c` line 18 for `greet_player` to finish |
| `#1` | `greet_player` | Waiting at `greet.c` line 42 for `greet_total` to finish |
| `#0` | `greet_total` | Running now |

`greet_bonus` is not in the list any more. It returned, so its sheet came off the pile.

**13. Store the answer.**

```
(lldb) next
Process 28575 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000554 greet`greet_total(points=120, coins=3) at greet.c:32:12
   29  	int greet_total(int points, int coins)
   30  	{
   31  	    int bonus = greet_bonus(coins);
-> 32  	    return points + bonus;
    	           ^
   33  	}
   34  	
   35  	void greet_score(const char *name, int total)
Target 0: (greet) stopped.
```

```
(lldb) frame variable
(int) points = 120
(int) coins = 3
(int) bonus = 30
```

Now `bonus` is `30`. That is 3 coins times 10 points. The value that `greet_bonus` returned has landed in the caller's variable.

**14. Finish the function and catch its return value.**

```
(lldb) finish
Process 28575 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $0 = 150

       frame #0: 0x00000001000005d0 greet`greet_player(name="Ada", points=120, coins=3) at greet.c:42:9
   39  	
   40  	void greet_player(const char *name, int points, int coins)
   41  	{
-> 42  	    int total = greet_total(points, coins);
    	        ^
   43  	    greet_line();
   44  	    greet_hello(name);
   45  	    greet_score(name, total);
Target 0: (greet) stopped.
```

`finish` runs the rest of the current function and stops as soon as it returns. Look at the line `Return value: (int) $0 = 150`. LLDB caught the value in mid-air: `greet_total` handed back `150`, which is 120 + 30. (`$0` is a name LLDB gives the value so that you can use it again.)

You are back in `greet_player`, on line 42.

**15. Store the total.**

```
(lldb) next
Process 28575 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005d4 greet`greet_player(name="Ada", points=120, coins=3) at greet.c:43:5
   40  	void greet_player(const char *name, int points, int coins)
   41  	{
   42  	    int total = greet_total(points, coins);
-> 43  	    greet_line();
    	    ^
   44  	    greet_hello(name);
   45  	    greet_score(name, total);
   46  	}
Target 0: (greet) stopped.
```

```
(lldb) frame variable
(const char *) name = 0x0000000100000604 "Ada"
(int) points = 120
(int) coins = 3
(int) total = 150
```

The junk `2` is gone. `total` is `150`.

**16. Finish `greet_player`.**

```
(lldb) finish
------------------------------
Hello, Ada! Welcome to C.
Score for Ada: 150
Process 28575 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x000000010000048c greet`main at main.c:19:5
   16  	int main(void)
   17  	{
   18  	    greet_player("Ada", 120, 3);
-> 19  	    greet_player("Linus", 80, 5);
    	    ^
   20  	    greet_player("Grace", 200, 0);
   21  	    greet_line();
   22  	    return 0;
Target 0: (greet) stopped.
```

The three printing calls ran, and you are back in `main` on line 19. There is no `Return value` line this time, because `greet_player` is `void`. It hands nothing back.

**17. Stop the program.**

```
(lldb) kill
Process 28575 exited with status = 9 (0x00000009) killed
```

You have now walked the whole chain, down and back up: `main` → `greet_player` → `greet_total` → `greet_bonus`, and home again.

---

## Every step, part 3: stop inside a function

You do not have to start at `main`. You can put a breakpoint on any line.

**18. Remove the old breakpoint and set a new one on line 37 of `greet.c`.**

```
(lldb) breakpoint delete 1
1 breakpoints deleted; 0 breakpoint locations disabled.
(lldb) breakpoint set --file greet.c --line 37
Breakpoint 1: where = greet`greet_score + 20 at greet.c:37:34, address = 0x0000000100000580
```

Line 37 is the `printf` inside `greet_score`. (In one continuous session, this new breakpoint is numbered 2, and that is the number to give `breakpoint delete` in step 24.)

**19. Run.**

```
(lldb) run
------------------------------
Hello, Ada! Welcome to C.
Process 28580 launched: '.../greet' (arm64)
Process 28580 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000580 greet`greet_score(name="Ada", total=150) at greet.c:37:34
   34  	
   35  	void greet_score(const char *name, int total)
   36  	{
-> 37  	    printf("Score for %s: %d\n", name, total);
    	                                 ^
   38  	}
   39  	
   40  	void greet_player(const char *name, int points, int coins)
Target 0: (greet) stopped.
```

The program ran until it reached line 37. The dashes and the greeting for Ada have been printed already. The score has not, because the arrow is still on the line that prints it.

**20. Ask how you got here.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x0000000100000580 greet`greet_score(name="Ada", total=150) at greet.c:37:34
     frame #1: 0x00000001000005ec greet`greet_player(name="Ada", points=120, coins=3) at greet.c:45:5
     frame #2: 0x000000010000048c greet`main at main.c:18:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

`main` line 18 called `greet_player`, and `greet_player` line 45 called `greet_score`. When a program stops somewhere you did not expect, `bt` is the first command to type.

**21. Print values.**

```
(lldb) frame variable
(const char *) name = 0x0000000100000604 "Ada"
(int) total = 150
```

```
(lldb) p total
(int) 150
```

`p` prints one value. It can also do math for you:

```
(lldb) p total + 1000
(int) 1150
```

This did not change `total`. It only worked the sum out and showed it.

**22. Call a function from LLDB.**

```
(lldb) p greet_bonus(7)
(int) 70
```

LLDB called your `greet_bonus` function with the argument `7` and printed what it returned. You can test a function this way without writing a single line of code.

> **Try it:** type `p greet_total(100, 4)`. Work the answer out first.

**23. Continue to the next stop.**

```
(lldb) continue
Score for Ada: 150
------------------------------
Hello, Linus! Welcome to C.
Process 28580 resuming
Process 28580 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000580 greet`greet_score(name="Linus", total=130) at greet.c:37:34
   34  	
   35  	void greet_score(const char *name, int total)
   36  	{
-> 37  	    printf("Score for %s: %d\n", name, total);
    	                                 ^
   38  	}
   39  	
   40  	void greet_player(const char *name, int points, int coins)
Target 0: (greet) stopped.
```

```
(lldb) frame variable
(const char *) name = 0x0000000100000608 "Linus"
(int) total = 130
```

The **same** line of the **same** function, stopped at a second time, now with `name="Linus"` and `total=130`. This is "define once, call many times", seen from the inside. The code did not change. Only the values did.

**24. Remove the breakpoint and let the program end.**

```
(lldb) breakpoint delete 1
1 breakpoints deleted; 0 breakpoint locations disabled.
(lldb) continue
Score for Linus: 130
------------------------------
Hello, Grace! Welcome to C.
Score for Grace: 200
------------------------------
Process 28580 resuming
Process 28580 exited with status = 0 (0x00000000)
```

`exited with status = 0` is the `0` from `return 0;` in `main`.

---

## Every step, part 4: look down the stack

When you are stopped deep in a chain, you can look at the variables of the functions that are waiting.

**25. Stop in `greet_bonus`.**

```
(lldb) breakpoint set --name greet_bonus
Breakpoint 1: where = greet`greet_bonus + 8 at greet.c:26:12, address = 0x0000000100000520
(lldb) run
Process 28590 launched: '.../greet' (arm64)
Process 28590 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000520 greet`greet_bonus(coins=3) at greet.c:26:12
   23  	
   24  	int greet_bonus(int coins)
   25  	{
-> 26  	    return coins * GREET_COIN_POINTS;
    	           ^
   27  	}
   28  	
   29  	int greet_total(int points, int coins)
Target 0: (greet) stopped.
```

**26. See the full stack.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x0000000100000520 greet`greet_bonus(coins=3) at greet.c:26:12
     frame #1: 0x0000000100000550 greet`greet_total(points=120, coins=3) at greet.c:31:17
     frame #2: 0x00000001000005d0 greet`greet_player(name="Ada", points=120, coins=3) at greet.c:42:17
     frame #3: 0x000000010000048c greet`main at main.c:18:5
     frame #4: 0x0000000198774f90 dyld`start + 6652
```

This is the deepest the program ever goes: four of your functions on the pile at once. Compare it with the drawing of the call stack in the main notebook. It is the same pile.

**27. Look at the function one level down.**

```
(lldb) frame select 1
frame #1: 0x0000000100000550 greet`greet_total(points=120, coins=3) at greet.c:31:17
   28  	
   29  	int greet_total(int points, int coins)
   30  	{
-> 31  	    int bonus = greet_bonus(coins);
    	                ^
   32  	    return points + bonus;
   33  	}
   34  	
```

```
(lldb) frame variable
(int) points = 120
(int) coins = 3
(int) bonus = 2
```

`frame select 1` did not run anything. It only moved your **view** to frame 1, `greet_total`, which is waiting on line 31. Its `bonus` is still junk, because `greet_bonus` has not returned yet.

**28. Look one more level down.**

```
(lldb) frame select 2
frame #2: 0x00000001000005d0 greet`greet_player(name="Ada", points=120, coins=3) at greet.c:42:17
   39  	
   40  	void greet_player(const char *name, int points, int coins)
   41  	{
-> 42  	    int total = greet_total(points, coins);
    	                ^
   43  	    greet_line();
   44  	    greet_hello(name);
   45  	    greet_score(name, total);
```

```
(lldb) frame variable
(const char *) name = 0x0000000100000604 "Ada"
(int) points = 120
(int) coins = 3
(int) total = 2
```

Three frames each have a variable called `coins`, and each one holds `3`. They are three separate boxes. Each call copied the value into the next.

**29. Stop the program.**

```
(lldb) kill
Process 28590 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 5: change a value while it runs

**30. Stop in `greet_bonus` again and change its parameter.** The breakpoint on `greet_bonus` is still set, so `run` stops there.

```
(lldb) run
Process 28595 launched: '.../greet' (arm64)
Process 28595 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000520 greet`greet_bonus(coins=3) at greet.c:26:12
   23  	
   24  	int greet_bonus(int coins)
   25  	{
-> 26  	    return coins * GREET_COIN_POINTS;
    	           ^
   27  	}
   28  	
   29  	int greet_total(int points, int coins)
Target 0: (greet) stopped.
```

```
(lldb) expr coins = 100
(int) $0 = 100
```

`expr` runs a small piece of C. This one puts `100` into `coins`, the parameter of `greet_bonus`. You have just given Ada 100 coins without touching the source code.

> **Stop and predict:** Ada has 120 points. With 100 coins at 10 points each, what will her score line say?

**31. Continue.**

```
(lldb) continue
------------------------------
Hello, Ada! Welcome to C.
Score for Ada: 1120
Process 28595 resuming
Process 28595 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000520 greet`greet_bonus(coins=5) at greet.c:26:12
   23  	
   24  	int greet_bonus(int coins)
   25  	{
-> 26  	    return coins * GREET_COIN_POINTS;
    	           ^
   27  	}
   28  	
   29  	int greet_total(int points, int coins)
Target 0: (greet) stopped.
```

`Score for Ada: 1120`. That is 120 + 100 × 10. The program stopped again in `greet_bonus`, this time for Linus, with `coins=5`. Your change to the first call did not leak into the second one. Each call gets fresh parameters.

**32. Let the rest run, and leave.**

```
(lldb) breakpoint delete 1
1 breakpoints deleted; 0 breakpoint locations disabled.
(lldb) continue
------------------------------
Hello, Linus! Welcome to C.
Score for Linus: 130
------------------------------
Hello, Grace! Welcome to C.
Score for Grace: 200
------------------------------
Process 28595 resuming
Process 28595 exited with status = 0 (0x00000000)
(lldb) quit
```

Linus and Grace got their normal scores.

---

## What you saw

| You typed | You saw |
| --------- | ------- |
| `next` on a call | The whole function run in one go |
| `step` on a call | The arguments become parameters inside the function |
| `frame variable` | A function's own parameters and local variables, and nobody else's |
| `bt` | The call stack: who is running and who is waiting |
| `finish` | The value a function returns, caught on its way back |
| `frame select` | The private variables of a function that is waiting |
| `expr coins = 100` | One call changed, and the next call untouched |

Nothing about a function call is hidden any more. A call copies values in, runs a body, and hands one value back. That is all it ever does, in this program and in the game.

Clean up before you go:

```
rm -rf greet greet.dSYM
```

---

Next: [Week 4](../WEEK004/WEEK004.md).
