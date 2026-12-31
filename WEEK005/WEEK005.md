# Week 5: Doing It Again: while and for Loops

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

- Repeat a block of code with a **`while`** loop, and say exactly when its condition is checked
- Name the three parts of a **`for`** loop and the order they run in
- Use the shortcuts `i++`, `i--`, `+=` and `-=`
- Count up and count down, and spot an **off-by-one error** before it bites
- Recognise an **infinite loop** and stop one with **Ctrl+C**
- Use `do ... while`, `break` and `continue`
- Put one loop inside another to print a grid, and add up a total inside a loop
- Explain why a game is one loop that runs about 60 times a second

This week belongs to **Chapter 5: Loops** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 4

Last week your programs learned to **choose**. An `if` runs a block of code only when a **condition** is true. An `else` gives the other path.

```c
if (health > 0) {
    printf("Still alive.\n");
}
else {
    printf("Game over.\n");
}
```

A condition is a question with a yes-or-no answer. You build one with a **comparison operator**:

| Operator | Means | Example | True when |
| -------- | ----- | ------- | --------- |
| `==` | Equal to | `i == 3` | `i` is 3 |
| `!=` | Not equal to | `i != 3` | `i` is anything but 3 |
| `<` | Less than | `i < 5` | `i` is 4 or lower |
| `<=` | Less than or equal to | `i <= 5` | `i` is 5 or lower |
| `>` | More than | `n > 0` | `n` is 1 or higher |
| `>=` | More than or equal to | `n >= 1` | `n` is 1 or higher |

You also joined conditions with the **logical operators**: `&&` (and), `||` (or) and `!` (not).

An `if` asks its question **once**. This week you meet statements that ask the same question again and again, and run a block of code each time the answer is yes. Everything you learned about conditions carries straight over.

---

## Part 1: Why Loops?

### The problem

Say you want to print the numbers from 1 to 5. With what you know so far, you would write this:

```c
printf("1 ");
printf("2 ");
printf("3 ");
printf("4 ");
printf("5 ");
```

It works. Now print the numbers from 1 to 1000. That is a thousand lines, and one typing slip anywhere gives a wrong answer that is very hard to find.

Now try this: print the numbers from 1 to a number the player picks while the program is running. You cannot write that at all, because you do not know how many lines to type.

### What is a loop?

A **loop** is a piece of code that runs a block again and again. You write the block once. The loop decides how many times it runs.

Think of running laps on a track.

```
                 +----------------------+
                 |   Laps left to run?  |<--------------+
                 +----------------------+               |
                    |              |                    |
                   yes             no                   |
                    |              |                    |
                    v              v                    |
          +------------------+   +-----------------+    |
          |   Run one lap    |   |  Leave the      |    |
          +------------------+   |  track          |    |
                    |            +-----------------+    |
                    v                                   |
          +------------------+                          |
          |  Cross one lap   |                          |
          |  off your list   |--------------------------+
          +------------------+
```

You ask a question. If the answer is yes, you run a lap, cross it off, and go back to the question. If the answer is no, you leave. Every loop in C has this shape.

### The words for the parts of a loop

| Word | What it means | On the track |
| ---- | ------------- | ------------ |
| **Body** | The block of code that is repeated | Running one lap |
| **Condition** | The question that decides whether to go round again | "Laps left to run?" |
| **Iteration** | One trip through the body. This book also calls it a **pass**. | One lap |
| **Counter** | A variable that keeps track of how many passes have happened | Your list of laps |

### Three things loops are for

| Job | Example |
| --- | ------- |
| Do something a set number of times | Print five numbers. Draw ten doors. |
| Do something until a thing happens | Keep hitting until the health is gone. |
| Do something for ever, until told to stop | Run the game until the player closes the window. |

C has three loop statements: `while`, `for` and `do ... while`. You will learn all three this week. They can all do the same work. Each one is the neatest choice for a different job.

---

## Part 2: The `while` Loop

### What is a `while` loop?

A **`while` loop** repeats its body as long as its condition is true. It looks almost the same as an `if`:

```c
while (condition) {
    body
}
```

| | `if` | `while` |
| --- | --- | --- |
| Checks the condition | Once | Before every pass |
| Runs the block | At most once | As many times as the condition is true |
| After the block | Carries on below | Goes **back up** to the condition |

That last row is the whole difference. At the closing brace of an `if`, the program carries on downward. At the closing brace of a `while`, the program jumps back up and asks the question again.

### A countdown

```c
int n = 5;
while (n >= 1) {
    printf("%d ", n);
    n--;
}
printf("liftoff\n");
```

`n--` means "take one away from `n`". You will meet it properly in Part 3. Here is the path the program takes:

```
              int n = 5;
                  |
                  v
          +---------------+
   +----->|  is n >= 1 ?  |-------- no --------+
   |      +---------------+                    |
   |              |                            |
   |             yes                           |
   |              v                            |
   |      +---------------+                    |
   |      | printf n      |                    |
   |      | n--           |                    |
   |      +---------------+                    |
   |              |                            v
   +--------------+               printf("liftoff\n");
```

### Trace it by hand

A **trace table** is a table you fill in by hand, one row for each time the condition is checked. It is the best tool there is for understanding a loop. Play the computer: go one step at a time and write down what every variable holds.

| Check number | `n` | `n >= 1` ? | What happens |
| ------------ | --- | ---------- | ------------ |
| 1 | 5 | true | Print `5`, then `n` becomes 4 |
| 2 | 4 | true | Print `4`, then `n` becomes 3 |
| 3 | 3 | true | Print `3`, then `n` becomes 2 |
| 4 | 2 | true | Print `2`, then `n` becomes 1 |
| 5 | 1 | true | Print `1`, then `n` becomes 0 |
| 6 | 0 | **false** | Leave the loop. Print `liftoff`. |

The output is:

```
5 4 3 2 1 liftoff
```

Notice two things. The body ran **five** times, but the condition was checked **six** times. The last check is the one that says no. And when the loop is over, `n` is `0`, not `1`. The variable keeps changing until the condition fails.

### The condition is checked first

A `while` loop asks its question **before** each pass, including the very first one. So if the condition is false at the start, the body never runs at all.

```c
int n = 0;
while (n >= 1) {
    printf("%d ", n);
    n--;
}
printf("liftoff\n");
```

`0 >= 1` is false on the first check. The body is skipped. The only output is `liftoff`. A `while` loop can run its body zero times.

### Three things every loop needs

Look at the countdown again. It has three pieces that work together:

```
   int n = 5;            <-- 1. a START value
   while (n >= 1) {      <-- 2. a CONDITION that will one day be false
       printf("%d ", n);
       n--;              <-- 3. a STEP that moves toward the end
   }
```

| Piece | In the countdown | Without it |
| ----- | ---------------- | ---------- |
| Start value | `int n = 5;` | `n` holds junk, and nobody knows how many passes there will be |
| Condition | `n >= 1` | There is no loop |
| Step | `n--;` | `n` stays 5 for ever, and the loop never ends |

If any one of the three is missing or wrong, the loop is wrong. Keep this list in your head. You will use it all week.

### A loop when you do not know the count

The countdown ran five times, and you could tell that by reading it. A `while` loop is at its best when you **cannot** tell in advance.

A player has 100 health. Each hit takes 35 away. How many hits until the health is gone?

```c
int hits = 0;
while (health > 0) {
    health -= damage;
    hits++;
}
```

`health -= damage` means "take `damage` away from `health`", and `hits++` means "add one to `hits`". Both are explained in Part 3.

> **Stop and predict:** fill in a trace table for `health = 100` and `damage = 35` before you read on. How many hits?

| Check number | `health` | `health > 0` ? | What happens | `hits` after |
| ------------ | -------- | -------------- | ------------ | ------------ |
| 1 | 100 | true | `health` becomes 65 | 1 |
| 2 | 65 | true | `health` becomes 30 | 2 |
| 3 | 30 | true | `health` becomes -5 | 3 |
| 4 | -5 | **false** | Leave the loop | 3 |

Three hits. The loop did not count to a number you gave it. It ran until something happened. The code never says "three" anywhere.

---

## Part 3: Shortcuts for Changing a Variable

### Adding one and taking one away

Loops change a counter on every pass, so C has short ways to write the change.

In Week 2 you would have added one to a variable like this:

```c
i = i + 1;
```

Read it right to left: "work out `i + 1`, then store the answer back in `i`." It is so common that C gives it two shorter spellings:

| Long form | Shorter | Shortest | Read it as |
| --------- | ------- | -------- | ---------- |
| `i = i + 1;` | `i += 1;` | `i++;` | "add one to `i`" |
| `i = i - 1;` | `i -= 1;` | `i--;` | "take one away from `i`" |

`++` is called the **increment** operator. To increment is to add one. `--` is the **decrement** operator. To decrement is to take one away.

### Changing by any amount

`+=` and `-=` work with any amount, not just one. They are called **compound assignment** operators, because each does some math and an assignment in one go.

| Shortcut | Same as | Example | If `x` was 10, it becomes |
| -------- | ------- | ------- | ------------------------- |
| `x += y;` | `x = x + y;` | `x += 5;` | 15 |
| `x -= y;` | `x = x - y;` | `x -= 3;` | 7 |
| `x *= y;` | `x = x * y;` | `x *= 2;` | 20 |
| `x /= y;` | `x = x / y;` | `x /= 5;` | 2 |

You will see these in nearly every loop:

```c
total += i;         /* add i to the running total   */
health -= damage;   /* take the damage off the health */
```

> **Watch out:** `i++` on a line of its own is simple and safe. Do not put `i++` in the middle of a bigger line, such as `printf("%d %d", i, i++);`. The rules for what happens then are tricky, and even experts get them wrong. In this book, `++` and `--` always stand alone, or sit in the step of a `for` loop.

---

## Part 4: The `for` Loop

### The same three pieces, on one line

In Part 2 you saw that a loop needs a start value, a condition and a step. In a `while` loop those three pieces are spread out: one above the loop, one at the top, one at the bottom of the body. It is easy to forget one.

A **`for` loop** puts all three on one line, where you cannot miss them.

```c
for (int i = 1; i <= 5; i++) {
    printf("%d ", i);
}
```

```
           init          condition      step
            |                |           |
            v                v           v
   for ( int i = 1 ;      i <= 5 ;      i++ ) {
       printf("%d ", i);        <-- the body
   }
```

| Part | Here | What it does | When it runs |
| ---- | ---- | ------------ | ------------ |
| **Init** | `int i = 1` | Makes the counter and gives it its start value | **Once**, before anything else |
| **Condition** | `i <= 5` | Decides whether to do another pass | Before **every** pass |
| **Step** | `i++` | Moves the counter along | After **every** pass |

"Init" is short for **initialisation**, which means giving a variable its first value. The three parts are split by **semicolons**, not commas. There are always exactly two semicolons inside the brackets.

### The order things happen in

This is the part people get wrong, so go slowly.

```
        +------------------+
        | 1. init          |      runs ONCE
        |    int i = 1     |
        +------------------+
                 |
                 v
        +------------------+
  +---->| 2. condition     |---- false ----> the loop is over
  |     |    i <= 5 ?      |
  |     +------------------+
  |              | true
  |              v
  |     +------------------+
  |     | 3. body          |
  |     |    printf ...    |
  |     +------------------+
  |              |
  |              v
  |     +------------------+
  |     | 4. step          |
  |     |    i++           |
  +-----+------------------+
```

Init, then round and round: **condition, body, step, condition, body, step**, until the condition is false. The step is written on the top line, but it runs at the **bottom** of each pass, after the body.

### Trace it

| Check number | `i` | `i <= 5` ? | Body prints | Step makes `i` |
| ------------ | --- | ---------- | ----------- | -------------- |
| 1 | 1 | true | `1` | 2 |
| 2 | 2 | true | `2` | 3 |
| 3 | 3 | true | `3` | 4 |
| 4 | 4 | true | `4` | 5 |
| 5 | 5 | true | `5` | 6 |
| 6 | 6 | **false** | nothing | (the loop is over) |

The output is `1 2 3 4 5`. As with the `while` loop: five passes, six checks. The counter ends up at **6**, one past the last number printed.

### A `for` loop is a tidy `while` loop

These two pieces of code do exactly the same thing:

```
   for (int i = 1; i <= 5; i++) {          int i = 1;
       printf("%d ", i);                   while (i <= 5) {
   }                                           printf("%d ", i);
                                               i++;
                                           }
```

| Use | When |
| --- | ---- |
| `for` | You are **counting**: you know the start, the end and the step |
| `while` | You are **waiting** for something to happen, and do not know how many passes it will take |

That is a habit, not a law. The compiler accepts either. Pick the one that makes the code easiest to read.

### Why the counter is called `i`

Programmers have named loop counters `i` for more than sixty years. Think of it as short for "index". When one loop sits inside another, the inner one is often `j`. When a better name exists, use it: a loop over rows should call its counter `row`, and a loop over frames should call it `frame`. You will do both this week.

### The counter lives only inside the loop

When you write `int i = 1` inside the `for` brackets, `i` exists only for that loop. After the closing brace it is gone. In Week 3 you learned the word for this: the loop is the counter's **scope**.

Here is what the compiler says if you try to use `i` after its loop has ended:

```c
for (int i = 1; i <= 3; i++) {
    printf("%d ", i);
}
printf("%d\n", i);
```

```
after.c:8:20: error: use of undeclared identifier 'i'
    8 |     printf("%d\n", i);
      |                    ^
1 error generated.
```

"Undeclared identifier" means "I have never heard of this name." On line 8, there is no `i` any more.

(The compiler messages in this notebook that name files such as `after.c` come from small test programs made for this purpose. They are not part of this week's code. The file name is just what each test was saved as.)

This is a good thing. It means two loops in the same function can each have their own `i`, and they never get in each other's way.

### Counting down, and counting in bigger steps

The three parts can be anything you like. To count down, start high, keep going while the counter is high enough, and step **down**:

```c
for (int i = 5; i >= 1; i--) {
    printf("%d ", i);
}
```

| Goal | Init | Condition | Step | Prints |
| ---- | ---- | --------- | ---- | ------ |
| Up from 1 to 5 | `int i = 1` | `i <= 5` | `i++` | `1 2 3 4 5` |
| Down from 5 to 1 | `int i = 5` | `i >= 1` | `i--` | `5 4 3 2 1` |
| Up in twos | `int i = 0` | `i <= 10` | `i += 2` | `0 2 4 6 8 10` |
| Five passes, from 0 | `int i = 0` | `i < 5` | `i++` | `0 1 2 3 4` |

> **Watch out:** the direction of the step must match the condition. If you count **down** with `i--`, the condition must be a "still high enough" test such as `i >= 1`. Mix them up, and you get a loop that never runs or a loop that never ends. Part 6 shows one.

### Why programmers count from zero

Look at the last row of that table:

```c
for (int i = 0; i < 5; i++)
```

This is the most common loop in all of C. It starts at **0**, uses **`<`** (not `<=`), and runs exactly **5** times, with `i` going `0, 1, 2, 3, 4`.

It is popular for two reasons. First, the number in the condition is the number of passes: `i < 5` means five passes. Second, next week you will meet arrays, and arrays in C are numbered from zero. Nearly every loop in the finished game has this shape. Get used to it now.

---

## Part 5: Off-by-One Errors

### What is an off-by-one error?

An **off-by-one error** is a loop that runs one time too many, or one time too few. It is the most common bug in loops, and one of the most common bugs in all of programming. The program builds with no warning. It runs. It is just slightly wrong.

### The fence

Here is the classic puzzle. You are building a fence 10 metres long, with a post every metre. How many posts do you need?

```
   |---|---|---|---|---|---|---|---|---|---|
   0   1   2   3   4   5   6   7   8   9   10

   10 gaps between posts ...  but 11 posts
```

Most people say 10. The answer is 11. Counting the **things** and counting the **gaps between them** give answers that differ by one. Loops have the same trap.

### Four loops that look almost the same

Each of these was built and run. Look at what each one really printed:

| Loop | Passes | Printed |
| ---- | ------ | ------- |
| `for (int i = 1; i <= 5; i++)` | 5 | `1 2 3 4 5` |
| `for (int i = 0; i < 5; i++)` | 5 | `0 1 2 3 4` |
| `for (int i = 0; i <= 5; i++)` | **6** | `0 1 2 3 4 5` |
| `for (int i = 1; i < 5; i++)` | **4** | `1 2 3 4` |

The first two are right if you wanted five passes. The last two are off by one. The only differences are one start value and one `=` sign.

### How to count the passes

| Shape of the loop | Number of passes |
| ----------------- | ---------------- |
| `for (int i = 0; i < n; i++)` | `n` |
| `for (int i = 1; i <= n; i++)` | `n` |
| `for (int i = a; i <= b; i++)` | `b - a + 1` |
| `for (int i = a; i < b; i++)` | `b - a` |

The `+ 1` in the third row is the fence post.

### How to check a loop

Before you trust a loop, ask three questions about it:

1. **What is the counter on the first pass?** Look at the init.
2. **What is the counter on the last pass?** Find the last value for which the condition is still true.
3. **Is that what I meant?** Check both ends against what the loop is supposed to do.

For `for (int i = 1; i < 5; i++)`: the first pass has `i = 1`. The last value with `i < 5` true is `4`. If you meant "1 to 5", you can see the bug before you ever run the program.

> **Try it:** check your loops with a tiny number first. A loop that should run 1000 times is hard to check. The same loop with 3 in place of 1000 can be checked by eye, and an off-by-one error shows at once.

---

## Part 6: Infinite Loops and Ctrl+C

### What is an infinite loop?

An **infinite loop** is a loop whose condition never becomes false. The body runs again and again, and the program never gets past the loop.

Here is the countdown from Part 2 with one line missing:

```c
int n = 5;
while (n >= 1) {
    printf("%d\n", n);
}
```

There is no `n--`. The step is gone. `n` is 5, `5 >= 1` is true, the body prints `5`, and `n` is still 5. That will be true for ever.

This program builds with **no warning at all**. The compiler cannot tell you that a loop will never end. Run it, and this floods down the screen, thousands of lines a second:

```
5
5
5
5
5
5
```

### How to stop a runaway program

Hold the **Control** key and press **C**. This is written **Ctrl+C**. It tells macOS to stop the program that is running in that Terminal window, right now.

```
5
5
5
^C
```

The Terminal shows `^C` at the place where you pressed it, and gives you your prompt back. (A few more lines of `5` may appear after the `^C`. They were already on their way to the screen.)

> **Watch out:** remember Ctrl+C. It works on any program that is stuck in a Terminal window, not only on your own. It does no harm to your files. An infinite loop is not a disaster. It is a bug like any other: stop the program, find the missing step, and fix it.

### An infinite loop is not always loud

A loop that prints is easy to spot. A loop that only does math is silent:

```c
int n = 5;
int total = 0;
while (n >= 1) {
    total += n;
}
printf("total = %d\n", total);
```

Run this and you see **nothing**. The cursor just sits there. The program is not waiting for you. It is busy adding 5 to `total` millions of times a second, and it will never reach the `printf`. The cure is the same: Ctrl+C.

```
^C
```

When a program "hangs" like this, suspect a loop.

### The usual causes

| Cause | Example | Why it never ends |
| ----- | ------- | ----------------- |
| The step is missing | `while (n >= 1) { printf("%d\n", n); }` | `n` never changes |
| The step goes the wrong way | `for (int i = 5; i >= 1; i++)` | `i` climbs away from 1 instead of toward it |
| The step is zero | `health -= damage;` with `damage` at `0` | Taking away nothing changes nothing |
| `=` instead of `==` | `while (n = 5)` | This **stores** 5 in `n`, and 5 counts as true |
| A stray semicolon | `while (n >= 1);` | The semicolon **is** the body, an empty one |

The compiler catches the last two if your warnings are turned on. Here is what it says about the fourth:

```
assign.c:6:14: warning: using the result of an assignment as a condition without parentheses [-Wparentheses]
    6 |     while (n = 5) {
      |            ~~^~~
assign.c:6:14: note: place parentheses around the assignment to silence this warning
    6 |     while (n = 5) {
      |              ^  
      |            (    )
assign.c:6:14: note: use '==' to turn this assignment into an equality comparison
    6 |     while (n = 5) {
      |              ^
      |              ==
1 warning generated.
```

Read the last note: "use `==` to turn this assignment into an equality comparison." The compiler even shows you the fix.

### The stray semicolon

This one catches everybody once. Look closely at the end of the first line:

```c
for (int i = 1; i <= 3; i++);
{
    printf("hello\n");
}
```

There is a semicolon straight after the closing round bracket. To C, a semicolon on its own is a complete statement that does nothing. So the **loop's body is that semicolon**. The loop runs three times, doing nothing each time. Then the block in braces, which is no longer part of the loop, runs once.

```
semi.c:5:33: warning: for loop has empty body [-Wempty-body]
    5 |     for (int i = 1; i <= 3; i++);
      |                                 ^
semi.c:5:33: note: put the semicolon on a separate line to silence this warning
1 warning generated.
```

And when it runs, it prints `hello` once, not three times:

```
hello
```

> **Watch out:** never put a semicolon between the `)` of a loop and its `{`. The same goes for `if`. This is one more reason the rule of this book is **zero warnings**: the warning above is the only clue you get.

### Sometimes for ever is what you want

Not every endless loop is a bug. A game should keep running until the player decides to stop. That loop is meant to go on for as long as it is needed. The difference is that it has a way out: its condition asks "has the player closed the window?" You will read that exact loop in Part 11.

---

## Part 7: The `do ... while` Loop

### What is a `do ... while` loop?

A `while` loop asks first and acts second. A **`do ... while` loop** turns that round: it acts first and asks second. So its body always runs **at least once**.

```c
do {
    body
} while (condition);
```

```
     while                          do ... while
     -----                          ------------

   +-----------+                   +-----------+
+->| condition |-- false --+   +-->|   body    |
|  +-----------+           |   |   +-----------+
|        | true            |   |         |
|        v                 |   |         v
|  +-----------+           |   |   +-----------+
+--|   body    |           |   +---| condition |-- false --+
   +-----------+           |  true +-----------+           |
                           v                               v
                        (on)                            (on)
```

### See the difference

Here are both loops, starting with `n` at **0**:

```
   int n = 0;                          int n = 0;
   while (n >= 1) {                    do {
       printf("%d ", n);                   printf("%d ", n);
       n--;                                n--;
   }                                   } while (n >= 1);
```

| | `while` | `do ... while` |
| --- | --- | --- |
| First thing that happens | Check `0 >= 1`: false | Run the body: print `0`, `n` becomes -1 |
| Then | Leave | Check `-1 >= 1`: false. Leave. |
| Prints | nothing | `0` |
| Passes | 0 | 1 |

When the condition is true at the start, the two loops behave the same. They differ only when the condition is false at the start.

### When to use it

Use `do ... while` when the body **must** happen before the question makes sense. The classic case is a menu: show the menu, read the choice, and only then ask "was that a good choice, or do I show it again?"

| Loop | Checks | Fewest passes | Use it for |
| ---- | ------ | ------------- | ---------- |
| `while` | Before the body | 0 | Waiting for something |
| `for` | Before the body | 0 | Counting |
| `do ... while` | After the body | 1 | A body that must run once before you can ask |

> **Watch out:** a `do ... while` ends with a **semicolon** after the condition: `} while (n >= 1);`. It is the only loop that does. Leave it out and the build stops with an error.

`do ... while` is the least used of the three. The finished game does not use one at all. But you will meet it in other people's code, so you need to be able to read it.

---

## Part 8: `break` and `continue`

Sometimes the plain shape of a loop is not quite what you need. Two statements let you change course from **inside** the body.

### What is `break`?

**`break`** leaves the loop at once. The rest of the body is skipped, the step does not run, and the condition is not checked again. The program carries on at the first line after the loop.

```c
for (int i = 1; i <= 6; i++) {
    if (i == 4) break;
    printf("%d ", i);
}
```

| `i` | `i == 4` ? | What happens |
| --- | ---------- | ------------ |
| 1 | false | Print `1` |
| 2 | false | Print `2` |
| 3 | false | Print `3` |
| 4 | **true** | `break`: leave the loop. `4`, `5` and `6` are never printed. |

Output: `1 2 3`

### What is `continue`?

**`continue`** skips the rest of **this pass** and goes on to the next one. In a `for` loop, the step still runs, and then the condition is checked as usual.

```c
for (int i = 1; i <= 6; i++) {
    if (i == 3) continue;
    printf("%d ", i);
}
```

| `i` | `i == 3` ? | What happens |
| --- | ---------- | ------------ |
| 1 | false | Print `1` |
| 2 | false | Print `2` |
| 3 | **true** | `continue`: skip the `printf`, go to the step |
| 4 | false | Print `4` |
| 5 | false | Print `5` |
| 6 | false | Print `6` |

Output: `1 2 4 5 6`

### Side by side

```
   for (init; condition; step) {
       ...
       if (...) break;       ------------------+
       ...                                     |
       if (...) continue;    ---+              |
       ...                      |              |
   }                            |              |
      ^                         |              |
      +-- step, then condition <+              |
                                               |
   (the line after the loop)  <----------------+
```

| | `break` | `continue` |
| --- | --- | --- |
| Means | "I am done with this loop" | "I am done with this pass" |
| Jumps to | The line after the loop | The step, then the condition |
| Later passes | Do not happen | Still happen |

### An `if` on one line

Look at this line again:

```c
if (i == 4) break;
```

When the body of an `if` is **one short statement**, C lets you leave the braces off and write it on the same line. This book uses that form only for a short `break`, `continue` or `return` at the top of a block. Used like that, it is called a **guard**: a quick test that sends the odd cases away before the real work starts.

### `continue` in the real game

Here is a loop from the finished game, in `engine/drone.c`. It moves every drone, once per frame:

```c
    for (int i = 0; i < count; i++) {
        if (!drones[i].alive) continue;
        drone_chase(&drones[i], target, dt);
        world_collide(&drones[i].pos, DRONE_RADIUS);
        doors_collide(doors, door_count, &drones[i].pos, DRONE_RADIUS);
        drones[i].spin += DRONE_ROTOR_RATE * dt;
    }
```

There is plenty here you have not met: `drones[i]` is an array (next week) and `.alive` is a field of a struct (the week after). Ignore those. Look at the **shape**, because you can read all of it now:

- `for (int i = 0; i < count; i++)`: the count-from-zero loop from Part 4. It runs `count` times.
- `if (!drones[i].alive) continue;`: a guard. "If this drone is **not** alive, skip the rest of this pass." A drone you have shot down does not chase you.
- The last line uses `+=`.

A loop, a guard with `continue`, and a compound assignment. That is this week, in the real game.

> **Watch out:** `break` and `continue` only affect the loop they are **directly inside**. In a loop within a loop, a `break` in the inner one leaves the inner one only. The outer loop carries on.

---

## Part 9: Nested Loops

### What is a nested loop?

A **nested loop** is a loop inside the body of another loop. The one on the outside is the **outer loop**. The one inside is the **inner loop**.

Think of a clock. The minute hand goes all the way round, 60 steps, and only then does the hour hand move one step. Then the minute hand goes all the way round again.

For **each single pass** of the outer loop, the inner loop runs **all of its passes**, from the start.

### A grid

```c
for (int row = 0; row < 3; row++) {
    for (int col = 0; col < 5; col++) {
        printf("# ");
    }
    printf("\n");
}
```

The outer loop counts rows. The inner loop counts the marks in one row. After the inner loop has finished a row, `printf("\n")` moves to a new line, and the outer loop starts the next row.

```
# # # # #
# # # # #
# # # # #
```

### Trace it

| `row` | `col` goes | Inner loop prints | Then |
| ----- | ---------- | ----------------- | ---- |
| 0 | 0, 1, 2, 3, 4 | `# # # # # ` | new line |
| 1 | 0, 1, 2, 3, 4 | `# # # # # ` | new line |
| 2 | 0, 1, 2, 3, 4 | `# # # # # ` | new line |

`col` starts again at **0** for every row. That is because the inner loop's init, `int col = 0`, runs afresh each time the outer loop reaches it.

### How many times does the inner body run?

```
   outer passes  x  inner passes  =  total
        3        x       5        =   15
```

`printf("# ")` runs 15 times. `printf("\n")` runs 3 times, because it is in the outer body but **outside** the inner loop. The indentation shows you which loop each line belongs to. Keep your indentation honest and nested loops stay readable.

> **Look deeper:** nested loops multiply. A loop of 1000 inside a loop of 1000 runs its body a million times. That is where slow programs come from. A screen is a grid of dots called pixels, more than a million of them, and something has to visit every one, every frame. That work is exactly a loop over rows with a loop over columns inside it.

### Where grids show up

| Grid | Outer loop | Inner loop |
| ---- | ---------- | ---------- |
| A screen | Each row of pixels | Each pixel in the row |
| A chess board | Each rank | Each square in the rank |
| A level made of tiles | Each row of tiles | Each tile in the row |
| A times table | Each number 1 to 12 | Each number 1 to 12 |

---

## Part 10: Adding Up Inside a Loop

### What is an accumulator?

An **accumulator** is a variable that builds up an answer a little at a time, one pass after another. "Accumulate" means "gather up".

To add up the numbers from 1 to 10:

```c
int total = 0;
for (int i = 1; i <= 10; i++) {
    total += i;
}
```

It works the way you would add a column of numbers with a calculator: clear it to zero, then add each number in turn.

| Pass | `i` | `total` before | `total += i` | `total` after |
| ---- | --- | -------------- | ------------ | ------------- |
| 1 | 1 | 0 | 0 + 1 | 1 |
| 2 | 2 | 1 | 1 + 2 | 3 |
| 3 | 3 | 3 | 3 + 3 | 6 |
| 4 | 4 | 6 | 6 + 4 | 10 |
| 5 | 5 | 10 | 10 + 5 | 15 |
| 6 | 6 | 15 | 15 + 6 | 21 |
| 7 | 7 | 21 | 21 + 7 | 28 |
| 8 | 8 | 28 | 28 + 8 | 36 |
| 9 | 9 | 36 | 36 + 9 | 45 |
| 10 | 10 | 45 | 45 + 10 | **55** |

When the loop ends, `total` is 55. In Week 5a you will watch this exact table fill itself in, one row at a time, in LLDB.

### The pattern

Every accumulator has the same three steps:

```
   int total = 0;                      <-- 1. START it before the loop
   for (int i = 1; i <= 10; i++) {
       total += i;                     <-- 2. ADD to it inside the loop
   }
   return total;                       <-- 3. USE it after the loop
```

| Mistake | What goes wrong |
| ------- | --------------- |
| Forget `= 0` | `total` starts as junk, so the answer is junk |
| Put `int total = 0;` **inside** the loop | It is reset to zero on every pass, so the answer is just the last number |
| Use `=` instead of `+=` | Each pass throws the old total away |

> **Watch out:** the accumulator must be made **before** the loop, not inside it. A variable made inside the body is brand new on every pass. In Week 3 you saw in LLDB that a local variable with no start value holds junk. An accumulator makes that bug matter.

### Counting is accumulating too

`hits++` in the health loop of Part 2 is the same pattern. `hits` starts at 0 and grows by one each pass. A counter is just an accumulator that always adds one. In a game, the score, the ammo used and the time played are all accumulators that live across many frames.

---

## Part 11: A Game Is One Loop

Here is the big idea of the week.

### What is a frame?

A film is not really moving. It is a long row of still pictures, shown so fast that your eye joins them up. A game works the same way. Each still picture is called a **frame**. The number of frames shown each second is the **frame rate**, measured in **frames per second**, or **FPS**.

The game in this book runs at 60 FPS. That gives it about 16.7 thousandths of a second to make each picture. A blink takes about ten times longer than that.

### The three jobs of a frame

To make one frame, a game does three jobs, always in this order:

```
         +-----------------------------------+
         |  1. READ INPUT                    |
   +---->|     which keys are down?          |
   |     |     did the mouse move?           |
   |     +-----------------------------------+
   |                      |
   |                      v
   |     +-----------------------------------+
   |     |  2. UPDATE                        |
   |     |     move the player a little      |
   |     |     move the enemies a little     |
   |     +-----------------------------------+
   |                      |
   |                      v
   |     +-----------------------------------+
   |     |  3. DRAW                          |
   |     |     paint the world as it is now  |
   |     +-----------------------------------+
   |                      |
   +----------------------+
        about 60 times a second, until
        the player closes the window
```

Nothing moves smoothly inside a computer. On each frame the player is moved a tiny step and the whole scene is drawn again from nothing. Sixty tiny steps a second look like smooth walking.

That picture is a loop. It is called the **game loop**, and every game ever made has one.

### The real game loop

Here it is, from `engine/game.c`, in the finished game of this book. Nothing has been left out.

```c
void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}
```

That is the whole game loop: a `while` loop with a one-line body. Read it with what you know.

| Piece | Read it as |
| ----- | ---------- |
| `void game_run(Game *game)` | A function called `game_run` that hands nothing back. `Game *game` is the game's data. You meet structs in Week 7 and the `*` after that. For now: "the game." |
| `WindowShouldClose()` | A function call. It hands back true when the player has pressed Escape or clicked the window's close button, and false otherwise. Someone else wrote it. It comes with **raylib**, the library this book uses to open a window and draw. |
| `!` | "Not", from Week 4. It turns true into false and false into true. |
| `while (!WindowShouldClose())` | "While the window should **not** close" |
| `game_frame(game);` | The body: make one frame |

So in plain words: **as long as the player has not asked to quit, make another frame.**

Check it against the three things every loop needs, from Part 2:

| Piece | In the game loop |
| ----- | ---------------- |
| Start | The window was opened before the loop began |
| Condition | `!WindowShouldClose()` |
| Step toward the end | The **player** provides it, by pressing Escape |

This is a `while` loop and not a `for` loop, for the reason in Part 4: nobody knows how many frames there will be. It is the "wait until something happens" kind of loop. If you play for one minute, the body runs about 3,600 times. Play for an hour and it runs about 216,000 times.

### One frame

The body of the loop calls `game_frame`. Here it is, with its comment, straight from the same file:

```c
/**
 * @brief Run one frame: advance the game, then draw it.
 * @param game The game to run.
 * @return Nothing.
 */
static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}
```

Two lines. Update, then draw.

| Line | What it does |
| ---- | ------------ |
| `game_update(game, GetFrameTime());` | Moves everything forward by one frame. `GetFrameTime()` is another raylib function. It hands back how many seconds the last frame took, a small number near 0.0167. The return value of one call is passed straight in as the argument of another, as you did in Week 3. |
| `game_draw(game);` | Paints the scene as it now is |

Where is job 1, reading the input? It is inside `game_update`. The functions that `game_update` calls ask raylib which keys are held down and how far the mouse moved, and then move the player to match. So all three jobs are there: read, update, draw.

Two more things in this listing are new.

**`static`** in front of a function means "this function is private to this file." No other `.c` file can call `game_frame`. Only `game_run`, in the same file, needs it. A function like that is called a **helper**. Because it is private, it is **not** listed in the header, so its Doxygen comment sits right above its body instead. You will write two static helpers of your own this week.

And who makes it 60 frames a second? One line, earlier in the same file, where the window is opened:

```c
    SetTargetFPS(60);
```

That asks raylib to aim for 60 frames each second. If a frame is finished early, raylib waits out the rest of its time slot before the loop goes round again. Without that line the loop would spin as fast as the Mac allows, and the fans would soon tell you about it.

### How small the top of a game is

Put Week 3 and this week together. This is the game's `main`, and the loop it calls:

```
   main
     |
     +--> game_start      open the window, load everything
     |
     +--> game_run        while (!WindowShouldClose())  <----+
     |        |                                              |
     |        +--> game_frame                                |
     |                 |                                     |
     |                 +--> game_update   read and move      |
     |                 +--> game_draw     paint              |
     |                 |                                     |
     |                 +-------------------------------------+
     |
     +--> game_stop       close the window, tidy up
```

Everything you will ever see on the screen happens inside that one `while` loop.

### Your own game loop

You cannot open a window yet. But you can build the same loop in the Terminal, with a dot for a player:

```c
void count_frames(int frames)
{
    int x = 0;
    for (int frame = 1; frame <= frames; frame++) {
        x = count_update(x);
        count_draw(frame, x);
    }
}
```

Compare it with the real one:

| The real game | This week's pretend game |
| ------------- | ------------------------ |
| `while (!WindowShouldClose())` | `for (int frame = 1; frame <= frames; frame++)` |
| Runs until the player quits | Runs a set number of frames, so that it ends by itself |
| `game_update(game, GetFrameTime());` | `x = count_update(x);` |
| `game_draw(game);` | `count_draw(frame, x);` |
| The whole game's data | One number, `x`: where the dot is |
| Paints a 3D room | Prints one line of text |

The shape is the same: **update, then draw, again and again.** You will type this in the next part and run it in Part 13.

---

## Part 12: The Code of This Week

This week's program is called `count`. It runs every kind of loop from this week and prints what each one does. It is made of three C files and two build files.

| File | What is in it |
| ---- | ------------- |
| `count.h` | The declarations: the list of what the `count` module can do |
| `count.c` | The definitions: the loops themselves |
| `main.c` | The start of the program, which calls the `count` functions |
| `Makefile` | The recipe that `make` follows to build the program |
| `build.sh` | A script that builds the same program without `make` |

Here are the nine functions another file may call, and what each one teaches:

| Function | Loop it uses | The idea |
| -------- | ------------ | -------- |
| `count_up` | `for` | Counting up |
| `count_down` | `while` | Counting down, condition checked first |
| `count_once` | `do ... while` | The body always runs at least once |
| `count_skip` | `for` with `continue` | Skipping one pass |
| `count_stop` | `for` with `break` | Leaving a loop early |
| `count_sum` | `for` with `+=` | Accumulating a total |
| `count_hits` | `while` with `-=` | Looping until something happens |
| `count_grid` | `for` inside `for` | Nested loops |
| `count_frames` | `for` | A pretend game loop |

Type each file into the `WEEK005` folder. Typing it yourself, instead of copying it, is how it sticks.

### `count.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: count.h
 * Desc: The list of loop functions that other files may call.
 * Created: 2026-12-30
 */

#ifndef COUNT_H
#define COUNT_H

/** How far the dot moves in one simulated frame. */
#define COUNT_SPEED 2

/**
 * @brief Count up from one with a for loop and print each number.
 * @param last The last number to print.
 * @return Nothing.
 */
void count_up(int last);

/**
 * @brief Count down to one with a while loop and print each number.
 * @param first The first number to print.
 * @return Nothing.
 */
void count_down(int first);

/**
 * @brief Count down with a do-while loop, which always runs at least once.
 * @param first The first number to print.
 * @return Nothing.
 */
void count_once(int first);

/**
 * @brief Count up from one but leave one number out, using continue.
 * @param last The last number to print.
 * @param skip The number to leave out.
 * @return Nothing.
 */
void count_skip(int last, int skip);

/**
 * @brief Count up from one but leave the loop early, using break.
 * @param last The last number the loop could reach.
 * @param stop The number at which the loop ends early.
 * @return Nothing.
 */
void count_stop(int last, int stop);

/**
 * @brief Add up every whole number from one to a last number.
 * @param last The last number to add.
 * @return The sum of the numbers from one to last.
 */
int count_sum(int last);

/**
 * @brief Count the hits it takes to bring health down to zero.
 * @param health The health at the start.
 * @param damage The health one hit takes away. It must be more than zero.
 * @return The number of hits.
 */
int count_hits(int health, int damage);

/**
 * @brief Print a grid of marks with one loop inside another.
 * @param rows How many rows the grid has.
 * @param cols How many marks each row has.
 * @return Nothing.
 */
void count_grid(int rows, int cols);

/**
 * @brief Run a small pretend game loop that moves a dot each frame.
 * @param frames How many frames to run.
 * @return Nothing.
 */
void count_frames(int frames);

#endif /* COUNT_H */
```

### Breaking Down the Code: `count.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: count.h
 * Desc: The list of loop functions that other files may call.
 * Created: 2026-12-30
 */

```

The file header. It is a comment, so the compiler skips it. It says who wrote the file, what the file is called, and what it is for. Without it the program would still build, but a reader would have to guess the file's purpose.

```c
#ifndef COUNT_H
#define COUNT_H
```

The top of the include guard from Week 3. The first line asks, "is the name `COUNT_H` not defined yet?" The first time through, it is not, so the second line defines it and the header's text is used. If the header is pasted into the same file again, the first line's answer is no, and everything down to `#endif` is skipped.

```c
/** How far the dot moves in one simulated frame. */
#define COUNT_SPEED 2
```

A constant. The preprocessor swaps every `COUNT_SPEED` for `2`. It is the speed of the dot in the pretend game: two spaces per frame. It has a name so that a reader knows what the `2` means, and so that you can change the speed in one place. Without this line, `count.c` would not build, because `COUNT_SPEED` would be an unknown name.

```c
/**
 * @brief Count up from one with a for loop and print each number.
 * @param last The last number to print.
 * @return Nothing.
 */
void count_up(int last);
```

The Doxygen comment and the declaration of `count_up`. It takes one `int`, the number to stop at, and hands nothing back. The parameter is called `last`, not `n`, because `last` tells you the loop **includes** that number. A good name is the first defence against an off-by-one error.

```c
/**
 * @brief Count down to one with a while loop and print each number.
 * @param first The first number to print.
 * @return Nothing.
 */
void count_down(int first);
```

The declaration of `count_down`. This time the parameter is called `first`, because a countdown **starts** at the number it is given.

```c
/**
 * @brief Count down with a do-while loop, which always runs at least once.
 * @param first The first number to print.
 * @return Nothing.
 */
void count_once(int first);
```

The declaration of `count_once`. It has the same signature as `count_down`. The `@brief` line tells you what is different about it: its loop is a `do ... while`.

```c
/**
 * @brief Count up from one but leave one number out, using continue.
 * @param last The last number to print.
 * @param skip The number to leave out.
 * @return Nothing.
 */
void count_skip(int last, int skip);
```

The declaration of `count_skip`. Two parameters, so two `@param` lines, in the same order as in the brackets.

```c
/**
 * @brief Count up from one but leave the loop early, using break.
 * @param last The last number the loop could reach.
 * @param stop The number at which the loop ends early.
 * @return Nothing.
 */
void count_stop(int last, int stop);
```

The declaration of `count_stop`. Read the two `@param` lines closely. `last` is the number the loop **could** reach. `stop` is where it really ends. The comment has to say which is which, because the types alone cannot: both are `int`.

```c
/**
 * @brief Add up every whole number from one to a last number.
 * @param last The last number to add.
 * @return The sum of the numbers from one to last.
 */
int count_sum(int last);
```

The declaration of `count_sum`. It is the first one this week that starts with `int`. It prints nothing. It works an answer out and hands it back, so the `@return` line says what that answer is.

```c
/**
 * @brief Count the hits it takes to bring health down to zero.
 * @param health The health at the start.
 * @param damage The health one hit takes away. It must be more than zero.
 * @return The number of hits.
 */
int count_hits(int health, int damage);
```

The declaration of `count_hits`. Look at the last sentence of the `damage` line: "It must be more than zero." That is a warning to whoever calls the function. With `damage` at zero the health would never go down, and the loop inside would never end. When a function has a rule like that, the header is the place to say so.

```c
/**
 * @brief Print a grid of marks with one loop inside another.
 * @param rows How many rows the grid has.
 * @param cols How many marks each row has.
 * @return Nothing.
 */
void count_grid(int rows, int cols);
```

The declaration of `count_grid`. `rows` comes first and `cols` second. "Cols" is short for columns.

```c
/**
 * @brief Run a small pretend game loop that moves a dot each frame.
 * @param frames How many frames to run.
 * @return Nothing.
 */
void count_frames(int frames);
```

The declaration of `count_frames`, the pretend game loop from Part 11.

Two functions of `count.c` are **not** in this header: `count_update` and `count_draw`. They are static helpers, private to `count.c`, so no other file needs to know they exist.

```c
#endif /* COUNT_H */
```

The last line of the include guard. It closes the `#ifndef` at the top. Without it, the preprocessor would reach the end of the file still looking for it, and the build would stop.

### `count.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: count.c
 * Desc: The bodies of the loop functions listed in count.h.
 * Created: 2026-12-30
 */

#include "count.h"

#include <stdio.h>

void count_up(int last)
{
    printf("up:    ");
    for (int i = 1; i <= last; i++) {
        printf("%d ", i);
    }
    printf("\n");
}

void count_down(int first)
{
    int n = first;
    printf("down:  ");
    while (n >= 1) {
        printf("%d ", n);
        n--;
    }
    printf("liftoff\n");
}

void count_once(int first)
{
    int n = first;
    printf("once:  ");
    do {
        printf("%d ", n);
        n--;
    } while (n >= 1);
    printf("\n");
}

void count_skip(int last, int skip)
{
    printf("skip:  ");
    for (int i = 1; i <= last; i++) {
        if (i == skip) continue;
        printf("%d ", i);
    }
    printf("\n");
}

void count_stop(int last, int stop)
{
    printf("stop:  ");
    for (int i = 1; i <= last; i++) {
        if (i == stop) break;
        printf("%d ", i);
    }
    printf("\n");
}

int count_sum(int last)
{
    int total = 0;
    for (int i = 1; i <= last; i++) {
        total += i;
    }
    return total;
}

int count_hits(int health, int damage)
{
    int hits = 0;
    while (health > 0) {
        health -= damage;
        hits++;
    }
    return hits;
}

void count_grid(int rows, int cols)
{
    for (int row = 0; row < rows; row++) {
        for (int col = 0; col < cols; col++) {
            printf("# ");
        }
        printf("\n");
    }
}

/**
 * @brief Work out where the dot is after one more frame.
 * @param x Where the dot is now.
 * @return Where the dot is one frame later.
 */
static int count_update(int x)
{
    return x + COUNT_SPEED;
}

/**
 * @brief Print one frame: its number, the dot's position, and the dot.
 * @param frame The number of the frame.
 * @param x Where the dot is, in spaces from the left wall.
 * @return Nothing.
 */
static void count_draw(int frame, int x)
{
    printf("frame %d  x = %d  |", frame, x);
    for (int i = 0; i < x; i++) {
        printf(" ");
    }
    printf("@\n");
}

void count_frames(int frames)
{
    int x = 0;
    for (int frame = 1; frame <= frames; frame++) {
        x = count_update(x);
        count_draw(frame, x);
    }
}
```

### Breaking Down the Code: `count.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: count.c
 * Desc: The bodies of the loop functions listed in count.h.
 * Created: 2026-12-30
 */

```

The file header, with this file's own name and purpose.

```c
#include "count.h"

#include <stdio.h>
```

The module's own header first, then a blank line, then the system header. `count.h` brings in `COUNT_SPEED` and lets the compiler check each body below against its declaration. `stdio.h` declares `printf`. Without the first, `COUNT_SPEED` would be unknown. Without the second, every `printf` would be a "call to undeclared function".

#### `count_up`

```c
void count_up(int last)
{
    printf("up:    ");
```

The definition of `count_up` begins. The first line of the body prints a label, so that you can tell the lines of output apart. There is no `\n` at the end of it, so the numbers that follow will land on the same line.

```c
    for (int i = 1; i <= last; i++) {
```

The `for` line, with its three parts. Init: make `i` and set it to 1. Condition: go round as long as `i` is less than or equal to `last`. Step: add one to `i` after each pass. The condition uses the **parameter** `last`, not a fixed number, so the caller decides how far the loop counts.

```c
        printf("%d ", i);
    }
```

The body: print the counter, then a space. It is indented one level deeper than the `for`, to show that it belongs to the loop. The closing brace ends the body. From here the program runs the step and goes back up to the condition.

```c
    printf("\n");
}
```

This line is **after** the loop, so it runs once, when the counting is finished. It ends the line of output. Without it, the next function's label would be glued to the end of this row of numbers.

#### `count_down`

```c
void count_down(int first)
{
    int n = first;
    printf("down:  ");
```

`count_down` begins by copying its parameter into a local variable called `n`. The loop will change `n`, and `first` is left alone. That keeps the meaning of `first` true for the whole function: it is always the number the countdown began at. Then the label is printed.

```c
    while (n >= 1) {
```

The `while` line. The condition is checked now, before the first pass, and again before every pass after it. If `first` were 0, this would be false at once, and the body would never run.

```c
        printf("%d ", n);
        n--;
    }
```

The body. Print `n`, then take one away from it. The `n--` is the step. It is the line that moves the loop toward its end. Delete it and you have the infinite loop from Part 6.

```c
    printf("liftoff\n");
}
```

After the loop: print `liftoff` and end the line. This runs once, whether the body ran five times or not at all.

#### `count_once`

```c
void count_once(int first)
{
    int n = first;
    printf("once:  ");
```

The same opening as `count_down`: a working copy of the parameter, then a label.

```c
    do {
        printf("%d ", n);
        n--;
```

The word `do` starts the loop. There is **no condition here**. The body runs straight away: print `n`, then take one away.

```c
    } while (n >= 1);
```

The condition comes at the bottom, after the body has already run once. If it is true, the program jumps back up to `do`. If it is false, the loop is over. Note the semicolon at the end. A `do ... while` needs it.

```c
    printf("\n");
}
```

End the line of output. Apart from the shape of the loop, this function matches `count_down` line for line. Called with 0, `count_down` prints no numbers and `count_once` prints one.

#### `count_skip`

```c
void count_skip(int last, int skip)
{
    printf("skip:  ");
    for (int i = 1; i <= last; i++) {
```

A label, then the same counting loop as `count_up`.

```c
        if (i == skip) continue;
```

The guard. If the counter equals the number to leave out, `continue` abandons this pass. The `printf` below is skipped. The program goes to the step, `i++`, and then to the condition. Note the `==`: two equals signs to compare.

```c
        printf("%d ", i);
    }
    printf("\n");
}
```

On every other pass, print the counter. After the loop, end the line.

#### `count_stop`

```c
void count_stop(int last, int stop)
{
    printf("stop:  ");
    for (int i = 1; i <= last; i++) {
        if (i == stop) break;
```

`count_stop` is `count_skip` with one word changed: `break` in place of `continue`. When the counter equals `stop`, `break` leaves the loop for good. The step does not run. The condition is not checked again.

```c
        printf("%d ", i);
    }
    printf("\n");
}
```

Print the counter on the passes before the stop. After a `break`, the program lands on the first line after the loop's closing brace, which is this `printf("\n")`. So the line of output is always ended properly, however the loop finished.

#### `count_sum`

```c
int count_sum(int last)
{
    int total = 0;
```

`count_sum` hands back an `int`. Its first line makes the accumulator and starts it at zero. This line is **above** the loop. Without the `= 0`, `total` would start as junk.

```c
    for (int i = 1; i <= last; i++) {
        total += i;
    }
```

The loop. On each pass, add the counter to the running total. `total += i` is short for `total = total + i`.

```c
    return total;
}
```

After the loop, hand the finished total back to the caller. This function does not print. It only answers. Printing is the caller's job.

#### `count_hits`

```c
int count_hits(int health, int damage)
{
    int hits = 0;
```

Another accumulator, this one a counter of hits, started at zero.

```c
    while (health > 0) {
        health -= damage;
        hits++;
    }
```

A `while` loop, because nobody knows the number of passes in advance. As long as there is health left: take one hit's damage off it, and count the hit. `health -= damage` is the step that moves toward the end.

This loop changes its own parameter, `health`. That is allowed. A parameter is a local variable, and it holds a **copy** of what the caller passed in. The caller's own number is not touched.

```c
    return hits;
}
```

Hand back the number of hits.

#### `count_grid`

```c
void count_grid(int rows, int cols)
{
    for (int row = 0; row < rows; row++) {
```

The outer loop. It counts from zero with `<`, the shape from Part 4, so it runs exactly `rows` times. The counter is called `row`, which is clearer than `i` here.

```c
        for (int col = 0; col < cols; col++) {
            printf("# ");
        }
```

The inner loop, indented one level deeper because it is inside the body of the outer one. It runs `cols` times and prints one mark each time. Its counter must have a different name from the outer one. This whole loop runs from the start for **each** pass of the outer loop.

```c
        printf("\n");
    }
}
```

Still inside the outer loop, but after the inner one: end the row. The first closing brace here ends the outer loop. The second ends the function.

#### `count_update`

```c
/**
 * @brief Work out where the dot is after one more frame.
 * @param x Where the dot is now.
 * @return Where the dot is one frame later.
 */
static int count_update(int x)
{
    return x + COUNT_SPEED;
}
```

The first static helper. `static` makes it private to `count.c`. Because it is not in the header, its Doxygen comment sits here, directly above it. It has to be written **above** `count_frames`, which calls it, because there is no declaration in a header to tell the compiler about it earlier.

The body is one line: the new position is the old position plus the speed. This is the "update" job of the pretend game. It answers and prints nothing.

#### `count_draw`

```c
/**
 * @brief Print one frame: its number, the dot's position, and the dot.
 * @param frame The number of the frame.
 * @param x Where the dot is, in spaces from the left wall.
 * @return Nothing.
 */
static void count_draw(int frame, int x)
{
    printf("frame %d  x = %d  |", frame, x);
```

The second static helper. This is the "draw" job. Its first line prints the frame number, the position, and a `|` that stands for the left wall.

```c
    for (int i = 0; i < x; i++) {
        printf(" ");
    }
```

A loop that prints `x` spaces. It counts from zero with `<`, so it runs exactly `x` times. This is how a number becomes a place on the screen: the bigger `x` is, the further right the dot lands.

```c
    printf("@\n");
}
```

After the spaces, print the dot, `@`, and end the line.

#### `count_frames`

```c
void count_frames(int frames)
{
    int x = 0;
```

The pretend game loop. `x` is the whole state of this tiny game: where the dot is. It is made **before** the loop, because it must last from one frame to the next. If it were made inside the loop, the dot would be reset to the wall on every frame and would never move.

```c
    for (int frame = 1; frame <= frames; frame++) {
```

One pass of this loop is one frame. The counter is called `frame`, and it runs from 1 to `frames`.

```c
        x = count_update(x);
        count_draw(frame, x);
    }
}
```

The body is the game loop in two lines: **update**, then **draw**. The first line passes the old position to `count_update` and stores the new one back in `x`. The second passes the frame number and the new position to `count_draw`. Set this beside `game_frame` from Part 11. It is the same shape.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: run every loop of the week and print the results.
 * Created: 2026-12-30
 */

#include "count.h"

#include <stdio.h>

/**
 * @brief Run the five loops that print a row of numbers.
 * @return Nothing.
 */
static void main_counts(void)
{
    count_up(5);
    count_down(5);
    count_once(0);
    count_skip(6, 3);
    count_stop(6, 4);
}

/**
 * @brief Print the answers of the two loops that work a number out.
 * @return Nothing.
 */
static void main_totals(void)
{
    printf("sum:   %d\n", count_sum(10));
    printf("hits:  %d\n", count_hits(100, 35));
}

/**
 * @brief Program entry point. Runs the counts, the totals, the grid and the frames.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_counts();
    main_totals();
    count_grid(3, 5);
    count_frames(4);
    return 0;
}
```

### Breaking Down the Code: `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: main.c
 * Desc: The program's start: run every loop of the week and print the results.
 * Created: 2026-12-30
 */

```

The file header for `main.c`.

```c
#include "count.h"

#include <stdio.h>
```

`count.h` for the declarations of the `count` functions. `stdio.h` because this file calls `printf` itself, in `main_totals`. A file includes what it uses.

```c
/**
 * @brief Run the five loops that print a row of numbers.
 * @return Nothing.
 */
static void main_counts(void)
{
```

A static helper of `main.c`. This program has nine calls to make, and no function body in this book is longer than eight lines, so `main` is split into smaller jobs. The name follows the `module_action` rule: the module is `main`, and the action is "counts".

```c
    count_up(5);
    count_down(5);
    count_once(0);
```

Count up to 5. Count down from 5. Then call `count_once` with **0**, to show that a `do ... while` runs its body once even when the condition is false from the start.

```c
    count_skip(6, 3);
    count_stop(6, 4);
}
```

Count to 6, leaving out 3. Then count toward 6, but stop on reaching 4.

```c
/**
 * @brief Print the answers of the two loops that work a number out.
 * @return Nothing.
 */
static void main_totals(void)
{
    printf("sum:   %d\n", count_sum(10));
    printf("hits:  %d\n", count_hits(100, 35));
}
```

The second helper. `count_sum` and `count_hits` only answer, so the printing is done here. In each line the call runs first, and the value it returns fills the `%d`. The first adds up 1 to 10. The second asks how many hits of 35 it takes to use up 100 health.

```c
/**
 * @brief Program entry point. Runs the counts, the totals, the grid and the frames.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_counts();
    main_totals();
```

`main`, where the program starts. It calls the two helpers above it.

```c
    count_grid(3, 5);
    count_frames(4);
```

Print a grid of 3 rows and 5 columns. Then run the pretend game for 4 frames.

```c
    return 0;
}
```

Hand zero back to macOS: the program ended well.

Look at the shape of `main`: five lines, each one a job with a clear name. The real game's `main` is the same size.

### `Makefile`

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# make        builds the count program with Clang.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := count

# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra

# Every C file of the program, and the header they share
SOURCES := main.c count.c
HEADERS := count.h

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

The banner. Lines that start with `#` are comments. It says what the file is and how to use it.

```makefile
# The program of this week
PROGRAM := count
```

A Makefile variable that holds the name of the program to build. Later lines write `$(PROGRAM)` to use it.

```makefile
# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra
```

`CC` is the compiler. `CFLAGS` holds its options: the C17 rules, and the warnings turned on. Those warnings are what caught the stray semicolon and the `=` in a condition in Part 6. Without them, both bugs would build in silence.

```makefile
# Every C file of the program, and the header they share
SOURCES := main.c count.c
HEADERS := count.h
```

Every `.c` file of the program, and its header.

```makefile
# Build the program by default
all: $(PROGRAM)
```

The first rule in the file, so it is the one that runs when you type just `make`. It says: "to make `all`, first make `count`."

```makefile
# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@
```

The rule that does the work. The first line says `count` is built from `main.c`, `count.c` and `count.h`, so `make` rebuilds it when any of the three is newer than it. The second line, which must start with a Tab, is the command. `$@` stands for the target, `count`. With the variables filled in it becomes:

```
cc -std=c17 -Wall -Wextra main.c count.c -o count
```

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

`all` and `clean` are names of jobs, not names of files. This line tells `make` so. Without it, a file that happened to be called `clean` would stop `make clean` from working.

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
# Clang compiles main.c and count.c and links them into one
# program called count that you can run. This does the same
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
PROGRAM="count"
SOURCES="main.c count.c"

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

The first line of a script names the program that runs it: `bash`, the shell.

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

Three safety switches. `-e` stops the script when a command fails. `-u` stops it if it uses a variable that was never set. `-o pipefail` makes a chain of commands count as failed if any part fails. Without this line, the script would print "Built" after a failed compile.

```bash
# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="count"
SOURCES="main.c count.c"
```

Three shell variables. `HERE` is worked out: it is the folder this script lives in. `PROGRAM` and `SOURCES` mean the same as in the Makefile.

```bash
# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"
```

Move into the week's folder, so that the script works wherever you run it from. Then run the same command as the Makefile. `$SOURCES` has no quotes, on purpose: the shell must split it into two words.

```bash
# Say that the build worked
echo "Built: $PROGRAM"
```

Print one line to say it worked. Because of `set -e`, this line is reached only if the compile succeeded.

---

## Part 13: Build and Run It

### Step 1: Go to the folder

Open Terminal and move into the week's folder:

```
cd WEEK005
```

### Step 2: Build

```
make
```

`make` prints the command it runs:

```
cc -std=c17 -Wall -Wextra main.c count.c -o count
```

No warnings and no errors. If you see any, compare your files with the listings above, character by character. This week the usual slips are a comma where a semicolon belongs inside the `for` brackets, and a missing closing brace on a loop.

### Step 3: Predict, then run

> **Stop and predict:** the program prints fourteen lines. Write down what you expect for each of these calls before you run it: `count_up(5)`, `count_down(5)`, `count_once(0)`, `count_skip(6, 3)`, `count_stop(6, 4)`, `count_sum(10)`, `count_hits(100, 35)`. How many `#` marks will `count_grid(3, 5)` print? Where will the dot be on frame 4?

```
./count
```

```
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
frame 1  x = 2  |  @
frame 2  x = 4  |    @
frame 3  x = 6  |      @
frame 4  x = 8  |        @
```

### Step 4: Check every line

| Line of output | Call | Why |
| -------------- | ---- | --- |
| `up:    1 2 3 4 5` | `count_up(5)` | `i` went 1 to 5. The loop ended when `i` reached 6. |
| `down:  5 4 3 2 1 liftoff` | `count_down(5)` | `n` went 5 to 1. The loop ended when `n` reached 0. |
| `once:  0` | `count_once(0)` | The body ran before the condition was checked, so `0` was printed. Then `-1 >= 1` was false. |
| `skip:  1 2 4 5 6` | `count_skip(6, 3)` | `continue` skipped the pass where `i` was 3. The loop went on. |
| `stop:  1 2 3` | `count_stop(6, 4)` | `break` left the loop when `i` reached 4. |
| `sum:   55` | `count_sum(10)` | 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10 |
| `hits:  3` | `count_hits(100, 35)` | 100, then 65, then 30, then -5 |
| Three rows of five `#` | `count_grid(3, 5)` | 3 × 5 = 15 marks |
| Four `frame` lines | `count_frames(4)` | The dot moves 2 spaces each frame |

Did your prediction for `once:` say that nothing would be printed? That is the `do ... while` surprise. Did your prediction for `stop:` include a 4? The `break` runs before the `printf`.

### Step 5: See `make` skip work

```
make
```

```
make: Nothing to be done for `all'.
```

`count` is newer than all three of its files, so there is nothing to do.

### Step 6: The other way to build

```
./build.sh
```

```
Built: count
```

### Step 7: Clean up

```
make clean
```

```
rm -f count
```

---

## Part 14: Watch It Run: The Dot Moves

This week's program prints text, so there are no pictures. The four `frame` lines are your pictures. Read them as four still frames of a very small film.

### Four frames

```
frame 1  x = 2  |  @
frame 2  x = 4  |    @
frame 3  x = 6  |      @
frame 4  x = 8  |        @
```

The `|` is a wall. The `@` is the dot. Look down the right-hand side: the dot steps away from the wall, the same distance every frame. If these four lines were shown one after another in the same place, sixty to the second, you would see a dot sliding to the right. That is all animation is.

### What happened on each frame

| `frame` | `x` at the start of the pass | `count_update(x)` returns | `x` after | `count_draw` prints |
| ------- | ---------------------------- | ------------------------- | --------- | ------------------- |
| 1 | 0 | 0 + 2 = 2 | 2 | 2 spaces, then `@` |
| 2 | 2 | 2 + 2 = 4 | 4 | 4 spaces, then `@` |
| 3 | 4 | 4 + 2 = 6 | 6 | 6 spaces, then `@` |
| 4 | 6 | 6 + 2 = 8 | 8 | 8 spaces, then `@` |
| (5) | 8 | `5 <= 4` is false | | The loop is over |

Look at the second column. Each frame starts where the last one ended. `x` remembers. It can do that because it was made **outside** the loop, above the `for` line. The loop's counter, `frame`, tells you **when** you are. The variable `x` tells you **where** you are. The real game is the same, with many more variables: where the player is, where each drone is, which doors are open.

### Change the speed

Open `count.h` and change one number:

```c
#define COUNT_SPEED 3
```

> **Stop and predict:** where will the dot be on each of the four frames now?

```
make
./count
```

The last four lines are now:

```
frame 1  x = 3  |   @
frame 2  x = 6  |      @
frame 3  x = 9  |         @
frame 4  x = 12  |            @
```

The dot covers more ground in the same number of frames. It is **faster**. Speed in a game is exactly this: how far a thing moves per frame. (The fourth line sits one place further right than you might expect, because `12` is one character wider than `9`.)

You changed one number in the header. You did not touch the loop. `count_update` is the only function that uses `COUNT_SPEED`, and the loop calls it once per frame.

Put the number back to `2` before you go on.

### What the real game adds

The pretend loop moves the dot the same distance every frame, whatever happens. The real game is a little smarter. Remember this line from `game_frame`:

```c
    game_update(game, GetFrameTime());
```

It passes in the **time** the last frame took. The game then moves each thing by its speed multiplied by that time. If one frame runs slow, things move a bit further on that frame to make up for it, so the player walks at the same speed on a fast Mac and a slow one. You will write that later in the book. The loop around it will still be the one you read this week.

---

## Your Turn

Do these in order. Build with `make` after each one, and fix every warning before you move on. Keep every function body at eight lines or fewer.

1. **Easy.** In `main.c`, change `count_up(5)` to `count_up(10)`. Before you run it: how many numbers will print, and what will `i` be when the loop ends?

2. **Easy.** Change `count_frames(4)` to `count_frames(6)`. Predict `x` on the last frame, then run it.

3. **Medium.** Write `void count_by(int last, int step)`. It prints the label `by:    ` and then counts up from **0** to `last` in steps of `step`, using `i += step` as the step of a `for` loop. Add the declaration, with a Doxygen comment, to `count.h`. Call `count_by(10, 2);` from `main`.

4. **Medium.** Write `int count_product(int last)`. It multiplies together every whole number from 1 to `last` and hands the answer back. Use `*=`. Think hard about the accumulator's start value. Print the answer for `count_product(5)` from `main`.

5. **Medium.** Break it on purpose, twice.
   - In `count_down`, delete the line `n--;`. Build it. Does the compiler warn you? Run it, then stop it with Ctrl+C. Put the line back.
   - In `count_sum`, change `i <= last` to `i < last`. What does `sum:` print now, and which number went missing? Put it back.

6. **Hard.** Write `void count_triangle(int rows)` with nested loops. Row 1 has one star, row 2 has two, and so on. `count_triangle(4)` prints:

   ```
   *
   * *
   * * *
   * * * *
   ```

   The clue: the inner loop's condition can use the **outer** loop's counter.

7. **Game.** Make the dot bounce. Add `#define COUNT_WALL 8` to `count.h`. Write `void count_bounce(int frames)` in `count.c`. It is like `count_frames`, but it keeps a second variable, `int speed = COUNT_SPEED;`, and adds `speed` to `x` each frame. When `x` reaches `COUNT_WALL` or comes back to `0`, turn the dot round with `speed = -speed;`. Call `count_bounce(9);` from `main` and watch the dot go out and come back.

---

## Review

1. When is the condition of a `while` loop checked? How many times is it checked if the body runs five times?
2. What are the three parts of a `for` loop? Which one runs only once?
3. Write `total = total + i;` and `i = i + 1;` in their shortest forms.
4. How many passes does `for (int i = 0; i < 8; i++)` make? What is the value of `i` on the last pass?
5. What is an off-by-one error? Give one loop that has one if the aim is to print 1 to 5.
6. What is an infinite loop, and how do you stop a program that is stuck in one?
7. How is a `do ... while` loop different from a `while` loop?
8. What is the difference between `break` and `continue`?
9. A loop of 4 passes has a loop of 6 passes inside it. How many times does the inner body run?
10. In `game_run`, what is the loop's condition, in plain words? What two jobs does `game_frame` do, and in what order?

The answers are at the end of the book.

---

## Key Takeaways

1. A loop runs a block of code again and again. You write the body once, and the loop decides how many times it runs.
2. Every loop needs three things: a start value, a condition that will one day be false, and a step that moves toward the end.
3. A `while` loop checks its condition before every pass, so its body may run zero times.
4. A `for` loop puts init, condition and step on one line. The order is: init once, then condition, body, step, round and round.
5. `i++` adds one. `i--` takes one away. `+=`, `-=`, `*=` and `/=` change a variable by any amount.
6. Use `for` when you are counting. Use `while` when you are waiting for something to happen.
7. `for (int i = 0; i < n; i++)` runs exactly `n` times. It is the most common loop in C.
8. An off-by-one error is one pass too many or too few. Check the first pass and the last pass of every loop.
9. An infinite loop never ends, and the compiler will not warn you. Ctrl+C stops the program.
10. A `do ... while` loop checks its condition after the body, so the body always runs at least once.
11. `break` leaves the loop. `continue` skips to the next pass.
12. With nested loops, the inner loop runs all of its passes for each single pass of the outer loop. The counts multiply.
13. An accumulator is started before the loop, changed inside it, and used after it.
14. A game is one loop: read the input, update the world, draw it, about 60 times a second, until the player quits.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Accumulator** | A variable that builds up an answer a little at a time, one pass after another. |
| **Body** | The block of code that a loop repeats. |
| **`break`** | The statement that leaves a loop at once. |
| **Comparison operator** | A sign that compares two values, such as `<`, `<=` or `==`. |
| **Compound assignment** | An operator that does math and an assignment in one go, such as `+=` or `-=`. |
| **Condition** | A question with a yes-or-no answer. In a loop, it decides whether to go round again. |
| **`continue`** | The statement that skips the rest of this pass and goes on to the next one. |
| **Counter** | A variable that keeps track of how many passes a loop has made. |
| **Ctrl+C** | The key press that stops the program running in a Terminal window. |
| **Decrement** | To take one away from a variable. Written `--`. |
| **`do ... while` loop** | A loop that runs its body first and checks its condition after, so the body runs at least once. |
| **`for` loop** | A loop with its init, condition and step together on one line. |
| **FPS** | Frames per second. |
| **Frame** | One still picture of a game. Also one pass of the game loop. |
| **Frame rate** | How many frames are shown each second. |
| **Game loop** | The loop at the heart of a game: read input, update, draw, again and again. |
| **Guard** | A short test at the top of a block that sends the odd cases away early. |
| **Helper** | A small function that exists to serve one other function in the same file. |
| **Increment** | To add one to a variable. Written `++`. |
| **Infinite loop** | A loop whose condition never becomes false. |
| **Initialisation** | Giving a variable its first value. The "init" part of a `for` loop. |
| **Inner loop** | The loop inside, in a nested loop. |
| **Iteration** | One trip through the body of a loop. Also called a pass. |
| **Logical operator** | `&&` (and), `\|\|` (or) or `!` (not). It joins or flips conditions. |
| **Loop** | A piece of code that runs a block again and again. |
| **Nested loop** | A loop inside the body of another loop. |
| **Off-by-one error** | A loop that runs one time too many or one time too few. |
| **Outer loop** | The loop on the outside, in a nested loop. |
| **Pass** | One trip through the body of a loop. |
| **raylib** | The library this book uses to open a window, read the keys and draw. |
| **Scope** | The part of a program where a name can be seen. |
| **`static`** | In front of a function: private to this file. |
| **Trace table** | A table you fill in by hand to follow a loop, one row for each check of the condition. |
| **`while` loop** | A loop that checks its condition first and repeats its body as long as the condition is true. |

---

Next: [Week 5a — Every Line and Every Step in LLDB](WEEK005a.md).
