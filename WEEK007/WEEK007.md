# Week 7: Keeping Things Together: Structs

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

- Say why values that describe one thing belong in one **struct**
- Define a struct with `typedef struct Name { ... } Name;` and say what each piece is for
- Make a struct, fill it with a **designated initializer**, and reach its fields with the **dot** `.`
- Put one struct inside another, and reach the inner fields with two dots
- Pass a struct to a function, hand a changed copy back, and say why the original did not change
- Make an **array of structs** and loop over it
- Use `sizeof` to see how many bytes a struct takes, and explain where the extra **padding** bytes come from
- Read the real structs of the finished game: `Door`, `Drone`, `Item`, `Player` and `Game`

This week belongs to **Chapter 7: Structs** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 6

Last week you met the **array**: many values of the **same type**, side by side in memory, under one name.

```c
int scores[5] = { 90, 72, 85, 60, 100 };
```

You reach one value with its **index** in square brackets. The first index is `0`, not `1`.

| You write | You get |
| --------- | ------- |
| `scores[0]` | The first value, `90` |
| `scores[4]` | The last value, `100` |
| `scores[i]` | The value at whatever index `i` holds |

And a `for` loop visits every value in turn:

```c
for (int i = 0; i < 5; i++) {
    total = total + scores[i];
}
```

An array answers the question "how do I keep **many of the same thing**?" This week answers a different question: "how do I keep the **different things** that describe **one** thing?"

---

## Part 1: Why Group Values

### One hero is several values

Think about a hero in a game. To describe the hero you need:

- Where the hero stands (three numbers: `x`, `y` and `z`)
- How much health the hero has left
- The hero's score
- A letter that names the hero

That is six values, of three different types (`float`, `int` and `char`). With what you know so far, you would write six variables:

```c
float hero_x = 3.0f;
float hero_y = 0.0f;
float hero_z = 5.0f;
int hero_health = 100;
int hero_score = 0;
char hero_rank = 'A';
```

It works for one hero. Now try to print the hero with a function. The function needs all six:

```c
void hero_show(char rank, float x, float y, float z, int health, int score);
```

Six parameters. Every call must pass six arguments, in the right order. In Week 3 you saw how easy it is to swap two `int` arguments without the compiler noticing. Here there are plenty of chances.

### It gets worse with three heroes

A squad has three heroes. You know arrays now, so you might try one array for each kind of value:

```c
float squad_x[3];
float squad_y[3];
float squad_z[3];
int squad_health[3];
int squad_score[3];
char squad_rank[3];
```

Six arrays. Hero number 1 is spread across all six: `squad_x[1]`, `squad_y[1]`, `squad_z[1]` and so on. Nothing in the code says those six belong together. Only you know, and only for as long as you remember.

```
   squad_x       squad_health     squad_score     squad_rank
   +------+      +------+         +------+        +-----+
   |  4.0 |      |   75 |         |   20 |        | 'A' |   <-- hero 0 is this ROW,
   +------+      +------+         +------+        +-----+       spread over many arrays
   |  0.0 |      |    0 |         |    0 |        | 'B' |
   +------+      +------+         +------+        +-----+
   | -4.0 |      |  100 |         |   50 |        | 'C' |
   +------+      +------+         +------+        +-----+
```

Three things go wrong with this:

| Problem | What happens |
| ------- | ------------ |
| The pieces of one hero are far apart | To read one hero you must look in six places |
| Nothing ties them together | Sort one array and forget another, and every hero gets someone else's health |
| Every function needs every piece | Six parameters to show a hero, and one more each time you add a detail |

### What is a struct?

A **struct** is a type that **you** make, which groups several values into one. The word is short for "structure". Each value inside a struct is called a **field**, and each field has its own name and its own type.

Think of a character sheet in a tabletop game. One sheet, one hero. Every detail about that hero is written on the same sheet, each in its own labeled box:

```
   +--------------------------------------+
   |  HERO SHEET                          |
   |                                      |
   |  position   x: 3.0  y: 0.0  z: 5.0   |
   |  health     100                      |
   |  score      0                        |
   |  rank       A                        |
   +--------------------------------------+
```

When you hand the sheet to someone, they get everything at once. You cannot lose the health and keep the score, because they are on the same piece of paper. A struct is that sheet.

| Character sheet | Struct |
| --------------- | ------ |
| The blank form | The struct **type**: what boxes a sheet has |
| One filled-in sheet | One struct **variable**: a hero with real values |
| A labeled box on the sheet | A **field** |
| A stack of sheets | An **array of structs** |

### Array or struct?

Both hold several values under one name. They solve different problems.

| | Array | Struct |
| --- | --- | --- |
| Holds | Many values of the **same** type | Values of **different** types |
| You reach one part with | A number: `scores[2]` | A name: `hero.health` |
| The parts mean | The same thing, many times | Different things about one thing |
| Good for | A list: scores, enemies, doors | One thing: a hero, a door, a player |

They are not rivals. The best trick of all is to use them together: a struct for one hero, and an array of those structs for the squad. You will do that in Part 6.

---

## Part 2: Defining a Struct

### The shape of a definition

Here is the struct for one place in the 3D world, from this week's header:

```c
/** @brief One place in the 3D world. */
typedef struct Vec3 {
    float x;  // How far left or right, in meters.
    float y;  // How far up or down, in meters.
    float z;  // How far forward or back, in meters.
} Vec3;
```

Read it piece by piece.

```
     the word       the word      the tag
     "typedef"      "struct"      (first name)
         |             |             |
         v             v             v
      typedef        struct        Vec3 {
          float x;                           <-- field 1
          float y;                           <-- field 2
          float z;                           <-- field 3
      } Vec3;
          ^  ^
          |  |
          |  the semicolon that ends the definition
          the type name you will use from now on
```

| Piece | What it is |
| ----- | ---------- |
| `struct` | The word that says "a group of fields follows" |
| `Vec3` (after `struct`) | The struct's **tag**: its name in the long form `struct Vec3` |
| `{ ... }` | The list of fields, one per line |
| `float x;` | One field: a type, a name and a semicolon, exactly like a variable |
| `Vec3` (after `}`) | The short type name that `typedef` creates |
| `;` | The end of the whole definition |

A definition like this does **not** make a `Vec3`. It makes no variable and holds no numbers. It describes a new **type**, the way the word `int` describes a type. It is the blank form, not a filled-in sheet.

### What is a field?

A **field** is one named value inside a struct. People also call it a **member**. Inside the braces, a field is written exactly like a variable declaration: a type, then a name, then a semicolon.

The fields of one struct do not have to be the same type. Here is the hero:

```c
/** @brief One hero of the squad. */
typedef struct Hero {
    Vec3 position;  // Where the hero stands, in world space.
    int health;     // Health points, from HERO_HEALTH_MAX down to zero.
    int score;      // Points earned so far.
    char rank;      // One letter that names the hero, such as 'A'.
} Hero;
```

Four fields and three different types. (The first field is itself a `Vec3`. Part 4 is about that.)

### What is `typedef`, and why does this book use it?

Without `typedef`, the definition would look like this:

```c
struct Hero {
    Vec3 position;
    int health;
    int score;
    char rank;
};
```

That is legal C. But then the type's name is two words, `struct Hero`, and you must write both words every time:

```c
struct Hero hero;
struct Hero hero_hurt(struct Hero hero, int damage);
```

**`typedef`** gives a type a second, shorter name. The line `typedef struct Hero { ... } Hero;` does two jobs at once:

1. It defines the struct with the tag `Hero`.
2. It says "from now on, the single word `Hero` means `struct Hero`."

So you can write:

```c
Hero hero;
Hero hero_hurt(Hero hero, int damage);
```

| Without `typedef` | With `typedef` |
| ----------------- | -------------- |
| `struct Hero hero;` | `Hero hero;` |
| `struct Hero squad[3];` | `Hero squad[3];` |
| `struct Hero hero_make(char rank, float x, float z);` | `Hero hero_make(char rank, float x, float z);` |

The book uses `typedef` on every struct for one reason: the code is shorter and easier to read, and a type you made looks just like a built-in one. `Hero` sits in a line of code the same way `int` does.

What happens if you leave `typedef` out but still write the short name? Here is the real error, with the header changed to plain `struct Hero { ... };`:

```
./hero.h:43:1: error: must use 'struct' tag to refer to type 'Hero'
   43 | Hero hero_make(char rank, float x, float z);
      | ^
      | struct 
```

The compiler knows a `struct Hero` exists. It is telling you that the one-word name `Hero` was never created.

> **Look deeper:** the tag and the typedef name are the same word, `Hero`, on purpose. C keeps tags and type names in two separate lists, so they never clash. Using one word for both means there is only one name to remember. Every struct in the finished game is written this way.

### The semicolon after the brace

A function body ends with `}` and nothing else. A struct definition ends with `};` or `} Name;`. The semicolon is required.

Here is the real error when the semicolon after `} Hero` is deleted:

```
./hero.h:34:2: error: expected ';' after struct
   34 | } Hero
      |  ^
```

It is followed by a long list of other errors, because the compiler is now confused about everything that comes after. That is a useful habit to learn: **fix the first error first.** The rest often vanish with it.

### How this book names and writes structs

| Rule | Example |
| ---- | ------- |
| A struct's name starts with a capital letter | `Hero`, `Vec3`, `Door`, `Game` |
| Field names are small letters, in snake_case | `health`, `along_x`, `door_count` |
| A struct lives in the **header** | `hero.h` |
| A `/** @brief ... */` comment sits above the struct | `/** @brief One hero of the squad. */` |
| Every field has a comment after it | `int health;  // Health points, ...` |

Why the header? Because every file that makes a `Hero`, or reads one of its fields, must know what a `Hero` looks like. `main.c` needs it, and `hero.c` needs it. They both get it by `#include "hero.h"`.

This is also why the include guard from Week 3 matters. A function may be declared many times, but a struct may be defined only **once** in a file. If `hero.h` were pasted into a file twice with no guard, the second copy of `typedef struct Hero` would be an error.

The comment after a field starts with `//`. Everything from `//` to the end of the line is a comment. You met `/* ... */` comments already. `//` is the short form for a comment that fits on the rest of one line.

---

## Part 3: Making One and Using the Dot

### Declaring a struct variable

Once the type exists, you make a variable of that type the same way you make an `int`:

```c
Hero hero;
```

Type first, then a name. This line makes one real hero in memory, with room for all its fields.

> **Watch out:** like any local variable, a struct that you declare but do not fill holds **junk**. In Week 7a you will see it on your screen: a hero with a health such as `93356416` before any value has been stored. Always fill a struct before you read it.

### The dot operator

The **dot operator** is a full stop between a struct variable and a field name. It means "the field called this, inside that struct."

```c
hero.health = 100;
```

Read it as "hero's health becomes 100". The dot is like the `'s` in English.

```
   hero.health
    |     |
    |     the field you want
    which struct to look in
```

Anything you can do with a plain variable, you can do with `struct.field`:

| You want to | You write |
| ----------- | --------- |
| Store a value | `hero.health = 100;` |
| Read a value | `int left = hero.health;` |
| Do math | `hero.health = hero.health - 25;` |
| Test it | `if (hero.health > 0) { ... }` |
| Print it | `printf("%d\n", hero.health);` |

`hero.health` is an `int`, because the field `health` was declared as an `int`. `hero.rank` is a `char`. Each field keeps its own type.

### What if the field does not exist?

The compiler checks every dot against the struct's definition. Here is the real error for a field that was never declared:

```
main.c:22:10: error: no member named 'armor' in 'struct Hero'
   22 |     hero.armor = 5;
      |     ~~~~ ^
```

"No member named `armor`." (Remember that **member** is another word for field.) The fix is to check the spelling, or to add the field to the struct in the header.

### Filling a struct one field at a time

You can fill a struct with one line per field:

```c
Hero hero;
hero.position.x = 3.0f;
hero.position.y = 0.0f;
hero.position.z = 5.0f;
hero.health = 100;
hero.score = 0;
hero.rank = 'A';
```

It works, but it is seven lines, and it is easy to forget one field and leave junk in it.

### Filling a struct all at once

To **initialize** a variable is to give it its first value on the line that makes it. You can initialize a whole struct with a list in braces.

There are two ways to write the list. The first is by **position**: the values go into the fields in the order the fields were declared.

```c
Vec3 place = { 3.0f, 0.0f, 5.0f };
```

`3.0f` goes to `x`, `0.0f` to `y` and `5.0f` to `z`. It is short, but you must know the order of the fields by heart, and nothing warns you if you get two of them the wrong way round.

The second way is a **designated initializer**. You name each field with a dot in front, so the order no longer matters:

```c
Vec3 place = { .x = 3.0f, .y = 0.0f, .z = 5.0f };
```

Read `.x = 3.0f` as "the field `x` starts as `3.0f`".

| | By position | Designated |
| --- | --- | --- |
| You write | `{ 3.0f, 0.0f, 5.0f }` | `{ .x = 3.0f, .y = 0.0f, .z = 5.0f }` |
| Which value goes where | Decided by the order | Decided by the name |
| If someone reorders the fields in the header | Your values go to the wrong fields, silently | Nothing breaks |
| A reader can tell what each value is | Only by looking up the struct | Yes, at a glance |

This book uses designated initializers for any struct whose fields mean different things. Here is how this week's code makes a hero:

```c
Hero hero = {
    .position = { .x = x, .y = 0.0f, .z = z },
    .health = HERO_HEALTH_MAX,
    .score = 0,
    .rank = rank,
};
```

Each field is named. The value for `position` is another list in braces, because `position` is itself a struct. The comma after the last line is allowed, and it makes adding a line later a little easier.

> **Look deeper:** a field you leave out of an initializer list is set to **zero**. So `Hero hero = { .health = 100 };` gives a hero with 100 health, a score of `0`, a position of `(0, 0, 0)` and a rank of zero. That is very different from `Hero hero;` with no list at all, which leaves **every** field as junk.

### Copying a struct with `=`

You can copy a whole struct with one `=`:

```c
Hero twin = hero;
```

Every field of `hero` is copied into `twin`. After this line there are two separate heroes that happen to hold the same values. Change `twin.health`, and `hero.health` stays as it was.

```
   hero                           twin
   +--------------------+         +--------------------+
   | position (3, 0, 5) |  copy   | position (3, 0, 5) |
   | health   100       | ------> | health   100       |
   | score    0         |         | score    0         |
   | rank     'A'       |         | rank     'A'       |
   +--------------------+         +--------------------+
   two separate sheets with the same writing on them
```

Hold on to this picture. It explains everything about functions in Part 5.

### You cannot compare structs with `==`

You might expect `==` to work on structs too. It does not. Here is the real error:

```
main.c:39:18: error: invalid operands to binary expression ('Hero' (aka 'struct Hero') and 'Hero')
   39 |     if (squad[0] == squad[1]) {
      |         ~~~~~~~~ ^  ~~~~~~~~
```

C will copy a struct for you, but it will not compare two of them. You compare the fields you care about, one at a time: `if (a.health == b.health)`.

The words `'Hero' (aka 'struct Hero')` in that message are the compiler showing you both names of the type. "aka" means "also known as". That is your `typedef` at work.

---

## Part 4: Structs Inside Structs

### A field can be a struct

A field can have any type that already exists. `Vec3` is a type. So a field can be a `Vec3`:

```c
typedef struct Hero {
    Vec3 position;  // Where the hero stands, in world space.
    int health;     // Health points, from HERO_HEALTH_MAX down to zero.
    int score;      // Points earned so far.
    char rank;      // One letter that names the hero, such as 'A'.
} Hero;
```

A struct inside another struct is a **nested struct**. The hero does not have three loose numbers for its place. It has one `position`, and the `position` has the three numbers.

```
   +-- Hero -------------------------------+
   |                                       |
   |  position  +-- Vec3 ---------------+  |
   |            |  x      3.0           |  |
   |            |  y      0.0           |  |
   |            |  z      5.0           |  |
   |            +-----------------------+  |
   |  health    100                        |
   |  score     0                          |
   |  rank      'A'                        |
   +---------------------------------------+
```

> **Watch out:** `Vec3` must be defined **above** `Hero` in the header. The compiler reads from top to bottom. When it reaches the field `Vec3 position;` it must already know what a `Vec3` is, and how big it is.

### Two dots

To reach a field of the inner struct, use the dot twice:

```c
hero.position.x = 3.0f;
```

Read it from left to right, one dot at a time:

```
   hero            the whole hero                       type: Hero
   hero.position   the position inside the hero         type: Vec3
   hero.position.x the x inside that position           type: float
```

| Expression | Its type | What it is |
| ---------- | -------- | ---------- |
| `hero` | `Hero` | The whole hero |
| `hero.position` | `Vec3` | The hero's place: all three numbers |
| `hero.position.x` | `float` | One number |
| `hero.health` | `int` | One number |

Because `hero.position` is a whole `Vec3`, you can use it as one. You can copy it, or pass it to a function that takes a `Vec3`:

```c
Vec3 where = hero.position;
```

### Why bother nesting?

You could have written `float x; float y; float z;` straight into `Hero`. Nesting is better for three reasons:

| Reason | What it means |
| ------ | ------------- |
| The idea has a name | "A place in the world" is a `Vec3`, wherever it shows up |
| It can be reused | A hero has a place. So does an enemy, a door and a coin. One `Vec3` type serves them all. |
| Functions can work on just that part | A function that moves a place takes a `Vec3`. It does not need to know about heroes. |

### The same idea in the game

The game uses a library called raylib to draw. raylib has its own struct for a place in 3D. Here it is, copied from raylib's header:

```c
typedef struct Vector3 {
    float x;                // Vector x component
    float y;                // Vector y component
    float z;                // Vector z component
} Vector3;
```

It is this week's `Vec3` with a longer name: three `float` fields called `x`, `y` and `z`. And here is the player of the finished game, from `engine/player.h`:

```c
/** @brief The player walking the level. */
typedef struct Player {
    Vector3 position;  // Where the player stands; the eye height is on Y.
    float yaw;         // The way the player faces left and right, in radians.
    float pitch;       // The way the player looks up and down, in radians.
} Player;
```

A `Vector3` inside a `Player`, exactly as your `Vec3` sits inside your `Hero`. When the game needs to know how far along X the player is, it reads `position.x` from the player. You can already read that.

---

## Part 5: Structs and Functions

### One parameter for a whole hero

Remember the function from Part 1 that needed six parameters to show one hero? With a struct, it needs one:

```c
void hero_show(Hero hero);
```

And the call is as short as it can be:

```c
hero_show(hero);
```

The whole hero travels as a single argument. Add a seventh detail to the struct next month, and this declaration and every call to it stay exactly as they are.

### A function gets a copy

In Week 3 you learned that at the moment of a call, each argument is **copied** into its parameter. That rule does not change for structs. The whole struct is copied, field by field, into the parameter. Passing something by copying it is called passing **by value**.

It is the same copy you saw with `Hero twin = hero;` in Part 3.

```
   main_solo                              hero_hurt
   +--------------------+                 +--------------------+
   | hero               |   the call      | hero  (parameter)  |
   |   position (3,0,5) |   copies the    |   position (3,0,5) |
   |   health   100     | --------------> |   health   100     |
   |   score    0       |   whole struct  |   score    0       |
   |   rank     'A'     |                 |   rank     'A'     |
   +--------------------+                 +--------------------+
   the original                           a separate copy
```

Both are called `hero`, but they are two different boxes in two different functions. Scope, from Week 3, keeps them apart.

So what happens when the function changes its parameter?

```c
Hero hero_hurt(Hero hero, int damage)
{
    hero.health = hero.health - damage;
    if (hero.health < 0) {
        hero.health = 0;
    }
    return hero;
}
```

The line `hero.health = hero.health - damage;` changes the **copy**. The original, back in the caller, still has every field it had before.

```
   main_solo                              hero_hurt
   +--------------------+                 +--------------------+
   | hero               |                 | hero  (parameter)  |
   |   health   100     |   untouched     |   health   75      |  <-- only the copy
   +--------------------+                 +--------------------+      changed
```

### Handing the changed copy back

A function can **return** a struct, just as it can return an `int`. The return type is the struct's name:

```c
Hero hero_hurt(Hero hero, int damage);
```

"Takes a `Hero` and an `int`, hands back a `Hero`." The `return hero;` line at the end of the body sends the changed copy back to the caller.

The caller then decides what to do with it. To make the change stick, store the returned hero over the old one:

```c
hero = hero_hurt(hero, 25);
```

Read that line from right to left:

```
   hero = hero_hurt(hero, 25);
     ^                |
     |                1. a COPY of hero goes in
     |                2. the function takes 25 health from the copy
     |                3. the function returns the changed copy
     |
     4. the changed copy is stored over the original
```

So the pattern for this week is always the same three beats: **copy in, change the copy, copy back.**

### What if you forget to store the result?

Then the changed copy is thrown away, and nothing happens to your hero. This week's program does it on purpose so that you can see it:

```c
hero_show(hero);
hero_hurt(hero, 25);
hero_show(hero);
```

The two `hero_show` lines print exactly the same thing: `health 100` both times. The call in the middle hurt a copy, handed the hurt copy back, and nobody caught it.

> **Watch out:** the compiler does not warn you about this. A call whose answer is ignored is legal C. If a function seems to do nothing, check whether you stored what it returned.

### Is copying a problem?

Copying has a cost. A `Hero` is 24 bytes (you will measure that in Part 7). Every call to `hero_hurt` copies 24 bytes in, and copies 24 bytes back out. For a small struct that is nothing. For a very big one, it adds up.

There is another limit too. A function can return only **one** value. If you wanted one function to change a hero **and** an enemy, returning a copy would not be enough.

Both problems have the same answer, and it is next week's topic. Instead of handing a function a copy of the hero, you can tell it **where the real hero lives** in memory, and let it change the real one. That is a **pointer**. The finished game does it everywhere: in `game_start(&game)`, the `&` means "here is where my `game` lives". This week, everything is a copy. Next week, you learn to reach the original.

| | This week: by value | Next week: with a pointer |
| --- | --- | --- |
| The function gets | A copy of the struct | The place where the real struct lives |
| A change inside the function | Changes the copy only | Changes the real one |
| To keep the change | Return the copy and store it | Nothing more to do |
| You call it like | `hero = hero_hurt(hero, 25);` | `hero_hurt(&hero, 25);` |

### The compiler checks struct arguments too

A `Hero` is a real type, so the compiler will not let you pass something else where a `Hero` belongs. Here is the real error when the two arguments of `hero_hurt` are swapped:

```
main.c:23:15: error: passing 'int' to parameter of incompatible type 'Hero' (aka 'struct Hero')
   23 |     hero_hurt(25, hero);
      |               ^~
./hero.h:60:21: note: passing argument to parameter 'hero' here
   60 | Hero hero_hurt(Hero hero, int damage);
      |                     ^
```

Compare this with Week 3, where swapping two `int` arguments went unnoticed. A struct argument cannot be mixed up with a number. That is one more gift of grouping values into a type of their own.

### Making a struct in a function

A function can also build a brand-new struct and return it. This week's `hero_make` does that:

```c
Hero hero_make(char rank, float x, float z)
{
    Hero hero = {
        .position = { .x = x, .y = 0.0f, .z = z },
        .health = HERO_HEALTH_MAX,
        .score = 0,
        .rank = rank,
    };
    return hero;
}
```

It takes the three things that differ from hero to hero, fills in the rest (full health, no score, standing on the floor), and hands the finished hero back. The rule "a new hero starts with `HERO_HEALTH_MAX` health" is written in one place. Every hero in the program is made by this function, so every hero obeys it.

---

## Part 6: Arrays of Structs

### A squad is an array of heroes

In Week 6 you made an array of `int`. An array can hold any type, and `Hero` is a type. So:

```c
Hero squad[3];
```

"An array called `squad` of three `Hero` values." Each element is a complete hero, with its own position, health, score and rank.

```
            +------------------+------------------+------------------+
   squad    | squad[0]         | squad[1]         | squad[2]         |
            |                  |                  |                  |
            | position (4,0,3) | position (0,0,2) | position(-4,0,6) |
            | health   75      | health   0       | health   100     |
            | score    20      | score    0       | score    50      |
            | rank     'A'     | rank     'B'     | rank     'C'     |
            +------------------+------------------+------------------+
```

Compare this with the six separate arrays in Part 1. The data is the same. But now hero 1 is **one element**, and everything about that hero is in one place.

### Index first, then dot

To reach one field of one hero, pick the hero with an index, then pick the field with a dot:

```c
squad[1].health = 0;
```

Read it left to right:

```
   squad              the whole array                    type: Hero[3]
   squad[1]           the second hero                    type: Hero
   squad[1].health    the health of the second hero      type: int
   squad[1].position.x   the x of the place of the second hero   type: float
```

Because `squad[1]` is a whole `Hero`, it works anywhere a `Hero` works. You can pass it to a function, and you can store a returned hero into it:

```c
hero_show(squad[1]);
squad[1] = hero_hurt(squad[1], 120);
```

The second line is the same three beats as before: a copy of `squad[1]` goes in, the hurt copy comes back, and it is stored over `squad[1]`.

### Filling an array of structs

Like any array, it can be filled with a list in braces. Each item in the list is one hero:

```c
Hero squad[HERO_SQUAD] = { leader, hero_make('B', 0.0f, 2.0f), hero_make('C', -4.0f, 6.0f) };
```

The first item is a hero that already exists, so it is copied in. The other two are made on the spot by `hero_make`. `HERO_SQUAD` is a constant from the header, worth `3`.

### Looping over a squad

This is where the two ideas of Week 6 and Week 7 click together. A loop walks the array. The dot reads a field of each element:

```c
int total = 0;
for (int i = 0; i < count; i++) {
    total = total + squad[i].score;
}
```

Each time around, `squad[i]` is a different hero, and `.score` picks out that hero's score.

| Pass | `i` | `squad[i].score` | `total` after |
| ---- | --- | ---------------- | ------------- |
| 1 | 0 | 20 | 20 |
| 2 | 1 | 0 | 20 |
| 3 | 2 | 50 | 70 |

Almost every job in a game has this shape: **for each thing in the array, look at or change one of its fields.** For each drone, move it. For each door, slide it. For each item, check whether the player is standing on it.

### Passing an array of structs to a function

A function that works on a whole squad takes the array and the number of heroes in it:

```c
int hero_squad_score(const Hero squad[], int count);
```

| Piece | Meaning |
| ----- | ------- |
| `Hero squad[]` | An array of heroes. The empty `[]` means "of any length". |
| `const` | A promise that this function only reads the heroes and never changes them |
| `int count` | How many heroes there are. The function cannot find that out from the array itself, so the caller must say. |

> **Watch out:** here is the one place this week where the "it gets a copy" rule does **not** apply. A single struct is copied when you pass it. An **array** is not. A function that is given an array works on the caller's own array, so a change it makes to `squad[1]` is a change to the real `squad[1]`. Next week you will see exactly why. This week's squad functions only read, and the word `const` makes the compiler hold them to that.

### The count that travels with the array

An array has a fixed size, but a game does not always use every slot. So an array of structs nearly always has an `int` next to it that says how many slots are in use. You will see this pattern again and again in the finished game:

```c
Door doors[DOOR_MAX];     // The sliding doors in the doorways.
int door_count;           // How many doors are in use.
```

Room for `DOOR_MAX` doors, and a count of how many are really there. Every loop over the doors runs from `0` to `door_count`, not to `DOOR_MAX`.

---

## Part 7: How a Struct Sits in Memory

### What is `sizeof`?

**`sizeof`** tells you how many **bytes** of memory a type or a variable takes. A **byte** is the basic unit of memory: one small box that holds a number from 0 to 255.

```c
sizeof(int)     /* how many bytes one int takes  */
sizeof(Hero)    /* how many bytes one Hero takes */
```

`sizeof` is worked out by the compiler while it builds your program. It hands back a whole number. To print that number, use the placeholder `%zu`:

```c
printf("A Hero takes %zu bytes\n", sizeof(Hero));
```

> **Watch out:** the placeholder for a size is `%zu`, not `%d`. The number `sizeof` gives is not an `int`. It is a bigger kind of whole number made for sizes, and `%zu` is the placeholder that matches it. If you use `%d`, the compiler warns you.

On a Mac with Apple silicon, the types you know have these sizes:

| Type | `sizeof` | Holds |
| ---- | -------- | ----- |
| `char` | 1 byte | One letter |
| `int` | 4 bytes | A whole number |
| `float` | 4 bytes | A number with a fraction |

### The fields sit side by side, in order

A struct is stored as its fields, one after another, in the order you declared them. A `Vec3` is three `float` values in a row:

```
   byte:   0         4         8        12
           +---------+---------+---------+
   Vec3    |    x    |    y    |    z    |
           +---------+---------+---------+
            4 bytes   4 bytes   4 bytes       total: 12 bytes
```

Three times 4 is 12. This week's program prints exactly that:

```
A Vec3 takes 12 bytes
```

### The hero, and a surprise

Now add up the fields of a `Hero` by hand:

| Field | Type | Bytes |
| ----- | ---- | ----- |
| `position` | `Vec3` | 12 |
| `health` | `int` | 4 |
| `score` | `int` | 4 |
| `rank` | `char` | 1 |
| | **Sum** | **21** |

> **Stop and predict:** the fields add up to 21 bytes. What will `sizeof(Hero)` say?

```
A Hero takes 24 bytes
```

Twenty-four, not twenty-one. Three bytes more than the fields need. Here is where everything sits:

```
   byte:   0         4         8        12        16        20  21       24
           +---------+---------+---------+---------+---------+---+--------+
   Hero    | pos.x   | pos.y   | pos.z   | health  | score   |rnk| unused |
           +---------+---------+---------+---------+---------+---+--------+
            <------- position ---------->  4 bytes   4 bytes   1   3 bytes
                     12 bytes
```

| Field | Starts at byte | Takes |
| ----- | -------------- | ----- |
| `position` | 0 | 12 |
| `health` | 12 | 4 |
| `score` | 16 | 4 |
| `rank` | 20 | 1 |
| (unused) | 21 | 3 |

### What is padding?

Those three unused bytes are called **padding**. The compiler adds them. You did not ask for them, and no field lives in them.

Why? The computer reads an `int` or a `float` fastest when it starts at a byte number that is a multiple of 4: byte 0, 4, 8, 12 and so on. This rule is called **alignment**. To keep it true, the compiler does two things:

1. It may leave a gap **before** a field, so that the field starts on a good byte number.
2. It rounds the **whole struct** up to a multiple of 4, so that when structs sit one after another in an array, each one starts on a good byte number.

The `Hero` needs only the second kind. Its fields end at byte 21, and the next multiple of 4 is 24.

Think of egg boxes that each hold four eggs. If you have 21 eggs, you still need six boxes, and the last box has three empty places. You cannot buy a quarter of a box.

### Seeing why the rounding matters

In an array, the heroes sit one right after another. Because each `Hero` is a full 24 bytes, every hero in the squad starts on a multiple of 4:

```
   byte:   0                       24                      48                      72
           +-----------------------+-----------------------+-----------------------+
   squad   | squad[0]              | squad[1]              | squad[2]              |
           +-----------------------+-----------------------+-----------------------+
            24 bytes                24 bytes                24 bytes
```

And the size of the array is the size of one element times the number of elements. Three times 24:

```
A squad of 3 takes 72 bytes
```

If a `Hero` were 21 bytes, `squad[1]` would start at byte 21, and its `position.x` would not be on a multiple of 4. The padding prevents that.

### The order of the fields can change the size

Here are two structs with exactly the same three fields in a different order:

```c
typedef struct Loose {
    char a;
    int b;
    char c;
} Loose;

typedef struct Tight {
    int b;
    char a;
    char c;
} Tight;
```

The fields add up to 6 bytes either way. But when their sizes are printed with `sizeof`, `Loose` takes **12** bytes and `Tight` takes **8**.

```
   byte:   0   1          4          8   9         12
           +---+----------+----------+---+----------+
   Loose   | a |  unused  |    b     | c |  unused  |      12 bytes
           +---+----------+----------+---+----------+

   byte:   0          4   5   6       8
           +----------+---+---+-------+
   Tight   |    b     | a | c |unused |                    8 bytes
           +----------+---+---+-------+
```

In `Loose`, the `int` cannot start at byte 1, so three bytes are skipped to reach byte 4. Then three more are added at the end. In `Tight`, the two small fields share the space after the `int`.

> **Look deeper:** you do not need to chase every byte. A handy habit is enough: **put the big fields first and the small fields last.** Look at this week's `Hero`: the `Vec3`, then the two `int` fields, then the `char`. The padding you cannot see is one of the reasons the next rule exists: never guess the size of a struct. Ask `sizeof`.

---

## Part 8: The Structs of the Real Game

Everything you learned this week was chosen for one reason: the finished game is made of it. Open the `engine` folder and you will find a struct in almost every header. Here are five of them, copied exactly. Read each one with this week's eyes.

### `Item`: the smallest one

From `engine/item.h`:

```c
/** @brief One inventory piece waiting in a room. */
typedef struct Item {
    Vector3 pos;  // Where the piece floats, in world space.
    int taken;    // One once the player has collected it.
} Item;
```

| What you see | What you know about it |
| ------------ | ---------------------- |
| `typedef struct Item { ... } Item;` | The same shape as your `Hero`: a tag, fields, a short name |
| `/** @brief ... */` above it | The same kind of comment as above your structs |
| `Vector3 pos;` | A nested struct: a place, like your `Vec3 position` |
| `int taken;` | An `int` used as a yes or no: `1` for yes, `0` for no |
| The `//` comment on each field | The same rule as in `hero.h` |

An item is a place and a flag. That is all the game needs to know about a thing you can pick up.

### `Drone`: an enemy

From `engine/drone.h`:

```c
/** @brief One hunter drone flying the level. */
typedef struct Drone {
    Vector3 pos;  // Where the drone hovers, in world space.
    float spin;   // The rotor angle, in degrees, for drawing.
    int alive;    // One while the drone is still flying.
} Drone;
```

A place, an angle for the spinning rotors, and a flag. Your `hero_alive` function answers "does this hero have health left?" The game answers the same question for a drone by reading its `alive` field.

### `Door`

From `engine/door.h`:

```c
/** @brief One sliding door in a doorway. */
typedef struct Door {
    Vector3 center;  // The middle of the doorway, on the floor.
    int along_x;     // One if the door slides along X, else along Z.
    float open;      // Zero when shut, one when fully open.
    int target;      // One while opening, zero while closing.
} Door;
```

Four fields. Notice how much the comments carry. `float open;` alone would leave you guessing. "Zero when shut, one when fully open" tells you that `0.5` is a door that is halfway. This is why every field in this book has a comment.

### `Player`

From `engine/player.h`:

```c
/** @brief The player walking the level. */
typedef struct Player {
    Vector3 position;  // Where the player stands; the eye height is on Y.
    float yaw;         // The way the player faces left and right, in radians.
    float pitch;       // The way the player looks up and down, in radians.
} Player;
```

A place and two angles. You met this one in Part 4. It is the game's version of your `Hero`, with a `Vector3` for the place where yours has a `Vec3`.

### `Game`: one struct to hold them all

Now the big one, from `engine/game.h`:

```c
/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;            // Where the player is and the way they face.
    Door doors[DOOR_MAX];     // The sliding doors in the doorways.
    int door_count;           // How many doors are in use.
    Item items[ITEM_MAX];     // The inventory pieces to gather.
    int item_count;           // How many pieces are in use.
    Drone drones[DRONE_MAX];  // The hunter drones chasing the player.
    int drone_count;          // How many drones are in use.
    Weapon weapon;            // The shotgun's fire and flash timers.
    Blast blasts[BLAST_MAX];  // The fire blasts from destroyed drones.
    Model door_model;         // The textured sliding blast-door leaf.
    Model item_model;         // The textured inventory gear.
    Model exit_model;         // The textured exit pillar, tinted by state.
    Model drone;              // The textured hunter-drone body.
    Model rotor;              // The textured rotor, drawn on each motor.
    Model gun;                // The textured first-person shotgun.
    Sfx sfx;                  // The sound effects.
    int won;                  // One once the exit has been reached.
    int lost;                 // One once the player's health runs out.
    float health;             // The player's health, from HEALTH_MAX down.
    int score;                // Points earned for destroying drones.
    int god;                  // One once the GOD cheat makes the player safe.
    int cheat_len;            // How many letters of "GOD" have been typed.
    float step_walked;        // Distance walked since the last footstep sound.
} Game;
```

Twenty-three fields. It looks like a lot, but there is not one line in it that you cannot read. Sort the fields into the kinds you learned this week:

| Kind of field | Examples from `Game` | Where you learned it |
| ------------- | -------------------- | -------------------- |
| A plain value | `int score;` `float health;` `int won;` | Part 2 |
| A struct inside a struct | `Player player;` `Weapon weapon;` `Sfx sfx;` | Part 4 |
| An array of structs | `Door doors[DOOR_MAX];` `Item items[ITEM_MAX];` `Drone drones[DRONE_MAX];` | Part 6 |
| The count that goes with an array | `int door_count;` `int item_count;` `int drone_count;` | Part 6 |

(`Weapon`, `Blast` and `Sfx` are more of the game's own structs. `Model` is a raylib struct that holds a 3D shape. You will meet each of them in its own week.)

So the whole state of the game, every door, every drone, the player, the score, is **one struct made of structs and arrays of structs.**

```
   +-- Game -------------------------------------------------------------+
   |                                                                     |
   |  player   +-- Player --------------------+                          |
   |           | position +-- Vector3 -----+  |                          |
   |           |          | x    y    z    |  |                          |
   |           |          +----------------+  |                          |
   |           | yaw      pitch               |                          |
   |           +------------------------------+                          |
   |                                                                     |
   |  doors    +-- Door --+-- Door --+-- Door --+-- ... --+              |
   |           | doors[0] | doors[1] | doors[2] |         |  DOOR_MAX    |
   |           +----------+----------+----------+---------+              |
   |  door_count                                                         |
   |                                                                     |
   |  drones   +-- Drone -+-- Drone -+-- Drone -+-- ... --+              |
   |           | drones[0]| drones[1]| drones[2]|         |  DRONE_MAX   |
   |           +----------+----------+----------+---------+              |
   |  drone_count                                                        |
   |                                                                     |
   |  health   score   won   lost   ...                                  |
   +---------------------------------------------------------------------+
```

### Reading the game's fields with dots

Because `Game` is built from the pieces of this week, the dot and the index reach anything in it. If `game` is a `Game`:

| Expression | Read it as | Type |
| ---------- | ---------- | ---- |
| `game.score` | The game's score | `int` |
| `game.player` | The player | `Player` |
| `game.player.position` | The place where the player stands | `Vector3` |
| `game.player.position.x` | How far along X the player is | `float` |
| `game.drones[2]` | The third drone | `Drone` |
| `game.drones[2].alive` | Whether the third drone is still flying | `int` |
| `game.drones[2].pos.y` | How high the third drone hovers | `float` |
| `game.doors[0].open` | How far open the first door is | `float` |

Three dots and an index, and you can name any single number in the whole game.

### How big are they?

Here are the real sizes, printed with `sizeof` on a Mac with Apple silicon:

| Struct | `sizeof` | Why |
| ------ | -------- | --- |
| `Vector3` | 12 bytes | Three `float` fields |
| `Item` | 16 bytes | A `Vector3` (12) and an `int` (4) |
| `Drone` | 20 bytes | A `Vector3` (12), a `float` (4) and an `int` (4) |
| `Player` | 20 bytes | A `Vector3` (12) and two `float` fields (8) |
| `Door` | 24 bytes | A `Vector3` (12), an `int`, a `float` and an `int` (12) |
| `Game` | 1776 bytes | Everything above, plus the models and the sounds |

The array `doors` inside `Game` holds `DOOR_MAX`, which is 8, doors of 24 bytes each: 192 bytes. The same sum you did for your squad.

Now look at that last row and think back to Part 5. Passing a `Game` to a function **by value** would copy all 1776 bytes on every call, and every change would be made to a copy and lost. That is why the game's `main` looks like this:

```c
Game game;
game_start(&game);
game_run(&game);
game_stop(&game);
```

There is one `Game`, and the functions are told where it lives. That `&` is next week.

---

## Part 9: The Code of This Week

This week's program is called `hero`. It makes one hero, shows that a function works on a copy, changes the hero, builds a squad of three in an array, and prints the sizes of the structs. It is made of three C files and two build files.

| File | What is in it |
| ---- | ------------- |
| `hero.h` | The two structs, three constants, and the declarations of the `hero` functions |
| `hero.c` | The bodies of those functions |
| `main.c` | The start of the program, which makes the heroes and calls the functions |
| `Makefile` | The recipe that `make` follows to build the program |
| `build.sh` | A script that builds the same program without `make` |

Type each file into the `WEEK007` folder. Typing it yourself, instead of copying it, is how it sticks.

### `hero.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: hero.h
 * Desc: The Vec3 and Hero structs, and the list of hero functions that other
 *       files may call.
 * Created: 2026-12-30
 */

#ifndef HERO_H
#define HERO_H

/** How many heroes are in the squad. */
#define HERO_SQUAD 3
/** The health a hero starts with. */
#define HERO_HEALTH_MAX 100
/** How many points one coin is worth. */
#define HERO_COIN_POINTS 10

/** @brief One place in the 3D world. */
typedef struct Vec3 {
    float x;  // How far left or right, in meters.
    float y;  // How far up or down, in meters.
    float z;  // How far forward or back, in meters.
} Vec3;

/** @brief One hero of the squad. */
typedef struct Hero {
    Vec3 position;  // Where the hero stands, in world space.
    int health;     // Health points, from HERO_HEALTH_MAX down to zero.
    int score;      // Points earned so far.
    char rank;      // One letter that names the hero, such as 'A'.
} Hero;

/**
 * @brief Make a new hero standing on the floor with full health and no score.
 * @param rank The letter that names the hero.
 * @param x Where the hero stands, left or right.
 * @param z Where the hero stands, forward or back.
 * @return The new hero.
 */
Hero hero_make(char rank, float x, float z);

/**
 * @brief Move a copy of a hero across the floor and hand the copy back.
 * @param hero The hero to move.
 * @param dx How far to move along X, in meters.
 * @param dz How far to move along Z, in meters.
 * @return The moved hero.
 */
Hero hero_move(Hero hero, float dx, float dz);

/**
 * @brief Take health from a copy of a hero, never below zero.
 * @param hero The hero to hurt.
 * @param damage How many health points to take away.
 * @return The hurt hero.
 */
Hero hero_hurt(Hero hero, int damage);

/**
 * @brief Add the points for some coins to a copy of a hero.
 * @param hero The hero to reward.
 * @param coins How many coins the hero picked up.
 * @return The rewarded hero.
 */
Hero hero_reward(Hero hero, int coins);

/**
 * @brief Test whether a hero still has health left.
 * @param hero The hero to test.
 * @return One if the hero is alive, else zero.
 */
int hero_alive(Hero hero);

/**
 * @brief Print one line that shows every field of one hero.
 * @param hero The hero to show.
 * @return Nothing.
 */
void hero_show(Hero hero);

/**
 * @brief Print one line for every hero in a squad.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return Nothing.
 */
void hero_squad_show(const Hero squad[], int count);

/**
 * @brief Add up the score of every hero in a squad.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return The total score of the squad.
 */
int hero_squad_score(const Hero squad[], int count);

/**
 * @brief Count how many heroes in a squad are still alive.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return The number still alive.
 */
int hero_squad_alive(const Hero squad[], int count);

/**
 * @brief Print how many bytes a Vec3, a Hero and a whole squad take.
 * @return Nothing.
 */
void hero_sizes(void);

#endif /* HERO_H */
```

### Breaking Down the Code: `hero.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: hero.h
 * Desc: The Vec3 and Hero structs, and the list of hero functions that other
 *       files may call.
 * Created: 2026-12-30
 */

```

The file header. It is a comment, so the compiler skips it. It names the file and says what the file is for. This `Desc` is long, so it runs onto a second line.

```c
#ifndef HERO_H
#define HERO_H
```

The top of the include guard, from Week 3. This week it earns its keep. The header now holds two struct definitions, and a struct may be defined only once in a file. If `hero.h` were pasted in twice with no guard, the build would stop.

```c
/** How many heroes are in the squad. */
#define HERO_SQUAD 3
/** The health a hero starts with. */
#define HERO_HEALTH_MAX 100
/** How many points one coin is worth. */
#define HERO_COIN_POINTS 10
```

Three constants, each with a comment above it. `HERO_SQUAD` is the size of the squad array. `HERO_HEALTH_MAX` is the health of a new hero. `HERO_COIN_POINTS` turns coins into score. They live in the header so that both `hero.c` and `main.c` can use them. Without `HERO_SQUAD`, the number `3` would be typed in several places, and changing the squad size would mean hunting for every one.

```c
/** @brief One place in the 3D world. */
typedef struct Vec3 {
```

The comment says what the struct is. `typedef struct Vec3 {` begins the definition: the tag is `Vec3`, and the fields follow the brace. The brace sits on the same line as the name. (A function's brace goes on a line of its own. A struct's does not. That is this book's style.)

```c
    float x;  // How far left or right, in meters.
    float y;  // How far up or down, in meters.
    float z;  // How far forward or back, in meters.
```

The three fields. Each is a `float`, each has a name, and each has a comment that says what it means and what it is measured in. In this book `y` is the up direction, so a hero standing on the floor has a `y` of zero.

```c
} Vec3;
```

The closing brace ends the list of fields. `Vec3` is the short type name that `typedef` creates. The semicolon ends the definition. Leave the semicolon out and you get `expected ';' after struct`.

```c
/** @brief One hero of the squad. */
typedef struct Hero {
    Vec3 position;  // Where the hero stands, in world space.
```

The second struct. Its first field is a `Vec3`: a struct inside a struct. This line works only because `Vec3` is defined above it. Swap the two structs in the file, and the compiler reaches `Vec3 position;` before it knows what a `Vec3` is.

```c
    int health;     // Health points, from HERO_HEALTH_MAX down to zero.
    int score;      // Points earned so far.
    char rank;      // One letter that names the hero, such as 'A'.
} Hero;
```

Three more fields, and the end of the definition. The comment on `health` gives its range, not just its name. The `char` is last because it is the smallest field, which keeps the padding at the end, as you saw in Part 7. The comments line up in a column. The formatter, `clang-format`, does that for you.

```c
/**
 * @brief Make a new hero standing on the floor with full health and no score.
 * @param rank The letter that names the hero.
 * @param x Where the hero stands, left or right.
 * @param z Where the hero stands, forward or back.
 * @return The new hero.
 */
Hero hero_make(char rank, float x, float z);
```

The first declaration. Look at the return type: `Hero`. This function hands back a whole struct. It can only be declared **below** the struct, because the compiler must know what a `Hero` is first. There is no `y` parameter, because a new hero always stands on the floor.

```c
/**
 * @brief Move a copy of a hero across the floor and hand the copy back.
 * @param hero The hero to move.
 * @param dx How far to move along X, in meters.
 * @param dz How far to move along Z, in meters.
 * @return The moved hero.
 */
Hero hero_move(Hero hero, float dx, float dz);
```

Takes a `Hero`, hands back a `Hero`. The `@brief` says "a copy" in plain words, so nobody who reads the header expects the original to move. The `d` in `dx` and `dz` is short for "difference": how much to change by.

```c
/**
 * @brief Take health from a copy of a hero, never below zero.
 * @param hero The hero to hurt.
 * @param damage How many health points to take away.
 * @return The hurt hero.
 */
Hero hero_hurt(Hero hero, int damage);
```

The same shape. "Never below zero" is a promise the body must keep.

```c
/**
 * @brief Add the points for some coins to a copy of a hero.
 * @param hero The hero to reward.
 * @param coins How many coins the hero picked up.
 * @return The rewarded hero.
 */
Hero hero_reward(Hero hero, int coins);
```

A third function of the same shape. `hero_move`, `hero_hurt` and `hero_reward` each change one thing about a copy and return it.

```c
/**
 * @brief Test whether a hero still has health left.
 * @param hero The hero to test.
 * @return One if the hero is alive, else zero.
 */
int hero_alive(Hero hero);
```

This one takes a `Hero` but returns an `int`. It only asks a question. The answer is `1` for yes and `0` for no, the same way the game's structs use `int` fields as flags.

```c
/**
 * @brief Print one line that shows every field of one hero.
 * @param hero The hero to show.
 * @return Nothing.
 */
void hero_show(Hero hero);
```

Takes a `Hero` and returns nothing. One parameter, where Part 1 needed six.

```c
/**
 * @brief Print one line for every hero in a squad.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return Nothing.
 */
void hero_squad_show(const Hero squad[], int count);
```

The first function that takes an **array** of heroes. `const Hero squad[]` means "an array of `Hero`, of any length, that I promise only to read." `count` says how many heroes are in it.

```c
/**
 * @brief Add up the score of every hero in a squad.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return The total score of the squad.
 */
int hero_squad_score(const Hero squad[], int count);

/**
 * @brief Count how many heroes in a squad are still alive.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return The number still alive.
 */
int hero_squad_alive(const Hero squad[], int count);
```

Two more squad functions. Each takes the array and the count, and each hands back one `int`. They answer. They do not print.

```c
/**
 * @brief Print how many bytes a Vec3, a Hero and a whole squad take.
 * @return Nothing.
 */
void hero_sizes(void);
```

Takes nothing and returns nothing. It does not need a hero, because `sizeof` works on the **type**.

```c
#endif /* HERO_H */
```

The end of the include guard that opened at the top.

### `hero.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: hero.c
 * Desc: The bodies of the hero functions listed in hero.h.
 * Created: 2026-12-30
 */

#include "hero.h"

#include <stdio.h>

Hero hero_make(char rank, float x, float z)
{
    Hero hero = {
        .position = { .x = x, .y = 0.0f, .z = z },
        .health = HERO_HEALTH_MAX,
        .score = 0,
        .rank = rank,
    };
    return hero;
}

Hero hero_move(Hero hero, float dx, float dz)
{
    hero.position.x = hero.position.x + dx;
    hero.position.z = hero.position.z + dz;
    return hero;
}

Hero hero_hurt(Hero hero, int damage)
{
    hero.health = hero.health - damage;
    if (hero.health < 0) {
        hero.health = 0;
    }
    return hero;
}

Hero hero_reward(Hero hero, int coins)
{
    hero.score = hero.score + coins * HERO_COIN_POINTS;
    return hero;
}

int hero_alive(Hero hero)
{
    return hero.health > 0;
}

void hero_show(Hero hero)
{
    printf("Hero %c at (%.1f, %.1f, %.1f)", hero.rank, hero.position.x, hero.position.y, hero.position.z);
    printf(" health %d score %d\n", hero.health, hero.score);
}

void hero_squad_show(const Hero squad[], int count)
{
    for (int i = 0; i < count; i++) {
        hero_show(squad[i]);
    }
}

int hero_squad_score(const Hero squad[], int count)
{
    int total = 0;
    for (int i = 0; i < count; i++) {
        total = total + squad[i].score;
    }
    return total;
}

int hero_squad_alive(const Hero squad[], int count)
{
    int alive = 0;
    for (int i = 0; i < count; i++) {
        if (hero_alive(squad[i])) {
            alive = alive + 1;
        }
    }
    return alive;
}

void hero_sizes(void)
{
    printf("A Vec3 takes %zu bytes\n", sizeof(Vec3));
    printf("A Hero takes %zu bytes\n", sizeof(Hero));
    printf("A squad of %d takes %zu bytes\n", HERO_SQUAD, sizeof(Hero) * HERO_SQUAD);
}
```

### Breaking Down the Code: `hero.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: hero.c
 * Desc: The bodies of the hero functions listed in hero.h.
 * Created: 2026-12-30
 */

```

The file header, with this file's name and purpose.

```c
#include "hero.h"
```

Paste in this module's own header, first. It brings the two structs, the three constants and the ten declarations. Without it, the very first word of the first function below, `Hero`, would be an unknown type.

```c
#include <stdio.h>
```

After a blank line, the system header that declares `printf`. This file prints, so it needs it.

```c
Hero hero_make(char rank, float x, float z)
{
```

The definition of `hero_make` begins. The signature matches the header exactly, with no semicolon.

```c
    Hero hero = {
```

Make a local variable called `hero` of type `Hero`, and open the list that will fill it.

```c
        .position = { .x = x, .y = 0.0f, .z = z },
```

A designated initializer for the nested struct. `.position =` names the field. The inner braces are a second list, for the `Vec3`. In `.x = x`, the left `x` (with the dot) is the **field**, and the right `x` is the **parameter**. The field gets the parameter's value. `.y` is always `0.0f`: on the floor.

```c
        .health = HERO_HEALTH_MAX,
        .score = 0,
        .rank = rank,
    };
```

The other three fields. Health starts at the constant, which the preprocessor swaps for `100`. Score starts at zero. `.rank = rank` stores the parameter in the field of the same name. `};` closes the list and ends the statement. This whole thing, from `Hero hero = {` to `};`, is **one statement** spread over six lines to make it easy to read.

```c
    return hero;
}
```

Hand the finished hero back to the caller. The whole struct is copied out.

```c
Hero hero_move(Hero hero, float dx, float dz)
{
    hero.position.x = hero.position.x + dx;
    hero.position.z = hero.position.z + dz;
    return hero;
}
```

`hero` here is the parameter: a copy of whatever the caller passed. The first line reads the copy's `x` with two dots, adds `dx`, and stores the sum back in the same field. The second line does the same for `z`. `y` is left alone, because this function moves across the floor. The third line hands the moved copy back. Without the `return`, the moved copy would be lost when the function ended.

```c
Hero hero_hurt(Hero hero, int damage)
{
    hero.health = hero.health - damage;
```

Take `damage` away from the copy's health. If health was 100 and damage is 25, health is now 75.

```c
    if (hero.health < 0) {
        hero.health = 0;
    }
```

An `if` from Week 4. If the subtraction went below zero, set health back to exactly zero. A hero with 100 health who takes 120 damage would otherwise have a health of `-20`, which makes no sense. This is the "never below zero" promise from the header.

```c
    return hero;
}
```

Hand the hurt copy back.

```c
Hero hero_reward(Hero hero, int coins)
{
    hero.score = hero.score + coins * HERO_COIN_POINTS;
    return hero;
}
```

Multiply the coins by the worth of one coin, add that to the copy's score, and hand the copy back. The multiplication happens before the addition, as in ordinary math. Five coins add 50 points.

```c
int hero_alive(Hero hero)
{
    return hero.health > 0;
}
```

The comparison `hero.health > 0` is itself a value: `1` when it is true and `0` when it is false. So this one line both asks the question and returns the answer. There is nothing to copy back, because this function changes nothing.

```c
void hero_show(Hero hero)
{
    printf("Hero %c at (%.1f, %.1f, %.1f)", hero.rank, hero.position.x, hero.position.y, hero.position.z);
```

The first of two `printf` calls. `%c` prints one letter, the rank. Each `%.1f` prints a `float` with one digit after the point. The four values after the text fill the four placeholders in order. There is no `\n` at the end, so the next `printf` carries on along the same line.

```c
    printf(" health %d score %d\n", hero.health, hero.score);
}
```

The rest of the line: the two `int` fields, and then `\n` to end the line. Six fields are printed, yet the function has one parameter.

```c
void hero_squad_show(const Hero squad[], int count)
{
    for (int i = 0; i < count; i++) {
        hero_show(squad[i]);
    }
}
```

A `for` loop from Week 5 over an array from Week 6. `i` goes from `0` up to, but not including, `count`. Each time around, `squad[i]` is one whole hero, and it is passed to `hero_show`, which gets a copy of it. This function does not print anything itself. It asks `hero_show` to, once for each hero.

```c
int hero_squad_score(const Hero squad[], int count)
{
    int total = 0;
```

`total` will hold the running sum. It must start at zero. Without the `= 0`, it would start as junk, and the answer would be junk.

```c
    for (int i = 0; i < count; i++) {
        total = total + squad[i].score;
    }
    return total;
}
```

Index, then dot: `squad[i].score` is the score of hero number `i`. Each pass adds one hero's score to `total`. After the loop, the sum is handed back.

```c
int hero_squad_alive(const Hero squad[], int count)
{
    int alive = 0;
    for (int i = 0; i < count; i++) {
```

The same shape again: a counter that starts at zero, and a loop over the squad.

```c
        if (hero_alive(squad[i])) {
            alive = alive + 1;
        }
    }
    return alive;
}
```

For each hero, call `hero_alive`. It returns `1` or `0`. An `if` treats any number that is not zero as "yes", so the counter goes up by one for each living hero. After the loop, the count is handed back. Notice that this function does not look at `health` itself. It asks `hero_alive`. If the rule for "alive" ever changes, it changes in one place.

```c
void hero_sizes(void)
{
    printf("A Vec3 takes %zu bytes\n", sizeof(Vec3));
    printf("A Hero takes %zu bytes\n", sizeof(Hero));
```

Two lines that ask `sizeof` for the size of each struct type and print it with `%zu`.

```c
    printf("A squad of %d takes %zu bytes\n", HERO_SQUAD, sizeof(Hero) * HERO_SQUAD);
}
```

Two placeholders this time. `%d` gets `HERO_SQUAD`, an ordinary `int`. `%zu` gets the size of one hero multiplied by the number of heroes, which is the size of the whole array.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: make one hero, change it, then build a squad of
 *       heroes in an array and report on it.
 * Created: 2026-12-30
 */

#include "hero.h"

#include <stdio.h>

/**
 * @brief Make one hero, show that a function gets a copy, then change it.
 * @return The hero after one hit and one move.
 */
static Hero main_solo(void)
{
    Hero hero = hero_make('A', 3.0f, 5.0f);
    hero_show(hero);
    hero_hurt(hero, 25);
    hero_show(hero);
    hero = hero_hurt(hero, 25);
    hero = hero_move(hero, 1.0f, -2.0f);
    hero_show(hero);
    return hero;
}

/**
 * @brief Build a squad around a leader, change two heroes, and report.
 * @param leader The hero to put first in the squad.
 * @return Nothing.
 */
static void main_squad(Hero leader)
{
    Hero squad[HERO_SQUAD] = { leader, hero_make('B', 0.0f, 2.0f), hero_make('C', -4.0f, 6.0f) };
    squad[1] = hero_hurt(squad[1], 120);
    squad[2] = hero_reward(squad[2], 5);
    squad[0] = hero_reward(squad[0], 2);
    hero_squad_show(squad, HERO_SQUAD);
    printf("Squad score: %d\n", hero_squad_score(squad, HERO_SQUAD));
    printf("Heroes alive: %d of %d\n", hero_squad_alive(squad, HERO_SQUAD), HERO_SQUAD);
}

/**
 * @brief Program entry point. Runs the one-hero part, the squad part, and
 *        the sizes.
 * @return Zero when the program ends well.
 */
int main(void)
{
    Hero leader = main_solo();
    printf("------------------------------\n");
    main_squad(leader);
    printf("------------------------------\n");
    hero_sizes();
    return 0;
}
```

### Breaking Down the Code: `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: main.c
 * Desc: The program's start: make one hero, change it, then build a squad of
 *       heroes in an array and report on it.
 * Created: 2026-12-30
 */

```

The file header for `main.c`.

```c
#include "hero.h"

#include <stdio.h>
```

The header with the structs and the `hero` functions, then a blank line, then the system header for `printf`. This `main.c` calls `printf` itself, so it must include `stdio.h` itself.

```c
/**
 * @brief Make one hero, show that a function gets a copy, then change it.
 * @return The hero after one hit and one move.
 */
static Hero main_solo(void)
{
```

A helper function that lives in `main.c`. The word **`static`** in front of a function means "only this file may call it." It is a private helper, so it is not in any header, and its Doxygen comment sits right above it. It is named `main_solo` because it belongs to the `main` file. It takes nothing and returns a `Hero`.

Why is it a function at all? Because of the eight-line rule. All of this week's work would not fit in `main`. So `main` is split into two helpers with clear names.

```c
    Hero hero = hero_make('A', 3.0f, 5.0f);
    hero_show(hero);
```

Make a hero with rank `'A'` at `x` 3 and `z` 5, and store the struct that comes back in the local variable `hero`. Then print it. The `f` on the end of `3.0f` says "this is a `float`", as in Week 2.

```c
    hero_hurt(hero, 25);
    hero_show(hero);
```

The experiment from Part 5. `hero_hurt` gets a copy, takes 25 from the copy, and returns the copy. Nothing stores it. So the second `hero_show` prints the very same line as the first. These two lines are here to prove that a function gets a copy.

```c
    hero = hero_hurt(hero, 25);
    hero = hero_move(hero, 1.0f, -2.0f);
```

Now the result is stored each time. After the first line, the real hero has 75 health. After the second, it has moved 1 meter along X and 2 meters back along Z, from `(3, 0, 5)` to `(4, 0, 3)`.

```c
    hero_show(hero);
    return hero;
}
```

Print the changed hero, then hand it back to `main`. Eight lines in the body: exactly at the limit.

```c
/**
 * @brief Build a squad around a leader, change two heroes, and report.
 * @param leader The hero to put first in the squad.
 * @return Nothing.
 */
static void main_squad(Hero leader)
{
```

The second private helper. It takes one `Hero`, by value, and returns nothing.

```c
    Hero squad[HERO_SQUAD] = { leader, hero_make('B', 0.0f, 2.0f), hero_make('C', -4.0f, 6.0f) };
```

Make an array of three heroes and fill it. `squad[0]` gets a copy of `leader`. `squad[1]` and `squad[2]` each get a new hero from `hero_make`.

```c
    squad[1] = hero_hurt(squad[1], 120);
```

Hit hero B for 120. A copy of `squad[1]` goes in. Its health would fall to `-20`, so the `if` in `hero_hurt` sets it to `0`. The copy comes back and is stored over `squad[1]`.

```c
    squad[2] = hero_reward(squad[2], 5);
    squad[0] = hero_reward(squad[0], 2);
```

Hero C picks up 5 coins, worth 50 points. Hero A picks up 2 coins, worth 20 points. Each line is "copy in, change the copy, copy back" on one element of the array.

```c
    hero_squad_show(squad, HERO_SQUAD);
```

Print all three heroes. The array and its length are passed together.

```c
    printf("Squad score: %d\n", hero_squad_score(squad, HERO_SQUAD));
    printf("Heroes alive: %d of %d\n", hero_squad_alive(squad, HERO_SQUAD), HERO_SQUAD);
}
```

Each line calls a squad function and passes its answer straight to `printf`, as you did in Week 3. The second line has two `%d` placeholders: the number alive, and the size of the squad.

```c
/**
 * @brief Program entry point. Runs the one-hero part, the squad part, and
 *        the sizes.
 * @return Zero when the program ends well.
 */
int main(void)
{
```

The Doxygen comment for `main`, and its signature.

```c
    Hero leader = main_solo();
    printf("------------------------------\n");
```

Run the one-hero part, and keep the hero it returns in a variable called `leader`. Then print a line of dashes to split the output.

```c
    main_squad(leader);
    printf("------------------------------\n");
```

Pass that hero to the squad part, where it becomes `squad[0]`. Then another line of dashes.

```c
    hero_sizes();
    return 0;
}
```

Print the three sizes, and end the program with zero, which means "ended well". `main` has six lines, and you can read its plan at a glance: one hero, a squad, the sizes.

### `Makefile`

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# make        builds the hero program with Clang.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := hero

# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra

# Every C file of the program, and the header they share
SOURCES := main.c hero.c
HEADERS := hero.h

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
PROGRAM := hero
```

A Makefile variable called `PROGRAM` that holds the word `hero`. Later lines write `$(PROGRAM)` to use it.

```makefile
# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra
```

`CC` is the compiler to run. `CFLAGS` holds its options: use the C17 rules, and turn on the warnings.

```makefile
# Every C file of the program, and the header they share
SOURCES := main.c hero.c
HEADERS := hero.h
```

`SOURCES` lists every `.c` file. `HEADERS` lists the header. The structs live in `hero.h`, so a change to a struct is a change to the header.

```makefile
# Build the program by default
all: $(PROGRAM)
```

The first rule in the file, so it is the one that runs when you type `make`. It says "to make `all`, first make `hero`."

```makefile
# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@
```

The rule that does the work. Its first line says `hero` is built from `main.c`, `hero.c` and `hero.h`. If any of them is newer than `hero`, the command on the second line runs. `$@` means "the target of this rule". With the variables filled in, the command is:

```
cc -std=c17 -Wall -Wextra main.c hero.c -o hero
```

`$(HEADERS)` is on the first line so that editing a struct in `hero.h` makes `make` rebuild. This matters more than ever this week. When a struct changes size, **every** file that uses it must be compiled again, or two files would disagree about where the fields are. The command line must start with a real Tab, not spaces.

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

`all` and `clean` are names of jobs, not files. This line tells `make` so.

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
# Clang compiles main.c and hero.c and links them into one
# program called hero that you can run. This does the same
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
PROGRAM="hero"
SOURCES="main.c hero.c"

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

Three safety switches. `-e` stops the script when a command fails. `-u` stops it if it uses a variable that was never set. `-o pipefail` makes a chain of commands count as failed if any part fails. Without this line, the script would print "Built" even after a compile error.

```bash
# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="hero"
SOURCES="main.c hero.c"
```

Three shell variables. `HERE` is worked out: `$0` is the path of the script, `dirname` takes its folder, and `cd` then `pwd` turn that into a full path. `PROGRAM` and `SOURCES` mean the same as in the Makefile.

```bash
# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"
```

Move into the week's folder, then run the same command as the Makefile. `$SOURCES` has no quotes on purpose, so the shell splits it into two words.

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
cd WEEK007
```

### Step 2: Build

```
make
```

`make` prints the command it runs:

```
cc -std=c17 -Wall -Wextra main.c hero.c -o hero
```

No warnings and no errors. If you see any, compare your files with the listings above. This week the most common slips are a missing semicolon after a struct's closing brace, and a missing dot in front of a field name in an initializer.

### Step 3: Predict, then run

> **Stop and predict:** work through `main_solo` on paper. The hero starts at `(3, 0, 5)` with 100 health. What do the three `hero_show` lines print? Remember which call to `hero_hurt` stores its result and which does not. Then work through `main_squad`: what is each hero's health and score, what is the squad's score, and how many are alive?

```
./hero
```

```
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Hero A at (4.0, 0.0, 3.0) health 75 score 0
------------------------------
Hero A at (4.0, 0.0, 3.0) health 75 score 20
Hero B at (0.0, 0.0, 2.0) health 0 score 0
Hero C at (-4.0, 0.0, 6.0) health 100 score 50
Squad score: 70
Heroes alive: 2 of 3
------------------------------
A Vec3 takes 12 bytes
A Hero takes 24 bytes
A squad of 3 takes 72 bytes
```

### Step 4: Check the first part by hand

| Line of `main_solo` | What happens | The real hero after it |
| ------------------- | ------------ | ---------------------- |
| `Hero hero = hero_make('A', 3.0f, 5.0f);` | A new hero is made and stored | `(3, 0, 5)` health 100 score 0 |
| `hero_show(hero);` | Prints output line 1 | No change |
| `hero_hurt(hero, 25);` | A copy is hurt and thrown away | No change |
| `hero_show(hero);` | Prints output line 2, the same as line 1 | No change |
| `hero = hero_hurt(hero, 25);` | A copy is hurt and stored back | health **75** |
| `hero = hero_move(hero, 1.0f, -2.0f);` | A copy is moved and stored back | **`(4, 0, 3)`** |
| `hero_show(hero);` | Prints output line 3 | No change |

Lines 1 and 2 of the output are the same. That is the proof: `hero_hurt(hero, 25);` on its own did nothing to your hero.

### Step 5: Check the squad by hand

| Hero | Starts as | What `main_squad` does | Ends as |
| ---- | --------- | ---------------------- | ------- |
| `squad[0]` (A) | A copy of the leader: health 75, score 0 | 2 coins: 2 × 10 = 20 | health 75, score **20** |
| `squad[1]` (B) | New: health 100, score 0 | Hit for 120: 100 − 120 = −20, raised to 0 | health **0**, score 0 |
| `squad[2]` (C) | New: health 100, score 0 | 5 coins: 5 × 10 = 50 | health 100, score **50** |

Squad score: 20 + 0 + 50 = **70**. Heroes alive: A and C have health above zero and B does not, so **2 of 3**.

### Step 6: Check the sizes

| Line | The sum |
| ---- | ------- |
| `A Vec3 takes 12 bytes` | 3 `float` fields × 4 bytes |
| `A Hero takes 24 bytes` | 12 + 4 + 4 + 1 = 21, rounded up to a multiple of 4 |
| `A squad of 3 takes 72 bytes` | 3 heroes × 24 bytes |

### Step 7: The other way to build

```
./build.sh
```

```
Built: hero
```

### Step 8: Clean up

```
make clean
```

```
rm -f hero
```

---

## Part 11: Watch It Run: One Change, Every Hero

This week's program prints text, so there is no picture to look at. Instead, make three small changes and watch what each one does. Put the files back the way they were after each one.

### Change 1: grow the squad

Open `hero.h` and change one number:

```c
#define HERO_SQUAD 4
```

Then give the array in `main_squad` a fourth hero:

```c
    Hero squad[HERO_SQUAD] = { leader, hero_make('B', 0.0f, 2.0f), hero_make('C', -4.0f, 6.0f), hero_make('D', 2.0f, 8.0f) };
```

> **Stop and predict:** you did not touch `hero_squad_show`, `hero_squad_score`, `hero_squad_alive` or `hero_sizes`. Which lines of the output will change anyway?

```
make
./hero
```

```
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Hero A at (3.0, 0.0, 5.0) health 100 score 0
Hero A at (4.0, 0.0, 3.0) health 75 score 0
------------------------------
Hero A at (4.0, 0.0, 3.0) health 75 score 20
Hero B at (0.0, 0.0, 2.0) health 0 score 0
Hero C at (-4.0, 0.0, 6.0) health 100 score 50
Hero D at (2.0, 0.0, 8.0) health 100 score 0
Squad score: 70
Heroes alive: 3 of 4
------------------------------
A Vec3 takes 12 bytes
A Hero takes 24 bytes
A squad of 4 takes 96 bytes
```

A new line for hero D. "3 of 4" alive. And the squad now takes 4 × 24 = 96 bytes. Every loop went one step further, because every loop runs to `count`, and the count comes from the one constant. Not a single line of `hero.c` changed.

Put `HERO_SQUAD` back to `3` and remove hero D.

### Change 2: add a field

Open `hero.h` and add one field to the end of `Hero`:

```c
    char rank;      // One letter that names the hero, such as 'A'.
    int armor;      // Armor points that soak up damage.
} Hero;
```

> **Stop and predict:** an `int` is 4 bytes. A `Hero` was 24 bytes. Will it be 28 now? And the squad?

```
make
./hero
```

The last three lines are now:

```
A Vec3 takes 12 bytes
A Hero takes 28 bytes
A squad of 3 takes 84 bytes
```

| | Before | After |
| --- | --- | --- |
| One `Hero` | 24 bytes | 28 bytes |
| The squad of 3 | 72 bytes | 84 bytes |

One line in one header, and every hero in the program has armor: the solo hero, and all three in the array. The rest of the output did not change, and the build has no warnings. `hero_make` never mentions `armor`, and a field left out of an initializer list starts at zero. `hero_show` has one parameter, so not one call had to change.

Here is how the new field landed:

```
   byte:   0         12        16        20  21       24        28
           +---------+---------+---------+---+--------+---------+
   Hero    | position| health  | score   |rnk| unused | armor   |
           +---------+---------+---------+---+--------+---------+
```

The three padding bytes are still there. They moved to the middle, because the new `int` has to start on a multiple of 4.

Take the `armor` line out again.

### Change 3: a field that costs nothing

Now add a different field in the same place, a `char` instead of an `int`:

```c
    char rank;      // One letter that names the hero, such as 'A'.
    char team;      // One letter that names the hero's team.
} Hero;
```

> **Stop and predict:** a `char` is 1 byte. What will `sizeof(Hero)` be now?

```
make
./hero
```

```
A Vec3 takes 12 bytes
A Hero takes 24 bytes
A squad of 3 takes 72 bytes
```

Still 24. The new field moved into one of the three padding bytes that were going spare.

```
   byte:   0         12        16        20  21  22      24
           +---------+---------+---------+---+---+-------+
   Hero    | position| health  | score   |rnk|tm |unused |
           +---------+---------+---------+---+---+-------+
```

Take the `team` line out again, and run `make` one more time to check you are back where you started.

### Why this matters

Go back to the six separate arrays from Part 1. To give every hero armor in that program, you would add a seventh array, a seventh parameter to the show function, and a seventh argument to every call. With a struct, you add one line.

```
   WITHOUT a struct                       WITH a struct
   ----------------                       -------------
   a new array            <-- add         int armor;   <-- add ONE line
   a new parameter        <-- add
   a new argument in
     EVERY call           <-- add
```

The finished game leans on this. Its `Game` struct has a field `int god;` for the GOD cheat. A new piece of state like that is one more line in the struct, and nothing that passes a `Game` around has to change. A struct gives a thing a shape, and the shape can grow without breaking what is already built around it.

---

## Your Turn

Do these in order. Build with `make` after each one, and fix every warning before you move on. Each exercise builds on the one before it.

1. **Easy.** Change the leader. In `main_solo`, change the first line to `hero_make('Z', 1.0f, 1.0f)`. Before you run it, predict all three lines of the first part, and the first line of the squad part.

2. **Easy.** Write `Hero hero_heal(Hero hero)`. It hands back the hero with its health set to `HERO_HEALTH_MAX`. Add the declaration with a Doxygen comment to `hero.h` and the definition to `hero.c`. In `main_squad`, heal `squad[1]` on the line right after it is hurt. How many heroes are alive now?

3. **Medium.** Pass the inner struct on its own. Write `Vec3 hero_step(Vec3 position, float dx, float dz)`, which takes a place, moves it across the floor, and hands the new place back. Then rewrite `hero_move` so that its body is two lines and calls `hero_step`. The output must not change.

4. **Medium.** Break it on purpose, three times, and read the first error each time. Put each one right before you try the next.
   - Delete the semicolon after `} Hero` in `hero.h`.
   - In `main_solo`, add the line `hero.armor = 5;`.
   - In `main_solo`, change `hero_hurt(hero, 25);` to `hero_hurt(25, hero);`.

5. **Medium.** Find the best hero. Write `int hero_squad_best(const Hero squad[], int count)`, which hands back the **index** of the hero with the highest score. Print that hero with `hero_show`, with the word `Best: ` in front. `main_squad` is already eight lines long after exercise 2, so you will have to move its three reporting lines into a new `static` helper in `main.c`.

6. **Game.** Make an enemy module, modeled on the game's `Drone`. Create `enemy.h` and `enemy.c`.
   - Define `Enemy` with two fields: `Vec3 pos;` and `int alive;`. Include `hero.h` in `enemy.h` to get `Vec3`.
   - Add `#define ENEMY_MAX 4`.
   - Write `Enemy enemy_make(float x, float z)`, which makes a living enemy hovering at a `y` of `1.4f`.
   - Write `int enemies_alive(const Enemy enemies[], int count)`.
   - In `main.c`, make an array of four enemies, print how many are alive, set `enemies[2].alive` to `0`, print the count again, and print `sizeof(Enemy)`.

   Remember to add the new files to the `Makefile` and to `build.sh`.

7. **Hard.** Make a small version of the game's `Game` struct. In `hero.h`, define `Squad` with two fields: `Hero heroes[HERO_SQUAD];` and `int count;`. In `main.c`, write a helper that makes one `Squad` with a designated initializer, hurts `team.heroes[1]` by 120, shows the squad with `hero_squad_show(team.heroes, team.count)`, and prints `sizeof(Squad)`. Work the size out by hand before you run it.

---

## Review

1. What is the difference between an array and a struct?
2. In `typedef struct Hero { ... } Hero;`, what does `typedef` do? What would you have to write without it?
3. What is a designated initializer? Give one reason to prefer it to a list by position.
4. `hero` is a `Hero`. What is the type of `hero.position`? What is the type of `hero.position.x`?
5. After the line `hero_hurt(hero, 25);` on its own, has `hero.health` changed? Why or why not? How do you make the change stick?
6. `squad` is an array of `Hero`. Write the expression for the score of the third hero.
7. Why does a function that takes an array of structs also take a `count`?
8. The fields of a `Hero` add up to 21 bytes, but `sizeof(Hero)` is 24. Where do the other 3 bytes come from, and why are they there?
9. Name the three kinds of field in the game's `Game` struct that you learned about this week, with one example of each.
10. A `Game` is 1776 bytes. Give two reasons why the game does not pass it to functions by value.

The answers are at the end of the book.

---

## Key Takeaways

1. A struct groups the different values that describe one thing into one type. Each value is a field with its own name and type.
2. `typedef struct Name { ... } Name;` defines a struct and gives it a one-word type name. The definition ends with a semicolon and lives in the header.
3. Defining a struct makes a type, not a variable. `Hero hero;` makes a variable, and it holds junk until you fill it.
4. The dot reaches a field: `hero.health`. A field can be read, written, tested and printed like any variable.
5. A designated initializer fills a struct by field name: `{ .health = 100 }`. Fields that are left out start at zero.
6. A struct can hold another struct. Reach the inner fields with two dots: `hero.position.x`.
7. `=` copies a whole struct. `==` does not work on structs.
8. A struct passed to a function is copied. The function changes the copy. To keep the change, return the copy and store it: `hero = hero_hurt(hero, 25);`.
9. An array of structs keeps many things of one kind. Index first, then dot: `squad[1].health`. A loop over it is the most common shape in a game.
10. An array is not copied when it is passed to a function, and it travels with a count of how many elements are in use.
11. `sizeof` gives the size of a type in bytes. A struct can be bigger than the sum of its fields because the compiler adds padding to keep the fields aligned.
12. The whole state of the finished game is one struct, `Game`, made of structs and arrays of structs.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Alignment** | The rule that a value such as an `int` or a `float` starts at a byte number that is a multiple of its size. |
| **Array** | Many values of the same type, side by side, under one name. |
| **Array of structs** | An array whose elements are structs, such as `Hero squad[3]`. |
| **By value** | Passing something to a function by copying it. The function works on the copy. |
| **Byte** | The basic unit of memory: one small box that holds a number from 0 to 255. |
| **Designated initializer** | A list in braces that fills a struct by field name, such as `{ .x = 3.0f, .z = 5.0f }`. |
| **Dot operator** | The `.` between a struct and a field name. `hero.health` means "the `health` field of `hero`". |
| **Field** | One named value inside a struct. Also called a member. |
| **Index** | The number in square brackets that picks one element of an array. The first is `0`. |
| **Initialize** | To give a variable its first value on the line that makes it. |
| **Member** | Another word for field. The compiler's error messages use it. |
| **Nested struct** | A struct that is a field of another struct, such as the `Vec3` inside a `Hero`. |
| **Padding** | Unused bytes that the compiler adds inside or at the end of a struct to keep its fields aligned. |
| **Pointer** | The place where a value lives in memory. Next week's topic. |
| **`sizeof`** | Gives the number of bytes that a type or a variable takes. |
| **`static`** | In front of a function: only the file it is written in may call it. |
| **Struct** | A type that you make, which groups several fields into one value. |
| **Tag** | The name after the word `struct`, as in `struct Hero`. |
| **`typedef`** | Gives a type a second, shorter name, so `struct Hero` can be written `Hero`. |
| **`%zu`** | The `printf` placeholder for a size, such as the number `sizeof` gives. |

---

Next: [Week 7a — Every Line and Every Step in LLDB](WEEK007a.md).
