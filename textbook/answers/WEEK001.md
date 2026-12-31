## Week 1

### Review answers

1. A **source file** holds source code: plain text in C that a person writes and can read. An **executable** holds the same program as machine code, which the processor can run. The compiler makes the executable from the source files.
2. It reads source code and writes machine code. It is a translator. It also checks the code against the rules of C, and stops with an error if a rule is broken.
3. The **Terminal** is the app, the window you type in. The **shell** is the program running inside that window. It reads each line you type and carries it out. On a Mac the shell is `zsh`.
4. `xcode-select --install` installs the Command Line Tools, which hold all three. Afterwards, type `cc --version`. If the first line of the answer has the word `clang` in it, the compiler is there.
5. `works.h` holds the declaration of `works_hello`: the announcement that the function exists. `works.c` holds the definition of `works_hello`: its body, with the `printf`. `main.c` holds `main`, where the program starts, which calls `works_hello`.
6. It pastes the text of the system header `stdio.h` into the file. That header announces `printf`. `works.c` calls `printf`, and the compiler only allows a call to a function it has been told about.
7. It is the newline: it ends the line, so that whatever is printed next starts at the beginning of a fresh line. The two signs `\` and `n` together stand for that one invisible sign.
8. Every C program starts in `main`. `return 0;` ends `main`, which ends the program, and hands the number zero back to the system. Zero means "all went well."
9. For a plain name such as `works`, the shell looks only in its list of system folders, not in the folder you are in. `./works` says exactly which file you mean: the one called `works` in this folder.
10. `works.c` is the file the problem is in. `16` is the line number in that file. `37` is the column: how many characters along that line the problem is.

### Your Turn: worked solutions

**1. Easy: change the text.** One line of `works.c` changes. With the name Ada it could read:

```c
void works_hello(void)
{
    printf("Ada built this program.\n");
}
```

```
Ada built this program.
```

Only `works.c` had to change. `works.h` and `main.c` were not touched: the function still has the same name, takes nothing and hands back nothing, so its declaration and its call are still right. That is the point of the split. The text lives in exactly one place.

**2. Easy: take away the newline.**

```c
    printf("All your tools work.");
```

The program prints `All your tools work.` and stops without ending the line. What happens next depends on the shell. The Mac's own shell, `zsh`, notices the unfinished line: it puts a highlighted `%` sign right behind the full stop and then starts its prompt on a fresh line. Other shells, such as `bash`, print their prompt on the **same line**, right behind the full stop. Either way the program did not finish its line properly, and the shell had to cope. That is why nearly every `printf` in this book ends its string with `\n`.

**3. Medium: print two lines.**

```c
void works_hello(void)
{
    printf("All your tools work.\n");
    printf("Now the real work starts.\n");
}
```

```
All your tools work.
Now the real work starts.
```

The statements in a body run from top to bottom, so the lines come out in the order they are written. Each string ends with `\n`, so each gets a line of its own.

**4. Medium: call it twice.** `main.c` becomes:

```c
int main(void)
{
    works_hello();
    works_hello();
    return 0;
}
```

```
All your tools work.
All your tools work.
```

The text is written **once** in your source files, in `works.c`. It is printed **twice**, because the function that prints it is called twice. This is the big idea of Week 3 in one small picture: write something once, and use it as often as you like.

**5. Medium: hand back a different number.**

```c
    return 7;
```

```
./works
```

```
All your tools work.
```

```
echo $?
```

```
7
```

The program prints the same line as before. Only the exit status is different: `echo $?` shows `7`, the number from the `return` statement. By custom, a number that is not zero tells the system that something went wrong, so change it back to `0`.

**6. Hard: break it three ways.**

*`print` instead of `printf`:*

```
works.c:16:5: error: call to undeclared function 'print'; ISO C99 and later do not support implicit function declarations [-Wimplicit-function-declaration]
   16 |     print("All your tools work.\n");
      |     ^
works.c:16:5: note: did you mean 'printf'?
```

The first message says that nobody has announced a function called `print`. The line after it starts with `note:` and even guesses the right name: `did you mean 'printf'?` (The compiler prints a few more lines after these, which show where `printf` is announced.)

*No `#include <stdio.h>`:*

```
works.c:15:5: error: call to undeclared library function 'printf' with type 'int (const char *, ...)'; ISO C99 and later do not support implicit function declarations [-Wimplicit-function-declaration]
   15 |     printf("All your tools work.\n");
      |     ^
works.c:15:5: note: include the header <stdio.h> or explicitly provide a declaration for 'printf'
1 error generated.
```

Without the header, `printf` has not been announced either. Again the `note:` line gives the fix: `include the header <stdio.h>`. Notice the line number: `15`, not `16`. You deleted a line above the `printf`, so everything below it moved up by one.

*No `#include "works.h"` in `main.c`:*

```
main.c:17:5: error: call to undeclared function 'works_hello'; ISO C99 and later do not support implicit function declarations [-Wimplicit-function-declaration]
   17 |     works_hello();
      |     ^
1 error generated.
```

This time the error is in `main.c`. Without the header, `main.c` has never been told that `works_hello` exists, so it is not allowed to call it.

All three are the same kind of error: **a call to a function that has not been announced.** The fix is always the same: check the spelling of the name, and include the header that announces the function.

**7. Game: the game's first words.**

```c
void works_hello(void)
{
    printf("Pieces: 0 / 3   Drones: 8\n");
    printf("Mouse aim, WASD move, click to shoot, E for doors/exit\n");
}
```

```
Pieces: 0 / 3   Drones: 8
Mouse aim, WASD move, click to shoot, E for doors/exit
```

Compare these two lines with the top left corner of Figure 1. The words are the same. In the game they are drawn on the screen over the room, and the numbers change as you play. Here they are fixed text in a terminal. To make the numbers change, you need variables, and that is Week 2.
