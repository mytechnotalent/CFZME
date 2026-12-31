## Week 4

### Review answers

1. False is the number `0`. **Every** other number counts as true: `1`, `7`, `-1`, anything that is not zero. A comparison always gives exactly `1` for true and `0` for false.
2. A single `=` is **assignment**: it stores the value on the right in the variable on the left. A double `==` is **equality**: it asks whether two values are the same and changes nothing. `if (price = 0)` stores `0` in `price` and then uses that stored `0` as the condition. Zero is false, so the block never runs, and `price` has been overwritten. The compiler warns: `using the result of an assignment as a condition without parentheses`.
3. Exactly one block runs if the chain ends with an `else`, and at most one if it does not. It is the block of the **first** condition that is true, reading from the top. Every condition after it is skipped without being tested.
4. No. `5 < 5` is false, so a 5-year-old is not free. A value that sits right on the edge of a comparison is called a **boundary**. Boundaries are where `<` and `<=` disagree, so they must always be tested.
5. An early return is a `return` that leaves a function before its last line, as soon as one case is settled. It solves the problem of deeply nested `if`s: each check becomes one flat line at the top of the function (a guard), and the real work sits at the bottom, not buried several levels in.
6. The table for `&&` is true only when both sides are true. The table for `||` is false only when both sides are false.

   | `a` | `b` | `a && b` | `a \|\| b` |
   | --- | --- | -------- | ---------- |
   | 0 | 0 | 0 | 0 |
   | 0 | 1 | 0 | 1 |
   | 1 | 0 | 0 | 1 |
   | 1 | 1 | 1 | 1 |

7. Short-circuit evaluation means C stops working out a logical expression as soon as the answer is certain. In `a && b`, `b` is skipped when `a` is false, because the answer must be false. In `a || b`, `b` is skipped when `a` is true, because the answer must be true. If `b` is a function call, the function is not called.
8. The program **falls through**: it carries on running the statements of the next `case`, and the one after, until it meets a `break`, a `return` or the end of the `switch`.
9. `"down"`. The condition `0 > 0` is false, so the ternary gives the value after the `:`.
10. Health is taken away in small steps, and one step can carry it from just above zero to just below, without ever being exactly zero. A test for exactly zero would miss that, and the player would live on with negative health. Testing `> 0.0f` (and treating everything else as "out of health") catches zero and everything under it.

### Your Turn: worked solutions

**1. Easy: two more boundaries.** `main_tickets` in `main.c` becomes:

```c
void main_tickets(void)
{
    printf("--- Tickets ---\n");
    ticket_show(3);
    ticket_show(5);
    ticket_show(10);
    ticket_show(30);
    ticket_show(70);
    ticket_show(18);
    ticket_show(65);
}
```

The prediction: `18 < 18` is false, so an 18-year-old is passed on to `ticket_adult_price`, where `18 < 65` is true: `$12`. `65 < 65` is false, so a 65-year-old gets the `else`: `$6`. The ticket part of the output:

```
--- Tickets ---
Age 3: free
Age 5: $8
Age 10: $8
Age 30: $12
Age 70: $6
Age 18: $12
Age 65: $6
```

The body of `main_tickets` now has eight lines, which is the limit. A ninth call would have to go in a new helper.

**2. Easy: change a price.** One line in one file, `ticket.h`:

```c
#define TICKET_CHILD_PRICE 9
```

```
--- Tickets ---
Age 3: free
Age 5: $9
Age 10: $9
Age 30: $12
Age 70: $6
```

One file changed. Two lines of output changed: the 5-year-old and the 10-year-old both pay the child price. Because the header changed, `make` rebuilt the program.

**3. Medium: break it on purpose.** With `if (price = 0) {` in `ticket_show`, `make` prints:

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

and the program prints:

```
--- Tickets ---
Age 3: $0
Age 5: $0
Age 10: $0
Age 30: $0
Age 70: $0
```

In one sentence: the single `=` stores `0` in `price`, the stored `0` counts as false, so the `else` branch always runs and prints the `price` that was just set to zero. Even the 3-year-old's line is wrong: it says `$0` where it should say `free`.

**4. Medium: `ticket_is_low`.** Add to `ticket.h`:

```c
/** Health below this, but above zero, counts as low. */
#define TICKET_LOW_HEALTH 25
```

```c
/**
 * @brief Say whether the player is alive but low on health.
 * @param health The health the player has left.
 * @return One if the health is above zero and below the low mark, else zero.
 */
int ticket_is_low(int health);
```

Add to `ticket.c`:

```c
int ticket_is_low(int health)
{
    return health > 0 && health < TICKET_LOW_HEALTH;
}
```

`main_status` in `main.c` becomes:

```c
void main_status(void)
{
    printf("--- Game over? ---\n");
    ticket_status(80, 0);
    ticket_status(0, 0);
    ticket_status(-5, 0);
    ticket_status(80, 1);
    printf("%d\n", ticket_is_low(80));
    printf("%d\n", ticket_is_low(10));
    printf("%d\n", ticket_is_low(0));
}
```

The last lines of output:

```
Health 80, won 1: game over
0
1
0
```

Health 80 is above zero but not below 25: `1 && 0` is `0`. Health 10 passes both tests: `1`. Health 0 fails the first test, `0 > 0`, so the second test is never made (short-circuit) and the answer is `0`. This is the correct way to write the range that C will not let you write as `0 < health < 25`.

**5. Game: the door.** Add to `ticket.h`:

```c
/**
 * @brief Try a door and print what happens.
 * @param distance How far the player is from the door, in meters.
 * @param open One if the door is open now, else zero.
 * @return Nothing.
 */
void ticket_door(float distance, int open);
```

Add to `ticket.c`:

```c
void ticket_door(float distance, int open)
{
    if (!ticket_in_reach(distance)) {
        printf("Nothing happens.\n");
        return;
    }
    printf("%s\n", open ? "The door closes." : "The door opens.");
}
```

Add a helper to `main.c`, above `main`, and call it from `main` after `main_exit();`:

```c
/**
 * @brief Try a door from too far away, then shut, then open.
 * @return Nothing.
 */
void main_doors(void)
{
    ticket_door(5.0f, 0);
    ticket_door(1.0f, 0);
    ticket_door(1.0f, 1);
}
```

The three new lines of output:

```
Nothing happens.
The door opens.
The door closes.
```

The guard with `!` turns away the case where the door is out of reach, and the early return keeps the rest flat. The ternary chooses between two pieces of text, using `open` as a flag. This is the same decision as the game's `door_toggle_near`: no door in reach, do nothing; otherwise flip it.

**6. Hard: a teen ticket.** Add to `ticket.h`:

```c
/** Visitors this old or older, but under the adult age, pay the teen price. */
#define TICKET_TEEN_AGE 13
/** The price of a teen ticket, in dollars. */
#define TICKET_TEEN_PRICE 10
```

```c
/**
 * @brief Choose between the free, child and teen prices.
 * @param age The age of a visitor who is younger than 18, in years.
 * @return The ticket price in dollars; zero means free.
 */
int ticket_young_price(int age);
```

In `ticket.c`, add the new function and rewrite `ticket_price`:

```c
int ticket_young_price(int age)
{
    if (age < TICKET_FREE_AGE) {
        return 0;
    }
    else if (age < TICKET_TEEN_AGE) {
        return TICKET_CHILD_PRICE;
    }
    return TICKET_TEEN_PRICE;
}

int ticket_price(int age)
{
    if (age < TICKET_ADULT_AGE) {
        return ticket_young_price(age);
    }
    return ticket_adult_price(age);
}
```

In `main_tickets`, add `ticket_show(13);` and `ticket_show(17);` before `ticket_show(30);`. The ticket part of the output:

```
--- Tickets ---
Age 3: free
Age 5: $8
Age 10: $8
Age 13: $10
Age 17: $10
Age 30: $12
Age 70: $6
```

`ticket_price` now makes one decision, young or adult, and hands the rest to a helper either way. Five price bands, and no function is longer than seven lines. Ages 13 and 17 are the two edges of the new band, so they are the two to test.

**7. Hard: flatten it.** `ticket_price` becomes:

```c
int ticket_price(int age)
{
    if (age < TICKET_FREE_AGE) return 0;
    if (age < TICKET_ADULT_AGE) return TICKET_CHILD_PRICE;
    if (age < TICKET_SENIOR_AGE) return TICKET_ADULT_PRICE;
    return TICKET_SENIOR_PRICE;
}
```

The output of the program is exactly the same as before, all seventeen lines of it.

There is no `else` anywhere, and none is needed. Each `return` leaves the function, so a line can only be reached when every guard above it has failed. That is what `else` meant. Four prices now fit in four lines, which is why the game is written this way. `ticket_adult_price` is no longer called by `ticket_price`; you can leave it in the module or remove its declaration and definition.
