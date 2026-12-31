# Week 3: Your Own Functions: Define Once, Call Many Times

***

**LEGAL DISCLAIMER:**
The information, tools, and code provided in this repository and course are strictly for educational, research, and defensive purposes only.

You are explicitly prohibited from using any materials contained herein to access, test, modify, or exploit any device, network, or system that you do not own 100% or for which you do not have explicit, documented, and legally binding authorization to interact with.

By using this repository and course, you acknowledge and agree that:

1. Any illegal, unauthorized, or malicious use of this information is solely your responsibility.
2. The author(s) and contributor(s) of this repository and course shall not be held liable for any damages, legal repercussions, criminal charges, or unauthorized actions resulting from the use, misuse, or abuse of the contents herein.
3. You will comply with all applicable local, state, national, and international laws regarding cybersecurity and computer fraud.

**IF YOU DO NOT AGREE WITH THESE TERMS, DO NOT USE THIS REPOSITORY AND COURSE.**

***

## What You'll Learn This Week

By the end of this tutorial, you will be able to:

- Write your own **function** and name its four parts: return type, name, parameters and body
- **Call** a function as many times as you like, with different values each time
- Write a function that hands a value back with `return`, and use that value in the caller
- Write a function that calls another function, and follow the chain of calls
- Tell a **declaration** from a **definition**, and say why the header file exists
- Explain what an **include guard** is and why every header has one
- Explain how `make` turns three files into one program
- Say why functions make a program easy to change

This week belongs to **Chapter 3: Your own functions** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 2

Last week you made **variables**. A variable is a named box in memory that holds one value. Every variable has a **type** that says what kind of value fits in the box.

| Type | Holds | Example |
| ---- | ----- | ------- |
| `int` | A whole number | `int health = 100;` |
| `float` | A number with a fraction | `float speed = 4.5f;` |
| `double` | A number with a fraction, with more digits | `double pi_big = 3.141592653589793;` |
| `char` | One letter or sign | `char grade = 'A';` |

You also printed values with `printf`. Each `%d`, `%.2f` or `%c` in the text is a **placeholder**: a gap that `printf` fills with the next value you give it.

```c
printf("Health: %d\n", health);
```

Look at that line again. `printf` is a **function**. Someone else wrote it. You gave it some values, it did a job, and your program went on. You have been calling functions since Week 1. This week you write your own.

---

## Part 1: What a Function Is

### What is a function?

A **function** is a piece of code with a name. You write it once. After that, you can run it from anywhere by writing its name. Running a function is called **calling** it.

Think of a vending machine.

```
              coins and a button press go IN
                         |
                         v
             +-----------------------+
             |    VENDING MACHINE    |
             |                       |
             |  (you do not have to  |
             |   know how it works   |
             |   inside to use it)   |
             +-----------------------+
                         |
                         v
                 a drink comes OUT
```

You put something in. The machine does its job. Something comes out. You can use the machine a hundred times, and you never have to rebuild it. A function is the same:

| Vending machine | Function |
| --------------- | -------- |
| The label on the front | The **name** of the function |
| What you put in | The **parameters** |
| The machinery inside | The **body** |
| What comes out | The **return value** |

### Why not just write everything in `main`?

You could. Your Week 2 program did. But a game is thousands of lines. One giant `main` would be impossible to read, impossible to fix, and full of copies of the same code.

Functions solve three problems at once:

| Problem | How a function solves it |
| ------- | ------------------------ |
| The same code is needed in many places | Write it once, call it many times |
| A long program is hard to read | Each function has a name that says what it does |
| A change must be made in many copies | Change the one function, and every call gets the change |

> **Look deeper:** the finished game in this book has about a hundred functions, and not one of them is longer than eight lines. That is a rule of this book: **no function body is longer than eight lines.** If a job is bigger than that, split it into smaller jobs, each with its own name.

### The four parts of a function

Here is a small function from this week's program:

```c
int greet_bonus(int coins)
{
    return coins * GREET_COIN_POINTS;
}
```

It has four parts.

```
   return type      name         parameters
       |             |               |
       v             v               v
      int       greet_bonus     (int coins)
      {                                        <-- the body starts
          return coins * GREET_COIN_POINTS;    <-- the body
      }                                        <-- the body ends
```

| Part | In the example | What it is |
| ---- | -------------- | ---------- |
| **Return type** | `int` | The type of the value the function hands back |
| **Name** | `greet_bonus` | What you write to call it |
| **Parameters** | `(int coins)` | The values it takes in, each with a type and a name |
| **Body** | `{ ... }` | The code that runs each time the function is called |

The first line, with the return type, the name and the parameters, is called the function's **signature**. The signature tells you everything you need to *use* the function. The body tells you how it *works*.

### What is a parameter?

A **parameter** is a variable that belongs to a function and gets its first value from whoever calls the function. In `greet_bonus`, the parameter is `coins`. It is an `int`. Inside the body you use it like any other variable.

A function can have:

| How many | How you write it | Example |
| -------- | ---------------- | ------- |
| No parameters | `(void)` | `void greet_line(void)` |
| One parameter | `(type name)` | `int greet_bonus(int coins)` |
| Several parameters | Split them with commas | `int greet_total(int points, int coins)` |

> **Watch out:** when a function takes nothing, write `(void)`, not `()`. In C, empty brackets in a declaration mean "I am not saying what this takes", which turns off the compiler's checking. `(void)` means "this takes nothing", and the compiler will hold you to it.

### What does `void` mean?

**`void`** means "nothing". You will see it in two places:

- As a return type, it means the function hands nothing back. It just does a job, such as printing.
- In the parameter list, it means the function takes nothing in.

```c
void greet_line(void)
{
    printf("------------------------------\n");
}
```

This function takes nothing and hands back nothing. It prints a line of dashes. That is its whole job.

### How this book names functions

Every function name in this book has two halves: `module_action`.

| Name | Module | Action |
| ---- | ------ | ------ |
| `greet_line` | `greet` | print a line |
| `greet_bonus` | `greet` | work out a bonus |
| `player_walk` | `player` | walk the player |
| `sfx_load` | `sfx` | load the sounds |

A **module** is one pair of files that belong together, such as `greet.h` and `greet.c`. The first half of the name tells you which file to open to find the function. The names use small letters with `_` between the words. That style is called **snake_case**.

---

## Part 2: Calling a Function

### What is a call?

To **call** a function, write its name and then round brackets with the values to pass in:

```c
greet_hello("Ada");
```

When the computer reaches a call, it does three things:

```
   main                                   greet_hello
   ----                                   -----------
   greet_hello("Ada");  ---- 1. jump --->  name = "Ada"
                                           printf("Hello, %s! ...", name);
   (next line)  <------- 3. come back ---  }     2. run the body to the end
```

1. It **jumps** to the function, carrying the values with it.
2. It **runs the body** from the top to the closing brace.
3. It **comes back** to the line right after the call and carries on.

The function that makes the call is the **caller**. Here `main` is the caller.

### What is an argument?

The value you pass in a call is an **argument**. The variable that receives it is the parameter. People mix these two words up all the time. Here is the difference:

| Word | Where it is | Example |
| ---- | ----------- | ------- |
| **Parameter** | In the function's signature | `const char *name` |
| **Argument** | In the call | `"Ada"` |

At the moment of the call, each argument is **copied** into its parameter. First argument to first parameter, second to second, and so on. The order is what matters, not the names.

```
   the call:        greet_player( "Ada" ,   120  ,    3   );
                                    |        |        |
                                    v        v        v
   the function:    greet_player(  name ,  points ,  coins )
```

> **Watch out:** swap two arguments and the compiler may not notice. `greet_total(3, 120)` is a legal call, because both arguments are `int`. But it means "3 points and 120 coins", which is a very different score. Always check the order against the signature.

### What is `const char *`?

In Week 2 you met `char`, which holds one letter. A name such as `"Ada"` is many letters in a row. A run of letters in double quotes is called a **string**.

The type you use for a parameter that receives a string is `const char *`. You will learn exactly what the `*` means in the chapter on pointers. For now, read it like this:

| Piece | Read it as |
| ----- | ---------- |
| `const` | "I promise not to change it" |
| `char *` | "a piece of text" |
| `const char *name` | "a piece of text called `name` that this function will only read" |

To print a string, use the placeholder `%s`:

```c
printf("Hello, %s! Welcome to C.\n", name);
```

### What happens if you pass the wrong number of arguments?

The compiler stops you. `greet_player` takes three arguments. Here is what the compiler says when a call gives it only two:

```
main.c:18:28: error: too few arguments to function call, expected 3, have 2
   18 |     greet_player("Ada", 120);
      |     ~~~~~~~~~~~~           ^
./greet.h:59:6: note: 'greet_player' declared here
   59 | void greet_player(const char *name, int points, int coins);
      |      ^            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
1 error generated.
```

Read it slowly. It names the file and line (`main.c:18`), says what is wrong (`expected 3, have 2`), and even shows you where the function was declared. Compiler errors are not insults. They are directions.

### One function, many calls

Once a function exists, calling it again costs you one line:

```c
greet_hello("Ada");
greet_hello("Linus");
greet_hello("Grace");
```

The body was written once. It runs three times, each time with a different value in `name`. That is the title of this week: **define once, call many times**.

---

## Part 3: Functions That Hand Back a Value

### What is a return value?

Some functions do a job you can see, such as printing. Others work something out and hand the answer back. The value a function hands back is its **return value**.

The **`return`** statement does two things at once: it ends the function, and it sends a value back to the caller.

```c
int greet_bonus(int coins)
{
    return coins * GREET_COIN_POINTS;
}
```

The return type in the signature (`int`) is a promise: "this function hands back an `int`." The `return` line keeps the promise.

### Where does the returned value go?

It goes right where the call was written. Picture the call being **replaced by its answer**:

```
   int bonus = greet_bonus(3);

                    |  the function runs: 3 * 10
                    v

   int bonus =      30      ;
```

So a call to a function that returns an `int` can be used anywhere an `int` can be used:

| Use | Example |
| --- | ------- |
| Store it in a variable | `int bonus = greet_bonus(3);` |
| Use it in math | `int total = 120 + greet_bonus(3);` |
| Pass it straight to another function | `greet_score("Ada", greet_total(120, 3));` |
| Print it | `printf("%d\n", greet_bonus(3));` |

### `void` functions and `int` functions side by side

| | `void greet_line(void)` | `int greet_bonus(int coins)` |
| --- | --- | --- |
| Takes in | Nothing | One `int` |
| Hands back | Nothing | One `int` |
| You call it like | `greet_line();` | `int bonus = greet_bonus(3);` |
| Its job | Do something you can see | Work out an answer |

A good habit: a function either **does** something (prints, draws, plays a sound) or **answers** something (works out a number). Try not to mix the two. A function that only answers is easy to test, because you can check the number it gives back.

### What if you forget the `return`?

The compiler warns you. Here is the real warning when the word `return` is deleted from `greet_bonus`:

```
greet.c:26:11: warning: expression result unused [-Wunused-value]
   26 |     coins * GREET_COIN_POINTS;
      |     ~~~~~ ^ ~~~~~~~~~~~~~~~~~
greet.c:27:1: warning: non-void function does not return a value [-Wreturn-type]
   27 | }
      | ^
2 warnings generated.
```

Two warnings. The first says "you did some math and threw the answer away." The second says "you promised an `int` and never handed one back." The program still builds, but the caller would get a junk number.

> **Watch out:** a warning is the compiler telling you about a bug before it bites. In this book the rule is **zero warnings**. That is why the Makefile uses `-Wall -Wextra`: those flags turn the warnings on.

### Variables inside a function are private

A variable made inside a function is a **local variable**. It exists only while that function is running, and only that function can see it. The part of the program where a name can be seen is called its **scope**.

```c
int greet_total(int points, int coins)
{
    int bonus = greet_bonus(coins);
    return points + bonus;
}
```

`bonus` is local to `greet_total`. No other function can read it or change it. Parameters are local too: `points` and `coins` belong to `greet_total`.

This is a good thing. Two functions can each have a variable called `coins` or `total`, and they never get mixed up, because each one lives in its own function.

```
+----------------------------+      +----------------------------+
|  greet_total               |      |  greet_bonus               |
|                            |      |                            |
|  points = 120              |      |  coins = 3                 |
|  coins  = 3    ------------+-copy-+->                          |
|  bonus  = ?                |      |                            |
+----------------------------+      +----------------------------+
   its own boxes                       its own boxes
```

The `coins` in `greet_total` and the `coins` in `greet_bonus` are two different boxes. The call copies the value from one into the other.

---

## Part 4: Functions That Call Functions

### A function can call another function

`main` calls your functions. Your functions can call other functions too. This is how big jobs get built out of small ones.

```c
void greet_player(const char *name, int points, int coins)
{
    int total = greet_total(points, coins);
    greet_line();
    greet_hello(name);
    greet_score(name, total);
}
```

`greet_player` does almost no work itself. It asks four other functions to do their small jobs, in order. Read the body out loud: "work out the total, print a line, say hello, print the score." It reads like a to-do list. That is what good code looks like.

### The call chain

When `main` calls `greet_player`, and `greet_player` calls `greet_total`, and `greet_total` calls `greet_bonus`, you get a chain:

```
   main
     |
     +--> greet_player("Ada", 120, 3)
              |
              +--> greet_total(120, 3)
              |        |
              |        +--> greet_bonus(3)      returns 30
              |        |
              |        returns 120 + 30 = 150
              |
              +--> greet_line()                 prints the dashes
              +--> greet_hello("Ada")           prints the greeting
              +--> greet_score("Ada", 150)      prints the score
```

Each function waits while the function it called does its work. When that one finishes, the waiting function carries on from where it stopped.

### What is the call stack?

The computer keeps track of who is waiting for whom with a pile called the **call stack**. Each call puts a new sheet on top of the pile. Each `return` takes the top sheet off.

At the moment `greet_bonus` is running, the pile looks like this:

```
   +------------------------------+
   |  greet_bonus    coins = 3    |   <-- running now (top of the pile)
   +------------------------------+
   |  greet_total    waiting      |
   +------------------------------+
   |  greet_player   waiting      |
   +------------------------------+
   |  main           waiting      |   <-- started first (bottom of the pile)
   +------------------------------+
```

In Week 3a you will see this exact pile on your screen in LLDB, with the command `bt`.

### Small functions in the real game

Here is the `main` function of the finished game, from `engine/main.c`:

```c
int main(void)
{
    Game game;
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

There are pieces here you have not met yet (`Game` and `&`). Ignore them for now. Look at the shape: **start the game, run the game, stop the game.** A whole first-person game, and its `main` is five lines, because every job is a function with a clear name. Your `main` this week has the same shape.

---

## Part 5: Declaration, Definition and the Header File

### The compiler reads from top to bottom

The compiler reads a `.c` file once, from the first line to the last. When it reaches a call such as `greet_player("Ada", 120, 3)`, it must **already know** three things:

- That a function called `greet_player` exists
- What types of arguments it takes
- What type it returns

If it does not know, it stops with an error.

### Declaration versus definition

There are two ways to tell the compiler about a function.

A **definition** is the whole function: signature and body.

```c
int greet_bonus(int coins)
{
    return coins * GREET_COIN_POINTS;
}
```

A **declaration** is the signature alone, ending in a semicolon. It has no body.

```c
int greet_bonus(int coins);
```

| | Declaration | Definition |
| --- | --- | --- |
| Has a signature | Yes | Yes |
| Has a body | No, it ends with `;` | Yes, in `{ }` |
| Says | "This function exists, and this is how you call it" | "This is what the function does" |
| How many are allowed | As many as you like | Exactly **one** in the whole program |
| Lives in | The `.h` file | The `.c` file |

Think of a restaurant. The **menu** lists each dish: its name and what is in it. The **kitchen** is where the dish is actually made. A customer only needs the menu. A declaration is a line on the menu. A definition is the kitchen.

### What is a header file?

A **header file** is a file ending in `.h` that holds the declarations for one module. It is the menu.

```
+---------------------------+        +---------------------------+
|  greet.h   (the menu)     |        |  greet.c   (the kitchen)  |
|                           |        |                           |
|  int greet_bonus(         |        |  int greet_bonus(         |
|      int coins);          |        |      int coins)           |
|                           |        |  {                        |
|  declarations only        |        |      return coins * ...;  |
|  no bodies                |        |  }                        |
+---------------------------+        +---------------------------+
```

Any file that wants to call the `greet` functions puts one line at its top:

```c
#include "greet.h"
```

`#include` means "paste the whole text of that file right here." So after that line, the compiler has read every declaration in `greet.h`, and it knows how every `greet` function must be called.

You have used this since Week 1. `#include <stdio.h>` pastes in the declaration of `printf`. That is how the compiler knew `printf` existed.

| Form | Where the compiler looks | Use it for |
| ---- | ------------------------ | ---------- |
| `#include <stdio.h>` | The system's folders | Headers that came with your tools |
| `#include "greet.h"` | The folder of your own file first | Headers you wrote |

### What happens without the header?

Here is the real error when the line `#include "greet.h"` is deleted from `main.c`:

```
main.c:17:5: error: call to undeclared function 'greet_player'; ISO C99 and later do not support implicit function declarations [-Wimplicit-function-declaration]
   17 |     greet_player("Ada", 120, 3);
      |     ^
main.c:20:5: error: call to undeclared function 'greet_line'; ISO C99 and later do not support implicit function declarations [-Wimplicit-function-declaration]
   20 |     greet_line();
      |     ^
2 errors generated.
```

"Call to undeclared function." The compiler reached the call and had never heard of `greet_player`. The fix is always the same: include the header that declares it.

### Why split a program into a `.h` and a `.c`?

| Reason | What it means for you |
| ------ | --------------------- |
| One place to look | To learn what a module can do, read its short `.h`. You do not have to read the bodies. |
| Any file can use it | Ten `.c` files can include the same header and call the same functions. |
| The order stops mattering | With every declaration at the top, functions in the `.c` can be written in any order. |
| The compiler checks you | Every call is checked against the declaration: the number of arguments and their types. |

The game at the end of this book has ten modules: `player`, `door`, `drone`, `weapon` and more. Each one is a `.h` and a `.c`. This week you build your first.

### What is an include guard?

Every header in this book starts and ends like this:

```c
#ifndef GREET_H
#define GREET_H

/* ... everything in the header ... */

#endif /* GREET_H */
```

These three lines are an **include guard**. They make sure the header's text is pasted only **once** into any `.c` file, even if it is included twice.

How can a header get included twice? Easily. Headers can include other headers. In the finished game, `game.h` includes `door.h`, and it also includes `drone.h`, which includes `door.h` itself. So any file that includes `game.h` gets `door.h` pasted in two times.

The guard works like a stamp on your hand at a fair:

```
   First time the header is included         Second time it is included
   ---------------------------------         --------------------------
   #ifndef GREET_H                           #ifndef GREET_H
     "Is GREET_H not defined yet?"             "Is GREET_H not defined yet?"
     Yes, not yet.  --> go in                  No, it IS defined.  --> skip
   #define GREET_H                             everything down to #endif
     "Now it is defined." (the stamp)
   ... the declarations ...
   #endif                                    #endif
```

| Line | Read it as |
| ---- | ---------- |
| `#ifndef GREET_H` | "**If** the name `GREET_H` is **n**ot **def**ined, keep going. Otherwise skip to `#endif`." |
| `#define GREET_H` | "Define the name `GREET_H`." This is the stamp. |
| `#endif` | "The skipped part ends here." |

> **Look deeper:** with only function declarations in it, this week's header would do no harm if it were pasted twice, because C lets you declare a function as often as you like. But soon your headers will hold a `struct`, and a `struct` may be written only once. Without a guard, that header would break the build. So the rule is simple: **every header gets a guard, always.** The guard's name is the file name in capital letters with `_H` on the end.

Lines that start with `#` are not really C. They are orders for the **preprocessor**, a step that edits the text of your file before the compiler reads it. `#include` pastes a file in. `#ifndef` and `#endif` cut text out. `#define` swaps one piece of text for another.

### What is `#define`?

```c
#define GREET_COIN_POINTS 10
```

This tells the preprocessor: "wherever you see `GREET_COIN_POINTS`, put `10` there." It gives a number a name. A named number that never changes while the program runs is a **constant**.

Why not just write `10`? Because `10` tells a reader nothing. `GREET_COIN_POINTS` tells them exactly what the number is for. And when you decide a coin should be worth 25, you change one line. You will do that in Part 9.

Constants made with `#define` are written in CAPITALS so that you can spot them at once.

### What are those `/** ... */` comments?

In the header, every function has a comment above it:

```c
/**
 * @brief Work out the bonus points that a number of coins is worth.
 * @param coins How many coins the player picked up.
 * @return The bonus points for those coins.
 */
int greet_bonus(int coins);
```

This is a **Doxygen comment**. Doxygen is a tool that reads these comments and builds a manual from them. Even without the tool, the comment is the instruction sheet for the function.

| Tag | What you write after it |
| --- | ----------------------- |
| `@brief` | One sentence saying what the function does |
| `@param` | One line for each parameter: its name, then what it means |
| `@return` | What the function hands back. For `void`, write `Nothing.` |

The compiler ignores comments completely. They are for people. In this book, **every function gets one**, and it goes in the header, next to the declaration, because the header is what a reader opens first.

---

## Part 6: Many Files, One Program

### Compile, then link

You now have three files: `main.c`, `greet.c` and `greet.h`. How do they become one program you can run? In two steps.

```
   main.c ---+                           +-----------+
             +--(includes greet.h)-----> | compiler  | ---> main.o ---+
   greet.h --+                           +-----------+                |
             |                                                        v
             |                           +-----------+           +--------+
             +--(includes greet.h)-----> | compiler  | --> greet.o --> | linker | ---> greet
   greet.c ---                           +-----------+           +--------+
                                                                (the program)
```

**Step 1: compile.** To **compile** is to turn a `.c` file into machine code. The compiler handles each `.c` file on its own. The result is an **object file**, ending in `.o`. An object file is machine code with gaps in it. `main.o` holds the code for `main`, with a note that says "call `greet_player` here, wherever it turns out to be."

**Step 2: link.** To **link** is to join the object files into one program. The tool that does it is the **linker**. It fills in every gap: it finds `greet_player` inside `greet.o` and wires the call to it.

| Step | Tool | Needs | Checks |
| ---- | ---- | ----- | ------ |
| Compile | Compiler | Declarations (from the header) | Is each call written correctly? |
| Link | Linker | Definitions (from the `.c` files) | Does each called function really exist? |

Notice that the header itself is never compiled on its own. It is only ever pasted into `.c` files.

### One command does both

You do not have to run the two steps by hand. Give the compiler every `.c` file at once, and it compiles each one and then links them:

```
cc -std=c17 -Wall -Wextra main.c greet.c -o greet
```

| Piece | Meaning |
| ----- | ------- |
| `cc` | The C compiler (on a Mac, this is Clang) |
| `-std=c17` | Use the 2017 version of the C rules |
| `-Wall -Wextra` | Turn on the warnings |
| `main.c greet.c` | Every `.c` file of the program |
| `-o greet` | Name the finished program `greet` |

> **Watch out:** the header is **not** on that line. You never give a `.h` file to the compiler directly. It arrives by `#include`.

### What happens if you forget a `.c` file?

Here is the real result of building with `main.c` alone:

```
cc -std=c17 -Wall -Wextra main.c -o greet
```

```
Undefined symbols for architecture arm64:
  "_greet_line", referenced from:
      _main in main-7f1a84.o
  "_greet_player", referenced from:
      _main in main-7f1a84.o
      _main in main-7f1a84.o
      _main in main-7f1a84.o
ld: symbol(s) not found for architecture arm64
clang: error: linker command failed with exit code 1 (use -v to see invocation)
```

This error looks different from the last one, because it comes from a different tool. The compiler was happy: `main.c` included the header, so every call was written correctly. But the **linker** (`ld`) went looking for the bodies of `greet_line` and `greet_player` and could not find them, because `greet.c` was never compiled.

A **symbol** is the linker's word for a name, such as a function's name. "Undefined symbols" means "declared, called, but never defined." (The odd name `main-7f1a84.o` is a temporary object file. The letters and digits will be different on your Mac.)

| Error says | Comes from | It means | The fix |
| ---------- | ---------- | -------- | ------- |
| `call to undeclared function` | Compiler | No **declaration** was seen | Include the header |
| `Undefined symbols` | Linker | No **definition** was found | Add the `.c` file to the build |

> **Try it:** you can run the two steps by hand to see the object files. In the `WEEK003` folder, type `cc -c main.c` and then `cc -c greet.c`. Type `ls` and you will see `main.o` and `greet.o`. Now link them with `cc main.o greet.o -o greet`. When you are done, delete them with `rm main.o greet.o greet`.

---

## Part 7: The Code of This Week

This week's program is called `greet`. It greets three players and prints a score for each one. It is made of three C files and two build files.

| File | What is in it |
| ---- | ------------- |
| `greet.h` | The declarations: the list of what the `greet` module can do |
| `greet.c` | The definitions: the bodies of those functions |
| `main.c` | The start of the program, which calls the `greet` functions |
| `Makefile` | The recipe that `make` follows to build the program |
| `build.sh` | A script that builds the same program without `make` |

Type each file into the `WEEK003` folder. Typing it yourself, instead of copying it, is how it sticks.

### `greet.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: greet.h
 * Desc: The list of greeting and score functions that other files may call.
 * Created: 2026-12-30
 */

#ifndef GREET_H
#define GREET_H

/** How many points one coin is worth. */
#define GREET_COIN_POINTS 10

/**
 * @brief Print a line of dashes to split the output into parts.
 * @return Nothing.
 */
void greet_line(void);

/**
 * @brief Print a greeting for one name.
 * @param name The name to greet.
 * @return Nothing.
 */
void greet_hello(const char *name);

/**
 * @brief Work out the bonus points that a number of coins is worth.
 * @param coins How many coins the player picked up.
 * @return The bonus points for those coins.
 */
int greet_bonus(int coins);

/**
 * @brief Work out a final score from points and coins.
 * @param points The points the player earned.
 * @param coins How many coins the player picked up.
 * @return The points plus the bonus for the coins.
 */
int greet_total(int points, int coins);

/**
 * @brief Print the score line for one player.
 * @param name The name of the player.
 * @param total The final score to show.
 * @return Nothing.
 */
void greet_score(const char *name, int total);

/**
 * @brief Greet one player and print their final score.
 * @param name The name of the player.
 * @param points The points the player earned.
 * @param coins How many coins the player picked up.
 * @return Nothing.
 */
void greet_player(const char *name, int points, int coins);

#endif /* GREET_H */
```

### Breaking Down the Code: `greet.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: greet.h
 * Desc: The list of greeting and score functions that other files may call.
 * Created: 2026-12-30
 */

```

The file header. Everything between `/*` and `*/` is a comment, so the compiler skips it. It says who wrote the file, what the file is called, and what it is for. Every `.c` and `.h` file in this book starts with this block. Without it the program would still build, but a reader who opened the file would have to guess its purpose.

```c
#ifndef GREET_H
#define GREET_H
```

The top two lines of the include guard. The first asks, "is the name `GREET_H` not defined yet?" The first time the header is read, the answer is yes, so the preprocessor keeps going. The second line then defines `GREET_H`. If this header is ever pasted into the same file a second time, the first line's answer is no, and everything down to `#endif` is skipped.

```c
/** How many points one coin is worth. */
#define GREET_COIN_POINTS 10
```

A comment, then a constant. From here on, the preprocessor swaps every `GREET_COIN_POINTS` for `10`. It lives in the header so that any file that includes `greet.h` can use it. Without this line, the name `GREET_COIN_POINTS` in `greet.c` would mean nothing, and the compiler would stop with an error.

```c
/**
 * @brief Print a line of dashes to split the output into parts.
 * @return Nothing.
 */
void greet_line(void);
```

The Doxygen comment and the declaration of `greet_line`. `void` at the front: it hands nothing back. `(void)` in the brackets: it takes nothing in. The semicolon at the end is what makes this a declaration and not a definition: there is no body here. There is no `@param` line, because there are no parameters.

```c
/**
 * @brief Print a greeting for one name.
 * @param name The name to greet.
 * @return Nothing.
 */
void greet_hello(const char *name);
```

The declaration of `greet_hello`. It takes one piece of text, called `name`, and hands nothing back. The `@param` line names the parameter and says what it means.

```c
/**
 * @brief Work out the bonus points that a number of coins is worth.
 * @param coins How many coins the player picked up.
 * @return The bonus points for those coins.
 */
int greet_bonus(int coins);
```

The declaration of `greet_bonus`. This is the first one that starts with `int` instead of `void`. It takes one `int` and hands one `int` back. The `@return` line says what that number means.

```c
/**
 * @brief Work out a final score from points and coins.
 * @param points The points the player earned.
 * @param coins How many coins the player picked up.
 * @return The points plus the bonus for the coins.
 */
int greet_total(int points, int coins);
```

The declaration of `greet_total`. Two parameters, split by a comma, so two `@param` lines. The order here, `points` and then `coins`, is the order every call must use.

```c
/**
 * @brief Print the score line for one player.
 * @param name The name of the player.
 * @param total The final score to show.
 * @return Nothing.
 */
void greet_score(const char *name, int total);
```

The declaration of `greet_score`. Its two parameters have different types: a piece of text and a whole number. A function's parameters do not all have to be the same type.

```c
/**
 * @brief Greet one player and print their final score.
 * @param name The name of the player.
 * @param points The points the player earned.
 * @param coins How many coins the player picked up.
 * @return Nothing.
 */
void greet_player(const char *name, int points, int coins);
```

The declaration of `greet_player`, the function that ties the others together. Three parameters, three `@param` lines.

```c
#endif /* GREET_H */
```

The last line of the include guard. It closes the `#ifndef` from the top. The comment after it is a reminder of which guard this closes. Without this line, the preprocessor would reach the end of the file still looking for it, and the build would stop with an error.

### `greet.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: greet.c
 * Desc: The bodies of the greeting and score functions listed in greet.h.
 * Created: 2026-12-30
 */

#include "greet.h"

#include <stdio.h>

void greet_line(void)
{
    printf("------------------------------\n");
}

void greet_hello(const char *name)
{
    printf("Hello, %s! Welcome to C.\n", name);
}

int greet_bonus(int coins)
{
    return coins * GREET_COIN_POINTS;
}

int greet_total(int points, int coins)
{
    int bonus = greet_bonus(coins);
    return points + bonus;
}

void greet_score(const char *name, int total)
{
    printf("Score for %s: %d\n", name, total);
}

void greet_player(const char *name, int points, int coins)
{
    int total = greet_total(points, coins);
    greet_line();
    greet_hello(name);
    greet_score(name, total);
}
```

### Breaking Down the Code: `greet.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: greet.c
 * Desc: The bodies of the greeting and score functions listed in greet.h.
 * Created: 2026-12-30
 */

```

The file header again, with this file's own name and purpose.

```c
#include "greet.h"
```

Paste in this module's own header. A `.c` file always includes its own header **first**. This does two jobs. It brings in `GREET_COIN_POINTS`, which the code below needs. And it lets the compiler compare each body below with its declaration: if the two ever disagree, the build stops. Without this line, `GREET_COIN_POINTS` would be an unknown name.

```c
#include <stdio.h>
```

Paste in the system header that declares `printf`. It comes after a blank line, to keep your own header apart from the system's. Without it, every `printf` below would be a "call to undeclared function".

```c
void greet_line(void)
{
    printf("------------------------------\n");
}
```

The definition of `greet_line`. The first line is the same signature as in the header, but with no semicolon, because a body follows. The braces sit on lines of their own. The body is one line: print thirty dashes and then `\n`, which moves to a new line. There is no `return`, because a `void` function simply ends at its closing brace.

```c
void greet_hello(const char *name)
{
    printf("Hello, %s! Welcome to C.\n", name);
}
```

The definition of `greet_hello`. `printf` puts the text in `name` where the `%s` is. Whatever name the caller passes in, that is the name that gets printed. This one line is the only place in the whole program where the greeting is written.

```c
int greet_bonus(int coins)
{
    return coins * GREET_COIN_POINTS;
}
```

The definition of `greet_bonus`. The `*` means multiply, as in Week 2. The preprocessor has already swapped `GREET_COIN_POINTS` for `10`, so the compiler sees `return coins * 10;`. The `return` ends the function and sends the answer back to the caller. This function prints nothing. It only answers.

```c
int greet_total(int points, int coins)
{
    int bonus = greet_bonus(coins);
    return points + bonus;
}
```

The definition of `greet_total`. The first line of the body calls `greet_bonus`, passing along its own `coins`, and stores the answer in a local variable called `bonus`. The second line adds `points` and `bonus` and hands the sum back. This is a function calling another function and using the value it returns.

```c
void greet_score(const char *name, int total)
{
    printf("Score for %s: %d\n", name, total);
}
```

The definition of `greet_score`. Two placeholders, two values, in the same order: `%s` gets `name`, and `%d` gets `total`. It does not work the score out. It only prints the score it is given. Working out and printing are two jobs, so they are two functions.

```c
void greet_player(const char *name, int points, int coins)
{
    int total = greet_total(points, coins);
    greet_line();
    greet_hello(name);
    greet_score(name, total);
}
```

The definition of `greet_player`. Line by line:

- `int total = greet_total(points, coins);` calls `greet_total` and keeps the answer in a local variable.
- `greet_line();` prints the dashes. The brackets are empty because it takes nothing, but they must be there. Without brackets it is not a call.
- `greet_hello(name);` passes this function's `name` on to `greet_hello`.
- `greet_score(name, total);` passes the name and the total that was just worked out.

Four lines, four calls. Each line would be useless alone, but together they do a whole job.

> **Look deeper:** in `greet.c`, `greet_bonus` is written above `greet_total`, which calls it. Could they be the other way round? Yes. The header at the top has already declared every function, so the order of the definitions no longer matters. That is one of the header's gifts.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: greet three players and print their scores.
 * Created: 2026-12-30
 */

#include "greet.h"

/**
 * @brief Program entry point. Greets three players, then draws a last line.
 * @return Zero when the program ends well.
 */
int main(void)
{
    greet_player("Ada", 120, 3);
    greet_player("Linus", 80, 5);
    greet_player("Grace", 200, 0);
    greet_line();
    return 0;
}
```

### Breaking Down the Code: `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: main.c
 * Desc: The program's start: greet three players and print their scores.
 * Created: 2026-12-30
 */

```

The file header for `main.c`.

```c
#include "greet.h"
```

Paste in the declarations of the `greet` functions, so that the compiler knows how each one must be called. Notice what is **not** here: `#include <stdio.h>`. `main.c` never calls `printf` itself, so it does not need it. A file includes only what it uses.

```c
/**
 * @brief Program entry point. Greets three players, then draws a last line.
 * @return Zero when the program ends well.
 */
```

The Doxygen comment for `main`. `main` has no header file of its own, so its comment sits right above its definition.

```c
int main(void)
{
```

`main` is a function too, and now you can read its signature: it returns an `int`, its name is `main`, and it takes nothing. It is special in one way only: it is the function the computer calls first when your program starts.

```c
    greet_player("Ada", 120, 3);
    greet_player("Linus", 80, 5);
    greet_player("Grace", 200, 0);
```

Three calls to the same function with three sets of arguments. In the first, `name` becomes `"Ada"`, `points` becomes `120` and `coins` becomes `3`. Each call runs the whole chain from Part 4.

```c
    greet_line();
```

One more line of dashes to close the output. `main` can call `greet_line` directly, because `greet_line` is declared in the header, like the others.

```c
    return 0;
}
```

`main` keeps its promise to return an `int`. The value goes back to macOS. Zero means "the program ended well." The closing brace ends the body.

### `Makefile`

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# make        builds the greet program with Clang.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := greet

# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra

# Every C file of the program, and the header they share
SOURCES := main.c greet.c
HEADERS := greet.h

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

### Breaking Down the Code: `Makefile`

```makefile
# =============================================================
# FILE: Makefile
# ...
# =============================================================
```

The banner. In a Makefile, a line that starts with `#` is a comment. The banner says what the file is and how to use it.

```makefile
# The program of this week
PROGRAM := greet
```

Make a Makefile variable called `PROGRAM` that holds the word `greet`. Later lines write `$(PROGRAM)` to use it. If you rename the program, you change this one line.

```makefile
# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra
```

`CC` is the compiler to run. `CFLAGS` holds the options to give it: use the C17 rules, and turn on the warnings.

```makefile
# Every C file of the program, and the header they share
SOURCES := main.c greet.c
HEADERS := greet.h
```

This is the new part this week. `SOURCES` lists **every** `.c` file of the program. `HEADERS` lists the header. When you add a module later, you add its `.c` and `.h` here.

```makefile
# Build the program by default
all: $(PROGRAM)
```

A **rule**. The part before the colon is the **target**: the thing to make. The part after the colon is what the target needs first. This rule says: "to make `all`, first make `greet`." Because it is the first rule in the file, it is the one that runs when you type just `make`.

```makefile
# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@
```

The rule that does the work. The first line says: "`greet` is built from `main.c`, `greet.c` and `greet.h`." `make` compares the dates of those files with the date of `greet`. If any of them is newer, `greet` is out of date, and the second line runs. If none is newer, there is nothing to do.

The second line is the command. `$@` means "the target of this rule", which is `greet`. With the variables filled in, the line becomes the command you met in Part 6:

```
cc -std=c17 -Wall -Wextra main.c greet.c -o greet
```

`$(HEADERS)` is on the first line but **not** on the second. The header is never given to the compiler directly. It is listed on the first line so that `make` rebuilds the program when you edit the header.

> **Watch out:** the command line in a Makefile must start with a real **Tab**, not spaces. If you use spaces, `make` stops with `missing separator`.

```makefile
# Remove the program that was built
clean:
	rm -f $(PROGRAM)
```

The rule for `make clean`. It needs nothing first, so nothing follows the colon. Its command deletes the built program. `rm` removes a file, and `-f` means "do not complain if it is not there."

```makefile
# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

`all` and `clean` are names of jobs, not names of files. This line tells `make` so. Without it, if a file called `clean` ever appeared in the folder, `make clean` would look at it, decide it was up to date, and do nothing.

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# Clang compiles main.c and greet.c and links them into one
# program called greet that you can run. This does the same
# job as make, for a reader who would rather run a script.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="greet"
SOURCES="main.c greet.c"

# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"

# Say that the build worked
echo "Built: $PROGRAM"
```

### Breaking Down the Code: `build.sh`

```bash
#!/bin/bash
```

The first line of a script names the program that will run it. This one says "run me with `bash`", the shell.

```bash
# =============================================================
# FILE: build.sh
# ...
# =============================================================
```

The banner, the same shape as the Makefile's. Lines that start with `#` are comments here too.

```bash
# Stop at the first failed command
set -euo pipefail
```

Three safety switches. `-e` stops the script as soon as a command fails. `-u` stops it if it uses a variable that was never set. `-o pipefail` makes a chain of commands count as failed if any part of it fails. Without this line, the script would carry on after a compile error and print "Built" when nothing was built.

```bash
# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="greet"
SOURCES="main.c greet.c"
```

Three shell variables. `HERE` is worked out, not typed: `$0` is the path of the script, `dirname` takes the folder part, and `cd` then `pwd` turn it into a full path. So `HERE` is always the folder the script lives in. `PROGRAM` and `SOURCES` mean the same as in the Makefile.

```bash
# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"
```

Move into the week's folder, so the script works no matter where you run it from. Then run the same compile-and-link command as the Makefile. `$SOURCES` has no quotes around it on purpose: the shell must split it into two words, `main.c` and `greet.c`.

```bash
# Say that the build worked
echo "Built: $PROGRAM"
```

Print one line to say it worked. Because of `set -e`, this line is reached only if the compile succeeded.

---

## Part 8: Build and Run It

### Step 1: Go to the folder

Open Terminal and move into the week's folder:

```
cd WEEK003
```

### Step 2: Build

```
make
```

`make` prints the command it runs:

```
cc -std=c17 -Wall -Wextra main.c greet.c -o greet
```

No warnings and no errors. If you see any, compare your files with the listings above, character by character. The most common slips are a missing semicolon and a misspelled function name.

### Step 3: Predict, then run

> **Stop and predict:** before you run it, work the three scores out on paper. A coin is worth 10 points. Ada has 120 points and 3 coins. Linus has 80 points and 5 coins. Grace has 200 points and 0 coins. How many lines of dashes will there be?

```
./greet
```

```
------------------------------
Hello, Ada! Welcome to C.
Score for Ada: 150
------------------------------
Hello, Linus! Welcome to C.
Score for Linus: 130
------------------------------
Hello, Grace! Welcome to C.
Score for Grace: 200
------------------------------
```

Four lines of dashes: one from each of the three `greet_player` calls, and one from the last `greet_line` in `main`.

### Step 4: Check the numbers by hand

| Player | `points` | `coins` | `greet_bonus(coins)` | `greet_total(points, coins)` |
| ------ | -------- | ------- | -------------------- | ---------------------------- |
| Ada | 120 | 3 | 3 × 10 = 30 | 120 + 30 = **150** |
| Linus | 80 | 5 | 5 × 10 = 50 | 80 + 50 = **130** |
| Grace | 200 | 0 | 0 × 10 = 0 | 200 + 0 = **200** |

They match. `greet_bonus` was written once and ran three times. So did `greet_total`, `greet_hello` and `greet_score`. `greet_line` ran four times.

### Step 5: See `make` skip work

Run `make` a second time without changing anything:

```
make
```

```
make: Nothing to be done for `all'.
```

`greet` is newer than `main.c`, `greet.c` and `greet.h`, so `make` does nothing. Change any of the three files, and `make` builds again.

### Step 6: The other way to build

The script does the same job:

```
./build.sh
```

```
Built: greet
```

### Step 7: Clean up

```
make clean
```

```
rm -f greet
```

The built program is gone. Your source files are untouched. You can always build it again.

---

## Part 9: Watch It Run: One Change, Every Call

This week's program prints text, so there is no picture to look at. Instead, watch what one small change does to the output.

### Change the worth of a coin

Open `greet.h`. Change one number:

```c
#define GREET_COIN_POINTS 25
```

> **Stop and predict:** which scores will change, and to what? Which one will stay the same, and why?

Build and run again:

```
make
./greet
```

```
------------------------------
Hello, Ada! Welcome to C.
Score for Ada: 195
------------------------------
Hello, Linus! Welcome to C.
Score for Linus: 205
------------------------------
Hello, Grace! Welcome to C.
Score for Grace: 200
------------------------------
```

| Player | Before (coin = 10) | After (coin = 25) | Why |
| ------ | ------------------ | ----------------- | --- |
| Ada | 150 | 195 | 120 + 3 × 25 |
| Linus | 130 | 205 | 80 + 5 × 25 |
| Grace | 200 | 200 | 200 + 0 × 25: no coins, no bonus |

You changed **one** line in **one** file. Every score that depends on coins changed with it. Linus is now ahead of Grace.

Notice also that you edited only the header, and `make` still rebuilt the program. That is why `$(HEADERS)` is on the rule's first line in the Makefile.

Put the number back to `10` before you go on.

### Why this matters

Now imagine the program without functions. The sum `points + coins * 10` would be written out three times in `main`, once for each player. To change the worth of a coin you would have to find and fix all three. Miss one, and one player gets the wrong score. With thirty players, it would be thirty places.

```
   WITHOUT functions                     WITH functions
   -----------------                     --------------
   120 + 3 * 10    <-- fix here          greet_total(120, 3)  --+
    80 + 5 * 10    <-- and here          greet_total(80, 5)   --+--> one body
   200 + 0 * 10    <-- and here          greet_total(200, 0)  --+    fix here ONCE
```

This is the biggest reason functions exist. **A thing that is written once can only be wrong in one place, and it can be fixed in one place.**

### How the game uses the same idea

The game you are building toward works exactly this way. It has a function that walks the player, a function that opens the door you are standing next to, and a function that moves the drones. There are several doors in the level, but the code to open a door is written once. Fix a bug in it, and every door is fixed.

The score line you printed this week is a tiny version of the game's on-screen display. This week it is text in a terminal. Later it will be drawn on the screen over a 3D room. The idea will not change: one small function works the number out, and another shows it.

---

## Your Turn

Do these in order. Build with `make` after each one, and fix every warning before you move on.

1. **Easy.** Add a fourth player. In `main.c`, add the call `greet_player("You", 50, 2);` above the last `greet_line();`. Predict the score before you run it.

2. **Easy.** Change the greeting. In `greet.c`, change the text in `greet_hello` from `Welcome to C.` to `Welcome to the game.` Run it. How many lines of the output changed? How many lines of code did you change?

3. **Medium.** Write a new function that returns a value. Add `int greet_double(int points)` that hands back `points * 2`. You must add a declaration with a Doxygen comment to `greet.h` and a definition to `greet.c`. Then, in `main`, add `greet_score("Ada", greet_double(150));` after the last `greet_line();`.

4. **Medium.** Break it on purpose, twice, and read the errors.
   - Delete `#include "greet.h"` from `main.c` and run `make`. Which tool complains: the compiler or the linker? Put the line back.
   - Remove `greet.c` from the `SOURCES` line in the `Makefile` and run `make`. Which tool complains now? Put it back.

5. **Game.** A player in a game has health. Add two functions to the `greet` module:
   - `int greet_damage(int health, int hit)` hands back the health that is left after a hit: `health - hit`.
   - `void greet_health(const char *name, int health)` prints a line such as `Health for Ada: 65`.

   Call them from `main` like this: `greet_health("Ada", greet_damage(100, 35));`

6. **Hard.** Change a signature. Give the player spare lives, each worth 50 points.
   - Add `#define GREET_LIFE_POINTS 50` to the header.
   - Add `int greet_lives_bonus(int lives)`.
   - Give `greet_total` and `greet_player` a third `int` parameter called `lives`, and make the total include the lives bonus.
   - Fix every declaration, every definition, every Doxygen comment and every call. Use 2 lives for Ada, 1 for Linus and 3 for Grace.

   Let the compiler's errors guide you to each place you missed.

7. **Hard.** Make a second module. Move the two health functions from exercise 5 out of `greet` and into their own files, `health.h` and `health.c`, with the names `health_damage` and `health_show`. Give `health.h` its own include guard. Add the new files to `SOURCES` and `HEADERS` in the `Makefile` and to `SOURCES` in `build.sh`. Include `health.h` in `main.c`.

---

## Review

1. What are the four parts of a function?
2. What is the difference between a parameter and an argument?
3. What does `void` mean as a return type? What does it mean in a parameter list?
4. What two things does the `return` statement do?
5. What is the difference between a declaration and a definition? Which one goes in the header?
6. What do the three lines of an include guard do, and why does every header have them?
7. You see `call to undeclared function`. Which tool printed it, and what is the usual fix?
8. You see `Undefined symbols`. Which tool printed it, and what is the usual fix?
9. In the Makefile, why is `greet.h` listed after the colon on the rule's first line but not given to the compiler on the second line?
10. Name one reason functions make a program easier to change.

The answers are at the end of the book.

---

## Key Takeaways

1. A function is a named piece of code. You define it once and call it as many times as you like.
2. A function has four parts: a return type, a name, parameters and a body. The first three together are its signature.
3. A call copies each argument into its parameter, runs the body, and comes back to the line after the call.
4. `return` ends a function and hands a value back. The call stands for that value, so you can store it, do math with it, or pass it on.
5. `void` means nothing: nothing handed back, or nothing taken in.
6. Variables and parameters inside a function are local. No other function can see them.
7. Functions can call other functions. The call stack keeps track of who is waiting for whom.
8. A declaration says a function exists. A definition says what it does. Declarations go in the `.h` file, and definitions go in the `.c` file.
9. Every header has an include guard so that its text is used only once per file.
10. The compiler needs declarations. The linker needs definitions. "Undeclared function" is a compiler error. "Undefined symbols" is a linker error.
11. The Makefile lists every `.c` file, and one command compiles and links them into one program.
12. Code that is written once can be fixed once. That is why a game is built from small functions.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Argument** | A value passed to a function in a call, such as `"Ada"` or `120`. |
| **Body** | The code of a function, between `{` and `}`, that runs on each call. |
| **Call** | To run a function by writing its name and round brackets. |
| **Call stack** | The pile the computer keeps of the functions that are running or waiting. |
| **Caller** | The function that makes a call. |
| **Compile** | To turn one `.c` file into machine code. |
| **Constant** | A named value that does not change while the program runs. |
| **Declaration** | A function's signature followed by a semicolon. It says the function exists. |
| **Definition** | A function's signature together with its body. It says what the function does. |
| **Doxygen comment** | A `/** ... */` comment with `@brief`, `@param` and `@return` that explains a function. |
| **Function** | A named piece of code that you write once and can call many times. |
| **Header file** | A `.h` file that holds the declarations for one module. |
| **Include guard** | The `#ifndef`, `#define` and `#endif` lines that stop a header being used twice in one file. |
| **Link** | To join object files into one program. |
| **Linker** | The tool that links. It connects each call to the function's definition. |
| **Local variable** | A variable made inside a function. Only that function can see it. |
| **Module** | A `.h` file and a `.c` file that belong together, such as `greet.h` and `greet.c`. |
| **Name** | The part of a function's signature that you write to call it. |
| **Object file** | A `.o` file: the machine code made from one `.c` file, not yet linked. |
| **Parameter** | A variable in a function's signature that receives an argument. |
| **Placeholder** | A gap in `printf` text, such as `%d` or `%s`, that is filled with a value. |
| **Preprocessor** | The step that handles the `#` lines before the compiler reads the code. |
| **Return type** | The type of the value a function hands back, written before its name. |
| **Return value** | The value a function hands back to its caller. |
| **`return`** | The statement that ends a function and hands a value back. |
| **Rule** | A part of a Makefile that says what to build, what it needs, and the command to run. |
| **Scope** | The part of a program where a name can be seen. |
| **Signature** | The first line of a function: its return type, name and parameters. |
| **snake_case** | A way of writing names in small letters with `_` between the words. |
| **String** | A run of letters in double quotes, such as `"Ada"`. |
| **Symbol** | The linker's word for a name, such as the name of a function. |
| **Target** | The thing a Makefile rule builds, written before the colon. |
| **Type** | The kind of value a variable holds, such as `int`. |
| **Variable** | A named box in memory that holds one value. |
| **`void`** | The word for "nothing": no return value, or no parameters. |

---

Next: [Week 3a — Every Line and Every Step in LLDB](WEEK003a.md).
