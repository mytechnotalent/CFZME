## Week 6

### Review answers

1. An **array** is a row of values that sit side by side in memory under one name. Every element must have the **same type**, which is chosen when the array is declared.
2. The first index is `0` and the last is `7`. There is no `a[8]`: an array of 8 elements has the indexes 0 to 7, and `a[8]` is out of bounds.
3. Because an index is the number of steps from the start of the array. The first element is zero steps from the start. The computer finds any element with one sum, start + index × size of one element, and with the first index at 0 that sum needs no extra step.
4. `7`, `8`, `0`, `0`, `0`. The values that are given fill the first elements, and a list that is too short is finished with zeros.
5. `for (int i = 0; i < count; i++)`. The last real index is `count - 1`. With `<` the last pass uses `i = count - 1`. With `<=` the loop makes one more pass with `i = count`, which is out of bounds: an off-by-one error.
6. It works out the number of elements: the bytes in the whole array divided by the bytes in one element. It gives the right answer only in the function where the array was **made**. In a function that was **handed** the array as a parameter, `sizeof` measures the pointer (8 bytes on a Mac) and not the array, so the answer is wrong (2 for an array of `int`).
7. No. The function is told where the caller's array is, and it works on the caller's own elements. That lets the function **change** the caller's array, as `scores_add` does. It also means the function cannot tell how long the array is, so the count must be passed too.
8. It is a promise that the function will only read the array and never change an element. The compiler enforces it: writing to an element is the error `read-only variable is not assignable`.
9. Any two of these: with `scores[5] = 999;` the program ran and looked normal, although memory outside the array was changed; reading one past the end printed a stray value (`scores[5] = 2`) and a wrong total (409); reading three past the end printed junk that was different on each run; writing three past the end got the program killed at the end of `main` (`zsh: abort`).
10. 3 × 4 = **12** elements. The last one is `rounds[2][3]`. `rounds[1]` is the whole of row 1: an array of 4 `int`s (`5, 5, 5, 5` in this week's grid).

### Your Turn: worked solutions

**1. Easy: change the pass mark.** One line of `scores.h` changes:

```c
#define SCORES_PASS 70
```

The two `Above` lines of the output become:

```
Above 70: 4
```

```
Above 70: 4
```

Two parts of each line changed: the label (70 where it said 80) and the count. Both come from the one constant, because `scores_report` uses `SCORES_PASS` for the label and for the limit. In the first report, 90, 72, 85 and 100 are above 70. In the second, 95, 77, 90 and 105 are; 65 is not.

**2. Easy: change one element.** `main` becomes:

```c
int main(void)
{
    int scores[] = { 90, 72, 85, 60, 100 };
    int count = (int)(sizeof(scores) / sizeof(scores[0]));
    scores_report(scores, count);
    scores[3] = 99;
    scores_report(scores, count);
    main_rounds();
    scores_line();
    return 0;
}
```

The first report is unchanged. The second report:

```
------------------------------
scores[0] = 90
scores[1] = 72
scores[2] = 85
scores[3] = 99
scores[4] = 100
Total:    446
Highest:  100
Above 80: 4
```

Only box 3 changed, from 60 to 99. The total rose by 39 (407 + 39 = 446). The highest is still 100. The count rose from 3 to 4, because 99 is above 80 and 60 was not.

**3. Medium: `scores_lowest`.** Add the declaration to `scores.h`:

```c
/**
 * @brief Find the lowest score in an array.
 * @param scores The array of scores to search; it must hold at least one.
 * @param count How many scores the array holds.
 * @return The lowest score found.
 */
int scores_lowest(const int scores[], int count);
```

Add the definition to `scores.c`:

```c
int scores_lowest(const int scores[], int count)
{
    int worst = scores[0];
    for (int i = 1; i < count; i++) {
        if (scores[i] < worst) {
            worst = scores[i];
        }
    }
    return worst;
}
```

Add one line to `scores_report`, which now has six lines:

```c
void scores_report(const int scores[], int count)
{
    scores_line();
    scores_print(scores, count);
    printf("Total:    %d\n", scores_total(scores, count));
    printf("Highest:  %d\n", scores_highest(scores, count));
    printf("Lowest:   %d\n", scores_lowest(scores, count));
    printf("Above %d: %d\n", SCORES_PASS, scores_above(scores, count, SCORES_PASS));
}
```

The two reports now end like this:

```
Total:    407
Highest:  100
Lowest:   60
Above 80: 3
```

```
Total:    432
Highest:  105
Lowest:   65
Above 80: 3
```

It is `scores_highest` with one sign turned round: `<` in place of `>`.

**4. Medium: `scores_average`.** Add the declaration to `scores.h`:

```c
/**
 * @brief Work out the average of the scores in an array.
 * @param scores The array of scores to average; it must hold at least one.
 * @param count How many scores the array holds.
 * @return The average score, with its fraction.
 */
float scores_average(const int scores[], int count);
```

Add the definition to `scores.c`:

```c
float scores_average(const int scores[], int count)
{
    return (float)scores_total(scores, count) / count;
}
```

In `main.c`, include `<stdio.h>` after the module's own header and add a helper above `main`:

```c
#include "scores.h"

#include <stdio.h>

/**
 * @brief Print the average of an array of scores to one decimal place.
 * @param scores The array of scores to average.
 * @param count How many scores the array holds.
 * @return Nothing.
 */
static void main_average(const int scores[], int count)
{
    printf("Average:  %.1f\n", scores_average(scores, count));
}
```

```c
int main(void)
{
    int scores[] = { 90, 72, 85, 60, 100 };
    int count = (int)(sizeof(scores) / sizeof(scores[0]));
    scores_report(scores, count);
    main_average(scores, count);
    main_rounds();
    scores_line();
    return 0;
}
```

The output after the first report:

```
Above 80: 3
Average:  81.4
```

407 ÷ 5 = 81.4. Without the `(float)` cast, both numbers would be `int`s, the division would throw the fraction away, and the answer would be 81. The `@param` says "it must hold at least one" because a count of zero would mean dividing by zero.

**5. Game: drones alive.** The function you already have is `scores_total`. Every element is 1 or 0, so their sum is the number of 1s. This is exactly how `drones_alive` in the finished game counts.

Add the declaration to `scores.h`:

```c
/**
 * @brief Set every element of the caller's own array to one value.
 * @param scores The array to fill.
 * @param count How many elements the array holds.
 * @param value The value to put in every element.
 * @return Nothing.
 */
void scores_fill(int scores[], int count, int value);
```

Add the definition to `scores.c`. There is no `const`, because it changes the array:

```c
void scores_fill(int scores[], int count, int value)
{
    for (int i = 0; i < count; i++) {
        scores[i] = value;
    }
}
```

In `main.c`, include `<stdio.h>` and add the helper:

```c
/**
 * @brief Count the drones alive, bring them all back, and count again.
 * @return Nothing.
 */
static void main_drones(void)
{
    int alive[] = { 1, 1, 0, 1, 0, 1, 1, 1 };
    int count = (int)(sizeof(alive) / sizeof(alive[0]));
    printf("Drones alive: %d\n", scores_total(alive, count));
    scores_fill(alive, count, 1);
    printf("Drones alive: %d\n", scores_total(alive, count));
}
```

```c
int main(void)
{
    int scores[] = { 90, 72, 85, 60, 100 };
    int count = (int)(sizeof(scores) / sizeof(scores[0]));
    scores_report(scores, count);
    main_drones();
    main_rounds();
    scores_line();
    return 0;
}
```

The output after the first report:

```
Drones alive: 6
Drones alive: 8
```

Six of the eight elements were 1. After `scores_fill`, all eight are. The `sizeof` formula is used inside `main_drones`, because that is the function where `alive` is made.

**6. Hard: a safe read.** Add the declaration to `scores.h`:

```c
/**
 * @brief Read one score, but only if its index is inside the array.
 * @param scores The array of scores to read from.
 * @param count How many scores the array holds.
 * @param index The index of the score that is wanted.
 * @return The score at that index, or -1 if the index is out of bounds.
 */
int scores_get(const int scores[], int count, int index);
```

Add the definition to `scores.c`:

```c
int scores_get(const int scores[], int count, int index)
{
    if (index < 0 || index >= count) {
        return -1;
    }
    return scores[index];
}
```

In `main.c`, include `<stdio.h>` and add a helper to test it:

```c
/**
 * @brief Try the safe read with one good index and two bad ones.
 * @param scores The array of scores to read from.
 * @param count How many scores the array holds.
 * @return Nothing.
 */
static void main_get(const int scores[], int count)
{
    printf("get 2:  %d\n", scores_get(scores, count, 2));
    printf("get 5:  %d\n", scores_get(scores, count, 5));
    printf("get -1: %d\n", scores_get(scores, count, -1));
}
```

```c
int main(void)
{
    int scores[] = { 90, 72, 85, 60, 100 };
    int count = (int)(sizeof(scores) / sizeof(scores[0]));
    scores_report(scores, count);
    main_get(scores, count);
    main_rounds();
    scores_line();
    return 0;
}
```

The output after the first report:

```
get 2:  85
get 5:  -1
get -1: -1
```

The test comes **before** the read. A bad index returns at once, so `scores[index]` is never reached with it. The real indexes are 0 to `count - 1`, so the bad ones are those below 0 or at `count` and above: `index < 0 || index >= count`. This is the check that C does not do for you. (It has one weakness: a real score of -1 looks the same as "out of bounds". That is fine for scores that are never negative.)

**7. Hard: column totals.** Add two declarations to `scores.h`, above `#endif`:

```c
/**
 * @brief Add up one column of the grid: every player's score for one round.
 * @param grid The grid: one row for each player, one column for each round.
 * @param round The index of the column to add up.
 * @return The sum of that round's scores.
 */
int scores_round(const int grid[SCORES_PLAYERS][SCORES_ROUNDS], int round);

/**
 * @brief Print one line holding the total of every column of the grid.
 * @param grid The grid: one row for each player, one column for each round.
 * @return Nothing.
 */
void scores_rounds(const int grid[SCORES_PLAYERS][SCORES_ROUNDS]);
```

Add the definitions to `scores.c`:

```c
int scores_round(const int grid[SCORES_PLAYERS][SCORES_ROUNDS], int round)
{
    int total = 0;
    for (int p = 0; p < SCORES_PLAYERS; p++) {
        total += grid[p][round];
    }
    return total;
}

void scores_rounds(const int grid[SCORES_PLAYERS][SCORES_ROUNDS])
{
    printf("Rounds:  ");
    for (int r = 0; r < SCORES_ROUNDS; r++) {
        printf("%4d", scores_round(grid, r));
    }
    printf("\n");
}
```

Call the new function from `main_rounds` in `main.c`:

```c
    scores_grid(rounds);
    scores_rounds(rounds);
```

The end of the output:

```
------------------------------
Player 0:  10  20  30  40  = 100
Player 1:   5   5   5   5  = 20
Player 2:   0  50   0  50  = 100
Rounds:    15  75  35  95
------------------------------
```

Check: 10 + 5 + 0 = 15, 20 + 5 + 50 = 75, 30 + 5 + 0 = 35, 40 + 5 + 50 = 95. In `scores_round` the **column** index stays fixed and the **row** index moves, so the loop walks down the grid and not along it. A column cannot be handed to `scores_total` the way a row can, because the elements of a column do not sit side by side in memory: they are four `int`s apart.
