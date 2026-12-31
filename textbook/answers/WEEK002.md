## Week 2

### Review answers

1. A **name**, a **type** and a **value**. The name and the type never change. The value can.
2. To **declare** is to make the box by giving its type and its name: `int score;`. To **assign** is to put a value into a box that already exists: `score = 250;`. To **initialize** is to do both in one statement: `int health = 100;`.
3. Junk: whatever was left in that piece of memory from before. It must not be read until a value has been assigned.
4. A literal with a decimal point, such as `4.5`, is a `double`. The `f` makes it a `float` literal, so it matches the `float` box it is stored in.
5. `char` is 1 byte, `int` is 4, `float` is 4 and `double` is 8. You find out with `sizeof`, as in `sizeof(int)`, printed with `%zu`.
6. `%d` prints an `int`. `%.2f` prints a `float` with two places. `%c` prints a `char`. `%zu` prints the answer from `sizeof`.
7. `7 / 2` gives `3`, because `int / int` throws the fraction away. `7 % 2` gives `1`, the remainder: what is left over after taking out 3 twos.
8. It gives `320`. `*` has higher precedence than `+`, so `7 * 10` is done first and makes 70, and then 250 + 70 is 320. To make the adding happen first, put it in brackets: `(250 + 7) * 10`, which gives 2570.
9. Overflow is what happens when a value is too big for its box. The program printed `-128`: the `char` rolled over from its biggest value, 127, to its smallest.
10. `const` locks a variable, so its value cannot be changed after it is initialized. Assigning to it is an **error**, and the build stops: `cannot assign to variable 'coin_points' with const-qualified type 'const int'`.

### Your Turn: worked solutions

**1. Easy: a new health and a bigger hit.** Two lines of `values_ints` change:

```c
    int health = 80;
```

```c
    health = health - 50;
```

The first part of the output:

```
--- Whole numbers ---
Health: 80
Score: 250
Health after a hit: 30
```

80 minus 50 is 30. The score did not change, because nothing assigned to it.

**2. Easy: the number of places.** With `%.1f`:

```
Speed with two places: 4.5
```

With `%.3f`:

```
Speed with two places: 4.500
```

The value in `speed` is `4.5` every time. Only the number of places shown changes. (The words "two places" are now wrong, which is a good reason to put `%.2f` back.)

**3. Medium: a small letter.** One line of `values_chars` changes:

```c
    char grade = 'a';
```

```
--- Letters ---
Grade: a
Grade as a number: 97
Next grade: b
```

A small `a` is 97 in ASCII. A capital `A` is 65. They are different characters with different numbers. 97 plus 1 is 98, which is `b`.

**4. Medium: new numbers to divide.** Four lines of `values_divide` change:

```c
    int coins = 10;
    int players = 3;
    float meters = 10.0f;
    float seconds = 4.0f;
```

```
--- Division ---
Coins each: 3
Coins left over: 1
Speed: 2.50
```

10 divided by 3 is 3 and a bit, and `int / int` throws the bit away: `3`. Three players with 3 coins each is 9, so `1` is left over. 10.0 divided by 4.0 is 2.5, and `float / float` keeps the fraction: `2.50`.

**5. Medium: break it on purpose.**

Adding `coin_points = 25;` is an **error**. The build stops and no program is made:

```
values.c:53:17: error: cannot assign to variable 'coin_points' with const-qualified type 'const int'
   53 |     coin_points = 25;
      |     ~~~~~~~~~~~ ^
values.c:50:15: note: variable 'coin_points' declared const here
   50 |     const int coin_points = 10;
      |     ~~~~~~~~~~^~~~~~~~~~~~~~~~
1 error generated.
```

Changing `%d` to `%f` for `health` is a **warning**. The program is still built:

```
values.c:20:28: warning: format specifies type 'double' but the argument has type 'int' [-Wformat]
   20 |     printf("Health: %f\n", health);
      |                     ~~     ^~~~~~
      |                     %d
1 warning generated.
```

Run anyway, it prints the wrong health:

```
Health: 0.000000
```

The value in the box is still 100. `printf` was told to read it as a number with a fraction, so it read it the wrong way.

Deleting `score = 250;` is a **warning** too:

```
values.c:20:27: warning: variable 'score' is uninitialized when used here [-Wuninitialized]
   20 |     printf("Score: %d\n", score);
      |                           ^~~~~
values.c:17:14: note: initialize the variable 'score' to silence this warning
   17 |     int score;
      |              ^
      |               = 0
1 warning generated.
```

Run anyway, on the author's Mac it printed:

```
Score: -1736747736
```

That is junk. Your number may be different. The compiler saw that `score` was read before it was given a value, and it even suggested the fix: initialize it.

The lesson of all three: an error stops you, and a warning does not, but both mean the program is wrong.

**6. Game: `values_player`.** Add to `values.h`, above `#endif`:

```c
/**
 * @brief Print the numbers a game shows about its player.
 * @return Nothing.
 */
void values_player(void);
```

Add to the end of `values.c`:

```c
void values_player(void)
{
    const int max_health = 100;
    int health = 65;
    int lives = 3;
    float speed = 4.5f;
    char rank = 'B';
    printf("--- Player ---\n");
    printf("Health: %d of %d  Lives: %d\n", health, max_health, lives);
    printf("Speed: %.1f  Rank: %c\n", speed, rank);
}
```

In `main.c`, replace `values_sizes();`:

```c
    values_divide();
    values_player();
    values_overflow();
    return 0;
```

The part of the output that is new:

```
--- Player ---
Health: 65 of 100  Lives: 3
Speed: 4.5  Rank: B
```

The first `printf` has three specifiers and three values, in the same order. The second mixes two types in one line: `%.1f` for the `float` and `%c` for the `char`. The body is eight lines long, which is the limit.

**7. Hard: `values_clock`.** Add to `values.h`, above `#endif`:

```c
/**
 * @brief Turn a number of seconds into minutes and seconds, and print it.
 * @return Nothing.
 */
void values_clock(void);
```

Add to the end of `values.c`:

```c
void values_clock(void)
{
    const int minute = 60;
    int total = 200;
    printf("--- Clock ---\n");
    printf("Seconds played: %d\n", total);
    printf("Time: %d min %d s\n", total / minute, total % minute);
}
```

In `main.c`, replace `values_overflow();` with `values_clock();`. The end of the output:

```
--- Player ---
Health: 65 of 100  Lives: 3
Speed: 4.5  Rank: B
--- Clock ---
Seconds played: 200
Time: 3 min 20 s
```

`total / minute` is `200 / 60`. That is `int / int`, so it gives the whole minutes: `3`. `total % minute` is `200 % 60`: three sixties are 180, and `20` is left over. Integer division and the remainder are two halves of one sum, and a clock needs both.
