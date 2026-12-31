# Week 1a: Every Line and Every Step in LLDB

This is the second notebook of [Week 1](WEEK001.md), *Your Workshop: Installing Clang, Make and an Editor and Running Your First Program*. The order is the same every week: first the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**. This week you will stop your first program on a line, run it one line at a time, step from `main.c` **into** `works.c`, see which function is waiting for which, and catch the `0` that `main` hands back.

---

## The source code

The comment blocks (the file headers and the Doxygen comments) are left out here to keep the listings short. The numbers on the left are the **real** line numbers in the full files, comments included, so they match what LLDB prints.

### `works.h`

```c
10  #ifndef WORKS_H
11  #define WORKS_H
12
17  void works_hello(void);
18
19  #endif /* WORKS_H */
```

### `works.c`

```c
10  #include "works.h"
11
12  #include <stdio.h>
13
14  void works_hello(void)
15  {
16      printf("All your tools work.\n");
17  }
```

### `main.c`

```c
10  #include "works.h"
11
16  int main(void)
17  {
18      works_hello();
19      return 0;
20  }
```

### `Makefile`

The banner is left out.

```makefile
# The program of this week
PROGRAM := works

# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra

# Every C file of the program, and the header they share
SOURCES := main.c works.c
HEADERS := works.h

# Build the program by default
all: $(PROGRAM)

# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@

# Remove the program that was built
clean:
	rm -f $(PROGRAM)

# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

### `build.sh`

The banner is left out.

```bash
#!/bin/bash

# Stop at the first failed command
set -euo pipefail

# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="works"
SOURCES="main.c works.c"

# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"

# Say that the build worked
echo "Built: $PROGRAM"
```

---

## Every line in words

### `works.h`

- **`/* ... */` (lines 1 to 9)** The file header: a comment that says who wrote the file, what it is called and what it is for. The compiler skips it.
- **`#ifndef WORKS_H`** If the name `WORKS_H` has not been seen yet, keep reading. If it has, skip to `#endif`.
- **`#define WORKS_H`** Remember the name `WORKS_H` from now on, so that a second paste of this header is skipped.
- **`/** ... */` (lines 13 to 16)** The instruction sheet for the function below: what it does, and that it hands back nothing.
- **`void works_hello(void);`** Announces that a function called `works_hello` exists, that it takes nothing in, and that it hands nothing back. There is no body here.
- **`#endif /* WORKS_H */`** Ends the part that the include guard can skip.

### `works.c`

- **`/* ... */` (lines 1 to 9)** The file header for this file.
- **`#include "works.h"`** Pastes in this module's own header: the announcement of `works_hello`.
- **`#include <stdio.h>`** Pastes in the system header that announces `printf`.
- **`void works_hello(void)`** Begins the function `works_hello`. No semicolon this time, because the body follows.
- **`{`** Begins the body.
- **`printf("All your tools work.\n");`** Calls `printf`, which prints the text between the quotes and then ends the line.
- **`}`** Ends the body. The program goes back to the place that called `works_hello`.

### `main.c`

- **`/* ... */` (lines 1 to 9)** The file header for this file.
- **`#include "works.h"`** Pastes in the announcement of `works_hello`, so that the compiler lets `main` call it.
- **`/** ... */` (lines 12 to 15)** The instruction sheet for `main`: it is where the program starts, and it hands back zero when all went well.
- **`int main(void)`** Begins `main`, the function the system calls first. It takes nothing in and hands back a whole number.
- **`{`** Begins the body of `main`.
- **`works_hello();`** Calls `works_hello`. The program leaves `main`, runs that function to its end, and comes back.
- **`return 0;`** Ends `main` and hands zero back to the system, which means the program ended well.
- **`}`** Ends the body of `main`.

### `Makefile`

- **`PROGRAM := works`** The name of the program to build.
- **`CC := cc`** The compiler to use.
- **`CFLAGS := -std=c17 -Wall -Wextra`** The options for the compiler: the C rules of 2017, and the warnings turned on.
- **`SOURCES := main.c works.c`** Every `.c` file of the program.
- **`HEADERS := works.h`** The header that the `.c` files share.
- **`all: $(PROGRAM)`** Typing `make` builds `works`.
- **`$(PROGRAM): $(SOURCES) $(HEADERS)`** `works` must be built again when any of the three files is newer than it.
- **`$(CC) $(CFLAGS) $(SOURCES) -o $@`** The command: compile both `.c` files and join them into `works`.
- **`clean:`** and **`rm -f $(PROGRAM)`** Typing `make clean` deletes the built program.
- **`.PHONY: all clean`** Says that `all` and `clean` are jobs, not files.

### `build.sh`

- **`#!/bin/bash`** Run this script with `bash`.
- **`set -euo pipefail`** Stop at the first command that fails.
- **`HERE="$(cd "$(dirname "$0")" && pwd)"`** Work out the folder this script lives in.
- **`PROGRAM="works"`** The name of the program to build.
- **`SOURCES="main.c works.c"`** Every `.c` file of the program.
- **`cd "$HERE"`** Move into that folder.
- **`cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"`** Compile both `.c` files and join them into `works`.
- **`echo "Built: $PROGRAM"`** Print a line to say that the build worked.

---

## How to open the program in LLDB

LLDB needs extra notes inside the program that tie each piece of machine code back to a line of your source. The `-g` flag tells the compiler to add those notes. From the `WEEK001` folder, build both `.c` files with `-g`:

```
cc -g -std=c17 -Wall -Wextra main.c works.c -o works
```

Then open the program in LLDB:

```
lldb ./works
```

```
(lldb) target create "./works"
Current executable set to '.../works' (arm64).
```

LLDB has loaded your program and shows its prompt, `(lldb)`. Nothing is running yet. LLDB is waiting for you.

Things to know before you start:

- LLDB prints the full path of your program. In the output below, that path is cut short to `...`.
- The number after the word `Process`, and the long numbers that start with `0x`, will be different on your Mac.
- The four parts below were each recorded in a fresh LLDB session, so the breakpoint numbers start again at 1. If you do them all in one session, your numbers will be higher. Type `breakpoint list` to see yours.
- Your program's own output and LLDB's messages share one screen, so the line your program prints may show up a line earlier or later than it does here.
- Building with `-g` also leaves a folder called `works.dSYM` next to the program. When you have finished, remove both with `rm -rf works works.dSYM`.

---

## The commands you will use

| Command | Short form | What it does |
| ------- | ---------- | ------------ |
| `breakpoint set --name main` | `b main` | Stop when the function `main` starts |
| `breakpoint set --file works.c --line 16` | `b works.c:16` | Stop at one line of one file |
| `breakpoint list` | `br l` | Show every breakpoint you have set |
| `run` | `r` | Start the program |
| `next` | `n` | Run one line. If the line calls a function, run the **whole** function. |
| `step` | `s` | Run one line. If the line calls a function, go **into** it. |
| `bt` | | Show which function is running and which ones are waiting |
| `frame select 1` | `f 1` | Look at a function that is waiting |
| `finish` | | Run to the end of this function and show what it hands back |
| `continue` | `c` | Run until the next breakpoint, or the end |
| `kill` | | Stop the program |
| `quit` | `q` | Leave LLDB |

The big idea of this notebook is the difference between `next` and `step`. `next` steps **over** a call. `step` steps **into** it.

---

## Every step, part 1: step over with `next`

**1. Set a breakpoint on `main`.** A **breakpoint** is a mark that tells LLDB "stop here."

```
(lldb) breakpoint set --name main
Breakpoint 1: where = works`main + 24 at main.c:18:5, address = 0x0000000100000478
```

LLDB has found `main` and tells you where it will stop: `main.c`, line 18, column 5. That is the first line of the body of `main`.

**2. Run.**

```
(lldb) run
Process 33556 launched: '.../works' (arm64)
Process 33556 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000478 works`main at main.c:18:5
   15  	 */
   16  	int main(void)
   17  	{
-> 18  	    works_hello();
    	    ^
   19  	    return 0;
   20  	}
Target 0: (works) stopped.
```

Read it from the top:

| Line of the output | What it tells you |
| ------------------ | ----------------- |
| `Process 33556 launched` | Your program was started. A running program is called a **process**, and the system gives each one a number. |
| `Process 33556 stopped` | It was stopped again at once |
| `stop reason = breakpoint 1.1` | Why it stopped: it reached your breakpoint number 1 |
| `frame #0: ... works`main at main.c:18:5` | Where it stopped: in the program `works`, in the function `main`, in the file `main.c`, on line 18, at column 5 |
| The numbered lines | Your own source code around that place |
| `->` | The line that will run **next**. It has not run yet. |

Nothing has been printed. The program is frozen just before its first line.

**3. Step over the call.**

> **Stop and predict:** `next` runs the whole of line 18. What will appear on the screen?

```
(lldb) next
All your tools work.
Process 33556 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000480 works`main at main.c:19:5
   16  	int main(void)
   17  	{
   18  	    works_hello();
-> 19  	    return 0;
    	    ^
   20  	}
Target 0: (works) stopped.
```

The line of text came out. One `next` ran the call on line 18, and with it everything inside `works_hello`, including the `printf`. You saw the result, but not the journey. The stop reason is now `step over`, and the arrow is on line 19.

**4. Step over `return 0;`.**

```
(lldb) next
Process 33556 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000198774f90 dyld`start + 6652
dyld`start:
->  0x198774f90 <+6652>: mov    x19, x0
    0x198774f94 <+6656>: ldr    x8, [sp, #0x1e8]
    0x198774f98 <+6660>: ldr    x8, [x8, #0x8]
    0x198774f9c <+6664>: add    x0, x8, #0x80
Target 0: (works) stopped.
```

This looks very different, and it should. `return 0;` ended `main`, so you have stepped **out of your own code**. You are now in `dyld`, the part of macOS that started your program and called `main`. LLDB has no source file for that code, so it shows you the bare orders for the processor instead. This way of writing machine code, one short word for each order, is called **assembly**.

You do not have to read it. But notice one thing: this is what your own program looks like to the processor too. The compiler turned your C into orders like these.

> **Watch out:** when you see lines like `mov` and `ldr` in place of your C code, you have left your own source. Do not keep typing `next`. Type `continue`.

**5. Let the program end.**

```
(lldb) continue
Process 33556 resuming
Process 33556 exited with status = 0 (0x00000000)
```

The program is over. `exited with status = 0` is the `0` from `return 0;`.

---

## Every step, part 2: step into with `step`

Now take the journey that `next` skipped.

**6. Set the breakpoint and run again.**

```
(lldb) breakpoint set --name main
Breakpoint 1: where = works`main + 24 at main.c:18:5, address = 0x0000000100000478
(lldb) run
Process 33561 launched: '.../works' (arm64)
Process 33561 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000478 works`main at main.c:18:5
   15  	 */
   16  	int main(void)
   17  	{
-> 18  	    works_hello();
    	    ^
   19  	    return 0;
   20  	}
Target 0: (works) stopped.
```

You are at the same place as in step 2.

**7. Step INTO `works_hello`.**

> **Stop and predict:** this time you type `step`, not `next`. Which file will LLDB show you? Will the text be printed?

```
(lldb) step
Process 33561 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100000494 works`works_hello at works.c:16:5
   13  	
   14  	void works_hello(void)
   15  	{
-> 16  	    printf("All your tools work.\n");
    	    ^
   17  	}
Target 0: (works) stopped.
```

You have left `main.c`. You are now in `works.c`, on line 16, inside `works_hello`. The stop reason is `step in`. And the text has **not** been printed yet, because the arrow is on the `printf` line, and the arrow marks the line that has not run.

This is the call from the Week 1 notebook, seen from the inside: `main` called `works_hello`, and the processor jumped from one file to the other.

**8. Ask who is waiting.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
   * frame #0: 0x0000000100000494 works`works_hello at works.c:16:5
     frame #1: 0x000000010000047c works`main at main.c:18:5
     frame #2: 0x0000000198774f90 dyld`start + 6652
```

`bt` is short for "backtrace". It lists the functions that are in the middle of their work, the newest at the top. LLDB calls each entry a **frame**.

| Frame | Function | What it is doing |
| ----- | -------- | ---------------- |
| `#0` | `works_hello`, at `works.c` line 16 | Running now. The `*` marks it. |
| `#1` | `main`, at `main.c` line 18 | Waiting on line 18 for `works_hello` to finish |
| `#2` | `start`, in `dyld` | The part of macOS that called `main`. It is waiting for `main` to finish. |

Read it from the bottom up and you have the story of your program: macOS called `main`, and `main` called `works_hello`.

```
   +----------------------------------+
   |  works_hello     works.c:16      |   <-- running now (frame #0)
   +----------------------------------+
   |  main            main.c:18       |   <-- waiting (frame #1)
   +----------------------------------+
   |  start (macOS)                   |   <-- waiting (frame #2)
   +----------------------------------+
```

**9. Run the `printf` line.**

```
(lldb) next
All your tools work.
Process 33561 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000004a0 works`works_hello at works.c:17:1
   14  	void works_hello(void)
   15  	{
   16  	    printf("All your tools work.\n");
-> 17  	}
    	^
Target 0: (works) stopped.
```

Now the text is there. You used `next` here, not `step`, on purpose: `printf` is not your code, and LLDB has no source file of it to show you, so there is nothing to step into. The arrow is on the closing brace of `works_hello`.

> **Watch out:** use `step` to go into functions that **you** wrote. Use `next` for functions from the standard library, such as `printf`.

**10. Leave `works_hello`.**

```
(lldb) next
Process 33561 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000047c works`main at main.c:18:5
   15  	 */
   16  	int main(void)
   17  	{
-> 18  	    works_hello();
    	    ^
   19  	    return 0;
   20  	}
Target 0: (works) stopped.
```

The closing brace ended `works_hello`, and you are back in `main.c`. The arrow shows line 18 again. That does not mean the call will run a second time. It means the processor has come back to that line to finish it off. Nothing is printed.

**11. Move on to `return 0;`.**

```
(lldb) next
Process 33561 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000480 works`main at main.c:19:5
   16  	int main(void)
   17  	{
   18  	    works_hello();
-> 19  	    return 0;
    	    ^
   20  	}
Target 0: (works) stopped.
```

Line 18 is done at last. The arrow is on line 19.

**12. Let the program end.**

```
(lldb) continue
Process 33561 resuming
Process 33561 exited with status = 0 (0x00000000)
```

Count the stops you made in parts 1 and 2:

| | With `next` (part 1) | With `step` (part 2) |
| --- | --- | --- |
| On `works_hello();` | The whole function ran at once | You went into `works.c` |
| You saw `works.c` | No | Yes |
| The output | The same | The same |

The program did exactly the same thing both times. Only how closely you watched was different.

---

## Every step, part 3: stop on a line and catch the return value

A breakpoint does not have to sit on a function's name. You can put one on any line of any file.

**13. Set a breakpoint on line 16 of `works.c`.**

```
(lldb) breakpoint set --file works.c --line 16
Breakpoint 1: where = works`works_hello + 8 at works.c:16:5, address = 0x0000000100000494
```

**14. List your breakpoints.**

```
(lldb) breakpoint list
Current breakpoints:
1: file = 'works.c', line = 16, exact_match = 0, locations = 1
  1.1: where = works`works_hello + 8 at works.c:16:5, address = works[0x0000000100000494], unresolved, hit count = 0 
```

One breakpoint, on line 16 of `works.c`. `hit count = 0` means the program has not reached it yet. It has not even started.

**15. Run.**

```
(lldb) run
Process 33566 launched: '.../works' (arm64)
Process 33566 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000494 works`works_hello at works.c:16:5
   13  	
   14  	void works_hello(void)
   15  	{
-> 16  	    printf("All your tools work.\n");
    	    ^
   17  	}
Target 0: (works) stopped.
```

The program ran straight through the start of `main` without stopping, and froze on the `printf` line. You did not have to step there.

**16. Check who is waiting.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x0000000100000494 works`works_hello at works.c:16:5
     frame #1: 0x000000010000047c works`main at main.c:18:5
     frame #2: 0x0000000198774f90 dyld`start + 6652
```

The same three frames as in step 8. However you get to line 16, the story of how the program got there is the same.

**17. Look at the function that is waiting.**

```
(lldb) frame select 1
frame #1: 0x000000010000047c works`main at main.c:18:5
   15  	 */
   16  	int main(void)
   17  	{
-> 18  	    works_hello();
    	    ^
   19  	    return 0;
   20  	}
```

`frame select 1` turns your eyes to frame 1, which is `main`. Nothing has run. The program is still frozen on the `printf` line in `works.c`. You are only looking at the place where `main` is waiting: line 18.

**18. Finish `main` and catch what it hands back.**

> **Stop and predict:** `finish` runs to the end of the function you are looking at, which is now `main`. Two things will appear. What are they?

```
(lldb) finish
All your tools work.
Process 33566 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $0 = 0

       frame #0: 0x0000000198774f90 dyld`start + 6652
dyld`start:
->  0x198774f90 <+6652>: mov    x19, x0
    0x198774f94 <+6656>: ldr    x8, [sp, #0x1e8]
    0x198774f98 <+6660>: ldr    x8, [x8, #0x8]
    0x198774f9c <+6664>: add    x0, x8, #0x80
Target 0: (works) stopped.
```

First, the text: the rest of `works_hello` ran, so the `printf` printed. Second, this line:

```
Return value: (int) $0 = 0
```

That is the `return 0;` of `main`, caught on its way back to macOS. Read it piece by piece:

| Piece | Meaning |
| ----- | ------- |
| `Return value:` | What the function handed back |
| `(int)` | Its kind: a whole number, as `int main(void)` promised |
| `$0` | A name LLDB gives the value, so that you can use it again later |
| `= 0` | The value itself |

And once more you are in `dyld`, outside your own code, looking at assembly.

**19. Let the program end.**

```
(lldb) continue
Process 33566 resuming
Process 33566 exited with status = 0 (0x00000000)
```

The value LLDB caught in step 18 and the exit status here are the same `0`.

---

## Every step, part 4: two breakpoints and `continue`

`continue` means "run until the next breakpoint." With two breakpoints you can hop from one to the other.

**20. Set two breakpoints.**

```
(lldb) breakpoint set --name main
Breakpoint 1: where = works`main + 24 at main.c:18:5, address = 0x0000000100000478
(lldb) breakpoint set --name works_hello
Breakpoint 2: where = works`works_hello + 8 at works.c:16:5, address = 0x0000000100000494
```

Each one gets its own number.

**21. Run to the first.**

```
(lldb) run
Process 33571 launched: '.../works' (arm64)
Process 33571 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000478 works`main at main.c:18:5
   15  	 */
   16  	int main(void)
   17  	{
-> 18  	    works_hello();
    	    ^
   19  	    return 0;
   20  	}
Target 0: (works) stopped.
```

`stop reason = breakpoint 1.1`: the first breakpoint.

**22. Continue to the second.**

```
(lldb) continue
Process 33571 resuming
Process 33571 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100000494 works`works_hello at works.c:16:5
   13  	
   14  	void works_hello(void)
   15  	{
-> 16  	    printf("All your tools work.\n");
    	    ^
   17  	}
Target 0: (works) stopped.
```

`stop reason = breakpoint 2.1`: the second one. The program ran from `main.c` line 18 into `works.c` and stopped again.

**23. Continue to the end.**

```
(lldb) continue
All your tools work.
Process 33571 resuming
Process 33571 exited with status = 0 (0x00000000)
```

There are no more breakpoints ahead, so the program runs to its end: it prints its line and exits with status `0`.

**24. Leave LLDB.**

```
(lldb) quit
```

---

## Two things that can surprise you

### "No variable information"

In later weeks you will use the command `frame variable` all the time. It shows the values a function is holding. Try it now, stopped at `main`:

```
(lldb) frame variable
error: no variable information is available in debug info for this compile unit
```

That is not a fault in your tools. This week's program holds no values at all: it only prints a line. So LLDB has nothing to show. In Week 2 you will make your first variables, and this command will list them.

### You forgot the `-g`

If you build without `-g`, LLDB still works, but it cannot show you your source. Here the program was built a second time, without `-g`, under the name `works_nog`:

```
cc -std=c17 main.c works.c -o works_nog
lldb ./works_nog
```

```
(lldb) breakpoint set --name main
Breakpoint 1: where = works_nog`main, address = 0x0000000100000460
(lldb) run
Process 33581 launched: '.../works_nog' (arm64)
Process 33581 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000460 works_nog`main
works_nog`main:
->  0x100000460 <+0>:  sub    sp, sp, #0x20
    0x100000464 <+4>:  stp    x29, x30, [sp, #0x10]
    0x100000468 <+8>:  add    x29, sp, #0x10
    0x10000046c <+12>: mov    w8, #0x0                  ; =0 
Target 0: (works_nog) stopped.
(lldb) kill
Process 33581 exited with status = 9 (0x00000009) killed
```

No file name, no line number, no C. The breakpoint line says only `works_nog`main`, with no `at main.c:18:5`. What you see is your own `main` as assembly: the orders the compiler wrote for the processor.

> **Watch out:** if LLDB shows you `sub`, `stp` and `mov` where you expected your C code, you most likely forgot the `-g`. Build again with `-g`.

`kill` stopped the program at once. That is why the status is `9` and not `0`: the program never reached its `return 0;`.

---

## What you saw

| You typed | You saw |
| --------- | ------- |
| `breakpoint set --name main` | Where LLDB will stop: a file, a line and a column |
| `run` | The program start and freeze, with an arrow on the line that runs next |
| `next` on a call | The whole function run in one go |
| `step` on a call | The jump from `main.c` into `works.c` |
| `bt` | Who is running and who is waiting: `works_hello`, then `main`, then macOS |
| `breakpoint set --file works.c --line 16` | A stop on a line of your choice |
| `frame select 1` and `finish` | The `0` that `main` hands back, caught on its way out |
| `continue` | The program run on to the next breakpoint, or to its end |

Your first program is only a handful of lines, in three files. You have now watched every line that runs do its job. A program is not magic. It is a list of orders, and with LLDB you can watch them being carried out one at a time. That stays true all the way to the game.

Clean up before you go:

```
rm -rf works works.dSYM works_nog
```

---

Next: [Week 2](../WEEK002/WEEK002.md).
