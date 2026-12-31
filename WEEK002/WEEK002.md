# Week 2: Numbers and Words: Variables, Types, and Printing Values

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

- Make a **variable**: a named box in memory that holds one value
- Tell **declaring**, **assigning** and **initializing** apart
- Pick the right **type** for a value: `int`, `float`, `double` or `char`
- Ask the computer how big each type is with `sizeof`
- Print any value with `printf` and the right **format specifier**: `%d`, `%f`, `%.2f`, `%c` and `%zu`
- Do math with `+`, `-`, `*`, `/` and `%`, and say why `7 / 2` is `3`
- Explain what **overflow** is and why every box has a limit
- Name variables well, and lock a value with `const`

This week belongs to **Chapter 2: Numbers and words** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 1

Last week you set up your workshop. You installed the compiler (Clang), `make` and an editor. Then you built a program from three files and ran it.

| File | What was in it |
| ---- | -------------- |
| `works.h` | The list of what the `works` module can do |
| `works.c` | The code that does it |
| `main.c` | The start of the program |

The program printed one line:

```
All your tools work.
```

It did that with one statement:

```c
printf("All your tools work.\n");
```

That line always prints the same thing. The text is fixed. A game cannot work that way. In a game, the health goes down, the score goes up, and the player moves. The program has to **hold values that change**.

This week you learn how. The files have the same shape as last week: a `.h`, a `.c` and a `main.c`. Only what is inside them is new.

---

## Part 1: What a Variable Is

### What is a variable?

A **variable** is a named box in the computer's memory that holds one value.

**Memory** is where a running program keeps its values. Think of a wall of small lockers. A variable is one locker with a label on the door.

```
        the NAME is the label on the door
                     |
                     v
              +-------------+
     health   |     100     |   <-- the VALUE is what is inside
              +-------------+
                    int         <-- the TYPE is the kind of box
```

Every variable has three things:

| Thing | In the picture | What it is |
| ----- | -------------- | ---------- |
| **Name** | `health` | The word you write to use the box |
| **Value** | `100` | What is in the box right now |
| **Type** | `int` | The kind of value the box can hold |

The name never changes. The type never changes. The value can change as often as you like. That is why it is called a variable: its value can *vary*.

### How do you make a variable?

You write the type, then the name, then a semicolon:

```c
int score;
```

This is called **declaring** a variable. To **declare** is to tell the compiler: "I want a box of this type, with this name." A full instruction like this, ending in a semicolon, is called a **statement**.

Read it from left to right:

```
     type    name   end of the statement
       |      |      |
       v      v      v
      int   score    ;
```

### How do you put a value in?

You write the name, then `=`, then the value:

```c
score = 250;
```

This is called **assigning**. To **assign** is to put a value into a box that already exists. The `=` sign is the **assignment operator**.

> **Watch out:** in math class, `=` means "these two things are equal." In C, `=` means "**put the value on the right into the box on the left**." It is an order, not a fact. Read `score = 250;` out loud as "score gets 250."

### Can you do both at once?

Yes, and you usually should:

```c
int health = 100;
```

This is called **initializing**. To **initialize** is to declare a variable and give it its first value in one statement.

Here are the three words side by side:

| Word | Example | What happens |
| ---- | ------- | ------------ |
| **Declare** | `int score;` | A box is made. It has a name and a type, but you have not put anything in it. |
| **Assign** | `score = 250;` | A value goes into a box that already exists. |
| **Initialize** | `int health = 100;` | A box is made **and** its first value goes in, in one statement. |

### What is in a box before you put something in?

Junk. Whatever was left in that piece of memory from before.

```
     after   int score;             after   score = 250;

            +-------------+                +-------------+
   score    |    ?????    |       score    |     250     |
            +-------------+                +-------------+
              (junk)                         (your value)
```

A locker is never truly empty. If nobody has put anything in it, it still holds whatever the last person left behind. In Week 2a you will look into a box with the debugger before it has been given a value. On the Mac this book was written on, `score` held `-1736747736`. Nobody typed that number. It was just there.

> **Watch out:** never read a variable before you have given it a value. The compiler will warn you if it can see you doing it. This is why initializing is the better habit: a box that gets its first value at once can never be read while it holds junk.

### How do you change a value?

Assign again. The old value is thrown away and the new one takes its place.

```c
int health = 100;
health = 65;
```

```
     before                         after   health = 65;

            +-------------+                +-------------+
   health   |     100     |      health    |     65      |
            +-------------+                +-------------+
```

A box holds **one** value. There is no history. The `100` is gone.

### Can a variable use its own value?

Yes. This is the most important line of the week:

```c
health = health - 35;
```

In math class this would be nonsense. Nothing is equal to itself minus 35. But remember: `=` is an order. The computer does the **right side first**, then stores the answer on the left.

```
   Step 1: read health            -->  100
   Step 2: work out 100 - 35      -->  65
   Step 3: store 65 in health     -->  health is now 65
```

"Take what is in `health`, subtract 35, and put the answer back in `health`." This is how every game takes health away when you are hit. It is how every score goes up.

> **Stop and predict:** `int coins = 4;` and then `coins = coins + 1;` and then `coins = coins + 1;`. What is in `coins` at the end?

The answer is `6`. Each statement reads the box, adds one, and puts the answer back.

### A variable must be declared before it is used

The compiler reads your file from the top down. If you use a name it has not met yet, it stops. Here is the real message for a program that says `health = 100;` without declaring `health` first:

```
error: use of undeclared identifier 'health'
```

An **identifier** is the compiler's word for a name. "Undeclared identifier" means "you used a name I have never been told about." The fix is to declare it first, with its type.

You also cannot declare the same name twice in one place. The compiler calls that a `redefinition`. One name, one box.

---

## Part 2: The Four Types of This Week

### What is a type?

A **type** says what kind of value a box holds. C makes you choose a type for every variable, and the type can never change afterward.

Why does C care? Because inside the computer, everything is stored as numbers made of ones and zeros. The type tells the computer two things:

1. **How big** the box is.
2. **How to read** the ones and zeros inside it: as a whole number, a number with a fraction, or a letter.

You will meet four types this week.

| Type | Holds | Example values | Example in a game |
| ---- | ----- | -------------- | ----------------- |
| `int` | A whole number | `100`, `0`, `-35` | Health, score, lives |
| `float` | A number with a fraction | `4.5`, `-0.25` | Speed, position |
| `double` | A number with a fraction, kept more exactly | `3.141592653589793` | Careful math |
| `char` | One letter, digit or sign | `'A'`, `'7'`, `'?'` | A grade, a key that was pressed |

### What is an `int`?

**`int`** is short for *integer*, which means a whole number: no fraction, no decimal point. It can be positive, negative or zero.

```c
int health = 100;
int score = 250;
```

Use an `int` for anything you count: lives, coins, enemies, points.

### What is a `float`?

A **`float`** holds a number with a fraction. The name is short for *floating point*, because the decimal point can "float" to wherever it is needed: `4.5`, `0.045` and `4500.0` all fit.

```c
float speed = 4.5f;
```

Look at the `f` at the end of `4.5f`. A number that you type straight into your code is called a **literal**. In C, a literal with a decimal point, like `4.5`, is a `double`. Adding `f` makes it a `float` literal, so it matches the box you are putting it in.

Use a `float` for anything you measure: speed, distance, time, an angle.

### What is a `double`?

A **`double`** is a bigger `float`. It uses twice the memory and keeps about twice as many digits correct.

```c
double pi_big = 3.141592653589793;
```

No `f` this time, because a literal with a decimal point is already a `double`.

How much more exact is it? This week's program stores the same number in a `float` and in a `double` and prints both with fifteen places after the point. This is its real output:

```
Pi in a float:  3.141592741012573
Pi in a double: 3.141592653589793
```

The `double` kept every digit. The `float` is right for the first seven digits, `3.141592`, and after that it is wrong.

| Type | Digits you can trust | Memory |
| ---- | -------------------- | ------ |
| `float` | About 7 | Less |
| `double` | About 15 | Twice as much |

> **Look deeper:** why would anyone pick the less exact one? Speed and space. A 3D game sends millions of numbers to the graphics chip every second, and that chip works in `float`. Seven digits is far more than a screen needs. The game in this book uses `float` almost everywhere.

### What is a `char`?

A **`char`** holds one **character**: one letter, one digit, or one sign such as `?`. The name is short for *character*.

```c
char grade = 'A';
```

A `char` literal is written in **single quotes**.

> **Watch out:** single quotes and double quotes are different things in C. `'A'` is one character. `"A"` is a piece of text, called a **string**, which you will first use next week and meet properly in Week 9. A `char` box holds exactly one character, so it gets single quotes.

### A `char` is secretly a number

Memory holds only numbers. So how does it hold the letter `A`?

By agreement. Long ago, people agreed on a table that gives every character a number. The table is called **ASCII** (say "ask-ee"). In ASCII, `A` is 65, `B` is 66, `C` is 67, and so on.

| Character | Number | Character | Number |
| --------- | ------ | --------- | ------ |
| `'A'` | 65 | `'a'` | 97 |
| `'B'` | 66 | `'b'` | 98 |
| `'C'` | 67 | `'0'` | 48 |
| `'Z'` | 90 | `' '` (a space) | 32 |

So a `char` box does not hold the *shape* of the letter A. It holds the number 65. When you print it as a character, the computer looks up 65 in the table and draws an `A`.

This means you can do math with a `char`:

```c
char grade = 'A';
grade = grade + 1;
```

65 plus 1 is 66, and 66 is `B`. The grade is now `'B'`. You will see this happen in this week's program.

### Which type should you pick?

| Ask yourself | Pick |
| ------------ | ---- |
| Am I counting something? | `int` |
| Am I measuring something that can have a fraction? | `float` |
| Do I need more than seven digits to be right? | `double` |
| Is it one single letter or sign? | `char` |

> **Watch out:** if you put a number with a fraction into an `int` box, the fraction is cut off. It is not rounded. `int health = 99.9;` stores `99`, and the compiler warns you: `implicit conversion from 'double' to 'int' changes value from 99.9 to 99`.

---

## Part 3: How Big Is Each Box?

### What is a byte?

Memory is measured in **bytes**. A **byte** is the smallest box that memory is divided into. Each byte has its own number, called its **address**, the way each house on a street has its own number.

A byte is made of eight **bits**. A **bit** is one single switch that is either off (`0`) or on (`1`).

```
        one byte = eight bits

      +---+---+---+---+---+---+---+---+
      | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |      <-- this pattern is the number 65
      +---+---+---+---+---+---+---+---+          which is the letter 'A'
```

Eight switches can be set in 256 different ways. So one byte can hold one of 256 different values, and no more.

256 is not much. To hold bigger numbers, a type uses several bytes side by side.

### What is `sizeof`?

**`sizeof`** asks the compiler: "how many bytes does this take?" You can give it a type or a variable.

```c
sizeof(int)
sizeof(health)
```

Do not guess the sizes. Ask. This week's program does, and this is its real output on an Apple Silicon Mac:

```
char: 1 byte
int: 4 bytes
float: 4 bytes
double: 8 bytes
health: 4 bytes
```

| Type | Bytes | Bits |
| ---- | ----- | ---- |
| `char` | 1 | 8 |
| `int` | 4 | 32 |
| `float` | 4 | 32 |
| `double` | 8 | 64 |

`health` is an `int`, so `sizeof(health)` gives the same answer as `sizeof(int)`: 4.

```
   char      +----+
   1 byte    |    |
             +----+

   int       +----+----+----+----+
   4 bytes   |    |    |    |    |
             +----+----+----+----+

   float     +----+----+----+----+
   4 bytes   |    |    |    |    |
             +----+----+----+----+

   double    +----+----+----+----+----+----+----+----+
   8 bytes   |    |    |    |    |    |    |    |    |
             +----+----+----+----+----+----+----+----+
```

> **Look deeper:** the C rules promise only that a `char` is 1 byte. The other sizes are chosen by the people who build the computer and the compiler. On nearly every computer made today, an `int` is 4 bytes, but C does not promise it. That is exactly why `sizeof` exists: so that your program can ask.

### An `int` and a `float` are both 4 bytes. What is the difference?

The size is the same. The **way of reading** the bytes is different.

Four bytes are just 32 switches. The type tells the computer how to turn those switches into a value. Read as an `int`, a pattern means one thing. Read as a `float`, the same pattern means something completely different. This is the second job of a type: it says how to read the box.

### Where do the boxes live?

Each variable gets a run of bytes in memory, and each byte has an address. In Week 2a you will ask the debugger where `health` and `score` live. On one run on the author's Mac, it showed this:

```
       address          memory
                      +--------+
     0x16fdfe5d8      |        |  \
     0x16fdfe5d9      |        |   |   score   (4 bytes, holds 250)
     0x16fdfe5da      |        |   |
     0x16fdfe5db      |        |  /
                      +--------+
     0x16fdfe5dc      |        |  \
     0x16fdfe5dd      |        |   |   health  (4 bytes, holds 100)
     0x16fdfe5de      |        |   |
     0x16fdfe5df      |        |  /
                      +--------+
```

The addresses are written in **hexadecimal**, a way of counting with sixteen digits (`0` to `9`, then `a` to `f`) that programmers use for addresses. The `0x` at the front means "this number is in hexadecimal." You do not need to do math in it yet. Just notice three things:

- `score` starts at the address that ends in `d8`. `health` starts at the one that ends in `dc`. Count `d8`, `d9`, `da`, `db`, `dc`: they are exactly **4** apart. That is `sizeof(int)`.
- The two boxes sit right next to each other, with no gap.
- The name `health` is for you. The computer uses the address.

The addresses on your Mac will be different. The spacing of 4 will be the same.

---

## Part 4: Printing Values with `printf`

### What is a format string?

Last week, `printf` printed fixed text. To print the value of a variable, you leave a gap in the text and give `printf` the value to put in the gap.

```c
printf("Health: %d\n", health);
```

The text in double quotes is the **format string**. It is the pattern for the line. The `%d` inside it is a **format specifier**: a gap that says "a value goes here, and this is how to show it." This book also calls it a **placeholder**, because it holds the place for a value.

```
                 format string
          +----------------------+
          |                      |
   printf("Health: %d\n", health);
                   ^        |
                   |        |
                   +--------+
            the value of health goes
               where the %d is
```

If `health` holds `100`, this prints:

```
Health: 100
```

The `\n` at the end is the **newline** you met last week. It moves to the start of the next line.

### Which format specifier goes with which type?

Each type has its own specifier.

| Specifier | Use it for | Example | Prints |
| --------- | ---------- | ------- | ------ |
| `%d` | An `int`, as a whole number | `printf("%d", 250);` | `250` |
| `%f` | A `float` or a `double` | `printf("%f", 4.5f);` | `4.500000` |
| `%.2f` | The same, with 2 places after the point | `printf("%.2f", 4.5f);` | `4.50` |
| `%c` | A `char`, as a character | `printf("%c", 'A');` | `A` |
| `%zu` | A size, such as the answer from `sizeof` | `printf("%zu", sizeof(int));` | `4` |

The letter `d` stands for *decimal*, the everyday way of writing whole numbers. `f` stands for *floating point*. `c` stands for *character*.

### Why does `%f` print so many zeros?

Plain `%f` always prints **six** places after the point. `4.5` comes out as `4.500000`.

To choose how many places you want, put a dot and a number between the `%` and the `f`:

| Specifier | Places | `4.5f` prints as |
| --------- | ------ | ---------------- |
| `%f` | 6 | `4.500000` |
| `%.1f` | 1 | `4.5` |
| `%.2f` | 2 | `4.50` |
| `%.3f` | 3 | `4.500` |

`%.2f` is the one you want for money and for most numbers on a game screen.

> **Watch out:** `%.2f` changes only how the number is **shown**. The value in the box is not changed.

### Why `%zu` for `sizeof`?

`sizeof` does not hand back an `int`. It hands back a special whole-number type that is made for sizes and can never be negative. `%zu` is the specifier for that type. If you use `%d` instead, the compiler warns you. For now, just remember the pair: **`sizeof` goes with `%zu`.**

### More than one value in one line

You can put several specifiers in one format string. Give the values after it, split by commas, **in the same order**.

```c
printf("Health: %d  Grade: %c\n", health, grade);
```

```
   printf("Health: %d  Grade: %c\n", health, grade);
                   |          |        |       |
                   +----------|--------+       |
                              +----------------+
        first specifier gets the first value,
        second specifier gets the second value
```

### A `char` can be printed two ways

Because a `char` is a number, you can print it as a character **or** as a number. The specifier decides.

```c
char grade = 'A';
printf("%c\n", grade);
printf("%d\n", grade);
```

```
A
65
```

The box did not change between the two lines. Only the way of showing it changed.

### What if the specifier does not match the type?

Then the output is wrong, and the compiler warns you. Here is the real warning from printing the `int` called `health` with `%f`:

```
values.c:20:28: warning: format specifies type 'double' but the argument has type 'int' [-Wformat]
   20 |     printf("Health: %f\n", health);
      |                     ~~     ^~~~~~
      |                     %d
```

Read it slowly. It names the file and the line (`values.c`, line 20). It says what is wrong: the format asks for a number with a fraction, but the value is an `int`. On the last line it even shows the fix: `%d`.

And here is what that program printed when it was run anyway:

```
Health: 0.000000
```

The health was 100. The output says 0. The specifier told `printf` to read the value the wrong way, so it showed nonsense.

> **Watch out:** a **warning** does not stop the build. The program is still made, and it is still wrong. In this book, a warning is treated like an error: fix every one before you go on. That is why the build command has `-Wall -Wextra` in it. Those two options turn the warnings on.

### How do you print a real percent sign?

`%` starts a specifier, so to print the `%` sign itself you write it twice: `printf("100%%\n");` prints `100%`.

---

## Part 5: Doing Math

### What is an operator?

An **operator** is a sign that does a job with values. You have met one already: `=`, the assignment operator. C has five operators for arithmetic.

| Operator | Job | Example | Answer |
| -------- | --- | ------- | ------ |
| `+` | Add | `250 + 70` | `320` |
| `-` | Subtract | `250 - 75` | `175` |
| `*` | Multiply | `7 * 10` | `70` |
| `/` | Divide | `7.0f / 2.0f` | `3.5` |
| `%` | Remainder | `7 % 2` | `1` |

A keyboard has no `×` or `÷` key, so C uses `*` and `/`.

A piece of code that works out to a value, such as `coins * 10` or `health - 35`, is called an **expression**. You can put an expression anywhere a value can go: on the right of an `=`, or straight into a `printf`.

```c
printf("Coins are worth: %d\n", coins * coin_points);
```

The multiplying is done first. Then the answer is printed.

### Which operator goes first?

The same order you learned in math class. Multiply, divide and remainder go **before** add and subtract. The order in which operators are done is called **precedence**.

```c
score + coins * coin_points
```

With `score` at 250, `coins` at 7 and `coin_points` at 10:

```
   250 + 7 * 10
   250 +   70         <-- the * is done first
       320
```

To change the order, use round brackets. Whatever is inside brackets is done first.

```c
(score + coins) * coin_points
```

```
   (250 + 7) * 10
      257    * 10     <-- the brackets are done first
          2570
```

Same numbers, same operators, and a very different answer: 320 or 2570. One of them is a bug.

| Operators | Order |
| --------- | ----- |
| `( )` | First: whatever is inside brackets |
| `*` `/` `%` | Next, from left to right |
| `+` `-` | After that, from left to right |
| `=` | Last of all: store the answer |

> **Try it:** if you are ever unsure of the order, add brackets. Brackets you did not need cost nothing, and they make the line easier to read.

### Why is `7 / 2` equal to `3`?

This surprises everyone once.

When you divide one `int` by another `int`, the answer is an `int`. An `int` cannot hold a fraction. So the fraction is **thrown away**. This is called **integer division**.

```
   7 / 2       -->   3        (int / int: the .5 is thrown away)
   7.0f / 2.0f -->   3.5      (float / float: the fraction is kept)
```

It is not rounding. `7 / 2` is `3`, not `4`. `99 / 100` is `0`, not `1`. Whatever comes after the point is simply cut off.

Think of sharing 7 coins between 2 players. Each player gets 3 whole coins. You cannot cut a coin in half.

| Expression | Types | Answer |
| ---------- | ----- | ------ |
| `7 / 2` | `int / int` | `3` |
| `7.0f / 2.0f` | `float / float` | `3.5` |
| `7 / 2.0f` | `int / float` | `3.5` |

The last row shows a rule: if **either** side is a `float`, the math is done in `float`, and the fraction is kept. Only `int / int` cuts.

> **Watch out:** the type of the answer is decided by the two values being divided, **not** by the box you put the answer in. `float half = 7 / 2;` stores `3.0`, not `3.5`. The division was `int / int`, so the cut happened before the answer ever reached the `float` box.

### What is the remainder operator?

`%` gives what is **left over** after a whole-number division. This is called the **remainder**.

```
   7 / 2   -->   3      each player gets 3 coins
   7 % 2   -->   1      and 1 coin is left over
```

Check: 2 players times 3 coins is 6 coins, plus 1 left over, makes 7.

| Expression | Answer | Why |
| ---------- | ------ | --- |
| `7 % 2` | `1` | 7 is 3 twos, with 1 left over |
| `10 % 3` | `1` | 10 is 3 threes, with 1 left over |
| `9 % 3` | `0` | 9 is exactly 3 threes, with nothing left |
| `65 % 60` | `5` | 65 is 1 sixty, with 5 left over |

The remainder turns out to be very useful:

- `number % 2` is `0` for an even number and `1` for an odd one.
- `seconds % 60` gives the seconds part of a clock. 65 seconds is 1 minute and **5** seconds.
- A game that counts frames can use `%` to do something every tenth frame.

> **Watch out:** `%` works on whole numbers only. It also has nothing to do with the `%` in `%d`. Inside a format string, `%` starts a specifier. Outside one, between two numbers, it is the remainder operator.

### Never divide by zero

Dividing by zero has no answer in math, and it has none in C. The compiler warns you when it can see it: `division by zero is undefined`. When the zero is hidden in a variable, the compiler cannot see it, and the program may crash. Later you will learn to check before you divide.

---

## Part 6: Every Box Has a Limit

### What is the biggest number a box can hold?

A box has a fixed number of bits, so it has a fixed number of patterns. When the patterns run out, so do the numbers.

On your Mac:

| Type | Bytes | Smallest value | Biggest value |
| ---- | ----- | -------------- | ------------- |
| `char` | 1 | -128 | 127 |
| `int` | 4 | -2,147,483,648 | 2,147,483,647 |

A `char` has 256 patterns. Half are used for negative numbers, one for zero, and the rest for positive numbers. That gives -128 up to 127.

An `int` has four bytes, which is 4,294,967,296 patterns, shared out the same way. That gives a little over two billion each side of zero.

### What is overflow?

**Overflow** is what happens when the answer to a sum is too big for the box.

Think of the mile counter in an old car. It has a fixed number of wheels. When every wheel shows 9 and you drive one more mile, every wheel rolls over to 0.

```
        +---+---+---+               +---+---+---+
        | 9 | 9 | 9 |   + 1  -->    | 0 | 0 | 0 |
        +---+---+---+               +---+---+---+
         the biggest                 it rolled over
```

A box in memory does the same kind of thing. This week's program puts the biggest value, 127, into a `char` and adds one:

```c
char small = 127;
small = small + 1;
```

> **Stop and predict:** what do you think `small` holds now? 128? 0?

This is the real output:

```
Biggest char: 127
One more: -128
```

Not 128. There is no 128 in a `char`. The box rolled over, from its biggest value straight to its **smallest**.

```
    -128  -127   ...   -1    0    1   ...   126   127
      ^                                            |
      |                                            |
      +-------------- add 1 to 127 ----------------+
                    and you land here
```

### Does an `int` overflow too?

Yes, at a much bigger number. The program prints it:

```
Biggest int: 2147483647
```

If you ask for one more than that, the compiler itself objects. Here is the real warning for the line `int big = 2147483647 + 1;`:

```
warning: overflow in expression; result is -2'147'483'648 with type 'int' [-Winteger-overflow]
```

> **Look deeper:** for an `int`, the C rules do not say what must happen on overflow. They call it **undefined behavior**, which means "the rules make no promise at all." The compiler may do anything, so a correct program never lets an `int` overflow. This week's program shows the roll-over with a `char` because storing a too-big value into a `char` does have a known result on your Mac.

### Does this matter in a real game?

It is one of the most famous bugs in games. The arcade game Pac-Man kept its level number in one byte. A player who reaches level 256 has gone past what one byte can count, and half of the screen fills with garbage. Players call it the "kill screen." The game cannot be finished.

The lesson: **pick a type that is big enough for the biggest value you will ever need.** An `int` has room for two billion. For health, a score and a count of lives, that is plenty.

### Are `float` values exact?

No. A `float` has only 32 bits too, so it can hold only so many different values. Most numbers with a fraction have to be stored as the *nearest* value that fits. You saw this in Part 2: the `float` copy of pi was right for seven digits and then wrong.

For a game this is fine. Just do not expect the twentieth digit of a `float` to mean anything.

---

## Part 7: Good Names and Values That Never Change

### What are the rules for a name?

The compiler has four hard rules for the name of a variable.

| Rule | Allowed | Not allowed |
| ---- | ------- | ----------- |
| Use only letters, digits and `_` | `max_health` | `max-health`, `max health` |
| Do not start with a digit | `player2` | `2player` |
| Do not use a word that C already owns | `result` | `return`, `int`, `float` |
| Capital and small letters are different | `score` and `Score` are two names | |

A word that C already owns, such as `int`, `return` or `const`, is called a **keyword**. You cannot use a keyword as a name.

Break one of these rules and the build stops. Here is the real error for `int 2fast = 1;`:

```
error: expected identifier or '('
```

The compiler expected a name (an identifier) after `int`, and `2fast` is not one.

### What makes a name good?

The compiler does not care whether a name makes sense. People do. Compare:

```c
int h = 100;
int x = 3;
```

```c
int health = 100;
int lives = 3;
```

Both pairs build. Only the second one can be read. A good name says **what the value means**.

This book writes names in **snake_case**: all small letters, with `_` between the words.

| Good | Poor | Why |
| ---- | ---- | --- |
| `health` | `h` | One letter says nothing |
| `coin_points` | `cp` | A reader should not have to guess |
| `max_health` | `maxhealth` | The `_` makes the words easy to see |
| `seconds` | `data` | Every value is data. Say which. |

### What is `const`?

Some values should never change while the program runs. A coin is always worth 10 points. A minute always has 60 seconds.

Put the keyword **`const`** in front of the type, and the box is locked. The name is short for *constant*: a value that stays the same.

```c
const int coin_points = 10;
```

```
                  +-------------+
   coin_points    |     10      |   LOCKED: can be read, cannot be changed
                  +-------------+
```

A `const` variable **must be initialized**, because that one statement is the only chance to give it a value.

If any later line tries to assign to it, the build stops. This is the real error from adding the line `coin_points = 25;` to this week's program:

```
values.c:53:17: error: cannot assign to variable 'coin_points' with const-qualified type 'const int'
   53 |     coin_points = 25;
      |     ~~~~~~~~~~~ ^
values.c:50:15: note: variable 'coin_points' declared const here
   50 |     const int coin_points = 10;
      |     ~~~~~~~~~~^~~~~~~~~~~~~~~~
1 error generated.
```

The message shows the line that tried to change the value, and then the line where the value was locked.

### Why lock a value?

Two reasons.

| Reason | What it means |
| ------ | ------------- |
| It gives a number a name | `coins * coin_points` tells a reader what the 10 is for. `coins * 10` does not. |
| It stops mistakes | If you change it by accident, the compiler catches you before the program ever runs. |

A plain number in the middle of your code, with no name to explain it, is called a **magic number**. Whenever you are about to type one, ask whether it deserves a name.

---

## Part 8: The Code of This Week

This week's program is called `values`. It makes variables of every type from this week, does math with them, and prints the results. It is made of three C files and two build files, the same shape as last week.

| File | What is in it |
| ---- | ------------- |
| `values.h` | The list of what the `values` module can do |
| `values.c` | The code that does it: seven small functions |
| `main.c` | The start of the program, which runs the seven functions in order |
| `Makefile` | The recipe that `make` follows to build the program |
| `build.sh` | A script that builds the same program without `make` |

A **module** is a `.h` file and a `.c` file that belong together. Every function in the module has a name that starts with the module's name: `values_ints`, `values_floats`, and so on.

You met a **function** last week: a named block of code that you can run by writing its name. This week you will type seven of them. Each one takes nothing in and hands nothing back. It just does its job. You do not need to know more than that yet. **Next week is all about functions**, and everything you copy here on trust will be explained there.

> **Look deeper:** why seven small functions and not one long `main`? This book has a rule: **no function is longer than eight lines.** Small pieces with clear names are easier to read, easier to fix, and easier to step through in the debugger. The finished game follows the same rule.

Type each file into the `WEEK002` folder. Typing it yourself, instead of copying it, is how it sticks.

### `values.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: values.h
 * Desc: The list of what the values module can do: show numbers and letters.
 * Created: 2026-12-30
 */

#ifndef VALUES_H
#define VALUES_H

/**
 * @brief Make two whole numbers, print them, then change one of them.
 * @return Nothing.
 */
void values_ints(void);

/**
 * @brief Make numbers with a fraction and print them in several ways.
 * @return Nothing.
 */
void values_floats(void);

/**
 * @brief Make one letter and print it as a letter and as a number.
 * @return Nothing.
 */
void values_chars(void);

/**
 * @brief Add, subtract and multiply game values and print the answers.
 * @return Nothing.
 */
void values_math(void);

/**
 * @brief Divide whole numbers and numbers with a fraction, and print both.
 * @return Nothing.
 */
void values_divide(void);

/**
 * @brief Print how many bytes of memory each type of value takes.
 * @return Nothing.
 */
void values_sizes(void);

/**
 * @brief Fill a small box to its limit, add one, and print what happens.
 * @return Nothing.
 */
void values_overflow(void);

#endif /* VALUES_H */
```

### Breaking Down the Code: `values.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: values.h
 * Desc: The list of what the values module can do: show numbers and letters.
 * Created: 2026-12-30
 */

```

The file header. Everything between `/*` and `*/` is a **comment**: a note for people. The compiler skips it. It says who wrote the file, what the file is called, and what it is for. Every `.c` and `.h` file in this book starts with this block. Without it the program would still build, but a reader who opened the file would have to guess its purpose.

```c
#ifndef VALUES_H
#define VALUES_H
```

These two lines, together with the `#endif` at the bottom, make sure the text of this file is used only once, even if it is asked for twice. Last week's `works.h` had the same three lines with the name `WORKS_H`. The name is always the file's name in capitals, with `_H` on the end. Week 3 explains exactly how they work. For now, type them as they are.

```c
/**
 * @brief Make two whole numbers, print them, then change one of them.
 * @return Nothing.
 */
void values_ints(void);
```

A comment, and then one line of code. The comment is the instruction sheet for the function: `@brief` says in one sentence what it does, and `@return` says what it hands back, which is nothing.

The line of code says: "there is a function called `values_ints`." The first `void` means it hands nothing back. The `(void)` means it takes nothing in. The semicolon ends the line. There is no code for the function here. This line only says that it **exists**, so that `main.c` is allowed to use it. The code itself is in `values.c`.

```c
/**
 * @brief Make numbers with a fraction and print them in several ways.
 * @return Nothing.
 */
void values_floats(void);
```

The same pattern for the second function, `values_floats`. It will show `float` and `double`.

```c
/**
 * @brief Make one letter and print it as a letter and as a number.
 * @return Nothing.
 */
void values_chars(void);
```

The third function, `values_chars`. It will show `char`.

```c
/**
 * @brief Add, subtract and multiply game values and print the answers.
 * @return Nothing.
 */
void values_math(void);
```

The fourth function, `values_math`. It will show `+`, `-`, `*`, brackets and `const`.

```c
/**
 * @brief Divide whole numbers and numbers with a fraction, and print both.
 * @return Nothing.
 */
void values_divide(void);
```

The fifth function, `values_divide`. It will show `/` on both kinds of number, and `%`.

```c
/**
 * @brief Print how many bytes of memory each type of value takes.
 * @return Nothing.
 */
void values_sizes(void);
```

The sixth function, `values_sizes`. It will show `sizeof` and `%zu`.

```c
/**
 * @brief Fill a small box to its limit, add one, and print what happens.
 * @return Nothing.
 */
void values_overflow(void);
```

The seventh function, `values_overflow`. It will show a box rolling over.

Notice that all seven lines of code have the same shape. Only the name changes. Read the seven `@brief` lines from top to bottom and you have a summary of the whole program. That is what a header is for.

```c
#endif /* VALUES_H */
```

The end of the part that started at `#ifndef`. The small comment after it says which `#ifndef` it closes. If you leave this line out, the build stops with `unterminated conditional directive`.

### `values.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: values.c
 * Desc: The bodies of the functions listed in values.h.
 * Created: 2026-12-30
 */

#include "values.h"

#include <stdio.h>

void values_ints(void)
{
    int health = 100;
    int score;
    score = 250;
    printf("--- Whole numbers ---\n");
    printf("Health: %d\n", health);
    printf("Score: %d\n", score);
    health = health - 35;
    printf("Health after a hit: %d\n", health);
}

void values_floats(void)
{
    float speed = 4.5f;
    float pi_small = 3.141592653589793f;
    double pi_big = 3.141592653589793;
    printf("--- Numbers with a fraction ---\n");
    printf("Speed: %f\n", speed);
    printf("Speed with two places: %.2f\n", speed);
    printf("Pi in a float:  %.15f\n", pi_small);
    printf("Pi in a double: %.15f\n", pi_big);
}

void values_chars(void)
{
    char grade = 'A';
    printf("--- Letters ---\n");
    printf("Grade: %c\n", grade);
    printf("Grade as a number: %d\n", grade);
    grade = grade + 1;
    printf("Next grade: %c\n", grade);
}

void values_math(void)
{
    const int coin_points = 10;
    int score = 250;
    int coins = 7;
    printf("--- Math ---\n");
    printf("Coins are worth: %d\n", coins * coin_points);
    printf("Score plus coins: %d\n", score + coins * coin_points);
    printf("With brackets: %d\n", (score + coins) * coin_points);
    printf("Score after a penalty: %d\n", score - 75);
}

void values_divide(void)
{
    int coins = 7;
    int players = 2;
    float meters = 7.0f;
    float seconds = 2.0f;
    printf("--- Division ---\n");
    printf("Coins each: %d\n", coins / players);
    printf("Coins left over: %d\n", coins % players);
    printf("Speed: %.2f\n", meters / seconds);
}

void values_sizes(void)
{
    int health = 100;
    printf("--- Sizes ---\n");
    printf("char: %zu byte\n", sizeof(char));
    printf("int: %zu bytes\n", sizeof(int));
    printf("float: %zu bytes\n", sizeof(float));
    printf("double: %zu bytes\n", sizeof(double));
    printf("health: %zu bytes\n", sizeof(health));
}

void values_overflow(void)
{
    char small = 127;
    int big = 2147483647;
    printf("--- Limits ---\n");
    printf("Biggest char: %d\n", small);
    small = small + 1;
    printf("One more: %d\n", small);
    printf("Biggest int: %d\n", big);
}
```

### Breaking Down the Code: `values.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: values.c
 * Desc: The bodies of the functions listed in values.h.
 * Created: 2026-12-30
 */

```

The file header again, with this file's own name and purpose. The code of a function, between its `{` and `}`, is called its **body**.

```c
#include "values.h"
```

Paste in this module's own header. A `.c` file always includes its own header **first**. That lets the compiler check that each function below matches its line in the header. If the two ever disagree, the build stops.

```c
#include <stdio.h>
```

Paste in the system header that tells the compiler about `printf`. It comes after a blank line, to keep your own header apart from the system's. Without this line, the first `printf` below stops the build with `call to undeclared library function 'printf'`.

#### `values_ints`

```c
void values_ints(void)
{
```

The first line is the same as in the header, but with no semicolon, because the code follows. The `{` on its own line starts the body.

```c
    int health = 100;
```

Initialize. Make an `int` box called `health` and put `100` in it, in one statement.

```c
    int score;
    score = 250;
```

The same job done in two steps, so you can see the steps apart. The first line **declares** `score`: the box exists, and it holds junk. The second line **assigns** `250` to it. Between these two lines, `score` must not be read. In your own code, prefer the one-step form: `int score = 250;`.

```c
    printf("--- Whole numbers ---\n");
```

Print a title, so that you can tell the parts of the output apart. There is no specifier in this format string, so no value follows it. Each of the seven functions prints a title like this.

```c
    printf("Health: %d\n", health);
    printf("Score: %d\n", score);
```

Print the two values. `%d` is the specifier for an `int`. In the first line it is filled with the value of `health`, which is `100`. In the second it is filled with the value of `score`, which is `250`.

```c
    health = health - 35;
```

The player takes a hit. Read the right side first: take the value in `health` (100), subtract 35, and get 65. Then store 65 back in `health`. The old 100 is gone. There is no `int` at the front of this line, because the box already exists. Writing `int health` a second time would be an error: `redefinition of 'health'`.

```c
    printf("Health after a hit: %d\n", health);
}
```

Print `health` again. It is the same name in the same kind of `printf` as before, and now it prints `65`. The variable is one box, and you are seeing it at two different moments. The `}` ends the body.

#### `values_floats`

```c
void values_floats(void)
{
    float speed = 4.5f;
```

Make a `float` box called `speed` and put `4.5` in it. The `f` on the end makes the literal a `float`.

```c
    float pi_small = 3.141592653589793f;
    double pi_big = 3.141592653589793;
```

The same sixteen digits, stored in two boxes of different sizes. The first literal ends in `f`, so it is a `float`, and it goes into a 4-byte box. The second has no `f`, so it is a `double`, and it goes into an 8-byte box. The `float` cannot keep all sixteen digits. The compiler quietly stores the nearest value that fits.

```c
    printf("--- Numbers with a fraction ---\n");
    printf("Speed: %f\n", speed);
```

The title, then `speed` with plain `%f`. Plain `%f` always gives six places after the point, so this prints `4.500000`.

```c
    printf("Speed with two places: %.2f\n", speed);
```

The same box, with `%.2f`. This prints `4.50`. The value did not change. Only the way of showing it did.

```c
    printf("Pi in a float:  %.15f\n", pi_small);
    printf("Pi in a double: %.15f\n", pi_big);
}
```

Print both copies of pi with `%.15f`: fifteen places after the point. That is far more than a `float` can keep, and that is the point. These two lines let you see where the `float` goes wrong. There are two spaces after `float:` so that the two numbers line up under each other in the output.

#### `values_chars`

```c
void values_chars(void)
{
    char grade = 'A';
```

Make a `char` box called `grade` and put the character `A` in it. Single quotes. What really goes into the box is the number 65.

```c
    printf("--- Letters ---\n");
    printf("Grade: %c\n", grade);
```

The title, then `grade` with `%c`. `%c` says "show this number as the character it stands for." It prints `A`.

```c
    printf("Grade as a number: %d\n", grade);
```

The same box with `%d`. `%d` says "show this as a whole number." It prints `65`. One box, two ways of looking at it.

```c
    grade = grade + 1;
```

Math on a letter. Read the right side first: the value in `grade` is 65, plus 1 is 66. Store 66 back in `grade`. In ASCII, 66 is `B`.

```c
    printf("Next grade: %c\n", grade);
}
```

Print `grade` as a character again. It now prints `B`.

#### `values_math`

```c
void values_math(void)
{
    const int coin_points = 10;
```

Make a locked `int` called `coin_points` that holds `10`: the worth of one coin. Because of `const`, no later line can change it. It must be initialized here, because this is the only chance.

```c
    int score = 250;
    int coins = 7;
```

Two ordinary `int` boxes. Notice the name `score`. There was a `score` in `values_ints` too. They are **two different boxes**. A variable belongs to the function it is made in, and it is gone when that function ends. So each function can use whatever names it likes. Week 3 has more to say about this.

```c
    printf("--- Math ---\n");
    printf("Coins are worth: %d\n", coins * coin_points);
```

The title, then an expression as the value. `coins * coin_points` is worked out first: 7 times 10 is 70. Then `70` fills the `%d`. Nothing is stored. The answer is used once and then forgotten.

```c
    printf("Score plus coins: %d\n", score + coins * coin_points);
```

Two operators in one expression. `*` has higher precedence than `+`, so the multiplying is done first: 7 times 10 is 70, and then 250 plus 70 is `320`. This is the answer a game wants: the score, plus the worth of the coins.

```c
    printf("With brackets: %d\n", (score + coins) * coin_points);
```

The same values with brackets around the sum. The brackets go first: 250 plus 7 is 257. Then 257 times 10 is `2570`. This line is here to show how much the order matters.

```c
    printf("Score after a penalty: %d\n", score - 75);
}
```

Subtraction: 250 minus 75 is `175`. Notice that `score` is still 250 after this line. `score - 75` only works out an answer. To change the box you would have to assign: `score = score - 75;`.

#### `values_divide`

```c
void values_divide(void)
{
    int coins = 7;
    int players = 2;
```

Two `int` boxes: seven coins to share between two players.

```c
    float meters = 7.0f;
    float seconds = 2.0f;
```

Two `float` boxes with the **same numbers**, 7 and 2, but as measurements: seven meters walked in two seconds. A literal needs a decimal point to be a number with a fraction, so they are written `7.0f` and `2.0f`.

```c
    printf("--- Division ---\n");
    printf("Coins each: %d\n", coins / players);
```

The title, then `int / int`. Seven divided by two is 3.5, but both sides are `int`, so the `.5` is thrown away. It prints `3`.

```c
    printf("Coins left over: %d\n", coins % players);
```

The remainder. Two players with 3 coins each is 6 coins, and 7 minus 6 leaves `1`.

```c
    printf("Speed: %.2f\n", meters / seconds);
}
```

`float / float`. Both sides are `float`, so the fraction is kept: 3.5. With `%.2f` it prints `3.50`. Speed is distance divided by time, so this player moves at 3.5 meters each second.

#### `values_sizes`

```c
void values_sizes(void)
{
    int health = 100;
```

One `int` box, to show that `sizeof` works on a variable as well as on a type. It is a third box called `health`, separate from the one in `values_ints`.

```c
    printf("--- Sizes ---\n");
    printf("char: %zu byte\n", sizeof(char));
```

The title, then the size of a `char`. `sizeof(char)` is worked out by the compiler, and the answer, `1`, fills the `%zu`. The word after it is `byte`, not `bytes`, because there is only one.

```c
    printf("int: %zu bytes\n", sizeof(int));
    printf("float: %zu bytes\n", sizeof(float));
    printf("double: %zu bytes\n", sizeof(double));
```

The same question for the other three types. On your Mac the answers are `4`, `4` and `8`.

```c
    printf("health: %zu bytes\n", sizeof(health));
}
```

`sizeof` with a variable in the brackets. `health` is an `int`, so the answer is `4`. `sizeof` does not look at the value in the box. It only cares about the type.

#### `values_overflow`

```c
void values_overflow(void)
{
    char small = 127;
```

A `char` box holding the number 127: the biggest value a `char` can hold on your Mac. A `char` is a 1-byte number, so you may give it a number directly, with no quotes.

```c
    int big = 2147483647;
```

An `int` box holding the biggest value an `int` can hold.

```c
    printf("--- Limits ---\n");
    printf("Biggest char: %d\n", small);
```

The title, then `small` printed as a number with `%d`. It prints `127`.

```c
    small = small + 1;
```

One more than the biggest. Read the right side first: 127 plus 1 is 128. Then the store: 128 does not fit in a `char`, so the box rolls over to its smallest value.

```c
    printf("One more: %d\n", small);
```

Print `small` again. It prints `-128`.

```c
    printf("Biggest int: %d\n", big);
}
```

Print the biggest `int`: `2147483647`. The program does **not** add one to this box, because the C rules make no promise about what would happen.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: run every part of the values module in turn.
 * Created: 2026-12-30
 */

#include "values.h"

/**
 * @brief Program entry point. Shows each kind of value, one part at a time.
 * @return Zero when the program ends well.
 */
int main(void)
{
    values_ints();
    values_floats();
    values_chars();
    values_math();
    values_divide();
    values_sizes();
    values_overflow();
    return 0;
}
```

### Breaking Down the Code: `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: main.c
 * Desc: The program's start: run every part of the values module in turn.
 * Created: 2026-12-30
 */

```

The file header for `main.c`.

```c
#include "values.h"
```

Paste in the header, so the compiler knows that the seven `values` functions exist. Notice what is **not** here: `#include <stdio.h>`. `main.c` never uses `printf` itself, so it does not need it. A file includes only what it uses.

```c
/**
 * @brief Program entry point. Shows each kind of value, one part at a time.
 * @return Zero when the program ends well.
 */
```

The instruction sheet for `main`. `main` has no header of its own, so its comment sits right above it.

```c
int main(void)
{
```

`main` is the function the computer runs first when your program starts. The `int` at the front means it hands a whole number back when it ends.

```c
    values_ints();
    values_floats();
    values_chars();
```

Run the first three functions, one after the other. Writing a function's name followed by `()` and a semicolon runs it. The computer goes to `values.c`, runs every line of `values_ints`, and comes back here. Then it does the same for `values_floats`, and then for `values_chars`.

```c
    values_math();
    values_divide();
    values_sizes();
    values_overflow();
```

Run the other four, in order. The order of these seven lines is the order of the output. Swap two lines and two parts of the output swap.

```c
    return 0;
}
```

End `main` and hand `0` back to macOS. Zero means "the program ended well." Count the lines in the body: seven calls and one `return`. That is eight, the most this book allows.

### `Makefile`

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# make        builds the values program with Clang.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := values

# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra

# Every C file of the program, and the header they share
SOURCES := main.c values.c
HEADERS := values.h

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
PROGRAM := values
```

A Makefile has variables too. This one is called `PROGRAM`, and it holds the word `values`. Later lines write `$(PROGRAM)` to use it. Notice that a Makefile variable has no type. Types are a C idea.

```makefile
# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra
```

`CC` is the compiler to run. `CFLAGS` holds the options to give it. `-std=c17` says to use the 2017 version of the C rules. `-Wall -Wextra` turn on the warnings, such as the one about `%f` in Part 4. Without them, the compiler would stay quiet about many mistakes.

```makefile
# Every C file of the program, and the header they share
SOURCES := main.c values.c
HEADERS := values.h
```

`SOURCES` lists every `.c` file of the program. `HEADERS` lists the header.

```makefile
# Build the program by default
all: $(PROGRAM)
```

This says: "to make `all`, first make `values`." It is the first one in the file, so it is what runs when you type just `make`.

```makefile
# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@
```

The lines that do the work. The first says: "`values` is built from `main.c`, `values.c` and `values.h`." If any of those three is newer than `values`, the second line runs. If none is, there is nothing to do.

The second line is the command. `$@` means "the thing being built", which is `values`. With the variables filled in, the line becomes:

```
cc -std=c17 -Wall -Wextra main.c values.c -o values
```

> **Watch out:** the command line in a Makefile must start with a real **Tab**, not spaces. If you use spaces, `make` stops with `missing separator`.

```makefile
# Remove the program that was built
clean:
	rm -f $(PROGRAM)
```

What `make clean` does: delete the built program. `rm` removes a file, and `-f` means "do not complain if it is not there."

```makefile
# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

`all` and `clean` are names of jobs, not names of files. This line tells `make` so. Without it, if a file called `clean` ever appeared in the folder, `make clean` would decide there was nothing to do.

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
# Clang compiles main.c and values.c and links them into one
# program called values that you can run. This does the same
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
PROGRAM="values"
SOURCES="main.c values.c"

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
PROGRAM="values"
SOURCES="main.c values.c"
```

Three shell variables. `HERE` is worked out, not typed: `$0` is the path of the script, `dirname` takes the folder part, and `cd` then `pwd` turn it into a full path. So `HERE` is always the folder the script lives in. `PROGRAM` and `SOURCES` mean the same as in the Makefile.

```bash
# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"
```

Move into the week's folder, so the script works no matter where you run it from. Then run the same command as the Makefile. `$SOURCES` has no quotes around it on purpose: the shell must split it into two words, `main.c` and `values.c`.

```bash
# Say that the build worked
echo "Built: $PROGRAM"
```

Print one line to say it worked. Because of `set -e`, this line is reached only if the compile succeeded.

---

## Part 9: Build and Run It

### Step 1: Go to the folder

Open Terminal and move into the week's folder:

```
cd WEEK002
```

### Step 2: Build

```
make
```

`make` prints the command it runs:

```
cc -std=c17 -Wall -Wextra main.c values.c -o values
```

No warnings and no errors. If you see any, compare your files with the listings above, character by character. The most common slips this week are a missing semicolon, a `%d` where a `%f` should be, and double quotes around a `char`.

### Step 3: Predict, then run

> **Stop and predict:** before you run it, write down what you expect for each of these. What is the health after the hit? What does `7 / 2` print with two `int` values? What does 127 plus 1 print?

```
./values
```

```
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
--- Limits ---
Biggest char: 127
One more: -128
Biggest int: 2147483647
```

Seven titles, one from each function, in the order `main` ran them.

### Step 4: Check the output against the code

| Output | Where it came from | Why |
| ------ | ------------------ | --- |
| `Health after a hit: 65` | `health = health - 35;` | 100 - 35 |
| `Speed: 4.500000` | `%f` | Plain `%f` shows six places |
| `Speed with two places: 4.50` | `%.2f` | Two places, same value |
| `Pi in a float:  3.141592741012573` | `float pi_small` | Right for seven digits, then wrong |
| `Grade as a number: 65` | `%d` with a `char` | `A` is 65 in ASCII |
| `Next grade: B` | `grade = grade + 1;` | 65 + 1 is 66, which is `B` |
| `Score plus coins: 320` | `score + coins * coin_points` | 7 × 10 first, then + 250 |
| `With brackets: 2570` | `(score + coins) * coin_points` | 250 + 7 first, then × 10 |
| `Coins each: 3` | `coins / players` | `int / int` throws the `.5` away |
| `Coins left over: 1` | `coins % players` | 7 is 3 twos, with 1 left over |
| `Speed: 3.50` | `meters / seconds` | `float / float` keeps the fraction |
| `One more: -128` | `small = small + 1;` | The `char` box rolled over |

The numbers `65`, `320`, `2570` and `-128` were not typed anywhere in your files. The computer worked them out.

### Step 5: See `make` skip work

Run `make` a second time without changing anything:

```
make
```

```
make: Nothing to be done for `all'.
```

`values` is newer than `main.c`, `values.c` and `values.h`, so `make` does nothing. Change any of the three files, and `make` builds again.

### Step 6: The other way to build

The script does the same job:

```
./build.sh
```

```
Built: values
```

### Step 7: Clean up

```
make clean
```

```
rm -f values
```

The built program is gone. Your source files are untouched. You can always build it again.

---

## Part 10: Watch It Run: Change a Value, Change the Game

This week's program prints text, so there is no picture to look at. Instead, watch what a change to one value does to the output.

### Change the worth of a coin

Open `values.c`. In `values_math`, change one number:

```c
    const int coin_points = 25;
```

> **Stop and predict:** three lines of the Math part use `coin_points`. What will each one print now? One line does not use it. Which?

Build and run again:

```
make
./values
```

This is the Math part of the new output:

```
--- Math ---
Coins are worth: 175
Score plus coins: 425
With brackets: 6425
Score after a penalty: 175
```

| Line | Before (10) | After (25) | Why |
| ---- | ----------- | ---------- | --- |
| Coins are worth | 70 | 175 | 7 × 25 |
| Score plus coins | 320 | 425 | 250 + 175 |
| With brackets | 2570 | 6425 | 257 × 25 |
| Score after a penalty | 175 | 175 | It does not use `coin_points` |

You changed **one** number in **one** place, and three answers changed with it. That is what a named value buys you. If the program had the plain number `10` written three times, you would have had to find and fix all three.

Put the number back to `10` before you go on.

### Hit the player too hard

In `values_ints`, make the hit bigger than the health:

```c
    health = health - 120;
```

Build and run. This is the first part of the new output:

```
--- Whole numbers ---
Health: 100
Score: 250
Health after a hit: -20
```

Health of minus twenty. The math is right: 100 minus 120 really is -20. But in a game, health below zero makes no sense. The player should be out at zero.

The program has no way to know that. It does arithmetic, and that is all it does. To say "**if** the health is below zero, the game is over," a program has to make a decision. That is the subject of Week 4.

Put the `35` back before you go on.

### How the game uses the same ideas

Open `engine/game.h`, the finished game's main header, and look for these lines:

```c
#define HEALTH_MAX 100
```

```c
    float health;             // The player's health, from HEALTH_MAX down.
    int score;                // Points earned for destroying drones.
```

You can already read most of this.

- `float health;` declares a `float` called `health`. The game uses a `float` here, not an `int`, because a drone drains your health a little at a time, many times a second, and those small amounts have fractions.
- `int score;` declares an `int` called `score`. Points are counted, so they are whole numbers.
- `HEALTH_MAX` is a number with a name, like `coin_points`. It is made in a different way, with `#define`, which you will meet next week.

And in `engine/player.h`:

```c
#define PLAYER_SPEED 4.0f
```

A speed, in meters each second, written as a `float` literal with an `f` on the end. This week's `speed` variable is `4.5f`. The game's is `4.0f`. It is the same kind of value.

A game is mostly this: boxes that hold numbers, and arithmetic that changes them many times each second. The health bar on the screen is one `float`, drawn as a rectangle. The score is one `int`, drawn as digits. You now know what those boxes are.

---

## Your Turn

Do these in order. Build with `make` after each one, and fix every warning before you move on. Predict the output **before** you run.

1. **Easy.** In `values_ints`, start `health` at `80` and make the hit `50`. What are the first and the last `Health` lines now?

2. **Easy.** In `values_floats`, change the `%.2f` in the "two places" line to `%.1f`. Run it. Then change it to `%.3f` and run it again. Put it back to `%.2f`.

3. **Medium.** In `values_chars`, change `'A'` to `'a'`, a small letter. What number is a small `a`? What is the next grade?

4. **Medium.** In `values_divide`, share `10` coins between `3` players, and walk `10.0f` meters in `4.0f` seconds. Work out all three answers on paper first.

5. **Medium.** Break it on purpose, three times, and read what the compiler says. Undo each change before you make the next one.
   - In `values_math`, add the line `coin_points = 25;` right after `int coins = 7;`. Is it an error or a warning?
   - In `values_ints`, change `"Health: %d\n"` to `"Health: %f\n"`. Is it an error or a warning? Run the program anyway. What does it print for the health?
   - In `values_ints`, delete the line `score = 250;`. What does the compiler say? Run it anyway. What score do you get?

6. **Game.** Write an eighth function, `values_player`, that prints the numbers a game shows about its player. Use a `const int max_health` of `100`, an `int health` of `65`, an `int lives` of `3`, a `float speed` of `4.5f` and a `char rank` of `'B'`. Make it print:

   ```
   --- Player ---
   Health: 65 of 100  Lives: 3
   Speed: 4.5  Rank: B
   ```

   You need three things: a comment and a line for it in `values.h`, its body in `values.c`, and a line in `main` to run it. Copy the shape of the functions that are already there. `main` already has eight lines, which is the limit, so put `values_player();` **in place of** `values_sizes();`.

7. **Hard.** Write `values_clock`. A player has played for `200` seconds. Print the time as minutes and seconds, using a `const int minute` of `60`, one `/` and one `%`:

   ```
   --- Clock ---
   Seconds played: 200
   Time: 3 min 20 s
   ```

   Run it from `main` in place of `values_overflow();`.

---

## Review

1. What three things does every variable have?
2. What is the difference between declaring, assigning and initializing?
3. What does a variable hold between `int score;` and `score = 250;`?
4. Why does `float speed = 4.5f;` have an `f` at the end of the number?
5. How many bytes is each of `char`, `int`, `float` and `double` on your Mac? How do you find out?
6. Which format specifier prints an `int`? A `float` with two places? A `char`? The answer from `sizeof`?
7. What does `7 / 2` give when both numbers are `int`? What does `7 % 2` give?
8. What does `250 + 7 * 10` give, and why? How do you make the adding happen first?
9. What is overflow? What did the program print for 127 plus 1 in a `char`?
10. What does `const` do, and what happens if you assign to a `const` variable?

The answers are at the end of the book.

---

## Key Takeaways

1. A variable is a named box in memory. It has a name, a type and a value. Only the value can change.
2. Declaring makes the box. Assigning puts a value in. Initializing does both at once, and it is the safer habit.
3. A box that has been declared but not given a value holds junk. Never read it.
4. `=` means "put the right side into the left side." `health = health - 35;` reads the box, does the math, and stores the answer back.
5. `int` is for counting, `float` is for measuring, `double` is a more exact `float`, and `char` is one character.
6. A `char` is really a small number. `'A'` is 65. The format specifier decides whether you see the letter or the number.
7. `sizeof` tells you how many bytes a type takes. On your Mac: `char` 1, `int` 4, `float` 4, `double` 8.
8. The format specifier must match the type: `%d` for `int`, `%f` or `%.2f` for `float` and `double`, `%c` for `char`, `%zu` for `sizeof`.
9. `*`, `/` and `%` are done before `+` and `-`. Brackets go first of all.
10. `int / int` throws the fraction away. `%` gives what is left over.
11. Every box has a limit. Going past it is overflow. Pick a type that is big enough.
12. `const` locks a value and gives a number a name. Good names say what a value means.
13. A warning is a bug that the compiler found for you. Fix every one.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Address** | The number of one byte in memory, which says where it is. |
| **ASCII** | The table that gives every character a number, such as 65 for `A`. |
| **Assign** | To put a value into a variable that already exists, with `=`. |
| **Assignment operator** | The `=` sign. It stores the value on its right in the variable on its left. |
| **Bit** | One switch that is either `0` or `1`. Eight bits make a byte. |
| **Body** | The code of a function, between `{` and `}`. |
| **Byte** | The smallest box that memory is divided into. It can hold one of 256 values. |
| **`char`** | The type for one character. It takes 1 byte. |
| **Character** | One letter, digit or sign, such as `A`, `7` or `?`. |
| **Comment** | A note for people in the code. The compiler skips it. |
| **`const`** | A keyword that locks a variable, so its value cannot be changed after it is initialized. |
| **Declare** | To tell the compiler the type and the name of a new variable. |
| **`double`** | The type for a number with a fraction, kept to about 15 digits. It takes 8 bytes. |
| **Expression** | A piece of code that works out to a value, such as `coins * 10`. |
| **`float`** | The type for a number with a fraction, kept to about 7 digits. It takes 4 bytes. |
| **Format specifier** | A code in a format string, such as `%d`, that says where a value goes and how to show it. |
| **Format string** | The text in double quotes that is the pattern for a `printf` line. |
| **Function** | A named block of code that you run by writing its name. Week 3 covers it fully. |
| **Hexadecimal** | A way of counting with sixteen digits, used for addresses. It is marked with `0x`. |
| **Identifier** | The compiler's word for a name. |
| **Initialize** | To declare a variable and give it its first value in one statement. |
| **`int`** | The type for a whole number. It takes 4 bytes on your Mac. |
| **Integer division** | Division of one `int` by another. The fraction is thrown away. |
| **Keyword** | A word that C already owns, such as `int` or `return`. It cannot be used as a name. |
| **Literal** | A value typed straight into the code, such as `100`, `4.5f` or `'A'`. |
| **Magic number** | A plain number in the code with no name to say what it is for. |
| **Memory** | Where a running program keeps its values. |
| **Module** | A `.h` file and a `.c` file that belong together, such as `values.h` and `values.c`. |
| **Name** | The word you write to use a variable. |
| **Newline** | `\n`: the character that moves to the start of the next line. |
| **Operator** | A sign that does a job with values, such as `+` or `=`. |
| **Overflow** | What happens when a value is too big for its box. |
| **Placeholder** | Another word for a format specifier: it holds the place for a value. |
| **Precedence** | The order in which operators are done. `*` goes before `+`. |
| **Remainder** | What is left over after a whole-number division. The `%` operator gives it. |
| **`sizeof`** | An operator that gives the number of bytes a type or a variable takes. |
| **snake_case** | A way of writing names in small letters with `_` between the words. |
| **Statement** | One full instruction in C, ending in a semicolon. |
| **String** | A piece of text in double quotes, such as `"A"`. Week 9 covers it. |
| **Type** | The kind of value a variable holds. It sets the size of the box and how to read it. |
| **Undefined behavior** | Something the C rules make no promise about. A correct program avoids it. |
| **Value** | What is in a variable right now. |
| **Variable** | A named box in memory that holds one value. |
| **Warning** | A message from the compiler about code that builds but is probably wrong. |

---

Next: [Week 2a — Every Line and Every Step in LLDB](WEEK002a.md).
