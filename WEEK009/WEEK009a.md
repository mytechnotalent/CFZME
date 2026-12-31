# Week 9a: Every Line and Every Step in LLDB

This is the second notebook of [Week 9](WEEK009.md), *Words in the Machine: Strings and Text*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**. This time you will look at a string the way the computer sees it: as a row of bytes in memory. You will find the zero byte with your own eyes, move it, watch a loop walk to it, see why `==` fails, and catch the Return key hiding at the end of a line you typed.

---

## The source code

The comment blocks (the file headers and the Doxygen comments) are left out here to keep the listings short. The line numbers on the left are the **real** line numbers in the full files, comments included, so they match what LLDB prints.

### `greeting.h`

```c
10  #ifndef GREETING_H
11  #define GREETING_H
12
14  #define GREETING_NAME_SIZE 16
15
17  #define GREETING_LINE_SIZE 48
18
24  int greeting_length(const char *text);
25
32  int greeting_same(const char *a, const char *b);
33
41  void greeting_copy(char *dest, int size, const char *src);
42
48  char greeting_upper_char(char c);
49
55  void greeting_upper(char *text);
56
62  void greeting_bytes(const char *text);
63
73  void greeting_hud(char *line, int size, int have, int total, int drones);
74
81  void greeting_ask(char *name, int size);
82
88  void greeting_hello(const char *name);
89
90  #endif /* GREETING_H */
```

### `greeting.c`

```c
10  #include "greeting.h"
11
12  #include <stdio.h>
13  #include <string.h>
14
20  static void greeting_trim(char *text)
21  {
22      int length = greeting_length(text);
23      if (length > 0 && text[length - 1] == '\n') text[length - 1] = '\0';
24  }
25
26  int greeting_length(const char *text)
27  {
28      int count = 0;
29      while (text[count] != '\0') {
30          count++;
31      }
32      return count;
33  }
34
35  int greeting_same(const char *a, const char *b)
36  {
37      return strcmp(a, b) == 0;
38  }
39
40  void greeting_copy(char *dest, int size, const char *src)
41  {
42      strncpy(dest, src, size - 1);
43      dest[size - 1] = '\0';
44  }
45
46  char greeting_upper_char(char c)
47  {
48      if (c >= 'a' && c <= 'z') return c - 'a' + 'A';
49      return c;
50  }
51
52  void greeting_upper(char *text)
53  {
54      for (int i = 0; text[i] != '\0'; i++) {
55          text[i] = greeting_upper_char(text[i]);
56      }
57  }
58
59  void greeting_bytes(const char *text)
60  {
61      int length = greeting_length(text);
62      for (int i = 0; i < length; i++) {
63          printf("  [%d] '%c' = %d\n", i, text[i], text[i]);
64      }
65      printf("  [%d] '\\0' = %d\n", length, text[length]);
66  }
67
68  void greeting_hud(char *line, int size, int have, int total, int drones)
69  {
70      snprintf(line, size, "Pieces: %d / %d   Drones: %d", have, total, drones);
71  }
72
73  void greeting_ask(char *name, int size)
74  {
75      printf("What is your name? ");
76      if (fgets(name, size, stdin) == NULL) name[0] = '\0';
77      greeting_trim(name);
78  }
79
80  void greeting_hello(const char *name)
81  {
82      printf("Hello, %s! Welcome to C.\n", name);
83  }
```

### `main.c`

```c
10  #include "greeting.h"
11
12  #include <stdio.h>
13  #include <string.h>
14
19  static void main_bytes(void)
20  {
21      char name[GREETING_NAME_SIZE] = "Ada";
22      printf("== A string is bytes ==\n");
23      printf("Text: %s\n", name);
24      greeting_bytes(name);
25      printf("Length by hand: %d\n", greeting_length(name));
26      printf("Length by strlen: %zu\n", strlen(name));
27  }
28
33  static void main_kinds(void)
34  {
35      const char *title = "C From Zero";
36      char name[GREETING_NAME_SIZE] = "ada";
37      name[0] = 'A';
38      printf("== Two kinds of string ==\n");
39      printf("Pointer to a literal: %s\n", title);
40      printf("Array you may change: %s\n", name);
41  }
42
47  static void main_compare(void)
48  {
49      char typed[GREETING_NAME_SIZE] = "open";
50      printf("== Comparing ==\n");
51      printf("open and open the same? %d\n", greeting_same(typed, "open"));
52      printf("open and Open the same? %d\n", greeting_same(typed, "Open"));
53      printf("strcmp of apple and banana: %d\n", strcmp("apple", "banana"));
54  }
55
60  static void main_copy(void)
61  {
62      char name[GREETING_NAME_SIZE];
63      printf("== Copying safely ==\n");
64      greeting_copy(name, GREETING_NAME_SIZE, "Grace");
65      printf("Short name: %s\n", name);
66      greeting_copy(name, GREETING_NAME_SIZE, "Bartholomew Maximilian");
67      printf("Long name:  %s (%d kept)\n", name, greeting_length(name));
68  }
69
74  static void main_hud(void)
75  {
76      char line[GREETING_LINE_SIZE];
77      printf("== Building text from numbers ==\n");
78      greeting_hud(line, GREETING_LINE_SIZE, 0, 3, 8);
79      printf("%s\n", line);
80      greeting_hud(line, GREETING_LINE_SIZE, 2, 3, 5);
81      printf("%s\n", line);
82  }
83
88  static void main_letters(void)
89  {
90      char shout[GREETING_NAME_SIZE] = "you win";
91      printf("== Letters are numbers ==\n");
92      printf("'A' is %d, and 'A' + 1 is '%c'\n", 'A', 'A' + 1);
93      printf("'a' - 'A' is %d\n", 'a' - 'A');
94      greeting_upper(shout);
95      printf("Shouted: %s\n", shout);
96  }
97
102 static void main_ask(void)
103 {
104     char name[GREETING_NAME_SIZE];
105     printf("== Reading a line ==\n");
106     greeting_ask(name, GREETING_NAME_SIZE);
107     greeting_hello(name);
108 }
109
114 int main(void)
115 {
116     main_bytes();
117     main_kinds();
118     main_compare();
119     main_copy();
120     main_hud();
121     main_letters();
122     main_ask();
123     return 0;
124 }
```

---

## Every line in words

### `greeting.h`

- **`#ifndef GREETING_H`** If the name `GREETING_H` has not been defined yet, keep reading. If it has, skip to `#endif`.
- **`#define GREETING_H`** Define the name `GREETING_H`, so that a second paste of this header is skipped.
- **`#define GREETING_NAME_SIZE 16`** From now on, swap the name `GREETING_NAME_SIZE` for the number `16`: the bytes in a name buffer, zero byte included.
- **`#define GREETING_LINE_SIZE 48`** Swap the name `GREETING_LINE_SIZE` for `48`: the bytes in a buffer for one line of game text.
- **`int greeting_length(const char *text);`** Declares a function that takes a string it will only read and hands back a whole number.
- **`int greeting_same(const char *a, const char *b);`** Declares a function that takes two strings it will only read and hands back a whole number.
- **`void greeting_copy(char *dest, int size, const char *src);`** Declares a function that takes a buffer it will write to, the size of that buffer, and a string it will only read.
- **`char greeting_upper_char(char c);`** Declares a function that takes one character and hands back one character.
- **`void greeting_upper(char *text);`** Declares a function that takes a string it will change.
- **`void greeting_bytes(const char *text);`** Declares a function that takes a string it will only read and hands back nothing.
- **`void greeting_hud(char *line, int size, int have, int total, int drones);`** Declares a function that takes a buffer, its size and three whole numbers.
- **`void greeting_ask(char *name, int size);`** Declares a function that takes a buffer and its size.
- **`void greeting_hello(const char *name);`** Declares a function that takes a string it will only read.
- **`#endif /* GREETING_H */`** Ends the part that the include guard can skip.

### `greeting.c`

- **`#include "greeting.h"`** Pastes in this module's own header: the two constants and the nine declarations.
- **`#include <stdio.h>`** Pastes in the system header that declares `printf`, `snprintf`, `fgets` and `stdin`.
- **`#include <string.h>`** Pastes in the system header that declares `strcmp` and `strncpy`.
- **`static void greeting_trim(char *text)`** Begins a private helper that only this file can call. Its one parameter is a string it will change.
- **`int length = greeting_length(text);`** Counts the characters in the string and stores the count in `length`.
- **`if (length > 0 && text[length - 1] == '\n') text[length - 1] = '\0';`** If the string is not empty and its last character is a new line, puts a zero byte over that new line.
- **`int greeting_length(const char *text)`** Begins the definition of `greeting_length`.
- **`int count = 0;`** Makes the counter, starting at zero.
- **`while (text[count] != '\0') {`** As long as the box at index `count` is not the zero byte, run the body.
- **`count++;`** Adds one to the counter, which also moves on to the next box.
- **`}`** Ends the loop body and goes back up to the test.
- **`return count;`** Hands back the number of characters that came before the zero byte.
- **`int greeting_same(const char *a, const char *b)`** Begins the definition of `greeting_same`.
- **`return strcmp(a, b) == 0;`** Compares the two strings character by character. Hands back 1 if `strcmp` gave zero, and 0 if it gave anything else.
- **`void greeting_copy(char *dest, int size, const char *src)`** Begins the definition of `greeting_copy`.
- **`strncpy(dest, src, size - 1);`** Copies at most `size - 1` characters from `src` into `dest`, and fills any boxes left over, of those `size - 1`, with zero bytes.
- **`dest[size - 1] = '\0';`** Puts a zero byte in the last box of the buffer, so the string always has an end.
- **`char greeting_upper_char(char c)`** Begins the definition of `greeting_upper_char`.
- **`if (c >= 'a' && c <= 'z') return c - 'a' + 'A';`** If `c` is one of the 26 small letters, hands back the capital letter at the same distance from `'A'`.
- **`return c;`** Otherwise hands the character back unchanged.
- **`void greeting_upper(char *text)`** Begins the definition of `greeting_upper`.
- **`for (int i = 0; text[i] != '\0'; i++) {`** Starts `i` at 0, runs the body while the box at `i` is not the zero byte, and adds one to `i` after each turn.
- **`text[i] = greeting_upper_char(text[i]);`** Replaces the character in box `i` with its capital.
- **`void greeting_bytes(const char *text)`** Begins the definition of `greeting_bytes`.
- **`int length = greeting_length(text);`** Counts the characters once and keeps the count.
- **`for (int i = 0; i < length; i++) {`** Runs the body once for each character, with `i` going from 0 to `length - 1`.
- **`printf("  [%d] '%c' = %d\n", i, text[i], text[i]);`** Prints the index, then the box as a character, then the same box as a number.
- **`printf("  [%d] '\\0' = %d\n", length, text[length]);`** Prints one more line for the zero byte: its index, the two characters `\0` spelled out, and its value.
- **`void greeting_hud(char *line, int size, int have, int total, int drones)`** Begins the definition of `greeting_hud`.
- **`snprintf(line, size, "Pieces: %d / %d   Drones: %d", have, total, drones);`** Builds the text in `line`, with the three numbers in the three gaps, writing no more than `size` bytes and always ending with a zero byte.
- **`void greeting_ask(char *name, int size)`** Begins the definition of `greeting_ask`.
- **`printf("What is your name? ");`** Prints the question, with no new line after it.
- **`if (fgets(name, size, stdin) == NULL) name[0] = '\0';`** Reads one line from the keyboard into `name`, at most `size - 1` characters. If there was nothing to read, makes `name` an empty string.
- **`greeting_trim(name);`** Cuts the new-line character off the end of the name.
- **`void greeting_hello(const char *name)`** Begins the definition of `greeting_hello`.
- **`printf("Hello, %s! Welcome to C.\n", name);`** Prints the greeting, with the characters of `name` where the `%s` is.

### `main.c`

- **`#include "greeting.h"`** Pastes in the constants and the declarations of the `greeting` functions.
- **`#include <stdio.h>`** Pastes in the declaration of `printf`.
- **`#include <string.h>`** Pastes in the declarations of `strlen` and `strcmp`.
- **`static void main_bytes(void)`** Begins the first demo, a private helper of this file.
- **`char name[GREETING_NAME_SIZE] = "Ada";`** Makes an array of 16 `char`, with `A`, `d`, `a` in the first three boxes and zero bytes in the rest.
- **`printf("== A string is bytes ==\n");`** Prints the title of the demo.
- **`printf("Text: %s\n", name);`** Prints the string.
- **`greeting_bytes(name);`** Prints each byte of the string as a character and as a number.
- **`printf("Length by hand: %d\n", greeting_length(name));`** Counts the string with your own loop and prints the count.
- **`printf("Length by strlen: %zu\n", strlen(name));`** Counts the string with the library's function and prints the count.
- **`static void main_kinds(void)`** Begins the second demo.
- **`const char *title = "C From Zero";`** Makes a pointer that holds the address of a string literal. The characters may only be read.
- **`char name[GREETING_NAME_SIZE] = "ada";`** Makes an array of 16 `char` that holds a copy of `ada`.
- **`name[0] = 'A';`** Changes the first box of the array to a capital `A`.
- **`printf("== Two kinds of string ==\n");`** Prints the title of the demo.
- **`printf("Pointer to a literal: %s\n", title);`** Prints the text that `title` points at.
- **`printf("Array you may change: %s\n", name);`** Prints the text in the array.
- **`static void main_compare(void)`** Begins the third demo.
- **`char typed[GREETING_NAME_SIZE] = "open";`** Makes an array that holds the word `open`.
- **`printf("== Comparing ==\n");`** Prints the title of the demo.
- **`printf("open and open the same? %d\n", greeting_same(typed, "open"));`** Compares the array with a literal that has the same letters, and prints the answer.
- **`printf("open and Open the same? %d\n", greeting_same(typed, "Open"));`** Compares the array with a literal that starts with a capital, and prints the answer.
- **`printf("strcmp of apple and banana: %d\n", strcmp("apple", "banana"));`** Prints the raw number that `strcmp` hands back for two different words.
- **`static void main_copy(void)`** Begins the fourth demo.
- **`char name[GREETING_NAME_SIZE];`** Makes a buffer of 16 `char` with no starting value. It holds junk.
- **`printf("== Copying safely ==\n");`** Prints the title of the demo.
- **`greeting_copy(name, GREETING_NAME_SIZE, "Grace");`** Copies a short name into the buffer.
- **`printf("Short name: %s\n", name);`** Prints the buffer.
- **`greeting_copy(name, GREETING_NAME_SIZE, "Bartholomew Maximilian");`** Copies a name that is too long. Only 15 characters go in.
- **`printf("Long name:  %s (%d kept)\n", name, greeting_length(name));`** Prints what was kept and how many characters that is.
- **`static void main_hud(void)`** Begins the fifth demo.
- **`char line[GREETING_LINE_SIZE];`** Makes a buffer of 48 `char` with no starting value.
- **`printf("== Building text from numbers ==\n");`** Prints the title of the demo.
- **`greeting_hud(line, GREETING_LINE_SIZE, 0, 3, 8);`** Builds the status line for 0 of 3 pieces and 8 drones.
- **`printf("%s\n", line);`** Prints the line that was built.
- **`greeting_hud(line, GREETING_LINE_SIZE, 2, 3, 5);`** Builds the line again, over the old one, for 2 of 3 pieces and 5 drones.
- **`printf("%s\n", line);`** Prints the new line.
- **`static void main_letters(void)`** Begins the sixth demo.
- **`char shout[GREETING_NAME_SIZE] = "you win";`** Makes an array that holds `you win`.
- **`printf("== Letters are numbers ==\n");`** Prints the title of the demo.
- **`printf("'A' is %d, and 'A' + 1 is '%c'\n", 'A', 'A' + 1);`** Prints `A` as a number, and the number one above it as a character.
- **`printf("'a' - 'A' is %d\n", 'a' - 'A');`** Prints the distance between a small letter and its capital.
- **`greeting_upper(shout);`** Turns every small letter in the array into a capital.
- **`printf("Shouted: %s\n", shout);`** Prints the changed array.
- **`static void main_ask(void)`** Begins the seventh demo.
- **`char name[GREETING_NAME_SIZE];`** Makes a buffer of 16 `char` for the name that will be typed.
- **`printf("== Reading a line ==\n");`** Prints the title of the demo.
- **`greeting_ask(name, GREETING_NAME_SIZE);`** Asks the question and reads the answer into the buffer.
- **`greeting_hello(name);`** Greets the name that was typed.
- **`int main(void)`** Begins `main`, the function the computer calls first.
- **`main_bytes();`** to **`main_ask();`** Seven calls that run the seven demos in order.
- **`return 0;`** Ends `main` and hands zero back to macOS, which means the program ended well.

### `Makefile`

- **`PROGRAM := greeting`** The name of the program to build.
- **`CC := cc`** The compiler to use.
- **`CFLAGS := -std=c17 -Wall -Wextra`** The options for the compiler: the C17 rules, and the warnings turned on.
- **`SOURCES := main.c greeting.c`** Every `.c` file of the program.
- **`HEADERS := greeting.h`** The header that the `.c` files share.
- **`all: $(PROGRAM)`** Typing `make` builds `greeting`.
- **`$(PROGRAM): $(SOURCES) $(HEADERS)`** `greeting` must be rebuilt when any of the three files is newer than it.
- **`$(CC) $(CFLAGS) $(SOURCES) -o $@`** The command: compile both `.c` files and link them into `greeting`.
- **`clean:`** and **`rm -f $(PROGRAM)`** Typing `make clean` deletes the built program.
- **`.PHONY: all clean`** Says that `all` and `clean` are jobs, not files.

### `build.sh`

- **`#!/bin/bash`** Run this script with `bash`.
- **`set -euo pipefail`** Stop at the first command that fails.
- **`HERE="$(cd "$(dirname "$0")" && pwd)"`** Work out the folder this script lives in.
- **`PROGRAM="greeting"`** The name of the program to build.
- **`SOURCES="main.c greeting.c"`** Every `.c` file of the program.
- **`cd "$HERE"`** Move into that folder.
- **`cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"`** Compile both `.c` files and link them into `greeting`.
- **`echo "Built: $PROGRAM"`** Print a line to say the build worked.

---

## How to open the program in LLDB

LLDB needs extra notes inside the program that tie each piece of machine code back to a line of your source. The `-g` flag tells the compiler to add those notes. From the `WEEK009` folder, build both `.c` files with `-g`:

```
cc -g -std=c17 -Wall -Wextra main.c greeting.c -o greeting
```

Then open the program in LLDB:

```
lldb ./greeting
```

LLDB answers with its prompt, `(lldb)`. Nothing is running yet.

Things to know before you start:

- LLDB prints the full path of your program. In the output below, that path is cut short to `...`.
- The process number after the word `Process`, and the long numbers that start with `0x`, will be different on your Mac.
- The eight parts below were each recorded in a fresh LLDB session, so the breakpoint numbers start again at 1. If you do them all in one session, type `breakpoint delete` and answer `y` between parts to clear the old breakpoints.
- Your program's own output and LLDB's messages share one screen, so a line that the program prints may show up a line earlier or later than it does here.
- The program asks for your name at the end. Parts 1 to 7 stop the program with `kill` before it gets that far. Part 8 is about that question.
- Building with `-g` also leaves a folder called `greeting.dSYM` next to the program. When you have finished, remove both with `rm -rf greeting greeting.dSYM`.

---

## The commands you will use

| Command | Short form | What it does |
| ------- | ---------- | ------------ |
| `breakpoint set --name main_bytes` | `b main_bytes` | Stop when the function `main_bytes` starts |
| `breakpoint set --file greeting.c --line 29` | `b greeting.c:29` | Stop at one line of one file |
| `run` | `r` | Start the program |
| `next` | `n` | Run one line, stepping over any call |
| `step` | `s` | Run one line, stepping into a call |
| `finish` | | Run to the end of this function and show what it returns |
| `frame variable` | `fr v` | Show the parameters and local variables of this function |
| `p name` | | Print one value |
| `p/d name[0]` | | Print one value as a number (`d` for decimal) |
| `memory read &name` | `x &name` | Show the raw bytes of memory, starting at an address |
| `expr name[0] = 'I'` | | Run a small piece of C, such as changing a variable |
| `bt` | | Show the call stack |
| `continue` | `c` | Run until the next breakpoint, or the end |
| `kill` | | Stop the program |
| `quit` | `q` | Leave LLDB |

The new command this week is **`memory read`**. Every other command shows you a variable the way C thinks of it. `memory read` shows you the bytes themselves.

---

## Every step, part 1: a string is a row of bytes

**1. Set a breakpoint on `main_bytes` and run.**

```
(lldb) breakpoint set --name main_bytes
Breakpoint 1: where = greeting`main_bytes + 28 at main.c:21:10, address = 0x0000000100000510
(lldb) run
Process 35885 launched: '.../greeting' (arm64)
Process 35885 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000510 greeting`main_bytes at main.c:21:10
   18  	 */
   19  	static void main_bytes(void)
   20  	{
-> 21  	    char name[GREETING_NAME_SIZE] = "Ada";
    	         ^
   22  	    printf("== A string is bytes ==\n");
   23  	    printf("Text: %s\n", name);
   24  	    greeting_bytes(name);
Target 0: (greeting) stopped.
```

The arrow is on line 21. That line has **not run yet**. The array `name` exists, but nothing has been put in it.

**2. Look at the array before it is set.**

```
(lldb) frame variable
(char[16]) name = "\b\xe8\xdfo\U00000001\0\0\0 \xcd=\U00000003\U00000002"
```

Junk. LLDB is trying to show 16 leftover bytes as text. The `\x` and `\U` codes are its way of writing bytes that are not printable characters. Yours will be different. This is what a buffer holds before you fill it.

**3. Run line 21 and look again.**

```
(lldb) next
Process 35885 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000528 greeting`main_bytes at main.c:22:5
   19  	static void main_bytes(void)
   20  	{
   21  	    char name[GREETING_NAME_SIZE] = "Ada";
-> 22  	    printf("== A string is bytes ==\n");
    	    ^
   23  	    printf("Text: %s\n", name);
   24  	    greeting_bytes(name);
   25  	    printf("Length by hand: %d\n", greeting_length(name));
Target 0: (greeting) stopped.
(lldb) frame variable
(char[16]) name = "Ada"
```

Now it is `"Ada"`. LLDB shows the type too: `char[16]`, an array of 16 `char`.

**4. Look at the boxes one at a time.**

> **Stop and predict:** `name[0]`, `name[1]` and `name[2]` hold the letters. What is in `name[3]`? What about `name[4]`?

```
(lldb) p name
(char[16]) "Ada"
(lldb) p name[0]
(char) 'A'
(lldb) p name[1]
(char) 'd'
(lldb) p name[2]
(char) 'a'
(lldb) p name[3]
(char) '\0'
(lldb) p name[4]
(char) '\0'
```

There it is. Box 3 holds `'\0'`, the zero byte, right after the last letter. Box 4 is zero as well: when you set up an array with a short literal, C fills all the boxes left over with zeros.

**5. See a letter as a number.**

```
(lldb) p/d name[0]
(char) 65
```

`p/d` means "print as a decimal number". The same box that showed `'A'` now shows `65`. LLDB still calls its type `char`. A `char` **is** a small number.

**6. Ask for the size.**

```
(lldb) p sizeof(name)
(unsigned long) 16
```

16 bytes: the room, not the length of the text. (`unsigned long` is the type behind `size_t` on your Mac.)

**7. Read the raw memory.**

```
(lldb) memory read &name
0x16fdfe5b0: 41 64 61 00 00 00 00 00 00 00 00 00 00 00 00 00  Ada.............
0x16fdfe5c0: 00 00 00 40 00 00 00 00 72 00 9d 5d 86 fc c4 c9  ...@....r..]....
```

This is the string as it really sits in your Mac's memory. Read the first row in three parts:

| Part | What it is |
| ---- | ---------- |
| `0x16fdfe5b0:` | The address of the first byte shown. This is where `name` lives. |
| `41 64 61 00 00 ...` | Sixteen bytes, each written as two **hexadecimal** digits |
| `Ada.............` | The same sixteen bytes as characters. A `.` stands for a byte that has no printable shape. |

**Hexadecimal** (or "hex") is a way of writing numbers with sixteen digits instead of ten: `0` to `9` and then `a` to `f`. Programmers use it for bytes because every byte fits in exactly two hex digits. You do not need to do hex math. You only need this: `41` in hex is 65, `64` is 100, and `61` is 97. Those are `A`, `d` and `a`. Then comes `00`, the zero byte.

The second row is the 16 bytes **after** your array. They are not part of `name`. They belong to something else. LLDB showed them only because `memory read` shows 32 bytes when you do not say how many.

**8. Read the same bytes as plain numbers.** Ask for 6 boxes of size 1, in decimal:

```
(lldb) memory read --size 1 --format d --count 6 &name
0x16fdfe5b0: 65
0x16fdfe5b1: 100
0x16fdfe5b2: 97
0x16fdfe5b3: 0
0x16fdfe5b4: 0
0x16fdfe5b5: 0
```

One byte on each line, with its own address. `65`, `100`, `97`, `0`. These are the very numbers your program prints in its first demo. Look at the addresses on the left: `...5b0`, `...5b1`, `...5b2`. Each box is exactly one address after the one before. That is what "side by side in memory" means.

**9. Read them as characters.**

```
(lldb) memory read --size 1 --format c --count 16 &name
0x16fdfe5b0: Ada\0\0\0\0\0\0\0\0\0\0\0\0\0
```

All 16 boxes of `name`, as characters: three letters and thirteen zero bytes.

**10. See where a string starts.**

```
(lldb) p &name[0]
(char *) 0x000000016fdfe5b0 "Ada"
(lldb) p &name[1]
(char *) 0x000000016fdfe5b1 "da"
```

`&name[0]` is the address of box 0, and LLDB shows the string that starts there: `"Ada"`. `&name[1]` is one address higher, and the string that starts **there** is `"da"`. A string is just "start at this address and read until a zero byte". Start one box later and you get a shorter string.

**11. Change a letter while the program is stopped.**

```
(lldb) expr name[0] = 'I'
(char) $3 = 'I'
(lldb) p name
(char[16]) "Ida"
```

`expr` ran a piece of C: it stored `'I'` in box 0. The string is now `"Ida"`. You changed one byte.

**12. Put a zero byte in the middle.**

> **Stop and predict:** box 1 holds `'d'`. If you put a zero there, what will the string be? What will `greeting_length` say?

```
(lldb) expr name[1] = 0
(char) $4 = '\0'
(lldb) p name
(char[16]) "I\0a"
(lldb) memory read --size 1 --format c --count 8 &name
0x16fdfe5b0: I\0a\0\0\0\0\0
(lldb) p greeting_length(name)
(int) 1
```

LLDB, which knows the array has 16 boxes, shows you all three facts at once: `"I\0a"`. The `a` is still there in box 2. But `greeting_length` says `1`, because it stops at the first zero byte. (You just called your own function from LLDB, as you did in Week 3a.)

**13. Let the program print it.**

```
(lldb) next
== A string is bytes ==
Process 35885 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000538 greeting`main_bytes at main.c:23:5
   20  	{
   21  	    char name[GREETING_NAME_SIZE] = "Ada";
   22  	    printf("== A string is bytes ==\n");
-> 23  	    printf("Text: %s\n", name);
    	    ^
   24  	    greeting_bytes(name);
   25  	    printf("Length by hand: %d\n", greeting_length(name));
   26  	    printf("Length by strlen: %zu\n", strlen(name));
Target 0: (greeting) stopped.
(lldb) next
Text: I
Process 35885 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000550 greeting`main_bytes at main.c:24:5
   21  	    char name[GREETING_NAME_SIZE] = "Ada";
   22  	    printf("== A string is bytes ==\n");
   23  	    printf("Text: %s\n", name);
-> 24  	    greeting_bytes(name);
    	    ^
   25  	    printf("Length by hand: %d\n", greeting_length(name));
   26  	    printf("Length by strlen: %zu\n", strlen(name));
   27  	}
Target 0: (greeting) stopped.
```

`Text: I`. The program printed one letter. The `a` is still in memory and `printf` never reached it. **Wherever the first zero byte is, the string ends.**

**14. Stop the program.**

```
(lldb) kill
Process 35885 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 2: walking to the zero byte

Now watch `greeting_length` find the end of a string, one box at a time.

**15. Set a breakpoint on the `while` line and run.**

```
(lldb) breakpoint set --file greeting.c --line 29
Breakpoint 1: where = greeting`greeting_length + 12 at greeting.c:29:5, address = 0x0000000100000a00
(lldb) run
== A string is bytes ==
Text: Ada
Process 35917 launched: '.../greeting' (arm64)
Process 35917 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000a00 greeting`greeting_length(text="Ada") at greeting.c:29:5
   26  	int greeting_length(const char *text)
   27  	{
   28  	    int count = 0;
-> 29  	    while (text[count] != '\0') {
    	    ^
   30  	        count++;
   31  	    }
   32  	    return count;
Target 0: (greeting) stopped.
```

The first `frame #0` line shows the parameter: `text="Ada"`. The first two lines of the demo were printed already.

**16. Ask how you got here.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
   * frame #0: 0x0000000100000a00 greeting`greeting_length(text="Ada") at greeting.c:29:5
     frame #1: 0x0000000100000b94 greeting`greeting_bytes(text="Ada") at greeting.c:61:18
     frame #2: 0x0000000100000554 greeting`main_bytes at main.c:24:5
     frame #3: 0x00000001000004cc greeting`main at main.c:116:5
     frame #4: 0x0000000198774f90 dyld`start + 6652
```

`main` called `main_bytes`, which called `greeting_bytes`, which called `greeting_length`. This is the call on line 61 of `greeting.c`, where `greeting_bytes` measures the string before it prints the bytes.

**17. Look at the variables.**

```
(lldb) frame variable
(const char *) text = 0x000000016fdfe5b0 "Ada"
(int) count = 0
(lldb) p text[count]
(const char) 'A'
```

`text` is a pointer. Its value is an address: `0x000000016fdfe5b0`. Compare it with the address `memory read` printed in step 7. **It is the same number.** The function did not get a copy of the array. It got the address of box 0 of the array in `main_bytes`.

`count` is 0, and the box at index 0 is `'A'`.

**18. Go once round the loop.**

```
(lldb) next
Process 35917 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000a18 greeting`greeting_length(text="Ada") at greeting.c:30:14
   27  	{
   28  	    int count = 0;
   29  	    while (text[count] != '\0') {
-> 30  	        count++;
    	             ^
   31  	    }
   32  	    return count;
   33  	}
Target 0: (greeting) stopped.
(lldb) next
Process 35917 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000a24 greeting`greeting_length(text="Ada") at greeting.c:29:5
   26  	int greeting_length(const char *text)
   27  	{
   28  	    int count = 0;
-> 29  	    while (text[count] != '\0') {
    	    ^
   30  	        count++;
   31  	    }
   32  	    return count;
Target 0: (greeting) stopped.
```

The first `next` moved into the body, onto `count++`. The second ran it and went back up to the test on line 29.

```
(lldb) frame variable
(const char *) text = 0x000000016fdfe5b0 "Ada"
(int) count = 1
(lldb) p text[count]
(const char) 'd'
```

`count` is 1. The box at index 1 is `'d'`. Not zero, so the loop will go round again.

**19. Go round again.**

```
(lldb) next
Process 35917 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000a18 greeting`greeting_length(text="Ada") at greeting.c:30:14
   27  	{
   28  	    int count = 0;
   29  	    while (text[count] != '\0') {
-> 30  	        count++;
    	             ^
   31  	    }
   32  	    return count;
   33  	}
Target 0: (greeting) stopped.
(lldb) next
Process 35917 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000a24 greeting`greeting_length(text="Ada") at greeting.c:29:5
   26  	int greeting_length(const char *text)
   27  	{
   28  	    int count = 0;
-> 29  	    while (text[count] != '\0') {
    	    ^
   30  	        count++;
   31  	    }
   32  	    return count;
Target 0: (greeting) stopped.
(lldb) p count
(int) 2
(lldb) p text[count]
(const char) 'a'
```

`count` is 2 and the box holds `'a'`. Still not zero.

**20. And again.**

> **Stop and predict:** after this turn `count` will be 3. What is in `text[3]`? What will the loop do?

```
(lldb) next
Process 35917 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000a18 greeting`greeting_length(text="Ada") at greeting.c:30:14
   27  	{
   28  	    int count = 0;
   29  	    while (text[count] != '\0') {
-> 30  	        count++;
    	             ^
   31  	    }
   32  	    return count;
   33  	}
Target 0: (greeting) stopped.
(lldb) next
Process 35917 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000a24 greeting`greeting_length(text="Ada") at greeting.c:29:5
   26  	int greeting_length(const char *text)
   27  	{
   28  	    int count = 0;
-> 29  	    while (text[count] != '\0') {
    	    ^
   30  	        count++;
   31  	    }
   32  	    return count;
Target 0: (greeting) stopped.
(lldb) p count
(int) 3
(lldb) p text[count]
(const char) '\0'
```

`text[3]` is `'\0'`. The test on line 29 is about to fail.

**21. Watch the loop end.**

```
(lldb) next
Process 35917 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000a28 greeting`greeting_length(text="Ada") at greeting.c:32:12
   29  	    while (text[count] != '\0') {
   30  	        count++;
   31  	    }
-> 32  	    return count;
    	           ^
   33  	}
   34  	
   35  	int greeting_same(const char *a, const char *b)
Target 0: (greeting) stopped.
```

This time `next` did not go into the body. It jumped past the closing brace to `return count;`. The loop is over.

**22. Catch the return value.**

```
(lldb) finish
Process 35917 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $0 = 3

       frame #0: 0x0000000100000b94 greeting`greeting_bytes(text="Ada") at greeting.c:61:9
   58  	
   59  	void greeting_bytes(const char *text)
   60  	{
-> 61  	    int length = greeting_length(text);
    	        ^
   62  	    for (int i = 0; i < length; i++) {
   63  	        printf("  [%d] '%c' = %d\n", i, text[i], text[i]);
   64  	    }
Target 0: (greeting) stopped.
```

`Return value: (int) $0 = 3`. Three turns of the loop, three characters, and the walk stopped at the zero byte.

**23. Stop the program.**

```
(lldb) kill
Process 35917 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 3: a pointer and an array

**24. Stop in `main_kinds`, after both strings are set up.**

```
(lldb) breakpoint set --file main.c --line 38
Breakpoint 1: where = greeting`main_kinds + 72 at main.c:38:5, address = 0x0000000100000604
(lldb) run
== A string is bytes ==
Text: Ada
  [0] 'A' = 65
  [1] 'd' = 100
  [2] 'a' = 97
  [3] '\0' = 0
Length by hand: 3
Length by strlen: 3
Process 35922 launched: '.../greeting' (arm64)
Process 35922 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000604 greeting`main_kinds at main.c:38:5
   35  	    const char *title = "C From Zero";
   36  	    char name[GREETING_NAME_SIZE] = "ada";
   37  	    name[0] = 'A';
-> 38  	    printf("== Two kinds of string ==\n");
    	    ^
   39  	    printf("Pointer to a literal: %s\n", title);
   40  	    printf("Array you may change: %s\n", name);
   41  	}
Target 0: (greeting) stopped.
```

**25. Look at both variables.**

```
(lldb) frame variable
(const char *) title = 0x0000000100000e8e "C From Zero"
(char[16]) name = "Ada"
```

LLDB shows the difference in the types. `title` is a `const char *`: a pointer, and LLDB prints the address it holds before the text. `name` is a `char[16]`: an array, shown as its contents. (`name` is `"Ada"` with a capital, because line 37 has already run.)

Now look hard at the address in `title`: `0x0000000100000e8e`. In part 1 the array lived at `0x16fdfe5b0`. These two numbers are nowhere near each other. The array lives in the part of memory used for local variables. The literal lives somewhere else entirely.

**26. Compare the sizes.**

```
(lldb) p sizeof(title)
(unsigned long) 8
(lldb) p sizeof(name)
(unsigned long) 16
```

8 bytes for the pointer, whatever it points at. 16 bytes for the array.

**27. Find the zero byte of the literal.**

```
(lldb) p title[0]
(const char) 'C'
(lldb) p title[11]
(const char) '\0'
(lldb) memory read --size 1 --format c --count 12 title
0x100000e8e: C From Zero\0
```

`C From Zero` is 11 characters, so they are in boxes 0 to 10, and box 11 holds the zero byte. You never typed it. The compiler put it there. Notice that `memory read` took `title` with no `&` in front: `title` already **is** an address.

**28. Ask LLDB where the literal lives.**

```
(lldb) image lookup --address title
      Address: greeting[0x0000000100000e8e] (greeting.__TEXT.__cstring + 78)
      Summary: "C From Zero"
```

`greeting.__TEXT.__cstring`. Read it as: "inside the program file `greeting`, in the part called `__TEXT`, in the section for C strings." `__TEXT` is the read-only part of a program on a Mac. That is why writing to a literal ends in a bus error, and why the pointer must be `const`.

**29. Stop the program.**

```
(lldb) kill
Process 35922 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 4: why `==` fails

**30. Stop inside `greeting_same`.**

```
(lldb) breakpoint set --name greeting_same
Breakpoint 1: where = greeting`greeting_same + 20 at greeting.c:37:19, address = 0x0000000100000a48
(lldb) run
== A string is bytes ==
Text: Ada
  [0] 'A' = 65
  [1] 'd' = 100
  [2] 'a' = 97
  [3] '\0' = 0
Length by hand: 3
Length by strlen: 3
== Two kinds of string ==
Pointer to a literal: C From Zero
Array you may change: Ada
== Comparing ==
Process 35928 launched: '.../greeting' (arm64)
Process 35928 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000a48 greeting`greeting_same(a="open", b="open") at greeting.c:37:19
   34  	
   35  	int greeting_same(const char *a, const char *b)
   36  	{
-> 37  	    return strcmp(a, b) == 0;
    	                  ^
   38  	}
   39  	
   40  	void greeting_copy(char *dest, int size, const char *src)
Target 0: (greeting) stopped.
```

`frame #0` shows `a="open", b="open"`. To the eye they are the same.

**31. Look at the addresses.**

```
(lldb) frame variable
(const char *) a = 0x000000016fdfe5b0 "open"
(const char *) b = 0x0000000100000f16 "open"
```

Same text, two different addresses. `a` points into the array `typed` in `main_compare`. `b` points at the literal `"open"` inside the program.

**32. Compare both ways.**

```
(lldb) p a == b
(bool) false
(lldb) p (int)strcmp(a, b)
(int) 0
```

`a == b` is **false**: it compared `0x000000016fdfe5b0` with `0x0000000100000f16`, and those are different numbers. `strcmp(a, b)` is `0`: it compared the characters, and found no difference. (The `(int)` in front tells LLDB what type `strcmp` hands back, because LLDB has no notes about library functions.)

**33. Catch the answer.**

```
(lldb) finish
Process 35928 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (int) $0 = 1

       frame #0: 0x00000001000006bc greeting`main_compare at main.c:51:5
   48  	{
   49  	    char typed[GREETING_NAME_SIZE] = "open";
   50  	    printf("== Comparing ==\n");
-> 51  	    printf("open and open the same? %d\n", greeting_same(typed, "open"));
    	    ^
   52  	    printf("open and Open the same? %d\n", greeting_same(typed, "Open"));
   53  	    printf("strcmp of apple and banana: %d\n", strcmp("apple", "banana"));
   54  	}
Target 0: (greeting) stopped.
```

`greeting_same` hands back `1`: yes, the same.

**34. Stop the program.**

```
(lldb) kill
Process 35928 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 5: a safe copy

**35. Stop in `main_copy`, before the first copy.**

```
(lldb) breakpoint set --file main.c --line 64
Breakpoint 1: where = greeting`main_copy + 56 at main.c:64:5, address = 0x0000000100000778
(lldb) run
== A string is bytes ==
Text: Ada
  [0] 'A' = 65
  [1] 'd' = 100
  [2] 'a' = 97
  [3] '\0' = 0
Length by hand: 3
Length by strlen: 3
== Two kinds of string ==
Pointer to a literal: C From Zero
Array you may change: Ada
== Comparing ==
open and open the same? 1
open and Open the same? 0
strcmp of apple and banana: -1
== Copying safely ==
Process 35933 launched: '.../greeting' (arm64)
Process 35933 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000778 greeting`main_copy at main.c:64:5
   61  	{
   62  	    char name[GREETING_NAME_SIZE];
   63  	    printf("== Copying safely ==\n");
-> 64  	    greeting_copy(name, GREETING_NAME_SIZE, "Grace");
    	    ^
   65  	    printf("Short name: %s\n", name);
   66  	    greeting_copy(name, GREETING_NAME_SIZE, "Bartholomew Maximilian");
   67  	    printf("Long name:  %s (%d kept)\n", name, greeting_length(name));
Target 0: (greeting) stopped.
```

**36. Look at the empty buffer.**

```
(lldb) p name
(char[16]) "\0\0\0\0\0\0\0\0\0\0\0@"
(lldb) memory read --size 1 --format c --count 16 &name
0x16fdfe5c8: \0\0\0\0\0\0\0\0\0\0\0@\0\0\0\0
```

`name` was made with no starting value, so it holds whatever was left in that memory. Here it is mostly zeros and one stray `@`. On your Mac it may be different. A buffer is not a string until something puts a string in it.

**37. Step into `greeting_copy`.**

```
(lldb) step
Process 35933 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100000a80 greeting`greeting_copy(dest="", size=16, src="Grace") at greeting.c:42:5
   39  	
   40  	void greeting_copy(char *dest, int size, const char *src)
   41  	{
-> 42  	    strncpy(dest, src, size - 1);
    	    ^
   43  	    dest[size - 1] = '\0';
   44  	}
   45  	
Target 0: (greeting) stopped.
(lldb) frame variable
(char *) dest = 0x000000016fdfe5c8 ""
(int) size = 16
(const char *) src = 0x0000000100000f72 "Grace"
```

`dest` holds the address of the buffer in `main_copy`. `size` is 16. `src` points at the literal `"Grace"`, at a low address inside the program.

**38. Run the `strncpy` line and read the buffer.**

```
(lldb) next
Process 35933 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000aa0 greeting`greeting_copy(dest="Grace", size=16, src="Grace") at greeting.c:43:5
   40  	void greeting_copy(char *dest, int size, const char *src)
   41  	{
   42  	    strncpy(dest, src, size - 1);
-> 43  	    dest[size - 1] = '\0';
    	    ^
   44  	}
   45  	
   46  	char greeting_upper_char(char c)
Target 0: (greeting) stopped.
(lldb) memory read --size 1 --format c --count 16 dest
0x16fdfe5c8: Grace\0\0\0\0\0\0\0\0\0\0\0
```

`Grace`, and then eleven zero bytes. `strncpy` copied the five letters and then filled the rest of its 15 boxes with zeros. The stray `@` is gone.

**39. Run the last line and go back to the caller.**

```
(lldb) next
Process 35933 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000ab4 greeting`greeting_copy(dest="Grace", size=16, src="Grace") at greeting.c:44:1
   41  	{
   42  	    strncpy(dest, src, size - 1);
   43  	    dest[size - 1] = '\0';
-> 44  	}
    	^
   45  	
   46  	char greeting_upper_char(char c)
   47  	{
Target 0: (greeting) stopped.
(lldb) finish
Process 35933 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x0000000100000784 greeting`main_copy at main.c:64:5
   61  	{
   62  	    char name[GREETING_NAME_SIZE];
   63  	    printf("== Copying safely ==\n");
-> 64  	    greeting_copy(name, GREETING_NAME_SIZE, "Grace");
    	    ^
   65  	    printf("Short name: %s\n", name);
   66  	    greeting_copy(name, GREETING_NAME_SIZE, "Bartholomew Maximilian");
   67  	    printf("Long name:  %s (%d kept)\n", name, greeting_length(name));
Target 0: (greeting) stopped.
(lldb) p name
(char[16]) "Grace"
```

**40. Run on to just after the second copy.**

```
(lldb) next
Process 35933 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000788 greeting`main_copy at main.c:65:5
   62  	    char name[GREETING_NAME_SIZE];
   63  	    printf("== Copying safely ==\n");
   64  	    greeting_copy(name, GREETING_NAME_SIZE, "Grace");
-> 65  	    printf("Short name: %s\n", name);
    	    ^
   66  	    greeting_copy(name, GREETING_NAME_SIZE, "Bartholomew Maximilian");
   67  	    printf("Long name:  %s (%d kept)\n", name, greeting_length(name));
   68  	}
Target 0: (greeting) stopped.
(lldb) next
Short name: Grace
Process 35933 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000007a4 greeting`main_copy at main.c:66:5
   63  	    printf("== Copying safely ==\n");
   64  	    greeting_copy(name, GREETING_NAME_SIZE, "Grace");
   65  	    printf("Short name: %s\n", name);
-> 66  	    greeting_copy(name, GREETING_NAME_SIZE, "Bartholomew Maximilian");
    	    ^
   67  	    printf("Long name:  %s (%d kept)\n", name, greeting_length(name));
   68  	}
   69  	
Target 0: (greeting) stopped.
(lldb) next
Process 35933 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000007b4 greeting`main_copy at main.c:67:48
   64  	    greeting_copy(name, GREETING_NAME_SIZE, "Grace");
   65  	    printf("Short name: %s\n", name);
   66  	    greeting_copy(name, GREETING_NAME_SIZE, "Bartholomew Maximilian");
-> 67  	    printf("Long name:  %s (%d kept)\n", name, greeting_length(name));
    	                                               ^
   68  	}
   69  	
   70  	/**
Target 0: (greeting) stopped.
```

The arrow is on line 67. Line 66, the copy of the too-long name, has run.

**41. Read the buffer.**

> **Stop and predict:** `Bartholomew Maximilian` has 22 characters. The buffer has 16 boxes. What is in box 14? What is in box 15?

```
(lldb) memory read --size 1 --format c --count 16 &name
0x16fdfe5c8: Bartholomew Max\0
(lldb) p name[14]
(char) 'x'
(lldb) p name[15]
(char) '\0'
(lldb) p greeting_length(name)
(int) 15
```

Fifteen characters, `Bartholomew Max`, in boxes 0 to 14. Box 15, the last one, holds the zero byte that the second line of `greeting_copy` put there. Not one byte was written outside the buffer.

**42. Stop the program.**

```
(lldb) kill
Process 35933 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 6: building the HUD line

**43. Stop in `main_hud` and build the first line.**

```
(lldb) breakpoint set --file main.c --line 78
Breakpoint 1: where = greeting`main_hud + 56 at main.c:78:5, address = 0x000000010000083c
(lldb) run
== A string is bytes ==
Text: Ada
  [0] 'A' = 65
  [1] 'd' = 100
  [2] 'a' = 97
  [3] '\0' = 0
Length by hand: 3
Length by strlen: 3
== Two kinds of string ==
Pointer to a literal: C From Zero
Array you may change: Ada
== Comparing ==
open and open the same? 1
open and Open the same? 0
strcmp of apple and banana: -1
== Copying safely ==
Short name: Grace
Long name:  Bartholomew Max (15 kept)
== Building text from numbers ==
Process 35984 launched: '.../greeting' (arm64)
Process 35984 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x000000010000083c greeting`main_hud at main.c:78:5
   75  	{
   76  	    char line[GREETING_LINE_SIZE];
   77  	    printf("== Building text from numbers ==\n");
-> 78  	    greeting_hud(line, GREETING_LINE_SIZE, 0, 3, 8);
    	    ^
   79  	    printf("%s\n", line);
   80  	    greeting_hud(line, GREETING_LINE_SIZE, 2, 3, 5);
   81  	    printf("%s\n", line);
Target 0: (greeting) stopped.
(lldb) next
Process 35984 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000854 greeting`main_hud at main.c:79:5
   76  	    char line[GREETING_LINE_SIZE];
   77  	    printf("== Building text from numbers ==\n");
   78  	    greeting_hud(line, GREETING_LINE_SIZE, 0, 3, 8);
-> 79  	    printf("%s\n", line);
    	    ^
   80  	    greeting_hud(line, GREETING_LINE_SIZE, 2, 3, 5);
   81  	    printf("%s\n", line);
   82  	}
Target 0: (greeting) stopped.
```

**44. Look at the buffer.**

```
(lldb) p line
(char[48]) "Pieces: 0 / 3   Drones: 8\0\xdfo\U00000001\0\0\0Bartholomew Max"
```

Read this one slowly. It is the best picture of a string in the whole chapter.

LLDB knows `line` is 48 bytes, so it does not stop at the zero byte the way `printf` does. First comes the text that `snprintf` built: `Pieces: 0 / 3   Drones: 8`. Then `\0`, the zero byte that `snprintf` wrote. And after that, **junk**: bytes that were in this memory before, which `snprintf` did not touch.

Look at the end of the junk: `Bartholomew Max`. That is the name from the copy demo, a moment ago. `main_copy` has finished, and its buffer was handed back. `main_hud` was then given the same piece of memory for its own buffer, with the old bytes still in it.

None of that junk matters, and none of it is printed, because the string ends at the first zero byte.

> **Watch out:** memory is not wiped when a function ends. The next function to use that memory finds the old bytes still there. This is why a variable with no starting value holds junk, and it is why the zero byte must **always** be written.

**45. Find a digit and the zero byte.**

```
(lldb) p line[8]
(char) '0'
(lldb) p/d line[8]
(char) 48
(lldb) p line[25]
(char) '\0'
(lldb) p (int)strlen(line)
(int) 25
```

Box 8 holds the first number in the text. It is the **character** `'0'`, stored as 48. `snprintf` turned the `int` value 0 into the character you can read. And box 25 holds the zero byte, because the text is 25 characters long.

**46. Print the line, build the second one, and look again.**

```
(lldb) next
Pieces: 0 / 3   Drones: 8
Process 35984 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000878 greeting`main_hud at main.c:80:5
   77  	    printf("== Building text from numbers ==\n");
   78  	    greeting_hud(line, GREETING_LINE_SIZE, 0, 3, 8);
   79  	    printf("%s\n", line);
-> 80  	    greeting_hud(line, GREETING_LINE_SIZE, 2, 3, 5);
    	    ^
   81  	    printf("%s\n", line);
   82  	}
   83  	
Target 0: (greeting) stopped.
(lldb) next
Process 35984 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x000000010000088c greeting`main_hud at main.c:81:5
   78  	    greeting_hud(line, GREETING_LINE_SIZE, 0, 3, 8);
   79  	    printf("%s\n", line);
   80  	    greeting_hud(line, GREETING_LINE_SIZE, 2, 3, 5);
-> 81  	    printf("%s\n", line);
    	    ^
   82  	}
   83  	
   84  	/**
Target 0: (greeting) stopped.
(lldb) p line
(char[48]) "Pieces: 2 / 3   Drones: 5\0\xdfo\U00000001\0\0\0Bartholomew Max"
```

The second line went right over the first: `Pieces: 2 / 3   Drones: 5`. Same buffer, new numbers. A game does this every frame.

**47. Stop the program.**

```
(lldb) kill
Process 35984 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 7: letters are numbers

**48. Stop in `greeting_upper_char`.**

```
(lldb) breakpoint set --name greeting_upper_char
Breakpoint 1: where = greeting`greeting_upper_char + 8 at greeting.c:48:9, address = 0x0000000100000ac8
(lldb) run
== A string is bytes ==
Text: Ada
  [0] 'A' = 65
  [1] 'd' = 100
  [2] 'a' = 97
  [3] '\0' = 0
Length by hand: 3
Length by strlen: 3
== Two kinds of string ==
Pointer to a literal: C From Zero
Array you may change: Ada
== Comparing ==
open and open the same? 1
open and Open the same? 0
strcmp of apple and banana: -1
== Copying safely ==
Short name: Grace
Long name:  Bartholomew Max (15 kept)
== Building text from numbers ==
Pieces: 0 / 3   Drones: 8
Pieces: 2 / 3   Drones: 5
== Letters are numbers ==
'A' is 65, and 'A' + 1 is 'B'
'a' - 'A' is 32
Process 35993 launched: '.../greeting' (arm64)
Process 35993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000ac8 greeting`greeting_upper_char(c='y') at greeting.c:48:9
   45  	
   46  	char greeting_upper_char(char c)
   47  	{
-> 48  	    if (c >= 'a' && c <= 'z') return c - 'a' + 'A';
    	        ^
   49  	    return c;
   50  	}
   51  	
Target 0: (greeting) stopped.
```

The first character of `you win` has arrived: `c='y'`.

**49. Do the math by hand in LLDB.**

```
(lldb) frame variable
(char) c = 'y'
(lldb) p/d c
(char) 121
(lldb) p c - 'a' + 'A'
(int) 89
(lldb) p (char)(c - 'a' + 'A')
(char) 'Y'
```

`'y'` is 121. The math `c - 'a' + 'A'` gives 89, and LLDB calls it an `int`: when you do math on a `char`, C does the work in `int`. Put `(char)` in front to say "show me this number as a character", and 89 is `'Y'`.

**50. Catch the return value.**

```
(lldb) finish
Process 35993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (char) $0 = 'Y'

       frame #0: 0x0000000100000b50 greeting`greeting_upper(text="you win") at greeting.c:55:9
   52  	void greeting_upper(char *text)
   53  	{
   54  	    for (int i = 0; text[i] != '\0'; i++) {
-> 55  	        text[i] = greeting_upper_char(text[i]);
    	        ^
   56  	    }
   57  	}
   58  	
Target 0: (greeting) stopped.
```

`Return value: (char) $0 = 'Y'`. You are back in `greeting_upper`, on line 55. The capital has come back but has not been stored yet: `frame #0` still shows `text="you win"`.

**51. Store it.**

```
(lldb) next
Process 35993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000b5c greeting`greeting_upper(text="You win") at greeting.c:56:5
   53  	{
   54  	    for (int i = 0; text[i] != '\0'; i++) {
   55  	        text[i] = greeting_upper_char(text[i]);
-> 56  	    }
    	    ^
   57  	}
   58  	
   59  	void greeting_bytes(const char *text)
Target 0: (greeting) stopped.
(lldb) frame variable
(char *) text = 0x000000016fdfe5b0 "You win"
(int) i = 0
```

`"You win"`. One byte changed, in place. `i` is still 0.

**52. Do the next letter.**

```
(lldb) continue
Process 35993 resuming
Process 35993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000ac8 greeting`greeting_upper_char(c='o') at greeting.c:48:9
   45  	
   46  	char greeting_upper_char(char c)
   47  	{
-> 48  	    if (c >= 'a' && c <= 'z') return c - 'a' + 'A';
    	        ^
   49  	    return c;
   50  	}
   51  	
Target 0: (greeting) stopped.
(lldb) finish
Process 35993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
Return value: (char) $1 = 'O'

       frame #0: 0x0000000100000b50 greeting`greeting_upper(text="You win") at greeting.c:55:9
   52  	void greeting_upper(char *text)
   53  	{
   54  	    for (int i = 0; text[i] != '\0'; i++) {
-> 55  	        text[i] = greeting_upper_char(text[i]);
    	        ^
   56  	    }
   57  	}
   58  	
Target 0: (greeting) stopped.
(lldb) next
Process 35993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000b5c greeting`greeting_upper(text="YOu win") at greeting.c:56:5
   53  	{
   54  	    for (int i = 0; text[i] != '\0'; i++) {
   55  	        text[i] = greeting_upper_char(text[i]);
-> 56  	    }
    	    ^
   57  	}
   58  	
   59  	void greeting_bytes(const char *text)
Target 0: (greeting) stopped.
(lldb) p text
(char *) 0x000000016fdfe5b0 "YOu win"
```

`continue` ran to the breakpoint again, now with `c='o'`. `finish` caught `'O'`, and `next` stored it: `"YOu win"`. The string is being changed one box at a time.

**53. Jump to the end.** Delete the breakpoint, set one on the line after the call, and continue.

```
(lldb) breakpoint delete 1
1 breakpoints deleted; 0 breakpoint locations disabled.
(lldb) breakpoint set --file main.c --line 95
Breakpoint 2: where = greeting`main_letters + 132 at main.c:95:5, address = 0x0000000100000948
(lldb) continue
Process 35993 resuming
Process 35993 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100000948 greeting`main_letters at main.c:95:5
   92  	    printf("'A' is %d, and 'A' + 1 is '%c'\n", 'A', 'A' + 1);
   93  	    printf("'a' - 'A' is %d\n", 'a' - 'A');
   94  	    greeting_upper(shout);
-> 95  	    printf("Shouted: %s\n", shout);
    	    ^
   96  	}
   97  	
   98  	/**
Target 0: (greeting) stopped.
(lldb) p shout
(char[16]) "YOU WIN"
```

`"YOU WIN"`. The space in the middle is still a space.

**54. Test the function on anything you like.**

```
(lldb) p greeting_upper_char('q')
(char) 'Q'
(lldb) p greeting_upper_char('!')
(char) '!'
```

A small `q` becomes `Q`. A `!` is not a small letter, so the `if` is false and it comes back unchanged.

> **Try it:** type `p greeting_upper_char(' ')` and then `p/d greeting_upper_char(' ')`. A space is 32. Does it stay 32?

**55. Stop the program.**

```
(lldb) kill
Process 35993 exited with status = 9 (0x00000009) killed
```

---

## Every step, part 8: the line you typed

The last demo reads the keyboard. To record this part, the name was put in a file first, and the program was told to read its input from that file. In Terminal, before starting LLDB:

```
echo Kevin > in.txt
```

That makes a file called `in.txt` that holds the text `Kevin` and a new line, exactly what you send when you type `Kevin` and press Return. In LLDB, `process launch --stdin in.txt` starts the program with that file as its standard input.

You can do the same, or you can type `run` instead and then type `Kevin` yourself when the program waits for you. Delete `in.txt` when you are done.

**56. Set a breakpoint just after `fgets`, and launch.**

```
(lldb) breakpoint set --file greeting.c --line 77
Breakpoint 1: where = greeting`greeting_ask + 76 at greeting.c:77:19, address = 0x0000000100000cf8
(lldb) process launch --stdin in.txt
== A string is bytes ==
Text: Ada
  [0] 'A' = 65
  [1] 'd' = 100
  [2] 'a' = 97
  [3] '\0' = 0
Length by hand: 3
Length by strlen: 3
== Two kinds of string ==
Pointer to a literal: C From Zero
Array you may change: Ada
== Comparing ==
open and open the same? 1
open and Open the same? 0
strcmp of apple and banana: -1
== Copying safely ==
Short name: Grace
Long name:  Bartholomew Max (15 kept)
== Building text from numbers ==
Pieces: 0 / 3   Drones: 8
Pieces: 2 / 3   Drones: 5
== Letters are numbers ==
'A' is 65, and 'A' + 1 is 'B'
'a' - 'A' is 32
Shouted: YOU WIN
== Reading a line ==
Process 36004 launched: '.../greeting' (arm64)
Process 36004 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000cf8 greeting`greeting_ask(name="Kevin\n", size=16) at greeting.c:77:19
   74  	{
   75  	    printf("What is your name? ");
   76  	    if (fgets(name, size, stdin) == NULL) name[0] = '\0';
-> 77  	    greeting_trim(name);
    	                  ^
   78  	}
   79  	
   80  	void greeting_hello(const char *name)
Target 0: (greeting) stopped.
```

The program is stopped on line 77. `fgets` on line 76 has already run. Look at the `frame #0` line: `name="Kevin\n"`.

**57. Look at what `fgets` stored.**

```
(lldb) frame variable
(char *) name = 0x000000016fdfe5c8 "Kevin\n"
(int) size = 16
(lldb) memory read --size 1 --format c --count 16 name
0x16fdfe5c8: Kevin\n\0\0mew Max\0
```

`Kevin`, then `\n`, then `\0`. The new line is in the buffer, as Part 8 of the main notebook said it would be. After the zero byte comes junk, and you know this junk: `mew Max`, the tail of `Bartholomew Max`. This buffer sits in the same memory the copy demo used.

**58. Look at box 5.**

```
(lldb) p name[5]
(char) '\n'
(lldb) p/d name[5]
(char) 10
```

Box 5 is `'\n'`, and as a number it is 10: the new-line character from the ASCII table.

**59. Step into `greeting_trim`.**

```
(lldb) step
Process 36004 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step in
       frame #0: 0x0000000100000d1c greeting`greeting_trim(text="Kevin\n") at greeting.c:22:34
   19  	 */
   20  	static void greeting_trim(char *text)
   21  	{
-> 22  	    int length = greeting_length(text);
    	                                 ^
   23  	    if (length > 0 && text[length - 1] == '\n') text[length - 1] = '\0';
   24  	}
   25  	
Target 0: (greeting) stopped.
(lldb) next
Process 36004 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000d28 greeting`greeting_trim(text="Kevin\n") at greeting.c:23:9
   20  	static void greeting_trim(char *text)
   21  	{
   22  	    int length = greeting_length(text);
-> 23  	    if (length > 0 && text[length - 1] == '\n') text[length - 1] = '\0';
    	        ^
   24  	}
   25  	
   26  	int greeting_length(const char *text)
Target 0: (greeting) stopped.
(lldb) frame variable
(char *) text = 0x000000016fdfe5c8 "Kevin\n"
(int) length = 6
```

`length` is 6, not 5. The new line is counted, because it is a character like any other. So the last character is in box `length - 1`, which is box 5.

**60. Run the `if` line.**

```
(lldb) next
Process 36004 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000d6c greeting`greeting_trim(text="Kevin") at greeting.c:24:1
   21  	{
   22  	    int length = greeting_length(text);
   23  	    if (length > 0 && text[length - 1] == '\n') text[length - 1] = '\0';
-> 24  	}
    	^
   25  	
   26  	int greeting_length(const char *text)
   27  	{
Target 0: (greeting) stopped.
```

Look at the `frame #0` line. Before, it said `text="Kevin\n"`. Now it says `text="Kevin"`. One zero byte, written over the new line, made the string one character shorter.

**61. Go back and read the buffer.**

```
(lldb) finish
Process 36004 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step out
       frame #0: 0x0000000100000d00 greeting`greeting_ask(name="Kevin", size=16) at greeting.c:78:1
   75  	    printf("What is your name? ");
   76  	    if (fgets(name, size, stdin) == NULL) name[0] = '\0';
   77  	    greeting_trim(name);
-> 78  	}
    	^
   79  	
   80  	void greeting_hello(const char *name)
   81  	{
Target 0: (greeting) stopped.
(lldb) memory read --size 1 --format c --count 16 name
0x16fdfe5c8: Kevin\0\0\0mew Max\0
```

Compare this row with the one in step 57. Exactly one byte is different: box 5 was `\n` and is now `\0`. Nothing was deleted and nothing was moved. The stop sign is one box to the left.

**62. Let the program finish.**

```
(lldb) continue
What is your name? Hello, Kevin! Welcome to C.
Process 36004 resuming
Process 36004 exited with status = 0 (0x00000000)
```

`Hello, Kevin!` on one line, with no stray new line in the middle. And `exited with status = 0` is the `0` from `return 0;` in `main`.

> **Look deeper:** the question `What is your name?` only showed up now, after the answer had been read. `printf` does not send text to the screen one character at a time. It saves it up and sends a whole line when it reaches a `\n`. The question has no `\n`, so it waited, and came out together with the greeting. When the program reads from a real keyboard, the question is sent before the program waits for you. You saw that in the main notebook.

---

## What you saw

| You typed | You saw |
| --------- | ------- |
| `p name[3]` | The zero byte, right after the last letter |
| `p/d name[0]` | A letter as the number it really is |
| `memory read &name` | A string as raw bytes, with an address for every box |
| `expr name[1] = 0` | A zero byte in the middle end the string early |
| `next` in `greeting_length` | A loop walk the string and stop at the zero byte |
| `frame variable` in `greeting_same` | Two strings with the same text at two different addresses |
| `image lookup --address title` | A literal living in the read-only part of the program |
| `memory read` after a copy | A too-long name cut to fit, with the zero byte in the last box |
| `p line` | Built text, its zero byte, and old junk after it that is never printed |
| `finish` in `greeting_upper_char` | A capital letter on its way back |
| `memory read` after `fgets` | The Return key, stored as byte 10, and then removed |

A string holds no secrets now. It is bytes in a row, each one a small number, with a zero at the end. Every word your game will ever draw on the screen is stored exactly like this.

Clean up before you go:

```
rm -rf greeting greeting.dSYM in.txt
```

---

Next: [Week 10](../WEEK010/WEEK010.md).
