# Week 5a: Every Line and Every Step in LLDB

This is the second notebook of [Week 5](WEEK005.md), *Doing It Again: while and for Loops*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**. This time you will ride round a loop one line at a time, watch a counter climb, see a total build up, stop a loop on exactly the pass you want with a **conditional breakpoint**, and catch an infinite loop in the act.

---

## The source code

The comment blocks (the file headers and the Doxygen comments) are left out here to keep the listings short. The line numbers on the left are the **real** line numbers in the full files, comments included, so they match what LLDB prints.

### `count.h`

```c
10  #ifndef COUNT_H
11  #define COUNT_H
12
14  #define COUNT_SPEED 2
15
21  void count_up(int last);
22
28  void count_down(int first);
29
35  void count_once(int first);
36
43  void count_skip(int last, int skip);
44
51  void count_stop(int last, int stop);
52
58  int count_sum(int last);
59
66  int count_hits(int health, int damage);
67
74  void count_grid(int rows, int cols);
75
81  void count_frames(int frames);
82
83  #endif /* COUNT_H */
```

### `count.c`

```c
10  #include "count.h"
11
12  #include <stdio.h>
13
14  void count_up(int last)
15  {
16      printf("up:    ");
17      for (int i = 1; i <= last; i++) {
18          printf("%d ", i);
19      }
20      printf("\n");
21  }
22
23  void count_down(int first)
24  {
25      int n = first;
26      printf("down:  ");
27      while (n >= 1) {
28          printf("%d ", n);
29          n--;
30      }
31      printf("liftoff\n");
32  }
33
34  void count_once(int first)
35  {
36      int n = first;
37      printf("once:  ");
38      do {
39          printf("%d ", n);
40          n--;
41      } while (n >= 1);
42      printf("\n");
43  }
44
45  void count_skip(int last, int skip)
46  {
47      printf("skip:  ");
48      for (int i = 1; i <= last; i++) {
49          if (i == skip) continue;
50          printf("%d ", i);
51      }
52      printf("\n");
53  }
54
55  void count_stop(int last, int stop)
56  {
57      printf("stop:  ");
58      for (int i = 1; i <= last; i++) {
59          if (i == stop) break;
60          printf("%d ", i);
61      }
62      printf("\n");
63  }
64
65  int count_sum(int last)
66  {
67      int total = 0;
68      for (int i = 1; i <= last; i++) {
69          total += i;
70      }
71      return total;
72  }
73
74  int count_hits(int health, int damage)
75  {
76      int hits = 0;
77      while (health > 0) {
78          health -= damage;
79          hits++;
80      }
81      return hits;
82  }
83
84  void count_grid(int rows, int cols)
85  {
86      for (int row = 0; row < rows; row++) {
87          for (int col = 0; col < cols; col++) {
88              printf("# ");
89          }
90          printf("\n");
91      }
92  }
93
99  static int count_update(int x)
100 {
101     return x + COUNT_SPEED;
102 }
103
110 static void count_draw(int frame, int x)
111 {
112     printf("frame %d  x = %d  |", frame, x);
113     for (int i = 0; i < x; i++) {
114         printf(" ");
115     }
116     printf("@\n");
117 }
118
119 void count_frames(int frames)
120 {
121     int x = 0;
122     for (int frame = 1; frame <= frames; frame++) {
123         x = count_update(x);
124         count_draw(frame, x);
125     }
126 }
```

### `main.c`

```c
10  #include "count.h"
11
12  #include <stdio.h>
13
18  static void main_counts(void)
19  {
20      count_up(5);
21      count_down(5);
22      count_once(0);
23      count_skip(6, 3);
24      count_stop(6, 4);
25  }
26
31  static void main_totals(void)
32  {
33      printf("sum:   %d\n", count_sum(10));
34      printf("hits:  %d\n", count_hits(100, 35));
35  }
36
41  int main(void)
42  {
43      main_counts();
44      main_totals();
45      count_grid(3, 5);
46      count_frames(4);
47      return 0;
48  }
```

---

## Every line in words

### `count.h`

- **`#ifndef COUNT_H`** If the name `COUNT_H` has not been defined yet, keep reading. If it has, skip to `#endif`.
- **`#define COUNT_H`** Define the name `COUNT_H`, so that a second paste of this header is skipped.
- **`#define COUNT_SPEED 2`** From now on, swap the name `COUNT_SPEED` for the number `2`: the dot moves two spaces per frame.
- **`void count_up(int last);`** Declares a function that takes the last number to print and hands back nothing.
- **`void count_down(int first);`** Declares a function that takes the first number of a countdown and hands back nothing.
- **`void count_once(int first);`** Declares a function with the same signature, whose loop always runs at least once.
- **`void count_skip(int last, int skip);`** Declares a function that takes a last number and a number to leave out.
- **`void count_stop(int last, int stop);`** Declares a function that takes a last number and a number at which to stop early.
- **`int count_sum(int last);`** Declares a function that takes a last number and hands back a whole number: the sum.
- **`int count_hits(int health, int damage);`** Declares a function that takes two whole numbers and hands back the number of hits.
- **`void count_grid(int rows, int cols);`** Declares a function that takes the size of a grid and hands back nothing.
- **`void count_frames(int frames);`** Declares a function that takes a number of frames to run and hands back nothing.
- **`#endif /* COUNT_H */`** Ends the part that the include guard can skip.

### `count.c`

- **`#include "count.h"`** Pastes in this module's own header: the constant and the nine declarations.
- **`#include <stdio.h>`** Pastes in the system header that declares `printf`.

`count_up`:

- **`void count_up(int last)`** Begins the definition of `count_up`. Its one parameter is `last`.
- **`{`** Begins its body.
- **`printf("up:    ");`** Prints the label, with no new line after it.
- **`for (int i = 1; i <= last; i++) {`** Makes `i` and sets it to 1. Goes round as long as `i` is at most `last`. Adds one to `i` after each pass.
- **`printf("%d ", i);`** The loop's body: prints the counter and a space.
- **`}`** Ends the loop's body. The step runs, then the condition is checked again.
- **`printf("\n");`** After the loop: ends the line of output.
- **`}`** Ends the function. Control goes back to the caller.

`count_down`:

- **`void count_down(int first)`** Begins the definition of `count_down`. Its one parameter is `first`.
- **`int n = first;`** Makes a working copy of the parameter for the loop to change.
- **`printf("down:  ");`** Prints the label.
- **`while (n >= 1) {`** Checks the condition. If `n` is 1 or more, runs the body. If not, skips past the closing brace.
- **`printf("%d ", n);`** Prints `n` and a space.
- **`n--;`** Takes one away from `n`. This is the step that moves the loop toward its end.
- **`}`** Ends the body. Control jumps back up to the `while` line.
- **`printf("liftoff\n");`** After the loop: prints `liftoff` and ends the line.

`count_once`:

- **`void count_once(int first)`** Begins the definition of `count_once`.
- **`int n = first;`** Makes a working copy of the parameter.
- **`printf("once:  ");`** Prints the label.
- **`do {`** Begins a loop whose body runs straight away, with no check first.
- **`printf("%d ", n);`** Prints `n` and a space.
- **`n--;`** Takes one away from `n`.
- **`} while (n >= 1);`** Ends the body and only now checks the condition. If it is true, jumps back up to `do`.
- **`printf("\n");`** After the loop: ends the line of output.

`count_skip`:

- **`void count_skip(int last, int skip)`** Begins the definition of `count_skip`. Its parameters are `last` and `skip`.
- **`printf("skip:  ");`** Prints the label.
- **`for (int i = 1; i <= last; i++) {`** Counts `i` from 1 to `last`.
- **`if (i == skip) continue;`** If the counter is the number to leave out, abandons this pass and goes to the step.
- **`printf("%d ", i);`** Otherwise prints the counter and a space.
- **`printf("\n");`** After the loop: ends the line of output.

`count_stop`:

- **`void count_stop(int last, int stop)`** Begins the definition of `count_stop`. Its parameters are `last` and `stop`.
- **`printf("stop:  ");`** Prints the label.
- **`for (int i = 1; i <= last; i++) {`** Counts `i` from 1 toward `last`.
- **`if (i == stop) break;`** If the counter is the stopping number, leaves the loop at once.
- **`printf("%d ", i);`** Otherwise prints the counter and a space.
- **`printf("\n");`** After the loop, however it ended: ends the line of output.

`count_sum`:

- **`int count_sum(int last)`** Begins the definition of `count_sum`. It hands back an `int`.
- **`int total = 0;`** Makes the accumulator and starts it at zero.
- **`for (int i = 1; i <= last; i++) {`** Counts `i` from 1 to `last`.
- **`total += i;`** Adds the counter to the running total.
- **`return total;`** After the loop: ends the function and hands the total back.

`count_hits`:

- **`int count_hits(int health, int damage)`** Begins the definition of `count_hits`. Its parameters are `health` and `damage`.
- **`int hits = 0;`** Makes the counter of hits and starts it at zero.
- **`while (health > 0) {`** Goes round as long as there is health left.
- **`health -= damage;`** Takes one hit's damage away from the health.
- **`hits++;`** Counts the hit.
- **`return hits;`** After the loop: hands back the number of hits.

`count_grid`:

- **`void count_grid(int rows, int cols)`** Begins the definition of `count_grid`. Its parameters are `rows` and `cols`.
- **`for (int row = 0; row < rows; row++) {`** The outer loop: one pass for each row, with `row` counting from 0.
- **`for (int col = 0; col < cols; col++) {`** The inner loop: one pass for each mark in the row, with `col` starting again from 0.
- **`printf("# ");`** Prints one mark and a space.
- **`}`** Ends the inner loop's body.
- **`printf("\n");`** After the inner loop, still inside the outer one: ends the row.
- **`}`** Ends the outer loop's body.

`count_update`:

- **`static int count_update(int x)`** Begins a private helper that takes a position and hands back a position.
- **`return x + COUNT_SPEED;`** Adds the speed, 2, to the position and hands the answer back.

`count_draw`:

- **`static void count_draw(int frame, int x)`** Begins a private helper that takes a frame number and a position.
- **`printf("frame %d  x = %d  |", frame, x);`** Prints the frame number, the position, and a wall.
- **`for (int i = 0; i < x; i++) {`** Goes round exactly `x` times.
- **`printf(" ");`** Prints one space.
- **`printf("@\n");`** After the loop: prints the dot and ends the line.

`count_frames`:

- **`void count_frames(int frames)`** Begins the definition of `count_frames`.
- **`int x = 0;`** Makes the dot's position, before the loop, so that it lasts from frame to frame.
- **`for (int frame = 1; frame <= frames; frame++) {`** One pass for each frame, with `frame` counting from 1.
- **`x = count_update(x);`** Update: works out the new position from the old one and stores it back in `x`.
- **`count_draw(frame, x);`** Draw: prints this frame.

### `main.c`

- **`#include "count.h"`** Pastes in the declarations of the `count` functions.
- **`#include <stdio.h>`** Pastes in the declaration of `printf`, which `main_totals` calls.
- **`static void main_counts(void)`** Begins a private helper of `main.c`.
- **`count_up(5);`** Counts up from 1 to 5.
- **`count_down(5);`** Counts down from 5 to 1.
- **`count_once(0);`** Runs the `do ... while` loop starting at 0, where its condition is false from the start.
- **`count_skip(6, 3);`** Counts from 1 to 6, leaving out 3.
- **`count_stop(6, 4);`** Counts from 1 toward 6, stopping at 4.
- **`static void main_totals(void)`** Begins a second private helper.
- **`printf("sum:   %d\n", count_sum(10));`** Calls `count_sum(10)` and prints the value it returns.
- **`printf("hits:  %d\n", count_hits(100, 35));`** Calls `count_hits(100, 35)` and prints the value it returns.
- **`int main(void)`** Begins `main`, the function the computer calls first.
- **`main_counts();`** Runs the five loops that print a row of numbers.
- **`main_totals();`** Prints the two answers.
- **`count_grid(3, 5);`** Prints a grid of 3 rows and 5 columns.
- **`count_frames(4);`** Runs the pretend game for 4 frames.
- **`return 0;`** Ends `main` and hands zero back to macOS.

### `Makefile`

- **`PROGRAM := count`** The name of the program to build.
- **`CC := cc`** The compiler to use.
- **`CFLAGS := -std=c17 -Wall -Wextra`** The options for the compiler: the C17 rules, and the warnings turned on.
- **`SOURCES := main.c count.c`** Every `.c` file of the program.
- **`HEADERS := count.h`** The header that the `.c` files share.
- **`all: $(PROGRAM)`** Typing `make` builds `count`.
- **`$(PROGRAM): $(SOURCES) $(HEADERS)`** `count` must be rebuilt when any of the three files is newer than it.
- **`$(CC) $(CFLAGS) $(SOURCES) -o $@`** The command: compile both `.c` files and link them into `count`.
- **`clean:`** and **`rm -f $(PROGRAM)`** Typing `make clean` deletes the built program.
- **`.PHONY: all clean`** Says that `all` and `clean` are jobs, not files.

### `build.sh`

- **`#!/bin/bash`** Run this script with `bash`.
- **`set -euo pipefail`** Stop at the first command that fails.
- **`HERE="$(cd "$(dirname "$0")" && pwd)"`** Work out the folder this script lives in.
- **`PROGRAM="count"`** The name of the program to build.
- **`SOURCES="main.c count.c"`** Every `.c` file of the program.
- **`cd "$HERE"`** Move into that folder.
- **`cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"`** Compile both `.c` files and link them into `count`.
- **`echo "Built: $PROGRAM"`** Print a line to say the build worked.

---

## How to open the program in LLDB

LLDB needs extra notes inside the program that tie each piece of machine code back to a line of your source. The `-g` flag tells the compiler to add them. From the `WEEK005` folder, build both `.c` files with `-g`:

```
cc -g -std=c17 -Wall -Wextra main.c count.c -o count
```

Then open the program in LLDB:

```
lldb ./count
```

LLDB answers with its prompt, `(lldb)`. Nothing is running yet.

Things to know before you start:

- LLDB prints the full path of your program. In the output below, that path is cut short to `...`.
- The process number after the word `Process`, and the long numbers that start with `0x`, will be different on your Mac.
- Each part below was recorded in a fresh LLDB session, so the breakpoint numbers start again at 1. If you do them all in one session, your numbers will be higher. Type `breakpoint list` to see yours.
- Your program's own output and LLDB's messages share one screen, so a line that the program prints may show up a line earlier or later than it does here.
- Building with `-g` also leaves a folder called `count.dSYM` next to the program. When you have finished, remove both with `rm -rf count count.dSYM`.

---

## The commands you will use

| Command | Short form | What it does |
| ------- | ---------- | ------------ |
| `breakpoint set --name count_up` | `b count_up` | Stop when the function `count_up` starts |
| `breakpoint set --file count.c --line 69` | `b count.c:69` | Stop at one line of one file |
| `breakpoint set ... --condition 'i == 7'` | | Stop there **only** when the condition is true |
| `breakpoint modify --condition '...' 1` | | Change the condition of breakpoint 1 |
| `breakpoint list` | `br l` | Show every breakpoint and how often it was hit |
| `breakpoint delete 1` | | Remove breakpoint 1 |
| `run` | `r` | Start the program |
| `next` | `n` | Run one line |
| `continue` | `c` | Run until the next breakpoint, or the end |
| `frame variable` | `fr v` | Show the parameters and local variables of this function |
| `p total + i` | | Work out and print a value |
| `expr x = 20` | | Change a variable while the program is stopped |
| `watchpoint set variable total` | | Stop whenever `total` changes |
| `finish` | | Run to the end of this function and show what it returns |
| `bt` | | Show the call stack |
| `kill` | | Stop the program |
| `quit` | `q` | Leave LLDB |

In Week 3a the big idea was `next` against `step`. This week it is `next` against `continue`, and the **condition** that makes `continue` land exactly where you want.

---

## Every step, part 1: ride round a `for` loop

**1. Set a breakpoint on `count_up`.**

```
(lldb) breakpoint set --name count_up
Breakpoint 1: where = count`count_up + 16 at count.c:16:5, address = 0x0000000100000560
```

LLDB will stop at `count.c` line 16, the first line of the body of `count_up`.

**2. Run.**

```
(lldb) run
Process 34023 launched: '.../count' (arm64)
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000560 count`count_up(last=5) at count.c:16:5
   13  	
   14  	void count_up(int last)
   15  	{
-> 16  	    printf("up:    ");
    	    ^
   17  	    for (int i = 1; i <= last; i++) {
   18  	        printf("%d ", i);
   19  	    }
Target 0: (count) stopped.
```

The arrow `->` marks the line that will run **next**. The `frame #0` line shows `count_up(last=5)`: the argument `5` from `main_counts` has been copied into the parameter.

**3. Look at the variables.**

```
(lldb) frame variable
(int) last = 5
```

There is only `last`. The counter `i` is not in the list, because the `for` loop has not started yet. `i` does not exist.

**4. Step to the `for` line.**

```
(lldb) next
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000056c count`count_up(last=5) at count.c:17:14
   14  	void count_up(int last)
   15  	{
   16  	    printf("up:    ");
-> 17  	    for (int i = 1; i <= last; i++) {
    	             ^
   18  	        printf("%d ", i);
   19  	    }
   20  	    printf("\n");
Target 0: (count) stopped.
```

Line 16 ran, but **nothing appeared on the screen**. The label `up:    ` has no `\n` at its end, and `printf` saves up text until a line is finished. It is waiting in a queue. You will see it arrive in step 13.

Look at the small `^` under line 17. It points at `i` in `int i = 1`. LLDB is about to run the **init**.

**5. Step into the body.**

```
(lldb) next
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000058c count`count_up(last=5) at count.c:18:23
   15  	{
   16  	    printf("up:    ");
   17  	    for (int i = 1; i <= last; i++) {
-> 18  	        printf("%d ", i);
    	                      ^
   19  	    }
   20  	    printf("\n");
   21  	}
Target 0: (count) stopped.
```

One `next` ran the init **and** the first check of the condition. `1 <= 5` was true, so the arrow is now on line 18, inside the body.

```
(lldb) frame variable
(int) last = 5
(int) i = 1
```

`i` has appeared, and it is `1`.

**6. Finish the first pass.**

```
(lldb) next
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005a4 count`count_up(last=5) at count.c:19:5
   16  	    printf("up:    ");
   17  	    for (int i = 1; i <= last; i++) {
   18  	        printf("%d ", i);
-> 19  	    }
    	    ^
   20  	    printf("\n");
   21  	}
   22  	
Target 0: (count) stopped.
```

The arrow is on the closing brace of the loop, line 19. The `printf` ran. Still nothing on the screen: no new line yet.

**7. Go back up.**

> **Stop and predict:** the arrow is at the bottom of the loop. Which line does it go to next, and which of the three parts of the `for` will run?

```
(lldb) next
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005a8 count`count_up(last=5) at count.c:17:33
   14  	void count_up(int last)
   15  	{
   16  	    printf("up:    ");
-> 17  	    for (int i = 1; i <= last; i++) {
    	                                ^
   18  	        printf("%d ", i);
   19  	    }
   20  	    printf("\n");
Target 0: (count) stopped.
```

The arrow **jumped back up** to line 17. This is the moment that makes a loop a loop. Now look at the `^`. Before, it pointed at `i` in the init. Now it sits under `i++`. LLDB is showing you the **step**, about to run. The init is not run again.

```
(lldb) frame variable i
(int) i = 1
```

`i` is still `1`, because the step has not run yet.

**8. Run the step and the condition.**

```
(lldb) next
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000058c count`count_up(last=5) at count.c:18:23
   15  	{
   16  	    printf("up:    ");
   17  	    for (int i = 1; i <= last; i++) {
-> 18  	        printf("%d ", i);
    	                      ^
   19  	    }
   20  	    printf("\n");
   21  	}
Target 0: (count) stopped.
```

```
(lldb) frame variable i
(int) i = 2
```

That one `next` ran `i++` and then the condition, `2 <= 5`. It was true, so you are back in the body with `i` at `2`. You have been all the way round once:

| Arrow on | `^` under | What is about to run |
| -------- | --------- | -------------------- |
| Line 17 | `i` in `int i = 1` | The init, then the condition |
| Line 18 | | The body |
| Line 19 | `}` | The end of the body |
| Line 17 | `i++` | The step, then the condition |
| Line 18 | | The body again |

**9. Keep going.** Type `next` nine more times. The arrow goes 19, 17, 18 three more times. Each time it lands on line 18, `i` is one bigger. After the ninth `next`:

```
(lldb) next
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000058c count`count_up(last=5) at count.c:18:23
   15  	{
   16  	    printf("up:    ");
   17  	    for (int i = 1; i <= last; i++) {
-> 18  	        printf("%d ", i);
    	                      ^
   19  	    }
   20  	    printf("\n");
   21  	}
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) last = 5
(int) i = 5
```

`i` is `5`. This is the last pass.

**10. Finish the last pass.**

```
(lldb) next
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005a4 count`count_up(last=5) at count.c:19:5
   16  	    printf("up:    ");
   17  	    for (int i = 1; i <= last; i++) {
   18  	        printf("%d ", i);
-> 19  	    }
    	    ^
   20  	    printf("\n");
   21  	}
   22  	
Target 0: (count) stopped.
```

```
(lldb) next
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005a8 count`count_up(last=5) at count.c:17:33
   14  	void count_up(int last)
   15  	{
   16  	    printf("up:    ");
-> 17  	    for (int i = 1; i <= last; i++) {
    	                                ^
   18  	        printf("%d ", i);
   19  	    }
   20  	    printf("\n");
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) last = 5
(int) i = 5
```

Back on line 17, with the `^` under `i++` and `i` still at `5`.

**11. Leave the loop.**

> **Stop and predict:** the step will make `i` equal to 6. Then the condition is `6 <= 5`. Where will the arrow go?

```
(lldb) next
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005b8 count`count_up(last=5) at count.c:20:5
   17  	    for (int i = 1; i <= last; i++) {
   18  	        printf("%d ", i);
   19  	    }
-> 20  	    printf("\n");
    	    ^
   21  	}
   22  	
   23  	void count_down(int first)
Target 0: (count) stopped.
```

The arrow did **not** go to line 18. The condition was false, so the program skipped the body and landed on line 20, the first line after the loop.

**12. Look for `i`.**

```
(lldb) frame variable
(int) last = 5
```

`i` is gone. Only `last` is left. The counter's scope was the loop, and the loop is over. This is why the compiler refused `printf("%d\n", i);` after a loop in the main notebook.

**13. Print the line.**

```
(lldb) next
up:    1 2 3 4 5 
Process 34023 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000005c4 count`count_up(last=5) at count.c:21:1
   18  	        printf("%d ", i);
   19  	    }
   20  	    printf("\n");
-> 21  	}
    	^
   22  	
   23  	void count_down(int first)
   24  	{
Target 0: (count) stopped.
```

There it is: `up:    1 2 3 4 5`. The `\n` on line 20 finished the line, and everything that had been waiting came out together.

**14. Stop the program.**

```
(lldb) kill
Process 34023 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 2: watch a total build up

Stepping with `next` shows every line, but it is slow. A breakpoint **inside** a loop, with `continue`, takes you round one whole pass at a time.

**15. Set a breakpoint on line 69 of `count.c`.** That is `total += i;`, the body of the loop in `count_sum`.

```
(lldb) breakpoint set --file count.c --line 69
Breakpoint 1: where = count`count_sum + 44 at count.c:69:18, address = 0x0000000100000824
```

**16. Run.**

```
(lldb) run
up:    1 2 3 4 5 
down:  5 4 3 2 1 liftoff
once:  0 
skip:  1 2 4 5 6 
stop:  1 2 3 
Process 34032 launched: '.../count' (arm64)
Process 34032 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000824 count`count_sum(last=10) at count.c:69:18
   66  	{
   67  	    int total = 0;
   68  	    for (int i = 1; i <= last; i++) {
-> 69  	        total += i;
    	                 ^
   70  	    }
   71  	    return total;
   72  	}
Target 0: (count) stopped.
```

The first five lines of output have been printed, because those functions ran before `count_sum` was called. Now you are stopped inside the loop, on its first pass.

```
(lldb) frame variable
(int) last = 10
(int) total = 0
(int) i = 1
```

`total` is `0` and `i` is `1`. Line 69 has not run yet.

**17. Go round once.**

```
(lldb) continue
Process 34032 resuming
Process 34032 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000824 count`count_sum(last=10) at count.c:69:18
   66  	{
   67  	    int total = 0;
   68  	    for (int i = 1; i <= last; i++) {
-> 69  	        total += i;
    	                 ^
   70  	    }
   71  	    return total;
   72  	}
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) last = 10
(int) total = 1
(int) i = 2
```

`continue` ran the rest of the pass, the step and the condition, and stopped at the same breakpoint again. `total` is now `1`, and `i` is `2`.

**18. Go round twice more.** You can ask `frame variable` for just the names you want.

```
(lldb) continue
Process 34032 resuming
Process 34032 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000824 count`count_sum(last=10) at count.c:69:18
   66  	{
   67  	    int total = 0;
   68  	    for (int i = 1; i <= last; i++) {
-> 69  	        total += i;
    	                 ^
   70  	    }
   71  	    return total;
   72  	}
Target 0: (count) stopped.
```

```
(lldb) frame variable i total
(int) i = 3
(int) total = 3
```

```
(lldb) continue
Process 34032 resuming
Process 34032 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000824 count`count_sum(last=10) at count.c:69:18
   66  	{
   67  	    int total = 0;
   68  	    for (int i = 1; i <= last; i++) {
-> 69  	        total += i;
    	                 ^
   70  	    }
   71  	    return total;
   72  	}
Target 0: (count) stopped.
```

```
(lldb) frame variable i total
(int) i = 4
(int) total = 6
```

Put those four stops side by side with the trace table from Part 10 of the main notebook:

| Stop | `i` | `total` (before `total += i` runs) |
| ---- | --- | ---------------------------------- |
| 1 | 1 | 0 |
| 2 | 2 | 1 |
| 3 | 3 | 3 |
| 4 | 4 | 6 |

It is the same table. You filled it in by hand. Now the computer has filled it in for you.

**19. Ask how many times the breakpoint has been hit.**

```
(lldb) breakpoint list
Current breakpoints:
1: file = 'count.c', line = 69, exact_match = 0, locations = 1, resolved = 1, hit count = 4
  1.1: where = count`count_sum + 44 at count.c:69:18, address = 0x0000000100000824, resolved, hit count = 4 
```

`hit count = 4`. LLDB keeps count of the passes for you.

**20. Stop the program.**

```
(lldb) kill
Process 34032 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 3: a breakpoint with a condition

This loop runs 10 times. A loop in the game may run thousands of times. If the bug is on pass 700, you do not want to type `continue` 699 times. A **conditional breakpoint** is a breakpoint that stops only when a condition you give it is true.

**21. Set the same breakpoint, with a condition.**

```
(lldb) breakpoint set --file count.c --line 69 --condition 'i == 7'
Breakpoint 1: where = count`count_sum + 44 at count.c:69:18, address = 0x0000000100000824
```

The condition goes in single quotes. It is written in C, with the same `==` you use in an `if`. It may use any variable that the line can see.

**22. Run.**

```
(lldb) run
up:    1 2 3 4 5 
down:  5 4 3 2 1 liftoff
once:  0 
skip:  1 2 4 5 6 
stop:  1 2 3 
Process 34049 launched: '.../count' (arm64)
Process 34049 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000824 count`count_sum(last=10) at count.c:69:18
   66  	{
   67  	    int total = 0;
   68  	    for (int i = 1; i <= last; i++) {
-> 69  	        total += i;
    	                 ^
   70  	    }
   71  	    return total;
   72  	}
Target 0: (count) stopped.
```

One `run`, one stop. Which pass is this?

```
(lldb) frame variable
(int) last = 10
(int) total = 21
(int) i = 7
```

`i` is `7`. LLDB went through this breakpoint six times before, checked `i == 7` each time, found it false, and kept going without telling you. On the seventh it was true.

`total` is `21`. Check it: 1 + 2 + 3 + 4 + 5 + 6 = 21. The first six passes really did run.

**23. Ask LLDB what `total` is about to become.**

```
(lldb) p total + i
(int) 28
```

`p` did the sum, 21 + 7, without changing anything. Now let the program do it:

```
(lldb) next
Process 34049 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000834 count`count_sum(last=10) at count.c:70:5
   67  	    int total = 0;
   68  	    for (int i = 1; i <= last; i++) {
   69  	        total += i;
-> 70  	    }
    	    ^
   71  	    return total;
   72  	}
   73  	
Target 0: (count) stopped.
```

```
(lldb) next
Process 34049 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000838 count`count_sum(last=10) at count.c:68:33
   65  	int count_sum(int last)
   66  	{
   67  	    int total = 0;
-> 68  	    for (int i = 1; i <= last; i++) {
    	                                ^
   69  	        total += i;
   70  	    }
   71  	    return total;
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) last = 10
(int) total = 28
(int) i = 7
```

`total` is `28`, as `p` said it would be. `i` is still `7`, and the `^` is under `i++`: the step is next.

**24. Look at the breakpoint.**

```
(lldb) breakpoint list
Current breakpoints:
1: file = 'count.c', line = 69, exact_match = 0, locations = 1, resolved = 1, hit count = 1
Condition: i == 7

  1.1: where = count`count_sum + 44 at count.c:69:18, address = 0x0000000100000824, resolved, hit count = 1 
```

The line `Condition: i == 7` shows the rule. `hit count = 1`: only the pass where the condition was true is counted as a hit.

**25. Finish the function.**

```
(lldb) finish
Process 34049 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $0 = 55

       frame #0: 0x0000000100000508 count`main_totals at main.c:33:5
   30  	 */
   31  	static void main_totals(void)
   32  	{
-> 33  	    printf("sum:   %d\n", count_sum(10));
    	    ^
   34  	    printf("hits:  %d\n", count_hits(100, 35));
   35  	}
   36  	
Target 0: (count) stopped.
```

`Return value: (int) $0 = 55`. The loop ran its last three passes, and `count_sum` handed back the sum of 1 to 10. The breakpoint did not stop you again, because `i` was never 7 again.

**26. Stop the program.**

```
(lldb) kill
Process 34049 exited with status = 9 (0x00000009) killed
```

> **Try it:** a condition can be any test. Try `--condition 'total > 30'`. Work out first which pass it will stop on.

---

## Every step, part 4: watch a variable

A breakpoint says "stop at this **line**". A **watchpoint** says "stop when this **variable** changes", wherever in the code that happens.

**27. Stop at the start of `count_sum` and watch `total`.**

```
(lldb) breakpoint set --name count_sum
Breakpoint 1: where = count`count_sum + 8 at count.c:67:9, address = 0x0000000100000800
```

```
(lldb) run
up:    1 2 3 4 5 
down:  5 4 3 2 1 liftoff
once:  0 
skip:  1 2 4 5 6 
stop:  1 2 3 
Process 34058 launched: '.../count' (arm64)
Process 34058 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000800 count`count_sum(last=10) at count.c:67:9
   64  	
   65  	int count_sum(int last)
   66  	{
-> 67  	    int total = 0;
    	        ^
   68  	    for (int i = 1; i <= last; i++) {
   69  	        total += i;
   70  	    }
Target 0: (count) stopped.
```

```
(lldb) watchpoint set variable total
Watchpoint created: Watchpoint 1: addr = 0x16fdfe5d8 size = 4 state = enabled type = m
    declare @ '.../count.c:67'
    watchpoint spec = 'total'
    watchpoint resources:
       #0: addr = 0x16fdfe5d8 size = 4
Watchpoint 1 hit:
    
new value: 1256
```

The watchpoint is set. The line `new value: 1256` is the junk that `total` holds at this moment, because line 67 has not run yet. Your number will be different.

**28. Continue.**

```
(lldb) continue

Watchpoint 1 hit:
old value: 1256
new value: 0
Process 34058 resuming
Process 34058 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = watchpoint 1
       frame #0: 0x0000000100000804 count`count_sum(last=10) at count.c:68:14
   65  	int count_sum(int last)
   66  	{
   67  	    int total = 0;
-> 68  	    for (int i = 1; i <= last; i++) {
    	             ^
   69  	        total += i;
   70  	    }
   71  	    return total;
Target 0: (count) stopped.
```

`old value: 1256`, `new value: 0`. That was line 67, `int total = 0;`, clearing the junk away. The program stopped just **after** the line that made the change.

**29. Continue twice more.**

```
(lldb) continue

Watchpoint 1 hit:
old value: 0
new value: 1
Process 34058 resuming
Process 34058 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = watchpoint 1
       frame #0: 0x0000000100000834 count`count_sum(last=10) at count.c:70:5
   67  	    int total = 0;
   68  	    for (int i = 1; i <= last; i++) {
   69  	        total += i;
-> 70  	    }
    	    ^
   71  	    return total;
   72  	}
   73  	
Target 0: (count) stopped.
```

```
(lldb) continue

Watchpoint 1 hit:
old value: 1
new value: 3
Process 34058 resuming
Process 34058 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = watchpoint 1
       frame #0: 0x0000000100000834 count`count_sum(last=10) at count.c:70:5
   67  	    int total = 0;
   68  	    for (int i = 1; i <= last; i++) {
   69  	        total += i;
-> 70  	    }
    	    ^
   71  	    return total;
   72  	}
   73  	
Target 0: (count) stopped.
```

0 became 1. Then 1 became 3. Each stop is one `total += i`. You did not say which line to stop on. LLDB found the line that changes `total` by itself.

A watchpoint is the tool to reach for when a variable holds a wrong value and you cannot see which line put it there.

**30. Remove the watchpoint and stop.**

```
(lldb) watchpoint delete 1
1 watchpoints deleted.
```

```
(lldb) kill
Process 34058 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 5: a loop inside a loop

**31. Stop in the middle of the grid.** Line 88 is `printf("# ");`, the body of the inner loop. A condition can join two tests with `&&`, just as an `if` can.

```
(lldb) breakpoint set --file count.c --line 88 --condition 'row == 1 && col == 3'
Breakpoint 1: where = count`count_grid + 76 at count.c:88:13, address = 0x00000001000008f0
```

```
(lldb) run
up:    1 2 3 4 5 
down:  5 4 3 2 1 liftoff
once:  0 
skip:  1 2 4 5 6 
stop:  1 2 3 
sum:   55
hits:  3
# # # # # 
Process 34067 launched: '.../count' (arm64)
Process 34067 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000008f0 count`count_grid(rows=3, cols=5) at count.c:88:13
   85  	{
   86  	    for (int row = 0; row < rows; row++) {
   87  	        for (int col = 0; col < cols; col++) {
-> 88  	            printf("# ");
    	            ^
   89  	        }
   90  	        printf("\n");
   91  	    }
Target 0: (count) stopped.
```

One whole row of the grid is on the screen: that was `row` 0. Where are you now?

```
(lldb) frame variable
(int) rows = 3
(int) cols = 5
(int) row = 1
(int) col = 3
```

`row` is `1` and `col` is `3`. Two counters, two loops. You are in the second row (rows are counted from 0), about to print its fourth mark. Without the condition, you would have typed `continue` eight times to get here.

**32. Change the condition and go on.**

```
(lldb) breakpoint modify --condition 'row == 2 && col == 0' 1
```

```
(lldb) continue
# # # # # 
Process 34067 resuming
Process 34067 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000008f0 count`count_grid(rows=3, cols=5) at count.c:88:13
   85  	{
   86  	    for (int row = 0; row < rows; row++) {
   87  	        for (int col = 0; col < cols; col++) {
-> 88  	            printf("# ");
    	            ^
   89  	        }
   90  	        printf("\n");
   91  	    }
Target 0: (count) stopped.
```

```
(lldb) frame variable row col
(int) row = 2
(int) col = 0
```

The second row has been printed. `row` is now `2`, and `col` is back at **0**. The inner loop started again from its init, because the outer loop came round to it afresh. That is the rule of nested loops, on your screen.

**33. Stop the program.**

```
(lldb) kill
Process 34067 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 6: a `while` loop and its parameter

**34. Stop in `count_hits` and step to the `while` line.**

```
(lldb) breakpoint set --name count_hits
Breakpoint 1: where = count`count_hits + 12 at count.c:76:9, address = 0x0000000100000860
```

```
(lldb) run
up:    1 2 3 4 5 
down:  5 4 3 2 1 liftoff
once:  0 
skip:  1 2 4 5 6 
stop:  1 2 3 
sum:   55
Process 34076 launched: '.../count' (arm64)
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000860 count`count_hits(health=100, damage=35) at count.c:76:9
   73  	
   74  	int count_hits(int health, int damage)
   75  	{
-> 76  	    int hits = 0;
    	        ^
   77  	    while (health > 0) {
   78  	        health -= damage;
   79  	        hits++;
Target 0: (count) stopped.
```

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000864 count`count_hits(health=100, damage=35) at count.c:77:5
   74  	int count_hits(int health, int damage)
   75  	{
   76  	    int hits = 0;
-> 77  	    while (health > 0) {
    	    ^
   78  	        health -= damage;
   79  	        hits++;
   80  	    }
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) health = 100
(int) damage = 35
(int) hits = 0
```

100 health, 35 damage a hit, no hits yet. The arrow is on the `while` line. The condition is about to be checked for the first time.

**35. Go round once: three `next` commands.**

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000878 count`count_hits(health=100, damage=35) at count.c:78:19
   75  	{
   76  	    int hits = 0;
   77  	    while (health > 0) {
-> 78  	        health -= damage;
    	                  ^
   79  	        hits++;
   80  	    }
   81  	    return hits;
Target 0: (count) stopped.
```

`100 > 0` was true, so you are in the body.

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000888 count`count_hits(health=65, damage=35) at count.c:79:13
   76  	    int hits = 0;
   77  	    while (health > 0) {
   78  	        health -= damage;
-> 79  	        hits++;
    	            ^
   80  	    }
   81  	    return hits;
   82  	}
Target 0: (count) stopped.
```

Look at the `frame #0` line. It now says `health=65`. Line 78 took 35 away.

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000894 count`count_hits(health=65, damage=35) at count.c:77:5
   74  	int count_hits(int health, int damage)
   75  	{
   76  	    int hits = 0;
-> 77  	    while (health > 0) {
    	    ^
   78  	        health -= damage;
   79  	        hits++;
   80  	    }
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) health = 65
(int) damage = 35
(int) hits = 1
```

Back on the `while` line, with one hit counted.

**36. Go round twice more.**

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000878 count`count_hits(health=65, damage=35) at count.c:78:19
   75  	{
   76  	    int hits = 0;
   77  	    while (health > 0) {
-> 78  	        health -= damage;
    	                  ^
   79  	        hits++;
   80  	    }
   81  	    return hits;
Target 0: (count) stopped.
```

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000888 count`count_hits(health=30, damage=35) at count.c:79:13
   76  	    int hits = 0;
   77  	    while (health > 0) {
   78  	        health -= damage;
-> 79  	        hits++;
    	            ^
   80  	    }
   81  	    return hits;
   82  	}
Target 0: (count) stopped.
```

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000894 count`count_hits(health=30, damage=35) at count.c:77:5
   74  	int count_hits(int health, int damage)
   75  	{
   76  	    int hits = 0;
-> 77  	    while (health > 0) {
    	    ^
   78  	        health -= damage;
   79  	        hits++;
   80  	    }
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) health = 30
(int) damage = 35
(int) hits = 2
```

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000878 count`count_hits(health=30, damage=35) at count.c:78:19
   75  	{
   76  	    int hits = 0;
   77  	    while (health > 0) {
-> 78  	        health -= damage;
    	                  ^
   79  	        hits++;
   80  	    }
   81  	    return hits;
Target 0: (count) stopped.
```

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000888 count`count_hits(health=-5, damage=35) at count.c:79:13
   76  	    int hits = 0;
   77  	    while (health > 0) {
   78  	        health -= damage;
-> 79  	        hits++;
    	            ^
   80  	    }
   81  	    return hits;
   82  	}
Target 0: (count) stopped.
```

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000894 count`count_hits(health=-5, damage=35) at count.c:77:5
   74  	int count_hits(int health, int damage)
   75  	{
   76  	    int hits = 0;
-> 77  	    while (health > 0) {
    	    ^
   78  	        health -= damage;
   79  	        hits++;
   80  	    }
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) health = -5
(int) damage = 35
(int) hits = 3
```

`health` is `-5` and `hits` is `3`. The arrow is on the `while` line once more.

**37. Leave the loop.**

> **Stop and predict:** is `-5 > 0`? Where does the arrow go?

```
(lldb) next
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000898 count`count_hits(health=-5, damage=35) at count.c:81:12
   78  	        health -= damage;
   79  	        hits++;
   80  	    }
-> 81  	    return hits;
    	           ^
   82  	}
   83  	
   84  	void count_grid(int rows, int cols)
Target 0: (count) stopped.
```

It jumped over the body to line 81. The condition was checked four times and the body ran three times, exactly as in the trace table in Part 2 of the main notebook.

```
(lldb) finish
Process 34076 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $0 = 3

       frame #0: 0x000000010000052c count`main_totals at main.c:34:5
   31  	static void main_totals(void)
   32  	{
   33  	    printf("sum:   %d\n", count_sum(10));
-> 34  	    printf("hits:  %d\n", count_hits(100, 35));
    	    ^
   35  	}
   36  	
   37  	/**
Target 0: (count) stopped.
```

`Return value: (int) $0 = 3`.

```
(lldb) kill
Process 34076 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 7: `do ... while` runs before it asks

**38. Stop in `count_once`.** `main_counts` calls it with 0.

```
(lldb) breakpoint set --name count_once
Breakpoint 1: where = count`count_once + 16 at count.c:36:13, address = 0x0000000100000658
```

```
(lldb) run
up:    1 2 3 4 5 
down:  5 4 3 2 1 liftoff
Process 34085 launched: '.../count' (arm64)
Process 34085 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000658 count`count_once(first=0) at count.c:36:13
   33  	
   34  	void count_once(int first)
   35  	{
-> 36  	    int n = first;
    	            ^
   37  	    printf("once:  ");
   38  	    do {
   39  	        printf("%d ", n);
Target 0: (count) stopped.
```

**39. Step to the `do` line.**

```
(lldb) next
Process 34085 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000660 count`count_once(first=0) at count.c:37:5
   34  	void count_once(int first)
   35  	{
   36  	    int n = first;
-> 37  	    printf("once:  ");
    	    ^
   38  	    do {
   39  	        printf("%d ", n);
   40  	        n--;
Target 0: (count) stopped.
```

```
(lldb) next
Process 34085 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000066c count`count_once(first=0) at count.c:38:5
   35  	{
   36  	    int n = first;
   37  	    printf("once:  ");
-> 38  	    do {
    	    ^
   39  	        printf("%d ", n);
   40  	        n--;
   41  	    } while (n >= 1);
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) first = 0
(int) n = 0
```

`n` is `0`. In `count_down`, a `while (n >= 1)` would now check `0 >= 1`, find it false, and skip the body.

**40. Step.**

```
(lldb) next
Process 34085 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000670 count`count_once(first=0) at count.c:39:23
   36  	    int n = first;
   37  	    printf("once:  ");
   38  	    do {
-> 39  	        printf("%d ", n);
    	                      ^
   40  	        n--;
   41  	    } while (n >= 1);
   42  	    printf("\n");
Target 0: (count) stopped.
```

The arrow went **into the body**. Nothing was checked. The `printf` is about to print the `0`.

```
(lldb) next
Process 34085 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000688 count`count_once(first=0) at count.c:40:10
   37  	    printf("once:  ");
   38  	    do {
   39  	        printf("%d ", n);
-> 40  	        n--;
    	         ^
   41  	    } while (n >= 1);
   42  	    printf("\n");
   43  	}
Target 0: (count) stopped.
```

```
(lldb) next
Process 34085 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000694 count`count_once(first=0) at count.c:41:5
   38  	    do {
   39  	        printf("%d ", n);
   40  	        n--;
-> 41  	    } while (n >= 1);
    	    ^
   42  	    printf("\n");
   43  	}
   44  	
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) first = 0
(int) n = -1
```

Only now, at line 41, with the body already done, is the arrow on the condition. `n` is `-1`.

**41. Check the condition.**

```
(lldb) next
Process 34085 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000006a8 count`count_once(first=0) at count.c:42:5
   39  	        printf("%d ", n);
   40  	        n--;
   41  	    } while (n >= 1);
-> 42  	    printf("\n");
    	    ^
   43  	}
   44  	
   45  	void count_skip(int last, int skip)
Target 0: (count) stopped.
```

`-1 >= 1` is false, so the arrow moved on to line 42. One pass, even though the condition was never true. That is `once:  0` in the output.

```
(lldb) kill
Process 34085 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 8: the pretend game loop

**42. Stop in `count_draw`.**

```
(lldb) breakpoint set --name count_draw
Breakpoint 1: where = count`count_draw + 20 at count.c:112:35, address = 0x00000001000009d4
```

```
(lldb) run
up:    1 2 3 4 5 
down:  5 4 3 2 1 liftoff
once:  0 
skip:  1 2 4 5 6 
stop:  1 2 3 
sum:   55
hits:  3
# # # # # 
# # # # # 
# # # # # 
Process 34098 launched: '.../count' (arm64)
Process 34098 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000009d4 count`count_draw(frame=1, x=2) at count.c:112:35
   109 	 */
   110 	static void count_draw(int frame, int x)
   111 	{
-> 112 	    printf("frame %d  x = %d  |", frame, x);
    	                                  ^
   113 	    for (int i = 0; i < x; i++) {
   114 	        printf(" ");
   115 	    }
Target 0: (count) stopped.
```

`count_draw(frame=1, x=2)`. This is frame 1. The update has already happened: `x` is 2.

**43. Ask how you got here.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x00000001000009d4 count`count_draw(frame=1, x=2) at count.c:112:35
     frame #1: 0x0000000100000988 count`count_frames(frames=4) at count.c:124:9
     frame #2: 0x0000000100000494 count`main at main.c:46:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom up: `main` line 46 called `count_frames`, and `count_frames` line 124 called `count_draw`. Compare it with the real game's chain from the main notebook: `main` calls `game_run`, `game_run` calls `game_frame`, and `game_frame` calls `game_draw`. It is the same shape.

**44. Look at the loop that is waiting.**

```
(lldb) frame select 1
frame #1: 0x0000000100000988 count`count_frames(frames=4) at count.c:124:9
   121 	    int x = 0;
   122 	    for (int frame = 1; frame <= frames; frame++) {
   123 	        x = count_update(x);
-> 124 	        count_draw(frame, x);
    	        ^
   125 	    }
   126 	}
```

```
(lldb) frame variable
(int) frames = 4
(int) x = 2
(int) frame = 1
```

`frame select 1` moved your view to `count_frames`, which is waiting on line 124. There is the loop's counter, `frame`, and the game's state, `x`.

**45. Go on to the next frame.**

```
(lldb) continue
frame 1  x = 2  |  @
Process 34098 resuming
Process 34098 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000009d4 count`count_draw(frame=2, x=4) at count.c:112:35
   109 	 */
   110 	static void count_draw(int frame, int x)
   111 	{
-> 112 	    printf("frame %d  x = %d  |", frame, x);
    	                                  ^
   113 	    for (int i = 0; i < x; i++) {
   114 	        printf(" ");
   115 	    }
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) frame = 2
(int) x = 4
```

The line for frame 1 was printed, the loop went round, and you are stopped in `count_draw` again: frame 2, with `x` at 4. One `continue` is one frame.

**46. Move the breakpoint to the update line.**

```
(lldb) breakpoint delete 1
1 breakpoints deleted; 0 breakpoint locations disabled.
```

```
(lldb) breakpoint set --file count.c --line 123
Breakpoint 2: where = count`count_frames + 52 at count.c:123:26, address = 0x0000000100000970
```

```
(lldb) continue
frame 2  x = 4  |    @
Process 34098 resuming
Process 34098 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100000970 count`count_frames(frames=4) at count.c:123:26
   120 	{
   121 	    int x = 0;
   122 	    for (int frame = 1; frame <= frames; frame++) {
-> 123 	        x = count_update(x);
    	                         ^
   124 	        count_draw(frame, x);
   125 	    }
   126 	}
Target 0: (count) stopped.
```

```
(lldb) frame variable
(int) frames = 4
(int) x = 4
(int) frame = 3
```

Frame 3 is about to start. `x` is still 4, because line 123 has not run.

**47. Reach into the game and change it.**

```
(lldb) expr x = 20
(int) $0 = 20
```

```
(lldb) expr frame = 4
(int) $1 = 4
```

`expr` runs a small piece of C. The first one picked the dot up and put it at 20. The second changed the loop's **counter**, from 3 to 4.

> **Stop and predict:** the loop runs while `frame <= 4`. What will the next line of output say? How many more frames will there be?

**48. Continue.**

```
(lldb) continue
frame 4  x = 22  |                      @
Process 34098 resuming
Process 34098 exited with status = 0 (0x00000000)
```

One line: `frame 4  x = 22`, with the dot far to the right. The update added 2 to your 20. There was no "frame 3" line at all, because you changed the counter before it was drawn. Then the step made `frame` 5, the condition `5 <= 4` was false, and the loop ended.

A loop's counter is an ordinary variable. Change it, and the loop does something different. That is also why you must never change a `for` loop's counter inside its body by accident.

---

## Every step, part 9: catch an infinite loop

The header says that `damage` "must be more than zero". Find out why. You will make the loop in `count_hits` infinite **without changing the source**, and then catch it.

**49. Stop in `count_hits`.**

```
(lldb) breakpoint set --name count_hits
Breakpoint 1: where = count`count_hits + 12 at count.c:76:9, address = 0x0000000100000860
```

```
(lldb) run
Process 34135 launched: '.../count' (arm64)
up:    1 2 3 4 5 
down:  5 4 3 2 1 liftoff
once:  0 
skip:  1 2 4 5 6 
stop:  1 2 3 
sum:   55
Process 34135 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000860 count`count_hits(health=100, damage=35) at count.c:76:9
   73  	
   74  	int count_hits(int health, int damage)
   75  	{
-> 76  	    int hits = 0;
    	        ^
   77  	    while (health > 0) {
   78  	        health -= damage;
   79  	        hits++;
Target 0: (count) stopped.
```

**50. Break the rule.**

```
(lldb) expr damage = 0
(int) $0 = 0
```

`damage` is now `0`. Each pass will take nothing away from `health`.

**51. Continue.**

```
(lldb) continue
Process 34135 resuming
```

Nothing more happens. No output and no prompt. The program is not waiting for you. It is going round the loop millions of times a second: `100 > 0` is true, take away 0, count a hit, `100 > 0` is true ...

**52. Press Ctrl+C.** In the Terminal, Ctrl+C stops a program. Inside LLDB it does something better: it **pauses** the program and shows you where it is.

```
Process 34135 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = signal SIGSTOP
       frame #0: 0x0000000100000868 count`count_hits(health=100, damage=0) at count.c:77:12
   74  	int count_hits(int health, int damage)
   75  	{
   76  	    int hits = 0;
-> 77  	    while (health > 0) {
    	           ^
   78  	        health -= damage;
   79  	        hits++;
   80  	    }
Target 0: (count) stopped.
```

`stop reason = signal SIGSTOP` means "paused from outside". And there is the arrow, on a line inside the loop of `count_hits`. LLDB has pointed straight at the loop that will not end. (Your arrow may be on line 77, 78 or 79. It depends on the instant you pressed the keys.)

**53. Look at the variables.**

```
(lldb) frame variable
(int) health = 100
(int) damage = 0
(int) hits = -1002422466
```

This is what an infinite loop looks like from the inside. `health` is still `100`: it has not moved. `damage` is `0`: that is why. And `hits` is nonsense. It has been added to so many times that it went past the biggest number an `int` can hold and came round again as a negative number. Your number will be different.

When a program hangs, this is how you find out why: run it in LLDB, press Ctrl+C, and read the variables in the loop's condition. One of them is not changing.

**54. Mend it and let the program finish.**

```
(lldb) expr damage = 35
(int) $1 = 35
```

```
(lldb) breakpoint delete 1
1 breakpoints deleted; 0 breakpoint locations disabled.
```

```
(lldb) continue
Process 34135 resuming
hits:  -1002422463
# # # # # 
# # # # # 
# # # # # 
frame 1  x = 2  |  @
frame 2  x = 4  |    @
frame 3  x = 6  |      @
frame 4  x = 8  |        @
Process 34135 exited with status = 0 (0x00000000) 
```

With `damage` back at 35, the health ran down in three more passes, and the loop ended. The `hits:` line shows the nonsense count plus three. The rest of the program ran as usual.

**55. Leave.**

```
(lldb) quit
```

---

## What you saw

| You typed | You saw |
| --------- | ------- |
| `next` at the bottom of a loop | The arrow jump back up to the top |
| `next` on a `for` line | The `^` move from the init to the step |
| `frame variable` after a loop | The counter gone: its scope had ended |
| `continue` with a breakpoint in a loop | One whole pass at a time |
| `--condition 'i == 7'` | The loop stopped on exactly the pass you asked for |
| `watchpoint set variable total` | Every change to a variable, wherever it happened |
| A condition with `&&` | One cell of a grid, by row and column |
| `next` on a `do` line | The body run before any check |
| `expr frame = 4` | A loop cut short by changing its counter |
| Ctrl+C | An infinite loop paused, with the reason in plain sight |

A loop is no longer a blur. It is the same few lines, run again and again, with a counter that changes by one step each time and a condition that is asked before each pass. The game's loop is no different. It just goes round sixty times a second.

Clean up before you go:

```
rm -rf count count.dSYM
```

---

Next: [Week 6](../WEEK006/WEEK006.md).
