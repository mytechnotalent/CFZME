# Week 9: Words in the Machine: Strings and Text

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

- Say what a **string** really is: an array of `char` that ends in a zero byte
- Tell a `char name[16]` (bytes you own and may change) from a `const char *name` (a pointer to text you may only read)
- Count the length of a string by hand with a loop, and then with `strlen`
- Compare two strings with `strcmp`, and say why `==` does not do it
- Copy a string without a **buffer overflow**, and say what an overflow is
- Build text from numbers with `snprintf`, the way a game builds its score line
- Do math on letters, because every character is a number
- Read one line that the user types with `fgets`
- Read the real text-drawing code of the finished game

This week belongs to **Chapter 9: Strings** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 8

Last week you met the **pointer**: a variable that holds the **address** of another variable. An address is the number of a place in memory.

| You write | It means |
| --------- | -------- |
| `&health` | The address of `health` |
| `int *p = &health;` | `p` is a pointer that holds that address |
| `*p` | The value at the address that `p` holds |
| `void heal(int *health)` | A function that is handed an address, so it can change the caller's real variable |

Two weeks before that, you met the **array**: a row of boxes of the same type, side by side in memory, numbered from zero.

```c
int scores[4] = { 10, 20, 30, 40 };
```

And you learned one fact that ties the two together: when you pass an array to a function, the function receives **a pointer to the first box**. It does not get a copy of the whole row.

Keep those three ideas in your head: a row of boxes, numbered from zero, reached through a pointer to the first one. This week adds almost nothing new to the language. A string is those three ideas, put to work on letters.

---

## Part 1: What a String Is

### What is a `char`?

In Week 2 you met **`char`**, the type that holds one character: one letter, one digit or one sign. A `char` is one **byte** of memory. A byte is the smallest box of memory your program can name. It holds a small whole number.

```c
char grade = 'A';
```

One character goes in **single quotes**: `'A'`.

### What is a string?

A **string** is a piece of text: a word, a name, a whole sentence. C has no special type for it. In C, a string is simply:

> **an array of `char`, with a zero byte after the last character.**

That is the whole definition. Here is one:

```c
char name[16] = "Ada";
```

This line makes an array of 16 `char` boxes and fills it like this:

```
   index:    0     1     2     3     4     5          15
          +-----+-----+-----+-----+-----+-----+ ... +-----+
   name:  | 'A' | 'd' | 'a' |  0  |  0  |  0  |     |  0  |
          +-----+-----+-----+-----+-----+-----+ ... +-----+
             ^                 ^
             |                 |
        the text          the zero byte:
        starts here       the text ENDS here
```

Three boxes hold the letters. The fourth holds the number zero. The rest are spare room.

### What is the zero byte?

The **zero byte** is a `char` whose value is the number 0. It is the stop sign at the end of every string. In C you write it `'\0'`. Programmers also call it the **null terminator** or just **NUL**.

Why does C need it? Because an array does not know its own length. When you hand a string to `printf`, all `printf` gets is a pointer to the first character. It has no idea whether the text is three letters long or three thousand. So it does the only thing it can do: it prints one character, moves to the next box, and keeps going **until it finds a zero byte.**

```
   printf("%s", name);

   box 0: 'A'   not zero  --> print it, go on
   box 1: 'd'   not zero  --> print it, go on
   box 2: 'a'   not zero  --> print it, go on
   box 3:  0    ZERO      --> stop
```

Every function that works with strings works this way. The zero byte is the only thing that tells them where to stop.

> **Watch out:** `'\0'` and `'0'` are not the same thing. `'\0'` is the number 0, the stop sign. `'0'` is the digit you see on the screen, and it is stored as the number 48. You will see why in Part 7.

### What is a string literal?

A **string literal** is text written in **double quotes** in your source code: `"Ada"`. When the compiler sees one, it stores the characters inside your program and **adds the zero byte for you**. You never type the `\0` at the end of a literal. It is always there.

So `"Ada"` is three letters to your eyes, but four bytes to the computer.

| You write | Characters you see | Bytes it takes |
| --------- | ------------------ | -------------- |
| `""` | 0 | 1 (only the zero byte) |
| `"A"` | 1 | 2 |
| `"Ada"` | 3 | 4 |
| `"YOU WIN"` | 7 (the space counts) | 8 |

### `'A'` and `"A"` are different things

| | `'A'` | `"A"` |
| --- | --- | --- |
| Quotes | Single | Double |
| What it is | One `char` | A string: an array of `char` |
| Bytes | 1 | 2: the letter, then the zero byte |
| Its `printf` placeholder | `%c` | `%s` |

Mix them up and the compiler stops you. Here is the real error for `char grade = "A";`:

```
q.c:5:10: error: incompatible pointer to integer conversion initializing 'char' with an expression of type 'char[2]' [-Wint-conversion]
    5 |     char grade = "A";
      |          ^       ~~~
1 error generated.
```

Read the type it names: `char[2]`. The compiler is telling you that `"A"` is an array of **two** `char`. There is your hidden zero byte, counted by the compiler itself.

### What if the zero byte is missing?

Then every string function walks right off the end of your array and keeps reading whatever memory comes next. Here is a small test. The array `name` holds three letters and **no** zero byte:

```c
char name[3] = { 'A', 'd', 'a' };
printf("%s\n", name);
```

On the Mac this book was written on, that `printf` printed `Ada` and then one junk character from the memory after the array, before it happened to meet a zero and stop. On another day, or after one more line of code, it could print a whole line of junk, or crash. Reading or writing memory that is not yours is called **undefined behavior**: the C rules make no promise about what happens.

The rule for this week, and for the rest of your life in C:

> **A string needs one more byte than it has characters. Always leave room for the zero byte.**

### Printing strings and characters

You already know the two placeholders.

| Placeholder | Give it | It prints |
| ----------- | ------- | --------- |
| `%s` | A string | Every character up to the zero byte |
| `%c` | One `char` | That one character |
| `%d` | One `char` | The **number** stored in that `char` |

Here is one line that uses all three on the same string, and what it really prints:

```c
char name[16] = "Ada";
printf("[%s] [%c] [%d]\n", name, name[0], name[0]);
```

```
[Ada] [A] [65]
```

`name` is the whole string. `name[0]` is the first box. Printed with `%c` it is the letter `A`. Printed with `%d` it is the number 65. Same box, two ways to look at it.

---

## Part 2: Two Ways to Hold a String

There are two ways to make a string in C. They look alike and they act very differently. Mixing them up is the most common string mistake there is.

### Way 1: an array you own

```c
char name[16] = "Ada";
```

This makes 16 bytes of your own, inside your function, and **copies** the four bytes of `"Ada"` into them. The bytes are yours. You may change them.

```c
name[0] = 'I';      /* now the string is "Ida" */
```

### Way 2: a pointer to a literal

```c
const char *title = "C From Zero";
```

This makes **no** array of your own. The text `C From Zero` already sits inside your program, where the compiler put it. `title` is just a pointer: 8 bytes that hold the address of the first character, `C`.

```
   Way 1:  char name[16] = "Ada";

           +-----+-----+-----+-----+-- ... --+
   name:   | 'A' | 'd' | 'a' |  0  |         |     16 bytes, yours to change
           +-----+-----+-----+-----+-- ... --+


   Way 2:  const char *title = "C From Zero";

           +------------------+
   title:  |  an address  ----+-----+              8 bytes: just a pointer
           +------------------+     |
                                    v
                    +-----+-----+-----+-----+-- ... --+-----+-----+
   inside the       | 'C' | ' ' | 'F' | 'r' |         | 'o' |  0  |
   program itself:  +-----+-----+-----+-----+-- ... --+-----+-----+
                    read-only: you may look, you may not change
```

### What is `const`?

**`const`** is short for "constant". In front of a type it is a promise: "I will only read this, never change it." `const char *title` means "`title` points at characters that I promise not to change."

The compiler holds you to the promise. This is the real error when you try to change a letter through `title`:

```
lit.c:6:14: error: read-only variable is not assignable
    6 |     title[0] = 'c';
      |     ~~~~~~~~ ^
1 error generated.
```

### What if you leave out the `const`?

Then the compiler lets the line through, and the program dies when it runs. The same test with `char *title` instead of `const char *title` builds with no error and no warning. Running it gives:

```
zsh: bus error  ./lit2
```

A **bus error** is macOS stopping your program because it tried to write to memory it is not allowed to write. The literal lives in a part of your program that is **read-only**. With `const`, the compiler catches the mistake while you build. Without `const`, you find out when the program crashes.

> **Watch out:** a pointer to a string literal is always `const char *`. Write the `const` every time. It turns a crash into a compiler error, and a compiler error is always the better deal.

### Side by side

| | `char name[16] = "Ada";` | `const char *title = "C From Zero";` |
| --- | --- | --- |
| What it makes | 16 bytes of your own | One pointer, 8 bytes |
| Where the text lives | In your array | Inside the program, read-only |
| Can you change a letter? | Yes | No |
| Can it hold a longer text later? | Yes, up to 15 characters | No, but you can point it at a different text |
| Use it when | You will build or change the text | The text is fixed |

### What is `sizeof`?

**`sizeof`** tells you how many bytes a variable takes. It is not a function. The compiler works the answer out while it builds. Here it is on both kinds of string, with the length of the text next to it:

```c
char name[16] = "Ada";
const char *title = "C From Zero";
printf("sizeof name:   %zu\n", sizeof name);
printf("strlen(name):  %zu\n", strlen(name));
printf("sizeof title:  %zu\n", sizeof title);
printf("strlen(title): %zu\n", strlen(title));
```

```
sizeof name:   16
strlen(name):  3
sizeof title:  8
strlen(title): 11
```

Four numbers, four different meanings:

| Number | What it measures |
| ------ | ---------------- |
| `sizeof name` is 16 | The **room**: how many bytes the array has |
| `strlen(name)` is 3 | The **text**: how many characters come before the zero byte |
| `sizeof title` is 8 | The size of a **pointer**. Every pointer on your Mac is 8 bytes. It says nothing about the text. |
| `strlen(title)` is 11 | The text again: `C From Zero` is 11 characters |

> **Watch out:** `sizeof` only tells you the room of an array **in the function where the array was made**. Pass the array to another function and that function receives a pointer, so `sizeof` there gives 8. This is why every function in this week's code that fills a buffer takes the buffer's size as a second parameter. The function cannot find the size out for itself.

### What is a buffer?

A **buffer** is an array you set aside to hold data that will arrive later. `char name[16];` with nothing in it yet is a buffer: 16 bytes waiting for a name. You will fill buffers by copying, by building text from numbers, and by reading the keyboard.

---

## Part 3: Measuring a String

### Length is not size

Two words that sound the same and are not.

| Word | Meaning | For `char name[16] = "Ada";` |
| ---- | ------- | ---------------------------- |
| **Length** | How many characters the text has, not counting the zero byte | 3 |
| **Size** | How many bytes the array has | 16 |

A string of length 3 needs a size of at least 4.

### Counting by hand

How would you find the length of a string? The same way `printf` finds the end: start at box 0 and walk until you hit the zero byte, counting as you go. This is a `while` loop from Week 5 and an index from Week 6. Nothing more.

```c
int greeting_length(const char *text)
{
    int count = 0;
    while (text[count] != '\0') {
        count++;
    }
    return count;
}
```

Follow it for `"Ada"`:

| Time round the loop | `count` | `text[count]` | Is it `'\0'`? | What happens |
| ------------------- | ------- | ------------- | ------------- | ------------ |
| 1st check | 0 | `'A'` | No | `count` becomes 1 |
| 2nd check | 1 | `'d'` | No | `count` becomes 2 |
| 3rd check | 2 | `'a'` | No | `count` becomes 3 |
| 4th check | 3 | `'\0'` | **Yes** | The loop ends |

The function hands back 3. Notice the neat trick: `count` is both the index of the box being looked at **and** the number of characters seen so far. When the loop stops, `count` is the index of the zero byte, and that is exactly the length.

The parameter is `const char *text`. The function only reads the string, so it promises not to change it. Because of that promise, you can pass it an array of your own **or** a literal. Both work.

### `strlen` does the same job

Counting a string is so common that the standard library has a function for it: **`strlen`**, short for "string length". To use it, include the header `<string.h>`.

```c
#include <string.h>

printf("%zu\n", strlen("Ada"));     /* prints 3 */
```

`strlen` does what `greeting_length` does: it walks to the zero byte and hands back the count. You wrote your own this week so that you know there is no magic in it.

### What is `size_t`?

`strlen` does not hand back an `int`. It hands back a **`size_t`**: a whole-number type that is never negative, made for counting bytes. On your Mac it is 8 bytes wide, so it can count far more than an `int` can.

Its `printf` placeholder is **`%zu`**, not `%d`.

| Type | Placeholder | Example |
| ---- | ----------- | ------- |
| `int` | `%d` | `printf("%d\n", greeting_length(name));` |
| `size_t` | `%zu` | `printf("%zu\n", strlen(name));` |

> **Look deeper:** `strlen` has to walk the whole string every time you call it. It does not remember the answer. For a name that is nothing. For a text of a million characters, calling `strlen` inside a loop a million times would be slow. If you need the length more than once, store it in a variable.

---

## Part 4: Comparing Strings

### Why `==` does not compare text

You know `==` from Week 4. It asks "are these two values the same?" It works for `int`, for `float`, for `char`. So this looks right:

```c
char a[16] = "open";
char b[16] = "open";
if (a == b) {
    printf("same\n");
}
else {
    printf("different\n");
}
```

> **Stop and predict:** both arrays hold the text `open`. What does this print?

Here is what the compiler really says, and what the program really prints:

```
eq.c:7:11: warning: array comparison always evaluates to false [-Wtautological-compare]
    7 |     if (a == b) {
      |           ^
1 warning generated.
```

```
different
```

**Different.** And the compiler knew it before the program ever ran: "always evaluates to false."

Here is why. Used in an expression like this, the name of an array stands for **the address of its first box**. So `a == b` does not ask "do these hold the same letters?" It asks "are these the same place in memory?" Two arrays are two places. The answer is always no.

```
          +-----+-----+-----+-----+-----+
   a:     | 'o' | 'p' | 'e' | 'n' |  0  |     lives at one address
          +-----+-----+-----+-----+-----+

          +-----+-----+-----+-----+-----+
   b:     | 'o' | 'p' | 'e' | 'n' |  0  |     lives at another address
          +-----+-----+-----+-----+-----+

   a == b      asks: same ADDRESS?   -->  no
   strcmp(a, b) asks: same LETTERS?  -->  yes
```

Think of two houses built from the same plan. Inside they are the same, room for room. But they stand on two different plots, with two different street addresses. `==` compares the street addresses.

### `strcmp` compares the letters

The function that compares text is **`strcmp`**, short for "string compare". It is in `<string.h>`. It walks both strings side by side, one character at a time, and stops at the first place where they differ, or at the zero byte if they never do.

It hands back an `int`:

| `strcmp(a, b)` hands back | It means |
| ------------------------- | -------- |
| `0` | The two strings are the same |
| A negative number | `a` comes **before** `b` |
| A positive number | `a` comes **after** `b` |

Here are four real results:

```c
char a[16] = "apple";
char b[16] = "banana";
printf("%d\n", strcmp(a, b));
printf("%d\n", strcmp(b, a));
printf("%d\n", strcmp(a, a));
printf("%d\n", strcmp("Zebra", "apple"));
```

```
-1
1
0
-1
```

`apple` comes before `banana`, so the first answer is negative. Swap them and it is positive. A string compared with itself gives zero.

The last one is a surprise: `Zebra` comes **before** `apple`. `strcmp` does not know the alphabet. It compares the **numbers** of the characters, and every capital letter has a smaller number than every small letter. Part 7 shows you those numbers.

> **Watch out:** only the **sign** of the answer is promised: negative, zero or positive. This Mac gave `-1` and `1`. Another computer may give `-15` and `15`. Never test for `== -1`. Test for `< 0`, `== 0` or `> 0`.

### The backwards zero

`strcmp` hands back `0` when the strings **match**. But in an `if`, zero means **false**. So this line is wrong, and it is the most common `strcmp` mistake:

```c
if (strcmp(typed, "open")) {      /* WRONG: this is true when they DIFFER */
```

Always write the comparison out:

```c
if (strcmp(typed, "open") == 0) { /* RIGHT: true when they are the same */
```

This week's program wraps that in a function with a clear name, so nobody has to remember the backwards zero:

```c
int greeting_same(const char *a, const char *b)
{
    return strcmp(a, b) == 0;
}
```

`greeting_same` hands back 1 when the strings match and 0 when they do not, which is what an `if` expects.

`strcmp` is exact. A capital letter is not the same as a small one, and a space counts. `"open"` and `"Open"` are different strings.

---

## Part 5: Copying Strings and the Buffer Overflow

### Why `=` does not copy text

With an `int` you copy a value with `=`. With an array you cannot. This is the real error for `name = "Grace";` when `name` is a `char[16]`:

```
asg.c:6:10: error: array type 'char[16]' is not assignable
    6 |     name = "Grace";
      |     ~~~~ ^
1 error generated.
```

C will not copy a whole array with `=`. (The line `char name[16] = "Ada";` is allowed because it is not a copy made later. It sets the array up at the moment it is made.) To copy a string after that, the characters must be moved one box at a time, by a function.

### `strcpy`: the copy that does not look

The oldest copy function is **`strcpy`**, short for "string copy". It is in `<string.h>`.

```c
strcpy(dest, src);
```

It copies characters from `src` (the **source**) into `dest` (the **destination**), one by one, until it has copied the zero byte. Then it stops.

Read that again. It stops when the **source** ends. It never asks how big the **destination** is. It cannot: all it is given is a pointer to the first box.

### What is a buffer overflow?

A **buffer overflow** is writing more bytes into a buffer than it has room for. The extra bytes do not vanish. They land in whatever memory comes next, and they destroy what was there.

```
   char name[16];
   strcpy(name, "Bartholomew Maximilian");      22 letters + the zero byte = 23 bytes

   index:  0                                 15   16  17  18  19  20  21  22
         +---+---+---+---+-- ... --+---+---+---+ +---+---+---+---+---+---+---+
         | B | a | r | t |         | M | a | x | | i | m | i | l | i | a | n | 0
         +---+---+---+---+-- ... --+---+---+---+ +---+---+---+---+---+---+---+
         |<---------- name: 16 bytes ---------->| |<-- NOT yours: 7 bytes --->|
                                                    whatever lived here is gone
```

Think of pouring a litre of water into a cup. The cup takes what it can hold. The rest goes all over the table and into whatever was sitting next to the cup.

### What really happens on your Mac

Here is the whole test program:

```c
#include <stdio.h>
#include <string.h>

int main(void)
{
    char name[16];
    strcpy(name, "Bartholomew Maximilian");
    printf("%s\n", name);
    return 0;
}
```

**First, the compiler warns you.** It can count: the buffer is 16 bytes and the literal is 23.

```
over.c:7:5: warning: 'strcpy' will always overflow; destination buffer has size 16, but the source string has length 23 (including NUL byte) [-Wfortify-source]
    7 |     strcpy(name, "Bartholomew Maximilian");
      |     ^
```

(The compiler prints a few more `note:` lines after this, about where `strcpy` is declared. They are left out here.)

**Then, if you run it anyway, macOS stops it.**

```
zsh: trace trap  ./over
```

The name was never printed. The copy function on a Mac is a careful version of `strcpy` that knows the size of this buffer, saw the copy was too big, and ended the program on the spot. A **trap** is the program being stopped at once by a built-in safety check.

That is the good case, and you should not count on it. The check only works when the compiler can see the buffer's size. And when the text comes from the keyboard instead of a literal, the compiler cannot warn you at all, because it cannot know what will be typed. In a second test, a line was read from the keyboard and copied into a 16-byte buffer with `strcpy`. It built with **no warning**. Given a line of 32 characters, it ended the same way:

```
zsh: trace trap  ./over2
```

A crash is the safe result. On a system without that check, the extra bytes would quietly overwrite other variables, and the program would carry on with damaged data. For decades, attackers have used exactly this mistake to take over programs: they send text that is longer than the buffer, on purpose.

> **Watch out:** never copy a string into a buffer without knowing, in numbers, that it fits. "It will be short enough" is not knowing.

### `strncpy`: a copy with a limit, and a trap of its own

**`strncpy`** takes a third value: the most bytes it may write.

```c
strncpy(dest, src, 16);
```

It never writes more than that many bytes, so it cannot overflow a 16-byte buffer. That fixes the overflow. But it has a sharp edge:

> **If the source has that many characters or more, `strncpy` fills every byte with letters and writes no zero byte.**

A string with no zero byte is the disaster from Part 1. Here is a real run:

```c
char secret[16] = "PASSWORD-1234";
char name[16];
strncpy(name, "Bartholomew Maximilian", 16);
printf("%s\n", name);
```

```
Bartholomew MaxiPASSWORD-1234
```

`name` got 16 letters, `Bartholomew Maxi`, and no stop sign. So `printf` kept walking, straight out of `name` and into the variable that happened to sit next to it in memory. The program printed a password that nobody asked it to print. (Which variable sits next to which is up to the compiler. Your Mac may print something different. That is what undefined behavior means.)

### The safe habit

Two lines, every time:

```c
void greeting_copy(char *dest, int size, const char *src)
{
    strncpy(dest, src, size - 1);
    dest[size - 1] = '\0';
}
```

| Line | What it does |
| ---- | ------------ |
| `strncpy(dest, src, size - 1);` | Copy **at most** `size - 1` characters. The last box is left alone. |
| `dest[size - 1] = '\0';` | Put a zero byte in the last box, no matter what. |

For a 16-byte buffer: at most 15 characters are copied into boxes 0 to 14, and box 15 always gets the zero byte.

```
   greeting_copy(name, 16, "Bartholomew Maximilian");

   index:  0   1   2   3   4   5   6   7   8   9  10  11  12  13  14   15
         +---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+----+
   name: | B | a | r | t | h | o | l | o | m | e | w |   | M | a | x | \0 |
         +---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+----+
         |<------------- 15 characters copied ------------------->|  ^
                                                                     |
                                                     always the zero byte
```

The name is **cut short**. Programmers say it is **truncated**. A cut-off name is a small flaw you can see on the screen. An overflow is a crash, or worse. Always take the cut.

| Function | Stops at the end of the buffer? | Always writes the zero byte? | Verdict |
| -------- | ------------------------------- | ---------------------------- | ------- |
| `strcpy(dest, src)` | **No** | Yes | Never use it on text you did not write yourself |
| `strncpy(dest, src, n)` | Yes | **No** | Only with the two-line habit |
| `greeting_copy(dest, size, src)` | Yes | Yes | Safe |

---

## Part 6: Building Text from Numbers

### The problem

Your game needs to show `Pieces: 2 / 3   Drones: 5` on the screen. The words are fixed. The numbers change as you play. Somebody has to turn the numbers 2, 3 and 5 into the characters `'2'`, `'3'` and `'5'` and put them in the right places in the text.

You already know a function that does exactly that: `printf`. It takes text with placeholders, fills the gaps, and sends the result to the screen.

### `snprintf`: `printf` into a buffer

**`snprintf`** does the same job as `printf`, but instead of sending the result to the screen, it writes it into a buffer of yours, as a string. It is in `<stdio.h>`.

```c
char line[48];
snprintf(line, 48, "Pieces: %d / %d   Drones: %d", 2, 3, 5);
```

```
   snprintf( line ,  48 ,  "Pieces: %d / %d   Drones: %d" ,  2, 3, 5 );
              |      |                  |                       |
              |      |                  |                       +-- the values for
              |      |                  |                           the placeholders
              |      |                  +-- the text with placeholders,
              |      |                      just like printf
              |      +-- the size of the buffer, in bytes
              +-- the buffer to write into
```

After that line, `line` holds the string `Pieces: 2 / 3   Drones: 5`, with a zero byte after it. Now it is a string like any other. You can print it, measure it, compare it, or, in a game, draw it on the screen.

The `n` in the name is the important part. `snprintf` is told the size of the buffer, and it makes two promises:

| Promise | What it means |
| ------- | ------------- |
| It never writes more than `size` bytes | No overflow, ever |
| It always writes the zero byte | The result is always a real string |

That makes `snprintf` the safest string function in this chapter. It has neither of the two problems from Part 5.

### What if the text does not fit?

It is cut short, and the zero byte is still written. Here the buffer is only 8 bytes, and the text `Score: 12345` needs 13:

```c
char small[8];
int wanted = snprintf(small, 8, "Score: %d", 12345);
printf("%s\n", small);
printf("wanted %d characters\n", wanted);
```

```
Score: 
wanted 12 characters
```

Seven characters fit (`Score:` and a space), and the eighth byte is the zero byte. The number did not make it. `snprintf` hands back how many characters the **whole** text would have needed, so you can check: if the answer is as big as the buffer or bigger, the text was cut.

### The old way: `sprintf`

There is an older function, **`sprintf`**, without the `n`. It takes no size. It is to `snprintf` what `strcpy` is to `greeting_copy`. Given the same 8-byte buffer and the same text, the compiler warned `'sprintf' will always overflow; destination buffer has size 8, but format string expands to at least 9`, and the program was stopped with `zsh: trace trap`. Do not use it. Use `snprintf` and pass the size.

### This is how a game builds its HUD

A **HUD** (short for "heads-up display") is the text and bars drawn over the game picture: your score, your health, what you carry. Every frame, the game takes the numbers it is keeping, builds a string from them, and draws the string. This week's function does the first half:

```c
void greeting_hud(char *line, int size, int have, int total, int drones)
{
    snprintf(line, size, "Pieces: %d / %d   Drones: %d", have, total, drones);
}
```

You will see the real thing, from the finished game, in Part 11. The text between its quotes is the same, letter for letter.

---

## Part 7: Characters Are Numbers

### What is ASCII?

A byte holds a number. So how does it hold the letter `A`? By agreement. Long ago, people agreed on a list that gives every character a number. The list is called **ASCII** (say "ASK-ee"), the American Standard Code for Information Interchange. Your Mac still uses it for plain English text.

The number for `A` is 65. When you write `'A'` in C, the compiler stores 65. They are the same thing. `'A'` is just a friendlier way to write 65.

Here are the parts of the list you will use:

| Characters | Numbers | Notes |
| ---------- | ------- | ----- |
| `'\0'` | 0 | The zero byte that ends a string |
| `'\n'` | 10 | New line |
| `' '` | 32 | The space is a character too |
| `'0'` to `'9'` | 48 to 57 | The digits, in order |
| `'A'` to `'Z'` | 65 to 90 | The capital letters, in order |
| `'a'` to `'z'` | 97 to 122 | The small letters, in order |

Do not learn the numbers by heart. Learn three facts about the **shape** of the list:

1. The digits are in order, side by side.
2. The capital letters are in order, side by side.
3. The small letters are in order, side by side, and each one is exactly **32** more than its capital.

### Math on letters

Because a `char` is a number, you can do math with it.

```c
char c = 'A';
printf("%c %d\n", c, c);
printf("%c %d\n", c + 1, c + 1);
```

```
A 65
B 66
```

`'A' + 1` is 66, and 66 is `'B'`. One step along the list is the next letter.

You can count through letters with a loop:

```c
for (char k = 'a'; k <= 'e'; k++) {
    printf("%c=%d ", k, k);
}
```

```
a=97 b=98 c=99 d=100 e=101 
```

And you can compare letters with `<` and `>`, because you are comparing their numbers. This is what `strcmp` does, and it is why `Zebra` came before `apple` in Part 4: `'Z'` is 90 and `'a'` is 97.

### Digits are characters too

The character `'7'` is not the number 7. It is the number 55. To turn a digit character into the number it shows, subtract `'0'`:

```c
printf("%d\n", '7' - '0');      /* prints 7 */
```

`'7'` is 55 and `'0'` is 48. 55 minus 48 is 7. This works for every digit, because the digits sit side by side in the list.

### Upper-casing by hand

To turn a small letter into its capital, you need its distance from `'a'`, and then the letter at that same distance from `'A'`.

```
   'y'  is  121                 'a'  is   97
   121 - 97  =  24              so 'y' is 24 steps after 'a'

   'A'  is   65
   65 + 24   =  89              and 89 is 'Y'
```

In C that is one line of math: `c - 'a' + 'A'`.

```c
char greeting_upper_char(char c)
{
    if (c >= 'a' && c <= 'z') return c - 'a' + 'A';
    return c;
}
```

The `if` matters. Only the 26 small letters may be changed. A space, a digit, a `!` or a letter that is already a capital must come back as it went in. Without the `if`, a space (32) would turn into the number 0, which is the zero byte, and your string would end early.

To upper-case a whole string, walk it to the zero byte and change each box in place:

```c
void greeting_upper(char *text)
{
    for (int i = 0; text[i] != '\0'; i++) {
        text[i] = greeting_upper_char(text[i]);
    }
}
```

Look at the parameter: `char *text`, with **no** `const`. This function changes the string, so it makes no promise. That means you may only hand it an array of your own. Hand it a literal and you get the bus error from Part 2.

| Parameter | The function will | You may pass |
| --------- | ----------------- | ------------ |
| `const char *text` | Only read the string | An array **or** a literal |
| `char *text` | Change the string | An array of your own **only** |

> **Look deeper:** the standard library has `toupper` and `tolower` in `<ctype.h>` that do this job for one character. You wrote your own so that you can see there is nothing in it but a subtraction and an addition.

---

## Part 8: Reading a Line of Input

So far every string in your programs was written by you, in the source code. Now the user gets to type one.

### What is `fgets`?

**`fgets`** reads one line of text and stores it in a buffer as a string. It is in `<stdio.h>`.

```c
char name[16];
fgets(name, 16, stdin);
```

| Argument | Meaning |
| -------- | ------- |
| `name` | The buffer to fill |
| `16` | The size of the buffer |
| `stdin` | Where to read from |

**`stdin`** is short for "standard input". It is the place a program reads from, and unless you say otherwise, that is the keyboard. (`printf` writes to its partner, **`stdout`**, "standard output", which is the Terminal window.)

When the program reaches `fgets`, it stops and waits. You type. Nothing happens until you press Return. Then `fgets` copies your line into the buffer.

`fgets` is safe in the way `snprintf` is safe. It is told the size. It reads **at most `size - 1` characters** and **always** adds the zero byte.

### `fgets` keeps the Return key

There is one surprise. When you press Return, you send a new-line character, `'\n'`. `fgets` stores it in the buffer along with your letters.

Here is a real run. The program reads a line, prints it between square brackets, and then prints its length. The line typed was `Kevin`:

```c
char name[16];
fgets(name, 16, stdin);
printf("[%s]\n", name);
printf("%zu\n", strlen(name));
```

```
[Kevin
]
6
```

The closing `]` is on a line of its own, and the length is 6, not 5. The sixth character is the `'\n'`.

```
   index:    0     1     2     3     4     5      6
          +-----+-----+-----+-----+-----+------+-----+
   name:  | 'K' | 'e' | 'v' | 'i' | 'n' | '\n' |  0  |
          +-----+-----+-----+-----+-----+------+-----+
                                           ^
                                           |
                              the Return key you pressed
```

A name with a new line stuck to its end would never match `"Kevin"` in `strcmp`, and it would break up any line you print it in. So you cut it off. Find the last character. If it is `'\n'`, put a zero byte over it:

```c
static void greeting_trim(char *text)
{
    int length = greeting_length(text);
    if (length > 0 && text[length - 1] == '\n') text[length - 1] = '\0';
}
```

Putting a zero byte in a box **ends the string at that box**. You do not "delete" a character. You move the stop sign one place to the left.

### What if the user types too much?

`fgets` takes what fits and leaves the rest. With a 16-byte buffer and the line `Bartholomew Maximilian`:

```
[Bartholomew Max]
15
```

Fifteen characters, then the zero byte. No overflow. (There is no `'\n'` in the buffer this time, because the Return key was beyond the part that fit. That is why `greeting_trim` checks before it cuts.)

The letters that did not fit are not thrown away. They wait, and the **next** read gets them. In a program with only one question, as this week's is, you will never notice. When you write a program that asks two questions, remember it.

### What if there is nothing to read?

`fgets` hands back a pointer. If it read a line, the pointer is your buffer. If there was nothing to read at all, it hands back **`NULL`**: a special pointer value that means "points at nothing". That happens when the input has ended, for example when you press Control-D at an empty prompt.

In that case `fgets` does not touch your buffer, so the buffer still holds junk. A careful program checks, and makes the buffer an empty string itself:

```c
if (fgets(name, size, stdin) == NULL) name[0] = '\0';
```

A zero byte in box 0 is a string of length zero: the **empty string**, written `""`.

---

## Part 9: The Code of This Week

This week's program is called `greeting`. It runs seven short demos, one for each idea in Parts 1 to 8, and it ends by asking your name. It is made of three C files and two build files.

| File | What is in it |
| ---- | ------------- |
| `greeting.h` | The declarations: the list of what the `greeting` module can do |
| `greeting.c` | The definitions: the bodies of those functions |
| `main.c` | The start of the program, and the seven demos that call the `greeting` functions |
| `Makefile` | The recipe that `make` follows to build the program |
| `build.sh` | A script that builds the same program without `make` |

Type each file into the `WEEK009` folder. This is the longest program so far. Take it one file at a time.

### `greeting.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: greeting.h
 * Desc: The list of string functions that other files may call.
 * Created: 2026-12-30
 */

#ifndef GREETING_H
#define GREETING_H

/** How many bytes a name may use, counting the zero byte at its end. */
#define GREETING_NAME_SIZE 16

/** How many bytes a line of game text may use, counting the zero byte. */
#define GREETING_LINE_SIZE 48

/**
 * @brief Count the characters in a string by walking it to its zero byte.
 * @param text The string to measure.
 * @return How many characters come before the zero byte.
 */
int greeting_length(const char *text);

/**
 * @brief Say whether two strings hold the same characters.
 * @param a The first string.
 * @param b The second string.
 * @return One if the two strings match, zero if they do not.
 */
int greeting_same(const char *a, const char *b);

/**
 * @brief Copy a string into a buffer without ever writing past its end.
 * @param dest The buffer to copy into.
 * @param size How many bytes the buffer holds.
 * @param src The string to copy from.
 * @return Nothing.
 */
void greeting_copy(char *dest, int size, const char *src);

/**
 * @brief Turn one small letter into its capital letter.
 * @param c The character to change.
 * @return The capital letter, or the same character if it was not a small letter.
 */
char greeting_upper_char(char c);

/**
 * @brief Turn every small letter of a string into a capital letter.
 * @param text The string to change in place.
 * @return Nothing.
 */
void greeting_upper(char *text);

/**
 * @brief Print every byte of a string as a character and as a number.
 * @param text The string to show, zero byte included.
 * @return Nothing.
 */
void greeting_bytes(const char *text);

/**
 * @brief Build the game's status line from three numbers.
 * @param line The buffer to build the text in.
 * @param size How many bytes the buffer holds.
 * @param have How many pieces the player has picked up.
 * @param total How many pieces there are in the level.
 * @param drones How many drones are still flying.
 * @return Nothing.
 */
void greeting_hud(char *line, int size, int have, int total, int drones);

/**
 * @brief Ask for a name and read one line that the user types.
 * @param name The buffer to put the name in.
 * @param size How many bytes the buffer holds.
 * @return Nothing.
 */
void greeting_ask(char *name, int size);

/**
 * @brief Print a greeting for one name.
 * @param name The name to greet.
 * @return Nothing.
 */
void greeting_hello(const char *name);

#endif /* GREETING_H */
```

### Breaking Down the Code: `greeting.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: greeting.h
 * Desc: The list of string functions that other files may call.
 * Created: 2026-12-30
 */

```

The file header, as on every file in this book. It is a comment, so the compiler skips it. It says who wrote the file and what the file is for.

```c
#ifndef GREETING_H
#define GREETING_H
```

The top of the include guard from Week 3. The first time this header is pasted into a `.c` file, `GREETING_H` is not defined, so the text is used and the name gets defined. Any later paste into the same file is skipped. Without the guard, including the header twice would repeat everything in it.

```c
/** How many bytes a name may use, counting the zero byte at its end. */
#define GREETING_NAME_SIZE 16
```

A named constant for the size of a name buffer. The comment says the most important thing about it: the 16 **includes** the zero byte, so a name can have at most 15 characters. Every buffer for a name in this program is made with this constant, and the same constant is passed to every function that fills one. If the two numbers ever disagreed, you would have an overflow. With one name for both, they cannot disagree.

```c
/** How many bytes a line of game text may use, counting the zero byte. */
#define GREETING_LINE_SIZE 48
```

A second constant, for the bigger buffer that holds a whole line of HUD text. The longest line this program builds is 25 characters, so 48 leaves plenty of spare room.

```c
/**
 * @brief Count the characters in a string by walking it to its zero byte.
 * @param text The string to measure.
 * @return How many characters come before the zero byte.
 */
int greeting_length(const char *text);
```

The declaration of `greeting_length`. It takes a string and hands back an `int`. The `const` says it will only read the string. Its Doxygen comment sits here in the header, next to the declaration, because the header is what a reader opens first.

```c
/**
 * @brief Say whether two strings hold the same characters.
 * @param a The first string.
 * @param b The second string.
 * @return One if the two strings match, zero if they do not.
 */
int greeting_same(const char *a, const char *b);
```

The declaration of `greeting_same`. Two strings in, both read-only. The `@return` line spells out which answer means "yes", so that nobody has to guess.

```c
/**
 * @brief Copy a string into a buffer without ever writing past its end.
 * @param dest The buffer to copy into.
 * @param size How many bytes the buffer holds.
 * @param src The string to copy from.
 * @return Nothing.
 */
void greeting_copy(char *dest, int size, const char *src);
```

The declaration of `greeting_copy`. Look at the two pointers. `dest` is a plain `char *`, because the function writes into it. `src` is a `const char *`, because the function only reads it. Between them sits `size`: the function cannot find out how big `dest` is, so the caller must say.

```c
/**
 * @brief Turn one small letter into its capital letter.
 * @param c The character to change.
 * @return The capital letter, or the same character if it was not a small letter.
 */
char greeting_upper_char(char c);
```

The declaration of `greeting_upper_char`. This is the first function in the book that takes a `char` and hands back a `char`. One character in, one character out.

```c
/**
 * @brief Turn every small letter of a string into a capital letter.
 * @param text The string to change in place.
 * @return Nothing.
 */
void greeting_upper(char *text);
```

The declaration of `greeting_upper`. No `const` on `text`: the function changes the caller's string. "In place" means it changes the bytes where they are, and makes no copy.

```c
/**
 * @brief Print every byte of a string as a character and as a number.
 * @param text The string to show, zero byte included.
 * @return Nothing.
 */
void greeting_bytes(const char *text);
```

The declaration of `greeting_bytes`, the function that lets you see a string the way the computer does.

```c
/**
 * @brief Build the game's status line from three numbers.
 * @param line The buffer to build the text in.
 * @param size How many bytes the buffer holds.
 * @param have How many pieces the player has picked up.
 * @param total How many pieces there are in the level.
 * @param drones How many drones are still flying.
 * @return Nothing.
 */
void greeting_hud(char *line, int size, int have, int total, int drones);
```

The declaration of `greeting_hud`. Five parameters: a buffer, its size, and the three numbers to put in the text. Five `@param` lines, one for each.

```c
/**
 * @brief Ask for a name and read one line that the user types.
 * @param name The buffer to put the name in.
 * @param size How many bytes the buffer holds.
 * @return Nothing.
 */
void greeting_ask(char *name, int size);
```

The declaration of `greeting_ask`. Again a buffer and its size travel together.

```c
/**
 * @brief Print a greeting for one name.
 * @param name The name to greet.
 * @return Nothing.
 */
void greeting_hello(const char *name);
```

The declaration of `greeting_hello`. You wrote a function just like it in Week 3. Back then `const char *` was a phrase to take on trust. Now you can read every word of it.

```c
#endif /* GREETING_H */
```

The end of the include guard. It closes the `#ifndef` at the top.

Notice a pattern in the whole header. Every function that **writes** a string takes `char *` and, if it could write past the end, a `size`. Every function that only **reads** a string takes `const char *`. You can tell what a function will do to your string from its declaration alone.

### `greeting.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: greeting.c
 * Desc: The bodies of the string functions listed in greeting.h.
 * Created: 2026-12-30
 */

#include "greeting.h"

#include <stdio.h>
#include <string.h>

/**
 * @brief Cut the new-line character off the end of a string, if there is one.
 * @param text The string to trim in place.
 * @return Nothing.
 */
static void greeting_trim(char *text)
{
    int length = greeting_length(text);
    if (length > 0 && text[length - 1] == '\n') text[length - 1] = '\0';
}

int greeting_length(const char *text)
{
    int count = 0;
    while (text[count] != '\0') {
        count++;
    }
    return count;
}

int greeting_same(const char *a, const char *b)
{
    return strcmp(a, b) == 0;
}

void greeting_copy(char *dest, int size, const char *src)
{
    strncpy(dest, src, size - 1);
    dest[size - 1] = '\0';
}

char greeting_upper_char(char c)
{
    if (c >= 'a' && c <= 'z') return c - 'a' + 'A';
    return c;
}

void greeting_upper(char *text)
{
    for (int i = 0; text[i] != '\0'; i++) {
        text[i] = greeting_upper_char(text[i]);
    }
}

void greeting_bytes(const char *text)
{
    int length = greeting_length(text);
    for (int i = 0; i < length; i++) {
        printf("  [%d] '%c' = %d\n", i, text[i], text[i]);
    }
    printf("  [%d] '\\0' = %d\n", length, text[length]);
}

void greeting_hud(char *line, int size, int have, int total, int drones)
{
    snprintf(line, size, "Pieces: %d / %d   Drones: %d", have, total, drones);
}

void greeting_ask(char *name, int size)
{
    printf("What is your name? ");
    if (fgets(name, size, stdin) == NULL) name[0] = '\0';
    greeting_trim(name);
}

void greeting_hello(const char *name)
{
    printf("Hello, %s! Welcome to C.\n", name);
}
```

### Breaking Down the Code: `greeting.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: greeting.c
 * Desc: The bodies of the string functions listed in greeting.h.
 * Created: 2026-12-30
 */

```

The file header, with this file's own name and purpose.

```c
#include "greeting.h"
```

Paste in this module's own header, first, as always. It brings in the two size constants, and it lets the compiler check each body below against its declaration.

```c
#include <stdio.h>
#include <string.h>
```

Two system headers, after a blank line. `<stdio.h>` declares `printf`, `snprintf`, `fgets` and `stdin`. `<string.h>` is new this week: it declares `strcmp` and `strncpy`. Without it, those two calls would be "call to undeclared function" errors.

```c
/**
 * @brief Cut the new-line character off the end of a string, if there is one.
 * @param text The string to trim in place.
 * @return Nothing.
 */
static void greeting_trim(char *text)
{
```

A helper function. The word **`static`** in front of a function means "this function is private to this file". No other file can call it, and it is not listed in the header. Because it has no declaration in the header, its Doxygen comment sits right here, above its body. It is written at the top of the file so that the compiler has seen it before `greeting_ask` calls it.

```c
    int length = greeting_length(text);
```

Measure the string. This calls a function that is defined further down the file. That is fine: the header at the top has already declared `greeting_length`.

```c
    if (length > 0 && text[length - 1] == '\n') text[length - 1] = '\0';
}
```

The last character of a string of length `length` is in box `length - 1`. If that character is a new line, put a zero byte over it. The string is now one character shorter.

The test has two halves joined by `&&` ("and"). The first half, `length > 0`, guards the second. For an empty string, `length - 1` would be `-1`, and `text[-1]` is a box **before** the start of the array, which is not yours to read. C checks the left side of `&&` first, and if it is false it never looks at the right side. So an empty string is never touched.

```c
int greeting_length(const char *text)
{
    int count = 0;
```

The definition of `greeting_length`. `count` starts at zero. It is both the index of the box to look at and the number of characters counted so far.

```c
    while (text[count] != '\0') {
        count++;
    }
```

The walk. Look at the box at index `count`. If it is not the zero byte, add one to `count` and look again. `text[count]` uses a pointer with square brackets, just as if it were an array. That is the idea from Week 8: a pointer to the first box can reach every box after it.

```c
    return count;
}
```

When the loop ends, `count` is the index of the zero byte, which is the number of characters before it. Hand that back.

```c
int greeting_same(const char *a, const char *b)
{
    return strcmp(a, b) == 0;
}
```

The definition of `greeting_same`. `strcmp` hands back zero when the strings match. `== 0` turns that into a yes-or-no answer: the whole expression is 1 when `strcmp` gave zero, and 0 when it gave anything else. The backwards zero is handled in this one place, once.

```c
void greeting_copy(char *dest, int size, const char *src)
{
    strncpy(dest, src, size - 1);
```

The first line of the safe habit. Copy at most `size - 1` characters from `src` into `dest`. If `src` is shorter than that, `strncpy` copies all of it and fills the rest of those `size - 1` boxes with zero bytes. If `src` is longer, `strncpy` stops when its limit is reached and writes no zero byte at all.

```c
    dest[size - 1] = '\0';
}
```

The second line of the safe habit. The last box of the buffer gets a zero byte, whatever `strncpy` did. Without this line, a long source would leave `dest` with no end, and the next `printf` would run off into other memory, as it did in Part 5.

```c
char greeting_upper_char(char c)
{
    if (c >= 'a' && c <= 'z') return c - 'a' + 'A';
```

The definition of `greeting_upper_char`. The test asks: is `c` at or after `'a'` **and** at or before `'z'`? That is true for the 26 small letters and nothing else. If so, work out how far `c` is from `'a'`, add that to `'A'`, and hand the result back at once.

```c
    return c;
}
```

Reached only when the `if` was false. Hand the character back unchanged.

```c
void greeting_upper(char *text)
{
    for (int i = 0; text[i] != '\0'; i++) {
```

The definition of `greeting_upper`. A `for` loop that walks the string. It starts `i` at 0, keeps going while the box at `i` is not the zero byte, and adds one to `i` after each turn. This is the same walk as in `greeting_length`, written as a `for`.

```c
        text[i] = greeting_upper_char(text[i]);
    }
}
```

Read the box, hand the character to `greeting_upper_char`, and store what comes back in the same box. This line **writes** to `text[i]`, which is why the parameter has no `const`.

```c
void greeting_bytes(const char *text)
{
    int length = greeting_length(text);
```

The definition of `greeting_bytes`. First measure the string, and keep the answer in a variable so that the loop does not have to count it again each time round.

```c
    for (int i = 0; i < length; i++) {
        printf("  [%d] '%c' = %d\n", i, text[i], text[i]);
    }
```

One line of output for each character. The same box, `text[i]`, is passed twice: `%c` prints it as a character and `%d` prints it as a number. `%d` with `i` prints the index. The single quotes inside the text are ordinary characters and are printed as they are.

```c
    printf("  [%d] '\\0' = %d\n", length, text[length]);
}
```

One more line, for the box the loop did not print: the zero byte itself, at index `length`. It cannot be printed with `%c`, because it has no shape to show. So the text spells it out. The **two** backslashes are needed because one backslash inside a string literal starts a special code, such as `\n`. To print a real backslash you write `\\`. The `%d` prints the value of the box, which is 0.

```c
void greeting_hud(char *line, int size, int have, int total, int drones)
{
    snprintf(line, size, "Pieces: %d / %d   Drones: %d", have, total, drones);
}
```

The definition of `greeting_hud`. One call to `snprintf`. It writes into `line`, never more than `size` bytes, and fills the three `%d` gaps with `have`, `total` and `drones`, in that order. This function prints nothing. It only builds the string. Printing it is the caller's job.

```c
void greeting_ask(char *name, int size)
{
    printf("What is your name? ");
```

The definition of `greeting_ask`. Print the question. There is no `\n` at the end of the text, on purpose, so that what you type appears on the same line as the question.

```c
    if (fgets(name, size, stdin) == NULL) name[0] = '\0';
```

Wait for a line from the keyboard and store at most `size - 1` characters of it in `name`. If `fgets` hands back `NULL`, there was nothing to read, and `name` has not been filled in. In that case make it an empty string by putting the zero byte in box 0. Without this check, the program would go on to use a buffer full of junk.

```c
    greeting_trim(name);
}
```

Cut off the `'\n'` that `fgets` stored when you pressed Return.

```c
void greeting_hello(const char *name)
{
    printf("Hello, %s! Welcome to C.\n", name);
}
```

The definition of `greeting_hello`. `%s` walks `name` and prints characters until the zero byte. You now know every step of what that one placeholder does.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: seven short demos of strings and text.
 * Created: 2026-12-30
 */

#include "greeting.h"

#include <stdio.h>
#include <string.h>

/**
 * @brief Show a string as the row of bytes it really is, and measure it twice.
 * @return Nothing.
 */
static void main_bytes(void)
{
    char name[GREETING_NAME_SIZE] = "Ada";
    printf("== A string is bytes ==\n");
    printf("Text: %s\n", name);
    greeting_bytes(name);
    printf("Length by hand: %d\n", greeting_length(name));
    printf("Length by strlen: %zu\n", strlen(name));
}

/**
 * @brief Show a pointer to a string literal next to an array you may change.
 * @return Nothing.
 */
static void main_kinds(void)
{
    const char *title = "C From Zero";
    char name[GREETING_NAME_SIZE] = "ada";
    name[0] = 'A';
    printf("== Two kinds of string ==\n");
    printf("Pointer to a literal: %s\n", title);
    printf("Array you may change: %s\n", name);
}

/**
 * @brief Compare strings the right way, with strcmp.
 * @return Nothing.
 */
static void main_compare(void)
{
    char typed[GREETING_NAME_SIZE] = "open";
    printf("== Comparing ==\n");
    printf("open and open the same? %d\n", greeting_same(typed, "open"));
    printf("open and Open the same? %d\n", greeting_same(typed, "Open"));
    printf("strcmp of apple and banana: %d\n", strcmp("apple", "banana"));
}

/**
 * @brief Copy a short name and a too-long name into the same small buffer.
 * @return Nothing.
 */
static void main_copy(void)
{
    char name[GREETING_NAME_SIZE];
    printf("== Copying safely ==\n");
    greeting_copy(name, GREETING_NAME_SIZE, "Grace");
    printf("Short name: %s\n", name);
    greeting_copy(name, GREETING_NAME_SIZE, "Bartholomew Maximilian");
    printf("Long name:  %s (%d kept)\n", name, greeting_length(name));
}

/**
 * @brief Build the game's status line twice, from two sets of numbers.
 * @return Nothing.
 */
static void main_hud(void)
{
    char line[GREETING_LINE_SIZE];
    printf("== Building text from numbers ==\n");
    greeting_hud(line, GREETING_LINE_SIZE, 0, 3, 8);
    printf("%s\n", line);
    greeting_hud(line, GREETING_LINE_SIZE, 2, 3, 5);
    printf("%s\n", line);
}

/**
 * @brief Do math on letters, and turn a message into capitals.
 * @return Nothing.
 */
static void main_letters(void)
{
    char shout[GREETING_NAME_SIZE] = "you win";
    printf("== Letters are numbers ==\n");
    printf("'A' is %d, and 'A' + 1 is '%c'\n", 'A', 'A' + 1);
    printf("'a' - 'A' is %d\n", 'a' - 'A');
    greeting_upper(shout);
    printf("Shouted: %s\n", shout);
}

/**
 * @brief Read a name from the keyboard and greet it.
 * @return Nothing.
 */
static void main_ask(void)
{
    char name[GREETING_NAME_SIZE];
    printf("== Reading a line ==\n");
    greeting_ask(name, GREETING_NAME_SIZE);
    greeting_hello(name);
}

/**
 * @brief Program entry point. Runs the seven demos in order.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_bytes();
    main_kinds();
    main_compare();
    main_copy();
    main_hud();
    main_letters();
    main_ask();
    return 0;
}
```

### Breaking Down the Code: `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: main.c
 * Desc: The program's start: seven short demos of strings and text.
 * Created: 2026-12-30
 */

```

The file header for `main.c`.

```c
#include "greeting.h"

#include <stdio.h>
#include <string.h>
```

Your own header first, then the system headers. `main.c` calls `printf` itself this week, so it needs `<stdio.h>`. It calls `strlen` and `strcmp` directly, so it needs `<string.h>` too.

Every function in this file except `main` is `static`: private to `main.c`. They are named `main_...` because of the `module_action` rule. Each one has its Doxygen comment right above it, because none of them is in a header. And each one is written **above** `main`, so the compiler has seen it before `main` calls it.

```c
/**
 * @brief Show a string as the row of bytes it really is, and measure it twice.
 * @return Nothing.
 */
static void main_bytes(void)
{
    char name[GREETING_NAME_SIZE] = "Ada";
```

The first demo. Make an array of 16 `char` and copy the four bytes of `"Ada"` into the front of it. C fills the other twelve boxes with zero bytes.

```c
    printf("== A string is bytes ==\n");
    printf("Text: %s\n", name);
```

Print a title for this demo, then print the string the normal way with `%s`.

```c
    greeting_bytes(name);
```

Print the same string one byte at a time. The array `name` is passed to a function, so what the function gets is a pointer to box 0.

```c
    printf("Length by hand: %d\n", greeting_length(name));
    printf("Length by strlen: %zu\n", strlen(name));
}
```

Measure the string twice: once with the loop you wrote, and once with the library's function. The first uses `%d`, because `greeting_length` hands back an `int`. The second uses `%zu`, because `strlen` hands back a `size_t`. Use the wrong placeholder and the compiler warns you.

```c
/**
 * @brief Show a pointer to a string literal next to an array you may change.
 * @return Nothing.
 */
static void main_kinds(void)
{
    const char *title = "C From Zero";
```

The second demo. `title` is a pointer. It holds the address of the literal, which lives inside the program. No characters are copied.

```c
    char name[GREETING_NAME_SIZE] = "ada";
    name[0] = 'A';
```

`name` is an array of your own, filled with a copy of `"ada"`. The next line changes box 0 from `'a'` to `'A'`. That is allowed, because the bytes are yours. The same line with `title` instead of `name` would not build.

```c
    printf("== Two kinds of string ==\n");
    printf("Pointer to a literal: %s\n", title);
    printf("Array you may change: %s\n", name);
}
```

Print both. `%s` does not care which kind of string it is given. Both are a pointer to a first character, followed by more characters and a zero byte.

```c
/**
 * @brief Compare strings the right way, with strcmp.
 * @return Nothing.
 */
static void main_compare(void)
{
    char typed[GREETING_NAME_SIZE] = "open";
    printf("== Comparing ==\n");
```

The third demo. `typed` stands in for a word the player might type.

```c
    printf("open and open the same? %d\n", greeting_same(typed, "open"));
    printf("open and Open the same? %d\n", greeting_same(typed, "Open"));
```

Compare the array with two literals. The first has the same letters. The second differs in one letter: a capital `O`. `greeting_same` hands back 1 or 0, and `%d` prints it.

```c
    printf("strcmp of apple and banana: %d\n", strcmp("apple", "banana"));
}
```

Call `strcmp` directly and print the raw number it hands back, so that you can see it is not just 0 or 1.

```c
/**
 * @brief Copy a short name and a too-long name into the same small buffer.
 * @return Nothing.
 */
static void main_copy(void)
{
    char name[GREETING_NAME_SIZE];
    printf("== Copying safely ==\n");
```

The fourth demo. This time `name` is made with **no** starting value. It is an empty buffer, and until something is copied in, its 16 bytes hold junk.

```c
    greeting_copy(name, GREETING_NAME_SIZE, "Grace");
    printf("Short name: %s\n", name);
```

Copy a 5-letter name into the 16-byte buffer and print it. The buffer and its size are passed together, and the size is the same constant the buffer was made with.

```c
    greeting_copy(name, GREETING_NAME_SIZE, "Bartholomew Maximilian");
    printf("Long name:  %s (%d kept)\n", name, greeting_length(name));
}
```

Copy a 22-letter name into the same buffer. It does not fit, so `greeting_copy` cuts it. The `printf` shows what was kept and how many characters that is. The new string goes right over the old one. The zero byte marks the end, so nothing of `Grace` shows through.

```c
/**
 * @brief Build the game's status line twice, from two sets of numbers.
 * @return Nothing.
 */
static void main_hud(void)
{
    char line[GREETING_LINE_SIZE];
    printf("== Building text from numbers ==\n");
```

The fifth demo. `line` is a 48-byte buffer for a line of HUD text.

```c
    greeting_hud(line, GREETING_LINE_SIZE, 0, 3, 8);
    printf("%s\n", line);
```

Build the line for the start of the game: 0 pieces out of 3, and 8 drones. Then print it. Building and printing are two separate steps, done by two separate functions.

```c
    greeting_hud(line, GREETING_LINE_SIZE, 2, 3, 5);
    printf("%s\n", line);
}
```

Build it again with new numbers, into the same buffer, and print it again. In a game this happens sixty times a second, with whatever the numbers are at that moment.

```c
/**
 * @brief Do math on letters, and turn a message into capitals.
 * @return Nothing.
 */
static void main_letters(void)
{
    char shout[GREETING_NAME_SIZE] = "you win";
    printf("== Letters are numbers ==\n");
```

The sixth demo. `shout` is an array, not a pointer to a literal, because it is about to be changed.

```c
    printf("'A' is %d, and 'A' + 1 is '%c'\n", 'A', 'A' + 1);
    printf("'a' - 'A' is %d\n", 'a' - 'A');
```

Print the letter `A` as a number with `%d`. Print `'A' + 1` as a character with `%c`. Then print the distance between a small letter and its capital.

```c
    greeting_upper(shout);
    printf("Shouted: %s\n", shout);
}
```

Turn every small letter of `shout` into a capital, in place, and print the result. The space in the middle is not a small letter, so it is left alone.

```c
/**
 * @brief Read a name from the keyboard and greet it.
 * @return Nothing.
 */
static void main_ask(void)
{
    char name[GREETING_NAME_SIZE];
    printf("== Reading a line ==\n");
```

The seventh demo. An empty 16-byte buffer for the name you will type.

```c
    greeting_ask(name, GREETING_NAME_SIZE);
    greeting_hello(name);
}
```

Ask for a name and store it in the buffer. Then greet it. The text that `greeting_hello` prints was not in the source code. It came from the keyboard while the program was running.

```c
/**
 * @brief Program entry point. Runs the seven demos in order.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_bytes();
    main_kinds();
    main_compare();
    main_copy();
    main_hud();
    main_letters();
    main_ask();
    return 0;
}
```

`main` itself. Seven calls and a `return`: exactly eight lines, the most the house rule allows. It reads like a table of contents for the chapter. `return 0;` tells macOS the program ended well.

> **Look deeper:** if all seven demos were written out inside `main`, it would be more than forty lines long, and three different variables would all want the name `name`. Split up, each demo has its own small function and its own private `name`. That is scope from Week 3, doing its job.

### `Makefile`

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# make        builds the greeting program with Clang.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := greeting

# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra

# Every C file of the program, and the header they share
SOURCES := main.c greeting.c
HEADERS := greeting.h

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

The banner. Lines that start with `#` are comments. It says what the file is and the two ways to use it.

```makefile
# The program of this week
PROGRAM := greeting
```

A Makefile variable that holds the name of the program to build. Later lines use it as `$(PROGRAM)`.

```makefile
# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra
```

The compiler to run, and its options: the C17 rules, with the warnings turned on. The warnings earned their keep this week. The `strcpy` overflow and the `a == b` mistake were both caught by a warning.

```makefile
# Every C file of the program, and the header they share
SOURCES := main.c greeting.c
HEADERS := greeting.h
```

Every `.c` file of the program, and the header.

```makefile
# Build the program by default
all: $(PROGRAM)
```

The first rule in the file, so it is the one that runs when you type `make`. It says: to make `all`, make `greeting`.

```makefile
# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@
```

The rule that does the work. The first line says `greeting` depends on the two `.c` files and the header: if any of them is newer than the program, rebuild. The second line, which must start with a Tab, is the command. `$@` stands for the target, `greeting`. With the variables filled in, it is:

```
cc -std=c17 -Wall -Wextra main.c greeting.c -o greeting
```

You may wonder where `strlen` and `fgets` come from, since no file of yours defines them. Their bodies live in the **C standard library**, a collection of ready-made functions that comes with your Mac. The linker adds it to every C program without being asked.

```makefile
# Remove the program that was built
clean:
	rm -f $(PROGRAM)
```

The rule for `make clean`: delete the built program. `-f` means "do not complain if it is not there."

```makefile
# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

Tell `make` that `all` and `clean` are the names of jobs, not of files.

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
# Clang compiles main.c and greeting.c and links them into one
# program called greeting that you can run. This does the same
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
PROGRAM="greeting"
SOURCES="main.c greeting.c"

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

Run this script with `bash`, the shell.

```bash
# =============================================================
# FILE: build.sh
# ...
# =============================================================
```

The banner, the same shape as the Makefile's.

```bash
# Stop at the first failed command
set -euo pipefail
```

Three safety switches. `-e` stops the script when a command fails. `-u` stops it when it uses a variable that was never set. `-o pipefail` makes a chain of commands count as failed if any part fails. Without this line, the script would print "Built" even after a compile error.

```bash
# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="greeting"
SOURCES="main.c greeting.c"
```

Three shell variables. Look at them with this week's eyes: they are strings. `HERE` is worked out from `$0`, the path of the script itself, so it always holds the folder the script lives in. `PROGRAM` and `SOURCES` mean the same as in the Makefile.

```bash
# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"
```

Move into the week's folder, then run the same compile-and-link command. `$SOURCES` has no quotes on purpose, so that the shell splits it into two words: `main.c` and `greeting.c`.

```bash
# Say that the build worked
echo "Built: $PROGRAM"
```

Print one line to say it worked. Because of `set -e`, this line is reached only if the compile succeeded.

---

## Part 10: Build and Run It

### Step 1: Go to the folder

Open Terminal and move into the week's folder:

```
cd WEEK009
```

### Step 2: Build

```
make
```

```
cc -std=c17 -Wall -Wextra main.c greeting.c -o greeting
```

No warnings and no errors. If you see any, compare your files with the listings in Part 9, character by character. This week the usual slips are single quotes where double quotes belong (or the other way round), and a missing `#include <string.h>`.

### Step 3: Predict, then run

> **Stop and predict:** write your answers down before you run it.
> 1. `greeting_bytes` prints one line for each byte of `"Ada"`, zero byte included. How many lines is that?
> 2. `"open"` and `"Open"`: the same, or not?
> 3. A name buffer holds 16 bytes. How many letters of `Bartholomew Maximilian` will be kept?
> 4. What is `'a' - 'A'`?

```
./greeting
```

The program prints everything up to the question and then waits for you:

```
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
What is your name? 
```

Type a name and press Return. Here the name typed was `Kevin`:

```
What is your name? Kevin
Hello, Kevin! Welcome to C.
```

### Step 4: Check your predictions

| Question | Answer | Why |
| -------- | ------ | --- |
| Lines from `greeting_bytes` | **4** | Three letters, and the zero byte in box 3 |
| `open` and `Open` | **Not the same** (`0`) | `'o'` is 111 and `'O'` is 79. `strcmp` is exact. |
| Letters kept | **15** | 16 bytes, minus one for the zero byte: `Bartholomew Max` |
| `'a' - 'A'` | **32** | 97 minus 65. The same gap for every letter. |

Now read the output again, one demo at a time.

**A string is bytes.** `'A' = 65`, `'d' = 100`, `'a' = 97`, and then `'\0' = 0`. The capital `A` and the small `a` are two different numbers, 32 apart. The two lengths agree: your loop and the library's `strlen` both say 3.

**Two kinds of string.** The array was made as `"ada"` and printed as `Ada`. One byte was changed after the array was made.

**Comparing.** `1` for a match and `0` for no match. `strcmp` on `apple` and `banana` gave `-1`, a negative number, because `apple` comes first.

**Copying safely.** `Grace` fit. `Bartholomew Maximilian` was cut to 15 characters. The program did not crash, did not print junk, and did not print a password.

**Building text from numbers.** The same function built two different lines from two sets of numbers.

**Letters are numbers.** `'A' + 1` is `'B'`. `you win` became `YOU WIN`, and the space stayed a space.

### Step 5: Try to break the last demo

Run it again and type a name that is too long: `Bartholomew Maximilian`.

> **Stop and predict:** the buffer is 16 bytes. What will the greeting say?

```
What is your name? Bartholomew Maximilian
Hello, Bartholomew Max! Welcome to C.
```

`fgets` took 15 characters and stopped. No overflow. Compare that with the `strcpy` test in Part 5, which was killed by macOS for the same input.

Run it once more. At the question, press Control-D instead of typing. Control-D on an empty line tells the program "the input has ended."

```
What is your name? Hello, ! Welcome to C.
```

`fgets` handed back `NULL`, the program made `name` an empty string, and `%s` printed nothing between the space and the `!`. An empty name is not pretty, but the program stayed in control.

> **Try it:** you can feed the answer in from the command line, without typing. `echo Ada | ./greeting` sends the text `Ada` and a new line to the program's standard input. This is a handy way to test a program that asks questions.

### Step 6: The other way to build

```
./build.sh
```

```
Built: greeting
```

### Step 7: Clean up

```
make clean
```

```
rm -f greeting
```

---

## Part 11: Watch It Run: Strings in the Finished Game

This is the last week before the game begins. So look at where you are going. Here is one frame of the finished game, the one in the `engine` folder.

![The finished game. White text in the top left corner reads "Pieces: 0 / 3   Drones: 8", with a grey line of help text below it, then a partly empty health bar and the text "Score: 0". A red drone hovers close in front of the player in a room with a checkered floor.](img/WEEK009-FIG01.png)

**Figure 1.** A frame from the finished game. A drone is close and the player has been hurt.

Look at the top left corner of the picture. Everything written there is a string.

| On the screen | What kind of string it is |
| ------------- | ------------------------- |
| `Pieces: 0 / 3   Drones: 8` | **Built** every frame from three numbers |
| `Mouse aim, WASD move, click to shoot, E for doors/exit` | A string **literal**. It never changes. |
| `Score: 0` | **Built** every frame from one number |

The red bar between them is not text. It is a rectangle, and its width comes from the player's health. In this frame the player has been hit, so the bar is short.

Now read the code that drew those words. You have not learned how to open a window or draw yet. That starts next week. But you can already read the strings.

### The HUD text: `game_hud_play`

This is from `engine/game.c`:

```c
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    int left = drones_alive(game->drones, game->drone_count);
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
}
```

The first two lines get two numbers: how many pieces the player has, and how many drones are still alive. (The `->` reaches a field of a struct through a pointer. `game->items` is the `items` field of the struct that `game` points at.)

The third line holds two calls, one inside the other. Read it from the inside out.

**`TextFormat`** is a function from raylib, the library you will meet next week. It is a `printf`-style string builder. It takes text with placeholders and the values to fill them with, builds the finished string, and hands back a `const char *` that points at it. It does the job your `greeting_hud` does. The one difference is that `TextFormat` keeps the buffer inside raylib, so you do not have to make one.

Look at the text between the quotes: `"Pieces: %d / %d   Drones: %d"`. It is the same text you typed into `greeting_hud` this week, letter for letter. And look at Figure 1: `Pieces: 0 / 3   Drones: 8`. Those are the same numbers you passed in `main_hud`. Your program this week printed the game's HUD line. It only lacked a window to draw it in.

**`DrawText`** is raylib's function for putting a string on the screen. Here is its declaration, from raylib's header:

```c
void DrawText(const char *text, int posX, int posY, int fontSize, Color color);
```

Its first parameter is a `const char *text`: a string that it promises only to read. Then come the place on the screen, across and down, counted in **pixels** (the tiny dots a screen is made of), then the height of the letters, then a color. So the third line says: "build the string, then draw it 20 pixels from the left and 20 from the top, 24 pixels tall, in white."

The fourth line draws the help text. It needs no `TextFormat`, because nothing in it changes. A literal is passed straight to `DrawText`.

### The score: `game_hud_status`

```c
static void game_hud_status(Game *game)
{
    DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });
    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
    DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
    if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });
}
```

The first two lines draw the health bar: a dark rectangle, and a red one on top whose width is two pixels for each point of health. No strings there.

The third line is the same pattern as before: `TextFormat` builds `Score: 0` from the number in `game->score`, and `DrawText` draws it.

The fourth line draws the three-letter literal `"GOD"` in yellow, but only when a cheat mode is switched on. It is off in Figure 1, so the word is not there.

### A string in a variable: `game_hud_win`

```c
static void game_hud_win(void)
{
    const char *text = "YOU WIN";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80,
             (Color){ 46, 255, 138, 255 });
}
```

The first line is Way 2 from Part 2: a `const char *` that points at a literal. The message is fixed, so a pointer is all that is needed.

The string is then used **twice**. `MeasureText` works out how many pixels wide the words will be at a height of 80. `DrawText` then uses that width to put the words in the middle of the screen. Giving the string a name means the two calls cannot disagree about which text they mean.

### File names are strings too

A game is not only code. It loads pictures, 3D shapes and sounds from files. How does it say which file? With a string. This is from `engine/game.c`:

```c
static void game_make_models(Game *game)
{
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
    game->exit_model = game_prop_model("assets/exit.glb");
    game->drone = game_prop_model("assets/drone.glb");
    game->rotor = game_prop_model("assets/rotor.glb");
    game->gun = game_prop_model("assets/gun.glb");
}
```

Six string literals. Each one is a **path**: the name of a file, with the folder it is in. `"assets/drone.glb"` means "the file `drone.glb` in the folder `assets`". That file holds the 3D shape of the drones in Figure 1. You will build it yourself, in a later week.

Each path is handed to this function:

```c
static Model game_prop_model(const char *path)
{
    Model model = LoadModel(path);
    game_crisp(model);
    for (int i = 0; i < model.materialCount; i++)
        model.materials[i].shader = world_textured_shader();
    return model;
}
```

Its parameter is `const char *path`. It passes the string on to raylib's `LoadModel`, which opens the file with that name and reads the 3D shape out of it. One function, six calls, six different strings: define once, call many times.

The sounds work the same way. This is from `engine/sfx.c`:

```c
void sfx_load(Sfx *sfx)
{
    InitAudioDevice();
    sfx->pickup = LoadSound("assets/sounds/pickup.wav");
    sfx->door = LoadSound("assets/sounds/door.wav");
    sfx->locked = LoadSound("assets/sounds/locked.wav");
    sfx->step = LoadSound("assets/sounds/step.wav");
    sfx->win = LoadSound("assets/sounds/win.wav");
    sfx->shotgun = LoadSound("assets/sounds/shotgun.wav");
    sfx->explosion = LoadSound("assets/sounds/explosion.wav");
}
```

Seven sounds, seven paths, seven strings.

> **Watch out:** a path is compared exactly, like everything else about strings. Type `"assets/Drone.glb"` with a capital D, or leave out the `s` in `assets`, and the file will not be found. When a game shows nothing where a model should be, a misspelled string is the first thing to check.

Even the words in the bar at the top of the game's window are a string. This line is in `engine/game.c`:

```c
    InitWindow(1600, 900, "C From Zero - Final Game");
```

That literal is the window's title.

| Where | The string | What it is for |
| ----- | ---------- | -------------- |
| `game_hud_play` | `"Pieces: %d / %d   Drones: %d"` | Text built from numbers |
| `game_hud_play` | `"Mouse aim, WASD move, ..."` | Fixed help text |
| `game_hud_status` | `"Score: %d"` | Text built from one number |
| `game_hud_win` | `"YOU WIN"` | A fixed message, used twice |
| `game_make_models` | `"assets/drone.glb"` | The path of a 3D model file |
| `sfx_load` | `"assets/sounds/shotgun.wav"` | The path of a sound file |
| `game_open_window` | `"C From Zero - Final Game"` | The title of the window |

Every one of them is an array of `char` with a zero byte at its end. Every function that takes one takes a `const char *`.

---

## Part 12: What You Now Know, and What Comes Next

### What you now know

Nine weeks ago you had not written a line of C. Look at what you can do now.

| Week | You learned | In the game it becomes |
| ---- | ----------- | ---------------------- |
| 1 | The tools: Terminal, the compiler, `make`, LLDB | How every part of the game is built and inspected |
| 2 | Variables, types and `printf` | The score, the health, a position in the room |
| 3 | Functions, headers and many files | About a hundred small functions in ten modules |
| 4 | Decisions with `if` and `else` | "Is the door open?" "Did the shot hit?" |
| 5 | Loops | The game loop: draw a frame, then another, sixty times a second |
| 6 | Arrays | Eight drones, three pieces, a row of doors |
| 7 | Structs | One `Player`, one `Door`, one `Drone`: a thing with all its facts in one place |
| 8 | Pointers | One function that can move any drone or open any door |
| 9 | Strings | The HUD text, the window title, and the name of every file the game loads |

That is the C language. Not all of it, but all of it that the finished game uses, apart from a few small pieces you will pick up on the way. From here on you will not learn much new C. You will learn to **use** it.

### What comes next

Until now, every program you wrote printed lines of text in the Terminal and then ended. Next week that changes.

| Coming up | What you will do |
| --------- | ---------------- |
| A window and the game loop | Open a real window with the raylib library, and keep it open with a loop that draws a new frame sixty times a second |
| A 3D camera | Put a camera in a 3D world and look around with the mouse |
| The player | Walk through the world with the W, A, S and D keys |
| The level, built in Blender | Build the rooms yourself in Blender, a free 3D program, and load them into your game |
| Doors | Doors that slide open when you press E |
| Pieces | Things to pick up, and a count of them on the HUD |
| Drones | Enemies that hunt you through the rooms |
| A shotgun | The way to fight back |

Every one of those is built from what you already know: structs to hold things, arrays to hold many of them, pointers to hand them to functions, loops to update them every frame, `if` to decide what happens, and strings to tell the player the score.

Look at Figure 1 once more. A few weeks from now, that will be your window, and the numbers in the corner will be counting what **you** did.

---

## Your Turn

Do these in order. Build with `make` after each one, and fix every warning before you move on.

`main` is full: it has eight lines, and the house rule allows no more. So for the exercises that need new calls, write a new helper called `main_extra` in `main.c`, above `main_ask`, and call it from the **last line of `main_ask`**.

1. **Easy.** In `main_bytes`, change `"Ada"` to your own first name (15 letters at most). Before you run it, write down how many lines `greeting_bytes` will print and what both lengths will be.

2. **Easy.** In `main_copy`, change the long name to `"Maximilian"`. Is it cut? How many characters are kept? Why?

3. **Medium.** Write `int greeting_count(const char *text, char letter)`. It hands back how many times `letter` appears in `text`. Declare it in `greeting.h` with a Doxygen comment, define it in `greeting.c`, and print `greeting_count("Mississippi", 's')` from `main_extra`.

4. **Medium.** Write the opposite of this week's upper-casing: `char greeting_lower_char(char c)` and `void greeting_lower(char *text)`. Test them on an array that holds `"GAME OVER"`.

5. **Medium.** Shrink a buffer on purpose. In `greeting.h`, change `GREETING_LINE_SIZE` from `48` to `16`. Predict what the two HUD lines will look like, then build and run. Does the program crash? Put the number back when you have seen it.

6. **Game.** The finished game shows health as a bar. Show it as text. Write `void greeting_status(char *line, int size, int health, int score)` that builds a line such as `Health: 60   Score: 100`. Call it from `main_extra` with a health of 60 and a score of 100, and print the line.

7. **Hard.** Write `void greeting_reverse(char *text)` that turns a string back to front **in place**, so that `"drone"` becomes `"enord"`. Use two indexes, one that starts at the first character and one that starts at the last, and swap the two characters until the indexes meet. The body must be no longer than eight lines, so write a `static` helper, `greeting_swap(char *a, char *b)`, that swaps two characters through pointers. Test it on a word with an odd number of letters and on one with an even number.

---

## Review

1. What is a string in C? Name its two parts.
2. How many bytes does the literal `"YOU WIN"` take, and why?
3. What is the difference between `'A'` and `"A"`?
4. What is the difference between `char name[16] = "Ada";` and `const char *name = "Ada";`? Which one may you change?
5. For `char name[16] = "Ada";`, what do `sizeof name` and `strlen(name)` give, and what does each number mean?
6. Why does `a == b` not tell you whether two strings hold the same text? What do you use instead, and what does it hand back when they match?
7. What is a buffer overflow? Why can `strcpy` cause one?
8. What is the danger of `strncpy`, and what is the two-line habit that removes it?
9. What does `snprintf` do, and what two promises does it make?
10. `fgets` stores one character you may not expect. Which one, and how do you remove it?

The answers are at the end of the book.

---

## Key Takeaways

1. A string is an array of `char` with a zero byte, `'\0'`, after the last character. The zero byte is the only thing that marks the end.
2. A string needs one more byte than it has characters. `"Ada"` is three characters and four bytes.
3. Single quotes make one `char`. Double quotes make a string, and the compiler adds the zero byte.
4. `char name[16]` is an array of bytes you own and may change. `const char *name` is a pointer to text you may only read. Always write the `const`.
5. Length is how many characters the text has (`strlen`). Size is how many bytes the buffer has (`sizeof`, in the function that made it). A function that fills a buffer must be told its size.
6. `==` on two strings compares addresses. `strcmp` compares the characters, and hands back `0` when they are the same.
7. Writing past the end of a buffer is a buffer overflow. `strcpy` never checks. Copy with a limit, and always put the zero byte in the last box yourself.
8. `snprintf` is `printf` into a buffer. It never overflows and it always ends the string. It is how text is built from numbers.
9. A character is a number. `'A'` is 65, `'a'` is 97, and `'0'` is 48. Letters and digits are in order, so you can do math on them.
10. `fgets` reads one line safely, and it keeps the new-line character. Trim it.
11. Cut-off text is a flaw. An overflow is a crash, or worse. Always choose the cut.
12. In the finished game, the HUD text, the window title and the name of every file it loads are strings, and every function that takes one takes a `const char *`.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Address** | The number of a place in memory. |
| **Array** | A row of boxes of the same type, side by side in memory, numbered from zero. |
| **ASCII** | The agreed list that gives every plain English character a number, such as 65 for `A`. |
| **Buffer** | An array set aside to hold data that will arrive later. |
| **Buffer overflow** | Writing more bytes into a buffer than it has room for, which damages the memory after it. |
| **Bus error** | macOS stopping a program because it tried to write to memory it may not write to. |
| **Byte** | The smallest box of memory a program can name. One `char` is one byte. |
| **C standard library** | The ready-made functions that come with C, such as `printf`, `strlen` and `fgets`. |
| **`char`** | The type that holds one character, stored as a small number in one byte. |
| **`const`** | A promise not to change a value. `const char *` points at characters that may only be read. |
| **Destination** | The buffer a copy is written into. |
| **Empty string** | A string of length zero: only the zero byte. Written `""`. |
| **`fgets`** | The function that reads one line of input into a buffer, safely. |
| **HUD** | Heads-up display: the text and bars drawn over the game picture. |
| **Length** | The number of characters in a string, not counting the zero byte. |
| **`NULL`** | A special pointer value that means "points at nothing". |
| **Null terminator** | Another name for the zero byte at the end of a string. |
| **Path** | The name of a file together with the folder it is in, such as `assets/door.glb`. |
| **Pixel** | One of the tiny dots a screen is made of. |
| **Pointer** | A variable that holds an address. |
| **Read-only** | Memory that a program may look at but may not change. |
| **Size** | The number of bytes an array or other variable takes. |
| **`size_t`** | A whole-number type that is never negative, used for sizes and lengths. Its placeholder is `%zu`. |
| **`sizeof`** | An operator that gives the number of bytes a variable takes. |
| **`snprintf`** | `printf` that writes into a buffer of a given size instead of onto the screen. |
| **Source** | The string a copy is read from. |
| **`sprintf`** | The old, unsafe form of `snprintf` that is not told the buffer's size. |
| **`static`** | In front of a function: private to the file it is written in. |
| **`stdin`** | Standard input: where a program reads from. Normally the keyboard. |
| **`stdout`** | Standard output: where `printf` writes to. Normally the Terminal window. |
| **`strcmp`** | The function that compares two strings and hands back zero when they are the same. |
| **`strcpy`** | The function that copies a string without checking the size of the destination. |
| **String** | A piece of text: an array of `char` with a zero byte after the last character. |
| **String literal** | Text in double quotes in the source code, such as `"Ada"`. The compiler adds the zero byte. |
| **`strlen`** | The function that counts the characters in a string. |
| **`strncpy`** | The function that copies at most a given number of characters, and may leave out the zero byte. |
| **`TextFormat`** | raylib's `printf`-style function that builds a string and hands back a pointer to it. |
| **Trap** | A program being stopped at once by a built-in safety check. |
| **Truncated** | Cut short to fit. |
| **Undefined behavior** | Something the C rules make no promise about, such as reading past the end of an array. |
| **Zero byte** | A `char` with the value 0, written `'\0'`. It marks the end of a string. |

---

Next: [Week 9a — Every Line and Every Step in LLDB](WEEK009a.md).
