# Week 4: Making Decisions: if, else, and Comparisons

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

- Say what a **condition** is, and how C decides whether it is true or false
- Use the six **comparison operators** `<`, `>`, `<=`, `>=`, `==` and `!=`
- Tell `=` from `==`, and read the compiler's warning when you mix them up
- Make a program **choose** with `if`, `else` and an `else if` chain
- Keep a function flat with an **early return** instead of nested `if`s
- Join conditions with the **logical operators** `&&`, `||` and `!`
- Explain **short-circuit evaluation**: when C skips the second half of a condition
- Read a `switch`, a **ternary operator**, and real decision code from the finished game

This week belongs to **Chapter 4: Making decisions** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 3

Last week you wrote your own **functions**. A function has a return type, a name, parameters and a body. You call it by writing its name and round brackets.

```c
int greet_bonus(int coins)
{
    return coins * GREET_COIN_POINTS;
}
```

You also split a program into three files:

| File | Holds |
| ---- | ----- |
| `greet.h` | The declarations, each with a Doxygen comment, and the `#define` constants |
| `greet.c` | The definitions: the bodies |
| `main.c` | `main`, which calls the functions |

And you met the rule of this book: **no function body is longer than eight lines.**

But look at what every one of those functions did. It ran its lines from the top to the bottom, every line, every time. `greet_bonus(3)` and `greet_bonus(300)` ran exactly the same lines. Only the numbers were different.

A game cannot work like that. Is the player close enough to open the door? Has the player found every piece? Is there any health left? Each of those is a question, and what the game does next depends on the answer. This week your programs learn to ask a question and **choose**.

---

## Part 1: Conditions and Truth

### What is a decision?

Think of a fork in a path. You stand at the fork and ask one question: "Is the bridge open?" If the answer is yes, you go left, over the bridge. If the answer is no, you go right, the long way round. You never take both paths.

```
                        +---------------------+
                        | Is the bridge open? |
                        +---------------------+
                          |                 |
                        yes                 no
                          |                 |
                          v                 v
                 +----------------+   +----------------+
                 | cross the      |   | walk the long  |
                 | bridge         |   | way round      |
                 +----------------+   +----------------+
                          |                 |
                          +--------+--------+
                                   |
                                   v
                            carry on walking
```

A program does the same. It reaches a line that asks a question. It takes one path or the other. Then the paths join again, and the program carries on.

### What is a condition?

A **condition** is a question that has only two possible answers: **true** or **false**. In C you write a condition inside round brackets after the word `if`:

```c
if (age < 5) {
    printf("free\n");
}
```

Here the condition is `age < 5`. Read it as a question: "Is `age` less than 5?"

| If `age` is | The condition `age < 5` is | So the `printf` |
| ----------- | -------------------------- | --------------- |
| `3` | true | runs |
| `5` | false | is skipped |
| `40` | false | is skipped |

### How does C store true and false?

Here is a surprise. C has no special "yes" and "no" inside. It uses plain whole numbers:

| Answer | The number C uses |
| ------ | ----------------- |
| False | `0` |
| True | `1` |

A comparison such as `5 > 3` is a piece of math, like `5 + 3`. It has an answer, and the answer is an `int`. `5 + 3` gives `8`. `5 > 3` gives `1`.

> **Try it:** you can print the answer to a comparison with `%d`. Put these four lines at the top of `main` in any program that includes `<stdio.h>`, build it and run it.

```c
    printf("%d\n", 5 > 3);
    printf("%d\n", 5 < 3);
    printf("%d\n", 5 == 5);
    printf("%d\n", 5 != 5);
```

```
1
0
1
0
```

"Is 5 greater than 3?" Yes: `1`. "Is 5 less than 3?" No: `0`. That is all a condition is: a sum whose answer is `1` or `0`.

### Zero is false, everything else is true

Now the other direction. When `if` looks at the number in its brackets, it follows one simple rule:

```
+-------------------------------------------------+
|   0               means   FALSE                 |
|   any other number means  TRUE                  |
+-------------------------------------------------+
```

Not only `1`. **Any** number that is not zero counts as true: `7`, `100`, even `-1`.

```c
    if (7) {
        printf("7 counts as true\n");
    }
    if (-1) {
        printf("-1 counts as true\n");
    }
    if (0) {
        printf("0 counts as true\n");
    }
```

```
7 counts as true
-1 counts as true
```

The third `printf` never ran, because `0` is false.

This rule matters, because it lets you use a plain `int` as a yes-or-no value. A variable used that way is called a **flag**. The finished game has a flag called `won`. It holds `0` while you are still playing and `1` once you have won. Then the game can simply write:

```c
if (won) {
```

Read that as "if won is true", which means "if `won` is not zero".

| Value of `won` | `if (won)` |
| -------------- | ---------- |
| `0` | False: the body is skipped |
| `1` | True: the body runs |

> **Look deeper:** C does have a type called `bool` with the words `true` and `false`, in the header `<stdbool.h>`. Underneath, they are still the numbers 1 and 0. The game in this book uses plain `int` flags, so this book does too.

---

## Part 2: Comparing Two Values

### The six comparison operators

An **operator** is a sign that does a job on the values next to it. You know the math operators `+`, `-`, `*` and `/` from Week 2. A **comparison operator** compares two values and gives `1` for true or `0` for false. There are six.

| Operator | Read it as | Example | Answer |
| -------- | ---------- | ------- | ------ |
| `<` | is less than | `3 < 5` | `1` (true) |
| `>` | is greater than | `3 > 5` | `0` (false) |
| `<=` | is less than or equal to | `5 <= 5` | `1` (true) |
| `>=` | is greater than or equal to | `4 >= 5` | `0` (false) |
| `==` | is equal to | `5 == 5` | `1` (true) |
| `!=` | is not equal to | `5 != 5` | `0` (false) |

Four of them are written with two signs, because a keyboard has no single key for "less than or equal to". The `=` always comes second: `<=` and `>=`, never `=<` or `=>`.

Comparisons work on `float` values too. This one is straight from the idea behind the game's doors:

```c
distance <= 2.6f
```

"Is the distance 2.6 meters or less?"

### `<` or `<=`? The value on the edge

The most common mistake with comparisons is being wrong by one. It happens at the edge.

Suppose children under 5 get in free. Is a child who is **exactly** 5 free?

```
   age:    3     4     5     6     7
           |     |     |     |     |
   age < 5:   true  true  FALSE false false
   age <= 5:  true  true  TRUE  false false
                         ^
                         the two only disagree here
```

`age < 5` and `age <= 5` give the same answer for every age except one: 5 itself. A value that sits right on the edge like this is called a **boundary**. When you write a comparison, always ask: "What should happen when the value is exactly equal?" When you test your program, always test the boundary. This week's program does: it sells a ticket to a 5-year-old on purpose.

### `=` is not `==`

This is the single most famous trap in C, so slow down here.

| You write | Its name | What it does |
| --------- | -------- | ------------ |
| `price = 0` | **Assignment** | Puts `0` INTO `price`. It changes the variable. |
| `price == 0` | **Equality** | Asks "is `price` equal to `0`?" It changes nothing. |

One sign stores. Two signs ask.

In math class, `=` means "is equal to". In C it does not. In C, `=` means "becomes". The question "is equal to" needs two signs: `==`.

What happens if you slip and write one sign inside an `if`? Here is one line from this week's program, written wrong on purpose:

```c
    if (price = 0) {
```

This is legal C, so it builds. But it does not ask a question. It **stores** `0` in `price`. Then `if` looks at the value that was stored, which is `0`. Zero is false. So the body never runs, no matter what `price` was. And `price` has been wrecked as well.

The compiler knows this trap. Here is its real warning:

```
ticket.c:38:15: warning: using the result of an assignment as a condition without parentheses [-Wparentheses]
   38 |     if (price = 0) {
      |         ~~~~~~^~~
ticket.c:38:15: note: place parentheses around the assignment to silence this warning
   38 |     if (price = 0) {
      |               ^  
      |         (        )
ticket.c:38:15: note: use '==' to turn this assignment into an equality comparison
   38 |     if (price = 0) {
      |               ^
      |               ==
1 warning generated.
```

Read it from the top. It names the file and line (`ticket.c:38`). It says what you did: you used "the result of an assignment as a condition". And the last note even shows the fix, with the `==` drawn under the spot where it belongs.

The program still built. Here is what the first lines of its output looked like:

```
--- Tickets ---
Age 3: $0
Age 5: $0
Age 10: $0
Age 30: $0
Age 70: $0
```

Every price is `$0`. A 30-year-old does not get in for nothing. The program is wrong, and the only clue was the warning.

> **Watch out:** a warning is not a suggestion. In this book the rule is **zero warnings**. If the compiler warns you about an `=` inside an `if`, it has almost certainly caught a real bug.

You will change this line yourself and see this warning in Part 10.

### You cannot chain comparisons

In math class you can write a chain such as 5 <= age < 18 to mean "age is from 5 up to 17". In C you cannot. The compiler stops you:

```
ticket.c:29:23: error: chained comparison 'X <= Y < Z' does not behave the same as a mathematical expression [-Wparentheses]
   29 |     else if (5 <= age < 18) {
      |                       ^
```

Why? C works from left to right. First it works out `5 <= age`, which gives `1` or `0`. Then it compares **that** `1` or `0` with `18`. Both are less than 18, so the answer would always be true. That is never what you meant.

To ask two questions at once you need a logical operator. You will meet them in Part 5. The right way to write it is:

```c
5 <= age && age < 18
```

---

## Part 3: `if`, `else` and `else if`

### The `if` statement

A **statement** is one complete instruction in C. `return 0;` is a statement. So is a call such as `greet_line();`. The **`if` statement** is an instruction that runs some other statements only when a condition is true.

```c
if (age < 5) {
    printf("free\n");
}
```

It has three parts:

```
   the word if    the condition, in ROUND brackets
        |             |
        v             v
        if      (age < 5)      {            <-- the block opens
                    printf("free\n");       <-- the body
                }                           <-- the block closes
```

| Part | In the example | What it is |
| ---- | -------------- | ---------- |
| The word `if` | `if` | Tells the compiler a decision is coming |
| The condition | `(age < 5)` | The question. It must be inside round brackets. |
| The **block** | `{ ... }` | The statements that run when the condition is true |

A **block** is a group of statements between `{` and `}`. The statements inside the block are pushed in by four more spaces, so that you can see at a glance which lines belong to the `if`.

Here is the path the program takes:

```
              |
              v
       +-------------+
       |  age < 5 ?  |
       +-------------+
         |         |
       true      false
         |         |
         v         |
   +-----------+   |
   | print     |   |
   | "free"    |   |
   +-----------+   |
         |         |
         +----+----+
              |
              v
        the next line
```

When the condition is false, the block is skipped, and nothing at all happens. The program goes straight on to the line after the closing brace.

### No semicolon after the condition

Look closely at the `if` line. There is no semicolon after the closing round bracket. A semicolon ends a statement, and the `if` statement is not finished until its block is.

If you put one there by mistake, the compiler tells you. This is what it really says when a stray semicolon is added to one line of this week's program:

```
ticket.c:38:20: warning: if statement has empty body [-Wempty-body]
   38 |     if (price == 0); {
      |                    ^
ticket.c:38:20: note: put the semicolon on a separate line to silence this warning
ticket.c:41:5: error: expected expression
   41 |     else {
      |     ^
1 warning and 1 error generated.
```

"Empty body" means: the semicolon ended the `if` right there, with nothing to do. The block below it no longer belongs to the `if`. It is just a block, and it would run every time. The error three lines later is a knock-on effect: the `else` on line 41 has lost the `if` it belonged to.

### `else`: the other path

Often you want to do one thing when the condition is true and a **different** thing when it is false. That is what **`else`** is for.

```c
if (price == 0) {
    printf("Age %d: free\n", age);
}
else {
    printf("Age %d: $%d\n", age, price);
}
```

Read it out loud: "**If** the price is zero, print free. **Else**, print the price."

```
                    |
                    v
            +---------------+
            |  price == 0 ? |
            +---------------+
              |           |
            true        false
              |           |
              v           v
       +------------+  +------------+
       | print      |  | print      |
       | "free"     |  | the price  |
       +------------+  +------------+
              |           |
              +-----+-----+
                    |
                    v
              the next line
```

Each path through an `if` is called a **branch**, like a branch of a tree. With `if` and `else` there are two branches, and **exactly one** of them runs. Never both. Never neither.

| | `if` alone | `if` with `else` |
| --- | --- | --- |
| Condition true | The block runs | The first block runs |
| Condition false | Nothing happens | The second block runs |
| How many blocks run | One or none | Always exactly one |

An `else` has no condition of its own. It does not need one. It means "in every other case".

> **Look deeper:** in this book, `else` starts on a line of its own, under the closing brace of the `if`. Some programmers write `} else {` on one line instead. The compiler does not care. A team picks one style and keeps to it, and this book's style is the one you see here.

### `else if`: more than two paths

A ticket has more than two prices. To choose between three or more paths, put another `if` right after the `else`:

```c
if (age < 5) {
    printf("free\n");
}
else if (age < 18) {
    printf("child\n");
}
else {
    printf("adult\n");
}
```

This is called an **`else if` chain**. Here is how the computer reads one:

1. Test the first condition. If it is true, run that block and **skip all the rest**.
2. If not, test the next condition. If it is true, run that block and skip the rest.
3. Keep going down the chain.
4. If no condition was true, run the `else` block at the end, if there is one.

```
          |
          v
    +-----------+  true   +----------------+
    | age < 5 ? | ------> | print "free"   | ----+
    +-----------+         +----------------+     |
          | false                                |
          v                                      |
    +-----------+  true   +----------------+     |
    | age < 18? | ------> | print "child"  | ----+
    +-----------+         +----------------+     |
          | false                                |
          v                                      |
    +----------------+                           |
    | print "adult"  |                           |
    +----------------+                           |
          |                                      |
          +<-------------------------------------+
          |
          v
    the next line
```

The big idea: **the first true condition wins, and only one block runs.**

Follow three ages down the chain:

| `age` | `age < 5`? | `age < 18`? | Block that runs |
| ----- | ---------- | ----------- | --------------- |
| `3` | true | not tested | "free" |
| `10` | false | true | "child" |
| `30` | false | false | "adult" (the `else`) |

Look at the row for age `3`. The second condition, `3 < 18`, is also true. But it was **never tested**. The first condition won, and the chain was over.

### What the second condition really means

Look at the second line of the chain again:

```c
else if (age < 18) {
```

It says only `age < 18`. It does not say "5 or more". It does not have to. The program can only reach this line when the first condition was **false**, so `age` is already known to be 5 or more. Each line of a chain gets to assume that every line above it failed.

```
   age:   0 .... 4 | 5 ............ 17 | 18 ...........
                   |                   |
   age < 5  -------+                   |
   catches these                       |
                    else if (age < 18) +
                    catches what is LEFT
                    below 18                else catches
                                            everything else
```

### The order matters

Because the first true condition wins, the order of the lines changes what the program does. Here is the price chain with its two tests swapped, so that the wider test comes first:

```c
    if (age < TICKET_ADULT_AGE) {
        return TICKET_CHILD_PRICE;
    }
    else if (age < TICKET_FREE_AGE) {
        return 0;
    }
```

And here is the real output for the first two visitors:

```
--- Tickets ---
Age 3: $8
Age 5: $8
```

The 3-year-old paid $8. Why? `3 < 18` is true, so the first block won. The second test, the one that makes a ticket free, can never be reached: any age that is under 5 is also under 18. The compiler did not warn about this. It cannot read your mind.

> **Watch out:** in a chain that tests ranges, start from one end and work across in order: smallest first, or largest first. Never jump about.

### Every path must return a value

Last week you learned that a function that promises an `int` must hand one back. With `if`, a function can now take different paths. **Every** path must reach a `return`.

Here is a function with the `else` branch deleted:

```c
int ticket_adult_price(int age)
{
    if (age < TICKET_SENIOR_AGE) {
        return TICKET_ADULT_PRICE;
    }
}
```

When `age` is 70, the condition is false, the block is skipped, and the function falls off its end with nothing to hand back. The compiler sees it:

```
ticket.c:19:1: warning: non-void function does not return a value in all control paths [-Wreturn-type]
   19 | }
      | ^
```

A "control path" is one route through the function. The warning says: there is a route through this function that never hits a `return`.

---

## Part 4: Nested `if`s and the Early Return

### What is a nested `if`?

The block of an `if` can hold any statements. That includes another `if`. An `if` inside an `if` is called a **nested** `if`.

Think about the exit of the game. It opens only when three things are all true: you are alive, you are close to it, and you have every piece. With nested `if`s:

```c
void exit_try(float distance, int pieces, int health)
{
    if (health > 0) {
        if (distance <= 2.6f) {
            if (pieces >= 3) {
                printf("open, you win\n");
            }
        }
    }
}
```

This works. But look at its shape. Each new question pushes the code four more spaces to the right. The line that does the real work is buried three levels deep, and under it is a staircase of closing braces. To know when that `printf` runs, you must hold three conditions in your head at once.

```
   if ............................ level 1
       if ........................ level 2
           if .................... level 3
               the real work       <-- buried
           }
       }
   }
```

With five questions it would be five levels. Programmers call this shape "the pyramid", and they do not mean it kindly.

### The early return

There is a flatter way. Turn each question around. Instead of asking "may I go on?", ask "must I stop?" If the answer is yes, leave the function at once.

Last week you learned that `return` **ends the function**. It can do that from anywhere, not only from the last line. A `void` function hands nothing back, so its `return` is written with nothing after it: `return;`.

```c
void exit_try(float distance, int pieces, int health)
{
    if (health <= 0) return;
    if (distance > 2.6f) return;
    if (pieces < 3) return;
    printf("open, you win\n");
}
```

A `return` that leaves a function before its last line is called an **early return**. A check at the top of a function that turns away the cases it cannot handle is called a **guard**. Think of three guards standing in a row at a gate. Each one checks one thing. If any guard says no, you are sent away. If you get past all three, you are in.

```
          |
          v
   +--------------+  yes
   | no health?   | ------> return  (leave)
   +--------------+
          | no
          v
   +--------------+  yes
   | too far?     | ------> return  (leave)
   +--------------+
          | no
          v
   +--------------+  yes
   | piece        | ------> return  (leave)
   | missing?     |
   +--------------+
          | no
          v
   +--------------+
   | open the     |
   | exit         |
   +--------------+
```

Both versions do exactly the same thing. Here is the real output of calling the nested one and then the flat one, each with a distance of 2.0, 3 pieces and 80 health:

```
open, you win
open, you win
```

Called with only 2 pieces, neither of them prints anything.

But compare them side by side:

| | Nested `if`s | Early returns |
| --- | --- | --- |
| Deepest level of the code | 4 levels in | 1 level in |
| Where the real work is | Buried in the middle | On the last line, in plain sight |
| To add a fourth check | Wrap everything in one more level | Add one more line |
| How you read it | All conditions at once | One condition at a time, then forget it |

Notice how each condition was turned around when the code was flattened:

| "May I go on?" (nested) | "Must I stop?" (guard) |
| ----------------------- | ---------------------- |
| `health > 0` | `health <= 0` |
| `distance <= 2.6f` | `distance > 2.6f` |
| `pieces >= 3` | `pieces < 3` |

Each pair is a pair of opposites. The opposite of `>` is `<=`, not `<`. The opposite of `<=` is `>`. If you get this wrong, you get the boundary wrong.

### The one-line `if`

Look again at the guards:

```c
    if (health <= 0) return;
```

There are no braces. C lets you leave the braces off when the body of an `if` is **exactly one statement**. This book uses that short form for one job only: a guard whose whole body is a `return`. You will see many lines like this in the game. For everything else, this book writes the braces.

> **Watch out:** without braces, an `if` owns **one** statement and no more. If you add a second line under it and push it in to look as if it belongs, it does not belong. It runs every time. When in doubt, write the braces.

### Why this book's functions stay flat

Remember the eight-line rule. A three-way `else if` chain with braces is already nine lines:

```c
    if (a) {            // 1
        ...             // 2
    }                   // 3
    else if (b) {       // 4
        ...             // 5
    }                   // 6
    else {              // 7
        ...             // 8
    }                   // 9
```

So in this book a long chain cannot live in one function. That is on purpose. It pushes you to do two good things:

- Split a big decision into small functions, each with a name that says what it decides.
- Use early returns, so that each line settles one case and moves on.

You will see both in this week's code.

---

## Part 5: Joining Conditions with `&&`, `||` and `!`

### What is a logical operator?

Sometimes one question is not enough. "Is the exit in reach **and** do I have every piece?" "Has the player won **or** run out of health?" "Is the exit **not** in reach?"

The words *and*, *or* and *not* join yes-or-no answers together. In C they are the three **logical operators**.

| Operator | Name | Read it as | True when |
| -------- | ---- | ---------- | --------- |
| `&&` | **AND** | "and" | **Both** sides are true |
| `\|\|` | **OR** | "or" | **At least one** side is true |
| `!` | **NOT** | "not" | The value after it is **false** |

The `|` sign is on the key above Return, with Shift held down. Both `&&` and `||` are written with **two** signs.

### AND: both must be true

```c
in_reach && has_all
```

Think of a door with two locks. It opens only when **both** locks are open.

A **truth table** is a table that lists every possible mix of inputs and the answer for each. Here is the truth table for `&&`:

| `a` | `b` | `a && b` |
| --- | --- | -------- |
| 0 | 0 | 0 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | **1** |

Only the last row is true. In game words:

| Exit in reach? | Every piece collected? | Exit opens? |
| -------------- | ---------------------- | ----------- |
| No | No | No |
| No | Yes | No |
| Yes | No | No |
| Yes | Yes | **Yes** |

### OR: one is enough

```c
won || down
```

Think of a room with two light switches by two doors. The light is on if **either** switch is on.

| `a` | `b` | `a \|\| b` |
| --- | --- | ---------- |
| 0 | 0 | 0 |
| 0 | 1 | **1** |
| 1 | 0 | **1** |
| 1 | 1 | **1** |

Only the first row is false. In game words: the game is over if you have won, or if you are out of health. One is enough.

> **Watch out:** in everyday speech, "or" often means one but not both: "tea or coffee?" In C, `||` is also true when **both** sides are true. Look at the last row.

### NOT: flip it

```c
!in_reach
```

`!` goes in front of one value and flips it. True becomes false. False becomes true.

| `a` | `!a` |
| --- | ---- |
| 0 | **1** |
| 1 | 0 |

Read `!in_reach` as "not in reach". Read `if (!won)` as "if not won".

### See the truth tables come out of the computer

You do not have to take those tables on trust. These three lines print them:

```c
    printf("%d %d %d %d\n", 0 && 0, 0 && 1, 1 && 0, 1 && 1);
    printf("%d %d %d %d\n", 0 || 0, 0 || 1, 1 || 0, 1 || 1);
    printf("%d %d %d\n", !0, !1, !7);
```

```
0 0 0 1
0 1 1 1
1 0 0
```

The first line of output is the `&&` column, top to bottom. The second is the `||` column. The third line shows `!`. Look at its last number: `!7` is `0`. Seven is not zero, so it counts as true, and "not true" is false.

### Short-circuit evaluation

Here is something clever that C does, and you need to know about it.

Look at the truth table for `&&` once more. If the **left** side is false, the answer is false, whatever the right side is. So C does not bother to work the right side out. It skips it.

The same goes for `||`. If the **left** side is true, the answer is true, whatever the right side is. C skips the right side.

This is called **short-circuit evaluation**. ("Evaluation" means working out a value.)

| Expression | If the left side is | C does this |
| ---------- | ------------------- | ----------- |
| `a && b` | false (0) | **Skips `b`.** The answer is 0. |
| `a && b` | true | Works out `b`. The answer is whatever `b` is. |
| `a \|\| b` | true | **Skips `b`.** The answer is 1. |
| `a \|\| b` | false (0) | Works out `b`. The answer is whatever `b` is. |

```
   a && b                              a || b

   +-----+  false                      +-----+  true
   |  a  | --------> answer: 0         |  a  | --------> answer: 1
   +-----+  (b is never looked at)     +-----+  (b is never looked at)
      | true                              | false
      v                                   v
   +-----+                             +-----+
   |  b  | --> answer: b               |  b  | --> answer: b
   +-----+                             +-----+
```

Why does this matter? Because the right side can be a **function call**. If C skips the right side, that function is **never called**.

```c
return ticket_in_reach(distance) && ticket_has_all(pieces);
```

When the player is too far away, `ticket_in_reach` hands back `0`. C already knows the answer is `0`. `ticket_has_all` is not called at all. You will watch this happen in LLDB in Week 4a: a breakpoint on `ticket_has_all` that is simply never hit.

Two good things come from this:

- **Speed.** Put the cheap test on the left, and the costly test on the right only runs when it is needed.
- **Safety.** The left side can guard the right side. You will write lines such as "if there is a door, **and** that door is open" in later chapters. The second half would be a bug if there were no door, and short-circuit makes sure it is never run.

### Mixing `&&` and `||`

When `&&` and `||` are in one condition, C does the `&&` parts first, just as it does `*` before `+` in math. The order in which operators are done is called **precedence**.

You do not have to remember that. Use round brackets to say what you mean:

```c
if (won || (health <= 0 && near)) {
```

The brackets cost nothing, and a reader never has to guess. If you leave them out, the compiler warns you (`'&&' within '||'`) and asks you to add them.

---

## Part 6: A First Look at `switch` and the Ternary Operator

There are two more ways to choose in C. You will not write them often in this book, but the game uses both, so you need to be able to read them.

### What is a `switch`?

A **`switch`** picks one path by matching a whole number against a list of exact values. Think of the buttons in a lift. You press `2`, and you go straight to floor 2. Nobody asks you "is it less than 1? is it less than 2?" on the way.

```c
switch (left) {
case 1:
    printf("one piece to go\n");
    break;
case 2:
    printf("two pieces to go\n");
    break;
default:
    printf("every piece to go\n");
    break;
}
```

| Piece | Meaning |
| ----- | ------- |
| `switch (left)` | Look at the value of `left` |
| `case 1:` | If it is exactly `1`, start running here |
| **`break;`** | Stop. Jump to the closing brace of the `switch`. |
| **`default:`** | If no `case` matched, start running here |

A **`case`** is a label: a marked spot in the code. The `switch` jumps to the label that matches and starts running from there.

The same choice as an `else if` chain:

```c
if (left == 1) {
    printf("one piece to go\n");
}
else if (left == 2) {
    printf("two pieces to go\n");
}
else {
    printf("every piece to go\n");
}
```

| | `else if` chain | `switch` |
| --- | --- | --- |
| Can test | Any condition: `<`, `>=`, `&&`, ... | Only "is it exactly this whole number?" |
| Works on | Anything | Whole numbers (`int`, `char`) only |
| Best for | Ranges, such as ages | A short list of exact values |

A ticket price by age needs ranges (`age < 18`), so it cannot be a `switch`. A count of missing pieces is a short list of exact values, so it can.

### The `break` trap

A `case` label only says where to **start**. It does not say where to stop. Without a `break`, the program keeps running straight down into the next case. This is called **fall-through**.

Here is the `switch` from above with every `break` deleted, run with `left` set to `1`:

```c
switch (left) {
case 1:
    printf("one piece to go\n");
case 2:
    printf("two pieces to go\n");
default:
    printf("every piece to go\n");
}
```

```
one piece to go
two pieces to go
every piece to go
```

All three lines printed. The program jumped to `case 1:` and then fell through everything below it.

> **Watch out:** every `case` must end with a `break` or a `return`. This week's program uses `return`, which leaves the whole function, so nothing can fall through.

### What is the ternary operator?

The **ternary operator** is a tiny `if`/`else` that fits inside one line and **gives back a value**. It is written with a `?` and a `:`.

```
        condition       ?    value if true    :    value if false
            |                      |                      |
            v                      v                      v
       health > 0       ?       "alive"       :        "down"
```

Read `?` as "then" and `:` as "else": "health greater than zero, **then** alive, **else** down."

It is called "ternary" because it takes three parts. Every other operator in C takes one or two.

These two pieces of code do the same job:

```c
int price;
if (age < 65) {
    price = 12;
}
else {
    price = 6;
}
```

```c
int price = age < 65 ? 12 : 6;
```

Six lines became one. That is the good side. The bad side is that a ternary is easy to make unreadable.

| Use a ternary when | Use `if`/`else` when |
| ------------------ | -------------------- |
| You are choosing between two **values** | You are choosing between two **actions** |
| It fits easily on one line | There are more than two cases |
| Both values are simple | Either part is long, or calls for a second look |

> **Watch out:** never put a ternary inside another ternary. It is legal, and nobody can read it.

---

## Part 7: Decisions in the Real Game

Everything in this chapter is used in the finished game. Here are real functions from the `engine/` folder. You have not met every piece yet, so here are three things to know before you read them:

| You see | For now, read it as |
| ------- | ------------------- |
| `game->health` | "the game's health": the value called `health` that belongs to the game |
| `Game *game` | "the game": one bundle that holds every value the game needs |
| `static` | "private to this file" |

You will learn each of them properly in later chapters. Ignore them today and look only at the **decisions**.

### `game_hurt`: health reaching zero

This is from `engine/game.c`. It runs many times a second.

```c
static void game_hurt(Game *game, float dt)
{
    if (game->god) return;
    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
    game->health -= HURT_RATE * dt;
    if (game->health > 0.0f) return;
    game->health = 0.0f;
    game->lost = 1;
}
```

Six lines, three guards. Read it with the guards in mind.

**Line 1: `if (game->god) return;`** `god` is a flag: a cheat that makes you unbeatable. There is no comparison here, only the flag itself. If it is not zero, it is true, and the function leaves at once. Nothing below can hurt you.

**Line 2: `if (drones_touch(...) < 0) return;`** `drones_touch` is a function that hands back the number of the drone that is touching you. If no drone is touching you, it hands back `-1`. So `< 0` asks "is no drone touching me?" If so, leave. There is nothing to be hurt by.

**Line 3: `game->health -= HURT_RATE * dt;`** No decision here. We got past two guards, so a drone really is touching the player. Take some health away. (`a -= b` is a short way to write `a = a - b`.)

**Line 4: `if (game->health > 0.0f) return;`** "Is there still health left?" If so, leave. You are hurt, but alive.

**Lines 5 and 6.** Only one case can reach these lines: god mode is off, a drone is touching you, **and** your health has just dropped to zero or below. So the health is set to exactly zero, and the flag `lost` is set to `1`. Notice the single `=` in both lines. These are assignments: they store a value. They are not questions.

```
   god mode on? ------------ yes --> return
        | no
   no drone touching? ------ yes --> return
        | no
   take health away
        |
   health still above 0? --- yes --> return
        | no
   health = 0,  lost = 1
```

Why does line 4 ask `> 0.0f` and not `!= 0.0f`? Because health is taken away in small steps, and a step can jump straight **past** zero, from a little above it to a little below. A test for "exactly zero" would miss that. This is the boundary again: when a value counts down, test with `<=` or `>`, never with `==`. Your program this week does the same.

### `game_try_exit`: in reach, and every piece collected

Also from `engine/game.c`. It runs when you press E.

```c
static void game_try_exit(Game *game)
{
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
    if (items_taken(game->items, game->item_count) < game->item_count) {
        PlaySound(game->sfx.locked);
        return;
    }
    game->won = 1;
    PlaySound(game->sfx.win);
}
```

**Line 1** is a guard. `Vector3Distance` hands back how far the player is from the exit, in meters. `EXIT_RANGE` is a constant, `2.6f`. "Is the exit further away than 2.6 meters?" If so, leave. You are not close enough for E to mean anything.

**Lines 2 to 5** are a second guard, and this one has a block because it does two things. `items_taken` hands back how many pieces you have collected. "Is that less than the number of pieces in the level?" If so, play the "locked" buzz, and leave.

**Lines 6 and 7.** You got past both guards. You are in reach, and no piece is missing. The flag `won` becomes `1`, and the winning sound plays.

This is the pair of questions from Part 5, "in reach **and** has every piece", written as two guards. This week you write the same decision yourself, with `&&`.

### Three more one-liners

A flag and `||`, from `game_update` in `engine/game.c`:

```c
    if (game->won || game->lost) return;
```

"If the game is won **or** lost, leave." This one line is why nothing moves once the game is over.

A flag, `!` and `&&`, from `game_hud_end` in `engine/game.c`:

```c
    if (!game->won && !game->lost) game_hud_play(game);
```

"If **not** won **and not** lost, draw the playing display."

A guard and a ternary, from `door_toggle_near` in `engine/door.c`:

```c
    if (n < 0) return 0;
    doors[n].target = doors[n].target ? 0 : 1;
```

`n` is the number of the nearest door, or `-1` if no door is in reach. Read `doors[n]` as "door number `n`". The first line is a guard: no door, hand back `0`, done. The second line is a ternary used as a toggle. "Is the door's target not zero? Then make it `0`, else make it `1`." An open door closes, and a closed door opens.

You can read all of that now. Four weeks ago you could not.

---

## Part 8: The Code of This Week

This week's program is called `ticket`. It does three small jobs, and each one is made of decisions:

1. It works out a **ticket price** from an age.
2. It tries the game's **exit** from different distances, with different numbers of pieces.
3. It checks whether the game is **over**.

| File | What is in it |
| ---- | ------------- |
| `ticket.h` | The constants and the declarations: the list of what the `ticket` module can do |
| `ticket.c` | The definitions: the bodies of those functions |
| `main.c` | The start of the program, which calls the `ticket` functions |
| `Makefile` | The recipe that `make` follows to build the program |
| `build.sh` | A script that builds the same program without `make` |

Type each file into the `WEEK004` folder.

### `ticket.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: ticket.h
 * Desc: The list of decision functions: ticket prices, the exit and game over.
 * Created: 2026-12-30
 */

#ifndef TICKET_H
#define TICKET_H

/** Visitors younger than this get in free. */
#define TICKET_FREE_AGE 5
/** Visitors this old or older pay an adult price. */
#define TICKET_ADULT_AGE 18
/** Visitors this old or older pay the senior price. */
#define TICKET_SENIOR_AGE 65
/** The price of a child ticket, in dollars. */
#define TICKET_CHILD_PRICE 8
/** The price of an adult ticket, in dollars. */
#define TICKET_ADULT_PRICE 12
/** The price of a senior ticket, in dollars. */
#define TICKET_SENIOR_PRICE 6
/** How near the player must be to use the exit, in meters. */
#define TICKET_REACH 2.6f
/** How many pieces the player must collect to open the exit. */
#define TICKET_PIECES 3

/**
 * @brief Choose between the adult price and the senior price.
 * @param age The age of a visitor who is 18 or older, in years.
 * @return The ticket price in dollars.
 */
int ticket_adult_price(int age);

/**
 * @brief Work out the ticket price for any age.
 * @param age The age of the visitor, in years.
 * @return The ticket price in dollars; zero means free.
 */
int ticket_price(int age);

/**
 * @brief Print the ticket line for one age.
 * @param age The age of the visitor, in years.
 * @return Nothing.
 */
void ticket_show(int age);

/**
 * @brief Say whether the exit is close enough to use.
 * @param distance How far the player is from the exit, in meters.
 * @return One if the exit is in reach, else zero.
 */
int ticket_in_reach(float distance);

/**
 * @brief Say whether the player has collected every piece.
 * @param pieces How many pieces the player has collected.
 * @return One if no piece is missing, else zero.
 */
int ticket_has_all(int pieces);

/**
 * @brief Say whether the exit will open: in reach and every piece collected.
 * @param distance How far the player is from the exit, in meters.
 * @param pieces How many pieces the player has collected.
 * @return One if the exit will open, else zero.
 */
int ticket_can_exit(float distance, int pieces);

/**
 * @brief Turn a number of missing pieces into words.
 * @param left How many pieces are still missing.
 * @return A short piece of text that describes the number.
 */
const char *ticket_left_text(int left);

/**
 * @brief Print the reason the exit stays shut.
 * @param distance How far the player is from the exit, in meters.
 * @param pieces How many pieces the player has collected.
 * @return Nothing.
 */
void ticket_why_shut(float distance, int pieces);

/**
 * @brief Try the exit and print what happens.
 * @param distance How far the player is from the exit, in meters.
 * @param pieces How many pieces the player has collected.
 * @return Nothing.
 */
void ticket_exit(float distance, int pieces);

/**
 * @brief Say whether the player has run out of health.
 * @param health The health the player has left.
 * @return One if the health is zero or less, else zero.
 */
int ticket_is_down(int health);

/**
 * @brief Say whether the game has ended, by a win or by a loss.
 * @param health The health the player has left.
 * @param won One if the player has won, else zero.
 * @return One if the game is over, else zero.
 */
int ticket_game_over(int health, int won);

/**
 * @brief Print whether the game goes on for one health and one win flag.
 * @param health The health the player has left.
 * @param won One if the player has won, else zero.
 * @return Nothing.
 */
void ticket_status(int health, int won);

#endif /* TICKET_H */
```

### Breaking Down the Code: `ticket.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: ticket.h
 * Desc: The list of decision functions: ticket prices, the exit and game over.
 * Created: 2026-12-30
 */

```

The file header. It is a comment, so the compiler skips it. It tells a reader who wrote the file, what it is called and what it is for.

```c
#ifndef TICKET_H
#define TICKET_H
```

The top two lines of the include guard, as in Week 3. The first asks "is the name `TICKET_H` not defined yet?" The second defines it. If this header is pasted into the same file a second time, the first line's answer is no, and everything down to `#endif` is skipped.

```c
/** Visitors younger than this get in free. */
#define TICKET_FREE_AGE 5
/** Visitors this old or older pay an adult price. */
#define TICKET_ADULT_AGE 18
/** Visitors this old or older pay the senior price. */
#define TICKET_SENIOR_AGE 65
```

Three constants: the ages where the price changes. Each has a one-line comment above it. Read the comments closely, because they settle the boundaries. "Younger than this" means a 5-year-old is **not** free. "This old or older" means an 18-year-old **is** an adult. Without these lines, the numbers 5, 18 and 65 would be scattered through `ticket.c` with nothing to say what they mean.

```c
/** The price of a child ticket, in dollars. */
#define TICKET_CHILD_PRICE 8
/** The price of an adult ticket, in dollars. */
#define TICKET_ADULT_PRICE 12
/** The price of a senior ticket, in dollars. */
#define TICKET_SENIOR_PRICE 6
```

Three more constants: the prices. The ages and the prices are kept apart, so that you can change what a ticket costs without touching who pays it. There is no constant for "free". Free is simply `0`.

```c
/** How near the player must be to use the exit, in meters. */
#define TICKET_REACH 2.6f
/** How many pieces the player must collect to open the exit. */
#define TICKET_PIECES 3
```

Two constants for the game half of the program. `2.6f` is a `float`: the `f` on the end says so, as in Week 2. It is the same number the real game uses for its exit and its doors. `TICKET_PIECES` is the number of pieces to find.

```c
/**
 * @brief Choose between the adult price and the senior price.
 * @param age The age of a visitor who is 18 or older, in years.
 * @return The ticket price in dollars.
 */
int ticket_adult_price(int age);
```

The declaration of `ticket_adult_price`. It takes an age and hands back a price. Look at the `@param` line: it says the visitor is "18 or older". That is a promise the **caller** must keep. This function only decides between two prices, and it trusts that the younger visitors have been dealt with already.

```c
/**
 * @brief Work out the ticket price for any age.
 * @param age The age of the visitor, in years.
 * @return The ticket price in dollars; zero means free.
 */
int ticket_price(int age);
```

The declaration of `ticket_price`. This is the one that other code should call: it works for "any age". The `@return` line explains the special value: zero means free.

```c
/**
 * @brief Print the ticket line for one age.
 * @param age The age of the visitor, in years.
 * @return Nothing.
 */
void ticket_show(int age);
```

The declaration of `ticket_show`. It is `void`: it prints and hands nothing back. Working a price out and printing it are two jobs, so they are two functions, as in Week 3.

```c
/**
 * @brief Say whether the exit is close enough to use.
 * @param distance How far the player is from the exit, in meters.
 * @return One if the exit is in reach, else zero.
 */
int ticket_in_reach(float distance);
```

The declaration of `ticket_in_reach`. Its return type is `int`, but read the `@return` line: it only ever hands back one or zero. It answers a yes-or-no question. A function like this is how you give a condition a **name**.

```c
/**
 * @brief Say whether the player has collected every piece.
 * @param pieces How many pieces the player has collected.
 * @return One if no piece is missing, else zero.
 */
int ticket_has_all(int pieces);
```

The declaration of `ticket_has_all`. Another yes-or-no function.

```c
/**
 * @brief Say whether the exit will open: in reach and every piece collected.
 * @param distance How far the player is from the exit, in meters.
 * @param pieces How many pieces the player has collected.
 * @return One if the exit will open, else zero.
 */
int ticket_can_exit(float distance, int pieces);
```

The declaration of `ticket_can_exit`. Two parameters of two different types. Its `@brief` has the word "and" in it. That is a hint at the `&&` you will find in its body.

```c
/**
 * @brief Turn a number of missing pieces into words.
 * @param left How many pieces are still missing.
 * @return A short piece of text that describes the number.
 */
const char *ticket_left_text(int left);
```

The declaration of `ticket_left_text`. Something new: its **return type** is `const char *`. Last week you used `const char *` for a parameter that receives text. A function can hand text back in the same way. Read the first line as "this function hands back a piece of text that the caller may read but not change."

```c
/**
 * @brief Print the reason the exit stays shut.
 * @param distance How far the player is from the exit, in meters.
 * @param pieces How many pieces the player has collected.
 * @return Nothing.
 */
void ticket_why_shut(float distance, int pieces);
```

The declaration of `ticket_why_shut`. It prints one of two reasons: too far, or locked.

```c
/**
 * @brief Try the exit and print what happens.
 * @param distance How far the player is from the exit, in meters.
 * @param pieces How many pieces the player has collected.
 * @return Nothing.
 */
void ticket_exit(float distance, int pieces);
```

The declaration of `ticket_exit`, the function that ties the exit functions together. It is this program's small copy of the game's `game_try_exit`.

```c
/**
 * @brief Say whether the player has run out of health.
 * @param health The health the player has left.
 * @return One if the health is zero or less, else zero.
 */
int ticket_is_down(int health);
```

The declaration of `ticket_is_down`. The `@return` line says "zero **or less**". The boundary is written down before a line of the body exists.

```c
/**
 * @brief Say whether the game has ended, by a win or by a loss.
 * @param health The health the player has left.
 * @param won One if the player has won, else zero.
 * @return One if the game is over, else zero.
 */
int ticket_game_over(int health, int won);
```

The declaration of `ticket_game_over`. Its second parameter, `won`, is a flag: an `int` that is used as yes or no. The `@brief` has the word "or" in it.

```c
/**
 * @brief Print whether the game goes on for one health and one win flag.
 * @param health The health the player has left.
 * @param won One if the player has won, else zero.
 * @return Nothing.
 */
void ticket_status(int health, int won);
```

The declaration of `ticket_status`, which prints the result of `ticket_game_over` in words.

```c
#endif /* TICKET_H */
```

The last line of the include guard. It closes the `#ifndef` at the top.

### `ticket.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: ticket.c
 * Desc: The bodies of the decision functions listed in ticket.h.
 * Created: 2026-12-30
 */

#include "ticket.h"

#include <stdio.h>

int ticket_adult_price(int age)
{
    if (age < TICKET_SENIOR_AGE) {
        return TICKET_ADULT_PRICE;
    }
    else {
        return TICKET_SENIOR_PRICE;
    }
}

int ticket_price(int age)
{
    if (age < TICKET_FREE_AGE) {
        return 0;
    }
    else if (age < TICKET_ADULT_AGE) {
        return TICKET_CHILD_PRICE;
    }
    return ticket_adult_price(age);
}

void ticket_show(int age)
{
    int price = ticket_price(age);
    if (price == 0) {
        printf("Age %d: free\n", age);
    }
    else {
        printf("Age %d: $%d\n", age, price);
    }
}

int ticket_in_reach(float distance)
{
    return distance <= TICKET_REACH;
}

int ticket_has_all(int pieces)
{
    return pieces >= TICKET_PIECES;
}

int ticket_can_exit(float distance, int pieces)
{
    return ticket_in_reach(distance) && ticket_has_all(pieces);
}

const char *ticket_left_text(int left)
{
    switch (left) {
    case 1:
        return "one piece to go";
    case 2:
        return "two pieces to go";
    default:
        return "every piece to go";
    }
}

void ticket_why_shut(float distance, int pieces)
{
    if (!ticket_in_reach(distance)) {
        printf("too far away\n");
    }
    else {
        printf("locked, %s\n", ticket_left_text(TICKET_PIECES - pieces));
    }
}

void ticket_exit(float distance, int pieces)
{
    printf("Distance %.1f, pieces %d: ", distance, pieces);
    if (ticket_can_exit(distance, pieces)) {
        printf("open, you win\n");
        return;
    }
    ticket_why_shut(distance, pieces);
}

int ticket_is_down(int health)
{
    return health <= 0;
}

int ticket_game_over(int health, int won)
{
    return won || ticket_is_down(health);
}

void ticket_status(int health, int won)
{
    const char *text = ticket_game_over(health, won) ? "game over" : "keep playing";
    printf("Health %d, won %d: %s\n", health, won, text);
}
```

### Breaking Down the Code: `ticket.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: ticket.c
 * Desc: The bodies of the decision functions listed in ticket.h.
 * Created: 2026-12-30
 */

```

The file header, with this file's own name and purpose.

```c
#include "ticket.h"

#include <stdio.h>
```

The module's own header first: it brings in the eight constants, and it lets the compiler check each body below against its declaration. Then a blank line. Then the system header that declares `printf`. Without the first line, a name such as `TICKET_FREE_AGE` would mean nothing. Without the second, every `printf` would be a "call to undeclared function".

#### `ticket_adult_price`: `if` and `else`

```c
int ticket_adult_price(int age)
{
```

The signature and the opening brace. The function takes an age and hands back an `int`.

```c
    if (age < TICKET_SENIOR_AGE) {
        return TICKET_ADULT_PRICE;
    }
```

The `if`. The preprocessor has swapped the names for their numbers, so the compiler sees `if (age < 65)` and `return 12;`. "Is the age less than 65?" If so, hand back the adult price. The `return` ends the function right there.

```c
    else {
        return TICKET_SENIOR_PRICE;
    }
}
```

The `else`: every other case, which means 65 or more. Hand back the senior price, `6`. The last brace ends the function. There are two branches and each ends in a `return`, so every path hands back a value. Without the `else` branch, you would get the "does not return a value in all control paths" warning from Part 3.

Check the boundary: for `age` 65, `65 < 65` is false, so a 65-year-old pays the senior price. That matches the comment in the header: "this old or older".

#### `ticket_price`: an `else if` chain that hands the rest on

```c
int ticket_price(int age)
{
    if (age < TICKET_FREE_AGE) {
        return 0;
    }
```

The first link of the chain. "Is the age less than 5?" If so, the ticket is free: hand back `0`.

```c
    else if (age < TICKET_ADULT_AGE) {
        return TICKET_CHILD_PRICE;
    }
```

The second link. The program gets here only when the first condition was false, so the age is already known to be 5 or more. "Is it less than 18?" If so, hand back the child price, `8`.

```c
    return ticket_adult_price(age);
}
```

The last line. The program gets here only when **both** conditions were false, so the age is 18 or more. That is exactly the promise `ticket_adult_price` asked for. So this line calls it and hands back whatever it hands back.

Why not one long chain with four branches? Count the lines. With this book's braces, four branches would be twelve lines, and the limit is eight. So the decision is split in two: `ticket_price` settles the young visitors, and `ticket_adult_price` settles the rest. Each function is short, and each has a name that says what it decides.

```
   ticket_price(age)
        |
        +-- age < 5 ? ------- yes --> 0   (free)
        |
        +-- age < 18 ? ------ yes --> 8   (child)
        |
        +-- otherwise --> ticket_adult_price(age)
                               |
                               +-- age < 65 ? --- yes --> 12  (adult)
                               |
                               +-- otherwise ----------> 6   (senior)
```

#### `ticket_show`: `==` and two ways to print

```c
void ticket_show(int age)
{
    int price = ticket_price(age);
```

Call `ticket_price` and keep the answer in a local variable. The single `=` here is correct: this line **stores** a value.

```c
    if (price == 0) {
        printf("Age %d: free\n", age);
    }
```

The double `==` here is also correct: this line **asks** "is the price equal to zero?" If so, print the word `free` in place of a price. This is the line you saw broken in Part 2. With one `=`, it would store `0` in `price` and always be false.

```c
    else {
        printf("Age %d: $%d\n", age, price);
    }
}
```

Every other case: print the age and the price. There are two `%d` placeholders and two values, in order. The `$` is just a character to print. Exactly one of the two `printf` lines runs on each call.

#### `ticket_in_reach` and `ticket_has_all`: a comparison is a value

```c
int ticket_in_reach(float distance)
{
    return distance <= TICKET_REACH;
}
```

There is no `if` here at all. Remember Part 1: a comparison is a piece of math whose answer is `1` or `0`. So this line works out `distance <= 2.6f` and hands the `1` or the `0` straight back. That is the whole function.

It uses `<=`, so a player who is exactly 2.6 meters away is in reach.

> **Look deeper:** a beginner often writes `if (distance <= TICKET_REACH) { return 1; } else { return 0; }`. That is six lines that mean the same as this one. When a function answers a yes-or-no question, return the comparison itself.

```c
int ticket_has_all(int pieces)
{
    return pieces >= TICKET_PIECES;
}
```

The same shape. "Is the number of pieces 3 or more?" Why `>=` and not `==`? With `==`, a player who somehow held 4 pieces would be told a piece was missing. `>=` gives the right answer for 3 and for anything above it. When you mean "enough", write `>=`.

#### `ticket_can_exit`: `&&`

```c
int ticket_can_exit(float distance, int pieces)
{
    return ticket_in_reach(distance) && ticket_has_all(pieces);
}
```

One line, two calls, joined by AND. The exit opens only when the player is in reach **and** has every piece. Because the two conditions have names, the line reads almost like English.

This is also the short-circuit line. `ticket_in_reach` is called first. If it hands back `0`, the answer is already `0`, and `ticket_has_all` is **not called**.

| `ticket_in_reach` | `ticket_has_all` | `ticket_can_exit` |
| ----------------- | ---------------- | ----------------- |
| 0 | not called | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

#### `ticket_left_text`: `switch`

```c
const char *ticket_left_text(int left)
{
    switch (left) {
```

The signature says this function hands back a piece of text. The `switch` line says "look at the value of `left` and jump to the label that matches it."

```c
    case 1:
        return "one piece to go";
    case 2:
        return "two pieces to go";
```

Two cases. If `left` is exactly `1`, start at the first `return`. If it is exactly `2`, start at the second. A `case` label ends with a colon, not a semicolon. Each case ends with a `return`, which leaves the function, so no `break` is needed and nothing can fall through.

The text in double quotes is a string. Handing it back gives the caller that text to print.

```c
    default:
        return "every piece to go";
    }
}
```

`default` catches every value that matched no case. In this program that means `3`: nothing has been found yet. The first closing brace ends the `switch`, and the second ends the function. Because of the `default`, every path through the function hands back some text.

#### `ticket_why_shut`: `!`

```c
void ticket_why_shut(float distance, int pieces)
{
    if (!ticket_in_reach(distance)) {
        printf("too far away\n");
    }
```

The `!` flips the answer of `ticket_in_reach`. Read the line as "if **not** in reach". When the player is 9 meters away, `ticket_in_reach` hands back `0`, `!0` is `1`, and the block runs.

```c
    else {
        printf("locked, %s\n", ticket_left_text(TICKET_PIECES - pieces));
    }
}
```

Otherwise the player is in reach, so the only other reason the exit can be shut is a missing piece. `TICKET_PIECES - pieces` works out how many are missing: with 1 piece collected, that is `3 - 1`, which is `2`. That number is passed to `ticket_left_text`, and the text it hands back goes where the `%s` is. A call inside a call, as in Week 3.

#### `ticket_exit`: an early return

```c
void ticket_exit(float distance, int pieces)
{
    printf("Distance %.1f, pieces %d: ", distance, pieces);
```

Print the start of the line: the two values being tested. `%.1f` prints a `float` with one digit after the point. Notice that this text does **not** end in `\n`. The line is left open, and whichever function runs next will finish it.

```c
    if (ticket_can_exit(distance, pieces)) {
        printf("open, you win\n");
        return;
    }
```

The call to `ticket_can_exit` is the condition. It hands back `1` or `0`, and `if` treats that as true or false. There is no `== 1` after it. It is not needed, and leaving it off reads better: "if can exit".

If the exit opens, print the good news, and then `return;`. This is an early return. The function is `void`, so there is nothing after the word `return`. The function ends here, and the last line below is skipped.

```c
    ticket_why_shut(distance, pieces);
}
```

The program reaches this line only when the exit did **not** open. So it asks `ticket_why_shut` to print the reason. There is no `else` in this function. The early return did the job of one, and the code stayed flat.

#### `ticket_is_down` and `ticket_game_over`: `||`

```c
int ticket_is_down(int health)
{
    return health <= 0;
}
```

"Is the health zero or less?" It uses `<=`, not `==`, for the reason you saw in `game_hurt`: health can drop past zero in one step, and `-5` must count as down.

```c
int ticket_game_over(int health, int won)
{
    return won || ticket_is_down(health);
}
```

The game is over when the player has won **or** is down. `won` is a flag, so it is used by itself, with no comparison. `||` short-circuits too: when `won` is not zero, the answer is already `1`, and `ticket_is_down` is not called.

| `won` | `ticket_is_down` | `ticket_game_over` |
| ----- | ---------------- | ------------------ |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| not 0 | not called | 1 |

Compare this with the game's own line, `if (game->won || game->lost) return;`. It is the same idea.

#### `ticket_status`: the ternary operator

```c
void ticket_status(int health, int won)
{
    const char *text = ticket_game_over(health, won) ? "game over" : "keep playing";
```

One long line. Take it in three parts.

- `ticket_game_over(health, won)` is the condition. It hands back `1` or `0`.
- `? "game over" : "keep playing"` is the choice. If the condition is true, the value is the first piece of text. If not, the second.
- `const char *text =` stores the chosen text in a local variable called `text`.

The choice is between two **values**, and both are short. That is the right job for a ternary.

```c
    printf("Health %d, won %d: %s\n", health, won, text);
}
```

Print the two inputs and the chosen text. Three placeholders, three values, in order.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: sell tickets, try the exit and check for game over.
 * Created: 2026-12-30
 */

#include "ticket.h"

#include <stdio.h>

/**
 * @brief Print the ticket line for five visitors of different ages.
 * @return Nothing.
 */
void main_tickets(void)
{
    printf("--- Tickets ---\n");
    ticket_show(3);
    ticket_show(5);
    ticket_show(10);
    ticket_show(30);
    ticket_show(70);
}

/**
 * @brief Try the exit from far away and then with one, two and three pieces.
 * @return Nothing.
 */
void main_exit(void)
{
    printf("--- The exit ---\n");
    ticket_exit(9.0f, 3);
    ticket_exit(2.0f, 0);
    ticket_exit(2.0f, 1);
    ticket_exit(2.0f, 2);
    ticket_exit(2.0f, 3);
}

/**
 * @brief Check for game over with four mixes of health and winning.
 * @return Nothing.
 */
void main_status(void)
{
    printf("--- Game over? ---\n");
    ticket_status(80, 0);
    ticket_status(0, 0);
    ticket_status(-5, 0);
    ticket_status(80, 1);
}

/**
 * @brief Program entry point. Runs the three parts of the program in order.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_tickets();
    main_exit();
    main_status();
    return 0;
}
```

### Breaking Down the Code: `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: main.c
 * Desc: The program's start: sell tickets, try the exit and check for game over.
 * Created: 2026-12-30
 */

```

The file header for `main.c`.

```c
#include "ticket.h"

#include <stdio.h>
```

The declarations of the `ticket` functions, and then `stdio.h`. Last week's `main.c` did not include `stdio.h`, because it never called `printf` itself. This one does, to print three headings, so it must include it. A file includes what it uses.

```c
/**
 * @brief Print the ticket line for five visitors of different ages.
 * @return Nothing.
 */
void main_tickets(void)
{
    printf("--- Tickets ---\n");
```

A new thing for a `main.c`: a function other than `main`. The program makes fourteen calls in all, and one `main` with fourteen lines would break the eight-line rule. So the work is split into three helpers, named `main_tickets`, `main_exit` and `main_status`, after the file they live in.

They have no header file, because only `main.c` uses them. So the Doxygen comment sits right above each definition. And each one is written **above** `main`. The compiler reads from top to bottom, so by the time it reaches the calls in `main`, it has already seen these functions.

The first line of the body prints a heading.

```c
    ticket_show(3);
    ticket_show(5);
    ticket_show(10);
    ticket_show(30);
    ticket_show(70);
}
```

Five calls to `ticket_show`. The ages are chosen with care. There is one for each price: 3 (free), 10 (child), 30 (adult) and 70 (senior). And there is one boundary: `5`, the age right on the edge between free and child.

```c
/**
 * @brief Try the exit from far away and then with one, two and three pieces.
 * @return Nothing.
 */
void main_exit(void)
{
    printf("--- The exit ---\n");
    ticket_exit(9.0f, 3);
```

The second helper. After the heading, the first call tries the exit from 9 meters away with all 3 pieces. This is the case where the left side of the `&&` is false.

```c
    ticket_exit(2.0f, 0);
    ticket_exit(2.0f, 1);
    ticket_exit(2.0f, 2);
    ticket_exit(2.0f, 3);
}
```

Four more calls, all from 2 meters away, which is in reach. The number of pieces goes up from 0 to 3. Only the last call has every piece.

```c
/**
 * @brief Check for game over with four mixes of health and winning.
 * @return Nothing.
 */
void main_status(void)
{
    printf("--- Game over? ---\n");
    ticket_status(80, 0);
    ticket_status(0, 0);
    ticket_status(-5, 0);
    ticket_status(80, 1);
}
```

The third helper. Four calls:

| Call | Why it is there |
| ---- | --------------- |
| `ticket_status(80, 0)` | Healthy and not won: both sides of the `\|\|` are false |
| `ticket_status(0, 0)` | The boundary: health exactly zero |
| `ticket_status(-5, 0)` | Past the boundary: health below zero |
| `ticket_status(80, 1)` | Won: the left side of the `\|\|` is true |

```c
/**
 * @brief Program entry point. Runs the three parts of the program in order.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_tickets();
    main_exit();
    main_status();
    return 0;
}
```

`main` itself. Three calls and a `return`. It reads like a list of contents: tickets, the exit, the status. This is the same shape as the game's own `main`, which you saw last week: start, run, stop. `return 0;` tells macOS that the program ended well.

### `Makefile`

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# make        builds the ticket program with Clang.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := ticket

# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra

# Every C file of the program, and the header they share
SOURCES := main.c ticket.c
HEADERS := ticket.h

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

The banner. Every line that starts with `#` is a comment. It says what the file is and how to use it.

```makefile
# The program of this week
PROGRAM := ticket
```

A Makefile variable called `PROGRAM` that holds the word `ticket`. Later lines write `$(PROGRAM)` to use it.

```makefile
# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra
```

`CC` is the compiler to run. `CFLAGS` holds its options: the C17 rules, and the warnings turned on. Those warning flags ask the compiler to check as much as it can. This week you saw what a warning is worth: the `=` in a condition, the stray semicolon and the missing `return` were all caught by one.

```makefile
# Every C file of the program, and the header they share
SOURCES := main.c ticket.c
HEADERS := ticket.h
```

`SOURCES` lists every `.c` file. `HEADERS` lists the header.

```makefile
# Build the program by default
all: $(PROGRAM)
```

The first rule in the file, so it is the one that runs when you type `make`. It says: "to make `all`, first make `ticket`."

```makefile
# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@
```

The rule that does the work. The first line says `ticket` is built from `main.c`, `ticket.c` and `ticket.h`. If any of them is newer than `ticket`, the second line runs. `$@` means "the target of this rule", so with the variables filled in the command is:

```
cc -std=c17 -Wall -Wextra main.c ticket.c -o ticket
```

The header is on the first line, so that editing it causes a rebuild, but not on the second, because a header is never given to the compiler directly. The second line must start with a real Tab.

```makefile
# Remove the program that was built
clean:
	rm -f $(PROGRAM)
```

The rule for `make clean`. It deletes the built program. `-f` means "do not complain if it is not there."

```makefile
# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

`all` and `clean` are names of jobs, not names of files. This line tells `make` so.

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
# Clang compiles main.c and ticket.c and links them into one
# program called ticket that you can run. This does the same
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
PROGRAM="ticket"
SOURCES="main.c ticket.c"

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

The first line of a script names the program that will run it: `bash`, the shell.

```bash
# =============================================================
# FILE: build.sh
# ...
# =============================================================
```

The banner, in the same shape as the Makefile's.

```bash
# Stop at the first failed command
set -euo pipefail
```

Three safety switches. `-e` stops the script when a command fails. `-u` stops it if it uses a variable that was never set. `-o pipefail` makes a chain of commands count as failed if any part fails. Without this line the script would print "Built" even after a compile error.

```bash
# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="ticket"
SOURCES="main.c ticket.c"
```

Three shell variables. `HERE` is worked out: `$0` is the path of the script, `dirname` takes its folder, and `cd` then `pwd` turn that into a full path.

Look at the `&&` in the first of those lines. The shell has an AND as well, and it short-circuits exactly like the one in C: `pwd` runs **only if** the `cd` before it worked. You already know how to read it.

```bash
# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"
```

Move into the week's folder, then run the same command as the Makefile. `$SOURCES` has no quotes on purpose, so that the shell splits it into two words.

```bash
# Say that the build worked
echo "Built: $PROGRAM"
```

Print one line to say it worked. Because of `set -e`, this line is reached only if the compile succeeded.

---

## Part 9: Build and Run It

### Step 1: Go to the folder

```
cd WEEK004
```

### Step 2: Build

```
make
```

```
cc -std=c17 -Wall -Wextra main.c ticket.c -o ticket
```

No warnings and no errors. If you see a warning about "the result of an assignment as a condition", you typed `=` where you meant `==`. Go back to the line it names.

### Step 3: Predict the tickets

> **Stop and predict:** write down the ticket line for each of the five ages: 3, 5, 10, 30 and 70. Take care with the 5-year-old. Is 5 less than 5?

### Step 4: Predict the exit

> **Stop and predict:** the exit is tried five times: from 9.0 meters with 3 pieces, and then from 2.0 meters with 0, 1, 2 and 3 pieces. The reach is 2.6 meters. Which of the five opens the exit? What does the first one say, and why does it not say "open" even though the player has every piece?

### Step 5: Predict the status

> **Stop and predict:** game over or keep playing? Health 80 and not won. Health 0 and not won. Health -5 and not won. Health 80 and won.

### Step 6: Run

```
./ticket
```

```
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
Health 80, won 0: keep playing
Health 0, won 0: game over
Health -5, won 0: game over
Health 80, won 1: game over
```

### Step 7: Check the tickets by hand

| `age` | `age < 5`? | `age < 18`? | `age < 65`? | Price | Printed |
| ----- | ---------- | ----------- | ----------- | ----- | ------- |
| 3 | **true** | not tested | not tested | 0 | `free` |
| 5 | false | **true** | not tested | 8 | `$8` |
| 10 | false | **true** | not tested | 8 | `$8` |
| 30 | false | false | **true** | 12 | `$12` |
| 70 | false | false | false | 6 | `$6` |

In each row, the first **true** wins and the tests after it are never made. The 5-year-old pays: `5 < 5` is false. The 70-year-old fails all three tests and gets the last `else`.

### Step 8: Check the exit by hand

| `distance` | `pieces` | In reach? (`<= 2.6`) | Has all? (`>= 3`) | Both? | Printed |
| ---------- | -------- | -------------------- | ----------------- | ----- | ------- |
| 9.0 | 3 | 0 | not called | 0 | `too far away` |
| 2.0 | 0 | 1 | 0 | 0 | `locked, every piece to go` |
| 2.0 | 1 | 1 | 0 | 0 | `locked, two pieces to go` |
| 2.0 | 2 | 1 | 0 | 0 | `locked, one piece to go` |
| 2.0 | 3 | 1 | 1 | **1** | `open, you win` |

The first row is the interesting one. The player holds every piece, but is 9 meters away. The left side of the `&&` is false, so the right side is never even asked.

The middle three rows show the `switch`: 3, 2 and 1 pieces missing give `default`, `case 2` and `case 1`.

### Step 9: Check the status by hand

| `health` | `won` | `won`? | Down? (`<= 0`) | Either? | Printed |
| -------- | ----- | ------ | -------------- | ------- | ------- |
| 80 | 0 | 0 | 0 | 0 | `keep playing` |
| 0 | 0 | 0 | 1 | 1 | `game over` |
| -5 | 0 | 0 | 1 | 1 | `game over` |
| 80 | 1 | 1 | not called | 1 | `game over` |

Health `-5` is game over, because the test is `<= 0`. With `== 0`, that row would have said `keep playing`: a player with less than no health, still walking around.

### Step 10: The other way to build, and clean up

```
./build.sh
```

```
Built: ticket
```

```
make clean
```

```
rm -f ticket
```

---

## Part 10: Watch It Run: Move a Boundary, Break an `==`

This week's program prints text, so there is no picture to look at. Instead, make two small changes and watch what each does to the output.

### Change 1: move a boundary

Open `ticket.h`. Change one number, so that 5-year-olds are free too:

```c
#define TICKET_FREE_AGE 6
```

> **Stop and predict:** five ticket lines are printed. How many of them will change?

```
make
./ticket
```

The first lines of the output are now:

```
--- Tickets ---
Age 3: free
Age 5: free
Age 10: $8
Age 30: $12
Age 70: $6
```

One line changed: the 5-year-old. The ages 3, 10, 30 and 70 are all far from the edge, so moving the edge by one did nothing to them. Only a value sitting right on a boundary can tell you whether the boundary is in the right place. That is why the test for age 5 is in `main.c`. A set of tests with no boundary values in it would have looked exactly the same before and after this change.

Put the number back to `5`.

### Change 2: break an `==`

Open `ticket.c`. In `ticket_show`, delete one `=`:

```c
    if (price = 0) {
```

> **Stop and predict:** will it build? What will the five ticket lines say?

```
make
```

It builds, with the warning you read in Part 2:

```
ticket.c:38:15: warning: using the result of an assignment as a condition without parentheses [-Wparentheses]
   38 |     if (price = 0) {
      |         ~~~~~~^~~
```

```
./ticket
```

```
--- Tickets ---
Age 3: $0
Age 5: $0
Age 10: $0
Age 30: $0
Age 70: $0
```

Follow one call through by hand, for age 30:

| Step | What happens | `price` |
| ---- | ------------ | ------- |
| `int price = ticket_price(age);` | The correct price is worked out and stored | 12 |
| `if (price = 0)` | `0` is **stored** in `price`. The value of the condition is `0`: false. | 0 |
| `else { printf(...) }` | The `else` branch runs and prints `price` | 0 |

The price was right for one line, and then the "question" wiped it out. One missing character, five wrong answers, and the program ran without a single complaint. Only the compiler's warning stood between you and this bug.

Put the second `=` back, and run `make` again. Zero warnings.

### Why this matters for the game

Every rule of the game you are building is a decision. Can this door open? Did that shot hit? Is the player hurt? Has the player won? The functions that make those decisions are a few lines each, they are built out of the six comparisons and the three logical operators, and most of them begin with a guard and an early return. You read three of them in Part 7.

A wrong boundary in a game is a door you cannot open from where you stand, or a player who survives with no health. A `=` for a `==` is a game that says you won before you have moved. Now you know how to see both coming.

---

## Your Turn

Do these in order. Build with `make` after each one, and fix every warning before you move on.

1. **Easy.** Test two more boundaries. In `main.c`, add `ticket_show(18);` and `ticket_show(65);` after `ticket_show(70);`. Predict both lines before you run it.

2. **Easy.** Change a price. Make the child ticket cost `$9`. How many files did you change? How many lines of output changed?

3. **Medium.** Break it on purpose. In `ticket_show`, change `price == 0` to `price = 0`. Run `make` and read the whole warning. Run the program. Then explain to yourself, in one sentence, why every price is `$0`. Put it back.

4. **Medium.** Add a yes-or-no function with `&&`. Add `#define TICKET_LOW_HEALTH 25` to the header. Write `int ticket_is_low(int health)`, which hands back one when the health is above zero **and** below `TICKET_LOW_HEALTH`. Its body is one line. At the end of `main_status`, add `printf("%d\n", ticket_is_low(80));` and the same for `10` and `0`.

5. **Game.** Write the door. Add `void ticket_door(float distance, int open)` to the module. If the door is not in reach, it prints `Nothing happens.` and leaves with an early return. Otherwise it prints `The door closes.` when `open` is not zero, and `The door opens.` when it is zero. Use `ticket_in_reach`, the `!` operator and a ternary. Call it from a new helper in `main.c` called `main_doors`, with `(5.0f, 0)`, `(1.0f, 0)` and `(1.0f, 1)`.

6. **Hard.** Add a teen ticket. Ages 13 to 17 pay `$10`. Add the constants `TICKET_TEEN_AGE` and `TICKET_TEEN_PRICE`. `ticket_price` will not fit in eight lines with one more branch, so split it: write `int ticket_young_price(int age)` for visitors under 18, and make `ticket_price` choose between `ticket_young_price` and `ticket_adult_price`. Test with ages 13 and 17.

7. **Hard.** Flatten it. Rewrite `ticket_price` in the style of the game, with one-line guards and no `else`, so that it no longer needs `ticket_adult_price`. It should have three lines that start with `if` and one plain `return`. The output of the program must not change by a single character.

---

## Review

1. What number does C use for false? Which numbers count as true?
2. What is the difference between `=` and `==`? What does `if (price = 0)` do?
3. In an `else if` chain, how many blocks run? Which one?
4. Children under 5 are free. Is `age < 5` true for a 5-year-old? What is a value like this called?
5. What is an early return, and what problem does it solve?
6. Write the truth table for `&&` and the truth table for `||`.
7. What is short-circuit evaluation? In `a && b`, when is `b` skipped? In `a || b`, when is `b` skipped?
8. What happens in a `switch` when a `case` has no `break` and no `return`?
9. What does `health > 0 ? "alive" : "down"` give when `health` is `0`?
10. In the game's `game_hurt`, why is the test `game->health > 0.0f` and not a test for exactly zero?

The answers are at the end of the book.

---

## Key Takeaways

1. A condition is a question with two possible answers. In C, false is `0` and true is any other number. A comparison gives `1` or `0`.
2. There are six comparison operators: `<`, `>`, `<=`, `>=`, `==` and `!=`.
3. `=` stores a value. `==` asks whether two values are equal. Mixing them up builds and runs, and the compiler's warning is your only clue.
4. `if` runs a block only when its condition is true. `else` gives the other path. With `if` and `else`, exactly one block runs.
5. In an `else if` chain, the conditions are tested from the top, the first true one wins, and the rest are skipped. So the order matters.
6. Always ask what happens at the boundary, and always test it.
7. Every path through a function that returns a value must reach a `return`.
8. An early return leaves a function as soon as a case is settled. Guards at the top keep a function flat and short.
9. `&&` is true when both sides are true. `||` is true when at least one side is true. `!` flips true and false.
10. `&&` and `||` short-circuit: if the left side settles the answer, the right side is never worked out, and a function there is never called.
11. A function that answers yes or no can simply return a comparison. It gives a condition a name.
12. `switch` jumps to the `case` that matches an exact whole number. Each case must end with `break` or `return`.
13. The ternary operator `a ? b : c` chooses between two values on one line.
14. The rules of a game are decisions: small functions built from comparisons, logical operators and early returns.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **AND** (`&&`) | The logical operator that is true only when both sides are true. |
| **Assignment** | Storing a value in a variable with a single `=`. |
| **Block** | A group of statements between `{` and `}`. |
| **Boundary** | A value right on the edge of a comparison, such as age 5 for `age < 5`. |
| **Branch** | One of the paths through an `if` statement. |
| **`break`** | The statement that leaves a `switch`. |
| **`case`** | A label in a `switch` that marks where to start for one exact value. |
| **Comparison operator** | One of `<`, `>`, `<=`, `>=`, `==`, `!=`. It compares two values and gives 1 or 0. |
| **Condition** | A question with a true-or-false answer, written in round brackets after `if`. |
| **`default`** | The label in a `switch` that is used when no `case` matches. |
| **Early return** | A `return` that leaves a function before its last line. |
| **`else`** | The part of an `if` statement that runs when the condition is false. |
| **`else if` chain** | A row of conditions tested in order, where the first true one wins. |
| **Equality** | The question "are these two values the same?", asked with `==`. |
| **Fall-through** | Running on from one `case` into the next because there is no `break`. |
| **False** | The answer "no". In C it is the number 0. |
| **Flag** | An `int` used as a yes-or-no value: zero for no, not zero for yes. |
| **Guard** | A check at the top of a function that returns early for a case it does not handle. |
| **`if` statement** | A statement that runs a block only when a condition is true. |
| **Logical operator** | One of `&&`, `\|\|`, `!`. It joins or flips true-or-false values. |
| **Nested** | Placed inside another of the same kind, such as an `if` inside an `if`. |
| **NOT** (`!`) | The logical operator that turns true into false and false into true. |
| **Operator** | A sign, such as `+` or `<`, that does a job on the values next to it. |
| **OR** (`\|\|`) | The logical operator that is true when at least one side is true. |
| **Precedence** | The order in which the operators in one expression are done. |
| **Short-circuit evaluation** | Skipping the right side of `&&` or `\|\|` when the left side already settles the answer. |
| **Statement** | One complete instruction in C. |
| **`switch`** | A statement that jumps to one of several labels by matching an exact whole number. |
| **Ternary operator** | `condition ? a : b`. It gives `a` when the condition is true and `b` when it is false. |
| **True** | The answer "yes". In C it is any number that is not 0; a comparison gives 1. |
| **Truth table** | A table that lists every mix of inputs to a logical operator and the answer for each. |

---

Next: [Week 4a — Every Line and Every Step in LLDB](WEEK004a.md).
