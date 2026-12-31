## Week 8

### Review answers

1. An **address** is the number that says where a byte, or a variable, is in memory. A **pointer** is a variable that holds an address.
2. `&` in front of a variable gives the address of that variable. `*` in front of a pointer follows the pointer: `*ptr` is the thing that `ptr` points at, and you can read it or write to it.
3. Between two values it **multiplies**: `coins * 10`. In a declaration, after a type, it says **"this variable is a pointer"**: `int *ptr`. In front of a pointer in ordinary code it **follows the pointer**: `*ptr = 75;`.
4. `heal_copy` takes `Hero hero`, a whole struct passed by value. At the call, every field of the caller's hero was copied into a new, separate hero that belongs to the function. The function added the points to that copy. When the function ended, the copy was thrown away, and the caller's hero had never been touched.
5. The argument of `heal_real` is `&hero`, an address, so what gets copied is the address. A copy of an address still leads to the same place. The function follows it and changes the one real hero.
6. `hero->health` means `(*hero).health`: follow the pointer `hero` to the struct, then pick the field `health`. Use `.` when the thing on the left is a struct. Use `->` when the thing on the left is a pointer to a struct.
7. It promises that the function will only read the hero that `hero` points at and will never change it. The **compiler** checks the promise: a line that writes through the pointer is an error (`cannot assign to variable 'hero' with const-qualified type`), and the program does not build.
8. A pointer to the array's **first item** arrives. The array itself is not copied. A pointer is one address and does not know how many items follow it, so the count must be passed as a separate argument or the function cannot know where to stop.
9. `squad[2]` is `*(squad + 2)`. `squad + 1` moves the address by **8 bytes**, because a `Hero` is 8 bytes (two `int` fields of 4 bytes each) and adding 1 to a pointer moves it on by one whole item.
10. `NULL` is the pointer value that means "points at nothing". It is the address zero. On a Mac, a program that follows a `NULL` pointer is stopped at once by macOS: it crashes with a segmentation fault (in LLDB, `EXC_BAD_ACCESS` with `address=0x0`). The command `bt` shows the call stack, and so which call passed the `NULL`.

### Your Turn: worked solutions

**1. Easy: heal by 80.** Two lines of `main_copy` change:

```c
    heal_copy(hero, 80);
```

```c
    heal_real(&hero, 80);
```

The four health numbers are 40, 120, 40 and 100:

```
--- 2. A copy cannot heal ---
Hero: 40 health, 2 potions
  inside heal_copy: 120 health
Hero: 40 health, 2 potions
--- 3. A pointer can ---
Hero: 100 health, 2 potions
```

The copy reached 120, because `heal_copy` does not clamp. It made no difference, since the copy was thrown away. The real hero went to 40 + 80 = 120 and `heal_clamp` pulled it back to 100.

**2. Easy: `heal_hurt`.** Add the declaration to `heal.h`, above `#endif`:

```c
/**
 * @brief Take health away from the caller's real hero, never below zero.
 * @param hero The hero to hurt.
 * @param points How much health to take away.
 * @return Nothing.
 */
void heal_hurt(Hero *hero, int points);
```

Add the definition to `heal.c`:

```c
void heal_hurt(Hero *hero, int points)
{
    hero->health = hero->health - points;
    if (hero->health < 0) {
        hero->health = 0;
    }
}
```

Add the scene to `main.c`, above `main`, and call `main_hurt();` from `main` before `return 0;`:

```c
/**
 * @brief Exercise 2. Hurt a hero by more health than they have.
 * @return Nothing.
 */
static void main_hurt(void)
{
    Hero hero = { 30, 0 };
    heal_title("6. Hurt");
    heal_hurt(&hero, 50);
    heal_show(&hero);
}
```

```
--- 6. Hurt ---
Hero: 0 health, 0 potions
```

30 - 50 is -20, and the `if` lifts it back to 0. The parameter is `Hero *hero` with no `const`, because the function changes the hero.

> `main` now has six lines in its body. As you add the scenes of exercises 4, 5 and 6, it would pass eight. When that happens, move the new calls into one more `static` function, such as `main_extra`, and call that from `main`.

**3. Medium: break it on purpose.**

Without the `&`, the compiler says:

```
main.c:42:15: error: passing 'Hero' (aka 'struct Hero') to parameter of incompatible type 'Hero *' (aka 'struct Hero *'); take the address with &
   42 |     heal_real(hero, 25);
      |               ^~~~
      |               &
```

It tells you what to do: "take the address with &". You passed a hero where the address of a hero was wanted.

With `hero->health = 0;` added to `heal_show`, the compiler says:

```
heal.c:48:18: error: cannot assign to variable 'hero' with const-qualified type 'const Hero *' (aka 'const struct Hero *')
   48 |     hero->health = 0;
      |     ~~~~~~~~~~~~ ^
heal.c:46:28: note: variable 'hero' declared const here
   46 | void heal_show(const Hero *hero)
      |                ~~~~~~~~~~~~^~~~
```

The word is `const`. The signature promised to only look, and the compiler holds the function to it.

**4. Medium: `heal_swap`.** In `heal.h`:

```c
/**
 * @brief Exchange the values of two whole numbers.
 * @param a The first number; set to the second.
 * @param b The second number; set to the first.
 * @return Nothing.
 */
void heal_swap(int *a, int *b);
```

In `heal.c`:

```c
void heal_swap(int *a, int *b)
{
    int keep = *a;
    *a = *b;
    *b = keep;
}
```

The scene in `main.c`:

```c
/**
 * @brief Exercise 4. Swap the health of two heroes.
 * @return Nothing.
 */
static void main_swap(void)
{
    Hero first = { 20, 1 };
    Hero second = { 80, 3 };
    heal_title("7. Swap");
    heal_show(&first);
    heal_show(&second);
    heal_swap(&first.health, &second.health);
    heal_show(&first);
    heal_show(&second);
}
```

```
--- 7. Swap ---
Hero: 20 health, 1 potions
Hero: 80 health, 3 potions
Hero: 80 health, 1 potions
Hero: 20 health, 3 potions
```

The extra variable `keep` is needed because `*a = *b;` wipes out the first value. Save it first, then put it into `*b`. Only the health was swapped. The potions stayed where they were, because `heal_swap` was given the addresses of the two `health` fields and nothing else. A swap cannot be written with plain `int` parameters: it would swap two copies.

**5. Medium: `heal_give`.** In `heal.h`:

```c
/**
 * @brief Move one potion from one hero's bag to another's.
 * @param from The hero who gives, or NULL.
 * @param to The hero who gets, or NULL.
 * @return One if a potion was moved, else zero.
 */
int heal_give(Hero *from, Hero *to);
```

In `heal.c`:

```c
int heal_give(Hero *from, Hero *to)
{
    if (from == NULL) return 0;
    if (to == NULL) return 0;
    if (from->potions == 0) return 0;
    from->potions = from->potions - 1;
    to->potions = to->potions + 1;
    return 1;
}
```

The scene in `main.c`:

```c
/**
 * @brief Exercise 5. Give potions: one that works, one bag empty, one with no hero.
 * @return Nothing.
 */
static void main_give(void)
{
    Hero rich = { 50, 1 };
    Hero poor = { 50, 0 };
    heal_title("8. Give");
    printf("potion given: %d\n", heal_give(&rich, &poor));
    printf("potion given: %d\n", heal_give(&rich, &poor));
    printf("potion given: %d\n", heal_give(NULL, &poor));
    heal_show(&rich);
    heal_show(&poor);
}
```

```
--- 8. Give ---
potion given: 1
potion given: 0
potion given: 0
Hero: 50 health, 0 potions
Hero: 50 health, 1 potions
```

The first call moves the potion. The second finds the bag empty. The third has no giver. All three checks come **before** the first line that changes anything, so a call that fails changes nothing at all. Both `NULL` checks come before `from->potions`, which follows a pointer. This scene has exactly eight lines in its body.

**6. Game: `heal_weakest`.** In `heal.h`:

```c
/**
 * @brief Find the hero with the lowest health in a squad.
 * @param squad The heroes.
 * @param count How many heroes there are.
 * @return A pointer to the weakest hero, or NULL if there are none.
 */
Hero *heal_weakest(Hero squad[], int count);
```

In `heal.c`:

```c
Hero *heal_weakest(Hero squad[], int count)
{
    Hero *weakest = NULL;
    for (int i = 0; i < count; i++) {
        if (weakest == NULL || squad[i].health < weakest->health) {
            weakest = &squad[i];
        }
    }
    return weakest;
}
```

The scene in `main.c`:

```c
/**
 * @brief Exercise 6. Heal only the weakest hero of a squad.
 * @return Nothing.
 */
static void main_weakest(void)
{
    Hero squad[HEAL_SQUAD] = { { 40, 2 }, { 15, 0 }, { 90, 1 } };
    Hero *weakest = heal_weakest(squad, HEAL_SQUAD);
    heal_title("9. Weakest");
    if (weakest != NULL) {
        heal_real(weakest, 50);
    }
    heal_list(squad, HEAL_SQUAD);
    printf("no heroes: %p\n", (void *)heal_weakest(squad, 0));
}
```

```
--- 9. Weakest ---
Hero: 40 health, 2 potions
Hero: 65 health, 0 potions
Hero: 90 health, 1 potions
no heroes: 0x0
```

A function can **return** a pointer: the return type is `Hero *`. The pointer starts as `NULL`, "no hero yet". The `||` means "or": take hero `i` if there is no weakest yet, **or** if this one has less health than the weakest so far. The `NULL` test is on the left of the `||` on purpose. C checks the left side first, and when it is true it does not look at the right side, so `weakest->health` is never reached while `weakest` is `NULL`. The second hero (15 health) is the weakest, and `heal_real(weakest, 50)` takes the pointer with no `&`, because it is a pointer already. The last line asks for the weakest of zero heroes and prints the answer with `%p`: `0x0`, which is `NULL`.

The engine's `door_nearest` hands back an index and uses -1 for "none". Handing back a pointer and using `NULL` for "none" is the other common way to do the same job.

**7. Hard: crash it, find it, fix it.** With `heal_real(NULL, 25);` in `main_copy`, LLDB stops here after `run`:

```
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
```

The stop reason is `EXC_BAD_ACCESS` at `address=0x0`. The place is `heal.c`, line 59. `frame variable` prints:

```
(Hero *) hero = NULL
(int) points = 25
```

and `bt` prints:

```
* thread #1, queue = 'com.apple.main-thread', stop reason = EXC_BAD_ACCESS (code=1, address=0x0)
   * frame #0: 0x0000000100000864 heal`heal_real(hero=0x0000000000000000, points=25) at heal.c:59:26
     frame #1: 0x0000000100000600 heal`main_copy at main.c:42:5
     frame #2: 0x00000001000004d0 heal`main at main.c:83:5
     frame #3: 0x0000000198774f90 dyld`start + 6652
```

(The long `0x` numbers will be different on your Mac.) The crash is in `heal_real`. The call that passed `NULL` is in `main_copy`, at `main.c` line 42.

The fix is a guard as the first line of `heal_real`:

```c
void heal_real(Hero *hero, int points)
{
    if (hero == NULL) return;
    hero->health = hero->health + points;
    heal_clamp(&hero->health);
}
```

In a `void` function, `return;` with no value means "end the function now." With the guard in place, the same `heal_real(NULL, 25);` call no longer crashes. It simply does nothing:

```
--- 2. A copy cannot heal ---
Hero: 40 health, 2 potions
  inside heal_copy: 65 health
Hero: 40 health, 2 potions
--- 3. A pointer can ---
Hero: 40 health, 2 potions
```

The hero still has 40 health after scene 3, because nobody was healed. Change the Doxygen comment in `heal.h` to match (`@param hero The hero to heal, or NULL for no hero.`), put the call back to `&hero`, and clean up with `rm -rf heal heal.dSYM`.
