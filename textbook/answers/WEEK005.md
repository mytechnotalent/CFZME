## Week 5

### Review answers

1. Before **every** pass, including the first. If the body runs five times, the condition is checked six times: five checks that say yes, and one last check that says no.
2. The **init**, the **condition** and the **step**. The init runs only once, before anything else. The condition runs before every pass, and the step runs after every pass.
3. `total += i;` and `i++;`
4. Eight passes. `i` goes 0, 1, 2, 3, 4, 5, 6, 7, so it is `7` on the last pass. (It is `8` when the loop ends.)
5. A loop that runs one time too many or one time too few. Either of these has one if the aim is to print 1 to 5: `for (int i = 1; i < 5; i++)` prints only 1 to 4, and `for (int i = 0; i <= 5; i++)` makes six passes and prints 0 to 5.
6. A loop whose condition never becomes false, so the program never gets past it. Stop the program with **Ctrl+C**: hold Control and press C.
7. A `while` loop checks its condition **before** the body, so the body may run zero times. A `do ... while` loop checks **after** the body, so the body always runs at least once. A `do ... while` also ends with a semicolon.
8. `break` leaves the loop at once: no more passes happen. `continue` skips only the rest of the current pass: the step runs, the condition is checked, and the loop carries on.
9. 4 × 6 = 24 times.
10. The condition is `!WindowShouldClose()`: "the player has **not** asked to close the window." `game_frame` does two jobs: it **updates** the game (`game_update`, which also reads the input), and then it **draws** it (`game_draw`). Update first, draw second.

### Your Turn: worked solutions

**1. Easy: count to 10.** One line of `main.c` changes:

```c
    count_up(10);
```

Ten numbers print. The first line of the output is now:

```
up:    1 2 3 4 5 6 7 8 9 10
```

When the loop ends, `i` is `11`: the step makes it 11, and `11 <= 10` is the check that says no.

**2. Easy: six frames.** One line of `main.c` changes:

```c
    count_frames(6);
```

The dot moves 2 spaces a frame, so after six frames `x` is 6 × 2 = 12. The last six lines of the output:

```
frame 1  x = 2  |  @
frame 2  x = 4  |    @
frame 3  x = 6  |      @
frame 4  x = 8  |        @
frame 5  x = 10  |          @
frame 6  x = 12  |            @
```

(The last two lines sit one place further right, because `10` and `12` are one character wider than `8`.)

**3. Medium: `count_by`.** Add the declaration to `count.h`, above `#endif`:

```c
/**
 * @brief Count up from zero in steps of any size.
 * @param last The largest number that may be printed.
 * @param step How much to add each time round.
 * @return Nothing.
 */
void count_by(int last, int step);
```

Add the definition to `count.c`:

```c
void count_by(int last, int step)
{
    printf("by:    ");
    for (int i = 0; i <= last; i += step) {
        printf("%d ", i);
    }
    printf("\n");
}
```

Add the call to `main`, after `count_frames(4);`:

```c
    count_by(10, 2);
```

The new line of output:

```
by:    0 2 4 6 8 10
```

The step of a `for` loop does not have to be `i++`. Here it is `i += step`. Note that `step` must be more than zero. With `step` at 0, `i` would never change, and the loop would never end.

**4. Medium: `count_product`.** Add to `count.h`:

```c
/**
 * @brief Multiply together every whole number from one to a last number.
 * @param last The last number to multiply by.
 * @return The product of the numbers from one to last.
 */
int count_product(int last);
```

Add to `count.c`:

```c
int count_product(int last)
{
    int total = 1;
    for (int i = 1; i <= last; i++) {
        total *= i;
    }
    return total;
}
```

Add to `main` (which now needs `printf`, already included in `main.c`):

```c
    printf("product: %d\n", count_product(5));
```

```
product: 120
```

Check: 1 × 2 × 3 × 4 × 5 = 120. The accumulator starts at **1**, not 0. Anything multiplied by 0 is 0, so a start value of 0 would give 0 for ever. The right start value is the one that changes nothing: 0 for adding, 1 for multiplying.

**5. Medium: break it on purpose.**

With `n--;` deleted from `count_down`, the compiler says **nothing**. The build is clean:

```
cc -std=c17 -Wall -Wextra main.c count.c -o count
```

Run it, and the `down:` line never ends. It is one endless row of 5s, until you press Ctrl+C:

```
up:    1 2 3 4 5
down:  5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 ...
```

`n` stays 5, so `5 >= 1` is true for ever. The compiler cannot warn about this. Only you can spot a missing step.

With `i <= last` changed to `i < last` in `count_sum`:

```
sum:   45
```

The loop now stops after `i` is 9. The 10 was never added: 55 − 10 = 45. This is an off-by-one error. The program builds and runs with no complaint, and gives a wrong answer.

**6. Hard: `count_triangle`.** Add to `count.h`:

```c
/**
 * @brief Print a triangle of stars, one more star on each row.
 * @param rows How many rows the triangle has.
 * @return Nothing.
 */
void count_triangle(int rows);
```

Add to `count.c`:

```c
void count_triangle(int rows)
{
    for (int row = 1; row <= rows; row++) {
        for (int col = 1; col <= row; col++) {
            printf("* ");
        }
        printf("\n");
    }
}
```

Call `count_triangle(4);` from `main`:

```
*
* *
* * *
* * * *
```

The inner loop's condition is `col <= row`. On row 1 it runs once, on row 2 twice, and so on. The inner loop is allowed to read the outer loop's counter, because it sits inside the outer loop's scope.

**7. Game: bounce.** Add the constant and the declaration to `count.h`:

```c
/** How far the dot moves in one simulated frame. */
#define COUNT_SPEED 2
/** Where the right wall is, in spaces from the left wall. */
#define COUNT_WALL 8
```

```c
/**
 * @brief Run a pretend game loop in which the dot bounces between two walls.
 * @param frames How many frames to run.
 * @return Nothing.
 */
void count_bounce(int frames);
```

Add the definition to `count.c`, **below** `count_draw`, because it calls that static helper:

```c
void count_bounce(int frames)
{
    int x = 0;
    int speed = COUNT_SPEED;
    for (int frame = 1; frame <= frames; frame++) {
        x += speed;
        if (x >= COUNT_WALL || x <= 0) speed = -speed;
        count_draw(frame, x);
    }
}
```

Call `count_bounce(9);` from `main`:

```
frame 1  x = 2  |  @
frame 2  x = 4  |    @
frame 3  x = 6  |      @
frame 4  x = 8  |        @
frame 5  x = 6  |      @
frame 6  x = 4  |    @
frame 7  x = 2  |  @
frame 8  x = 0  |@
frame 9  x = 2  |  @
```

The dot reaches the wall at 8 on frame 4, and `speed` flips from 2 to −2. It comes back to 0 on frame 8, and `speed` flips to 2 again. The body is seven lines long, inside the eight-line rule. Both `x` and `speed` are made before the loop, because both must last from one frame to the next. The `||` from Week 4 joins the two wall tests. A ball bouncing round a screen in a real game is this same loop, with one more pair of variables for up and down.
