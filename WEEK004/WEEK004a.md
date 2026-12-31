# Week 4a: Every Line and Every Step in LLDB

This is the second notebook of [Week 4](WEEK004.md), *Making Decisions: if, else, and Comparisons*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**. This time you will watch the program **choose**. You will see the arrow jump over the branches it did not take, ask LLDB to work out a condition for you, catch `&&` skipping a function call, watch a `switch` leap straight to its case, and flip a flag while the program runs.

---

## The source code

The comment blocks (the file headers and the Doxygen comments) are left out here to keep the listings short. The line numbers on the left are the **real** line numbers in the full files, comments included, so they match what LLDB prints.

### `ticket.h`

```c
10  #ifndef TICKET_H
11  #define TICKET_H
12
14  #define TICKET_FREE_AGE 5
16  #define TICKET_ADULT_AGE 18
18  #define TICKET_SENIOR_AGE 65
20  #define TICKET_CHILD_PRICE 8
22  #define TICKET_ADULT_PRICE 12
24  #define TICKET_SENIOR_PRICE 6
26  #define TICKET_REACH 2.6f
28  #define TICKET_PIECES 3
29
35  int ticket_adult_price(int age);
36
42  int ticket_price(int age);
43
49  void ticket_show(int age);
50
56  int ticket_in_reach(float distance);
57
63  int ticket_has_all(int pieces);
64
71  int ticket_can_exit(float distance, int pieces);
72
78  const char *ticket_left_text(int left);
79
86  void ticket_why_shut(float distance, int pieces);
87
94  void ticket_exit(float distance, int pieces);
95
101 int ticket_is_down(int health);
102
109 int ticket_game_over(int health, int won);
110
117 void ticket_status(int health, int won);
118
119 #endif /* TICKET_H */
```

### `ticket.c`

```c
10  #include "ticket.h"
11
12  #include <stdio.h>
13
14  int ticket_adult_price(int age)
15  {
16      if (age < TICKET_SENIOR_AGE) {
17          return TICKET_ADULT_PRICE;
18      }
19      else {
20          return TICKET_SENIOR_PRICE;
21      }
22  }
23
24  int ticket_price(int age)
25  {
26      if (age < TICKET_FREE_AGE) {
27          return 0;
28      }
29      else if (age < TICKET_ADULT_AGE) {
30          return TICKET_CHILD_PRICE;
31      }
32      return ticket_adult_price(age);
33  }
34
35  void ticket_show(int age)
36  {
37      int price = ticket_price(age);
38      if (price == 0) {
39          printf("Age %d: free\n", age);
40      }
41      else {
42          printf("Age %d: $%d\n", age, price);
43      }
44  }
45
46  int ticket_in_reach(float distance)
47  {
48      return distance <= TICKET_REACH;
49  }
50
51  int ticket_has_all(int pieces)
52  {
53      return pieces >= TICKET_PIECES;
54  }
55
56  int ticket_can_exit(float distance, int pieces)
57  {
58      return ticket_in_reach(distance) && ticket_has_all(pieces);
59  }
60
61  const char *ticket_left_text(int left)
62  {
63      switch (left) {
64      case 1:
65          return "one piece to go";
66      case 2:
67          return "two pieces to go";
68      default:
69          return "every piece to go";
70      }
71  }
72
73  void ticket_why_shut(float distance, int pieces)
74  {
75      if (!ticket_in_reach(distance)) {
76          printf("too far away\n");
77      }
78      else {
79          printf("locked, %s\n", ticket_left_text(TICKET_PIECES - pieces));
80      }
81  }
82
83  void ticket_exit(float distance, int pieces)
84  {
85      printf("Distance %.1f, pieces %d: ", distance, pieces);
86      if (ticket_can_exit(distance, pieces)) {
87          printf("open, you win\n");
88          return;
89      }
90      ticket_why_shut(distance, pieces);
91  }
92
93  int ticket_is_down(int health)
94  {
95      return health <= 0;
96  }
97
98  int ticket_game_over(int health, int won)
99  {
100     return won || ticket_is_down(health);
101 }
102
103 void ticket_status(int health, int won)
104 {
105     const char *text = ticket_game_over(health, won) ? "game over" : "keep playing";
106     printf("Health %d, won %d: %s\n", health, won, text);
107 }
```

### `main.c`

```c
10  #include "ticket.h"
11
12  #include <stdio.h>
13
18  void main_tickets(void)
19  {
20      printf("--- Tickets ---\n");
21      ticket_show(3);
22      ticket_show(5);
23      ticket_show(10);
24      ticket_show(30);
25      ticket_show(70);
26  }
27
32  void main_exit(void)
33  {
34      printf("--- The exit ---\n");
35      ticket_exit(9.0f, 3);
36      ticket_exit(2.0f, 0);
37      ticket_exit(2.0f, 1);
38      ticket_exit(2.0f, 2);
39      ticket_exit(2.0f, 3);
40  }
41
46  void main_status(void)
47  {
48      printf("--- Game over? ---\n");
49      ticket_status(80, 0);
50      ticket_status(0, 0);
51      ticket_status(-5, 0);
52      ticket_status(80, 1);
53  }
54
59  int main(void)
60  {
61      main_tickets();
62      main_exit();
63      main_status();
64      return 0;
65  }
```

---

## Every line in words

### `ticket.h`

- **`#ifndef TICKET_H`** If the name `TICKET_H` has not been defined yet, keep reading. If it has, skip to `#endif`.
- **`#define TICKET_H`** Define the name `TICKET_H`, so that a second paste of this header is skipped.
- **`#define TICKET_FREE_AGE 5`** Swap the name `TICKET_FREE_AGE` for `5`: visitors younger than 5 are free.
- **`#define TICKET_ADULT_AGE 18`** Swap the name for `18`: visitors of 18 or more pay an adult price.
- **`#define TICKET_SENIOR_AGE 65`** Swap the name for `65`: visitors of 65 or more pay the senior price.
- **`#define TICKET_CHILD_PRICE 8`** A child ticket costs 8 dollars.
- **`#define TICKET_ADULT_PRICE 12`** An adult ticket costs 12 dollars.
- **`#define TICKET_SENIOR_PRICE 6`** A senior ticket costs 6 dollars.
- **`#define TICKET_REACH 2.6f`** The exit can be used from 2.6 meters away or less. The `f` makes it a `float`.
- **`#define TICKET_PIECES 3`** The exit needs 3 pieces.
- **`int ticket_adult_price(int age);`** Declares a function that takes a whole number and hands back a whole number.
- **`int ticket_price(int age);`** Declares a function that takes a whole number and hands back a whole number.
- **`void ticket_show(int age);`** Declares a function that takes a whole number and hands back nothing.
- **`int ticket_in_reach(float distance);`** Declares a function that takes a number with a fraction and hands back one or zero.
- **`int ticket_has_all(int pieces);`** Declares a function that takes a whole number and hands back one or zero.
- **`int ticket_can_exit(float distance, int pieces);`** Declares a function that takes a distance and a count and hands back one or zero.
- **`const char *ticket_left_text(int left);`** Declares a function that takes a whole number and hands back a piece of text.
- **`void ticket_why_shut(float distance, int pieces);`** Declares a function that takes a distance and a count and hands back nothing.
- **`void ticket_exit(float distance, int pieces);`** Declares a function that takes a distance and a count and hands back nothing.
- **`int ticket_is_down(int health);`** Declares a function that takes a whole number and hands back one or zero.
- **`int ticket_game_over(int health, int won);`** Declares a function that takes a whole number and a flag and hands back one or zero.
- **`void ticket_status(int health, int won);`** Declares a function that takes a whole number and a flag and hands back nothing.
- **`#endif /* TICKET_H */`** Ends the part that the include guard can skip.

### `ticket.c`

- **`#include "ticket.h"`** Pastes in this module's own header: the eight constants and the twelve declarations.
- **`#include <stdio.h>`** Pastes in the system header that declares `printf`.
- **`int ticket_adult_price(int age)`** Begins the definition of `ticket_adult_price`. Its one parameter is `age`.
- **`if (age < TICKET_SENIOR_AGE) {`** Asks "is the age less than 65?" If so, go into the block.
- **`return TICKET_ADULT_PRICE;`** Ends the function and hands back `12`.
- **`}`** Ends the `if` block.
- **`else {`** Begins the block for every other case: 65 or more.
- **`return TICKET_SENIOR_PRICE;`** Ends the function and hands back `6`.
- **`}`** and **`}`** End the `else` block, and then the function.
- **`int ticket_price(int age)`** Begins the definition of `ticket_price`.
- **`if (age < TICKET_FREE_AGE) {`** Asks "is the age less than 5?"
- **`return 0;`** Ends the function and hands back `0`, which means free.
- **`else if (age < TICKET_ADULT_AGE) {`** Reached only if the first test failed. Asks "is the age less than 18?"
- **`return TICKET_CHILD_PRICE;`** Ends the function and hands back `8`.
- **`return ticket_adult_price(age);`** Reached only if both tests failed. Calls `ticket_adult_price` and hands back its answer.
- **`void ticket_show(int age)`** Begins the definition of `ticket_show`.
- **`int price = ticket_price(age);`** Calls `ticket_price` and stores the answer in the local variable `price`.
- **`if (price == 0) {`** Asks "is the price equal to zero?" Two equals signs: a question, not a store.
- **`printf("Age %d: free\n", age);`** Prints the age and the word `free`.
- **`else {`** Begins the block for every other price.
- **`printf("Age %d: $%d\n", age, price);`** Prints the age, a dollar sign and the price.
- **`int ticket_in_reach(float distance)`** Begins the definition of `ticket_in_reach`.
- **`return distance <= TICKET_REACH;`** Works out "is the distance 2.6 or less?" and hands back the `1` or the `0`.
- **`int ticket_has_all(int pieces)`** Begins the definition of `ticket_has_all`.
- **`return pieces >= TICKET_PIECES;`** Works out "is the count 3 or more?" and hands back the `1` or the `0`.
- **`int ticket_can_exit(float distance, int pieces)`** Begins the definition of `ticket_can_exit`.
- **`return ticket_in_reach(distance) && ticket_has_all(pieces);`** Calls `ticket_in_reach`. If it gives `0`, hands back `0` without calling anything else. If not, calls `ticket_has_all` and hands back `1` only if that is true too.
- **`const char *ticket_left_text(int left)`** Begins the definition of `ticket_left_text`. It hands back text.
- **`switch (left) {`** Looks at the value of `left` and jumps to the label that matches it.
- **`case 1:`** The place to start when `left` is exactly `1`.
- **`return "one piece to go";`** Ends the function and hands back that text.
- **`case 2:`** The place to start when `left` is exactly `2`.
- **`return "two pieces to go";`** Ends the function and hands back that text.
- **`default:`** The place to start when no case matched.
- **`return "every piece to go";`** Ends the function and hands back that text.
- **`}`** and **`}`** End the `switch`, and then the function.
- **`void ticket_why_shut(float distance, int pieces)`** Begins the definition of `ticket_why_shut`.
- **`if (!ticket_in_reach(distance)) {`** Calls `ticket_in_reach` and flips the answer. Asks "is the exit **not** in reach?"
- **`printf("too far away\n");`** Prints the first reason.
- **`else {`** Begins the block for the other case: in reach.
- **`printf("locked, %s\n", ticket_left_text(TICKET_PIECES - pieces));`** Works out how many pieces are missing, asks `ticket_left_text` for the words, and prints them after `locked, `.
- **`void ticket_exit(float distance, int pieces)`** Begins the definition of `ticket_exit`.
- **`printf("Distance %.1f, pieces %d: ", distance, pieces);`** Prints the start of a line and leaves the line open: there is no `\n`.
- **`if (ticket_can_exit(distance, pieces)) {`** Calls `ticket_can_exit` and uses its `1` or `0` as the condition.
- **`printf("open, you win\n");`** Finishes the line with the good news.
- **`return;`** Leaves the function early. The line below is skipped.
- **`ticket_why_shut(distance, pieces);`** Reached only if the exit did not open. Finishes the line with the reason.
- **`int ticket_is_down(int health)`** Begins the definition of `ticket_is_down`.
- **`return health <= 0;`** Works out "is the health zero or less?" and hands back the `1` or the `0`.
- **`int ticket_game_over(int health, int won)`** Begins the definition of `ticket_game_over`.
- **`return won || ticket_is_down(health);`** If `won` is not zero, hands back `1` without calling anything. If it is zero, calls `ticket_is_down` and hands back its answer.
- **`void ticket_status(int health, int won)`** Begins the definition of `ticket_status`.
- **`const char *text = ticket_game_over(health, won) ? "game over" : "keep playing";`** Calls `ticket_game_over`. If the answer is true, stores the text `game over` in `text`. If not, stores `keep playing`.
- **`printf("Health %d, won %d: %s\n", health, won, text);`** Prints the health, the flag and the chosen text.

### `main.c`

- **`#include "ticket.h"`** Pastes in the declarations, so the compiler knows how each `ticket` function is called.
- **`#include <stdio.h>`** Pastes in the declaration of `printf`, which this file uses for its headings.
- **`void main_tickets(void)`** Begins a helper that takes nothing and hands back nothing.
- **`printf("--- Tickets ---\n");`** Prints the first heading.
- **`ticket_show(3);`** Prints the ticket line for a 3-year-old.
- **`ticket_show(5);`** Prints the ticket line for a 5-year-old: the boundary.
- **`ticket_show(10);`** Prints the ticket line for a 10-year-old.
- **`ticket_show(30);`** Prints the ticket line for a 30-year-old.
- **`ticket_show(70);`** Prints the ticket line for a 70-year-old.
- **`void main_exit(void)`** Begins the second helper.
- **`printf("--- The exit ---\n");`** Prints the second heading.
- **`ticket_exit(9.0f, 3);`** Tries the exit from 9 meters with 3 pieces.
- **`ticket_exit(2.0f, 0);`** Tries the exit from 2 meters with no pieces.
- **`ticket_exit(2.0f, 1);`** Tries it with 1 piece.
- **`ticket_exit(2.0f, 2);`** Tries it with 2 pieces.
- **`ticket_exit(2.0f, 3);`** Tries it with all 3 pieces.
- **`void main_status(void)`** Begins the third helper.
- **`printf("--- Game over? ---\n");`** Prints the third heading.
- **`ticket_status(80, 0);`** Checks a healthy player who has not won.
- **`ticket_status(0, 0);`** Checks a player with exactly zero health.
- **`ticket_status(-5, 0);`** Checks a player with less than zero health.
- **`ticket_status(80, 1);`** Checks a healthy player who has won.
- **`int main(void)`** Begins `main`, the function the computer calls first.
- **`main_tickets();`** Runs the first helper.
- **`main_exit();`** Runs the second helper.
- **`main_status();`** Runs the third helper.
- **`return 0;`** Ends `main` and hands zero back to macOS, which means the program ended well.

### `Makefile`

- **`PROGRAM := ticket`** The name of the program to build.
- **`CC := cc`** The compiler to use.
- **`CFLAGS := -std=c17 -Wall -Wextra`** The options for the compiler: the C17 rules, and the warnings turned on.
- **`SOURCES := main.c ticket.c`** Every `.c` file of the program.
- **`HEADERS := ticket.h`** The header that the `.c` files share.
- **`all: $(PROGRAM)`** Typing `make` builds `ticket`.
- **`$(PROGRAM): $(SOURCES) $(HEADERS)`** `ticket` must be rebuilt when any of the three files is newer than it.
- **`$(CC) $(CFLAGS) $(SOURCES) -o $@`** The command: compile both `.c` files and link them into `ticket`.
- **`clean:`** and **`rm -f $(PROGRAM)`** Typing `make clean` deletes the built program.
- **`.PHONY: all clean`** Says that `all` and `clean` are jobs, not files.

### `build.sh`

- **`#!/bin/bash`** Run this script with `bash`.
- **`set -euo pipefail`** Stop at the first command that fails.
- **`HERE="$(cd "$(dirname "$0")" && pwd)"`** Work out the folder this script lives in. The `&&` runs `pwd` only if the `cd` worked.
- **`PROGRAM="ticket"`** The name of the program to build.
- **`SOURCES="main.c ticket.c"`** Every `.c` file of the program.
- **`cd "$HERE"`** Move into that folder.
- **`cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"`** Compile both `.c` files and link them into `ticket`.
- **`echo "Built: $PROGRAM"`** Print a line to say the build worked.

---

## How to open the program in LLDB

LLDB needs extra notes inside the program that tie each piece of machine code back to a line of your source. The `-g` flag tells the compiler to add those notes. From the `WEEK004` folder, build both `.c` files with `-g`:

```
cc -g -std=c17 -Wall -Wextra main.c ticket.c -o ticket
```

Then open the program in LLDB:

```
lldb ./ticket
```

LLDB answers with its prompt, `(lldb)`. Nothing is running yet.

Things to know before you start:

- LLDB prints the full path of your program. In the output below, that path is cut short to `...`.
- The process number after the word `Process`, and the long numbers that start with `0x`, will be different on your Mac.
- The five parts below were each recorded in a fresh LLDB session, so the breakpoint numbers start again at 1 and the `$0`, `$1` names start again at `$0`. If you do them all in one session, your numbers will be higher. Type `breakpoint list` to see your breakpoints, and `breakpoint delete` with no number to remove them all before you start a new part.
- Your program's own output and LLDB's messages share one screen, so a line that the program prints may show up a line earlier or later than it does here.
- Building with `-g` also leaves a folder called `ticket.dSYM` next to the program. When you have finished, remove both with `rm -rf ticket ticket.dSYM`.

---

## The commands you will use

| Command | Short form | What it does |
| ------- | ---------- | ------------ |
| `breakpoint set --name ticket_price` | `b ticket_price` | Stop each time the function `ticket_price` starts |
| `run` | `r` | Start the program |
| `next` | `n` | Run one line. If the line calls a function, run the whole function. |
| `step` | `s` | Run one line. If the line calls a function, go into it. |
| `finish` | | Run to the end of this function and show what it returns |
| `frame variable` | `fr v` | Show the parameters and local variables of this function |
| `p age < 5` | | Work out an expression and print its value |
| `expr won = 1` | | Run a small piece of C, such as storing a value |
| `bt` | | Show the call stack |
| `continue` | `c` | Run until the next breakpoint, or the end |
| `breakpoint delete 1` | | Remove breakpoint number 1 |
| `kill` | | Stop the program |
| `quit` | `q` | Leave LLDB |

You met most of these in Week 3a. The star of this notebook is `next`. When the arrow is on an `if`, one `next` shows you which way the program went.

---

## Every step, part 1: watch a chain choose

**1. Set a breakpoint on `ticket_price`.**

```
(lldb) breakpoint set --name ticket_price
Breakpoint 1: where = ticket`ticket_price + 16 at ticket.c:26:9, address = 0x00000001000005e8
```

LLDB will stop at `ticket.c` line 26, the first line of the body of `ticket_price`. That line is the first `if` of the chain.

**2. Run.**

```
(lldb) run
--- Tickets ---
Process 34654 launched: '.../ticket' (arm64)
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000005e8 ticket`ticket_price(age=3) at ticket.c:26:9
   23  	
   24  	int ticket_price(int age)
   25  	{
-> 26  	    if (age < TICKET_FREE_AGE) {
    	        ^
   27  	        return 0;
   28  	    }
   29  	    else if (age < TICKET_ADULT_AGE) {
Target 0: (ticket) stopped.
```

The heading has been printed, and the program has stopped inside the first call. Read the `frame #0` line: `ticket_price(age=3)`. The arrow is on the `if`. It has not been tested yet.

**3. Look at the variable.**

```
(lldb) frame variable
(int) age = 3
```

**4. Ask LLDB the question the `if` is about to ask.**

The source line says `age < TICKET_FREE_AGE`. `TICKET_FREE_AGE` was swapped for `5` by the preprocessor before the compiler ran, so LLDB has never heard of that name. Type the number in its place:

```
(lldb) p age < 5
(bool) true
```

`p` works out any expression and prints the answer. LLDB shows the answer to a comparison as `true` or `false`, with the type `bool`. In your C program the same answer is the `int` value `1` or `0`.

> **Stop and predict:** the condition is true. Which line will the arrow be on after one `next`: line 27 or line 29?

**5. Take one step.**

```
(lldb) next
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005f8 ticket`ticket_price(age=3) at ticket.c:27:9
   24  	int ticket_price(int age)
   25  	{
   26  	    if (age < TICKET_FREE_AGE) {
-> 27  	        return 0;
    	        ^
   28  	    }
   29  	    else if (age < TICKET_ADULT_AGE) {
   30  	        return TICKET_CHILD_PRICE;
Target 0: (ticket) stopped.
```

Line 27. The condition was true, so the program went **into** the block. The arrow is on `return 0;`.

**6. Finish the function and catch its return value.**

```
(lldb) finish
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $0 = 0

       frame #0: 0x0000000100000658 ticket`ticket_show(age=3) at ticket.c:37:9
   34  	
   35  	void ticket_show(int age)
   36  	{
-> 37  	    int price = ticket_price(age);
    	        ^
   38  	    if (price == 0) {
   39  	        printf("Age %d: free\n", age);
   40  	    }
Target 0: (ticket) stopped.
```

`Return value: (int) $0 = 0`. A 3-year-old's ticket costs `0`. The `else if` on line 29 and the `return` on line 32 were never reached. You are back in `ticket_show`, on line 37.

**7. Continue to the next call: the boundary.**

```
(lldb) continue
Age 3: free
Process 34654 resuming
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000005e8 ticket`ticket_price(age=5) at ticket.c:26:9
   23  	
   24  	int ticket_price(int age)
   25  	{
-> 26  	    if (age < TICKET_FREE_AGE) {
    	        ^
   27  	        return 0;
   28  	    }
   29  	    else if (age < TICKET_ADULT_AGE) {
Target 0: (ticket) stopped.
```

`Age 3: free` was printed, and the program has stopped at the top of `ticket_price` again. This time `age=5`. This is the visitor on the edge.

**8. Ask both questions.**

```
(lldb) p age < 5
(bool) false
(lldb) p age < 18
(bool) true
```

Is 5 less than 5? No. Is 5 less than 18? Yes.

> **Stop and predict:** the first condition is false. Where does the arrow go after one `next`?

**9. Step.**

```
(lldb) next
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000600 ticket`ticket_price(age=5) at ticket.c:29:14
   26  	    if (age < TICKET_FREE_AGE) {
   27  	        return 0;
   28  	    }
-> 29  	    else if (age < TICKET_ADULT_AGE) {
    	             ^
   30  	        return TICKET_CHILD_PRICE;
   31  	    }
   32  	    return ticket_adult_price(age);
Target 0: (ticket) stopped.
```

The arrow **jumped over** lines 27 and 28. It did not go into the first block. It landed on line 29, the `else if`. Look at the small `^` under the line: it points at the `if` after the `else`, the test that is about to be made.

**10. Step again.**

```
(lldb) next
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000610 ticket`ticket_price(age=5) at ticket.c:30:9
   27  	        return 0;
   28  	    }
   29  	    else if (age < TICKET_ADULT_AGE) {
-> 30  	        return TICKET_CHILD_PRICE;
    	        ^
   31  	    }
   32  	    return ticket_adult_price(age);
   33  	}
Target 0: (ticket) stopped.
```

`5 < 18` is true, so the arrow went into the second block. It is on `return TICKET_CHILD_PRICE;`.

**11. Finish.**

```
(lldb) finish
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $1 = 8

       frame #0: 0x0000000100000658 ticket`ticket_show(age=5) at ticket.c:37:9
   34  	
   35  	void ticket_show(int age)
   36  	{
-> 37  	    int price = ticket_price(age);
    	        ^
   38  	    if (price == 0) {
   39  	        printf("Age %d: free\n", age);
   40  	    }
Target 0: (ticket) stopped.
```

`Return value: (int) $1 = 8`. The 5-year-old pays the child price. You have just watched the boundary being decided, one line at a time.

**12. Skip ahead to the 30-year-old.** Type `continue` twice. The first stops for age 10, and the second for age 30.

```
(lldb) continue
Age 5: $8
Process 34654 resuming
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000005e8 ticket`ticket_price(age=10) at ticket.c:26:9
   23  	
   24  	int ticket_price(int age)
   25  	{
-> 26  	    if (age < TICKET_FREE_AGE) {
    	        ^
   27  	        return 0;
   28  	    }
   29  	    else if (age < TICKET_ADULT_AGE) {
Target 0: (ticket) stopped.
(lldb) continue
Age 10: $8
Process 34654 resuming
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000005e8 ticket`ticket_price(age=30) at ticket.c:26:9
   23  	
   24  	int ticket_price(int age)
   25  	{
-> 26  	    if (age < TICKET_FREE_AGE) {
    	        ^
   27  	        return 0;
   28  	    }
   29  	    else if (age < TICKET_ADULT_AGE) {
Target 0: (ticket) stopped.
```

**13. Step twice and watch both tests fail.**

```
(lldb) next
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000600 ticket`ticket_price(age=30) at ticket.c:29:14
   26  	    if (age < TICKET_FREE_AGE) {
   27  	        return 0;
   28  	    }
-> 29  	    else if (age < TICKET_ADULT_AGE) {
    	             ^
   30  	        return TICKET_CHILD_PRICE;
   31  	    }
   32  	    return ticket_adult_price(age);
Target 0: (ticket) stopped.
```

```
(lldb) next
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000620 ticket`ticket_price(age=30) at ticket.c:32:31
   29  	    else if (age < TICKET_ADULT_AGE) {
   30  	        return TICKET_CHILD_PRICE;
   31  	    }
-> 32  	    return ticket_adult_price(age);
    	                              ^
   33  	}
   34  	
   35  	void ticket_show(int age)
Target 0: (ticket) stopped.
```

The first `next` jumped to line 29: `30 < 5` is false. The second jumped to line 32: `30 < 18` is false too. Neither block was entered. The arrow is on the last line, the one that hands the rest of the decision on.

**14. Step INTO `ticket_adult_price`.** Use `step`, not `next`, to follow the call.

```
(lldb) step
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x00000001000005a4 ticket`ticket_adult_price(age=30) at ticket.c:16:9
   13  	
   14  	int ticket_adult_price(int age)
   15  	{
-> 16  	    if (age < TICKET_SENIOR_AGE) {
    	        ^
   17  	        return TICKET_ADULT_PRICE;
   18  	    }
   19  	    else {
Target 0: (ticket) stopped.
```

You are inside the helper, on its `if`. The parameter `age` here is a copy: `age=30`.

**15. Step.**

```
(lldb) next
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005b4 ticket`ticket_adult_price(age=30) at ticket.c:17:9
   14  	int ticket_adult_price(int age)
   15  	{
   16  	    if (age < TICKET_SENIOR_AGE) {
-> 17  	        return TICKET_ADULT_PRICE;
    	        ^
   18  	    }
   19  	    else {
   20  	        return TICKET_SENIOR_PRICE;
Target 0: (ticket) stopped.
```

`30 < 65` is true, so the arrow went into the first block: `return TICKET_ADULT_PRICE;`.

**16. Finish twice, and watch the value travel back.**

```
(lldb) finish
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $2 = 12

       frame #0: 0x0000000100000628 ticket`ticket_price(age=30) at ticket.c:32:5
   29  	    else if (age < TICKET_ADULT_AGE) {
   30  	        return TICKET_CHILD_PRICE;
   31  	    }
-> 32  	    return ticket_adult_price(age);
    	    ^
   33  	}
   34  	
   35  	void ticket_show(int age)
Target 0: (ticket) stopped.
```

`ticket_adult_price` handed `12` back to `ticket_price`.

```
(lldb) finish
Process 34654 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $3 = 12

       frame #0: 0x0000000100000658 ticket`ticket_show(age=30) at ticket.c:37:9
   34  	
   35  	void ticket_show(int age)
   36  	{
-> 37  	    int price = ticket_price(age);
    	        ^
   38  	    if (price == 0) {
   39  	        printf("Age %d: free\n", age);
   40  	    }
Target 0: (ticket) stopped.
```

And `ticket_price` handed the same `12` back to `ticket_show`. One decision, made in two small functions.

**17. Stop the program.**

```
(lldb) kill
Process 34654 exited with status = 9 (0x00000009) killed
```

| Age | Lines the arrow visited in `ticket_price` | Lines it jumped over | Returned |
| --- | ------------------------------------------ | -------------------- | -------- |
| 3 | 26, 27 | 29, 30, 32 | 0 |
| 5 | 26, 29, 30 | 27, 32 | 8 |
| 30 | 26, 29, 32 (then 16 and 17 in the helper) | 27, 30 | 12 |

Three ages, three different routes through the same function.

---

## Every step, part 2: ask LLDB the questions

LLDB can work out conditions for you. This is a quick way to check what an operator does, or to test a function at its boundary, without writing any code.

**18. Stop at `main`.**

```
(lldb) breakpoint set --name main
Breakpoint 1: where = ticket`main + 24 at main.c:61:5, address = 0x0000000100000580
(lldb) run
Process 34670 launched: '.../ticket' (arm64)
Process 34670 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000580 ticket`main at main.c:61:5
   58  	 */
   59  	int main(void)
   60  	{
-> 61  	    main_tickets();
    	    ^
   62  	    main_exit();
   63  	    main_status();
   64  	    return 0;
Target 0: (ticket) stopped.
```

Nothing has been printed yet. The program is paused before its first line.

**19. Try some comparisons.**

```
(lldb) p 5 > 3
(bool) true
(lldb) p 5 == 3
(bool) false
```

**20. Try NOT.**

```
(lldb) p !0
(bool) true
(lldb) p !7
(bool) false
```

`!0` is true. `!7` is false, because 7 is not zero, so it counts as true, and NOT flips it.

**21. See the number behind the word.** Put `(int)` in front to ask LLDB for the answer as a whole number, the way C stores it:

```
(lldb) p (int)(5 > 3)
(int) 1
```

True is `1`.

**22. Test a boundary by calling your own function.**

```
(lldb) p ticket_price(17)
(int) 8
(lldb) p ticket_price(18)
(int) 12
```

A 17-year-old pays `8`. An 18-year-old pays `12`. The edge is in the right place, and you checked it in two lines.

**23. Test the reach.**

```
(lldb) p ticket_in_reach(2.6f)
(int) 1
(lldb) p ticket_in_reach(2.7f)
(int) 0
```

Exactly 2.6 meters is in reach, because the test is `<=`. At 2.7 meters it is not. A function you call from LLDB hands back a real `int`, so here you see `1` and `0`.

**24. Test the AND.**

```
(lldb) p ticket_can_exit(2.0f, 3)
(int) 1
(lldb) p ticket_can_exit(2.0f, 2)
(int) 0
```

In reach with 3 pieces: `1`. In reach with 2 pieces: `0`.

**25. Ask for some text.**

```
(lldb) p ticket_left_text(1)
(const char *) 0x00000001000009e2 "one piece to go"
```

The type is `const char *`, and LLDB shows the text itself in quotes. (The long number is where that text is kept in memory.)

> **Try it:** type `p ticket_price(64)` and `p ticket_price(65)`. Work both answers out first.

**26. Stop the program.**

```
(lldb) kill
Process 34670 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 3: catch `&&` skipping a call

The main notebook said that when the left side of `&&` is false, the right side is never worked out. Here is the proof. Put a breakpoint on **both** functions in the line

```c
    return ticket_in_reach(distance) && ticket_has_all(pieces);
```

and see which ones are hit.

**27. Set two breakpoints.**

```
(lldb) breakpoint set --name ticket_in_reach
Breakpoint 1: where = ticket`ticket_in_reach + 8 at ticket.c:48:12, address = 0x00000001000006c0
(lldb) breakpoint set --name ticket_has_all
Breakpoint 2: where = ticket`ticket_has_all + 8 at ticket.c:53:12, address = 0x00000001000006e8
```

**28. Run.**

```
(lldb) run
--- Tickets ---
Age 3: free
Age 5: $8
Age 10: $8
Age 30: $12
Age 70: $6
--- The exit ---
Process 34660 launched: '.../ticket' (arm64)
Process 34660 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000006c0 ticket`ticket_in_reach(distance=9) at ticket.c:48:12
   45  	
   46  	int ticket_in_reach(float distance)
   47  	{
-> 48  	    return distance <= TICKET_REACH;
    	           ^
   49  	}
   50  	
   51  	int ticket_has_all(int pieces)
Target 0: (ticket) stopped.
```

The tickets were printed, and then the program stopped in `ticket_in_reach` with `distance=9`. This is the first exit call, `ticket_exit(9.0f, 3)`.

One thing looks odd: the text `Distance 9.0, pieces 3: ` is not on the screen, though the `printf` that prints it has already run. That text does not end in `\n`. Output is kept in a waiting area and shown when a line is complete, so you will see it in a moment.

**29. Ask who called.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x00000001000006c0 ticket`ticket_in_reach(distance=9) at ticket.c:48:12
     frame #1: 0x0000000100000718 ticket`ticket_can_exit(distance=9, pieces=3) at ticket.c:58:12
     frame #2: 0x0000000100000868 ticket`ticket_exit(distance=9, pieces=3) at ticket.c:86:9
     frame #3: 0x00000001000004cc ticket`main_exit at main.c:35:5
     frame #4: 0x0000000100000588 ticket`main at main.c:62:5
     frame #5: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom up: `main` called `main_exit`, which called `ticket_exit`, which called `ticket_can_exit` at line 58, which called `ticket_in_reach`. So you are in the **left** side of the `&&`.

**30. Finish, and see what the left side answers.**

```
(lldb) finish
Process 34660 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $0 = 0

       frame #0: 0x0000000100000718 ticket`ticket_can_exit(distance=9, pieces=3) at ticket.c:58:12
   55  	
   56  	int ticket_can_exit(float distance, int pieces)
   57  	{
-> 58  	    return ticket_in_reach(distance) && ticket_has_all(pieces);
    	           ^
   59  	}
   60  	
   61  	const char *ticket_left_text(int left)
Target 0: (ticket) stopped.
```

`Return value: (int) $0 = 0`. Nine meters is not in reach. The left side of the `&&` is false.

> **Stop and predict:** there is a breakpoint on `ticket_has_all`. The player has all 3 pieces. Will the next `continue` stop there?

**31. Continue.**

```
(lldb) continue
Process 34660 resuming
Process 34660 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000006c0 ticket`ticket_in_reach(distance=9) at ticket.c:48:12
   45  	
   46  	int ticket_in_reach(float distance)
   47  	{
-> 48  	    return distance <= TICKET_REACH;
    	           ^
   49  	}
   50  	
   51  	int ticket_has_all(int pieces)
Target 0: (ticket) stopped.
```

It stopped in `ticket_in_reach` **again**, not in `ticket_has_all`.

**32. Ask who called this time.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x00000001000006c0 ticket`ticket_in_reach(distance=9) at ticket.c:48:12
     frame #1: 0x00000001000007d8 ticket`ticket_why_shut(distance=9, pieces=3) at ticket.c:75:10
     frame #2: 0x000000010000088c ticket`ticket_exit(distance=9, pieces=3) at ticket.c:90:5
     frame #3: 0x00000001000004cc ticket`main_exit at main.c:35:5
     frame #4: 0x0000000100000588 ticket`main at main.c:62:5
     frame #5: 0x0000000198774f90 dyld`start + 6652
```

Frame 1 has changed. The caller is now `ticket_why_shut` at line 75, called from line 90 of `ticket_exit`. So `ticket_can_exit` has already finished and handed back `0`, the `if` on line 86 was false, and the program has moved on to line 90. In between, `ticket_has_all` was **never called**. If it had been, the breakpoint on it would have stopped the program. That is short-circuit evaluation, caught in the act.

**33. Continue to the second exit call.**

```
(lldb) continue
Distance 9.0, pieces 3: too far away
Process 34660 resuming
Process 34660 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000006c0 ticket`ticket_in_reach(distance=2) at ticket.c:48:12
   45  	
   46  	int ticket_in_reach(float distance)
   47  	{
-> 48  	    return distance <= TICKET_REACH;
    	           ^
   49  	}
   50  	
   51  	int ticket_has_all(int pieces)
Target 0: (ticket) stopped.
```

Now the whole first line appears: `Distance 9.0, pieces 3: too far away`. The program has stopped in `ticket_in_reach` once more, with `distance=2`. This is the call `ticket_exit(2.0f, 0)`.

**34. Finish.**

```
(lldb) finish
Process 34660 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $1 = 1

       frame #0: 0x0000000100000718 ticket`ticket_can_exit(distance=2, pieces=0) at ticket.c:58:12
   55  	
   56  	int ticket_can_exit(float distance, int pieces)
   57  	{
-> 58  	    return ticket_in_reach(distance) && ticket_has_all(pieces);
    	           ^
   59  	}
   60  	
   61  	const char *ticket_left_text(int left)
Target 0: (ticket) stopped.
```

`Return value: (int) $1 = 1`. Two meters is in reach. This time the left side is true, so C cannot know the answer yet.

**35. Continue.**

```
(lldb) continue
Process 34660 resuming
Process 34660 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x00000001000006e8 ticket`ticket_has_all(pieces=0) at ticket.c:53:12
   50  	
   51  	int ticket_has_all(int pieces)
   52  	{
-> 53  	    return pieces >= TICKET_PIECES;
    	           ^
   54  	}
   55  	
   56  	int ticket_can_exit(float distance, int pieces)
Target 0: (ticket) stopped.
```

`stop reason = breakpoint 2.1`. This time the program **did** stop in `ticket_has_all`. The left side was true, so the right side had to be worked out.

**36. Check where you are.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x00000001000006e8 ticket`ticket_has_all(pieces=0) at ticket.c:53:12
     frame #1: 0x0000000100000730 ticket`ticket_can_exit(distance=2, pieces=0) at ticket.c:58:41
     frame #2: 0x0000000100000868 ticket`ticket_exit(distance=2, pieces=0) at ticket.c:86:9
     frame #3: 0x00000001000004dc ticket`main_exit at main.c:36:5
     frame #4: 0x0000000100000588 ticket`main at main.c:62:5
     frame #5: 0x0000000198774f90 dyld`start + 6652
(lldb) frame variable
(int) pieces = 0
```

Frame 1 is `ticket_can_exit` at line 58. Look at the last number on that line: column `41`. In step 29 it was column `12`. Column 12 is where `ticket_in_reach` is written on line 58, and column 41 is where `ticket_has_all` is written. LLDB is showing you which half of the `&&` you are in.

**37. Finish.**

```
(lldb) finish
Process 34660 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $2 = 0

       frame #0: 0x0000000100000730 ticket`ticket_can_exit(distance=2, pieces=0) at ticket.c:58:38
   55  	
   56  	int ticket_can_exit(float distance, int pieces)
   57  	{
-> 58  	    return ticket_in_reach(distance) && ticket_has_all(pieces);
    	                                     ^
   59  	}
   60  	
   61  	const char *ticket_left_text(int left)
Target 0: (ticket) stopped.
```

`Return value: (int) $2 = 0`. Zero pieces is not all of them. True AND false is false, so the exit stays shut.

**38. Stop the program.**

```
(lldb) kill
Process 34660 exited with status = 9 (0x00000009) killed
```

| Call | `ticket_in_reach` returned | Was `ticket_has_all` called? |
| ---- | -------------------------- | ---------------------------- |
| `ticket_exit(9.0f, 3)` | 0 | **No.** The answer was already known. |
| `ticket_exit(2.0f, 0)` | 1 | Yes. It returned 0. |

---

## Every step, part 4: watch a `switch` jump

**39. Set a breakpoint on `ticket_left_text` and run.**

```
(lldb) breakpoint set --name ticket_left_text
Breakpoint 1: where = ticket`ticket_left_text + 8 at ticket.c:63:13, address = 0x000000010000075c
(lldb) run
--- Tickets ---
Age 3: free
Age 5: $8
Age 10: $8
Age 30: $12
Age 70: $6
--- The exit ---
Distance 9.0, pieces 3: too far away
Process 34665 launched: '.../ticket' (arm64)
Process 34665 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x000000010000075c ticket`ticket_left_text(left=3) at ticket.c:63:13
   60  	
   61  	const char *ticket_left_text(int left)
   62  	{
-> 63  	    switch (left) {
    	            ^
   64  	    case 1:
   65  	        return "one piece to go";
   66  	    case 2:
Target 0: (ticket) stopped.
```

The first call that reaches this function is `ticket_exit(2.0f, 0)`: in reach, with nothing collected. `TICKET_PIECES - pieces` is 3 - 0, so `left=3`.

```
(lldb) frame variable
(int) left = 3
```

> **Stop and predict:** there is a `case 1:` and a `case 2:`. There is no `case 3:`. Where will one `next` put the arrow?

**40. Step.**

```
(lldb) next
Process 34665 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000007a0 ticket`ticket_left_text(left=3) at ticket.c:69:9
   66  	    case 2:
   67  	        return "two pieces to go";
   68  	    default:
-> 69  	        return "every piece to go";
    	        ^
   70  	    }
   71  	}
   72  	
Target 0: (ticket) stopped.
```

Line 69, under `default:`. The arrow went from line 63 straight to line 69 in **one** step. It did not stop at `case 1:` to ask "is it 1?" and then at `case 2:` to ask "is it 2?", the way an `else if` chain stops at each test. A `switch` looks at the value once and jumps.

**41. Continue to the next call.**

```
(lldb) continue
Distance 2.0, pieces 0: locked, every piece to go
Process 34665 resuming
Process 34665 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x000000010000075c ticket`ticket_left_text(left=2) at ticket.c:63:13
   60  	
   61  	const char *ticket_left_text(int left)
   62  	{
-> 63  	    switch (left) {
    	            ^
   64  	    case 1:
   65  	        return "one piece to go";
   66  	    case 2:
Target 0: (ticket) stopped.
(lldb) frame variable
(int) left = 2
```

The line for 0 pieces was finished with `every piece to go`. Now `left=2`.

**42. Step.**

```
(lldb) next
Process 34665 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000790 ticket`ticket_left_text(left=2) at ticket.c:67:9
   64  	    case 1:
   65  	        return "one piece to go";
   66  	    case 2:
-> 67  	        return "two pieces to go";
    	        ^
   68  	    default:
   69  	        return "every piece to go";
   70  	    }
Target 0: (ticket) stopped.
```

Straight to line 67, under `case 2:`.

**43. Once more.**

```
(lldb) continue
Distance 2.0, pieces 1: locked, two pieces to go
Process 34665 resuming
Process 34665 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x000000010000075c ticket`ticket_left_text(left=1) at ticket.c:63:13
   60  	
   61  	const char *ticket_left_text(int left)
   62  	{
-> 63  	    switch (left) {
    	            ^
   64  	    case 1:
   65  	        return "one piece to go";
   66  	    case 2:
Target 0: (ticket) stopped.
```

```
(lldb) next
Process 34665 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000780 ticket`ticket_left_text(left=1) at ticket.c:65:9
   62  	{
   63  	    switch (left) {
   64  	    case 1:
-> 65  	        return "one piece to go";
    	        ^
   66  	    case 2:
   67  	        return "two pieces to go";
   68  	    default:
Target 0: (ticket) stopped.
```

`left=1`, and the arrow landed on line 65, under `case 1:`.

**44. Stop the program.**

```
(lldb) kill
Process 34665 exited with status = 9 (0x00000009) killed
```

| `left` | The arrow jumped from line 63 to | Label |
| ------ | -------------------------------- | ----- |
| 3 | 69 | `default:` |
| 2 | 67 | `case 2:` |
| 1 | 65 | `case 1:` |

---

## Every step, part 5: `||`, and flipping a flag

**45. Set a breakpoint on `ticket_game_over` and run.**

```
(lldb) breakpoint set --name ticket_game_over
Breakpoint 1: where = ticket`ticket_game_over + 20 at ticket.c:100:12, address = 0x00000001000008cc
(lldb) run
--- Tickets ---
Age 3: free
Age 5: $8
Age 10: $8
Age 30: $12
Age 70: $6
--- The exit ---
Distance 9.0, pieces 3: too far away
Distance 2.0, pieces 0: locked, every piece to go
Distance 2.0, pieces 1: locked, two pieces to go
Distance 2.0, pieces 2: locked, one piece to go
Distance 2.0, pieces 3: open, you win
--- Game over? ---
Process 34675 launched: '.../ticket' (arm64)
Process 34675 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000008cc ticket`ticket_game_over(health=80, won=0) at ticket.c:100:12
   97  	
   98  	int ticket_game_over(int health, int won)
   99  	{
-> 100 	    return won || ticket_is_down(health);
    	           ^
   101 	}
   102 	
   103 	void ticket_status(int health, int won)
Target 0: (ticket) stopped.
```

The program ran through the tickets and the exit, and stopped at the first status call, `ticket_status(80, 0)`.

**46. Look at the variables, and ask the question.**

```
(lldb) frame variable
(int) health = 80
(int) won = 0
(lldb) p won || health <= 0
(bool) false
```

Not won, and health above zero. False OR false is false. Left alone, this call would print `keep playing`.

**47. Flip the flag.**

```
(lldb) expr won = 1
(int) $0 = 1
```

`expr` runs a small piece of C. This one **stores** `1` in `won`. Notice that it is a single `=`: here you really do mean "store". You have just told the program that the player has won.

> **Stop and predict:** what will `ticket_game_over` hand back now? And what will the printed line say for `won`: 0 or 1?

**48. Finish.**

```
(lldb) finish
Process 34675 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $1 = 1

       frame #0: 0x000000010000092c ticket`ticket_status(health=80, won=0) at ticket.c:105:24
   102 	
   103 	void ticket_status(int health, int won)
   104 	{
-> 105 	    const char *text = ticket_game_over(health, won) ? "game over" : "keep playing";
    	                       ^
   106 	    printf("Health %d, won %d: %s\n", health, won, text);
   107 	}
Target 0: (ticket) stopped.
```

`Return value: (int) $1 = 1`. Game over. Now read the `frame #0` line: `ticket_status(health=80, won=0)`. In `ticket_status`, `won` is still `0`. You changed the copy that belongs to `ticket_game_over`. The caller has its own.

**49. Continue.**

```
(lldb) continue
Health 80, won 0: game over
Process 34675 resuming
Process 34675 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000008cc ticket`ticket_game_over(health=0, won=0) at ticket.c:100:12
   97  	
   98  	int ticket_game_over(int health, int won)
   99  	{
-> 100 	    return won || ticket_is_down(health);
    	           ^
   101 	}
   102 	
   103 	void ticket_status(int health, int won)
Target 0: (ticket) stopped.
```

`Health 80, won 0: game over`. That line is a contradiction: not won, plenty of health, and yet the game is over. It is the mark your change left. `ticket_status` printed its own `won`, which is `0`, next to the answer that came from the copy you set to `1`.

The program has stopped at the next call: health `0`, not won.

**50. Step into the right side of the `||`.**

```
(lldb) frame variable
(int) health = 0
(int) won = 0
```

```
(lldb) step
Process 34675 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x00000001000008a4 ticket`ticket_is_down(health=0) at ticket.c:95:12
   92  	
   93  	int ticket_is_down(int health)
   94  	{
-> 95  	    return health <= 0;
    	           ^
   96  	}
   97  	
   98  	int ticket_game_over(int health, int won)
Target 0: (ticket) stopped.
```

`won` is `0`, so the left side of the `||` is false, and C has to work out the right side. `step` took you into `ticket_is_down`, with `health=0`.

**51. Step back out, and finish.**

```
(lldb) step
Process 34675 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x00000001000008e8 ticket`ticket_game_over(health=0, won=0) at ticket.c:100:16
   97  	
   98  	int ticket_game_over(int health, int won)
   99  	{
-> 100 	    return won || ticket_is_down(health);
    	               ^
   101 	}
   102 	
   103 	void ticket_status(int health, int won)
Target 0: (ticket) stopped.
(lldb) finish
Process 34675 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $2 = 1

       frame #0: 0x000000010000092c ticket`ticket_status(health=0, won=0) at ticket.c:105:24
   102 	
   103 	void ticket_status(int health, int won)
   104 	{
-> 105 	    const char *text = ticket_game_over(health, won) ? "game over" : "keep playing";
    	                       ^
   106 	    printf("Health %d, won %d: %s\n", health, won, text);
   107 	}
Target 0: (ticket) stopped.
```

`Return value: (int) $2 = 1`. Zero health counts as down, because the test is `<= 0`.

**52. Remove the breakpoint and let the program end.**

```
(lldb) breakpoint delete 1
1 breakpoints deleted; 0 breakpoint locations disabled.
(lldb) continue
Health 0, won 0: game over
Health -5, won 0: game over
Health 80, won 1: game over
Process 34675 resuming
Process 34675 exited with status = 0 (0x00000000)
```

The last three lines are the normal ones. `exited with status = 0` is the `0` from `return 0;` in `main`.

**53. Catch `||` skipping a call.** `ticket_status` is called four times. Start again, put a breakpoint on `ticket_is_down`, and count how many times it is hit.

```
(lldb) breakpoint set --name ticket_is_down
Breakpoint 1: where = ticket`ticket_is_down + 8 at ticket.c:95:12, address = 0x00000001000008a4
(lldb) run
--- Tickets ---
Age 3: free
Age 5: $8
Age 10: $8
Age 30: $12
Age 70: $6
--- The exit ---
Distance 9.0, pieces 3: too far away
Distance 2.0, pieces 0: locked, every piece to go
Distance 2.0, pieces 1: locked, two pieces to go
Distance 2.0, pieces 2: locked, one piece to go
Distance 2.0, pieces 3: open, you win
--- Game over? ---
Process 34680 launched: '.../ticket' (arm64)
Process 34680 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000008a4 ticket`ticket_is_down(health=80) at ticket.c:95:12
   92  	
   93  	int ticket_is_down(int health)
   94  	{
-> 95  	    return health <= 0;
    	           ^
   96  	}
   97  	
   98  	int ticket_game_over(int health, int won)
Target 0: (ticket) stopped.
```

```
(lldb) continue
Health 80, won 0: keep playing
Process 34680 resuming
Process 34680 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000008a4 ticket`ticket_is_down(health=0) at ticket.c:95:12
   92  	
   93  	int ticket_is_down(int health)
   94  	{
-> 95  	    return health <= 0;
    	           ^
   96  	}
   97  	
   98  	int ticket_game_over(int health, int won)
Target 0: (ticket) stopped.
```

```
(lldb) continue
Health 0, won 0: game over
Process 34680 resuming
Process 34680 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000008a4 ticket`ticket_is_down(health=-5) at ticket.c:95:12
   92  	
   93  	int ticket_is_down(int health)
   94  	{
-> 95  	    return health <= 0;
    	           ^
   96  	}
   97  	
   98  	int ticket_game_over(int health, int won)
Target 0: (ticket) stopped.
```

```
(lldb) continue
Health -5, won 0: game over
Health 80, won 1: game over
Process 34680 resuming
Process 34680 exited with status = 0 (0x00000000)
(lldb) quit
```

Three stops, with `health=80`, `health=0` and `health=-5`. After the third `continue`, two lines were printed and the program ended. The fourth call, `ticket_status(80, 1)`, printed its line **without** stopping. `won` was `1`, the left side of the `||` was true, and `ticket_is_down` was never called.

| Call | `won` | Was `ticket_is_down` called? |
| ---- | ----- | ---------------------------- |
| `ticket_status(80, 0)` | 0 | Yes |
| `ticket_status(0, 0)` | 0 | Yes |
| `ticket_status(-5, 0)` | 0 | Yes |
| `ticket_status(80, 1)` | 1 | **No.** The answer was already known. |

---

## What you saw

| You did | You saw |
| ------- | ------- |
| `next` on an `if` that was true | The arrow go into the block |
| `next` on an `if` that was false | The arrow jump over the block to the `else if`, or past it |
| `p age < 5` | LLDB work out a condition and answer `true` or `false` |
| `p ticket_price(17)` and `p ticket_price(18)` | A boundary tested in two lines, with no new code |
| Breakpoints on both sides of an `&&` | The right side skipped when the left side was false |
| `next` on a `switch` | One jump, straight to the matching label |
| `expr won = 1` | A flag flipped while the program ran, and a different branch taken |
| A breakpoint on the right side of an `\|\|` | Three stops for four calls |

A decision is not magic. The program works out a `1` or a `0`, and then it either runs the next block or jumps over it. You have now watched it do both.

Clean up before you go:

```
rm -rf ticket ticket.dSYM
```

---

Next: [Week 5](../WEEK005/WEEK005.md).
