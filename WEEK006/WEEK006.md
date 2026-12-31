# Week 6: Many Values, One Name: Arrays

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

- Say what an **array** is: many values of the same type, side by side, under one name
- Declare an array, fill it with an **initializer list**, and let the compiler count the values
- Read and write one **element** with its **index**, and explain why the first index is 0
- Walk an array with a `for` loop to find a total, the highest value, and a count
- Use `sizeof(a) / sizeof(a[0])` so the program counts the elements for you
- Pass an array and its length to a function, and say why the function works on the real array
- Explain what really happens when code goes **out of bounds**, and why C does not stop you
- Read a small **2D array** (a grid), and the real tables of the finished game, which are all arrays

This week belongs to **Chapter 6: Arrays** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 5

Last week you made the computer repeat work with a **loop**. The loop you will use most this week is the `for` loop. It has three parts between its round brackets, split by semicolons:

```c
for (int i = 0; i < 5; i++) {
    printf("%d\n", i);
}
```

| Part | In the example | When it runs |
| ---- | -------------- | ------------ |
| The start | `int i = 0` | Once, before anything else |
| The test | `i < 5` | Before every pass. If it is false, the loop ends. |
| The step | `i++` | After every pass |

That loop prints `0`, `1`, `2`, `3` and `4`. It makes five passes. It starts at **0** and stops **before** 5.

Two short forms from last week show up all through this one:

| Short form | Means the same as |
| ---------- | ----------------- |
| `i++` | `i = i + 1` |
| `total += x` | `total = total + x` |

Hold on to that picture of a counter going 0, 1, 2, 3, 4. This week you find out what that counter was made for.

---

## Part 1: What an Array Is

### The problem with one box at a time

In Week 2 you learned that a variable is a named box that holds **one** value. Now suppose a player finishes five levels, and you want to keep the score for each one. With what you know so far, you would write this:

```c
int score_0 = 90;
int score_1 = 72;
int score_2 = 85;
int score_3 = 60;
int score_4 = 100;
```

Five variables. To add them up you would write `score_0 + score_1 + score_2 + score_3 + score_4`. That works for five. Now think about a game:

| The game has | How many |
| ------------ | -------- |
| Drones | 8 |
| Walls, crates and other solid boxes | 31 |
| Points in the level's 3D model | Many thousands |

Nobody can write thirty-one variables called `box_0` to `box_30` and then write the same code thirty-one times. And a loop cannot help, because a loop has no way to say "the next variable, please". The names `score_0` and `score_1` look alike to you, but to the compiler they are two unrelated names.

### What is an array?

An **array** is a row of boxes that sit side by side in memory, all of the same type, with **one name** for the whole row. Each box in the row is called an **element**.

```c
int scores[5] = { 90, 72, 85, 60, 100 };
```

That one line makes five `int` boxes and fills them:

```
                 scores
   +------+------+------+------+------+
   |  90  |  72  |  85  |  60  | 100  |
   +------+------+------+------+------+
     [0]    [1]    [2]    [3]    [4]
```

The number under each box is its **index**: the number of that box in the row. You will meet the index properly in Part 3. For now, notice two things. There is one name, `scores`. And the numbers start at 0.

### An analogy: a row of lockers

Think of the lockers in a school hallway.

```
   +-----+-----+-----+-----+-----+
   |     |     |     |     |     |
   |  o  |  o  |  o  |  o  |  o  |     <-- one row, bolted together
   |     |     |     |     |     |
   +-----+-----+-----+-----+-----+
     #0    #1    #2    #3    #4        <-- a number on each door
```

| The lockers | The array |
| ----------- | --------- |
| The whole row has one name: "the Room 12 lockers" | The array has one name: `scores` |
| Every locker is the same size | Every element is the same type |
| Each door has a number | Each element has an index |
| You say "Room 12 lockers, number 3" | You write `scores[3]` |
| The row is bolted to the wall. You cannot add a locker. | An array's size is fixed when it is made |

### One type for the whole row

Every element of an array has the same type. You choose that type when you make the array.

| Declaration | What you get |
| ----------- | ------------ |
| `int scores[5];` | Five `int` boxes |
| `float prices[3];` | Three `float` boxes |
| `char letters[26];` | Twenty-six `char` boxes |

You cannot put an `int` in box 0 and a `float` in box 1. This rule is what makes arrays fast. Because every box is the same size, the computer can work out where any box is with one small sum. You will see that sum in Part 3.

### A variable and an array, side by side

| | A variable | An array |
| --- | --- | --- |
| Holds | One value | Many values |
| Name | One name for one box | One name for the whole row |
| You reach a value with | The name: `total` | The name and an index: `scores[2]` |
| A loop can visit every value | No | Yes |

That last row is the reason arrays exist. **An index is just a number, and a loop can count.** Put those two facts together and one loop can handle five scores, or thirty-one boxes, or ten thousand points, with the same three lines of code.

---

## Part 2: Making an Array

### The parts of a declaration

```
   type    name   how many         the values, in order
    |       |        |                     |
    v       v        v                     v
   int    scores    [5]    =    { 90, 72, 85, 60, 100 };
```

| Part | In the example | What it is |
| ---- | -------------- | ---------- |
| The type | `int` | The type of **every** element |
| The name | `scores` | The one name for the whole row |
| The size | `[5]` | How many elements there are |
| The initializer list | `{ 90, 72, 85, 60, 100 }` | The starting values |

The values in braces, split by commas, are called an **initializer list**. To **initialize** a variable is to give it its first value. The first value in the list goes into box 0, the second into box 1, and so on.

### Let the compiler count

You may leave the square brackets empty. The compiler then counts the values in the list and makes the array exactly that big:

```c
int scores[] = { 90, 72, 85, 60, 100 };
```

This is the same five-element array as before. This is the form this week's program uses, and it is the form the finished game uses for its tables. It has one big advantage: when you add a sixth value to the list, the array grows by itself. There is no `5` to forget to change.

> **Watch out:** empty brackets are allowed **only** when there is an initializer list to count. `int scores[];` on its own is an error, because the compiler has nothing to count.

### Five ways to make an array

| You write | You get | Why |
| --------- | ------- | --- |
| `int a[5] = { 7, 8, 9, 10, 11 };` | `7 8 9 10 11` | Every element is given a value |
| `int a[] = { 7, 8, 9, 10, 11 };` | `7 8 9 10 11` | The compiler counts: five |
| `int a[5] = { 7, 8 };` | `7 8 0 0 0` | A list that is too short is finished with zeros |
| `int a[5] = { 0 };` | `0 0 0 0 0` | The same rule: one zero given, the rest filled with zeros |
| `int a[5];` | Five junk values | Nothing was initialized |

The last row matters. An array with no initializer holds whatever was left in that memory. Here is what LLDB showed for this week's `scores` array at the instant **before** its initializer ran (you will do this yourself in Week 6a):

```
(int[5]) scores = ([0] = -129309408, [1] = 1, [2] = 1, [3] = 1, [4] = 93356416)
```

Junk. On your Mac the numbers will be different, and that is the point.

> **Watch out:** an array you did not initialize holds junk, exactly like the local variables in Week 3. When you want an array of zeros, write `= { 0 }`.

### What if the list is too long?

The compiler tells you. Here is the real warning when a sixth value is put in an array declared with `[5]`:

```
main.c:32:44: warning: excess elements in array initializer [-Wexcess-initializers]
   32 |     int scores[5] = { 90, 72, 85, 60, 100, 55 };
      |                                            ^~
1 warning generated.
```

"Excess elements" means "more values than boxes". The little `^~` points at the `55` that does not fit. With empty brackets this cannot happen, which is one more reason to let the compiler count.

### The size never changes

Once an array is made, it has that many elements for as long as it exists. You cannot stretch it and you cannot shrink it. If a level might hold up to eight drones, you make room for eight at the start. You will see the finished game do exactly that in Part 9.

---

## Part 3: The Index

### What is an index?

An **index** is the number of one element in an array. You write it in square brackets after the array's name:

```c
scores[0]    /* the first element:  90  */
scores[1]    /* the second element: 72  */
scores[4]    /* the fifth element:  100 */
```

Say `scores[2]` out loud as "scores at two" or "scores sub two".

### Counting starts at zero

This is the rule that trips up every beginner, so slow down here.

| In everyday words | In C | Value |
| ----------------- | ---- | ----- |
| The first score | `scores[0]` | 90 |
| The second score | `scores[1]` | 72 |
| The third score | `scores[2]` | 85 |
| The fourth score | `scores[3]` | 60 |
| The fifth and last score | `scores[4]` | 100 |

An array of 5 elements has the indexes 0, 1, 2, 3 and 4. **There is no `scores[5]`.**

| For an array of `count` elements | It is |
| -------------------------------- | ----- |
| The first index | `0` |
| The last index | `count - 1` |
| The number of indexes | `count` |

### Why zero?

Because an index is not really "which one". It is **how many steps from the start**.

Think of houses on a street. The street begins at the first house. To get to the first house you walk past zero houses. To get to the third house you walk past two.

```
   the street begins here
   |
   v
   +------+------+------+------+------+
   |  90  |  72  |  85  |  60  | 100  |
   +------+------+------+------+------+
   0 steps  1 step  2 steps 3 steps 4 steps
```

Memory works the same way. Every place in memory has a number, called its **address**. An `int` on your Mac takes up 4 **bytes** (a byte is the smallest numbered unit of memory). The elements sit side by side, so each one starts 4 bytes after the one before it.

Here are the real addresses of the five elements, read from LLDB in Week 6a:

```
        address         index   steps from start   value
   +---------------+
   |  0x16fdfe5e0  |    [0]     0 x 4 =  0 bytes     90
   +---------------+
   |  0x16fdfe5e4  |    [1]     1 x 4 =  4 bytes     72
   +---------------+
   |  0x16fdfe5e8  |    [2]     2 x 4 =  8 bytes     85
   +---------------+
   |  0x16fdfe5ec  |    [3]     3 x 4 = 12 bytes     60
   +---------------+
   |  0x16fdfe5f0  |    [4]     4 x 4 = 16 bytes    100
   +---------------+
```

(The addresses are written in **hexadecimal**, a way of counting that uses the digits 0 to 9 and then a to f. All you need from it today is that `e0`, `e4`, `e8`, `ec`, `f0` go up by 4 each time.)

To find `scores[3]`, the computer does one sum:

```
   where the array starts  +  index x size of one element
        0x16fdfe5e0        +    3   x   4            =   0x16fdfe5ec
```

With the first index at 0, that sum needs no extra step. That is why C counts from zero, and why every element can be found equally fast, whether the array has five elements or five million.

### Reading an element

An element is used just like a variable of its type. Anywhere an `int` can go, `scores[2]` can go:

| Use | Example |
| --- | ------- |
| Print it | `printf("%d\n", scores[2]);` |
| Copy it into a variable | `int third = scores[2];` |
| Do math with it | `int sum = scores[0] + scores[1];` |
| Test it | `if (scores[2] > 80) { ... }` |
| Pass it to a function | `greet_score("Ada", scores[2]);` (the function from Week 3) |

### Writing an element

Put the element on the left of `=` to change it:

```c
scores[2] = 99;
```

```
   before:   +------+------+------+------+------+
             |  90  |  72  |  85  |  60  | 100  |
             +------+------+------+------+------+

   after:    +------+------+------+------+------+
             |  90  |  72  |  99  |  60  | 100  |
             +------+------+------+------+------+
                             ^
                             only this box changed
```

Only box 2 changes. The other four are untouched. The short forms work as well: `scores[2] += 5;` adds 5 to that one element, and `scores[2]++;` adds 1.

### The index can be worked out

The index does not have to be a number you type. It can be a variable, or any piece of math that gives a whole number:

```c
int i = 3;
printf("%d\n", scores[i]);         /* prints 60  */
printf("%d\n", scores[i + 1]);     /* prints 100 */
printf("%d\n", scores[i - 3]);     /* prints 90  */
```

This is the whole secret of arrays. If the index can be a variable, then a loop can change that variable, and one line of code can reach every element in turn.

> **Watch out:** the square brackets mean two different things. In a **declaration**, `int scores[5]` says "make five elements". In every **other** place, `scores[4]` says "the element at index 4". So the largest index you may use is always one less than the number in the declaration.

---

## Part 4: Arrays and Loops

### The walk

Here is the loop from the Review again, with one change. Instead of printing `i`, it uses `i` as an index:

```c
for (int i = 0; i < 5; i++) {
    printf("scores[%d] = %d\n", i, scores[i]);
}
```

Visiting every element of an array in order, one at a time, is called **walking** the array. Follow the walk pass by pass:

| Pass | `i` | Test `i < 5` | `scores[i]` | What is printed |
| ---- | --- | ------------ | ----------- | --------------- |
| 1 | 0 | true | 90 | `scores[0] = 90` |
| 2 | 1 | true | 72 | `scores[1] = 72` |
| 3 | 2 | true | 85 | `scores[2] = 85` |
| 4 | 3 | true | 60 | `scores[3] = 60` |
| 5 | 4 | true | 100 | `scores[4] = 100` |
| | 5 | **false** | not read | The loop ends |

Look at the last row. When `i` reaches 5, the test `i < 5` is false, so the body does not run and `scores[5]` is never touched. The counter starts at the first index and the test stops it one short of the size. **The `for` loop and the array fit each other exactly.**

```
   for (int i = 0;  i < count;  i++)
            |          |         |
            |          |         +--- move to the next box
            |          +------------- stop before the box that is not there
            +------------------------ begin at the first box
```

Learn this line by heart. You will write it hundreds of times, and you will read it all through the finished game.

> **Watch out:** the test is `<`, not `<=`. With `i <= 5`, the loop makes a sixth pass and reads `scores[5]`, which does not exist. This slip is so common that it has a name: an **off-by-one error**. Part 7 shows what it really does.

### Pattern 1: the total

To add up every element, keep a running sum in a variable that starts at 0. A variable that collects an answer bit by bit is called an **accumulator**.

```c
int total = 0;
for (int i = 0; i < count; i++) {
    total += scores[i];
}
```

| Pass | `i` | `scores[i]` | `total` after the pass |
| ---- | --- | ----------- | ---------------------- |
| start | | | 0 |
| 1 | 0 | 90 | 90 |
| 2 | 1 | 72 | 162 |
| 3 | 2 | 85 | 247 |
| 4 | 3 | 60 | 307 |
| 5 | 4 | 100 | **407** |

The accumulator **must** start at 0. Without `= 0` it starts as junk, and the answer is junk plus 407.

### Pattern 2: the highest

To find the highest element, keep the best one you have seen so far. Start by saying "the first element is the best so far". Then look at each of the others. Whenever you find a bigger one, it becomes the new best.

```c
int best = scores[0];
for (int i = 1; i < count; i++) {
    if (scores[i] > best) {
        best = scores[i];
    }
}
```

| Pass | `i` | `scores[i]` | Is it bigger than `best`? | `best` after the pass |
| ---- | --- | ----------- | ------------------------- | --------------------- |
| start | | | | 90 |
| 1 | 1 | 72 | No | 90 |
| 2 | 2 | 85 | No | 90 |
| 3 | 3 | 60 | No | 90 |
| 4 | 4 | 100 | **Yes** | **100** |

Two details are worth a second look:

- The loop starts at `i = 1`, not 0. Element 0 is already in `best`, so there is no need to compare it with itself.
- `best` starts as `scores[0]`, not as `0`. If every score were below zero, a `best` that started at 0 would never be beaten, and the answer would be a number that is not in the array at all.

### Pattern 3: the count

To count the elements that pass a test, start a counter at 0 and add 1 each time the test is true.

```c
int found = 0;
for (int i = 0; i < count; i++) {
    if (scores[i] > limit) {
        found++;
    }
}
```

With `limit` set to 80:

| Pass | `i` | `scores[i]` | `scores[i] > 80`? | `found` after the pass |
| ---- | --- | ----------- | ----------------- | ---------------------- |
| start | | | | 0 |
| 1 | 0 | 90 | Yes | 1 |
| 2 | 1 | 72 | No | 1 |
| 3 | 2 | 85 | Yes | 2 |
| 4 | 3 | 60 | No | 2 |
| 5 | 4 | 100 | Yes | **3** |

### Three patterns, one shape

| Pattern | Starts with | Each pass | The game uses it for |
| ------- | ----------- | --------- | -------------------- |
| Total | `total = 0` | Add the element | Counting the drones still alive |
| Highest | `best = scores[0]` | Keep the bigger one | Finding the nearest or the furthest of something |
| Count | `found = 0` | Add 1 if a test is true | Counting how many pieces are collected |

Every one of them is the same walk with a different line in the middle. Almost every job a game does with a crowd is one of these.

---

## Part 5: How Many Elements? Ask the Compiler

### The trouble with a typed number

So far the loops have used `count`. Where does `count` come from? You could type it:

```c
int scores[] = { 90, 72, 85, 60, 100 };
int count = 5;
```

That works today. Next month you add a sixth score to the list and forget to change the `5`. The program still builds, with no warning, and it quietly ignores the new score. Two facts that must always agree (the length of the list and the number 5) are written in two places, and nothing keeps them in step.

### What is `sizeof`?

**`sizeof`** is a part of C that tells you how many bytes a thing takes up in memory. The compiler works the answer out while it builds your program.

| You write | The answer on your Mac | Because |
| --------- | ---------------------- | ------- |
| `sizeof(scores)` | 20 | The **whole** array: five `int`s |
| `sizeof(scores[0])` | 4 | One element: one `int` is 4 bytes |

Divide the first by the second, and you have the number of elements:

```
        sizeof(scores)        20 bytes in the whole row
   ---------------------  =  -------------------------  =  5 elements
       sizeof(scores[0])       4 bytes in one element
```

```c
int count = (int)(sizeof(scores) / sizeof(scores[0]));
```

You do not have to take those numbers on trust. In Week 6a you will ask LLDB all three questions, and it answers:

```
(lldb) p sizeof(scores)
(unsigned long) 20
(lldb) p sizeof(scores[0])
(unsigned long) 4
(lldb) p sizeof(scores) / sizeof(scores[0])
(unsigned long) 5
```

Now the list is the only place where the length is written. Add a value, and `sizeof(scores)` becomes 24, and `count` becomes 6, with no help from you. This formula works for an array of any type, because whatever the size of one element is, it divides out.

| Array | `sizeof` the array | `sizeof` one element | Elements |
| ----- | ------------------ | -------------------- | -------- |
| `int scores[5]` | 20 | 4 | 5 |
| `float f[3]` | 12 | 4 | 3 |
| `char c[3]` | 3 | 1 | 3 |

### What is that `(int)` in front?

`sizeof` does not answer with an `int`. It answers with a type made for sizes, called **`size_t`**, which LLDB shows above as `unsigned long`: a whole number that is never negative and can be very large. Your `count` is an `int`.

Writing a type in round brackets in front of a value is called a **cast**. It means "turn this value into that type". So `(int)( ... )` says "I know this is a `size_t`. Make it an `int`." The number 5 fits in an `int` with plenty of room, so nothing is lost.

> **Look deeper:** to print a `size_t` with `printf`, the placeholder is `%zu`, not `%d`. For example: `printf("%zu\n", sizeof(scores));` prints `20`.

### The finished game does this

This is not a beginner's trick that you will grow out of. Here are two lines from `engine/world.c` in the finished game:

```c
/** How many solid boxes the level holds. */
static const int WORLD_BOX_COUNT = sizeof(WORLD_BOXES) / sizeof(WORLD_BOXES[0]);
```

It is the same formula. The level has 31 solid boxes today. If a crate is added to the table tomorrow, the count becomes 32 by itself, and every loop that walks the table visits the new crate. You will read that table in Part 9.

> **Watch out:** this formula has one trap, and it is a big one. It works only in the function where the array was **made**. Inside a function that was *handed* the array, it gives the wrong answer. Part 6 shows you why, with the compiler's own warning.

---

## Part 6: Arrays and Functions

### Passing an array to a function

You want small functions (Week 3), so the loops from Part 4 should each live in a function of their own. A function that works on an array needs to be told two things: **which array**, and **how many elements** it has.

```c
int scores_total(const int scores[], int count);
```

| Parameter | Read it as |
| --------- | ---------- |
| `const int scores[]` | "an array of `int` called `scores`, which this function will only read" |
| `int count` | "how many elements it holds" |

The square brackets in the parameter are **empty**. The function is not making an array. It is being handed one, of whatever length the caller has. That is good news: one function can total an array of 5 scores, or 31, or 1000.

The call passes the array by its name alone, with no brackets:

```c
int count = (int)(sizeof(scores) / sizeof(scores[0]));
int total = scores_total(scores, count);
```

> **Watch out:** in the call, write `scores`, not `scores[]` and not `scores[5]`. `scores[5]` would mean "the one element at index 5", which is a single `int` that does not even exist.

### The function works on the real array, not a copy

This is the most important idea of the week. Stop and read it twice.

In Week 3 you learned that when you call a function, each argument is **copied** into its parameter. The function gets its own private copy, and nothing it does can change the caller's variable.

**Arrays are the exception.** When you pass an array, the elements are **not** copied. The function is told where the caller's array is, and it works on those very boxes.

```
   Passing an int (Week 3)

   main                greet_bonus
   +-----------+       +-----------+
   | coins = 3 | -copy-> | coins = 3 |     two boxes: a change in one
   +-----------+       +-----------+     never reaches the other


   Passing an array (this week)

   main                                    scores_add
   +----+----+----+----+-----+             +---------------------------+
   | 90 | 72 | 85 | 60 | 100 | <-----------+ scores: "it starts there" |
   +----+----+----+----+-----+             +---------------------------+

   one set of boxes: a change made by the function is a change for main
```

Why is C built this way? Think about the level's 3D model, with its many thousands of numbers. If every call copied all of them, the game would crawl. So C passes one small thing instead: the place in memory where the array starts.

That "place where it starts" has a name: a **pointer**. Week 8 is all about pointers, and it will explain exactly what is going on here. For this week, the rule is enough:

| You pass | The function gets | Can it change the caller's value? |
| -------- | ----------------- | --------------------------------- |
| An `int`, a `float`, a `char` | A private copy | No |
| An array | The caller's own array | **Yes** |

You will see proof in Week 6a. LLDB shows the array in `main` starting at address `0x16fdfe5e0`, and it shows the `scores` parameter inside `scores_total` holding that very same number.

### A function that changes the caller's array

Because the function works on the real array, a function can change it. This week's program has one that does:

```c
void scores_add(int scores[], int count, int bonus)
{
    for (int i = 0; i < count; i++) {
        scores[i] += bonus;
    }
}
```

After `main` calls `scores_add(scores, count, 5)`, every score **in `main`'s array** is 5 higher. The function returns nothing, and it does not need to. Its work is already in the caller's boxes.

```
   main's array before the call:   | 90 | 72 | 85 | 60 | 100 |

            scores_add(scores, count, 5);

   main's array after the call:    | 95 | 77 | 90 | 65 | 105 |
```

This is how the game moves its drones. One function is handed the array of drones, and when it returns, every drone in the game's own array is in its new place.

### `const`: a promise not to change the array

That power needs a safety catch. Most functions only want to **look** at an array. `scores_total` has no business changing a score. So how does a caller know which functions are safe?

By the word **`const`**. You met it in Week 3: it means "I promise not to change this". Compare the two signatures:

| Signature | The promise |
| --------- | ----------- |
| `int scores_total(const int scores[], int count)` | "I will only read your array." |
| `void scores_add(int scores[], int count, int bonus)` | No promise. This function may change your array. |

The compiler holds the function to its promise. Here is the real error when the line `scores[i] = 0;` is added inside `scores_total`:

```
scores.c:31:19: error: read-only variable is not assignable
   31 |         scores[i] = 0;
      |         ~~~~~~~~~ ^
1 error generated.
```

"Read-only" is the compiler's phrase for `const`. The build stops. So the rule for this book is: **if a function does not need to change an array, its parameter is `const`.** Then one look at a header tells you which functions can touch your data.

### Why you must pass the count

Here is the trap that Part 5 warned you about. Inside the function, `scores` is not the whole array. It is only the place where the array starts. So the function **cannot find out how long the array is.**

What if you try the `sizeof` formula inside `scores_total` anyway? The compiler warns you, twice. This is the real output:

```
scores.c:29:25: warning: sizeof on array function parameter will return size of 'const int *' instead of 'const int[]' [-Wsizeof-array-argument]
   29 |     count = (int)(sizeof(scores) / sizeof(scores[0]));
      |                         ^
scores.c:26:28: note: declared here
   26 | int scores_total(const int scores[], int count)
      |                            ^
scores.c:29:34: warning: 'sizeof (scores)' will return the size of the pointer, not the array itself [-Wsizeof-pointer-div]
   29 |     count = (int)(sizeof(scores) / sizeof(scores[0]));
      |                   ~~~~~~~~~~~~~~ ^
scores.c:26:28: note: pointer 'scores' declared here
   26 | int scores_total(const int scores[], int count)
      |                            ^
2 warnings generated.
```

Read the second warning: "will return the size of the pointer, not the array itself". The "place where it starts" takes 8 bytes on your Mac. So the formula gives 8 ÷ 4 = **2**, not 5. The program still runs, and here is what it prints:

```
Total:    162
```

162 is 90 + 72. The function added up the first two scores and stopped. It is wrong, and without the warnings you might never notice.

| Where you use `sizeof(scores) / sizeof(scores[0])` | What you get |
| -------------------------------------------------- | ------------ |
| In the function where the array was **made** | The real number of elements |
| In a function that was **handed** the array | A wrong number (2 on your Mac) |

That is why every array function in this book, and in the game, takes two things: **the array and its count.** They travel together, always.

### You cannot copy an array with `=`

One more surprise. You can copy an `int` with `=`. You cannot copy an array that way. Here is the real error for `copy = scores;` where both are arrays of five `int`:

```
main.c:35:10: error: array type 'int[5]' is not assignable
   35 |     copy = scores;
      |     ~~~~ ^
1 error generated.
```

To copy an array, you copy it one element at a time, with a loop:

```c
for (int i = 0; i < count; i++) {
    copy[i] = scores[i];
}
```

The finished game does this very thing when a level starts. You will read that loop in Part 9.

---

## Part 7: Going Out of Bounds

### C does not check

An index that is not one of the array's real indexes is **out of bounds**. For `scores`, with five elements, `scores[5]` is out of bounds. So is `scores[100]`, and so is `scores[-1]`.

Many languages check every index while the program runs and stop with a clear message if it is bad. **C does not.** Remember the sum from Part 3:

```
   where the array starts  +  index x size of one element
```

C does that sum for whatever index you give it and goes straight to that place in memory. If the index is 5, it goes to the place right after the last element, whatever happens to be there.

```
                      scores                      NOT part of scores
   +------+------+------+------+------+ +------+----------+----------+
   |  90  |  72  |  85  |  60  | 100  | |  ??  |    ??    |    ??    |
   +------+------+------+------+------+ +------+----------+----------+
     [0]    [1]    [2]    [3]    [4]      [5]      [6]        [7]
                                           ^
                                           memory that belongs to
                                           something else
```

Why does C not check? Because a check on every use of every index costs time, and C was built to be as fast as the machine allows. C trusts you to stay inside the array. This part shows you what happens when that trust is broken. Each experiment below was really run. Try them yourself, and put the file back as it was after each one.

### Experiment 1: the compiler catches the easy case

In `main.c`, add one line after the first `scores_report(scores, count);`:

```c
    scores[5] = 999;
```

Run `make`:

```
main.c:35:5: warning: array index 5 is past the end of the array (that has type 'int[5]') [-Warray-bounds]
   35 |     scores[5] = 999;
      |     ^      ~
main.c:32:5: note: array 'scores' declared here
   32 |     int scores[] = { 90, 72, 85, 60, 100 };
      |     ^
1 warning generated.
```

The compiler saw a plain `5` used on an array that it knows has five elements, and it warned you: "array index 5 is past the end of the array". It even shows where the array was declared.

But it is only a **warning**. The program was still built. Run it, and the output looks perfectly normal. The number 999 was written into memory that is not part of the array, and nothing visible went wrong. That is not good luck. That is the worst kind of bug: one that does damage and says nothing.

Take the line out again.

### Experiment 2: the compiler misses the common case

Now change the first report line in `main.c` to pass a count that is one too big:

```c
    scores_report(scores, count + 1);
```

> **Stop and predict:** will `make` print a warning this time?

```
cc -std=c17 -Wall -Wextra main.c scores.c -o scores
```

No warning at all. The bad index is not a number in the source any more. It is worked out while the program runs, inside a loop, inside another function. The compiler cannot see it. Run the program:

```
------------------------------
scores[0] = 90
scores[1] = 72
scores[2] = 85
scores[3] = 60
scores[4] = 100
scores[5] = 2
Total:    409
Highest:  100
Above 80: 3
```

There is a `scores[5]`, and it "holds" 2. The total is 409, not 407. Nobody put a 2 there on purpose. It is whatever was sitting in the next four bytes of memory on this run. On your Mac it may be a different number. The program did not crash and did not complain. It printed a wrong total with a straight face.

### Experiment 3: read further, get junk

Change the `+ 1` to `+ 3` and run the program twice:

```c
    scores_report(scores, count + 3);
```

The first run:

```
scores[4] = 100
scores[5] = 2
scores[6] = 375718126
scores[7] = 1074252617
Total:    1449971152
Highest:  1074252617
Above 80: 5
```

The second run, a moment later, with no change to the program:

```
scores[4] = 100
scores[5] = 2
scores[6] = -2128543597
scores[7] = -462393492
Total:    1704030616
Highest:  100
Above 80: 3
```

The same program gave two different answers. The "highest score" was over a billion the first time and 100 the second. Your numbers will be different again. A program that reads out of bounds is not just wrong. It is wrong in a different way each time, which makes the bug very hard to track down.

### Experiment 4: write further, and the program is killed

Reading out of bounds gives junk. **Writing** out of bounds breaks things. Put the report line back to `scores_report(scores, count);`, and change the `scores_add` line instead:

```c
    scores_add(scores, count + 3, SCORES_BONUS);
```

Again `make` gives no warning. Run it. The whole output is printed, and it all looks right. Then, at the very end:

```
Player 0:  10  20  30  40  = 100
Player 1:   5   5   5   5  = 20
Player 2:   0  50   0  50  = 100
------------------------------
zsh: abort      ./scores
```

`zsh: abort`. Your shell is telling you that the program did not end by itself. It was killed.

Here is what happened. `scores_add` added 5 to `scores[5]`, `scores[6]` and `scores[7]`, which are not scores. The compiler on your Mac puts a secret guard value in memory just after an array like this one. Just before `main` returns, the program checks the guard. Those two junk numbers in Experiment 3, the ones that changed on every run, **were** the guard. `scores_add` changed it, the check failed, and the program stopped itself at once.

Notice **when** it was caught: not when the bad write happened, but much later, at the end of `main`, after everything had been printed. With out-of-bounds bugs, the place where the program falls over is often far from the place where the mistake is.

Put the line back to `scores_add(scores, count, SCORES_BONUS);`.

### What the four experiments show

| Experiment | The mistake | Did the compiler warn? | What happened |
| ---------- | ----------- | ---------------------- | ------------- |
| 1 | `scores[5] = 999;` | Yes: `-Warray-bounds` | It ran, and looked normal |
| 2 | A loop reads 1 past the end | No | A wrong total: 409 |
| 3 | A loop reads 3 past the end | No | Junk, different on each run |
| 4 | A loop writes 3 past the end | No | The program was killed at the end |

The same kind of mistake gave four different results. C has a name for this. Going out of bounds is **undefined behavior**: the rules of C do not say what must happen, so anything may happen. It may look fine. It may give a wrong answer. It may crash now, or later, or only on someone else's computer.

> **Look deeper:** writing past the end of an array is called a **buffer overflow** (a *buffer* is another word for an array used to hold data). It is one of the oldest and most serious kinds of security bug. If an attacker can choose the numbers that are written past the end, they may be able to change how the program behaves. The guard value that stopped Experiment 4 exists to make that harder. It is one reason the people who write systems software care so much about every index.

### How to stay in bounds

| Rule | Why it works |
| ---- | ------------ |
| Start the loop at `0` and test with `<`, never `<=` | The last pass uses index `count - 1` |
| Get the count from `sizeof`, in the function where the array is made | The count can never disagree with the array |
| Pass the array and its count together | The function always knows where to stop |
| Never type an index bigger than `count - 1` | There is nothing there |
| Build with `-Wall -Wextra` and fix every warning | The compiler catches the cases it can see |

---

## Part 8: A First Look at a Grid

### What is a 2D array?

Some things are not a row. They are a grid: a chessboard, the seats in a cinema, a map made of tiles. For those, C lets an array have two sizes. An array with rows **and** columns is called a **two-dimensional array**, or **2D array** for short.

Suppose three players each play four rounds, and you want every score:

```c
const int rounds[3][4] = {
    { 10, 20, 30, 40 },
    { 5, 5, 5, 5 },
    { 0, 50, 0, 50 },
};
```

Read `[3][4]` as "3 rows, each with 4 columns". The first size is always the rows. The initializer list has one inner list for each row.

```
                    round 0   round 1   round 2   round 3
                   +---------+---------+---------+---------+
   player 0  [0]   |   10    |   20    |   30    |   40    |
                   +---------+---------+---------+---------+
   player 1  [1]   |    5    |    5    |    5    |    5    |
                   +---------+---------+---------+---------+
   player 2  [2]   |    0    |   50    |    0    |   50    |
                   +---------+---------+---------+---------+
                       [0]       [1]       [2]       [3]
```

(The word `const` in front means the table is never changed after it is made.)

### Two indexes

To reach one element of a grid you give two indexes: the row first, then the column.

| You write | It means | Value |
| --------- | -------- | ----- |
| `rounds[0][0]` | Player 0, round 0 | 10 |
| `rounds[0][3]` | Player 0, round 3 | 40 |
| `rounds[2][1]` | Player 2, round 1 | 50 |
| `rounds[1][2]` | Player 1, round 2 | 5 |

Both indexes start at 0. The last element of this grid is `rounds[2][3]`.

### Walking a grid: a loop inside a loop

One loop walks a row. To walk a grid, you put one loop inside another. A loop inside a loop is called a **nested loop**. The outer loop picks a row. For each row, the inner loop walks along its columns.

```c
for (int p = 0; p < 3; p++) {
    for (int r = 0; r < 4; r++) {
        printf("%4d", rounds[p][r]);
    }
    printf("\n");
}
```

| `p` | `r` goes | Elements visited |
| --- | -------- | ---------------- |
| 0 | 0, 1, 2, 3 | `rounds[0][0]`, `rounds[0][1]`, `rounds[0][2]`, `rounds[0][3]` |
| 1 | 0, 1, 2, 3 | `rounds[1][0]`, `rounds[1][1]`, `rounds[1][2]`, `rounds[1][3]` |
| 2 | 0, 1, 2, 3 | `rounds[2][0]`, `rounds[2][1]`, `rounds[2][2]`, `rounds[2][3]` |

The inner loop runs all the way through for **each** pass of the outer loop. Three rows times four columns is twelve visits.

(`%4d` is `%d` with a width: print the number in a space at least 4 characters wide, pushed to the right. It makes the columns line up.)

### A grid in memory is one long row

Memory has no rows and columns. It is one long line of bytes. So how does a grid fit? Row after row, end to end:

```
   |<----- row 0 ----->|<----- row 1 ----->|<----- row 2 ----->|
   +----+----+----+----+----+----+----+----+----+----+----+----+
   | 10 | 20 | 30 | 40 |  5 |  5 |  5 |  5 |  0 | 50 |  0 | 50 |
   +----+----+----+----+----+----+----+----+----+----+----+----+
```

Twelve `int`s, side by side: 12 × 4 = 48 bytes. In Week 6a you will read these twelve numbers straight out of memory with LLDB and see them in exactly this order.

### A row of a grid is an array

Here is a neat fact. A 2D array is really **an array of arrays**. `rounds` is an array of 3 rows, and each row is an array of 4 `int`s. So if you give only **one** index, you get a whole row:

| You write | You get |
| --------- | ------- |
| `rounds` | The whole grid: 3 rows |
| `rounds[1]` | Row 1: an array of 4 `int`s |
| `rounds[1][2]` | One `int` |

That means a row can be passed to any function that takes an array of `int`. This week's program uses that to total each player's row with the same `scores_total` that totals the list of five:

```c
scores_total(grid[p], SCORES_ROUNDS)
```

One function, written once, now adds up a row of a grid too. That is Week 3's idea paying off again.

### Passing a grid to a function

When a grid is a parameter, the function must be told the number of columns, so that it knows where each row ends:

```c
void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS]);
```

This week's program writes both sizes, using two constants from the header, so that the declaration reads clearly: a grid of `SCORES_PLAYERS` rows by `SCORES_ROUNDS` columns.

> **Look deeper:** this is only a first look. The finished game does not use a 2D array for its level. It uses a plain array of boxes, which you will read next. But grids are everywhere in games: tile maps, chessboards, and the pixels of every picture on your screen.

---

## Part 9: Arrays in the Finished Game

Everything in this week is used by the finished game in the `engine/` folder. The game is built from **tables**: arrays that are filled in once, at the top of a file, and then walked by loops. Open the files and read along. You already know enough to follow the shape of all of them.

Two things in these tables are new, and both are small:

| You will see | What it is |
| ------------ | ---------- |
| `{ -3.0f, DRONE_FLY_Y, -5.0f }` as **one** element | A **struct**: a few values grouped into one. Week 7 teaches structs. For today, read each `{ ... }` as "one thing". |
| `static const` in front of the array | `const` means the table never changes. **`static`** in front of something at the top of a file means "only this file may use it". |

### Table 1: where the drones start

From `engine/drone.c`:

```c
/** Where the drones start, two in each of the four rooms. */
static const Vector3 DRONE_START[] = {
    { -3.0f, DRONE_FLY_Y, -5.0f },   // room A, mirrored about its center line
    { 3.0f, DRONE_FLY_Y, -5.0f },    // room A
    { -3.0f, DRONE_FLY_Y, -12.5f },  // room B
    { 3.0f, DRONE_FLY_Y, -12.5f },   // room B
    { 9.5f, DRONE_FLY_Y, -12.5f },   // room C
    { 15.5f, DRONE_FLY_Y, -12.5f },  // room C
    { 12.5f, DRONE_FLY_Y, -3.0f },   // room D
    { 12.5f, DRONE_FLY_Y, 3.0f },    // room D
};
```

Read it the way you read `int scores[] = { 90, 72, 85, 60, 100 };`:

| Piece | In `scores` | In `DRONE_START` |
| ----- | ----------- | ---------------- |
| The type of every element | `int` | `Vector3`: a struct holding three `float`s, a place in 3D space |
| The name | `scores` | `DRONE_START` (in capitals, because it never changes) |
| The brackets | `[]`, so the compiler counts | `[]`, so the compiler counts |
| The elements | Five numbers | Eight places, one on each line |

So `DRONE_START[0]` is where the first drone begins, and `DRONE_START[7]` is where the last one does. Each element is three numbers: how far across the level, how high, and how far along. The game has eight drones because this list has eight lines. To add a ninth drone, you would add a ninth line.

Now the loop that walks it, from the same file:

```c
void drones_init(Drone drones[], int *count)
{
    *count = (int)(sizeof(DRONE_START) / sizeof(DRONE_START[0]));
    for (int i = 0; i < *count; i++) {
        drones[i].pos = DRONE_START[i];
        drones[i].spin = 0.0f;
        drones[i].alive = 1;
    }
}
```

There are two marks here that you have not learned: the `*` in front of `count` (Week 8) and the `.` in `drones[i].pos` (Week 7). Read past them, and look at what you **do** know:

| Line | What you can already read |
| ---- | ------------------------- |
| `Drone drones[]` | The function is handed an array. It has no `const`, so it is going to change the caller's array. |
| `sizeof(DRONE_START) / sizeof(DRONE_START[0])` | The count formula from Part 5, with the `(int)` cast. The answer is 8. |
| `for (int i = 0; i < *count; i++)` | The walk: start at 0, stop before the count |
| `drones[i].pos = DRONE_START[i];` | Copy element `i` of the table into element `i` of the game's own array |

It is the "copy one element at a time" loop from Part 6. The table of starting places is `const` and never changes. The game copies it into a second array that **does** change, as the drones fly about.

### Table 2: every solid thing in the level

From `engine/world.c`. This is the longest table in the game, so here are its first lines and its last:

```c
/** The solid walls, crates and plinths, as printed by build_level.py. */
static const Box WORLD_BOXES[] = {
    { -6.5f, 6.0f, 19.0f, 6.5f },       // outer wall, near side
    { -6.5f, -19.0f, 19.0f, -18.5f },   // outer wall, far side
    { -6.5f, -18.5f, -6.0f, 6.0f },     // outer wall, left side
    { 18.5f, -18.5f, 19.0f, 6.0f },     // outer wall, right side
```

```c
    { -0.5f, -3.5f, 0.5f, -2.5f },             // pedestal, room A
    { -0.5f, -13.0f, 0.5f, -12.0f },           // pedestal, room B
    { 12.0f, -0.5f, 13.0f, 0.5f },             // pedestal, room D
    { 11.875f, -13.125f, 13.125f, -11.875f },  // exit pillar, room C
};

/** How many solid boxes the level holds. */
static const int WORLD_BOX_COUNT = sizeof(WORLD_BOXES) / sizeof(WORLD_BOXES[0]);
```

Each element is a `Box`: four `float`s that give the edges of a rectangle on the floor. There are 31 of them: the walls, the crates, the pedestals and the exit pillar. Every solid thing you can bump into in the game is one line of this table.

And here is the loop that walks it:

```c
void world_collide(Vector3 *pos, float radius)
{
    for (int i = 0; i < WORLD_BOX_COUNT; i++) {
        box_push(WORLD_BOXES[i], pos, radius);
    }
}
```

You can read every part of that loop. It starts at 0. It stops before `WORLD_BOX_COUNT`. On each pass it hands one box, `WORLD_BOXES[i]`, to a function called `box_push`, which pushes the player out of that box if they are inside it.

This three-line loop is the reason you cannot walk through walls. It runs many times a second, and each time it checks the player against all 31 boxes. It is `scores_print` with a different line in the middle.

### Table 3: the pieces to collect

From `engine/item.c`:

```c
static const Item ITEM_START[] = {
    { { 0.0f, 1.25f, -3.0f }, 0 },   // over the plinth in room A
    { { 0.0f, 1.25f, -12.5f }, 0 },  // over the plinth in room B
    { { 12.5f, 1.25f, 0.0f }, 0 },   // over the plinth in room D
};
```

Three elements, so three pieces to collect. Each element here has braces **inside** braces: a place (three numbers), and then a `0` that means "not taken yet". Next week you will see exactly how that grouping works.

The loop that copies the table into the game's own array is the one you just read for the drones:

```c
void items_init(Item items[], int *count)
{
    *count = (int)(sizeof(ITEM_START) / sizeof(ITEM_START[0]));
    for (int i = 0; i < *count; i++) {
        items[i] = ITEM_START[i];
    }
}
```

And this function, from the same file, counts how many pieces the player has picked up:

```c
int items_taken(Item items[], int count)
{
    int taken = 0;
    for (int i = 0; i < count; i++) {
        taken += items[i].taken;
    }
    return taken;
}
```

Put it next to this week's `scores_total`:

| `scores_total` (this week) | `items_taken` (the game) |
| -------------------------- | ------------------------ |
| `int total = 0;` | `int taken = 0;` |
| `for (int i = 0; i < count; i++) {` | `for (int i = 0; i < count; i++) {` |
| `total += scores[i];` | `taken += items[i].taken;` |
| `return total;` | `return taken;` |

It is the **total** pattern from Part 4, line for line. Each piece has a `taken` value that is 0 or 1, so adding them all up counts the pieces that are taken. The game calls this function to decide whether the exit should open. The function `drones_alive` in `engine/drone.c` counts the living drones in the very same way.

### Room for eight, using some

One more thing to look at, in `engine/game.h`:

```c
    Item items[ITEM_MAX];     // The inventory pieces to gather.
    int item_count;           // How many pieces are in use.
    Drone drones[DRONE_MAX];  // The hunter drones chasing the player.
    int drone_count;          // How many drones are in use.
```

`ITEM_MAX` and `DRONE_MAX` are both `#define`d as 8. Here the size in the square brackets is a named constant, and each array has an `int` right under it that holds its count. This is the rule from Part 6 once more: **an array and its count travel together.**

It also shows the rule from Part 2 at work. An array cannot grow, so the game makes room for the most it could ever need (8 pieces) and then keeps count of how many are really in use (3).

```
   items:   +------+------+------+------+------+------+------+------+
            | used | used | used |      |      |      |      |      |
            +------+------+------+------+------+------+------+------+
              [0]    [1]    [2]    [3]    [4]    [5]    [6]    [7]

            item_count = 3           ITEM_MAX = 8
```

Every loop over `items` stops at `item_count`, not at `ITEM_MAX`, so the five unused boxes are never read.

### What you can now read

| In the game | What it is | This week's part |
| ----------- | ---------- | ---------------- |
| `DRONE_START[]`, `WORLD_BOXES[]`, `ITEM_START[]` | Arrays with initializer lists, counted by the compiler | Part 2 |
| `WORLD_BOXES[i]`, `drones[i]` | An element reached by its index | Part 3 |
| `for (int i = 0; i < count; i++)` | The walk | Part 4 |
| `items_taken`, `drones_alive` | The total pattern | Part 4 |
| `sizeof(X) / sizeof(X[0])` | The count formula | Part 5 |
| `Drone drones[], int count` | An array and its count, passed together | Part 6 |
| `const Drone drones[]` | A promise not to change the array | Part 6 |

A week ago these files were a wall of signs. Now you can say what the tables hold and what the loops do with them.

---

## Part 10: The Code of This Week

This week's program is called `scores`. It keeps five scores in an array, reports on them, adds a bonus to every one, reports again, and then prints a small grid. It is made of three C files and two build files.

| File | What is in it |
| ---- | ------------- |
| `scores.h` | The declarations: the list of what the `scores` module can do |
| `scores.c` | The definitions: the bodies of those functions |
| `main.c` | The start of the program, which makes the arrays and calls the `scores` functions |
| `Makefile` | The recipe that `make` follows to build the program |
| `build.sh` | A script that builds the same program without `make` |

Type each file into the `WEEK006` folder. Typing it yourself, instead of copying it, is how it sticks.

### `scores.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: scores.h
 * Desc: The list of array functions that total, search and print scores.
 * Created: 2026-12-30
 */

#ifndef SCORES_H
#define SCORES_H

/** A score must be higher than this to count as a pass. */
#define SCORES_PASS 80
/** How many points the bonus adds to every score. */
#define SCORES_BONUS 5
/** How many players the grid of rounds holds: its rows. */
#define SCORES_PLAYERS 3
/** How many rounds each player played: the grid's columns. */
#define SCORES_ROUNDS 4

/**
 * @brief Print a line of dashes to split the output into parts.
 * @return Nothing.
 */
void scores_line(void);

/**
 * @brief Print every score in an array, one on each line, with its index.
 * @param scores The array of scores to print.
 * @param count How many scores the array holds.
 * @return Nothing.
 */
void scores_print(const int scores[], int count);

/**
 * @brief Add up every score in an array.
 * @param scores The array of scores to add up.
 * @param count How many scores the array holds.
 * @return The sum of all the scores.
 */
int scores_total(const int scores[], int count);

/**
 * @brief Find the highest score in an array.
 * @param scores The array of scores to search; it must hold at least one.
 * @param count How many scores the array holds.
 * @return The highest score found.
 */
int scores_highest(const int scores[], int count);

/**
 * @brief Count the scores in an array that are higher than a limit.
 * @param scores The array of scores to search.
 * @param count How many scores the array holds.
 * @param limit The number a score must be higher than to be counted.
 * @return How many scores are higher than the limit.
 */
int scores_above(const int scores[], int count, int limit);

/**
 * @brief Add a bonus to every score in the caller's own array.
 * @param scores The array of scores to change.
 * @param count How many scores the array holds.
 * @param bonus The points to add to each score.
 * @return Nothing.
 */
void scores_add(int scores[], int count, int bonus);

/**
 * @brief Print an array of scores, then its total, highest and pass count.
 * @param scores The array of scores to report on.
 * @param count How many scores the array holds.
 * @return Nothing.
 */
void scores_report(const int scores[], int count);

/**
 * @brief Print a grid of scores, one player on each line, with a total.
 * @param grid The grid: one row for each player, one column for each round.
 * @return Nothing.
 */
void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS]);

#endif /* SCORES_H */
```

### Breaking Down the Code: `scores.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: scores.h
 * Desc: The list of array functions that total, search and print scores.
 * Created: 2026-12-30
 */

```

The file header. It is a comment, so the compiler skips it. It says who wrote the file, what the file is called, and what it is for. Every `.c` and `.h` file in this book starts with this block.

```c
#ifndef SCORES_H
#define SCORES_H
```

The top two lines of the include guard from Week 3. The first time this header is pasted into a file, `SCORES_H` is not defined, so the preprocessor keeps going and the second line defines it. A second paste into the same file is skipped. The guard's name is the file name in capitals with `_H` on the end.

```c
/** A score must be higher than this to count as a pass. */
#define SCORES_PASS 80
```

A constant: the pass mark. The preprocessor swaps every `SCORES_PASS` for `80`. Without a name, the `80` in `scores.c` would be a bare number that tells a reader nothing. With one, you can change the pass mark for the whole program on this one line.

```c
/** How many points the bonus adds to every score. */
#define SCORES_BONUS 5
```

A second constant: how many points `main` adds to every score. It lives in the header so that `main.c`, which includes this header, can use it.

```c
/** How many players the grid of rounds holds: its rows. */
#define SCORES_PLAYERS 3
/** How many rounds each player played: the grid's columns. */
#define SCORES_ROUNDS 4
```

The two sizes of the grid: 3 rows and 4 columns. They are used in three places: the declaration of `scores_grid` at the bottom of this file, the loops in `scores.c`, and the array itself in `main.c`. Because all three use the same two names, they can never disagree. If they were typed as plain `3`s and `4`s, changing one and missing another would send a loop out of bounds.

```c
/**
 * @brief Print a line of dashes to split the output into parts.
 * @return Nothing.
 */
void scores_line(void);
```

The Doxygen comment and the declaration of `scores_line`. It takes nothing and hands nothing back. It is the same job `greet_line` did in Week 3, in this week's module.

```c
/**
 * @brief Print every score in an array, one on each line, with its index.
 * @param scores The array of scores to print.
 * @param count How many scores the array holds.
 * @return Nothing.
 */
void scores_print(const int scores[], int count);
```

The first declaration with an array parameter. `const int scores[]` reads "an array of `int`, which I will only read". The brackets are empty because the function accepts an array of any length. `int count` is that length. Without `count`, the function would have no way to know where the array ends. Note the two `@param` lines: one for the array, one for its count.

```c
/**
 * @brief Add up every score in an array.
 * @param scores The array of scores to add up.
 * @param count How many scores the array holds.
 * @return The sum of all the scores.
 */
int scores_total(const int scores[], int count);
```

The declaration of `scores_total`. It has the same two parameters as `scores_print`, but it starts with `int`: it hands the sum back and prints nothing. It only answers.

```c
/**
 * @brief Find the highest score in an array.
 * @param scores The array of scores to search; it must hold at least one.
 * @param count How many scores the array holds.
 * @return The highest score found.
 */
int scores_highest(const int scores[], int count);
```

The declaration of `scores_highest`. Read its first `@param` line closely: "it must hold at least one". The function begins by reading `scores[0]`, so an array with no elements would send it out of bounds on its very first line. The comment is where a function states what it needs from its caller.

```c
/**
 * @brief Count the scores in an array that are higher than a limit.
 * @param scores The array of scores to search.
 * @param count How many scores the array holds.
 * @param limit The number a score must be higher than to be counted.
 * @return How many scores are higher than the limit.
 */
int scores_above(const int scores[], int count, int limit);
```

The declaration of `scores_above`. It has a third parameter, `limit`. The pass mark is not built into the function. The caller passes it in, so the same function can count the scores above 80, or above 50, or above any number.

```c
/**
 * @brief Add a bonus to every score in the caller's own array.
 * @param scores The array of scores to change.
 * @param count How many scores the array holds.
 * @param bonus The points to add to each score.
 * @return Nothing.
 */
void scores_add(int scores[], int count, int bonus);
```

The declaration of `scores_add`. Look at what is **missing**: the word `const`. This is the one function in the module that changes the array it is handed. Its `@brief` says so in plain words ("the caller's own array"), and its `@param` says "to change" where the others say "to print" or "to search". It returns `void`, because its result is left in the caller's array.

```c
/**
 * @brief Print an array of scores, then its total, highest and pass count.
 * @param scores The array of scores to report on.
 * @param count How many scores the array holds.
 * @return Nothing.
 */
void scores_report(const int scores[], int count);
```

The declaration of `scores_report`, the function that ties the others together. It is `const` again: a report only reads.

```c
/**
 * @brief Print a grid of scores, one player on each line, with a total.
 * @param grid The grid: one row for each player, one column for each round.
 * @return Nothing.
 */
void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS]);
```

The declaration of `scores_grid`. Its parameter is a 2D array of `SCORES_PLAYERS` rows by `SCORES_ROUNDS` columns. It needs no `count` parameters, because both sizes are constants that every file can see. It is `const`, so it promises only to read the grid.

```c
#endif /* SCORES_H */
```

The last line of the include guard. It closes the `#ifndef` at the top. Without it, the build stops with an error about an `#ifndef` that was never ended.

### `scores.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: scores.c
 * Desc: The bodies of the array functions listed in scores.h.
 * Created: 2026-12-30
 */

#include "scores.h"

#include <stdio.h>

void scores_line(void)
{
    printf("------------------------------\n");
}

void scores_print(const int scores[], int count)
{
    for (int i = 0; i < count; i++) {
        printf("scores[%d] = %d\n", i, scores[i]);
    }
}

int scores_total(const int scores[], int count)
{
    int total = 0;
    for (int i = 0; i < count; i++) {
        total += scores[i];
    }
    return total;
}

int scores_highest(const int scores[], int count)
{
    int best = scores[0];
    for (int i = 1; i < count; i++) {
        if (scores[i] > best) {
            best = scores[i];
        }
    }
    return best;
}

int scores_above(const int scores[], int count, int limit)
{
    int found = 0;
    for (int i = 0; i < count; i++) {
        if (scores[i] > limit) {
            found++;
        }
    }
    return found;
}

void scores_add(int scores[], int count, int bonus)
{
    for (int i = 0; i < count; i++) {
        scores[i] += bonus;
    }
}

void scores_report(const int scores[], int count)
{
    scores_line();
    scores_print(scores, count);
    printf("Total:    %d\n", scores_total(scores, count));
    printf("Highest:  %d\n", scores_highest(scores, count));
    printf("Above %d: %d\n", SCORES_PASS, scores_above(scores, count, SCORES_PASS));
}

void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS])
{
    scores_line();
    for (int p = 0; p < SCORES_PLAYERS; p++) {
        printf("Player %d:", p);
        for (int r = 0; r < SCORES_ROUNDS; r++) {
            printf("%4d", grid[p][r]);
        }
        printf("  = %d\n", scores_total(grid[p], SCORES_ROUNDS));
    }
}
```

### Breaking Down the Code: `scores.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: scores.c
 * Desc: The bodies of the array functions listed in scores.h.
 * Created: 2026-12-30
 */

```

The file header, with this file's own name and purpose.

```c
#include "scores.h"

#include <stdio.h>
```

The module's own header first, then a blank line, then the system header. The first line brings in the four constants and lets the compiler check each body below against its declaration. The second brings in the declaration of `printf`. Without the first, `SCORES_PASS` would be an unknown name. Without the second, every `printf` would be a "call to undeclared function".

```c
void scores_line(void)
{
    printf("------------------------------\n");
}
```

The definition of `scores_line`: print thirty dashes and move to a new line.

```c
void scores_print(const int scores[], int count)
{
```

The definition of `scores_print` begins. The signature matches the declaration in the header exactly, with no semicolon, because a body follows.

```c
    for (int i = 0; i < count; i++) {
        printf("scores[%d] = %d\n", i, scores[i]);
    }
}
```

The walk. `i` starts at 0, the first index. The test `i < count` stops the loop before the index that is not there. `i++` moves on one element. In the `printf`, the first `%d` gets `i`, the index, and the second gets `scores[i]`, the element at that index. So each line of output shows an element the way you would write it in C: `scores[0] = 90`. Without `count`, this loop would not know when to stop.

```c
int scores_total(const int scores[], int count)
{
    int total = 0;
```

`scores_total` begins by making the accumulator and setting it to 0. Leave out `= 0` and `total` starts as junk, so the answer is junk.

```c
    for (int i = 0; i < count; i++) {
        total += scores[i];
    }
    return total;
}
```

The same walk, with a different line in the middle. On each pass, the element at index `i` is added to `total`. When the loop ends, `return` hands the sum back to the caller. This function prints nothing, which is why it can be used in two places: to total the list of five, and to total a row of the grid.

```c
int scores_highest(const int scores[], int count)
{
    int best = scores[0];
```

`scores_highest` begins by taking the first element as the best so far. This is the line that needs the array to hold at least one element.

```c
    for (int i = 1; i < count; i++) {
        if (scores[i] > best) {
            best = scores[i];
        }
    }
    return best;
}
```

The walk starts at `i = 1`, because element 0 is already in `best`. On each pass, the `if` asks whether this element is bigger than the best so far. If it is, it becomes the new best. If it is not, nothing happens and the loop moves on. After the last pass, `best` holds the highest value in the array, and `return` hands it back. This is a loop with an `if` inside it: Week 5 and Week 4 working together.

```c
int scores_above(const int scores[], int count, int limit)
{
    int found = 0;
```

`scores_above` begins with a counter set to 0.

```c
    for (int i = 0; i < count; i++) {
        if (scores[i] > limit) {
            found++;
        }
    }
    return found;
}
```

The walk again. On each pass, the `if` asks whether this element is higher than `limit`. If so, `found++` adds one to the counter. The test is `>`, not `>=`, so a score of exactly 80 does **not** count as above 80. After the loop, the counter is handed back.

```c
void scores_add(int scores[], int count, int bonus)
{
    for (int i = 0; i < count; i++) {
        scores[i] += bonus;
    }
}
```

The definition of `scores_add`. There is no `const` on `scores`, so the element may be written to. `scores[i] += bonus;` is short for `scores[i] = scores[i] + bonus;`: read the element, add the bonus, and store the answer back in the same box. That box belongs to the caller. There is no `return` line, because the function is `void`. When it ends, the caller's array has already been changed.

```c
void scores_report(const int scores[], int count)
{
    scores_line();
    scores_print(scores, count);
```

`scores_report` begins by printing the dashes and then every score. It passes its own `scores` and `count` straight on to `scores_print`. Passing an array on to another function works just like passing it the first time: by its name alone.

```c
    printf("Total:    %d\n", scores_total(scores, count));
    printf("Highest:  %d\n", scores_highest(scores, count));
```

Two lines that each call a function and print what it returns. `scores_total(scores, count)` runs first and hands back a number, and that number fills the `%d`. The spaces after the colons are only there to make the numbers line up.

```c
    printf("Above %d: %d\n", SCORES_PASS, scores_above(scores, count, SCORES_PASS));
}
```

The last line of the report. It has two placeholders. The first `%d` gets `SCORES_PASS`, so the label reads `Above 80:`. The second gets the count that `scores_above` hands back. `SCORES_PASS` is used twice, once in the label and once as the limit, so the label can never say one number while the function uses another.

```c
void scores_grid(const int grid[SCORES_PLAYERS][SCORES_ROUNDS])
{
    scores_line();
```

`scores_grid` begins by printing a line of dashes.

```c
    for (int p = 0; p < SCORES_PLAYERS; p++) {
        printf("Player %d:", p);
```

The outer loop. `p` is the row: 0, 1, then 2. For each row it first prints a label. There is no `\n` at the end of that text, so the next thing printed stays on the same line.

```c
        for (int r = 0; r < SCORES_ROUNDS; r++) {
            printf("%4d", grid[p][r]);
        }
```

The inner loop. `r` is the column: 0, 1, 2, then 3. `grid[p][r]` is the element at row `p`, column `r`. `%4d` prints it in a space four characters wide, so the numbers form neat columns. Again there is no `\n`, so all four numbers of a row land on one line. This whole inner loop runs once for each value of `p`.

```c
        printf("  = %d\n", scores_total(grid[p], SCORES_ROUNDS));
    }
}
```

The end of each row. `grid[p]`, with only one index, is the whole of row `p`: an array of four `int`s. It is passed to `scores_total` with its length, `SCORES_ROUNDS`, and the sum that comes back is printed after an `=` sign. The `\n` ends the line at last. Then the closing brace of the outer loop sends control back up for the next player.

> **Look deeper:** count the lines in the body of `scores_grid`. There are eight, the most this book allows. If the grid needed one more step, the inner loop would move out into a small function of its own.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: report on a row of scores and a grid of rounds.
 * Created: 2026-12-30
 */

#include "scores.h"

/**
 * @brief Make the grid of rounds, three players by four rounds, and print it.
 * @return Nothing.
 */
static void main_rounds(void)
{
    const int rounds[SCORES_PLAYERS][SCORES_ROUNDS] = {
        { 10, 20, 30, 40 },
        { 5, 5, 5, 5 },
        { 0, 50, 0, 50 },
    };
    scores_grid(rounds);
}

/**
 * @brief Program entry point. Reports on five scores, adds a bonus, reports again.
 * @return Zero when the program ends well.
 */
int main(void)
{
    int scores[] = { 90, 72, 85, 60, 100 };
    int count = (int)(sizeof(scores) / sizeof(scores[0]));
    scores_report(scores, count);
    scores_add(scores, count, SCORES_BONUS);
    scores_report(scores, count);
    main_rounds();
    scores_line();
    return 0;
}
```

### Breaking Down the Code: `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: main.c
 * Desc: The program's start: report on a row of scores and a grid of rounds.
 * Created: 2026-12-30
 */

```

The file header for `main.c`.

```c
#include "scores.h"
```

Paste in the declarations of the `scores` functions and the four constants. `main.c` never calls `printf` itself, so it does not include `<stdio.h>`.

```c
/**
 * @brief Make the grid of rounds, three players by four rounds, and print it.
 * @return Nothing.
 */
static void main_rounds(void)
{
```

A helper function that belongs to `main.c` alone. The new word is **`static`**. In front of a function, `static` means "only this file may call this function". It is the opposite of putting a declaration in a header. A function that only one file needs is marked `static` and gets its Doxygen comment right above it, because it has no header to put the comment in. Its name starts with `main_`, after the file it lives in.

Why does this helper exist at all? Because of the eight-line rule. Making the grid takes five lines. If those lines were inside `main`, `main` would be far too long.

```c
    const int rounds[SCORES_PLAYERS][SCORES_ROUNDS] = {
        { 10, 20, 30, 40 },
        { 5, 5, 5, 5 },
        { 0, 50, 0, 50 },
    };
```

The grid. It is an array of `SCORES_PLAYERS` rows (3) by `SCORES_ROUNDS` columns (4). Each inner pair of braces is one row. `const` says the grid is never changed after it is made. The comma after the last row is allowed, and it makes adding another row a one-line change. The finished game's tables end the same way.

```c
    scores_grid(rounds);
}
```

Pass the grid to `scores_grid`, by its name alone. As with a row of scores, the function works on this very grid, not on a copy.

```c
/**
 * @brief Program entry point. Reports on five scores, adds a bonus, reports again.
 * @return Zero when the program ends well.
 */
int main(void)
{
```

The Doxygen comment for `main`, and the start of `main`.

```c
    int scores[] = { 90, 72, 85, 60, 100 };
```

The array of the week. The brackets are empty, so the compiler counts the five values and makes five `int` elements. There is no `const`, because `scores_add` is going to change them.

```c
    int count = (int)(sizeof(scores) / sizeof(scores[0]));
```

The count formula from Part 5. 20 bytes divided by 4 bytes is 5. The `(int)` cast turns the `size_t` answer into an `int`. This line is in `main` because `main` is where the array is made, and that is the only place the formula gives the true answer. From here on, `scores` and `count` are always passed together.

```c
    scores_report(scores, count);
```

The first report: the five scores as they were typed, then their total, their highest, and the number above 80.

```c
    scores_add(scores, count, SCORES_BONUS);
```

Add 5 to every score. This line prints nothing. Its only effect is on the array in `main`. This is the line that proves a function works on the real array.

```c
    scores_report(scores, count);
```

The same call as two lines up, character for character. It prints different numbers, because the array it is handed has been changed in between.

```c
    main_rounds();
    scores_line();
    return 0;
}
```

Call the helper that makes and prints the grid, print a closing line of dashes, and hand zero back to macOS to say the program ended well. `main` has eight lines, each one a whole job with a clear name.

### `Makefile`

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# make        builds the scores program with Clang.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := scores

# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra

# Every C file of the program, and the header they share
SOURCES := main.c scores.c
HEADERS := scores.h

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

This is the Makefile from Week 3 with the names changed. Here it is again, block by block.

```makefile
# =============================================================
# FILE: Makefile
# ...
# =============================================================
```

The banner. Every line that starts with `#` is a comment. It says what the file is and how to use it.

```makefile
# The program of this week
PROGRAM := scores
```

A Makefile variable that holds the name of the program to build. Later lines use it as `$(PROGRAM)`.

```makefile
# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra
```

`CC` is the compiler. `CFLAGS` holds its options: use the C17 rules, and turn on the warnings. `-Wall` matters more than ever this week. The `-Warray-bounds` warning in Part 7 and the two `sizeof` warnings in Part 6 are the compiler looking out for you.

```makefile
# Every C file of the program, and the header they share
SOURCES := main.c scores.c
HEADERS := scores.h
```

Every `.c` file of the program, and the header.

```makefile
# Build the program by default
all: $(PROGRAM)
```

The first rule, so it is the one that runs when you type `make`. It says: to make `all`, first make `scores`.

```makefile
# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@
```

The rule that does the work. Its first line says `scores` is built from `main.c`, `scores.c` and `scores.h`, so if any of the three is newer than the program, the command on the second line runs. `$@` stands for the target, `scores`. With the variables filled in, the command is `cc -std=c17 -Wall -Wextra main.c scores.c -o scores`. The command line must start with a real Tab.

```makefile
# Remove the program that was built
clean:
	rm -f $(PROGRAM)
```

The rule for `make clean`: delete the built program.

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
# Clang compiles main.c and scores.c and links them into one
# program called scores that you can run. This does the same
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
PROGRAM="scores"
SOURCES="main.c scores.c"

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

Three safety switches: stop if a command fails (`-e`), stop if a variable that was never set is used (`-u`), and count a chain of commands as failed if any part of it fails (`-o pipefail`). Without this line the script would print "Built" even after a compile error.

```bash
# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="scores"
SOURCES="main.c scores.c"
```

Three shell variables. `HERE` is worked out from `$0`, the path of the script, so it is always the folder the script lives in. `PROGRAM` and `SOURCES` mean the same as in the Makefile.

```bash
# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"
```

Move into the week's folder, then run the same compile-and-link command as the Makefile. `$SOURCES` has no quotes on purpose, so that the shell splits it into two file names.

```bash
# Say that the build worked
echo "Built: $PROGRAM"
```

Print one line to say it worked. Because of `set -e`, this line is reached only if the compile succeeded.

---

## Part 11: Build and Run It

### Step 1: Go to the folder

Open Terminal and move into the week's folder:

```
cd WEEK006
```

### Step 2: Build

```
make
```

`make` prints the command it runs:

```
cc -std=c17 -Wall -Wextra main.c scores.c -o scores
```

No warnings and no errors. If you see any, compare your files with the listings above, character by character. This week the most common slips are a `<=` where a `<` should be, and a missing `[]` in a parameter.

### Step 3: Predict, then run

> **Stop and predict:** the scores are 90, 72, 85, 60 and 100. Work out the total, the highest, and how many are above 80. Then add 5 to every score and work all three out again. Does the count above 80 change? Check each score before you answer.

```
./scores
```

```
------------------------------
scores[0] = 90
scores[1] = 72
scores[2] = 85
scores[3] = 60
scores[4] = 100
Total:    407
Highest:  100
Above 80: 3
------------------------------
scores[0] = 95
scores[1] = 77
scores[2] = 90
scores[3] = 65
scores[4] = 105
Total:    432
Highest:  105
Above 80: 3
------------------------------
Player 0:  10  20  30  40  = 100
Player 1:   5   5   5   5  = 20
Player 2:   0  50   0  50  = 100
------------------------------
```

### Step 4: Check the numbers by hand

The first report:

| Index | Score | Running total | Best so far | Above 80? |
| ----- | ----- | ------------- | ----------- | --------- |
| 0 | 90 | 90 | 90 | Yes |
| 1 | 72 | 162 | 90 | No |
| 2 | 85 | 247 | 90 | Yes |
| 3 | 60 | 307 | 90 | No |
| 4 | 100 | **407** | **100** | Yes: **3** in all |

The second report, after `scores_add` added 5 to each:

| Index | Score | Running total | Best so far | Above 80? |
| ----- | ----- | ------------- | ----------- | --------- |
| 0 | 95 | 95 | 95 | Yes |
| 1 | 77 | 172 | 95 | No |
| 2 | 90 | 262 | 95 | Yes |
| 3 | 65 | 327 | 95 | No |
| 4 | 105 | **432** | **105** | Yes: **3** in all |

The total went up by 25, which is 5 scores times 5 points. The highest went up by 5. The count above 80 stayed at 3: the 72 became 77 and the 60 became 65, and neither one got over the line.

The grid:

| Player | Rounds | Total |
| ------ | ------ | ----- |
| 0 | 10 + 20 + 30 + 40 | **100** |
| 1 | 5 + 5 + 5 + 5 | **20** |
| 2 | 0 + 50 + 0 + 50 | **100** |

Everything matches. The two reports came from the **same** call, `scores_report(scores, count);`, written twice. The numbers differ because the array itself was changed between the two calls.

### Step 5: The other way to build

The script does the same job:

```
./build.sh
```

```
Built: scores
```

### Step 6: Clean up

```
make clean
```

```
rm -f scores
```

---

## Part 12: Watch It Run: The Array in Memory

This week's program prints text, so there is no picture of the game to look at. Instead, look at the array itself, as it sits in memory, at three moments of the run.

### Moment 1: just after the array is made

```
   main
   +---------------------------------------------------+
   |                                                   |
   |  scores   +------+------+------+------+------+    |
   |           |  90  |  72  |  85  |  60  | 100  |    |
   |           +------+------+------+------+------+    |
   |             [0]    [1]    [2]    [3]    [4]       |
   |                                                   |
   |  count    +------+                                |
   |           |  5   |                                |
   |           +------+                                |
   +---------------------------------------------------+
```

Five `int`s side by side, and one more `int` that remembers how many there are.

### Moment 2: inside `scores_add`, after one pass of its loop

```
   main                                          scores_add
   +---------------------------------------+     +---------------------------+
   |  scores                               |     |  scores  "main's array    |
   |  +------+------+------+------+------+ |     |           starts there"   |
   |  |  95  |  72  |  85  |  60  | 100  | | <---+-------------+             |
   |  +------+------+------+------+------+ |     |  count   5                |
   |     ^                                 |     |  bonus   5                |
   |     changed by scores_add             |     |  i       0                |
   +---------------------------------------+     +---------------------------+
```

`scores_add` has its own `count`, `bonus` and `i`. Those are private copies, as in Week 3. But it has no array of its own. Its `scores` only says where `main`'s array is. So when it runs `scores[0] += 5`, the box that changes is in `main`. In Week 6a you will freeze the program at exactly this moment and see `[0] = 95` while the other four are still their old values.

### Moment 3: after `scores_add` returns

```
   main
   +---------------------------------------------------+
   |  scores   +------+------+------+------+------+    |
   |           |  95  |  77  |  90  |  65  | 105  |    |
   |           +------+------+------+------+------+    |
   |  count    5                                       |
   +---------------------------------------------------+
```

`scores_add` is gone, and so are its `count`, `bonus` and `i`. Its work stays behind, in `main`'s array.

### One change, and everything follows

Now see what the `sizeof` formula buys you. Open `main.c` and add a sixth score to the list. Change nothing else:

```c
    int scores[] = { 90, 72, 85, 60, 100, 88 };
```

> **Stop and predict:** how many lines of the program must change so that the sixth score is printed, totaled, searched and given its bonus?

Build and run:

```
make
./scores
```

```
------------------------------
scores[0] = 90
scores[1] = 72
scores[2] = 85
scores[3] = 60
scores[4] = 100
scores[5] = 88
Total:    495
Highest:  100
Above 80: 4
------------------------------
scores[0] = 95
scores[1] = 77
scores[2] = 90
scores[3] = 65
scores[4] = 105
scores[5] = 93
Total:    525
Highest:  105
Above 80: 4
```

The answer was: none. You added one number to one list. The compiler counted six values. `sizeof(scores)` became 24, so `count` became 6. Every function was handed the new count, and every loop made one more pass.

This time there really **is** a `scores[5]`, and it holds 88 because you put it there. Compare that with Experiment 2 in Part 7, where `scores[5]` was a stray 2 from memory the array did not own.

| | Lines you changed | Loops that changed by themselves |
| --- | --- | --- |
| A sixth score | 1 | 5 (print, total, highest, above, add) |

This is how the finished game is built. To put a new crate in the level, a line is added to `WORLD_BOXES`. The count follows, the loop in `world_collide` visits one more box, and the player can no longer walk through the new crate. Nobody edits the loop.

Take the `88` out again before you go on.

---

## Your Turn

Do these in order. Build with `make` after each one, and fix every warning before you move on.

1. **Easy.** Change the pass mark. In `scores.h`, change `SCORES_PASS` to `70`. Predict both `Above` lines before you run it. Which two parts of each line change? Put it back to `80` afterward.

2. **Easy.** Change one element. In `main.c`, replace the line `scores_add(scores, count, SCORES_BONUS);` with `scores[3] = 99;`. Predict the second report's total, highest and count before you run it. Put the line back afterward.

3. **Medium.** Write `int scores_lowest(const int scores[], int count)` that hands back the lowest score. Add its declaration with a Doxygen comment to `scores.h` and its definition to `scores.c`. Add a line to `scores_report` that prints `Lowest:   60`.

4. **Medium.** Write `float scores_average(const int scores[], int count)` that hands back the average as a `float`. Use `scores_total` to get the sum. An `int` divided by an `int` throws the fraction away, so cast the sum first: `(float)scores_total(scores, count) / count`. Print it with `%.1f` from a small `static` helper in `main.c` called `main_average`, and call that helper in place of the `scores_add` line and the second report. (`main.c` will need `#include <stdio.h>`.)

5. **Game.** The game keeps a 1 for each drone that is alive and a 0 for each one that is destroyed. In `main.c`, write a `static` helper called `main_drones` that makes `int alive[] = { 1, 1, 0, 1, 0, 1, 1, 1 };`. Which function that you **already have** tells you how many drones are alive? Print that number. Then write `void scores_fill(int scores[], int count, int value)` that sets every element to `value`, use it to bring every drone back to life, and print the number alive again.

6. **Hard.** Write a safe way to read an element: `int scores_get(const int scores[], int count, int index)`. If `index` is one of the array's real indexes, hand back that element. If it is out of bounds, hand back `-1` and do **not** touch the array. Test it with the indexes `2`, `5` and `-1`. (Use `||` from Week 4.)

7. **Hard.** Total the columns of the grid. Write `int scores_round(const int grid[SCORES_PLAYERS][SCORES_ROUNDS], int round)` that adds up one column: every player's score for that round. Then add a last line to the grid's output that shows the four column totals under their columns. `scores_grid` is already eight lines long, so the new line needs a function of its own.

---

## Review

1. What is an array? What must be true of the types of its elements?
2. For `int a[8];`, what is the first index and what is the last? Is there an `a[8]`?
3. Why does C count indexes from 0?
4. What does `int a[5] = { 7, 8 };` put in each of the five elements?
5. Write the `for` loop line that walks an array of `count` elements. Why is the test `<` and not `<=`?
6. What does `sizeof(a) / sizeof(a[0])` work out? In which function does it give the right answer, and in which does it give the wrong one?
7. When you pass an array to a function, does the function get a copy? What does that let the function do?
8. What does `const` mean in the parameter `const int scores[]`?
9. C does not check an index while the program runs. Name two different things that happened in Part 7 when the program went out of bounds.
10. In `const int rounds[3][4]`, how many elements are there in all, what is the last one called, and what is `rounds[1]`?

The answers are at the end of the book.

---

## Key Takeaways

1. An array is a row of elements of the same type, side by side in memory, under one name.
2. An initializer list fills an array. With empty brackets, the compiler counts the values for you.
3. An index picks one element. Indexes start at 0, so the last one is `count - 1`.
4. An index is how many steps from the start. The computer finds an element with one sum: start + index × size.
5. `for (int i = 0; i < count; i++)` walks an array from the first element to the last.
6. Total, highest and count are the same walk with a different line in the middle.
7. `sizeof(a) / sizeof(a[0])` gives the number of elements, but only in the function where the array is made.
8. A function is handed the real array, not a copy. So it can change the caller's elements, and it must be told the count.
9. `const` on an array parameter is a promise to read only, and the compiler enforces it.
10. C does not check indexes. Out of bounds is undefined behavior: it may look fine, give junk, or get the program killed.
11. A 2D array is an array of arrays. It takes two indexes, row then column, and it sits in memory row after row.
12. The finished game is built from arrays that are filled once and walked by loops.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Accumulator** | A variable that collects an answer bit by bit, such as a running total. |
| **Address** | The number of a place in memory. |
| **Array** | A row of values of the same type, side by side in memory, under one name. |
| **Buffer overflow** | Writing past the end of an array into memory that belongs to something else. |
| **Byte** | The smallest numbered unit of memory. An `int` on a Mac is 4 bytes. |
| **Cast** | A type in round brackets in front of a value, such as `(int)`, that turns the value into that type. |
| **`const`** | A promise not to change a value. On an array parameter, a promise to only read the array. |
| **Element** | One of the values in an array. |
| **Hexadecimal** | A way of writing numbers with the digits 0 to 9 and a to f. Addresses are shown this way. |
| **Index** | The number of an element in an array. The first index is 0. |
| **Initialize** | To give a variable or an array its first value. |
| **Initializer list** | The values in braces, split by commas, that fill an array when it is made. |
| **Nested loop** | A loop inside another loop. |
| **Off-by-one error** | A loop or index that is one step too far or one step too short. |
| **Out of bounds** | Using an index that is not one of the array's real indexes. |
| **Pointer** | A value that says where something is in memory. Taught in Week 8. |
| **`size_t`** | The whole-number type that `sizeof` answers with. Print it with `%zu`. |
| **`sizeof`** | The part of C that tells you how many bytes a thing takes up. |
| **`static`** | In front of a function or a table at the top of a file: only this file may use it. |
| **Struct** | A few values grouped into one. Taught in Week 7. |
| **Two-dimensional array (2D array)** | An array with rows and columns, reached with two indexes. |
| **Undefined behavior** | Something the rules of C do not define, so anything may happen. |
| **Walk** | To visit every element of an array in order, usually with a `for` loop. |

---

Next: [Week 6a — Every Line and Every Step in LLDB](WEEK006a.md).
