# Week 8: Reaching the Real Thing: Pointers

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

- Say what an **address** is, get one with `&`, and print it with `%p`
- Make a **pointer**, a variable that holds an address, and reach through it with `*`
- Explain why a function that gets a copy cannot change the caller's variable, and fix it with a pointer parameter
- Use the arrow `->` to reach a field of a struct through a pointer
- Mark a pointer parameter `const` to promise "I only look"
- Explain what really arrives when you pass an array to a function, and read `a[i]` as `*(a + i)`
- Say what `NULL` is, what happens when you reach through it, and how LLDB shows you where it happened
- Write a function that hands back two answers through **out parameters**

This week belongs to **Chapter 8: Pointers** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 7

Last week you made a **struct**: one type that groups several values under one name. Each value inside it is a **field**, and you reach a field with a dot.

```c
hero.health = hero.health - 25;
```

You also passed a struct to a function. And you saw something that may have bothered you: the function got a **copy**. Whatever it did to its copy, the struct back in the caller stayed the same.

| Week | What you learned about calls |
| ---- | ---------------------------- |
| 3 | Each argument is **copied** into its parameter |
| 6 | An array holds many values of one type in a row |
| 7 | A struct passed to a function is copied, field by field |

Week 7 ended with a promise: this week you learn how a function can change the **real** one. Here is a puzzle to carry with you as well. Hand an **array** to a function, and the function *can* change the caller's items. If every argument is copied, how is that possible? By the end of this week you will know. The answer to both is the same idea, and it is the most important idea in C: the **pointer**.

---

## Part 1: Every Variable Has an Address

### What is memory?

Your Mac's **memory** is a very long row of small boxes. Each box holds one small number and is called a **byte**. A program that is running keeps all of its variables in those boxes.

```
   memory: one long row of bytes

   +----+----+----+----+----+----+----+----+----+----+----+----+
   |    |    |    |    |    |    |    |    |    |    |    |    |  ...
   +----+----+----+----+----+----+----+----+----+----+----+----+
     ^    ^    ^    ^
     |    |    |    |
     each box is one byte, and each box has its own number
```

One byte is too small for most values, so a variable takes several boxes in a row. On your Mac:

| Type | How many bytes it takes |
| ---- | ----------------------- |
| `char` | 1 |
| `int` | 4 |
| `float` | 4 |

### What is an address?

Every byte in memory has a number that says where it is. That number is its **address**. Think of a long street. Every house has a house number. The number is not the house, and it is not the people inside. It only tells you **where** the house is.

| Street | Memory |
| ------ | ------ |
| A house | A variable |
| The people inside | The value the variable holds |
| The house number | The address of the variable |

The address of a variable is the address of its **first** byte. Here is an `int` called `health` that holds `50`. On one run on the author's Mac it sat here:

```
        address          what is there
                       +----------------+
   0x16fdfe5dc  -----> |       50       |   int health   (4 bytes)
                       +----------------+
```

The value is `50`. The address is `0x16fdfe5dc`. They are two different things, and this whole week is about keeping them apart.

### Why does the address look so strange?

Addresses are big numbers, so they are written in **hexadecimal**, or **hex** for short. Hex is a way of writing numbers with sixteen digits instead of ten: `0` to `9`, and then `a` to `f` for ten to fifteen. The `0x` at the front is a label that says "this number is in hex."

You do not have to do math in hex this week. You only have to do two things with an address: **compare** it with another one ("are these the same place?") and **notice** small steps ("this one is 4 further on").

| Hex | Means |
| --- | ----- |
| `0x8` | 8 |
| `0x9` | 9 |
| `0xa` | 10 |
| `0xc` | 12 |
| `0xf` | 15 |
| `0x10` | 16 |

### How do you get an address? The `&` sign

Put **`&`** in front of a variable's name to get its address. Read `&` as "the address of".

```c
int health = 50;

health      /* the value:    50          */
&health     /* the address:  0x16fdfe5dc */
```

`&` is called the **address-of operator**. It does not change `health`. It only answers the question "where do you live?"

### How do you print an address? `%p`

`printf` has a placeholder for addresses: **`%p`**. The `p` stands for pointer, a word you will meet in Part 2.

```c
printf("health holds %d\n", health);
printf("health lives at %p\n", (void *)&health);
```

This is the real output of those two lines, taken from this week's program:

```
health holds 50
health lives at 0x16ef5a8bc
```

The odd `(void *)` in front of `&health` is explained in Part 2. For now, read the whole thing as "the address of `health`, ready to print."

### Addresses are different on every run

Run the same program again and you get a different address. Here are the same lines from two more runs:

```
health lives at 0x16f04289c
```

```
health lives at 0x16b77e89c
```

macOS puts your program's variables in a slightly different place each time it starts. It does this on purpose, as a safety measure. So:

> **Watch out:** the addresses in this book will **never** match the ones on your screen. That is normal. Do not compare your addresses with the book's. Compare your addresses **with each other**: what matters is whether two of them are the same.

(LLDB turns this shuffling off for the programs it runs, so there the addresses stay the same from run to run. That is why the diagrams in this notebook can use one fixed set of addresses, the ones LLDB showed on the author's Mac.)

---

## Part 2: Pointers

### What is a pointer?

An address is a value, like `50` or `3.5`. And a value can be stored in a variable.

A **pointer** is a variable that holds an address. That is the whole definition. It is a box, like any other variable, but the number in the box is the house number of another box.

Think of a sticky note with a house number written on it. The note is not the house. But anyone who holds the note can walk to the house.

```c
int health = 50;
int *ptr = &health;
```

The second line makes a pointer called `ptr` and stores the address of `health` in it. Here is the memory after those two lines:

```
        address          what is there
                       +----------------+
   0x16fdfe5d0  -----> |  0x16fdfe5dc   |   int *ptr     (8 bytes)
                       +----------------+
                               |
                               |  "ptr points at health"
                               v
                       +----------------+
   0x16fdfe5dc  -----> |       50       |   int health   (4 bytes)
                       +----------------+
```

Look at it slowly. There are **two** boxes. `health` holds `50`. `ptr` holds `0x16fdfe5dc`, which is where `health` lives. We say that `ptr` **points at** `health`, and we draw that as an arrow.

### How to read `int *ptr`

The type of a pointer says what kind of thing it points at.

```
      int        *        ptr
       |         |         |
       v         v         v
   "an int"  "pointer to"  the name
```

Read it from right to left: "`ptr` is a pointer to an `int`."

| Declaration | Read it as |
| ----------- | ---------- |
| `int *ptr` | `ptr` is a pointer to an `int` |
| `float *speed` | `speed` is a pointer to a `float` |
| `Hero *hero` | `hero` is a pointer to a `Hero` |
| `const char *name` | `name` is a pointer to a `char` that will only be read |

That last row is the type you have used for text since Week 3. Now you know what its `*` means. Week 9 is all about it.

### Reaching through a pointer with `*`

A pointer would be useless if all you could do was look at the house number. To go to the house, put **`*`** in front of the pointer. This is called **dereferencing** the pointer. In plain words: follow the arrow.

```c
printf("%d\n", *ptr);   /* follow the arrow and read:  prints 50 */
*ptr = 75;              /* follow the arrow and write: health is now 75 */
```

`*ptr` means "the thing `ptr` points at". Because `ptr` points at `health`, `*ptr` **is** `health`. It is not a copy of `health`. It is another way of saying its name.

```
   BEFORE  *ptr = 75;                      AFTER  *ptr = 75;

   +--------------+                        +--------------+
   | 0x16fdfe5dc  |  ptr                   | 0x16fdfe5dc  |  ptr     (did not change)
   +--------------+                        +--------------+
          |                                       |
          v                                       v
   +--------------+                        +--------------+
   |      50      |  health                |      75      |  health  (changed!)
   +--------------+                        +--------------+
```

The line `*ptr = 75;` never mentions `health`. But `health` is what changed. The pointer itself still holds the same address.

### `&` and `*` are opposites

| You have | You write | You get |
| -------- | --------- | ------- |
| A variable, `health` | `&health` | Its address |
| An address, `ptr` | `*ptr` | The variable that lives there |

```
                    &health
        health  ---------------->  address of health
                <----------------
                     *ptr
```

`&` goes from a thing to where it is. `*` goes from where it is back to the thing.

### The three jobs of the `*` sign

This is the part that trips up almost everyone, so take it slowly. The `*` sign has three different jobs in C. Which job it does depends on where it stands.

| Where the `*` is | Example | Its job |
| ---------------- | ------- | ------- |
| Between two values | `coins * 10` | Multiply |
| In a declaration, after a type | `int *ptr` | "This variable is a pointer" |
| In front of a pointer, in the code | `*ptr = 75;` | Follow the arrow |

> **Watch out:** `int *ptr = &health;` and `*ptr = 75;` look alike, but they do different things. The first is a declaration: it **makes** the pointer and puts an **address** in it. The second is ordinary code: it **follows** the pointer and puts a **number** in the place it points at. In the first, the thing on the right is an address. In the second, it is an `int`.

### A pointer is a variable too

A pointer is a real box in memory. So it has a size, and it has an address of its own.

| Question | Answer on your Mac |
| -------- | ------------------ |
| How big is an `int`? | 4 bytes |
| How big is a pointer to an `int`? | 8 bytes |
| How big is a pointer to a `Hero`? | 8 bytes |
| How big is a pointer to anything? | 8 bytes |

Every pointer is the same size, because every address is the same size. A house number is the same length whether the house is a hut or a palace.

### What is `void *`, and what is that `(void *)` for?

**`void *`** is the type "a pointer to something, and I am not saying what." It is the plainest kind of pointer: just an address, with no type attached.

The `%p` placeholder is written to take a `void *`. Your `&health` is an `int *`. So before you hand it to `printf`, you convert it:

```c
printf("%p\n", (void *)&health);
```

A type in round brackets in front of a value means "treat this value as that type." It is called a **cast**. The address does not change. Only the label on it does.

### What does a pointer hold before you set it?

Junk. A local variable holds whatever was left in its box until you give it a value. For an `int`, junk is a harmless wrong number. For a pointer, junk is the house number of some **random** house. Following it reads or writes a place you never chose.

> **Watch out:** never use `*` on a pointer you have not set. Always give a pointer a real address at the moment you make it, as in `int *ptr = &health;`. In Week 8a you will see the junk that sits in `ptr` one line before it is set.

---

## Part 3: Why a Copy Cannot Change the Original

### The problem

This week's program has a hero with two fields:

```c
typedef struct Hero {
    int health;   // Health points, from zero to HEAL_MAX.
    int potions;  // Healing potions left in the bag.
} Hero;
```

The hero is hurt, with 40 health. We want a function that heals them by 25. Here is a first try, written the way every function has been written so far:

```c
void heal_copy(Hero hero, int points)
{
    hero.health = hero.health + points;
    printf("  inside heal_copy: %d health\n", hero.health);
}
```

And here is the caller:

```c
Hero hero = { 40, 2 };
heal_show(&hero);
heal_copy(hero, 25);
heal_show(&hero);
```

`heal_show` prints a hero. (Ignore its `&` for one more minute.)

> **Stop and predict:** the hero starts with 40 health. `heal_copy` adds 25. What do the three lines of output say?

This is the real output:

```
Hero: 40 health, 2 potions
  inside heal_copy: 65 health
Hero: 40 health, 2 potions
```

Inside the function the health was 65. Back in the caller it is still 40. The healing was lost.

### Why it failed

Remember the rule from Week 3: **at a call, each argument is copied into its parameter.** The parameter `hero` in `heal_copy` is a brand new box. The call fills it with a copy of the caller's hero. From then on, the two have nothing to do with each other.

```
   main_copy                                   heal_copy
   ---------                                   ---------

   +----------------------+                    +----------------------+
   | hero                 |                    | hero   (a COPY)      |
   |   health  = 40       |  ----- copy ---->  |   health  = 40       |
   |   potions = 2        |                    |   potions = 2        |
   +----------------------+                    +----------------------+
    lives at 0x16fdfe5d8                        lives at 0x16fdfe5a8


   after   hero.health = hero.health + points;

   +----------------------+                    +----------------------+
   | hero                 |                    | hero   (a COPY)      |
   |   health  = 40       |   (no change)      |   health  = 65       |
   |   potions = 2        |                    |   potions = 2        |
   +----------------------+                    +----------------------+
    lives at 0x16fdfe5d8                        lives at 0x16fdfe5a8
```

Two boxes, at two addresses. The function changed the one on the right. When the function ended, the box on the right was thrown away, and the 65 went with it.

It is like handing a friend a **photocopy** of your homework. They can write all over it. Your own sheet does not change.

> **Look deeper:** this is not a flaw. It is a safety rule. When you call a function with a plain value, you **know** it cannot mess up your variable. C makes you ask out loud when you want a function to change something of yours. The way you ask is `&`.

### The fix: pass the address

If the function cannot change your hero through a copy, give it something better than a copy. Give it the **address** of your hero. Then the function can follow the address to the real thing.

It is the difference between handing your friend a photocopy and telling them which desk your homework is on.

```c
void heal_real(Hero *hero, int points)
{
    hero->health = hero->health + points;
    heal_clamp(&hero->health);
}
```

Two things changed in the first line. The parameter is now `Hero *hero`: a **pointer** to a hero. And the body uses an arrow, `->`, which Part 4 explains. (The second line of the body keeps the health from going above 100. It is covered in Part 10.)

The call changes too:

```c
heal_real(&hero, 25);
heal_show(&hero);
```

The argument is `&hero`: not the hero, but the hero's address. The real output:

```
Hero: 65 health, 2 potions
```

It worked. The caller's own hero now has 65 health.

### Why it works

The rule did not change. The argument is **still copied** into the parameter. But this time the argument is an address, so what gets copied is an address. A copy of an address still leads to the same place.

```
   main_copy                                   heal_real
   ---------                                   ---------

   +----------------------+                    +----------------------+
   | hero                 |                    | hero  (a pointer)    |
   |   health  = 40       | <----------------- |   0x16fdfe5d8        |
   |   potions = 2        |    points at       |                      |
   +----------------------+                    +----------------------+
    lives at 0x16fdfe5d8


   after   hero->health = hero->health + points;

   +----------------------+                    +----------------------+
   | hero                 |                    | hero  (a pointer)    |
   |   health  = 65       | <----------------- |   0x16fdfe5d8        |
   |   potions = 2        |    points at       |                      |
   +----------------------+                    +----------------------+
    lives at 0x16fdfe5d8
```

There is only **one** hero now. The function has a note with the hero's house number on it. It follows the note and changes the real hero. When the function ends, the note is thrown away, but the change stays.

Copy your friend's sticky note as many times as you like. Every copy still leads to the same house.

| | `heal_copy(Hero hero, int points)` | `heal_real(Hero *hero, int points)` |
| --- | --- | --- |
| The parameter is | A whole hero | The address of a hero |
| The call is | `heal_copy(hero, 25);` | `heal_real(&hero, 25);` |
| What is copied | Every field: 8 bytes here | One address: 8 bytes, always |
| How many heroes exist | Two | One |
| Can it change the caller's hero? | No | Yes |

This way of passing a value has a name: the first is **pass by value**, the second is passing **by pointer**.

> **Look deeper:** look at the "what is copied" row. Our hero is tiny, so it makes no difference here. But the `Game` struct in the finished game holds every door, every drone, every model and every sound. Copying all of that on each call would be slow and wasteful. Passing its address copies 8 bytes, no matter how big the struct is. That is the second reason the game passes pointers everywhere.

### What if you forget the `&`?

The compiler stops you. Here is the real error when the call is written `heal_real(hero, 25);`:

```
main.c:42:15: error: passing 'Hero' (aka 'struct Hero') to parameter of incompatible type 'Hero *' (aka 'struct Hero *'); take the address with &
   42 |     heal_real(hero, 25);
      |               ^~~~
      |               &
./heal.h:54:22: note: passing argument to parameter 'hero' here
   54 | void heal_real(Hero *hero, int points);
      |                      ^
1 error generated.
```

Read it slowly. "Passing `Hero` to parameter of incompatible type `Hero *`": you gave a hero where an address of a hero was wanted. Then the compiler tells you the fix in plain words: "take the address with &". It even draws the `&` under the spot where it belongs.

A `Hero` and a `Hero *` are **different types**. A house is not a house number. The compiler keeps them apart for you.

---

## Part 4: Pointers to Structs and the Arrow

### The long way: `(*hero).health`

Inside `heal_real`, `hero` is a pointer. To get at the health you need two steps:

1. Follow the pointer to the struct: `*hero`
2. Pick the field with a dot: `.health`

Put together, that is:

```c
(*hero).health = (*hero).health + points;
```

The round brackets are needed. Without them, `*hero.health` would be read as `*(hero.health)`: "take the field `health` of `hero`, then follow it." But `hero` is a pointer, not a struct, so it has no fields, and the compiler stops with an error. The dot binds tighter than the star, so you have to force the star to go first.

### The short way: `hero->health`

Writing `(*hero).health` all day is slow and hard to read. So C has a shortcut for exactly this: the **arrow operator**, written `->` (a minus sign and a greater-than sign, with no space between them).

```c
hero->health = hero->health + points;
```

`hero->health` means **exactly** the same thing as `(*hero).health`. Not almost the same. The same. Read it as "follow `hero`, then take its `health`."

```
   hero->health
    |    |
    |    +--- 2. then pick the field called health
    |
    +-------- 1. follow the pointer to the struct
```

The arrow even looks like what it does.

### Dot or arrow?

One rule covers it. Look at what is on the **left**.

| What is on the left | Use | Example |
| ------------------- | --- | ------- |
| A struct | `.` | `hero.health` in `heal_copy`, where `hero` is a `Hero` |
| A pointer to a struct | `->` | `hero->health` in `heal_real`, where `hero` is a `Hero *` |

If you pick the wrong one, the compiler tells you, and often tells you which one you meant.

### The address of one field

A field is a variable too, so it has an address. You can take it:

```c
heal_clamp(&hero->health);
```

Read `&hero->health` from the inside out: follow `hero`, take the field `health`, then take **its** address. The result is an `int *`, a pointer to one `int` that happens to live inside a hero. `heal_clamp` gets that pointer and can change the health without knowing anything about heroes.

```
                               +----------------------+
   hero  (0x16fdfe5d8) ------> |   health  = 65       | <------ &hero->health  (0x16fdfe5d8)
                               |   potions = 2        | <------ &hero->potions (0x16fdfe5dc)
                               +----------------------+
```

The first field of a struct sits at the very start of the struct, so the address of the hero and the address of its `health` are the same number. The `potions` field comes 4 bytes later, because the `int` before it takes 4 bytes.

---

## Part 5: `const` Pointers: "I Only Look"

### The worry

A pointer gives a function the power to change your variable. Sometimes that is the point. But `heal_show` only prints a hero. If you hand it the address of your hero, how do you know it will not change anything?

You could pass a copy, as Week 7 did. That is safe, but it copies the whole struct each time. For a big struct that is a waste.

### The promise

C lets a function promise that it will only look. Put **`const`** in front of the type:

```c
void heal_show(const Hero *hero)
{
    printf("Hero: %d health, %d potions\n", hero->health, hero->potions);
}
```

Read `const Hero *hero` as "`hero` is a pointer to a `Hero` that I will not change." The function can read through the pointer as much as it likes. It cannot write through it.

| Parameter | The function gets | Can it change the caller's hero? | What is copied |
| --------- | ----------------- | -------------------------------- | -------------- |
| `Hero hero` | A copy | No | The whole struct |
| `Hero *hero` | The address | **Yes** | One address |
| `const Hero *hero` | The address | No, the compiler forbids it | One address |

The third row gets you the best of both: nothing big is copied, and nothing can be changed.

### The compiler keeps the promise

`const` is not a comment. The compiler checks it. Here is the real error when the line `hero->health = 0;` is added to `heal_show`:

```
heal.c:48:18: error: cannot assign to variable 'hero' with const-qualified type 'const Hero *' (aka 'const struct Hero *')
   48 |     hero->health = 0;
      |     ~~~~~~~~~~~~ ^
heal.c:46:28: note: variable 'hero' declared const here
   46 | void heal_show(const Hero *hero)
      |                ~~~~~~~~~~~~^~~~
1 error generated.
```

"Cannot assign" means "you may not store a value here." The program does not build, so the bug never runs.

### Reading a signature like a contract

From now on, one glance at a function's first line tells you what it may do to your data:

| Signature | What it tells you |
| --------- | ----------------- |
| `void heal_real(Hero *hero, int points)` | "I will change your hero." |
| `void heal_show(const Hero *hero)` | "I will only look at your hero." |
| `void heal_copy(Hero hero, int points)` | "I get my own copy. Yours is safe." |

The finished game follows this rule everywhere. Here is a function from `engine/drone.c` that tests whether a drone is in the shotgun's aim:

```c
static int drone_in_cone(const Drone *drone, Vector3 from, Vector3 aim)
```

You do not have to read its body to know one thing for certain: it does not move, hurt or change the drone. `const Drone *drone` says so, and the compiler makes it true.

> **Look deeper:** the rule of this book is simple. If a function only reads through a pointer, the pointer is `const`. If it has no `const`, the function changes what it points at.

---

## Part 6: Arrays and Pointers

### What arrives when you pass an array?

Now for the puzzle from the start of the week. Hand an array to a function, and the function can change the caller's items. That does not seem to fit the rule "every argument is copied". It does fit, once you know one fact.

**When you pass an array to a function, the array is not copied. What arrives is a pointer to its first item.**

```c
Hero squad[HEAL_SQUAD] = { { 40, 2 }, { 15, 0 }, { 90, 1 } };
heal_squad(squad, HEAL_SQUAD, 20);
```

In that call, the name `squad` turns into the address of `squad[0]`. That address is what gets copied into the parameter. So the function is holding a pointer into the caller's real array:

```
   main_squad                                            heal_squad
   ----------                                            ----------

                 +----------------------+
   0x16fdfe5c0   | squad[0]  health 40  | <------------- squad  = 0x16fdfe5c0
                 |           potions 2  |                count  = 3
                 +----------------------+                points = 20
   0x16fdfe5c8   | squad[1]  health 15  |
                 |           potions 0  |
                 +----------------------+
   0x16fdfe5d0   | squad[2]  health 90  |
                 |           potions 1  |
                 +----------------------+
```

That is why a function can change the items of an array you pass it. It was never working on a copy. It had the address all along.

### `Hero squad[]` and `Hero *squad` are the same parameter

Because of this, C lets you write an array parameter in two ways, and they mean **exactly** the same thing:

```c
void heal_squad(Hero squad[], int count, int points);
void heal_squad(Hero *squad, int count, int points);
```

Both say "`squad` is a pointer to a `Hero`." The empty `[]` is only a hint to the human reader: "expect more than one of these."

| You write | The compiler sees |
| --------- | ----------------- |
| `Hero squad[]` in a parameter list | `Hero *squad` |
| `Door doors[]` in a parameter list | `Door *doors` |

> **Watch out:** this is true **only in a parameter list**. In the body of `main_squad`, `Hero squad[HEAL_SQUAD]` really is an array: three heroes in a row, 24 bytes. It is only when the name is handed to a function that it turns into a pointer.

### Why you must pass the count

A pointer is one address. It knows where the first hero is. It does **not** know how many heroes follow. That knowledge is lost at the call.

That is why every function in this book that takes an array also takes a `count`:

```c
void heal_squad(Hero squad[], int count, int points)
```

Without `count`, the loop inside would have no idea where to stop.

### Walking with a pointer: `squad + 1`

If `squad` points at the first hero, how do you reach the second? Add one.

```
   squad         -->  the address of squad[0]      0x16fdfe5c0
   squad + 1     -->  the address of squad[1]      0x16fdfe5c8
   squad + 2     -->  the address of squad[2]      0x16fdfe5d0
```

Look at the numbers. Adding **1** to the pointer moved the address by **8**. That is not a mistake. A `Hero` is 8 bytes (two `int` fields of 4 bytes each). Adding 1 to a `Hero *` means "move on by one whole `Hero`", not by one byte. This is called **pointer arithmetic**: the compiler multiplies by the size of the thing for you, so that a pointer always lands on the start of an item, never in the middle of one.

| Type of pointer | Size of one item | `ptr + 1` moves the address by |
| --------------- | ---------------- | ------------------------------ |
| `char *` | 1 byte | 1 |
| `int *` | 4 bytes | 4 |
| `Hero *` | 8 bytes | 8 |

### `a[i]` is `*(a + i)`

Now put two things together. `squad + 1` is the address of the second hero. `*` follows an address. So:

```c
*(squad + 1)     /* the second hero */
squad[1]         /* also the second hero */
```

These are the same. In fact, the square brackets you have used since Week 6 are **defined** this way. For any array or pointer `a` and any index `i`:

```
        a[i]     is exactly     *(a + i)
```

"Start at `a`, walk on `i` items, and look at what is there." The brackets are a neater way to write it.

And the same goes for addresses:

```
       &a[i]     is exactly      a + i
```

This week's program uses both spellings on purpose, so that you see they do the same job:

| In the program | Same as | Meaning |
| -------------- | ------- | ------- |
| `heal_real(&squad[i], points);` | `heal_real(squad + i, points);` | Pass the address of hero number `i` |
| `heal_show(squad + i);` | `heal_show(&squad[i]);` | Pass the address of hero number `i` |

Most people find `&squad[i]` easier to read. Use whichever is clearer. Just know that they are the same thing.

> **Watch out:** nothing stops you walking off the end. `squad[3]` and `*(squad + 3)` are legal C, but there is no fourth hero. You would be reading whatever happens to live after the array. C does not check. Your loop and your `count` are the only guards.

---

## Part 7: `NULL`: The Pointer to Nothing

### What is `NULL`?

Sometimes a pointer has nothing to point at. "The door nearest the player" has no answer when there are no doors in reach. For this, C has a special value: **`NULL`**. It means "this pointer points at nothing."

`NULL` is the address zero. No variable of yours ever lives at address zero, so `NULL` can never be mistaken for a real address. The name comes from the system headers. `<stdio.h>` brings it in.

```c
Hero *nobody = NULL;
```

```
   +--------------+
   |     NULL     |  nobody
   +--------------+
          |
          v
          X       (points at nothing)
```

### Check before you follow

A function that takes a pointer can check for `NULL` before it uses the pointer. You compare with `==`, as with any value:

```c
int heal_potion(Hero *hero)
{
    if (hero == NULL) return 0;
    if (hero->potions == 0) return 0;
    hero->potions = hero->potions - 1;
    heal_real(hero, HEAL_POTION);
    return 1;
}
```

The first line of the body is the guard: "if there is no hero, give up and hand back zero." Only after that line is it safe to write `hero->potions`.

> **Watch out:** the **order** of those first two lines matters. If the potion check came first, the function would follow `hero` before asking whether `hero` is `NULL`, and the guard would be too late.

### What really happens when you follow `NULL`

`heal_real` has no such guard. So what happens if you call it with `NULL`? Let's find out. Change one line of `main_copy` in `main.c`:

```c
heal_real(NULL, 25);
```

It builds with no errors and no warnings. `NULL` is a legal value for a `Hero *`, so the compiler has nothing to complain about. Now run it. This is the real output:

```
--- 1. Every variable has an address ---
health holds 50
health lives at 0x16d66a86c
ptr holds 0x16d66a86c and points at 50
health holds 75
--- 2. A copy cannot heal ---
Hero: 40 health, 2 potions
  inside heal_copy: 65 health
Hero: 40 health, 2 potions
--- 3. A pointer can ---
zsh: segmentation fault  ./heal
```

The program ran normally up to scene 3. Then it died, in the middle of its work. Scenes 4 and 5 never ran.

What happened: `heal_real` tried to read `hero->health`, which means "read the `int` at address zero." macOS never lets a program touch address zero. The moment the program tried, macOS stopped it on the spot. That sudden stop is called a **crash**, and this kind of crash is called a **segmentation fault**: "you touched memory that is not yours." The last line is not printed by your program. It is your shell, `zsh`, telling you how the program ended.

> **Look deeper:** a crash sounds bad, but this one is a gift. The program stopped at the exact line with the bug, instead of carrying on with wrong data. A junk pointer (Part 2) is far worse: it may point at real memory, so the program keeps running and quietly ruins some other variable.

### How LLDB shows you where it happened

The shell told you **that** the program crashed. It did not tell you **where**. LLDB does. Build with `-g` and run the broken program inside LLDB:

```
cc -g -std=c17 -Wall -Wextra main.c heal.c -o heal
lldb ./heal
```

Then type `run`. The program prints its first lines, and then LLDB catches the crash:

```
(lldb) run
--- 1. Every variable has an address ---
health holds 50
health lives at 0x16fdfe5bc
ptr holds 0x16fdfe5bc and points at 50
health holds 75
--- 2. A copy cannot heal ---
Hero: 40 health, 2 potions
  inside heal_copy: 65 health
Hero: 40 health, 2 potions
--- 3. A pointer can ---
Process 32137 launched: '.../heal' (arm64)
Process 32137 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = EXC_BAD_ACCESS (code=1, address=0x0)
       frame #0: 0x0000000100000864 heal`heal_real(hero=0x0000000000000000, points=25) at heal.c:59:26
   56  	
   57  	void heal_real(Hero *hero, int points)
   58  	{
-> 59  	    hero->health = hero->health + points;
    	                         ^
   60  	    heal_clamp(&hero->health);
   61  	}
   62  	
Target 0: (heal) stopped.
```

Everything you need is on the screen:

| LLDB says | It means |
| --------- | -------- |
| `stop reason = EXC_BAD_ACCESS` | The program touched memory it may not touch |
| `address=0x0` | The address it touched was zero: a `NULL` pointer |
| `heal_real(hero=0x0000000000000000, ...)` | The parameter `hero` holds zero |
| `at heal.c:59:26` | File `heal.c`, line 59, column 26 |
| The arrow `->` and the `^` | The exact line, and the exact `hero->health` that did it |

Ask for the variables and the call stack:

```
(lldb) frame variable
(Hero *) hero = NULL
(int) points = 25
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = EXC_BAD_ACCESS (code=1, address=0x0)
   * frame #0: 0x0000000100000864 heal`heal_real(hero=0x0000000000000000, points=25) at heal.c:59:26
     frame #1: 0x0000000100000600 heal`main_copy at main.c:42:5
     frame #2: 0x00000001000004d0 heal`main at main.c:83:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

LLDB prints the word `NULL` for you. And `bt` shows who is to blame: `heal_real` crashed, but it was called from `main_copy` at `main.c` line 42. That is the line you changed. The bug is not where the crash is. The bug is in the caller that passed `NULL`.

> **Try it:** do this yourself. Then put the line back to `heal_real(&hero, 25);` and rebuild with `make`. Week 8a walks through it step by step.

---

## Part 8: Out Parameters: Two Answers from One Call

### The limit of `return`

A function can `return` only **one** value. But some questions have two answers. "How is the squad doing?" Here we want both the health of the weakest hero and the total health of them all.

### The trick

You already know everything you need. A function can change a caller's variable if it has the address. So let the caller make two empty variables and pass the address of each. The function fills them in.

```c
int lowest;
int total;
heal_stats(squad, HEAL_SQUAD, &lowest, &total);
printf("lowest %d, total %d\n", lowest, total);
```

A pointer parameter that exists so the function can hand a result **back** through it is called an **out parameter**. Data flows out of the function through it, not in.

```c
void heal_stats(const Hero *squad, int count, int *lowest, int *total)
{
    *lowest = HEAL_MAX;
    *total = 0;
    for (int i = 0; i < count; i++) {
        heal_weigh(squad + i, lowest, total);
    }
}
```

```
   main_squad                                   heal_stats
   ----------                                   ----------

   +-----------+                                +----------------+
   | lowest  ? | <----------------------------- | lowest         |   *lowest = ...  writes here
   +-----------+                                +----------------+
   +-----------+                                +----------------+
   | total   ? | <----------------------------- | total          |   *total = ...   writes here
   +-----------+                                +----------------+
   +-----------+                                +----------------+
   | squad[0]  | <----------------------------- | squad  (const) |   only read
   | squad[1]  |                                +----------------+
   | squad[2]  |
   +-----------+
```

Read the signature as a contract again:

| Parameter | Direction | Why |
| --------- | --------- | --- |
| `const Hero *squad` | **In** | `const`: the function only reads the heroes |
| `int count` | **In** | A plain value, copied |
| `int *lowest` | **Out** | No `const`: the function writes an answer through it |
| `int *total` | **Out** | No `const`: the function writes an answer through it |

The return type is `void`. This function hands nothing back the normal way. Both answers leave through the pointers.

### Passing a pointer along

Look at the call inside the loop: `heal_weigh(squad + i, lowest, total);`. There is **no** `&` in front of `lowest` and `total`. Why not?

Because inside `heal_stats`, `lowest` is **already** a pointer. It already holds the address of the caller's `lowest`. To let `heal_weigh` write to the same place, you just pass that address along.

```
   main_squad            heal_stats               heal_weigh
   ----------            ----------               ----------

   +-----------+         +------------+           +------------+
   | lowest    | <------ | lowest     | --copy--> | lowest     |
   +-----------+         +------------+           +------------+
        ^                                               |
        |                                               |
        +-----------------------------------------------+
            both pointers hold the same address,
            so both reach the same int in main_squad
```

| Where you are | `lowest` is | To pass its address on, write |
| ------------- | ----------- | ----------------------------- |
| In `main_squad` | An `int` | `&lowest` |
| In `heal_stats` | An `int *` | `lowest` |

> **Watch out:** writing `&lowest` inside `heal_stats` would give the address of the **pointer**, not of the `int`. The compiler catches it, because the types do not match.

---

## Part 9: Pointers in the Finished Game

You now have every tool you need to read real engine code. Open the `engine` folder and read along. Almost every function in it takes a pointer, and now you know why.

### `door_step`: change the real door

From `engine/door.c`:

```c
static void door_step(Door *door, float dt)
{
    float goal = (float)door->target;
    door->open += (goal - door->open) * fminf(1.0f, dt * 4.0f);
}
```

Read the signature first. `Door *door`: a pointer to a door, with no `const`. So this function **changes** the door. `float dt` is a plain value: the seconds since the last picture was drawn.

Now the body. `door->target` follows the pointer and reads the door's `target` field (one for "opening", zero for "closing"). `(float)` is a cast: treat that `int` as a `float`. The second line follows the pointer three times. It reads `door->open`, works out a small step toward the goal, and stores the result back into `door->open`. (`a += b` is short for `a = a + b`. `fminf` hands back the smaller of two floats.)

If this function took `Door door` instead, it would slide a copy, and no door in the game would ever move. It is `heal_real` with a door instead of a hero.

Here is its caller, a few lines lower in the same file:

```c
void doors_update(Door doors[], int count, float dt)
{
    for (int i = 0; i < count; i++) {
        door_step(&doors[i], dt);
    }
}
```

`Door doors[]` is a pointer to the first door, and `count` says how many there are. `&doors[i]` is the address of door number `i`. Put this next to your `heal_squad` from this week. It is the same function with different names.

### `weapon_tick`: a struct with two timers

From `engine/weapon.c`:

```c
void weapon_tick(Weapon *weapon, float dt)
{
    weapon->cooldown = weapon_lower(weapon->cooldown, dt);
    weapon->muzzle = weapon_lower(weapon->muzzle, dt);
}
```

`Weapon *weapon`: a pointer with no `const`, so the function changes the weapon. Each line reads one field through the pointer, passes that **value** to a helper that counts it down, and stores the answer back through the pointer.

Right below it in the same file is its quiet neighbor:

```c
int weapon_ready(const Weapon *weapon)
{
    return weapon->cooldown <= 0.0f;
}
```

`const Weapon *weapon`: this one only looks. It answers a question and changes nothing. You can tell from the signature alone.

### `game_update`: one pointer, passed along

From `engine/game.c`:

```c
static void game_update(Game *game, float dt)
{
    game_cheat(game);
    if (game->won || game->lost) return;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
}
```

`Game` is the big struct that holds the whole game: the player, the doors, the drones, the health, the score. `game_update` gets a pointer to it and does two things with that pointer:

- It **reads through it**: `game->won` and `game->lost`. (`||` means "or": if the game is won or lost, leave now.)
- It **passes it along** to five other functions, with no `&`, exactly as `heal_stats` passed `lowest` along to `heal_weigh`.

There is one `Game` in the whole program. It is made in `main`:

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

In Week 3 you were told to ignore the `&` in those lines. Now you can read them: `main` owns the one real `Game`, and it hands its **address** to each function. From there the address is copied from function to function, many times a second, and every one of them reaches the same game.

Deeper in, the game reaches a part **inside** the big struct the same way you reached `&hero->health`:

```c
weapon_tick(&game->weapon, dt);
```

Follow `game`, take its `weapon` field, take that field's address. `weapon_tick` gets a `Weapon *` and never needs to know that the weapon lives inside a `Game`.

### `door_weigh`: out parameters in the game

From `engine/door.c`:

```c
static void door_weigh(Door doors[], int i, Vector3 player, int *best,
                       float *best_dist)
{
    float d = Vector3Distance(doors[i].center, player);
    if (d < *best_dist) {
        *best_dist = d;
        *best = i;
    }
}
```

When you press E, the game must find the door nearest to you. This helper checks **one** door. `d` is how far door `i` is from the player. `*best_dist` follows a pointer to read the shortest distance found so far. If this door is nearer, the function writes two answers back through its two pointers: the new shortest distance, and which door it was.

`int *best` and `float *best_dist` are out parameters. Here is the caller:

```c
static int door_nearest(Door doors[], int count, Vector3 player)
{
    int best = -1;
    float best_dist = DOOR_RANGE;
    for (int i = 0; i < count; i++) {
        door_weigh(doors, i, player, &best, &best_dist);
    }
    return best;
}
```

`door_nearest` makes two variables, gives them starting values, and passes `&best` and `&best_dist` to the helper on every turn of the loop. This is your `heal_stats` and `heal_weigh`, with doors instead of heroes.

### The same shapes, side by side

| This week | In the engine | The idea |
| --------- | ------------- | -------- |
| `heal_real(Hero *hero, int points)` | `door_step(Door *door, float dt)` | A pointer lets the function change the real thing |
| `heal_show(const Hero *hero)` | `weapon_ready(const Weapon *weapon)` | `const` means "I only look" |
| `heal_squad(Hero squad[], int count, int points)` | `doors_update(Door doors[], int count, float dt)` | An array arrives as a pointer, with a count |
| `heal_clamp(&hero->health)` | `weapon_tick(&game->weapon, dt)` | The address of one field |
| `heal_weigh(..., int *lowest, int *total)` | `door_weigh(..., int *best, float *best_dist)` | Out parameters hand back two answers |

There is nothing in the engine's use of pointers that you have not seen this week.

---

## Part 10: The Code of This Week

This week's program is called `heal`. It plays five short scenes, one for each big idea of the week.

| File | What is in it |
| ---- | ------------- |
| `heal.h` | The `Hero` struct, three constants, and the declarations of the `heal` functions |
| `heal.c` | The bodies of those functions, and two private helpers |
| `main.c` | The five scenes, and `main`, which runs them in order |
| `Makefile` | The recipe that `make` follows to build the program |
| `build.sh` | A script that builds the same program without `make` |

Type each file into the `WEEK008` folder.

### `heal.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: heal.h
 * Desc: A hero with health, and the functions that heal it through pointers.
 * Created: 2026-12-30
 */

#ifndef HEAL_H
#define HEAL_H

/** The most health a hero can have. */
#define HEAL_MAX 100
/** How much health one potion gives back. */
#define HEAL_POTION 30
/** How many heroes are in the squad. */
#define HEAL_SQUAD 3

/** @brief One hero: how healthy they are and what they carry. */
typedef struct Hero {
    int health;   // Health points, from zero to HEAL_MAX.
    int potions;  // Healing potions left in the bag.
} Hero;

/**
 * @brief Print a title line above one part of the output.
 * @param text The words of the title.
 * @return Nothing.
 */
void heal_title(const char *text);

/**
 * @brief Print one hero's health and potions.
 * @param hero The hero to show; only read, never changed.
 * @return Nothing.
 */
void heal_show(const Hero *hero);

/**
 * @brief Try to heal a hero that was passed as a copy. The caller sees no change.
 * @param hero A copy of the caller's hero.
 * @param points How much health to add.
 * @return Nothing.
 */
void heal_copy(Hero hero, int points);

/**
 * @brief Heal the caller's real hero, never past HEAL_MAX.
 * @param hero The hero to heal.
 * @param points How much health to add.
 * @return Nothing.
 */
void heal_real(Hero *hero, int points);

/**
 * @brief Drink one potion, if there is a hero and the hero has a potion.
 * @param hero The hero who drinks, or NULL for no hero.
 * @return One if a potion was used, else zero.
 */
int heal_potion(Hero *hero);

/**
 * @brief Heal every hero in a squad by the same amount.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @param points How much health to add to each.
 * @return Nothing.
 */
void heal_squad(Hero squad[], int count, int points);

/**
 * @brief Print every hero in a squad.
 * @param squad The heroes; only read, never changed.
 * @param count How many heroes there are.
 * @return Nothing.
 */
void heal_list(const Hero *squad, int count);

/**
 * @brief Work out the lowest health and the total health of a squad.
 * @param squad The heroes; only read, never changed.
 * @param count How many heroes there are.
 * @param lowest Set to the lowest health found.
 * @param total Set to all the health added together.
 * @return Nothing.
 */
void heal_stats(const Hero *squad, int count, int *lowest, int *total);

#endif /* HEAL_H */
```

### Breaking Down the Code: `heal.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: heal.h
 * Desc: A hero with health, and the functions that heal it through pointers.
 * Created: 2026-12-30
 */

```

The file header. It is a comment, so the compiler skips it. It names the author, the file and the file's purpose. Every `.c` and `.h` file in this book starts with this block.

```c
#ifndef HEAL_H
#define HEAL_H
```

The top of the include guard from Week 3. The first time this header is pasted into a `.c` file, the name `HEAL_H` is not defined, so the text is used, and the second line defines the name. A second paste into the same file is skipped. This week the guard is truly needed: the header holds a struct, and a struct may be written only once per file.

```c
/** The most health a hero can have. */
#define HEAL_MAX 100
```

A constant. The preprocessor swaps every `HEAL_MAX` for `100`. It is the ceiling for a hero's health, and it is also the starting value when the program hunts for the lowest health. Without this line, `heal.c` would not build, because the name would mean nothing.

```c
/** How much health one potion gives back. */
#define HEAL_POTION 30
```

A second constant: one potion is worth 30 health. It is used in one place, inside `heal_potion`.

```c
/** How many heroes are in the squad. */
#define HEAL_SQUAD 3
```

A third constant: the length of the squad array. `main.c` uses it both to make the array and to tell each function how many heroes there are. One name, so the two can never disagree.

```c
/** @brief One hero: how healthy they are and what they carry. */
typedef struct Hero {
    int health;   // Health points, from zero to HEAL_MAX.
    int potions;  // Healing potions left in the bag.
} Hero;
```

The struct of the week. `struct Hero { ... }` describes a type with two `int` fields. Each field has a short comment after it that says what it means. `typedef ... Hero;` gives that type the short name `Hero`, so the rest of the program can write `Hero` instead of `struct Hero`. The engine writes its structs this way. Two `int` fields of 4 bytes each make a `Hero` 8 bytes big. The struct lives in the header because every file that makes or touches a hero needs to know what one looks like.

```c
/**
 * @brief Print a title line above one part of the output.
 * @param text The words of the title.
 * @return Nothing.
 */
void heal_title(const char *text);
```

The declaration of `heal_title`. It takes a piece of text and hands nothing back. You have written `const char *` since Week 3. Now you can read it properly: a pointer to a `char`, which the function promises not to change.

```c
/**
 * @brief Print one hero's health and potions.
 * @param hero The hero to show; only read, never changed.
 * @return Nothing.
 */
void heal_show(const Hero *hero);
```

The declaration of `heal_show`. `const Hero *hero` is a pointer to a hero that the function will only read. The `@param` line says the same thing in words. No hero is copied when this function is called, and no hero can be changed by it.

```c
/**
 * @brief Try to heal a hero that was passed as a copy. The caller sees no change.
 * @param hero A copy of the caller's hero.
 * @param points How much health to add.
 * @return Nothing.
 */
void heal_copy(Hero hero, int points);
```

The declaration of `heal_copy`, the function that fails on purpose. Its first parameter is `Hero hero` with no star: a whole hero, passed by value. The comment is honest about it: "the caller sees no change."

```c
/**
 * @brief Heal the caller's real hero, never past HEAL_MAX.
 * @param hero The hero to heal.
 * @param points How much health to add.
 * @return Nothing.
 */
void heal_real(Hero *hero, int points);
```

The declaration of `heal_real`. One character is different from `heal_copy`: the `*`. `Hero *hero` is a pointer to a hero, and there is no `const`, so this function changes the hero it is given.

```c
/**
 * @brief Drink one potion, if there is a hero and the hero has a potion.
 * @param hero The hero who drinks, or NULL for no hero.
 * @return One if a potion was used, else zero.
 */
int heal_potion(Hero *hero);
```

The declaration of `heal_potion`. The `@param` line tells the caller something important: `NULL` is **allowed** here. The function returns an `int` that is used as a yes-or-no answer: one for "a potion was used", zero for "nothing happened".

```c
/**
 * @brief Heal every hero in a squad by the same amount.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @param points How much health to add to each.
 * @return Nothing.
 */
void heal_squad(Hero squad[], int count, int points);
```

The declaration of `heal_squad`. `Hero squad[]` in a parameter list is a pointer to the first hero. `count` travels with it, because the pointer alone cannot say how many heroes there are. No `const`: the heroes will be changed.

```c
/**
 * @brief Print every hero in a squad.
 * @param squad The heroes; only read, never changed.
 * @param count How many heroes there are.
 * @return Nothing.
 */
void heal_list(const Hero *squad, int count);
```

The declaration of `heal_list`. This time the array parameter is written the other way, as `const Hero *squad`. It means the same as `const Hero squad[]`. It is written with a star here so that you see both spellings in one header. `const`: the heroes are only read.

```c
/**
 * @brief Work out the lowest health and the total health of a squad.
 * @param squad The heroes; only read, never changed.
 * @param count How many heroes there are.
 * @param lowest Set to the lowest health found.
 * @param total Set to all the health added together.
 * @return Nothing.
 */
void heal_stats(const Hero *squad, int count, int *lowest, int *total);
```

The declaration of `heal_stats`. Two parameters go in (`squad` and `count`) and two are out parameters (`lowest` and `total`). The `@param` lines for the out parameters begin with the words "Set to", which is this book's way of saying "the function writes its answer here." The engine's comments use the same words.

```c
#endif /* HEAL_H */
```

The end of the include guard. It closes the `#ifndef` at the top.

### `heal.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: heal.c
 * Desc: The bodies of the healing functions listed in heal.h.
 * Created: 2026-12-30
 */

#include "heal.h"

#include <stdio.h>

/**
 * @brief Pull one health number back down to HEAL_MAX if it is above it.
 * @param health The health number to check; may be set.
 * @return Nothing.
 */
static void heal_clamp(int *health)
{
    if (*health > HEAL_MAX) {
        *health = HEAL_MAX;
    }
}

/**
 * @brief Add one hero to the total, and note it if it is the weakest so far.
 * @param hero The hero to weigh; only read, never changed.
 * @param lowest The lowest health so far; may be set.
 * @param total The total health so far; is set.
 * @return Nothing.
 */
static void heal_weigh(const Hero *hero, int *lowest, int *total)
{
    *total = *total + hero->health;
    if (hero->health < *lowest) {
        *lowest = hero->health;
    }
}

void heal_title(const char *text)
{
    printf("--- %s ---\n", text);
}

void heal_show(const Hero *hero)
{
    printf("Hero: %d health, %d potions\n", hero->health, hero->potions);
}

void heal_copy(Hero hero, int points)
{
    hero.health = hero.health + points;
    printf("  inside heal_copy: %d health\n", hero.health);
}

void heal_real(Hero *hero, int points)
{
    hero->health = hero->health + points;
    heal_clamp(&hero->health);
}

int heal_potion(Hero *hero)
{
    if (hero == NULL) return 0;
    if (hero->potions == 0) return 0;
    hero->potions = hero->potions - 1;
    heal_real(hero, HEAL_POTION);
    return 1;
}

void heal_squad(Hero squad[], int count, int points)
{
    for (int i = 0; i < count; i++) {
        heal_real(&squad[i], points);
    }
}

void heal_list(const Hero *squad, int count)
{
    for (int i = 0; i < count; i++) {
        heal_show(squad + i);
    }
}

void heal_stats(const Hero *squad, int count, int *lowest, int *total)
{
    *lowest = HEAL_MAX;
    *total = 0;
    for (int i = 0; i < count; i++) {
        heal_weigh(squad + i, lowest, total);
    }
}
```

### Breaking Down the Code: `heal.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: heal.c
 * Desc: The bodies of the healing functions listed in heal.h.
 * Created: 2026-12-30
 */

```

The file header, with this file's own name and purpose.

```c
#include "heal.h"
```

Paste in this module's own header, first. It brings in the `Hero` type, the three constants and every declaration. Without it, the compiler would not know what a `Hero` is, and nothing below would build.

```c
#include <stdio.h>
```

Paste in the system header that declares `printf`. It is also where the name `NULL` comes from. It sits after a blank line, to keep the system's headers apart from your own.

```c
/**
 * @brief Pull one health number back down to HEAL_MAX if it is above it.
 * @param health The health number to check; may be set.
 * @return Nothing.
 */
```

The Doxygen comment for a helper. This function is not in the header, so its comment sits right above its body. "May be set" warns the reader that the function can write through the pointer.

```c
static void heal_clamp(int *health)
{
```

The word **`static`** in front of a function means "private to this file." Only code in `heal.c` can call `heal_clamp`. `main.c` cannot, and it does not need to. That is why the function is not declared in `heal.h`: the header is the list of what **other** files may call. The parameter `int *health` is a pointer to one `int`. To **clamp** a number is to keep it inside a limit.

```c
    if (*health > HEAL_MAX) {
        *health = HEAL_MAX;
    }
}
```

The body. `*health` follows the pointer and reads the caller's number. If it is above 100, the second line follows the pointer again and writes 100 over it. If it is not, nothing is written. Notice that this function knows nothing about heroes. It was handed the address of an `int`, and that is all it needs. Without the two stars, the code would compare and change the **address**, not the health, and the compiler would complain.

```c
/**
 * @brief Add one hero to the total, and note it if it is the weakest so far.
 * @param hero The hero to weigh; only read, never changed.
 * @param lowest The lowest health so far; may be set.
 * @param total The total health so far; is set.
 * @return Nothing.
 */
static void heal_weigh(const Hero *hero, int *lowest, int *total)
{
```

The second private helper, with its comment. It takes three pointers. The first is `const`: the hero is only read. The other two are out parameters. It is `static` because only `heal_stats`, in this same file, calls it.

```c
    *total = *total + hero->health;
```

Read the right-hand side first. `*total` follows a pointer to read the total so far. `hero->health` follows another pointer to read this hero's health. They are added, and the answer is written back through `total`. One line, three trips through pointers.

```c
    if (hero->health < *lowest) {
        *lowest = hero->health;
    }
}
```

If this hero's health is lower than the lowest seen so far, write it through `lowest` as the new lowest. Otherwise leave `lowest` alone. This is the pattern of `door_weigh` in the engine: "is this one better than the best so far? Then remember it."

```c
void heal_title(const char *text)
{
    printf("--- %s ---\n", text);
}
```

The definition of `heal_title`. It prints the text it is given with three dashes on each side. It has no `static`, because `main.c` calls it. Its Doxygen comment is in the header.

```c
void heal_show(const Hero *hero)
{
    printf("Hero: %d health, %d potions\n", hero->health, hero->potions);
}
```

The definition of `heal_show`. `hero` is a pointer, so the fields are reached with arrows. `hero->health` fills the first `%d` and `hero->potions` fills the second. Both are reads, so the `const` promise is kept.

```c
void heal_copy(Hero hero, int points)
{
    hero.health = hero.health + points;
    printf("  inside heal_copy: %d health\n", hero.health);
}
```

The definition of `heal_copy`. Here `hero` is a struct, not a pointer, so the fields are reached with dots. The first line adds the points to the **copy**. The second line prints the copy's health, with two spaces in front so that it stands out in the output. Then the function ends and the copy is thrown away. The `printf` is here for one reason: to prove that the function really did its sum, and that the answer was lost anyway.

```c
void heal_real(Hero *hero, int points)
{
    hero->health = hero->health + points;
```

The definition of `heal_real`. Here `hero` is a pointer, so the fields are reached with arrows. The line reads the real hero's health through the pointer, adds the points, and writes the answer back through the pointer.

```c
    heal_clamp(&hero->health);
}
```

Pass the address of the hero's `health` field to `heal_clamp`, which pulls it back to 100 if it went over. The `&` is needed, because `hero->health` is an `int` and `heal_clamp` wants an `int *`. Without this line, a hero with 90 health who drinks a 30-point potion would end up with 120.

```c
int heal_potion(Hero *hero)
{
    if (hero == NULL) return 0;
```

The definition of `heal_potion`, and its guard. If the pointer is `NULL`, there is no hero, so the function ends at once and hands back zero. When an `if` has only one short thing to do, this book writes it on one line with no braces. This line must come first: every line below it follows the pointer.

```c
    if (hero->potions == 0) return 0;
```

The second check. It is now safe to follow the pointer. If the bag is empty, end and hand back zero.

```c
    hero->potions = hero->potions - 1;
    heal_real(hero, HEAL_POTION);
    return 1;
}
```

Take one potion out of the bag, through the pointer. Then heal the hero by 30. Look closely at that call: it is `heal_real(hero, ...)`, with **no** `&`. `hero` is already a `Hero *`, which is exactly what `heal_real` wants, so it is passed along as it is. Last, hand back one to say "a potion was used."

```c
void heal_squad(Hero squad[], int count, int points)
{
    for (int i = 0; i < count; i++) {
        heal_real(&squad[i], points);
    }
}
```

The definition of `heal_squad`. `squad` is a pointer to the first hero. The loop counts `i` from 0 up to, but not including, `count`. On each turn, `squad[i]` is hero number `i`, and `&squad[i]` is that hero's address, which is passed to `heal_real`. So each of the caller's real heroes is healed in turn. Without the `&`, the compiler would stop with the "take the address with &" error from Part 3.

```c
void heal_list(const Hero *squad, int count)
{
    for (int i = 0; i < count; i++) {
        heal_show(squad + i);
    }
}
```

The definition of `heal_list`. The same loop, but the address of hero `i` is written the other way: `squad + i`. That is the address of the first hero, moved on by `i` whole heroes. It is the same value as `&squad[i]`. `squad` is `const` here, and `heal_show` takes a `const Hero *`, so the promise is passed down the chain.

```c
void heal_stats(const Hero *squad, int count, int *lowest, int *total)
{
    *lowest = HEAL_MAX;
    *total = 0;
```

The definition of `heal_stats`. Its first two lines give the caller's two variables their starting values, through the pointers. The lowest health starts at 100, the highest a hero can have, so that any real hero is equal or lower. The total starts at zero. These two lines matter: the caller's `lowest` and `total` were never set, so until now they held junk.

```c
    for (int i = 0; i < count; i++) {
        heal_weigh(squad + i, lowest, total);
    }
}
```

Visit each hero. Pass `heal_weigh` the address of hero `i` and the two out pointers. There is no `&` on `lowest` or `total`, because they are pointers already. There is no `return`: the function is `void`, and its two answers have already been written into the caller's variables.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: five short scenes that show what pointers do.
 * Created: 2026-12-30
 */

#include "heal.h"

#include <stdio.h>

/**
 * @brief Scene 1. Show a variable's address and change it through a pointer.
 * @return Nothing.
 */
static void main_address(void)
{
    int health = 50;
    int *ptr = &health;
    heal_title("1. Every variable has an address");
    printf("health holds %d\n", health);
    printf("health lives at %p\n", (void *)&health);
    printf("ptr holds %p and points at %d\n", (void *)ptr, *ptr);
    *ptr = 75;
    printf("health holds %d\n", health);
}

/**
 * @brief Scenes 2 and 3. Heal a copy, which fails, then the real hero.
 * @return Nothing.
 */
static void main_copy(void)
{
    Hero hero = { 40, 2 };
    heal_title("2. A copy cannot heal");
    heal_show(&hero);
    heal_copy(hero, 25);
    heal_show(&hero);
    heal_title("3. A pointer can");
    heal_real(&hero, 25);
    heal_show(&hero);
}

/**
 * @brief Scene 4. Drink potions: one that works, one bag empty, one with no hero.
 * @return Nothing.
 */
static void main_potion(void)
{
    Hero hero = { 90, 1 };
    heal_title("4. Potions and NULL");
    printf("potion used: %d\n", heal_potion(&hero));
    printf("potion used: %d\n", heal_potion(&hero));
    printf("potion used: %d\n", heal_potion(NULL));
    heal_show(&hero);
}

/**
 * @brief Scene 5. Heal a whole squad, then get two answers from one call.
 * @return Nothing.
 */
static void main_squad(void)
{
    Hero squad[HEAL_SQUAD] = { { 40, 2 }, { 15, 0 }, { 90, 1 } };
    int lowest;
    int total;
    heal_title("5. A squad, and two answers");
    heal_squad(squad, HEAL_SQUAD, 20);
    heal_list(squad, HEAL_SQUAD);
    heal_stats(squad, HEAL_SQUAD, &lowest, &total);
    printf("lowest %d, total %d\n", lowest, total);
}

/**
 * @brief Program entry point. Runs the five scenes in order.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_address();
    main_copy();
    main_potion();
    main_squad();
    return 0;
}
```

### Breaking Down the Code: `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: main.c
 * Desc: The program's start: five short scenes that show what pointers do.
 * Created: 2026-12-30
 */

```

The file header for `main.c`.

```c
#include "heal.h"

#include <stdio.h>
```

Two includes. `heal.h` brings in the `Hero` type, the constants and the `heal` functions. `<stdio.h>` is here because this file calls `printf` itself and uses `NULL`. A file includes what it uses.

```c
/**
 * @brief Scene 1. Show a variable's address and change it through a pointer.
 * @return Nothing.
 */
static void main_address(void)
{
```

The first scene. `main` must stay short, so each scene is its own small function. They are `static` because no other file calls them, and their names begin with `main_` because they live in `main.c`. Each has its Doxygen comment right above it.

```c
    int health = 50;
    int *ptr = &health;
```

Make an `int` that holds 50. Then make a pointer to an `int` and store the address of `health` in it. From this line on, `ptr` points at `health`. The pointer is given its address on the same line that makes it, so it never holds junk while it is in use.

```c
    heal_title("1. Every variable has an address");
    printf("health holds %d\n", health);
```

Print the scene's title, then print the **value** of `health` in the ordinary way: `%d` and the variable's name.

```c
    printf("health lives at %p\n", (void *)&health);
```

Print the **address** of `health`. `&health` takes the address, `(void *)` casts it to the plain pointer type that `%p` expects, and `%p` prints it in hex.

```c
    printf("ptr holds %p and points at %d\n", (void *)ptr, *ptr);
```

Print two things about the pointer. First, what the pointer **holds**: `ptr` with no star is the address stored in it. It will be the same address as the line before. Second, what the pointer **points at**: `*ptr` follows the arrow and reads the `int` there, which is 50.

```c
    *ptr = 75;
    printf("health holds %d\n", health);
}
```

Follow the pointer and store 75 in the place it points at. Then print `health` again, by its own name. The first line never says `health`, but `health` is what changed. This pair of lines is the whole week in small.

```c
/**
 * @brief Scenes 2 and 3. Heal a copy, which fails, then the real hero.
 * @return Nothing.
 */
static void main_copy(void)
{
    Hero hero = { 40, 2 };
```

The second scene function. Its first line makes one hero and fills in its fields in order: the first value in the braces goes to the first field, `health`, and the second goes to `potions`. So this hero has 40 health and 2 potions.

```c
    heal_title("2. A copy cannot heal");
    heal_show(&hero);
```

Print the title, then show the hero. `heal_show` takes a `const Hero *`, so the call passes `&hero`, the hero's address. The `const` in the signature tells you this call cannot change `hero`.

```c
    heal_copy(hero, 25);
    heal_show(&hero);
```

The experiment that fails. `hero` with no `&` is passed by value: the whole struct is copied into the function. The function heals its copy. Then `heal_show` prints the real hero, and it still has 40 health.

```c
    heal_title("3. A pointer can");
    heal_real(&hero, 25);
    heal_show(&hero);
}
```

The experiment that works. `&hero` passes the address, `heal_real` follows it and heals the real hero, and `heal_show` prints 65. The only difference between the failing call and the working call is one `&`, and one `*` in the function it calls.

```c
/**
 * @brief Scene 4. Drink potions: one that works, one bag empty, one with no hero.
 * @return Nothing.
 */
static void main_potion(void)
{
    Hero hero = { 90, 1 };
    heal_title("4. Potions and NULL");
```

The fourth scene. A new hero with 90 health and one potion. This `hero` has nothing to do with the `hero` in `main_copy`. Each is a local variable of its own function.

```c
    printf("potion used: %d\n", heal_potion(&hero));
```

Call `heal_potion` with the hero's address and print what it returns. The call runs first, and its answer fills the `%d`. The hero has a potion, so the function uses it and returns 1. The potion is worth 30, and 90 + 30 is 120, so `heal_clamp` pulls the health back to 100.

```c
    printf("potion used: %d\n", heal_potion(&hero));
```

The very same line a second time. Now the bag is empty, so the function returns 0 and the hero is left alone. Same call, different answer, because the first call **changed the real hero**.

```c
    printf("potion used: %d\n", heal_potion(NULL));
    heal_show(&hero);
}
```

Call it with no hero at all. The guard at the top of `heal_potion` catches the `NULL` and returns 0. Nothing crashes. Then show the hero: 100 health and 0 potions.

```c
/**
 * @brief Scene 5. Heal a whole squad, then get two answers from one call.
 * @return Nothing.
 */
static void main_squad(void)
{
    Hero squad[HEAL_SQUAD] = { { 40, 2 }, { 15, 0 }, { 90, 1 } };
```

The last scene. An array of three heroes. The outer braces hold the array. Each inner pair of braces fills one hero. So the squad starts with health 40, 15 and 90.

```c
    int lowest;
    int total;
```

Two `int` variables with no starting value. They hold junk for now. That is fine here, and only because the very next thing done with them is to hand their addresses to a function that sets them.

```c
    heal_title("5. A squad, and two answers");
    heal_squad(squad, HEAL_SQUAD, 20);
```

Print the title. Then heal every hero by 20. The name `squad` turns into the address of the first hero, and `HEAL_SQUAD` tells the function there are three. There is no `&` in front of `squad`: an array's name is already an address when you pass it.

```c
    heal_list(squad, HEAL_SQUAD);
```

Print all three heroes, to show that the real array was changed.

```c
    heal_stats(squad, HEAL_SQUAD, &lowest, &total);
    printf("lowest %d, total %d\n", lowest, total);
}
```

Ask for two answers. `&lowest` and `&total` are the addresses of the two empty variables. `heal_stats` fills them in. On the next line they are printed like any other `int`. Without the two `&` signs, the compiler would stop: an `int` is not an `int *`.

```c
/**
 * @brief Program entry point. Runs the five scenes in order.
 * @return Zero when the program ends well.
 */
int main(void)
{
    main_address();
    main_copy();
    main_potion();
    main_squad();
    return 0;
}
```

`main` itself. Four calls, in order, and then `return 0;` to tell macOS the program ended well. (`main_copy` plays scenes 2 and 3, so four functions make five scenes.) The whole plan of the program can be read in five lines.

### `Makefile`

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# make        builds the heal program with Clang.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := heal

# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra

# Every C file of the program, and the header they share
SOURCES := main.c heal.c
HEADERS := heal.h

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
PROGRAM := heal
```

A Makefile variable that holds the name of the program to build. Later lines use it as `$(PROGRAM)`.

```makefile
# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra
```

`CC` is the compiler. `CFLAGS` is the list of options for it: the C17 rules, and the warnings turned on. The warnings matter more than ever this week. Many pointer mistakes build anyway, and a warning is the only sign you get.

```makefile
# Every C file of the program, and the header they share
SOURCES := main.c heal.c
HEADERS := heal.h
```

Every `.c` file of the program, and the one header.

```makefile
# Build the program by default
all: $(PROGRAM)
```

The first rule in the file, so it is the one that runs when you type `make`. It says: to make `all`, first make `heal`.

```makefile
# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@
```

The rule that does the work. `heal` is rebuilt when `main.c`, `heal.c` or `heal.h` is newer than it. The second line, which must start with a Tab, is the command. `$@` stands for the target, `heal`. With the variables filled in it reads `cc -std=c17 -Wall -Wextra main.c heal.c -o heal`. The header is listed on the first line so that an edit to it causes a rebuild, but it is not given to the compiler, because it arrives by `#include`.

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

Tell `make` that `all` and `clean` are the names of jobs, not of files, so that a stray file with one of those names can never confuse it.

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
# Clang compiles main.c and heal.c and links them into one
# program called heal that you can run. This does the same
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
PROGRAM="heal"
SOURCES="main.c heal.c"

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

The first line names the program that runs the script: `bash`, the shell.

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

Three safety switches. `-e` stops the script when a command fails. `-u` stops it if it uses a variable that was never set. `-o pipefail` makes a chain of commands count as failed if any part fails. Without this line, the script would print "Built" even after a compile error.

```bash
# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="heal"
SOURCES="main.c heal.c"
```

Three shell variables. `HERE` is worked out from `$0`, the path of the script itself, so it is always the folder the script lives in. `PROGRAM` and `SOURCES` mean the same as in the Makefile.

```bash
# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"
```

Move into the week's folder, then run the same compile-and-link command as the Makefile. `$SOURCES` has no quotes so that the shell splits it into two file names.

```bash
# Say that the build worked
echo "Built: $PROGRAM"
```

Print one line to say it worked. Because of `set -e`, this line is reached only when the compile succeeded.

---

## Part 11: Build and Run It

### Step 1: Go to the folder

```
cd WEEK008
```

### Step 2: Build

```
make
```

```
cc -std=c17 -Wall -Wextra main.c heal.c -o heal
```

No warnings and no errors. If you get an error that says `take the address with &`, you left out an `&` in a call. If you get one about an `incompatible pointer`, check the stars in your signatures against the listings.

### Step 3: Predict, then run

> **Stop and predict:** work through `main.c` on paper before you run it. You cannot predict the addresses, but you can predict everything else.
> - Scene 1: will the two addresses be the same or different? What is the last number?
> - Scenes 2 and 3: what are the four health numbers?
> - Scene 4: a hero with 90 health and 1 potion. What are the three `potion used` answers, and the final health?
> - Scene 5: the squad starts at 40, 15 and 90, and each is healed by 20. What are the three healths, the lowest and the total?

```
./heal
```

```
--- 1. Every variable has an address ---
health holds 50
health lives at 0x16ef5a8bc
ptr holds 0x16ef5a8bc and points at 50
health holds 75
--- 2. A copy cannot heal ---
Hero: 40 health, 2 potions
  inside heal_copy: 65 health
Hero: 40 health, 2 potions
--- 3. A pointer can ---
Hero: 65 health, 2 potions
--- 4. Potions and NULL ---
potion used: 1
potion used: 0
potion used: 0
Hero: 100 health, 0 potions
--- 5. A squad, and two answers ---
Hero: 60 health, 2 potions
Hero: 35 health, 0 potions
Hero: 100 health, 1 potions
lowest 35, total 195
```

Your two addresses in scene 1 will be different numbers from these. They will be the **same as each other**. Every other line will match exactly.

### Step 4: Check each scene by hand

**Scene 1.** `health lives at` and `ptr holds` show the same address, because `ptr` was set to `&health`. `*ptr` read 50 through the pointer. Then `*ptr = 75;` wrote through it, and `health` itself printed as 75.

**Scenes 2 and 3.**

| Call | What it worked on | The caller's hero afterward |
| ---- | ----------------- | --------------------------- |
| Start | | 40 health |
| `heal_copy(hero, 25)` | A copy: 40 + 25 = 65, then thrown away | 40 health |
| `heal_real(&hero, 25)` | The real hero: 40 + 25 = 65 | **65** health |

**Scene 4.**

| Call | Hero before | What happens | Returns | Hero after |
| ---- | ----------- | ------------ | ------- | ---------- |
| `heal_potion(&hero)` | 90 health, 1 potion | Uses the potion: 90 + 30 = 120, clamped to 100 | 1 | 100 health, 0 potions |
| `heal_potion(&hero)` | 100 health, 0 potions | The bag is empty | 0 | No change |
| `heal_potion(NULL)` | | There is no hero | 0 | No change |

**Scene 5.**

| Hero | Start | After `heal_squad(squad, 3, 20)` |
| ---- | ----- | -------------------------------- |
| `squad[0]` | 40 | 60 |
| `squad[1]` | 15 | 35 |
| `squad[2]` | 90 | 110, clamped to **100** |

The lowest of 60, 35 and 100 is **35**. The total is 60 + 35 + 100 = **195**. Both numbers came out of one call, through two pointers.

### Step 5: Run it again

```
./heal
```

Look only at scene 1. On the author's Mac, a second run printed:

```
health lives at 0x16f04289c
ptr holds 0x16f04289c and points at 50
```

A new address, and again the same one on both lines. Everything else in the output is the same as before. The values in a program are what you wrote. The addresses are where macOS happened to put them this time.

### Step 6: The other way to build

```
./build.sh
```

```
Built: heal
```

### Step 7: Clean up

```
make clean
```

```
rm -f heal
```

---

## Part 12: Watch It Run: A Value Changes Through a Pointer

This week's program prints text, so there is no picture of a game to look at. Instead, watch the memory itself. LLDB can show you an address, show you what a pointer holds, and stop the program at the very moment a value changes.

Week 8a does this slowly, one command at a time. Here is the short version, so you know what you are heading for. Every line below was recorded from a real session.

### The address and the pointer

Stopped inside `main_address`, after `ptr` has been set:

```
(lldb) frame variable
(int) health = 50
(int *) ptr = 0x000000016fdfe5dc
```

LLDB shows each variable's type in brackets. `health` is an `int` that holds 50. `ptr` is an `int *` that holds an address. Now ask for the address of `health`:

```
(lldb) p &health
(int *) 0x000000016fdfe5dc
```

It is the same number that `ptr` holds. You can **see** that the pointer points at `health`. Now follow it:

```
(lldb) p *ptr
(int) 50
```

`p *ptr` in LLDB does what `*ptr` does in C: it follows the arrow and shows what is there.

### Catching the change

A **watchpoint** tells LLDB "stop when this variable changes, no matter which line changes it."

```
(lldb) watchpoint set variable health
(lldb) continue
```

The program runs on, prints four lines, and then stops by itself. Among the lines LLDB prints are these:

```
Watchpoint 1 hit:
old value: 50
new value: 75
```

LLDB stopped on the line after `*ptr = 75;`. That line does not contain the word `health` anywhere. The watchpoint caught it anyway, because the watchpoint watches the **place**, not the name. And the place is exactly what a pointer holds.

```
     the line that ran              what LLDB was watching

       *ptr = 75;                   +----------------+
          |                         |    50 -> 75    |  health, at 0x16fdfe5dc
          |                         +----------------+
          |                                 ^
          +---------------------------------+
            ptr holds 0x16fdfe5dc, so the write lands here
```

That is the whole idea of this week in one picture. A pointer is an address. Whoever holds the address can reach the real thing.

---

## Your Turn

Do these in order. Build with `make` after each one, and fix every warning before you move on. Keep every function body at eight lines or fewer. If a scene gets too long, make a new `static` scene function and call it from `main`.

1. **Easy.** In `main_copy`, change both healing amounts from `25` to `80`. Predict all four health numbers before you run it. Put them back to `25` afterward.

2. **Easy.** Add a function `void heal_hurt(Hero *hero, int points)` that takes health away and never lets it go below zero. Declare it in `heal.h` with a Doxygen comment and define it in `heal.c`. Add a new scene function `main_hurt` to `main.c` that makes a hero with 30 health, hurts them by 50, and shows them.

3. **Medium.** Break it on purpose, twice, and read the errors.
   - In `main_copy`, change `heal_real(&hero, 25);` to `heal_real(hero, 25);` and run `make`. What does the compiler tell you to do? Put the `&` back.
   - In `heal_show`, add the line `hero->health = 0;` as the first line of the body and run `make`. Which word in the signature made this an error? Take the line out.

4. **Medium.** Write `void heal_swap(int *a, int *b)` that exchanges two `int` values. You will need one extra local variable to hold a value for a moment. In a new scene, make two heroes, show them, call `heal_swap(&first.health, &second.health);` and show them again.

5. **Medium.** Write `int heal_give(Hero *from, Hero *to)` that moves one potion from one hero's bag to the other's. It must return 0 and change nothing if either pointer is `NULL` or if `from` has no potions. Otherwise it returns 1. Test all three cases in a new scene.

6. **Game.** The engine's `door_nearest` finds the nearest door and hands back its index. Write the same shape for your squad: `Hero *heal_weakest(Hero squad[], int count)` returns a **pointer** to the hero with the lowest health, or `NULL` if `count` is zero. Then, in a new scene, heal only the weakest hero of the squad by 50, by passing the returned pointer straight to `heal_real`. Check for `NULL` before you use it.

7. **Hard.** Crash it on purpose and find the crash in LLDB. Change `heal_real(&hero, 25);` in `main_copy` to `heal_real(NULL, 25);`. Build with `cc -g -std=c17 -Wall -Wextra main.c heal.c -o heal`, run `lldb ./heal`, and type `run`. Write down the stop reason, the file and line, and what `frame variable` and `bt` print. Then fix `heal_real` itself so that it does nothing when it is given `NULL`, put the call back to `&hero`, and remove `heal` and `heal.dSYM`.

---

## Review

1. What is an address? What is a pointer?
2. What does `&` do? What does `*` do when it stands in front of a pointer?
3. The `*` sign has three jobs in C. Name them, with an example of each.
4. Why did `heal_copy` fail to heal the caller's hero? What exactly was copied?
5. `heal_real` is also given a copy of its argument. Why does it work?
6. What does `hero->health` mean, written out the long way? When do you use `.` and when `->`?
7. What does `const` promise in `void heal_show(const Hero *hero)`? Who checks the promise?
8. What arrives in a function when you pass it an array? Why must you pass a count as well?
9. Write `squad[2]` using a `*` and no square brackets. By how many bytes does `squad + 1` move the address, and why?
10. What is `NULL`? What happens on a Mac when a program follows a `NULL` pointer, and which LLDB command shows you which call led to it?

The answers are at the end of the book.

---

## Key Takeaways

1. Every variable lives at an address. `&` gives you the address of a variable, and `%p` prints one.
2. Addresses change from run to run. Never compare yours with the book's. Compare them with each other.
3. A pointer is a variable that holds an address. `int *ptr` reads as "`ptr` is a pointer to an `int`."
4. `*ptr` follows the pointer. It is the thing pointed at, not a copy of it, so writing to `*ptr` changes the real variable.
5. A call always copies its arguments. Pass a value and the function gets its own copy. Pass an address and the function gets a way to reach your variable.
6. `hero->health` is `(*hero).health`. Use a dot on a struct and an arrow on a pointer to a struct.
7. `const Hero *hero` means "I only look." No `const` means "I may change it." The signature is a contract, and the compiler enforces it.
8. An array passed to a function arrives as a pointer to its first item, so the count must be passed with it. `a[i]` is `*(a + i)`, and `&a[i]` is `a + i`.
9. Adding 1 to a pointer moves it on by one whole item, not by one byte.
10. `NULL` is the pointer to nothing. Check for it before you follow a pointer that may be `NULL`. Following it crashes the program, and LLDB shows you the line and the caller.
11. A function can hand back more than one answer through out parameters: the caller passes addresses, and the function writes through them.
12. Almost every function in the engine takes a pointer, for the two reasons you saw this week: to change the real thing, and to avoid copying a big struct.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Address** | The number that says where a byte, or a variable, is in memory. |
| **Address-of operator** | The `&` sign in front of a variable. It gives the variable's address. |
| **Arrow operator** | The `->` sign. `hero->health` follows a pointer to a struct and picks a field. It means `(*hero).health`. |
| **By pointer** | Passing the address of a variable to a function, so the function can reach the real variable. |
| **Byte** | One small box of memory. An `int` takes four of them on a Mac. |
| **Cast** | A type in round brackets in front of a value, such as `(void *)ptr`. It says "treat this value as that type." |
| **Clamp** | To keep a number inside a limit, such as never above 100. |
| **`const`** | A word in front of a type that promises the value will only be read. The compiler checks it. |
| **Crash** | A program being stopped by the system in the middle of its work because it did something it may not do. |
| **Dereferencing** | Following a pointer to the thing it points at, by writing `*` in front of it. |
| **Field** | One named value inside a struct, such as `health`. |
| **Hexadecimal (hex)** | A way of writing numbers with sixteen digits, `0`-`9` and `a`-`f`. Addresses are printed in hex, with `0x` in front. |
| **Memory** | The long row of bytes where a running program keeps its variables. |
| **`NULL`** | The pointer value that means "points at nothing." It is the address zero. |
| **Out parameter** | A pointer parameter that a function uses to hand a result back to its caller. |
| **Pass by value** | Passing a copy of a value to a function. The function cannot change the caller's variable. |
| **`%p`** | The `printf` placeholder that prints an address. |
| **Pointer** | A variable that holds an address. |
| **Pointer arithmetic** | Adding a whole number to a pointer. The pointer moves on by that many whole items. |
| **Points at** | What we say of a pointer and the variable whose address it holds. |
| **Segmentation fault** | The crash that happens when a program touches memory that is not its own, such as address zero. |
| **`static`** | In front of a function: private to the file it is written in. |
| **Struct** | A type that groups several values under one name. |
| **`void *`** | The type "a pointer to something, without saying what." `%p` expects one. |
| **Watchpoint** | An LLDB mark that stops the program when a chosen variable changes. |

---

Next: [Week 8a — Every Line and Every Step in LLDB](WEEK008a.md).
