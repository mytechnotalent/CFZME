## Week 9

### Review answers

1. A string is an **array of `char`** with a **zero byte** (`'\0'`) after the last character. The characters are the text. The zero byte marks where the text ends.
2. **8 bytes.** It has 7 characters (`Y`, `O`, `U`, a space, `W`, `I`, `N`), and the compiler adds one zero byte after them.
3. `'A'` in single quotes is one `char`: one byte that holds the number 65. `"A"` in double quotes is a string: an array of two bytes, the letter and then the zero byte. `'A'` is printed with `%c`, and `"A"` with `%s`.
4. `char name[16] = "Ada";` makes an array of 16 bytes of your own and copies the text into it. You may change those bytes. `const char *name = "Ada";` makes only a pointer, 8 bytes, that holds the address of a literal stored inside the program. That text is read-only, so you may not change it. You may change the array.
5. `sizeof name` gives **16**: the room, the number of bytes in the array. `strlen(name)` gives **3**: the length of the text, the number of characters before the zero byte.
6. In `a == b`, each array name stands for the address of its first box, so `==` asks "are these the same place in memory?" Two arrays are two places, so the answer is always no, whatever the text. Use **`strcmp(a, b)`**, which compares the characters one by one. It hands back **`0`** when the two strings are the same.
7. A buffer overflow is writing more bytes into a buffer than it has room for. The extra bytes land in the memory after the buffer and damage what was there. `strcpy` can cause one because it copies until the **source** ends and is never told how big the **destination** is.
8. If the source has as many characters as the limit, or more, `strncpy` fills the buffer with characters and writes **no zero byte**, so the result is not a proper string. The habit: copy at most `size - 1` characters, then put the zero byte in the last box yourself.

   ```c
   strncpy(dest, src, size - 1);
   dest[size - 1] = '\0';
   ```

9. `snprintf` does the job of `printf`, but writes the finished text into a buffer as a string instead of onto the screen. It promises never to write more than the size you give it, and always to write the zero byte.
10. The **new-line character**, `'\n'`, from the Return key. To remove it, find the last character of the string, and if it is `'\n'`, put a zero byte over it. That is what `greeting_trim` does.

### Your Turn: worked solutions

The exercises that need new calls put them in a helper called `main_extra`, which is called from the last line of `main_ask`:

```c
static void main_ask(void)
{
    char name[GREETING_NAME_SIZE];
    printf("== Reading a line ==\n");
    greeting_ask(name, GREETING_NAME_SIZE);
    greeting_hello(name);
    main_extra();
}
```

`main_extra` is written above `main_ask` in the file, so that the compiler has seen it before the call. It grows by a few lines with each exercise. Its final form is shown at the end.

**1. Easy: your own name.** With the name `Kevin`, one line of `main_bytes` changes:

```c
    char name[GREETING_NAME_SIZE] = "Kevin";
```

The prediction: 5 letters, so 5 lines for the letters and 1 for the zero byte, 6 in all. Both lengths will be 5.

```
== A string is bytes ==
Text: Kevin
  [0] 'K' = 75
  [1] 'e' = 101
  [2] 'v' = 118
  [3] 'i' = 105
  [4] 'n' = 110
  [5] '\0' = 0
Length by hand: 5
Length by strlen: 5
```

The capital `K` is 75. The small letters are all above 96. The zero byte is in box 5, the box whose index is the length.

**2. Easy: a name that fits.** One line of `main_copy` changes:

```c
    greeting_copy(name, GREETING_NAME_SIZE, "Maximilian");
```

```
Short name: Grace
Long name:  Maximilian (10 kept)
```

It is not cut. `Maximilian` has 10 characters, and with its zero byte it needs 11 bytes. The buffer has 16. `greeting_copy` only cuts when the text is longer than `size - 1`, which is 15.

**3. Medium: `greeting_count`.** Add the declaration to `greeting.h`, above `#endif`:

```c
/**
 * @brief Count how many times one letter appears in a string.
 * @param text The string to search.
 * @param letter The character to look for.
 * @return How many times the letter was found.
 */
int greeting_count(const char *text, char letter);
```

Add the definition to `greeting.c`:

```c
int greeting_count(const char *text, char letter)
{
    int count = 0;
    for (int i = 0; text[i] != '\0'; i++) {
        if (text[i] == letter) count++;
    }
    return count;
}
```

It is the same walk as `greeting_length`, but it only counts the boxes that hold `letter`. Two `char` values **can** be compared with `==`, because a `char` is a number. It is whole strings that cannot.

The call in `main_extra`:

```c
    printf("s in Mississippi: %d\n", greeting_count("Mississippi", 's'));
```

```
s in Mississippi: 4
```

**4. Medium: lower-casing.** Add to `greeting.h`:

```c
/**
 * @brief Turn one capital letter into its small letter.
 * @param c The character to change.
 * @return The small letter, or the same character if it was not a capital.
 */
char greeting_lower_char(char c);

/**
 * @brief Turn every capital letter of a string into a small letter.
 * @param text The string to change in place.
 * @return Nothing.
 */
void greeting_lower(char *text);
```

Add to `greeting.c`:

```c
char greeting_lower_char(char c)
{
    if (c >= 'A' && c <= 'Z') return c - 'A' + 'a';
    return c;
}

void greeting_lower(char *text)
{
    for (int i = 0; text[i] != '\0'; i++) {
        text[i] = greeting_lower_char(text[i]);
    }
}
```

The math is the mirror of upper-casing: the distance from `'A'`, added to `'a'`. The test in `main_extra` uses an **array**, because the function changes the string:

```c
    char word[GREETING_NAME_SIZE] = "GAME OVER";
    greeting_lower(word);
    printf("Whispered: %s\n", word);
```

```
Whispered: game over
```

**5. Medium: shrink a buffer.** With `#define GREETING_LINE_SIZE 16` in `greeting.h`, the fifth demo prints:

```
== Building text from numbers ==
Pieces: 0 / 3  
Pieces: 2 / 3  
```

Each line is cut to 15 characters: `Pieces: 0 / 3` and two of the three spaces that follow it. The sixteenth byte is the zero byte. The word `Drones` and its number did not fit.

The program does **not** crash. `snprintf` was told the size, and it kept inside it. This also shows why the buffer and the size passed to the function should come from the same constant: one edit changed both, so they still agreed. Put the number back to `48`.

**6. Game: health and score as text.** Add to `greeting.h`:

```c
/**
 * @brief Build the game's health and score line from two numbers.
 * @param line The buffer to build the text in.
 * @param size How many bytes the buffer holds.
 * @param health The player's health, from 0 to 100.
 * @param score The player's score.
 * @return Nothing.
 */
void greeting_status(char *line, int size, int health, int score);
```

Add to `greeting.c`:

```c
void greeting_status(char *line, int size, int health, int score)
{
    snprintf(line, size, "Health: %d   Score: %d", health, score);
}
```

In `main_extra`:

```c
    char line[GREETING_LINE_SIZE];
    greeting_status(line, GREETING_LINE_SIZE, 60, 100);
    printf("%s\n", line);
```

```
Health: 60   Score: 100
```

The finished game builds its score text the same way, with `TextFormat("Score: %d", game->score)`.

**7. Hard: reverse in place.** Add the declaration to `greeting.h`:

```c
/**
 * @brief Turn a string back to front, in place.
 * @param text The string to reverse.
 * @return Nothing.
 */
void greeting_reverse(char *text);
```

Add the private helper near the top of `greeting.c`, with its comment above it:

```c
/**
 * @brief Swap the characters that two pointers point at.
 * @param a The first character.
 * @param b The second character.
 * @return Nothing.
 */
static void greeting_swap(char *a, char *b)
{
    char keep = *a;
    *a = *b;
    *b = keep;
}
```

And the function itself:

```c
void greeting_reverse(char *text)
{
    int first = 0;
    int last = greeting_length(text) - 1;
    while (first < last) {
        greeting_swap(&text[first], &text[last]);
        first++;
        last--;
    }
}
```

`first` starts at box 0 and `last` at the last character, the box just before the zero byte. Each turn swaps the two characters and moves both indexes one step toward the middle. The loop ends when they meet or cross. The zero byte is never moved: it stays at the end, where it belongs.

`greeting_swap` takes two pointers, as in Week 8, so that it can change the caller's two boxes. `&text[first]` is the address of one box of the array. With the three lines of the swap written out inside the loop, `greeting_reverse` would be nine lines long, one more than the rule allows. The helper brings it down to seven, and gives the swap a name.

The test, in a helper of its own:

```c
/**
 * @brief Reverse two words and print them.
 * @return Nothing.
 */
static void main_reverse(void)
{
    char word[GREETING_NAME_SIZE] = "drone";
    char even[GREETING_NAME_SIZE] = "door";
    greeting_reverse(word);
    greeting_reverse(even);
    printf("Reversed: %s and %s\n", word, even);
}
```

```
Reversed: enord and rood
```

`drone` has five letters, so the middle one, `o`, stays where it is: when `first` and `last` are both 2, the test `first < last` is false and the loop ends. `door` has four letters, so every one of them moves.

**`main_extra` in its final form.** With exercises 3, 4, 6 and 7 in place, it is exactly eight lines:

```c
/**
 * @brief Try the functions written for the Your Turn exercises.
 * @return Nothing.
 */
static void main_extra(void)
{
    char word[GREETING_NAME_SIZE] = "GAME OVER";
    char line[GREETING_LINE_SIZE];
    printf("s in Mississippi: %d\n", greeting_count("Mississippi", 's'));
    greeting_lower(word);
    printf("Whispered: %s\n", word);
    greeting_status(line, GREETING_LINE_SIZE, 60, 100);
    printf("%s\n", line);
    main_reverse();
}
```

`main_reverse` is written above `main_extra`, and `main_extra` above `main_ask`. The end of the program's output, with the name `Kevin` typed at the question:

```
What is your name? Kevin
Hello, Kevin! Welcome to C.
s in Mississippi: 4
Whispered: game over
Health: 60   Score: 100
Reversed: enord and rood
```
