# Week 31: Make It Yours: Modding the Game and Where to Go Next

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

- Change a finished game **safely**, in a copy, one small change at a time
- Use `git` for the first time: `init`, `status`, `diff`, `commit` and `restore`
- Read a **diff**, the list of lines that a change added and took away
- **Tune** the game's numbers and say what each one does to the way the game feels
- Add a drone without breaking memory, and say exactly what goes wrong if you forget `DRONE_MAX`
- Add a **sprint** key, a **clock** on the screen and a **best time** on the win screen, all inside the eight-line rule
- Add a **pause** key, and see why it needs one new function
- Draw a **radar** that turns with you, with a little vector math you already know
- Choose where to go next: more C, more raylib, more Blender, and the author's other courses

This week belongs to **Chapter 31: Make it yours** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 30

Last week you walked through the whole finished engine in the folder `engine`, one module at a time.

- A **module** is one `.h` file and one `.c` file with one job. The engine has ten of them, plus `main.c`.
- `main.c` is four calls: `game_start`, `game_run`, `game_stop`, `return 0`.
- `game.c` is the only file that knows about all the others. Each frame it calls `game_update` and then `game_draw`.
- Every module keeps its numbers in `#define` lines at the top of its header, and its starting positions in a `static const` table at the top of its `.c` file.

```
                              main.c
                                 |
                              game.c   <-- the only file that sees everything
                                 |
   +--------+--------+-------+---+---+--------+--------+---------+
   |        |        |       |       |        |        |         |
 world   player    door    item     sfx     drone   weapon   effects
   |                 |                        |
   +------ box ------+------------------------+
```

| Module | Its job | Its numbers live in |
| ------ | ------- | ------------------- |
| `box` | Push a circle out of a rectangle, and test a line against one | none |
| `world` | Load and draw the level; the table of solid boxes | `world.c` |
| `player` | Stand, turn, walk, and give the camera | `player.h` |
| `door` | Four sliding doors | `door.h`, `door.c` |
| `item` | Three pieces to pick up | `item.h`, `item.c` |
| `sfx` | Seven sounds | none |
| `drone` | Eight hunter drones | `drone.h`, `drone.c` |
| `weapon` | The shotgun's two timers | `weapon.h` |
| `effects` | The fire blasts | `effects.h` |
| `game` | Tie it all together: update, draw, win, lose | `game.h`, `game.c` |

That map is what makes this week possible. You do not need to remember the whole engine to change it. You need to know **which file owns the thing you want to change**. The table tells you.

This is the last week of the book. There is no new part of C in it. The new skill is the one that every programmer uses every working day: changing code that already works, without breaking it.

---

## Part 1: The Method

### What is a mod?

A **mod** (short for *modification*) is a change you make to a game that already exists. Making the drones faster is a mod. Adding a clock to the screen is a mod.

Mods are the best way to keep learning, for one reason: the game already runs. When you change one thing and something breaks, you know where to look.

### What is the loop?

Every mod in this week is made the same way. Six steps, in a circle:

```
        +-----------------------------------------------------+
        |                                                     |
        v                                                     |
   +---------+    +---------+    +--------+    +---------+    |
   | 1 COPY  |--->| 2 CHANGE|--->| 3 BUILD|--->| 4 PLAY  |    |
   | (once)  |    | one     |    |  make  |    | ./engine|    |
   +---------+    | thing   |    +--------+    +---------+    |
                  +---------+                       |         |
                       ^                            v         |
                       |                      +-----------+   |
                       |                      | 5 MEASURE |   |
                       |                      | a number  |   |
                       |                      +-----------+   |
                       |                            |         |
                       |              +-------------+------+  |
                       |              |                    |  |
                       |              v                    v  |
                       |        +-----------+        +----------+
                       +--------| 6b UNDO   |        | 6a KEEP  |
                                | restore   |        | commit   |
                                +-----------+        +----------+
```

| Step | What you do | Why |
| ---- | ----------- | --- |
| 1. Copy | Copy the engine's code to your own folder. Once. | The original stays safe. You can always look at it, or start again. |
| 2. Change | Change **one** thing. | If it breaks, there is only one suspect. |
| 3. Build | `make`. Fix every warning. | A warning is the compiler telling you about a bug for free. |
| 4. Play | Run it and try the thing you changed. | Code that compiles is not yet code that works. |
| 5. Measure | Get a **number**: seconds, meters, shots. | "It feels better" is easy to fool yourself with. A number is not. |
| 6. Keep or undo | Save the change, or throw it away. | Then the next change starts from a clean, working game. |

The rule that matters most is in step 2. **One thing.** If you change the drone speed, the door speed and the health all at once, and the game is now too hard, you do not know which change did it.

### Step 1: Make your copy

Open the Terminal and go to the course folder. Make a new folder called `mygame` beside `engine`, and copy the code into it:

```
cd ~/CFZME
mkdir mygame
cp engine/*.c engine/*.h engine/Makefile engine/build.sh mygame/
cd mygame
```

| Piece | What it does |
| ----- | ------------ |
| `mkdir mygame` | Makes the empty folder. |
| `cp` | Copies files. |
| `engine/*.c engine/*.h` | Every file in `engine` whose name ends in `.c` or `.h`. The `*` stands for "any name". |
| `engine/Makefile engine/build.sh` | The two build files. |
| `mygame/` | Where the copies go. |

You copied the **code** and left the big files behind. The models, textures, sounds and shaders are 160 megabytes, and you are not going to change them today. Your game will read them from `engine`, the same way every week's program has since Week 18.

For that, your copy needs the one line that every week's `main.c` has had. Open `mygame/main.c` and add it as the second line of `main`:

```c
int main(void)
{
    Game game;
    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

`GetApplicationDirectory()` gives the folder your program is in. `TextFormat` glues `../engine` on the end. `ChangeDirectory` makes that the working directory. So `assets/level.glb` is found in `engine/assets`, wherever you start the program from.

Now build and run. The program is still called `engine`, because the `Makefile` you copied says `PROGRAM := engine`:

```
make
./engine
```

It is the finished game, running from your own folder. Press **Esc** to quit.

> **Watch out:** the folder must be **beside** `engine` and `lib`, inside `CFZME`. The `Makefile` looks for raylib in `../lib`, and `main.c` looks for the assets in `../engine`. If you put `mygame` somewhere else, both of those miss.

### What is git?

Step 6 says "keep or undo". To undo a change you must remember what the code was before. You could make a copy of the folder before every change: `mygame2`, `mygame3`, `mygame-works`, `mygame-works-really`. Everybody tries this once. It ends in a mess.

**git** is a program that remembers for you. It came with the Command Line Tools in Week 1, and you used it once already, to download this course (`git clone`). git keeps a history of your folder as a row of **commits**. A **commit** is a saved snapshot of all your files at one moment, with a short note from you.

```
   commit 1              commit 2              commit 3            your files now
 +-------------+       +-------------+       +-------------+      +--------------+
 | The engine, |  -->  | Sprint with |  -->  | A clock on  |  --> | (a change you|
 | unchanged   |       | Shift       |       | the HUD     |      |  are trying) |
 +-------------+       +-------------+       +-------------+      +--------------+
                                                                    keep? commit
                                                                    undo? restore
```

A folder with a git history is called a **repository**, or **repo** for short.

You need only five git commands this week:

| Command | What it does | When you use it |
| ------- | ------------ | --------------- |
| `git init` | Starts a history in this folder | Once |
| `git status` | Lists the files that changed since the last commit | Any time you are not sure |
| `git diff` | Shows the lines that changed | Before you keep a change |
| `git add` + `git commit` | Saves a snapshot | When a change works |
| `git restore` | Puts a file back the way the last commit had it | When a change does not work |

### `git init`: start the history

Inside `mygame`:

```
git init
```

git makes a hidden folder called `.git` inside `mygame`. The whole history lives in there. Your own files are not touched.

Tell git who you are. It writes this on every commit. You only do it once on a Mac:

```
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Use your own name and e-mail between the quotes.

### What is `.gitignore`?

There is one file in `mygame` that git should **not** remember: the program `engine` that `make` builds. It is made from the code, so you can always make it again. Saving it would only fill the history with big files.

A file called `.gitignore` lists the names git should leave alone. Make it with one line in it:

```
echo "engine" > .gitignore
```

`echo` prints its words. The `>` sends them into a file and not onto the screen. The dot at the start of `.gitignore` makes the file hidden in the Finder, the same as `.git`.

### `git add` and `git commit`: save a snapshot

Saving has two steps. First you say **which** files go into the snapshot. Then you take it.

```
git add .
git commit -m "The engine, unchanged"
```

| Piece | What it does |
| ----- | ------------ |
| `git add .` | Puts every file in this folder on the list for the next snapshot. The `.` means "this folder". Files named in `.gitignore` are skipped. |
| `git commit` | Takes the snapshot. |
| `-m "..."` | The **message**: a short note that says what this snapshot is. |

git answers with the number of files it saved. That is commit 1. Whatever you do now, you can get back to it.

> **Watch out:** if you leave out `-m "..."`, git opens a text editor called `vi` and waits for a message. To get out of it without saving, type `:q!` and press Return. Then run the command again with `-m`.

### `git status` and `git diff`: what did I change?

Change something small. Open `drone.h` and make `DRONE_SPEED` `2.6f`. Save the file. Now ask git:

```
git status
```

git lists `drone.h` under the words "Changes not staged for commit" and marks it `modified`. One file, and it is the one you meant. If a file you did **not** mean to touch is on that list, you have just caught a mistake.

Now ask for the lines:

```
git diff
```

git prints a **diff**: only the lines that are different, with a few unchanged lines around them so you can see where you are. This is the diff for that change:

```diff
--- a/drone.h
+++ b/drone.h
@@ -18,7 +18,7 @@
 /** The most drones the level can hold. */
 #define DRONE_MAX 8
 /** How fast a drone flies toward the player, in meters each second. */
-#define DRONE_SPEED 1.3f
+#define DRONE_SPEED 2.6f
 /** The height a drone hovers at, in meters. */
 #define DRONE_FLY_Y 1.4f
 /** How close a drone flies before it holds and hovers, in meters. */
```

| Mark | What it means |
| ---- | ------------- |
| `--- a/drone.h` | The old file: the one in the last commit. |
| `+++ b/drone.h` | The new file: the one on your disk now. |
| `@@ -18,7 +18,7 @@` | Where you are. The old part starts at line 18 and is 7 lines long. The new part starts at line 18 and is 7 lines long. |
| A line that starts with a space | Unchanged. It is there to show the place. |
| A line that starts with `-` | Taken away. It was in the old file. |
| A line that starts with `+` | Added. It is in the new file. |

A changed line shows as a pair: one `-` line and one `+` line. Every mod in this week is shown to you as a diff, so read this one until it is easy. (git puts two more lines above the `---` line, naming the file and its version. You can skip them.)

> **Try it:** press **q** if `git diff` shows a `:` at the bottom of the screen and waits. A long diff is shown one page at a time, and **q** leaves it.

### `git restore`: undo

You tried the fast drones. Say you do not like them. Put the file back:

```
git restore drone.h
```

`drone.h` is now exactly as it was in the last commit. Run `git status` again and git says there is nothing to commit. The change is gone.

> **Watch out:** `git restore` throws your change away for good. There is no undo for the undo. If there is any chance you want the change later, commit it first.

### Keep: commit again

If you **do** like a change, save it, with a message that says what it does:

```
git add .
git commit -m "Drones fly at 2.6 m/s"
```

To see your history, newest first:

```
git log --oneline
```

One line for each commit: a short code that names it, then your message.

> **Look deeper:** git can do much more: go back to any old commit, keep two versions side by side as **branches**, and send your history to a website such as GitHub so it is safe if your Mac breaks. You do not need any of that today. Five commands are enough to mod a game.

### The whole loop, in commands

```
(edit one thing)
make                     build; fix every warning
./engine                 play; measure
git diff                 read what you changed
git add .                keep it ...
git commit -m "..."
git restore FILE         ... or undo it
```

---

## Part 2: Mod 1: Tuning the Numbers

### What is tuning?

**Tuning** is changing the numbers of a game until it feels right. No new code. Just numbers. It is the easiest mod there is, and game makers spend more time on it than on anything else.

A number that you tune is called a **constant**: a value with a name that does not change while the program runs. The engine keeps its constants in `#define` lines. Here are four that change the feel of the game the most:

| Constant | File | Value | What it sets |
| -------- | ---- | ----- | ------------ |
| `DRONE_SPEED` | `drone.h` | `1.3f` | How fast a drone flies, in meters each second |
| `WEAPON_COOLDOWN` | `weapon.h` | `0.55f` | The seconds between two shots |
| `HEALTH_MAX` | `game.h` | `100` | The health you start with |
| (no name) | `door.c` | `4.0f` | How fast a door slides |

The last one has no name. You will fix that.

### How were the numbers below measured?

Step 5 of the loop says: get a number. Playing with a stopwatch works, but your hands are not steady enough to tell 0.18 seconds from 0.35.

So the numbers in this part were measured by a small test program. It calls the engine's own functions (`drones_update`, `weapon_tick`, `doors_update`) in a loop, with `dt` set to exactly 1/60 of a second, and counts. No window opens. The player stands still at the start, at (0, 0), and all four doors are shut. You can do this because of how the engine is built: the drone, weapon and door modules do not need a window. They are only arithmetic.

### Drone speed

```diff
--- a/drone.h
+++ b/drone.h
@@ -18,7 +18,7 @@
 /** The most drones the level can hold. */
 #define DRONE_MAX 8
 /** How fast a drone flies toward the player, in meters each second. */
-#define DRONE_SPEED 1.3f
+#define DRONE_SPEED 2.6f
 /** The height a drone hovers at, in meters. */
 #define DRONE_FLY_Y 1.4f
 /** How close a drone flies before it holds and hovers, in meters. */
```

One line. `1.3f` becomes `2.6f`, twice as fast.

The two drones in room A start 5.83 m from you. A drone can hurt you from `DRONE_TOUCH`, which is 1.75 m. So each drone has about 4.1 m to fly before it starts to hurt.

| `DRONE_SPEED` | First touch after | Dead after (standing still) | How it feels |
| ------------- | ----------------- | --------------------------- | ------------ |
| `0.65f` | 6.48 s | 11.02 s | Sleepy. You can walk away from everything. |
| `1.3f` (the engine) | 3.25 s | 7.78 s | Tense but fair. You walk at 4.0, so you can always get away. |
| `2.6f` | 1.62 s | 6.15 s | Urgent. You must shoot first and look second. |
| `4.0f` | 1.07 s | 5.60 s | The same speed as you. You can never get away by walking. |

Look at the last two columns together. Halving the speed added 3.2 seconds to your life. Doubling it took only 1.6 away. That is because the time has two parts: the flight, which the speed changes, and the 4.5 seconds it takes two touching drones to drain 100 health at 22 a second, which the speed does not change.

> **Stop and predict:** `PLAYER_SPEED` is `4.0f`. What is the most important thing about a drone speed of `4.0f` or more?

A drone as fast as you can never be left behind. The game stops being about moving and becomes only about shooting. That is a **design** fact, and you found it with one number.

### Weapon cooldown

```diff
--- a/weapon.h
+++ b/weapon.h
@@ -12,7 +12,7 @@
 #define WEAPON_H
 
 /** The seconds that must pass between two shots. */
-#define WEAPON_COOLDOWN 0.55f
+#define WEAPON_COOLDOWN 1.0f
 /** How long the muzzle flash shows after a shot, in seconds. */
 #define WEAPON_MUZZLE 0.06f
 
```

`WEAPON_COOLDOWN` is the time `weapon_shoot` puts on the timer. `weapon_ready` says no until `weapon_tick` has counted it back down to zero.

| `WEAPON_COOLDOWN` | Shots in 10 seconds | How it feels |
| ----------------- | ------------------- | ------------ |
| `0.25f` | 38 | A machine gun. Drones stop being a danger. |
| `0.55f` (the engine) | 19 | A pump shotgun. A miss costs you something. |
| `1.0f` | 10 | Heavy. Every shot is a decision. |

> **Stop and predict:** 10 seconds divided by 0.55 is 18.2. Why does the table say 19 and not 18?

The first shot costs no wait. It is fired at time 0, and then one more each 0.55 seconds. Count the posts, not the gaps between them.

A second thing changes that you may not expect. In `game_gun_pos` the gun's kick is drawn from the same timer:

```c
    float reach = 0.42f - game->weapon.cooldown * 0.06f;
```

With a cooldown of `1.0f` the gun is pulled back by 0.06 m and slides forward for a whole second. With `0.25f` it barely moves. One number, two effects. Always search for a constant's name before you change it, to see who else reads it:

```
grep -n WEAPON_COOLDOWN *.c *.h
grep -n "weapon.cooldown" *.c
```

`grep -n` prints every line that holds the word, with its file and line number.

### Health

```diff
--- a/game.h
+++ b/game.h
@@ -22,7 +22,7 @@
 #include "weapon.h"
 
 /** The health the player starts with and tops out at. */
-#define HEALTH_MAX 100
+#define HEALTH_MAX 200
 
 /** @brief Everything the running game holds. */
 typedef struct Game {
```

| `HEALTH_MAX` | Dead after (standing still) | Width of the red bar at full health |
| ------------ | --------------------------- | ----------------------------------- |
| `50` | 5.52 s | 100 pixels |
| `100` (the engine) | 7.78 s | 200 pixels |
| `200` | 12.33 s | 400 pixels |

The middle column is what you wanted. The last column is a bug you just made.

Look at how the bar is drawn in `game_hud_status`:

```c
    DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });
    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
    DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
```

The dark background is 204 pixels wide. The red bar is `2.0f * health` pixels wide. With 100 health that is 200 pixels, which fits. With 200 health it is 400 pixels. The red bar runs out of its background and across the word `Score`, which starts at pixel 240.

The `2.0f` is a **magic number**: a bare number in the code whose meaning you have to guess. Here it quietly means "200 pixels divided by 100 health". It was only right while `HEALTH_MAX` was 100. The fix is to say what you mean:

```diff
--- a/game.c
+++ b/game.c
@@ -482,7 +482,7 @@
 static void game_hud_status(Game *game)
 {
     DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });
-    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
+    DrawRectangle(22, 88, (int)(200.0f * game->health / HEALTH_MAX), 16, (Color){ 220, 70, 60, 255 });
     DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
     if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });
 }
```

| Piece | What it does |
| ----- | ------------ |
| `game->health / HEALTH_MAX` | How full the bar is, from 0.0 to 1.0. `health` is a `float`, so this is a real division, not a whole-number one. |
| `200.0f * ...` | That fraction of the bar's 200 pixels. |
| `(int)(...)` | `DrawRectangle` wants whole pixels. |

Now the bar is 200 pixels wide at full health, whatever `HEALTH_MAX` is. With both changes the game builds with no warnings and the bar fits.

> **Watch out:** this is the most common way a tuning change goes wrong. Two numbers in two places were secretly tied together. Changing one broke the other. When you change a constant, play long enough to look at everything it touches.

### Door speed

The door's speed is the `4.0f` in `door_step`, in `door.c`:

```c
    door->open += (goal - door->open) * fminf(1.0f, dt * 4.0f);
```

Before you tune a magic number, give it a name. Two small changes:

```diff
--- a/door.h
+++ b/door.h
@@ -25,6 +25,8 @@
 #define DOOR_SLAB_Y 1.5f
 /** How near the player must be to toggle a door, in meters. */
 #define DOOR_RANGE 2.6f
+/** How fast a door eases toward its target; bigger is quicker. */
+#define DOOR_RATE 4.0f
 
 /** @brief One sliding door in a doorway. */
 typedef struct Door {
--- a/door.c
+++ b/door.c
@@ -80,7 +80,7 @@
 static void door_step(Door *door, float dt)
 {
     float goal = (float)door->target;
-    door->open += (goal - door->open) * fminf(1.0f, dt * 4.0f);
+    door->open += (goal - door->open) * fminf(1.0f, dt * DOOR_RATE);
 }
 
 void doors_init(Door doors[], int *count)
```

The game behaves exactly as before. That is the point. A change that only makes the code clearer, and changes nothing the player can see, is called a **refactor**. Build, play, see that nothing changed, and commit it **by itself**. Then tune.

| `DOOR_RATE` | You can walk through after | Looks fully open after | How it feels |
| ----------- | -------------------------- | ---------------------- | ------------ |
| `1.0f` | 0.70 s | 4.58 s | A bank vault. You wait at every door. |
| `2.0f` | 0.35 s | 2.27 s | Heavy, but it does not stop you. |
| `4.0f` (the engine) | 0.18 s | 1.12 s | Quick. You hardly break your stride. |
| `8.0f` | 0.08 s | 0.55 s | Snappy. |
| `16.0f` | 0.05 s | 0.25 s | It jumps. You stop seeing a door move at all. |

"Walk through" is the moment `open` passes 0.5, where `doors_collide` stops pushing you back. "Looks fully open" is `open` at 0.99.

The door matters more than it seems, because of the drones. A drone cannot pass a shut door. So a slow door is a longer wait for you, and it is also a longer time in which the drones behind it are held back. Slow doors make the game slower **and** safer.

### What you learned from four numbers

1. One number can have two effects (`WEAPON_COOLDOWN` and the gun's kick).
2. Two numbers can be secretly tied together (`HEALTH_MAX` and the bar).
3. A number with no name is hard to find and hard to trust. Name it first, as its own commit.
4. A table of values you tried is worth keeping. Next month you will not remember why you chose 1.3.

---

## Part 3: Mod 2: More Drones, New Start Spots

### Where do the drones start?

In a table at the top of `drone.c`:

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

Each row is one drone: its X, its height, its Z. Eight rows, eight drones. `drones_init` counts the rows with `sizeof`, so the count is never typed by hand:

```c
    *count = (int)(sizeof(DRONE_START) / sizeof(DRONE_START[0]));
```

So to add a drone you add a row. That is nearly true. The part that is not true is the most important lesson of this week.

### What is mirrored symmetry?

Look at the pairs. In room A the drones are at X = -3 and X = +3, with the same Z. Room A's center is at X = 0. Each drone is the other's reflection in a mirror standing on the room's center line. That is **mirrored symmetry**.

```
        room A, from above                     room C, from above

   +---------------------------+         +---------------------------+
   |                           |         |             o  new        |
   |      o       :       o    |         |             :   z = -15.5 |
   |   x = -3     :    x = +3  |         |    o     [EXIT]     o     |
   |              :            |         |  x = 9.5    :    x = 15.5 |
   |              :            |         |             o  new        |
   |          (you start)      |         |                 z = -9.5  |
   +---------------------------+         +---------------------------+
          mirror line x = 0                   room center (12.5, -12.5)
```

It matters for two reasons. A room where the danger is the same on both sides looks planned, not random. And it is fair: turning left is no worse than turning right.

To place a mirrored pair, pick the room's center, pick a distance, and add it for one drone and subtract it for the other.

| Room | Center (x, z) |
| ---- | ------------- |
| A | (0, 0) |
| B | (0, -12.5) |
| C | (12.5, -12.5) |
| D | (12.5, 0) |

### Two more drones, guarding the exit

Room C holds the exit. Its two drones sit left and right of the pillar. Add a pair in front of and behind it: the same X as the center, and Z three meters each side of -12.5.

Add the two rows, and fix the comment above the table so it stays true:

```diff
--- a/drone.c
+++ b/drone.c
@@ -15,7 +15,7 @@
 
 #include <raymath.h>
 
-/** Where the drones start, two in each of the four rooms. */
+/** Where the drones start: two in each room, and two more by the exit. */
 static const Vector3 DRONE_START[] = {
     { -3.0f, DRONE_FLY_Y, -5.0f },   // room A, mirrored about its center line
     { 3.0f, DRONE_FLY_Y, -5.0f },    // room A
@@ -25,6 +25,8 @@
     { 15.5f, DRONE_FLY_Y, -12.5f },  // room C
     { 12.5f, DRONE_FLY_Y, -3.0f },   // room D
     { 12.5f, DRONE_FLY_Y, 3.0f },    // room D
+    { 12.5f, DRONE_FLY_Y, -9.5f },   // room C, guarding the exit
+    { 12.5f, DRONE_FLY_Y, -15.5f },  // room C, mirrored behind it
 };
 
 /**
```

Now stop. **Do not build yet.**

> **Stop and predict:** the table has ten rows. `drones_init` will write ten drones into the array it is given. How long is that array?

### What is a buffer overflow?

The array is in the `Game` struct, in `game.h`:

```c
    Drone drones[DRONE_MAX];  // The hunter drones chasing the player.
    int drone_count;          // How many drones are in use.
    Weapon weapon;            // The shotgun's fire and flash timers.
```

and `DRONE_MAX` is 8. The array has room for eight drones. The table now has ten.

C does not check. `drones[8]` is not an error to C. It simply means "the memory just after `drones[7]`". And what is just after the array? The next field: `drone_count`.

```
  the Game struct in memory (a part of it)

  byte 348                                                636      640
   |                                                       |        |
   v                                                       v        v
  +--------+--------+--------+-- ... --+--------+----------+--------+----------+
  | drones | drones | drones |         | drones | drones   | drone_ | weapon   |
  |  [0]   |  [1]   |  [2]   |         |  [6]   |  [7]     | count  |          |
  +--------+--------+--------+-- ... --+--------+----------+--------+----------+
   36 bytes each, 8 of them = 288 bytes                     ^
                                                            |
                              drones[8] would start here ---+
```

Writing past the end of an array is called a **buffer overflow**. (A **buffer** is just a run of memory set aside for something.) It is the most famous bug in C.

This one was really built and run, with only **one** extra row added, to see what happens. First, the compiler: it built with `-Wall -Wextra` and printed **no warning at all**. Then the program was run, and it died while loading, before the first frame. Its exit status was 138, which is the shell's way of saying **bus error**: the program touched memory it may not touch. A debugger showed where it died: inside `drones_init`.

Here is why, step by step:

1. `drones_init` sets `*count` to 9.
2. The loop writes drones 0 to 7. All fine.
3. The loop writes `drones[8].pos`. The first four bytes of that land on `drone_count`. The X of the new row is `12.5f`.
4. The bits of the `float` 12.5, read as an `int`, are the number 1,095,237,632.
5. So `*count` is now over a billion. The loop test `i < *count` stays true.
6. The loop carries on writing "drones" across the rest of the struct, then past it, until it reaches memory the program does not own. macOS stops it.

One missing change to one number, no warning, and the program writes through its own memory until the operating system kills it.

> **Watch out:** you were lucky that it crashed. A crash tells you something is wrong. If the row's X had been a number whose bits make a small `int`, the game would have started and run, with a wrong drone count and a broken shotgun timer, and you would have hunted the cause for hours.

### The fix: one number

The array and the table must agree. In `drone.h`:

```diff
--- a/drone.h
+++ b/drone.h
@@ -16,7 +16,7 @@
 #include "door.h"
 
 /** The most drones the level can hold. */
-#define DRONE_MAX 8
+#define DRONE_MAX 10
 /** How fast a drone flies toward the player, in meters each second. */
 #define DRONE_SPEED 1.3f
 /** The height a drone hovers at, in meters. */
```

With both changes the test program reports ten drones and ten alive, and the game builds with no warnings and runs.

| Line | What it does |
| ---- | ------------ |
| `#define DRONE_MAX 10` | Makes the array in `Game` ten drones long. It must be **at least** the number of rows in `DRONE_START`. |
| `{ 12.5f, DRONE_FLY_Y, -9.5f },` | A drone in room C, 3 m toward the door from the exit pillar. |
| `{ 12.5f, DRONE_FLY_Y, -15.5f },` | Its mirror image, 3 m the other side of the pillar. |

> **Look deeper:** when a table and a size must agree, do not leave it to memory. The fire blasts have their own size, `BLAST_MAX`, which is 8. Do you need to raise it? A blast lives 0.55 seconds and the gun fires once each 0.55 seconds, so there are never more than two blasts alive. Eight is plenty. But you had to **check**. That is the habit.

### Moving a start spot

To move a drone, change its row. Three rules keep you out of trouble:

| Rule | Why |
| ---- | --- |
| Keep the height `DRONE_FLY_Y` | `drone_chase` sets the height every frame anyway. |
| Stay 0.75 m (`DRONE_RADIUS`) clear of every wall, crate and pedestal | A drone that starts inside a box is thrown out of it on the first frame, to wherever is nearest. |
| Move the pair together | Change the sign of one number for the mirror image. |

The walls of each room are 6 m from its center, and the crates sit in the corners, 4 to 5 m out. So any spot within 3 m of a room's center is safe, apart from the pedestal or pillar in the middle.

The score still counts 100 for each drone. With ten drones the best score is 1000, and the HUD line `Drones: 10` shows the new count with no change, because it is counted from `drone_count`.

---

## Part 4: Mod 3: A Sprint Key

### What is sprinting?

To **sprint** is to run. In most first-person games, holding **Shift** makes you move faster. It is a small mod with a big effect on how the game feels, and it is your first mod that adds a function.

### Where does the speed live?

In `player_walk`, in `player.c`:

```c
void player_walk(Player *player, float dt)
{
    float step = PLAYER_SPEED * dt;
    Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
    Vector3 right = player_right(player);
    if (IsKeyDown(KEY_W)) player_step(player, flat, step);
    if (IsKeyDown(KEY_S)) player_step(player, flat, -step);
    if (IsKeyDown(KEY_D)) player_step(player, right, step);
    if (IsKeyDown(KEY_A)) player_step(player, right, -step);
}
```

`step` is how far the player moves this frame: the speed times the frame time. All four keys use it. So if `step` is bigger, every direction is faster. You only need to change the first line.

### The plan, and the eight-line rule

The quick way would be to write the test straight into `player_walk`:

```c
    float speed = PLAYER_SPEED;
    if (IsKeyDown(KEY_LEFT_SHIFT) || IsKeyDown(KEY_RIGHT_SHIFT)) speed *= PLAYER_SPRINT;
    float step = speed * dt;
```

Count the lines. `player_walk` has seven. That adds two, which makes nine. The house standard says no function body is longer than eight lines, and `tools/check_standard.py` will say so.

The rule is not there to annoy you. It is telling you something true: "work out the speed" is a job of its own, and it deserves its own name. So the speed gets its own small function, `player_pace`, and `player_walk` stays at seven lines.

### The change

In `player.h`, one new constant, and one comment kept true:

```diff
--- engine/player.h
+++ WEEK031/player.h
@@ -17,6 +17,8 @@
 #define PLAYER_EYE 1.7f
 /** How fast the player walks, in meters each second. */
 #define PLAYER_SPEED 4.0f
+/** How many times faster the player moves while Shift is held. */
+#define PLAYER_SPRINT 1.75f
 /** How fast the player turns with the arrow keys, in radians each second. */
 #define PLAYER_TURN 2.0f
 /** How far the mouse turns the player, in radians for each pixel moved. */
@@ -63,7 +65,7 @@
 void player_turn(Player *player, float dt);
 
 /**
- * @brief Walk the player with the W, A, S and D keys.
+ * @brief Walk the player with the W, A, S and D keys; Shift sprints.
  * @param player The player to move.
  * @param dt The seconds since the last frame.
  * @return Nothing.
```

In `player.c`, one new function and one changed line:

```diff
--- engine/player.c
+++ WEEK031/player.c
@@ -66,9 +66,19 @@
     player_clamp(player);
 }
 
+/**
+ * @brief Give the player's speed this frame: faster while Shift is held.
+ * @return The speed, in meters each second.
+ */
+static float player_pace(void)
+{
+    int sprint = IsKeyDown(KEY_LEFT_SHIFT) || IsKeyDown(KEY_RIGHT_SHIFT);
+    return sprint ? PLAYER_SPEED * PLAYER_SPRINT : PLAYER_SPEED;
+}
+
 void player_walk(Player *player, float dt)
 {
-    float step = PLAYER_SPEED * dt;
+    float step = player_pace() * dt;
     Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
     Vector3 right = player_right(player);
     if (IsKeyDown(KEY_W)) player_step(player, flat, step);
```

### Every changed line

| Line | What it does |
| ---- | ------------ |
| `#define PLAYER_SPRINT 1.75f` | How many times faster you move while sprinting. It is a multiplier, not a speed, so if you later tune `PLAYER_SPEED` the sprint follows it. 4.0 times 1.75 is 7.0 meters each second. |
| `static float player_pace(void)` | A new helper. `static` keeps it private to `player.c`. It takes nothing and gives back a `float`: the speed for this frame. |
| `int sprint = IsKeyDown(KEY_LEFT_SHIFT) \|\| IsKeyDown(KEY_RIGHT_SHIFT);` | A keyboard has two Shift keys. `\|\|` means "or": `sprint` is 1 if either one is held, and 0 if neither is. `IsKeyDown` is true on every frame the key is held, which is what you want for running. |
| `return sprint ? PLAYER_SPEED * PLAYER_SPRINT : PLAYER_SPEED;` | The conditional operator from Week 20. If `sprint` is true, give the fast speed. If not, give the normal one. |
| `float step = player_pace() * dt;` | The one changed line in `player_walk`. Where it said `PLAYER_SPEED`, it now asks `player_pace`. |

The function is declared above `player_walk`, because C reads a file from the top down and must have seen a function before you call it.

### What you get for free

You changed one line of `player_walk`, and three other parts of the game changed with it, with no work from you:

| Part | Why it just works |
| ---- | ----------------- |
| Walls and doors still stop you | `game_move` calls `world_collide` and `doors_collide` after `player_walk`, whatever the speed. At 7 m/s you move 0.117 m in one frame, far less than the 0.5 m thickness of a wall, so you cannot jump through one. |
| Footsteps get faster | `game_footsteps` plays a step each 1.8 m you really moved, not each so-many seconds. Walking is 2.2 steps a second. Sprinting is 3.9. |
| Drones fall behind sooner | They still fly at 1.3 m/s. |

That is what good structure buys you. The footstep code measures **distance moved**, so it never needed to know about sprinting.

> **Try it:** in your copy, hold Shift and run at a shut door. You stop dead. Now the question a designer asks: should sprinting cost something? Many games do not let you shoot while you run. That is exercise 5.

---

## Part 5: Mod 4: A Clock on the Screen

### What does a new HUD line need?

A clock that shows the seconds you have played. Every new thing on the HUD needs the same four changes, and you will make them again and again in your own games:

| Step | Where | For the clock |
| ---- | ----- | ------------- |
| 1. A place to keep the value | A new field in `Game` | `float played;` |
| 2. A start value | `game_reset_state` | `game->played = 0.0f;` |
| 3. A line that changes it | `game_update` | `game->played += dt;` |
| 4. A line that draws it | A HUD function | `DrawText(TextFormat(...))` |

Leave out step 1 and it will not compile. Leave out step 2 and the clock starts at whatever was in that memory before. Leave out step 3 and it shows 0.0 for ever. Leave out step 4 and it works perfectly and nobody can see it.

### Step 1: the field

In `game.h`, at the end of the struct:

```c
    float step_walked;        // Distance walked since the last footstep sound.
    float played;             // Seconds played in this run, stopped at the end.
```

A `float`, because `dt` is a `float` and the clock counts parts of a second.

### Step 2: the start value

In `game_reset_state`:

```c
    game->step_walked = 0.0f;
    game->played = 0.0f;
}
```

`game_reset_state` had seven lines. Now it has eight. It is full. The next thing that needs resetting will need a helper.

### Step 3: count the time

In `game_update`:

```c
    if (game->won || game->lost) return;
    game->played += dt;
    game_move(game, dt);
```

`+=` adds `dt` to the clock. Each frame is about 1/60 of a second, so sixty of them add up to one second.

Where the line goes matters. It is **after** the `return`. Once you have won or lost, `game_update` leaves early, the line is never reached, and the clock stops by itself. You did not write any code to stop the clock. You put the line in the right place.

### Step 4: draw it

A new helper, and one call to it at the end of `game_hud_status`:

```c
static void game_hud_time(Game *game)
{
    DrawText(TextFormat("Time: %.1f", game->played), 20, 114, 22, RAYWHITE);
}
```

| Piece | What it does |
| ----- | ------------ |
| `TextFormat("Time: %.1f", game->played)` | Builds the text. It works like `printf`, but gives you the string and does not print it. |
| `%.1f` | "A number with a decimal point, and one digit after it". 6.8349 becomes `6.8`. |
| `20, 114` | Where: 20 pixels from the left, 114 down. The health bar ends at pixel 106, so this sits just under it. |
| `22` | The height of the letters, the same as the score. |
| `RAYWHITE` | The colour. |

### Step 5: measure

Build it, run it, and look at the clock the moment the game appears.

> **Stop and predict:** loading the level, the textures and the models takes a second or two before the first picture. Will the clock start at 0, or at 2?

It starts at 0. The clock adds up `dt`, and `dt` comes from `game_dt`, the engine's own function from Week 25:

```c
static float game_dt(void)
{
    float dt = GetFrameTime();
    return dt > FRAME_MAX ? FRAME_MAX : dt;
}
```

The second frame's `GetFrameTime()` includes all of the loading. `game_dt` holds it to `FRAME_MAX`, a twentieth of a second, so the loading is not counted as playing time. After 150 frames the clock read `2.6`: 150 frames of 1/60 second, plus a little. Figure 1 below was taken at that moment.

This is why it pays to know what the engine already does. A clock built on `GetFrameTime()` directly would have been wrong by the whole loading time. Built on the `dt` that the rest of the game runs on, it is right, and it agrees with the drones and the doors about how much time has passed.

Then measure something you care about. Walk from the start to the far wall of room A, about 6 m, and read the clock before and after. At 4 meters each second it should take about 1.5 seconds. With Shift held, a little under 0.9.

### The whole of Mod 4

All of it is in the diff of `game.c` in Part 9. Count what it took: one field, one reset line, one `+=`, a one-line draw function and its call. Five small lines of work for something you will look at in every game you play.

---

## Part 6: Mod 5: A Best Time on the Win Screen

### What should the win screen say?

Now that the game has a clock, winning can mean more than `YOU WIN`. It can say how long you took, and whether that was your best.

A **best time** only means something if you can play more than once. The finished engine cannot do that: once you win or lose, the only thing left is Esc. So this mod has three parts.

| Part | What it adds |
| ---- | ------------ |
| 5a | Press **R** on the win or lose screen to play again |
| 5b | Remember the best time across those plays |
| 5c | Show the time and the best on the win screen |

### 5a: play again with R

The engine already has the function that does all the work. `game_reset` puts the player, doors, pieces, drones, gun and blasts back to the start. It is called once, in `game_start`. You only need to call it again.

```c
static void game_again(Game *game)
{
    if (!game->won && !game->lost) return;
    if (IsKeyPressed(KEY_R)) game_reset(game);
}
```

| Line | What it does |
| ---- | ------------ |
| `if (!game->won && !game->lost) return;` | If the game is still being played, leave. R does nothing in the middle of a run. Without this line, a slip of the finger would throw away your game. |
| `if (IsKeyPressed(KEY_R)) game_reset(game);` | `IsKeyPressed` is true for only the one frame the key goes down. One press, one reset. |

It is called from `game_update`, **before** the early `return`:

```c
    game_cheat(game);
    game_again(game);
    if (game->won || game->lost) return;
    game->played += dt;
```

It has to be before that `return`, because the `return` is exactly what stops everything once the game is over. After a reset, `won` and `lost` are both 0 again, so the same frame carries straight on into play.

`game_update` now has eight lines. It is full too.

### 5b: remember the best

A second new field in `Game`:

```c
    float best;               // The fastest win of this sitting; zero means none.
```

Zero is used as a signal for "no best time yet". Nobody can win in zero seconds, so the value 0 is free to mean something else. A value used this way is called a **sentinel**.

Where is `best` set to zero? **Not** in `game_reset_state`. That function runs on every R, and the whole point of `best` is to live through a reset. It is set once, in `game_start`:

```c
    game_reset(game);
    game->best = 0.0f;
}
```

> **Watch out:** do not skip that line. `Game game;` in `main` is a local variable, and C does not clear a local variable for you. Without the line, `best` starts as whatever bytes happened to be in that memory.

The best time is updated at the moment of winning. A new helper:

```c
static void game_record(Game *game)
{
    if (game->best <= 0.0f || game->played < game->best) game->best = game->played;
}
```

Read the test as two questions joined by "or". Is there no best yet (`best <= 0.0f`)? Or is this run faster than the best (`played < best`)? If either is true, this run is the new best.

It is called in `game_try_exit`, on the line after `game->won = 1;`.

### 5c: show it

Three lines of text are about to be drawn centered on the screen: the time line, and `Press R to play again`, on both end screens. Centering takes two lines of code each time. So first, a helper that centers one line:

```c
static void game_hud_line(const char *text, int y)
{
    int width = MeasureText(text, 30);
    DrawText(text, (GetScreenWidth() - width) / 2, y, 30, RAYWHITE);
}
```

`MeasureText` gives the width of the words in pixels at size 30. Half of what is left over, `(screen - width) / 2`, is where the text must start to sit in the middle.

Then the message itself:

```c
static void game_hud_best(Game *game)
{
    int y = GetScreenHeight() / 2 + 60;
    if (game->played <= game->best) {
        game_hud_line(TextFormat("NEW BEST TIME: %.1f s", game->played), y);
        return;
    }
    game_hud_line(TextFormat("Time: %.1f s   Best: %.1f s", game->played, game->best), y);
}
```

| Line | What it does |
| ---- | ------------ |
| `int y = GetScreenHeight() / 2 + 60;` | 60 pixels below the middle of the screen. `YOU WIN` is 80 pixels tall and ends 40 below the middle, so this leaves a 20-pixel gap. |
| `if (game->played <= game->best) {` | Was this run the best? `game_record` ran first, so if this run won, `best` now **equals** `played`. If it did not, `best` is smaller. |
| `game_hud_line(TextFormat("NEW BEST TIME: %.1f s", ...), y);` and `return;` | Say so, and leave. |
| `game_hud_line(TextFormat("Time: %.1f s   Best: %.1f s", ...), y);` | If not, show both numbers, so you know what to beat. Two `%.1f` marks, two values, in order. |

`game_hud_win` used to take nothing. Now it needs the game, to pass it on:

```c
static void game_hud_win(Game *game)
{
    ...
    game_hud_best(game);
}
```

and `game_hud_end` passes it in, and adds the hint on both end screens:

```c
    if (game->won) game_hud_win(game);
    if (game->lost) game_hud_lost();
    if (!game->won && !game->lost) game_hud_play(game);
    if (game->won || game->lost) game_hud_line("Press R to play again", GetScreenHeight() / 2 + 110);
```

The last small change is the grey help line in `game_hud_play`, which now also says `Shift sprint`. A control nobody knows about is a control nobody uses.

### The honest limit of this mod

`best` is a variable. Variables live in memory. When you quit the game, the memory is given back and the best time is gone. The comment on the field says "of this sitting" for that reason.

To keep a best time until tomorrow, the program must write it to a **file** on the disk and read it back when it starts. C can do that with four functions from `<stdio.h>`: `fopen`, `fprintf`, `fscanf` and `fclose`. This book has not taught them. They are the first thing on the list in Part 13, and saving this one number is a perfect first use.

---
## Part 7: Mod 6: A Pause Key

### What are the engine's honest limits?

Every game cuts corners. A corner that is cut well is one the player does not notice. Here are four that the finished engine cuts. Each is a mod waiting for you.

| Limit | Where | What you would see |
| ----- | ----- | ------------------ |
| Once you win or lose, only Esc is left | `game_update` in `game.c` | No way to play again without starting the program again. You fixed this one in Part 6. |
| There is no pause | `game_update` | Look away from the screen, and the drones keep coming. |
| You only see the drones in front of you | `game_draw` | A drone behind you gives no warning until your health drops. |
| A drone can hurt you through a wall | `drones_touch` in `drone.c` | It asks only how far away a drone is, never what is in between. Press your back to a wall with a drone just behind it, and your health can fall. |

This part takes the second one, and Part 8 takes the third. The last is left for you. `world_blocks`, which the shotgun already uses, is a good place to start.

### What is a pause?

To **pause** a game is to freeze it: nothing moves and no time passes, until you say go. You press **P** once to freeze, and P again to go on.

A key that flips something on and off like this is called a **toggle**. The doors are toggles too: one press of E opens, the next shuts.

### How do you freeze a game?

Think about what moves the game. Every change in it, the player, the drones, the doors, the blasts, the gun's timers and your clock, happens inside `game_update`. Drawing changes nothing. So a paused game is simply a game that **draws but does not update**.

`game_update` already knows how to do that. When you have won or lost it returns early. A pause is one more reason to return early.

```
                 game_frame
                 /        \
        game_update       game_draw        <-- always runs
             |
      watch the keys that always work
             |
     won, lost or paused? ---- yes ----> return (nothing moves)
             |
             no
             v
         game_play                         <-- time passes
```

### The problem: a full function

After Mod 5, `game_update` looks like this:

```c
static void game_update(Game *game, float dt)
{
    game_cheat(game);
    game_again(game);
    if (game->won || game->lost) return;
    game->played += dt;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
}
```

Count the lines: eight. There is no room for the P key. The function is doing two jobs: it decides **whether** the game should run, and then it **runs** it. Split them. The five lines that play a frame move into a function of their own:

```c
static void game_play(Game *game, float dt)
{
    game->played += dt;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
}
```

and `game_update` keeps the deciding:

```c
static void game_update(Game *game, float dt)
{
    game_cheat(game);
    game_again(game);
    game_pause(game);
    if (game->won || game->lost || game->paused) return;
    game_play(game, dt);
}
```

The clock needs no extra work. `played += dt` is inside `game_play`, so a paused game counts no time. You could not cheat your best time by pausing to think.

### The toggle

```c
static void game_pause(Game *game)
{
    if (game->won || game->lost) return;
    if (IsKeyPressed(KEY_P)) game->paused = !game->paused;
}
```

| Line | What it does |
| ---- | ------------ |
| `if (game->won || game->lost) return;` | There is nothing to pause on an end screen. |
| `IsKeyPressed(KEY_P)` | True for only the one frame the key goes down. With `IsKeyDown` the game would flip sixty times a second while you held P, and you could not tell how it would end up. |
| `game->paused = !game->paused;` | `!` means "not". It turns 0 into 1 and 1 into 0. This one line is the toggle. |

`game_pause` is called **before** the early `return`, for the same reason as `game_again`. If it came after, a paused game would never look at the P key again, and you could not get out.

### The field, the start value and the message

A new field in `Game`:

```c
    int paused;               // One while the P key has frozen the game.
```

Its start value goes in `game_start`, next to `best`:

```c
    game_reset(game);
    game->best = 0.0f;
    game->paused = 0;
}
```

It does not need to go in `game_reset_state`, which is full anyway. R only works on an end screen, and you can only get to an end screen while the game is running, so a reset can never happen with `paused` set.

And a frozen game must say that it is frozen, or the player will think it has crashed. One more line at the end of `game_hud_end`, using the centering helper from Part 6:

```c
    if (game->paused) game_hud_line("PAUSED - press P to go on", GetScreenHeight() / 2 + 60);
```

The grey help line also gains `P pause`.

### Try it, and the limits of this mod

Build, play, press P in the middle of a fight. The drones hang in the air, their rotors stop, the clock holds. Press P again and everything carries on from where it was.

| Limit | Why |
| ----- | --- |
| The gears keep spinning | `game_draw_item` turns them by `GetTime()`, the time since the window opened, not by anything `game_update` changes. |
| A sound that is playing plays to its end | raylib plays sounds by itself. The sounds are a few seconds at most. |

> **Try it:** make the gears freeze too. You need a number that only grows while the game is played. Look through the `Game` struct: you added one this week.

---

## Part 8: Mod 7: A Radar

### What is a radar?

A **radar** (some games call it a *minimap*) is a small round map in a corner of the screen. You are the dot in the middle. Each drone is a red dot. The map turns with you, so **up on the radar is always straight ahead of you**.

```
        the radar, at the top right of the screen

                    ahead
                  . . . . .
              .       o       .           o  a drone ahead of you
            .                   .
           .          @    o     .        @  you
            .                   .         o  a drone to your right
              .   o           .
                  . . . . .               o  a drone behind, to the left
```

No new data is needed. The game already knows where you are, which way you face, and where every drone is. The radar only draws it in a new way.

### From the world to the screen

The world has X and Z on the floor. The screen has x and y in pixels, with y growing **downward**. To put a drone on the radar, ask two questions about it:

1. How far **ahead** of me is it? (A negative number means behind.)
2. How far to my **right** is it? (A negative number means left.)

Ahead becomes up on the screen. Right becomes right.

You met the tool for this when the drones got their aim cone: the **dot product**. The dot product of a vector with a direction of length one says how far the vector goes **along** that direction. So:

```
        to     = drone position - player position
        ahead  = ( sin yaw, 0, -cos yaw )        length one, flat
        right  = player_right(player)            length one, flat

                       drone
                         o
                        /|
                  to   / |
                      /  |  <- Vector3DotProduct(to, ahead): how far ahead
                     /   |
                    @----+
                  you     \
                           Vector3DotProduct(to, right): how far right
```

Then shrink meters to pixels. The radar is 100 pixels from middle to rim, and it sees 20 m, so one meter is 5 pixels.

### Two new numbers

At the top of `game.c`:

```c
/** How far away the radar can see, in meters. */
#define RADAR_RANGE 20.0f

/** The radius of the radar disc on the screen, in pixels. */
#define RADAR_SIZE 100.0f
```

### The point on the screen

```c
static Vector2 game_radar_point(const Player *player, Vector3 spot, Vector2 middle)
{
    Vector3 to = Vector3Subtract(spot, player->position);
    Vector3 ahead = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
    float scale = RADAR_SIZE / RADAR_RANGE;
    float x = middle.x + Vector3DotProduct(to, player_right(player)) * scale;
    float y = middle.y - Vector3DotProduct(to, ahead) * scale;
    return (Vector2){ x, y };
}
```

| Line | What it does |
| ---- | ------------ |
| `const Player *player, Vector3 spot, Vector2 middle` | Who is at the middle of the radar, which spot in the world to place, and where the middle is on the screen. `const` promises the player is only read. A `Vector2` is raylib's pair of `float`s, `x` and `y`. |
| `Vector3 to = Vector3Subtract(spot, player->position);` | The arrow from you to the spot. |
| `Vector3 ahead = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };` | The way you face, flat on the floor. It is the same line as `flat` in `player_walk`. `player_forward` would not do: it tilts when you look up, and the radar would shrink. |
| `float scale = RADAR_SIZE / RADAR_RANGE;` | Pixels for each meter: 100 divided by 20 is 5. |
| `float x = middle.x + ... * scale;` | Start in the middle and go right by the distance to your right. |
| `float y = middle.y - ... * scale;` | Start in the middle and go **up** by the distance ahead. Up is minus, because screen y grows downward. |
| `return (Vector2){ x, y };` | The finished point. |

`to` has a small Y part, because a drone flies at 1.4 m and your eye is at 1.7 m. It does not matter: `ahead` and `right` both have 0 for Y, so the dot product multiplies it away.

### One dot

```c
static void game_radar_blip(const Player *player, Vector3 spot, Vector2 middle, Color color)
{
    Vector2 at = game_radar_point(player, spot, middle);
    if (Vector2Distance(at, middle) > RADAR_SIZE) return;
    DrawCircleV(at, 5.0f, color);
}
```

A **blip** is one dot on a radar.

| Line | What it does |
| ---- | ------------ |
| `Vector2 at = game_radar_point(player, spot, middle);` | Where the dot goes. |
| `if (Vector2Distance(at, middle) > RADAR_SIZE) return;` | If that is outside the round map, draw nothing. `Vector2Distance` is from `raymath.h`. |
| `DrawCircleV(at, 5.0f, color);` | A filled circle, 5 pixels in radius. The colour is a parameter, so the same function can mark other things later. |

### The whole radar

```c
static void game_radar(Game *game)
{
    Vector2 middle = { GetScreenWidth() - RADAR_SIZE - 20.0f, RADAR_SIZE + 20.0f };
    DrawCircleV(middle, RADAR_SIZE, Fade(BLACK, 0.6f));
    DrawCircleV(middle, 4.0f, RAYWHITE);
    for (int i = 0; i < game->drone_count; i++) {
        if (game->drones[i].alive) game_radar_blip(&game->player, game->drones[i].pos, middle, RED);
    }
}
```

| Line | What it does |
| ---- | ------------ |
| `Vector2 middle = { ... };` | The top right corner: the rim is 20 pixels from the right edge and 20 from the top. |
| `DrawCircleV(middle, RADAR_SIZE, Fade(BLACK, 0.6f));` | The dark disc. `Fade` makes it see-through, so the room still shows behind it. |
| `DrawCircleV(middle, 4.0f, RAYWHITE);` | You: a small white dot. |
| The loop and the `if` | One red blip for each drone still alive. |

It is called from `game_hud_play`, so it is drawn while you play and while you are paused, and not on the end screens.

```c
    game_radar(game);
```

### Prove it with numbers

At the start you stand at (0, 0) and face forward, toward smaller Z. The radar's middle is at (1480, 120) on a 1600 pixel wide screen. Drone 0 starts at (-3, -5): 5 m ahead and 3 m to the left. So it should be at x = 1480 - 3 x 5 = 1465 and y = 120 - 5 x 5 = 95.

Drone 6 starts at (12.5, -3), in room D: 3 m ahead and 12.5 m to the right. That is (1542.5, 105).

Now turn a quarter turn to the right. Drone 6 is 12.5 m **ahead** of you now, and 3 m to the **left**. It should move to (1465, 57.5).

The [companion](WEEK031a.md) calls `game_radar_point` in the running game and gets exactly those three answers.

### The limits of this mod

| Limit | Why |
| ----- | --- |
| It sees through walls | It never asks `world_blocks`. That makes the game easier: you know what waits behind every door. |
| It draws no walls | Only you and the drones. |
| A drone more than 20 m away is left off | `RADAR_RANGE`. The level is about 25 m across. |

> **Stop and predict:** is a radar that sees through walls a bug? It is a **design** choice. Play with it, and then play with `RADAR_RANGE` at `8.0f`, which shows little more than the room you are in. Which game do you like better?

---

## Part 9: The Code of This Week

### What is in the folder?

The program of this week is called `mod`. It is the finished engine with mods 3 to 7: the sprint key, the clock, the best time with R to play again, the pause key and the radar.

| Files | Compared with `engine` |
| ----- | ---------------------- |
| `box`, `door`, `drone`, `effects`, `item`, `sfx`, `weapon`, `world` (`.c` and `.h`) | Byte for byte the same. Check any of them with `cmp WEEK031/drone.c engine/drone.c`. It prints nothing when two files are equal. |
| `player.h`, `player.c` | Mod 3. |
| `game.h`, `game.c` | Mods 4 to 7. |
| `main.c` | The `ChangeDirectory` line. |

Sixteen files unchanged, five changed. That is what a good mod looks like: small, and in the files that own the thing.

First each changed file as a diff against the engine, so you see exactly what moved. Then each one in full. The diffs also show the `Desc:` line of a file's header changing where the file's job changed.

### `player.h`: the diff

You saw it in Part 4:

```diff
--- engine/player.h
+++ WEEK031/player.h
@@ -17,6 +17,8 @@
 #define PLAYER_EYE 1.7f
 /** How fast the player walks, in meters each second. */
 #define PLAYER_SPEED 4.0f
+/** How many times faster the player moves while Shift is held. */
+#define PLAYER_SPRINT 1.75f
 /** How fast the player turns with the arrow keys, in radians each second. */
 #define PLAYER_TURN 2.0f
 /** How far the mouse turns the player, in radians for each pixel moved. */
@@ -63,7 +65,7 @@
 void player_turn(Player *player, float dt);
 
 /**
- * @brief Walk the player with the W, A, S and D keys.
+ * @brief Walk the player with the W, A, S and D keys; Shift sprints.
  * @param player The player to move.
  * @param dt The seconds since the last frame.
  * @return Nothing.
```

### `player.h`: in full

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: player.h
 * Desc: The player: where they stand, the way they face, how they walk and
 *       turn, and the first-person camera built from them.
 * Created: 2026-12-30
 */

#ifndef PLAYER_H
#define PLAYER_H

#include <raylib.h>

/** The eye height of the player, in meters. */
#define PLAYER_EYE 1.7f
/** How fast the player walks, in meters each second. */
#define PLAYER_SPEED 4.0f
/** How many times faster the player moves while Shift is held. */
#define PLAYER_SPRINT 1.75f
/** How fast the player turns with the arrow keys, in radians each second. */
#define PLAYER_TURN 2.0f
/** How far the mouse turns the player, in radians for each pixel moved. */
#define PLAYER_MOUSE 0.0025f
/** How far up or down the player can look, in radians from level. */
#define PLAYER_PITCH 1.3f
/** How wide the player is, for staying clear of walls, in meters. */
#define PLAYER_RADIUS 0.35f

/** @brief The player walking the level. */
typedef struct Player {
    Vector3 position;  // Where the player stands; the eye height is on Y.
    float yaw;         // The way the player faces left and right, in radians.
    float pitch;       // The way the player looks up and down, in radians.
} Player;

/**
 * @brief Set the player at the start of the first room, facing forward.
 * @param player The player to set.
 * @return Nothing.
 */
void player_init(Player *player);

/**
 * @brief Get the way the player faces, including the up or down look.
 * @param player The player.
 * @return A vector of length one pointing where the player aims.
 */
Vector3 player_forward(const Player *player);

/**
 * @brief Get the way to the player's right, flat on the floor.
 * @param player The player.
 * @return A vector of length one pointing right.
 */
Vector3 player_right(const Player *player);

/**
 * @brief Aim the player with the mouse, or the arrow keys, up down left right.
 * @param player The player to turn.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void player_turn(Player *player, float dt);

/**
 * @brief Walk the player with the W, A, S and D keys; Shift sprints.
 * @param player The player to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void player_walk(Player *player, float dt);

/**
 * @brief Build the first-person camera that sees through the player.
 * @param player The player to see through.
 * @return The camera for this frame.
 */
Camera3D player_camera(const Player *player);

#endif /* PLAYER_H */
```

### Breaking Down `player.h`

| Lines | What they do |
| ----- | ------------ |
| The comment block at the top | The file header every file has: who wrote it, the file's name, and what it is for. |
| `#ifndef PLAYER_H` / `#define PLAYER_H` / `#endif` | The header guard. If the file is included twice, the second time is skipped. |
| `#include <raylib.h>` | For `Vector3` and `Camera3D`. |
| `#define PLAYER_EYE 1.7f` | The height of your eye above the floor. |
| `#define PLAYER_SPEED 4.0f` | Walking speed, in meters each second. |
| `#define PLAYER_SPRINT 1.75f` | **New.** The multiplier while Shift is held. |
| `#define PLAYER_TURN 2.0f` | How fast the arrow keys turn you, in radians each second. |
| `#define PLAYER_MOUSE 0.0025f` | How far one pixel of mouse movement turns you. |
| `#define PLAYER_PITCH 1.3f` | How far up or down you can look. |
| `#define PLAYER_RADIUS 0.35f` | How wide you are, for collisions. |
| `typedef struct Player { ... } Player;` | The player's state: `position`, `yaw` (left and right) and `pitch` (up and down). Unchanged: sprinting needs no new field, because it is decided fresh each frame from the keyboard. |
| The six declarations | `player_init`, `player_forward`, `player_right`, `player_turn`, `player_walk`, `player_camera`. Only the comment on `player_walk` changed. `player_pace` is **not** here, because it is `static`: private to `player.c`. |

### `player.c`: the diff

```diff
--- engine/player.c
+++ WEEK031/player.c
@@ -66,9 +66,19 @@
     player_clamp(player);
 }
 
+/**
+ * @brief Give the player's speed this frame: faster while Shift is held.
+ * @return The speed, in meters each second.
+ */
+static float player_pace(void)
+{
+    int sprint = IsKeyDown(KEY_LEFT_SHIFT) || IsKeyDown(KEY_RIGHT_SHIFT);
+    return sprint ? PLAYER_SPEED * PLAYER_SPRINT : PLAYER_SPEED;
+}
+
 void player_walk(Player *player, float dt)
 {
-    float step = PLAYER_SPEED * dt;
+    float step = player_pace() * dt;
     Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
     Vector3 right = player_right(player);
     if (IsKeyDown(KEY_W)) player_step(player, flat, step);
```

### `player.c`: in full

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: player.c
 * Desc: The player: where they stand, the way they face, how they walk and
 *       turn, and the first-person camera built from them.
 * Created: 2026-12-30
 */

#include "player.h"

#include <raymath.h>
#include <math.h>

/**
 * @brief Move the player a distance along a flat direction.
 * @param player The player to move.
 * @param dir The flat direction to move along.
 * @param dist How far to move, in meters.
 * @return Nothing.
 */
static void player_step(Player *player, Vector3 dir, float dist)
{
    player->position.x += dir.x * dist;
    player->position.z += dir.z * dist;
}

void player_init(Player *player)
{
    player->position = (Vector3){ 0.0f, PLAYER_EYE, 0.0f };
    player->yaw = 0.0f;
    player->pitch = 0.0f;
}

Vector3 player_forward(const Player *player)
{
    float cp = cosf(player->pitch);
    return (Vector3){ sinf(player->yaw) * cp, sinf(player->pitch), -cosf(player->yaw) * cp };
}

Vector3 player_right(const Player *player)
{
    return (Vector3){ cosf(player->yaw), 0.0f, sinf(player->yaw) };
}

/**
 * @brief Hold the up-and-down look within the limit the player can crane to.
 * @param player The player to clamp.
 * @return Nothing.
 */
static void player_clamp(Player *player)
{
    if (player->pitch > PLAYER_PITCH) player->pitch = PLAYER_PITCH;
    if (player->pitch < -PLAYER_PITCH) player->pitch = -PLAYER_PITCH;
}

void player_turn(Player *player, float dt)
{
    player->yaw += GetMouseDelta().x * PLAYER_MOUSE;
    player->pitch -= GetMouseDelta().y * PLAYER_MOUSE;
    if (IsKeyDown(KEY_LEFT)) player->yaw -= PLAYER_TURN * dt;
    if (IsKeyDown(KEY_RIGHT)) player->yaw += PLAYER_TURN * dt;
    if (IsKeyDown(KEY_UP)) player->pitch += PLAYER_TURN * dt;
    if (IsKeyDown(KEY_DOWN)) player->pitch -= PLAYER_TURN * dt;
    player_clamp(player);
}

/**
 * @brief Give the player's speed this frame: faster while Shift is held.
 * @return The speed, in meters each second.
 */
static float player_pace(void)
{
    int sprint = IsKeyDown(KEY_LEFT_SHIFT) || IsKeyDown(KEY_RIGHT_SHIFT);
    return sprint ? PLAYER_SPEED * PLAYER_SPRINT : PLAYER_SPEED;
}

void player_walk(Player *player, float dt)
{
    float step = player_pace() * dt;
    Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
    Vector3 right = player_right(player);
    if (IsKeyDown(KEY_W)) player_step(player, flat, step);
    if (IsKeyDown(KEY_S)) player_step(player, flat, -step);
    if (IsKeyDown(KEY_D)) player_step(player, right, step);
    if (IsKeyDown(KEY_A)) player_step(player, right, -step);
}

Camera3D player_camera(const Player *player)
{
    Vector3 look = player_forward(player);
    Camera3D camera = { 0 };
    camera.position = player->position;
    camera.target = Vector3Add(player->position, look);
    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
    camera.fovy = 70.0f;
    camera.projection = CAMERA_PERSPECTIVE;
    return camera;
}
```

### Breaking Down `player.c`

| Function | Lines | What they do |
| -------- | ----- | ------------ |
| The includes | `#include "player.h"`, then `<raymath.h>` and `<math.h>` | The file's own header first, then the vector helpers, then `sinf` and `cosf`. |
| `player_step` | `player->position.x += dir.x * dist;` and the same for `z` | Moves the player `dist` meters along a flat direction. Y is never touched, so you cannot fly. |
| `player_init` | Three assignments | Puts you at (0, 1.7, 0), the middle of room A at eye height, with `yaw` and `pitch` both 0. |
| `player_forward` | `float cp = cosf(player->pitch);` and the `return` | Turns the two angles into a direction of length one. Looking up shrinks the flat part by `cp` and raises Y by `sinf(pitch)`. |
| `player_right` | One `return` | The direction to your right, flat on the floor. |
| `player_clamp` | Two `if` lines | Holds `pitch` between -1.3 and +1.3 so you cannot look over backwards. |
| `player_turn` | Two mouse lines, four arrow-key lines, then `player_clamp` | The mouse turns you by how far it moved. The arrow keys turn you at `PLAYER_TURN`. |
| **`player_pace`** | `int sprint = IsKeyDown(KEY_LEFT_SHIFT) \|\| IsKeyDown(KEY_RIGHT_SHIFT);` | **New.** 1 if either Shift key is held. |
| | `return sprint ? PLAYER_SPEED * PLAYER_SPRINT : PLAYER_SPEED;` | 7.0 if sprinting, 4.0 if not. |
| `player_walk` | `float step = player_pace() * dt;` | **Changed.** How far to move this frame, at this frame's speed. |
| | `Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };` | Forward along the floor. It ignores `pitch`, so looking up does not slow you down. |
| | `Vector3 right = player_right(player);` | The sideways direction. |
| | The four `if (IsKeyDown(...)) player_step(...)` lines | W and S step along `flat`, forward and back. D and A step along `right`. |
| `player_camera` | Eight lines | Builds the camera: at the player's position, looking along `player_forward`, Y up, a 70-degree view. |

### `game.h`: the diff

```diff
--- engine/game.h
+++ WEEK031/game.h
@@ -4,8 +4,8 @@
  * Email: kevin@mytechnotalent.com
  * GitHub: https://github.com/mytechnotalent
  * File: game.h
- * Desc: The whole game tied together: the player, the doors, the inventory,
- *       the sounds and the textured prop models, run as one loop.
+ * Desc: The whole game tied together, with this week's mods: a clock, a best
+ *       time and a pause.
  * Created: 2026-12-30
  */
 #ifndef GAME_H
@@ -49,6 +49,9 @@
     int god;                  // One once the GOD cheat makes the player safe.
     int cheat_len;            // How many letters of "GOD" have been typed.
     float step_walked;        // Distance walked since the last footstep sound.
+    float played;             // Seconds played in this run, stopped at the end.
+    float best;               // The fastest win of this sitting; zero means none.
+    int paused;               // One while the P key has frozen the game.
 } Game;
 
 /**
```

### `game.h`: in full

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The whole game tied together, with this week's mods: a clock, a best
 *       time and a pause.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "door.h"
#include "drone.h"
#include "effects.h"
#include "item.h"
#include "player.h"
#include "sfx.h"
#include "weapon.h"

/** The health the player starts with and tops out at. */
#define HEALTH_MAX 100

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
    float played;             // Seconds played in this run, stopped at the end.
    float best;               // The fastest win of this sitting; zero means none.
    int paused;               // One while the P key has frozen the game.
} Game;

/**
 * @brief Open the window, load the level, the sounds and the prop, and reset.
 * @param game The game to start.
 * @return Nothing.
 */
void game_start(Game *game);

/**
 * @brief Run frames until the window is closed.
 * @param game The game to run.
 * @return Nothing.
 */
void game_run(Game *game);

/**
 * @brief Unload everything and close the window.
 * @param game The game to stop.
 * @return Nothing.
 */
void game_stop(Game *game);

#endif /* GAME_H */
```

### Breaking Down `game.h`

| Lines | What they do |
| ----- | ------------ |
| The header guard and `#include <raylib.h>` | As in every header. |
| The seven `#include "..."` lines | One for each module whose types are fields of `Game`: `Door`, `Drone`, `Blast`, `Item`, `Player`, `Sfx`, `Weapon`. |
| `#define HEALTH_MAX 100` | The health you start with. |
| `Player player;` | Where you are and the way you face. |
| `Door doors[DOOR_MAX];` and `int door_count;` | The doors, and how many are in use. |
| `Item items[ITEM_MAX];` and `int item_count;` | The pieces. |
| `Drone drones[DRONE_MAX];` and `int drone_count;` | The drones. This is the pair from Part 3: the array, and right after it the count that an overflow lands on. |
| `Weapon weapon;` | The shotgun's two timers. |
| `Blast blasts[BLAST_MAX];` | The fire blasts. |
| The six `Model` fields | The door, gear, exit, drone, rotor and gun models. |
| `Sfx sfx;` | The seven sounds. |
| `int won;` and `int lost;` | The two end states. |
| `float health;`, `int score;` | Your health and points. |
| `int god;`, `int cheat_len;` | The cheat: whether it is on, and how many of its letters have been typed. |
| `float step_walked;` | Distance since the last footstep. |
| `float played;` | **New.** The clock. |
| `float best;` | **New.** The best time, or zero for none. |
| `int paused;` | **New.** 1 while the game is frozen. |
| The three declarations | `game_start`, `game_run`, `game_stop`. Unchanged. Every new function this week is `static`, so the header's public face did not change at all, and `main.c` did not need to know. |

The three new fields go at the **end** of the struct. They would work anywhere. At the end, the diff is three clean added lines.

### `game.c`: the diff

This is the big one. Read it slowly. Every `+` line is one you met in Parts 5 to 8.

```diff
--- engine/game.c
+++ WEEK031/game.c
@@ -4,8 +4,8 @@
  * Email: kevin@mytechnotalent.com
  * GitHub: https://github.com/mytechnotalent
  * File: game.c
- * Desc: The whole game tied together: the player, the doors, the inventory,
- *       the sounds and the textured prop models, run as one loop.
+ * Desc: The whole game tied together, with this week's mods: a clock, a best
+ *       time, R to play again, a pause key and a radar.
  * Created: 2026-12-30
  */
 #include "game.h"
@@ -33,6 +33,12 @@
 /** The points earned for destroying one drone. */
 #define DRONE_SCORE 100
 
+/** How far away the radar can see, in meters. */
+#define RADAR_RANGE 20.0f
+
+/** The radius of the radar disc on the screen, in pixels. */
+#define RADAR_SIZE 100.0f
+
 /**
  * @brief Open the window and ask for a steady sixty frames a second.
  * @return Nothing.
@@ -40,7 +46,7 @@
 static void game_open_window(void)
 {
     SetConfigFlags(FLAG_MSAA_4X_HINT);
-    InitWindow(1600, 900, "C From Zero - Final Game");
+    InitWindow(1600, 900, "C From Zero - Week 31: Make It Yours");
     SetTargetFPS(60);
     DisableCursor();
 }
@@ -101,7 +107,7 @@
 }
 
 /**
- * @brief Reset the scores, health and cheat state for a fresh game.
+ * @brief Reset the scores, health, clock and cheat state for a fresh game.
  * @param game The game to reset.
  * @return Nothing.
  */
@@ -114,6 +120,7 @@
     game->god = 0;
     game->cheat_len = 0;
     game->step_walked = 0.0f;
+    game->played = 0.0f;
 }
 
 /**
@@ -161,6 +168,16 @@
     doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);
     doors_update(game->doors, game->door_count, dt);
     game_footsteps(game, Vector3Distance(was, game->player.position));
+}
+
+/**
+ * @brief Keep this run's time as the best if it beats the best so far.
+ * @param game The game whose clock to weigh.
+ * @return Nothing.
+ */
+static void game_record(Game *game)
+{
+    if (game->best <= 0.0f || game->played < game->best) game->best = game->played;
 }
 
 /**
@@ -176,6 +193,7 @@
         return;
     }
     game->won = 1;
+    game_record(game);
     PlaySound(game->sfx.win);
 }
 
@@ -283,15 +301,36 @@
 }
 
 /**
- * @brief Advance the game one frame while it is still being played.
- * @param game The game to advance.
- * @param dt The seconds since the last frame.
+ * @brief On the R key, once the game is won or lost, start a fresh run.
+ * @param game The game to play again.
  * @return Nothing.
  */
-static void game_update(Game *game, float dt)
+static void game_again(Game *game)
 {
-    game_cheat(game);
+    if (!game->won && !game->lost) return;
+    if (IsKeyPressed(KEY_R)) game_reset(game);
+}
+
+/**
+ * @brief On the P key, freeze the game being played, or let it go again.
+ * @param game The game to pause.
+ * @return Nothing.
+ */
+static void game_pause(Game *game)
+{
     if (game->won || game->lost) return;
+    if (IsKeyPressed(KEY_P)) game->paused = !game->paused;
+}
+
+/**
+ * @brief Play one frame: count the time, move, use, pick up and fight.
+ * @param game The game to play.
+ * @param dt The seconds since the last frame.
+ * @return Nothing.
+ */
+static void game_play(Game *game, float dt)
+{
+    game->played += dt;
     game_move(game, dt);
     game_use(game);
     game_pickups(game);
@@ -299,6 +338,21 @@
 }
 
 /**
+ * @brief Watch the keys that always work, then play unless stopped.
+ * @param game The game to advance.
+ * @param dt The seconds since the last frame.
+ * @return Nothing.
+ */
+static void game_update(Game *game, float dt)
+{
+    game_cheat(game);
+    game_again(game);
+    game_pause(game);
+    if (game->won || game->lost || game->paused) return;
+    game_play(game, dt);
+}
+
+/**
  * @brief Draw one door as a sliding slab, turned to lie in its wall.
  * @param game The game that owns the door model.
  * @param door The door to draw.
@@ -447,22 +501,99 @@
     game_draw_combat(game);
     if (!game->won && !game->lost) game_draw_viewmodel(game);
     EndMode3D();
+}
+
+/**
+ * @brief Draw one line of white text centered across the screen.
+ * @param text The words to draw.
+ * @param y How far down the screen to draw them, in pixels.
+ * @return Nothing.
+ */
+static void game_hud_line(const char *text, int y)
+{
+    int width = MeasureText(text, 30);
+    DrawText(text, (GetScreenWidth() - width) / 2, y, 30, RAYWHITE);
+}
+
+/**
+ * @brief Draw this run's time under the win message, and the best to beat.
+ * @param game The game to read the clock and the best time from.
+ * @return Nothing.
+ */
+static void game_hud_best(Game *game)
+{
+    int y = GetScreenHeight() / 2 + 60;
+    if (game->played <= game->best) {
+        game_hud_line(TextFormat("NEW BEST TIME: %.1f s", game->played), y);
+        return;
+    }
+    game_hud_line(TextFormat("Time: %.1f s   Best: %.1f s", game->played, game->best), y);
 }
 
 /**
  * @brief Draw the big win message across the middle of the screen.
+ * @param game The game to read the times from.
  * @return Nothing.
  */
-static void game_hud_win(void)
+static void game_hud_win(Game *game)
 {
     const char *text = "YOU WIN";
     int width = MeasureText(text, 80);
     DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80,
              (Color){ 46, 255, 138, 255 });
+    game_hud_best(game);
 }
 
 /**
- * @brief Draw the inventory count and the controls hint.
+ * @brief Work out where a spot in the world lands on the radar: ahead of the
+ *        player is up, and the player's right is right.
+ * @param player The player, who sits at the middle of the radar.
+ * @param spot The spot in the world.
+ * @param middle The middle of the radar on the screen.
+ * @return The point on the screen, in pixels.
+ */
+static Vector2 game_radar_point(const Player *player, Vector3 spot, Vector2 middle)
+{
+    Vector3 to = Vector3Subtract(spot, player->position);
+    Vector3 ahead = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
+    float scale = RADAR_SIZE / RADAR_RANGE;
+    float x = middle.x + Vector3DotProduct(to, player_right(player)) * scale;
+    float y = middle.y - Vector3DotProduct(to, ahead) * scale;
+    return (Vector2){ x, y };
+}
+
+/**
+ * @brief Draw one dot on the radar, if the spot is near enough to fit.
+ * @param player The player at the middle of the radar.
+ * @param spot The spot in the world to mark.
+ * @param middle The middle of the radar on the screen.
+ * @param color The colour of the dot.
+ * @return Nothing.
+ */
+static void game_radar_blip(const Player *player, Vector3 spot, Vector2 middle, Color color)
+{
+    Vector2 at = game_radar_point(player, spot, middle);
+    if (Vector2Distance(at, middle) > RADAR_SIZE) return;
+    DrawCircleV(at, 5.0f, color);
+}
+
+/**
+ * @brief Draw the radar at the top right: the player and every living drone.
+ * @param game The game to read the player and the drones from.
+ * @return Nothing.
+ */
+static void game_radar(Game *game)
+{
+    Vector2 middle = { GetScreenWidth() - RADAR_SIZE - 20.0f, RADAR_SIZE + 20.0f };
+    DrawCircleV(middle, RADAR_SIZE, Fade(BLACK, 0.6f));
+    DrawCircleV(middle, 4.0f, RAYWHITE);
+    for (int i = 0; i < game->drone_count; i++) {
+        if (game->drones[i].alive) game_radar_blip(&game->player, game->drones[i].pos, middle, RED);
+    }
+}
+
+/**
+ * @brief Draw the inventory count, the controls hint and the radar.
  * @param game The game to read the inventory from.
  * @return Nothing.
  */
@@ -471,11 +602,23 @@
     int have = items_taken(game->items, game->item_count);
     int left = drones_alive(game->drones, game->drone_count);
     DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
-    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
+    DrawText("Mouse aim, WASD move, Shift sprint, P pause, click to shoot, E for doors/exit", 20, 54,
+             18, GRAY);
+    game_radar(game);
 }
 
 /**
- * @brief Draw the health bar, the score and the god-mode tag.
+ * @brief Draw the clock: the seconds played in this run, to one decimal.
+ * @param game The game to read the clock from.
+ * @return Nothing.
+ */
+static void game_hud_time(Game *game)
+{
+    DrawText(TextFormat("Time: %.1f", game->played), 20, 114, 22, RAYWHITE);
+}
+
+/**
+ * @brief Draw the health bar, the score, the god-mode tag and the clock.
  * @param game The game to read the status from.
  * @return Nothing.
  */
@@ -485,6 +628,7 @@
     DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
     DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
     if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });
+    game_hud_time(game);
 }
 
 /**
@@ -505,9 +649,11 @@
  */
 static void game_hud_end(Game *game)
 {
-    if (game->won) game_hud_win();
+    if (game->won) game_hud_win(game);
     if (game->lost) game_hud_lost();
     if (!game->won && !game->lost) game_hud_play(game);
+    if (game->won || game->lost) game_hud_line("Press R to play again", GetScreenHeight() / 2 + 110);
+    if (game->paused) game_hud_line("PAUSED - press P to go on", GetScreenHeight() / 2 + 60);
 }
 
 /**
@@ -641,6 +787,8 @@
     sfx_load(&game->sfx);
     game_make_models(game);
     game_reset(game);
+    game->best = 0.0f;
+    game->paused = 0;
 }
 
 void game_run(Game *game)
```

### `game.c`: in full

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The whole game tied together, with this week's mods: a clock, a best
 *       time, R to play again, a pause key and a radar.
 * Created: 2026-12-30
 */

#include "game.h"

#include "world.h"

#include <raymath.h>
#include <rlgl.h>

/** Where the exit pillar stands, in the middle of room C. */
static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };

/** The longest step one frame may take, in seconds. */
#define FRAME_MAX 0.05f

/** How near the player must be to use the exit, in meters. */
#define EXIT_RANGE 2.6f

/** How far the player walks between footstep sounds, in meters. */
#define STEP_STRIDE 1.8f

/** How much health a touching drone drains each second. */
#define HURT_RATE 22.0f

/** The points earned for destroying one drone. */
#define DRONE_SCORE 100

/** How far away the radar can see, in meters. */
#define RADAR_RANGE 20.0f

/** The radius of the radar disc on the screen, in pixels. */
#define RADAR_SIZE 100.0f

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 31: Make It Yours");
    SetTargetFPS(60);
    DisableCursor();
}

/**
 * @brief Add mipmaps and anisotropic filtering to one texture, if it is real.
 * @param t The texture to sharpen.
 * @return Nothing.
 */
static void game_crisp_tex(Texture2D *t)
{
    if (t->id == 0) return;
    GenTextureMipmaps(t);
    SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);
}

/**
 * @brief Give every texture of a model mipmaps and anisotropic filtering.
 * @param model The model whose material textures to sharpen at a distance.
 * @return Nothing.
 */
static void game_crisp(Model model)
{
    for (int i = 0; i < model.materialCount; i++) {
        for (int m = 0; m < 12; m++)
            game_crisp_tex(&model.materials[i].maps[m].texture);
    }
}

/**
 * @brief Load a prop model and give every material the textured PBR shader.
 * @param path The glTF file to load, such as "assets/door.glb".
 * @return The loaded, textured model.
 */
static Model game_prop_model(const char *path)
{
    Model model = LoadModel(path);
    game_crisp(model);
    for (int i = 0; i < model.materialCount; i++)
        model.materials[i].shader = world_textured_shader();
    world_mute_metal(model);
    return model;
}

/**
 * @brief Load the door, gear, exit, drone and rotor models, each fully textured.
 * @param game The game that owns the models.
 * @return Nothing.
 */
static void game_make_models(Game *game)
{
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
    game->exit_model = game_prop_model("assets/exit.glb");
    game->drone = game_prop_model("assets/drone.glb");
    game->rotor = game_prop_model("assets/rotor.glb");
    game->gun = game_prop_model("assets/gun.glb");
}

/**
 * @brief Reset the scores, health, clock and cheat state for a fresh game.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset_state(Game *game)
{
    game->won = 0;
    game->lost = 0;
    game->health = (float)HEALTH_MAX;
    game->score = 0;
    game->god = 0;
    game->cheat_len = 0;
    game->step_walked = 0.0f;
    game->played = 0.0f;
}

/**
 * @brief Put the player, doors, inventory, drones and gun back to the start.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    drones_init(game->drones, &game->drone_count);
    weapon_init(&game->weapon);
    blasts_init(game->blasts);
    game_reset_state(game);
}

/**
 * @brief Count distance walked and play a footstep each full stride.
 * @param game The game whose step sound to play.
 * @param moved How far the player moved this frame, in meters.
 * @return Nothing.
 */
static void game_footsteps(Game *game, float moved)
{
    game->step_walked += moved;
    if (game->step_walked < STEP_STRIDE) return;
    game->step_walked = 0.0f;
    PlaySound(game->sfx.step);
}

/**
 * @brief Turn and walk the player, then hold them out of walls and doors.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_move(Game *game, float dt)
{
    Vector3 was = game->player.position;
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    world_collide(&game->player.position, PLAYER_RADIUS);
    doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);
    doors_update(game->doors, game->door_count, dt);
    game_footsteps(game, Vector3Distance(was, game->player.position));
}

/**
 * @brief Keep this run's time as the best if it beats the best so far.
 * @param game The game whose clock to weigh.
 * @return Nothing.
 */
static void game_record(Game *game)
{
    if (game->best <= 0.0f || game->played < game->best) game->best = game->played;
}

/**
 * @brief Try the exit: win if the inventory is full, else buzz that it is shut.
 * @param game The game to test.
 * @return Nothing.
 */
static void game_try_exit(Game *game)
{
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
    if (items_taken(game->items, game->item_count) < game->item_count) {
        PlaySound(game->sfx.locked);
        return;
    }
    game->won = 1;
    game_record(game);
    PlaySound(game->sfx.win);
}

/**
 * @brief On the E key, toggle a nearby door, or else try the exit.
 * @param game The game to act on.
 * @return Nothing.
 */
static void game_use(Game *game)
{
    if (!IsKeyPressed(KEY_E)) return;
    if (door_toggle_near(game->doors, game->door_count, game->player.position)) {
        PlaySound(game->sfx.door);
        return;
    }
    game_try_exit(game);
}

/**
 * @brief Collect a piece the player is standing on, with a sound.
 * @param game The game to act on.
 * @return Nothing.
 */
static void game_pickups(Game *game)
{
    if (items_collect(game->items, game->item_count, game->player.position)) {
        PlaySound(game->sfx.pickup);
    }
}

/**
 * @brief Burst a destroyed drone: a fire blast, a boom and points.
 * @param game The game to award and light the blast in.
 * @param i The index of the drone that was hit.
 * @return Nothing.
 */
static void game_kill_drone(Game *game, int i)
{
    blast_spawn(game->blasts, game->drones[i].pos);
    PlaySound(game->sfx.explosion);
    game->score += DRONE_SCORE;
}

/**
 * @brief On a left click, fire the shotgun and burst a drone in the cone.
 * @param game The game to fire in.
 * @return Nothing.
 */
static void game_fire(Game *game)
{
    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
    weapon_shoot(&game->weapon);
    PlaySound(game->sfx.shotgun);
    Vector3 aim = player_forward(&game->player);
    int hit = drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,
                           game->player.position, aim);
    if (hit >= 0) game_kill_drone(game, hit);
}

/**
 * @brief Drain health while a drone touches the player; zero health loses.
 * @param game The game to hurt.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_hurt(Game *game, float dt)
{
    if (game->god) return;
    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
    game->health -= HURT_RATE * dt;
    if (game->health > 0.0f) return;
    game->health = 0.0f;
    game->lost = 1;
}

/**
 * @brief Watch for G, O, D typed in order to switch on god mode.
 * @param game The game to cheat in.
 * @return Nothing.
 */
static void game_cheat(Game *game)
{
    const int keys[3] = { KEY_G, KEY_O, KEY_D };
    if (!IsKeyPressed(keys[game->cheat_len])) return;
    game->cheat_len++;
    if (game->cheat_len < 3) return;
    game->god = 1;
    game->cheat_len = 0;
}

/**
 * @brief Tick the gun, fly the drones, age the blasts, then hurt and fire.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_combat(Game *game, float dt)
{
    weapon_tick(&game->weapon, dt);
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
    blasts_update(game->blasts, dt);
    game_hurt(game, dt);
    game_fire(game);
}

/**
 * @brief On the R key, once the game is won or lost, start a fresh run.
 * @param game The game to play again.
 * @return Nothing.
 */
static void game_again(Game *game)
{
    if (!game->won && !game->lost) return;
    if (IsKeyPressed(KEY_R)) game_reset(game);
}

/**
 * @brief On the P key, freeze the game being played, or let it go again.
 * @param game The game to pause.
 * @return Nothing.
 */
static void game_pause(Game *game)
{
    if (game->won || game->lost) return;
    if (IsKeyPressed(KEY_P)) game->paused = !game->paused;
}

/**
 * @brief Play one frame: count the time, move, use, pick up and fight.
 * @param game The game to play.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_play(Game *game, float dt)
{
    game->played += dt;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
}

/**
 * @brief Watch the keys that always work, then play unless stopped.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_update(Game *game, float dt)
{
    game_cheat(game);
    game_again(game);
    game_pause(game);
    if (game->won || game->lost || game->paused) return;
    game_play(game, dt);
}

/**
 * @brief Draw one door as a sliding slab, turned to lie in its wall.
 * @param game The game that owns the door model.
 * @param door The door to draw.
 * @return Nothing.
 */
static void game_draw_door(Game *game, Door door)
{
    float angle = door.along_x ? 0.0f : 90.0f;
    DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle,
                (Vector3){ 1, 1, 1 }, WHITE);
}

/**
 * @brief Draw every door.
 * @param game The game holding the doors.
 * @return Nothing.
 */
static void game_draw_doors(Game *game)
{
    for (int i = 0; i < game->door_count; i++) {
        game_draw_door(game, game->doors[i]);
    }
}

/**
 * @brief Draw one uncollected piece as the slowly spinning brass gear.
 * @param game The game that owns the gear model.
 * @param item The piece to draw.
 * @return Nothing.
 */
static void game_draw_item(Game *game, Item item)
{
    DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 },
                (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);
}

/**
 * @brief Draw every piece that has not yet been collected.
 * @param game The game holding the pieces.
 * @return Nothing.
 */
static void game_draw_items(Game *game)
{
    for (int i = 0; i < game->item_count; i++) {
        if (!game->items[i].taken) game_draw_item(game, game->items[i]);
    }
}

/**
 * @brief Draw the exit pillar: green once the inventory is full, else red.
 * @param game The game to read the inventory from.
 * @return Nothing.
 */
static void game_draw_exit(Game *game)
{
    int open = items_taken(game->items, game->item_count) >= game->item_count;
    Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };
    DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f,
                (Vector3){ 1, 1, 1 }, color);
}

/**
 * @brief Draw one spinning rotor on one of a drone's four motors.
 * @param game The game that owns the rotor model.
 * @param drone The drone the rotor belongs to.
 * @param sx Which side along X the motor sits, +1 or -1.
 * @param sz Which side along Z the motor sits, +1 or -1.
 * @return Nothing.
 */
static void game_draw_rotor(Game *game, Drone drone, float sx, float sz)
{
    Vector3 at = { drone.pos.x + sx * DRONE_MOTOR_OFF, drone.pos.y + DRONE_ROTOR_Y,
                   drone.pos.z + sz * DRONE_MOTOR_OFF };
    DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, drone.spin * sx * sz,
                (Vector3){ 1, 1, 1 }, WHITE);
}

/**
 * @brief Draw one drone: its quadcopter body and a rotor on each motor.
 * @param game The game that owns the drone and rotor models.
 * @param drone The drone to draw.
 * @return Nothing.
 */
static void game_draw_drone(Game *game, Drone drone)
{
    DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);
    for (int i = 0; i < 4; i++)
        game_draw_rotor(game, drone, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);
}

/**
 * @brief Draw every living drone.
 * @param game The game holding the drones.
 * @return Nothing.
 */
static void game_draw_drones(Game *game)
{
    for (int i = 0; i < game->drone_count; i++) {
        if (game->drones[i].alive) game_draw_drone(game, game->drones[i]);
    }
}

/**
 * @brief Draw the drones and their fire blasts in the 3D world.
 * @param game The game to draw the action of.
 * @return Nothing.
 */
static void game_draw_combat(Game *game)
{
    game_draw_drones(game);
    blasts_draw(game->blasts);
}

/** Hang the textured shotgun off the camera; defined below. */
static void game_draw_gun(Game *game);

/**
 * @brief Clear only the depth, then draw the shotgun over the finished scene.
 *        The gun never clips into walls, and its own near parts still hide
 *        its far parts.
 * @param game The game to read the weapon and camera from.
 * @return Nothing.
 */
static void game_draw_viewmodel(Game *game)
{
    rlDrawRenderBatchActive();
    rlColorMask(false, false, false, false);
    rlClearScreenBuffers();  // colour is masked, so only the depth is cleared
    rlColorMask(true, true, true, true);
    game_draw_gun(game);
}

/**
 * @brief Draw the whole 3D scene: level, doors, pieces, exit and the action.
 * @param game The game to draw.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    game_draw_doors(game);
    game_draw_items(game);
    game_draw_exit(game);
    game_draw_combat(game);
    if (!game->won && !game->lost) game_draw_viewmodel(game);
    EndMode3D();
}

/**
 * @brief Draw one line of white text centered across the screen.
 * @param text The words to draw.
 * @param y How far down the screen to draw them, in pixels.
 * @return Nothing.
 */
static void game_hud_line(const char *text, int y)
{
    int width = MeasureText(text, 30);
    DrawText(text, (GetScreenWidth() - width) / 2, y, 30, RAYWHITE);
}

/**
 * @brief Draw this run's time under the win message, and the best to beat.
 * @param game The game to read the clock and the best time from.
 * @return Nothing.
 */
static void game_hud_best(Game *game)
{
    int y = GetScreenHeight() / 2 + 60;
    if (game->played <= game->best) {
        game_hud_line(TextFormat("NEW BEST TIME: %.1f s", game->played), y);
        return;
    }
    game_hud_line(TextFormat("Time: %.1f s   Best: %.1f s", game->played, game->best), y);
}

/**
 * @brief Draw the big win message across the middle of the screen.
 * @param game The game to read the times from.
 * @return Nothing.
 */
static void game_hud_win(Game *game)
{
    const char *text = "YOU WIN";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80,
             (Color){ 46, 255, 138, 255 });
    game_hud_best(game);
}

/**
 * @brief Work out where a spot in the world lands on the radar: ahead of the
 *        player is up, and the player's right is right.
 * @param player The player, who sits at the middle of the radar.
 * @param spot The spot in the world.
 * @param middle The middle of the radar on the screen.
 * @return The point on the screen, in pixels.
 */
static Vector2 game_radar_point(const Player *player, Vector3 spot, Vector2 middle)
{
    Vector3 to = Vector3Subtract(spot, player->position);
    Vector3 ahead = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
    float scale = RADAR_SIZE / RADAR_RANGE;
    float x = middle.x + Vector3DotProduct(to, player_right(player)) * scale;
    float y = middle.y - Vector3DotProduct(to, ahead) * scale;
    return (Vector2){ x, y };
}

/**
 * @brief Draw one dot on the radar, if the spot is near enough to fit.
 * @param player The player at the middle of the radar.
 * @param spot The spot in the world to mark.
 * @param middle The middle of the radar on the screen.
 * @param color The colour of the dot.
 * @return Nothing.
 */
static void game_radar_blip(const Player *player, Vector3 spot, Vector2 middle, Color color)
{
    Vector2 at = game_radar_point(player, spot, middle);
    if (Vector2Distance(at, middle) > RADAR_SIZE) return;
    DrawCircleV(at, 5.0f, color);
}

/**
 * @brief Draw the radar at the top right: the player and every living drone.
 * @param game The game to read the player and the drones from.
 * @return Nothing.
 */
static void game_radar(Game *game)
{
    Vector2 middle = { GetScreenWidth() - RADAR_SIZE - 20.0f, RADAR_SIZE + 20.0f };
    DrawCircleV(middle, RADAR_SIZE, Fade(BLACK, 0.6f));
    DrawCircleV(middle, 4.0f, RAYWHITE);
    for (int i = 0; i < game->drone_count; i++) {
        if (game->drones[i].alive) game_radar_blip(&game->player, game->drones[i].pos, middle, RED);
    }
}

/**
 * @brief Draw the inventory count, the controls hint and the radar.
 * @param game The game to read the inventory from.
 * @return Nothing.
 */
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    int left = drones_alive(game->drones, game->drone_count);
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, Shift sprint, P pause, click to shoot, E for doors/exit", 20, 54,
             18, GRAY);
    game_radar(game);
}

/**
 * @brief Draw the clock: the seconds played in this run, to one decimal.
 * @param game The game to read the clock from.
 * @return Nothing.
 */
static void game_hud_time(Game *game)
{
    DrawText(TextFormat("Time: %.1f", game->played), 20, 114, 22, RAYWHITE);
}

/**
 * @brief Draw the health bar, the score, the god-mode tag and the clock.
 * @param game The game to read the status from.
 * @return Nothing.
 */
static void game_hud_status(Game *game)
{
    DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });
    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
    DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
    if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });
    game_hud_time(game);
}

/**
 * @brief Draw the big game-over message across the middle of the screen.
 * @return Nothing.
 */
static void game_hud_lost(void)
{
    const char *text = "GAME OVER";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 220, 70, 60, 255 });
}

/**
 * @brief Draw whichever big message or the playing HUD the state calls for.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud_end(Game *game)
{
    if (game->won) game_hud_win(game);
    if (game->lost) game_hud_lost();
    if (!game->won && !game->lost) game_hud_play(game);
    if (game->won || game->lost) game_hud_line("Press R to play again", GetScreenHeight() / 2 + 110);
    if (game->paused) game_hud_line("PAUSED - press P to go on", GetScreenHeight() / 2 + 60);
}

/**
 * @brief Draw a clean crosshair at the center of the screen.
 * @return Nothing.
 */
static void game_crosshair(void)
{
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
    Color c = (Color){ 240, 240, 240, 230 };
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
}

/**
 * @brief Orient and place the gun model from the camera's forward axis.
 * @param gun The gun model whose transform to set.
 * @param f The camera's forward axis; the barrel points this way.
 * @param p Where to hang the gun, in world space.
 * @return Nothing.
 */
static void game_gun_place(Model *gun, Vector3 f, Vector3 p)
{
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
    float s = 0.85f;
    Matrix m = { r.x * s, u.x * s, -f.x * s, p.x, r.y * s, u.y * s, -f.y * s, p.y,
                 r.z * s, u.z * s, -f.z * s, p.z, 0.0f, 0.0f, 0.0f, 1.0f };
    gun->transform = m;
}

/**
 * @brief Work out where to hang the gun: forward, right and down from the eye.
 * @param game The game whose player and weapon drive the placement.
 * @param f The camera's forward axis.
 * @return The world-space point to place the gun at.
 */
static Vector3 game_gun_pos(Game *game, Vector3 f)
{
    Camera3D cam = player_camera(&game->player);
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
    float reach = 0.42f - game->weapon.cooldown * 0.06f;
    Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));
    p = Vector3Add(p, Vector3Scale(r, 0.16f));
    return Vector3Add(p, Vector3Scale(u, -0.22f));
}

/**
 * @brief Flash a bright ball at the muzzle for one frame after firing.
 * @param tip Where the end of the barrel is, in world space.
 * @return Nothing.
 */
static void game_gun_flash(Vector3 tip)
{
    // The core first: the see-through glow drawn after it blends over it.
    DrawSphere(tip, 0.05f, (Color){ 255, 245, 200, 255 });
    DrawSphere(tip, 0.09f, (Color){ 255, 180, 60, 150 });
}

/**
 * @brief Draw the first-person shotgun, hung off the camera and kicking back.
 * @param game The game whose weapon to draw.
 * @return Nothing.
 */
static void game_draw_gun(Game *game)
{
    Vector3 f = player_forward(&game->player);
    Vector3 p = game_gun_pos(game, f);
    game_gun_place(&game->gun, f, p);
    DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);
    if (game->weapon.muzzle > 0.0f) game_gun_flash(Vector3Add(p, Vector3Scale(f, 0.74f)));
}

/**
 * @brief Draw the screen overlay: status, then the crosshair while playing.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    game_hud_status(game);
    if (!game->won && !game->lost) game_crosshair();
    game_hud_end(game);
}

/**
 * @brief Draw one whole frame: the 3D scene, then the screen text.
 * @param game The game to draw.
 * @return Nothing.
 */
static void game_draw(Game *game)
{
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(game, camera);
    game_hud(game);
    EndDrawing();
}

/**
 * @brief Give the seconds since the last frame, held to FRAME_MAX at most.
 *        The second frame would otherwise count the whole loading time.
 * @return The step to advance the game by.
 */
static float game_dt(void)
{
    float dt = GetFrameTime();
    return dt > FRAME_MAX ? FRAME_MAX : dt;
}

/**
 * @brief Run one frame: advance the game, then draw it.
 * @param game The game to run.
 * @return Nothing.
 */
static void game_frame(Game *game)
{
    game_update(game, game_dt());
    game_draw(game);
}

void game_start(Game *game)
{
    game_open_window();
    world_load();
    sfx_load(&game->sfx);
    game_make_models(game);
    game_reset(game);
    game->best = 0.0f;
    game->paused = 0;
}

void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}

/**
 * @brief Unload every prop model the game loaded.
 * @param game The game that owns the models.
 * @return Nothing.
 */
static void game_drop_models(Game *game)
{
    UnloadModel(game->door_model);
    UnloadModel(game->item_model);
    UnloadModel(game->exit_model);
    UnloadModel(game->drone);
    UnloadModel(game->rotor);
    UnloadModel(game->gun);
}

void game_stop(Game *game)
{
    game_drop_models(game);
    sfx_unload(&game->sfx);
    world_unload();
    CloseWindow();
}
```

### Breaking Down `game.c`

The file has 57 functions. Ten are new and nine are changed. The other 38 are word for word the engine's, and each was walked line by line in the week that built it. They are listed here so that no line of the file goes unmentioned.

**The top of the file**

| Lines | What they do |
| ----- | ------------ |
| `#include "game.h"`, `"world.h"`, `<raymath.h>`, `<rlgl.h>` | The file's own header, the level, the vector helpers, and the low-level drawing calls the gun needs. |
| `static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };` | Where the exit pillar stands. |
| `#define FRAME_MAX 0.05f` | The longest step one frame may take. The engine's, from Week 25. |
| `#define EXIT_RANGE 2.6f` | How near you must be to use the exit. |
| `#define STEP_STRIDE 1.8f` | Meters walked between footsteps. |
| `#define HURT_RATE 22.0f` | Health lost each second while a drone touches you. |
| `#define DRONE_SCORE 100` | Points for a drone. |
| `#define RADAR_RANGE 20.0f` | **New.** How far the radar sees, in meters. |
| `#define RADAR_SIZE 100.0f` | **New.** The radius of the radar on the screen, in pixels. |

**Starting up** (from Weeks 10 and 18)

| Function | What it does |
| -------- | ------------ |
| `game_open_window` | Asks for smooth edges, opens a 1600 by 900 window, asks for 60 frames a second, and takes hold of the mouse. **Changed** only in the title text. |
| `game_crisp_tex` | Gives one texture mipmaps and sharp filtering, if the slot holds a texture. |
| `game_crisp` | Does that for all 12 texture slots of every material of a model. |
| `game_prop_model` | Loads one model, sharpens it, gives every material the level's shader, and calls `world_mute_metal` so that only metal parts shine like metal. |
| `game_make_models` | Loads the six prop models. |

**Resetting**

| Function | Lines | What they do |
| -------- | ----- | ------------ |
| `game_reset_state` | `game->won = 0;` to `game->step_walked = 0.0f;` | Clears the end states, fills the health, and zeroes the score, the cheat and the footstep distance. |
| | `game->played = 0.0f;` | **New.** Zeroes the clock. Note what is **not** here: `best`. |
| `game_reset` | Six `..._init` calls, then `game_reset_state` | Unchanged. Puts everything back to the start. This week it gets a second caller: `game_again`. |

**Moving and using** (Weeks 19 to 23)

| Function | What it does |
| -------- | ------------ |
| `game_footsteps` | Unchanged. Adds up distance moved and plays a step each 1.8 m. |
| `game_move` | Unchanged. Turn, walk, get pushed out of walls and doors, slide the doors, count footsteps. `player_walk` inside it now sprints, and nothing here had to change. |
| **`game_record`** | **New.** `if (game->best <= 0.0f \|\| game->played < game->best) game->best = game->played;` No best yet, or a faster run: keep this time. |
| `game_try_exit` | **Changed.** Too far from the exit: leave. Pieces missing: play the locked sound and leave. Otherwise set `won`, then the new line `game_record(game);`, then play the win sound. The record is taken at the one place a win can happen. |
| `game_use` | Unchanged. On E, toggle a near door, or else try the exit. |
| `game_pickups` | Unchanged. Collect a piece you are standing on. |

**Fighting** (Weeks 25 to 29, all unchanged)

| Function | What it does |
| -------- | ------------ |
| `game_kill_drone` | Starts a blast where the drone was, plays the boom, adds 100. |
| `game_fire` | On a click, if the gun is ready: start the cooldown, play the shot, and ask `drones_shoot` which drone was hit. It is handed the doors, because a shut door stops a shot. |
| `game_hurt` | While a drone touches you, drain health. At zero, set `lost`. |
| `game_cheat` | Watches for G, O, D in order. |
| `game_combat` | Ticks the gun, flies the drones, ages the blasts, then hurts and fires. |

**The update**

| Function | Lines | What they do |
| -------- | ----- | ------------ |
| **`game_again`** | `if (!game->won && !game->lost) return;` | **New.** Still playing: do nothing. |
| | `if (IsKeyPressed(KEY_R)) game_reset(game);` | Game over and R pressed: start again. |
| **`game_pause`** | `if (game->won \|\| game->lost) return;` | **New.** Nothing to pause on an end screen. |
| | `if (IsKeyPressed(KEY_P)) game->paused = !game->paused;` | P flips between frozen and running. |
| **`game_play`** | `game->played += dt;` | **New.** The clock. |
| | `game_move`, `game_use`, `game_pickups`, `game_combat` | The four jobs of a playing frame. |
| `game_update` | `game_cheat(game);` | **Changed.** The cheat is watched even on the end screens, as before. |
| | `game_again(game);` | Must be before the `return` below. |
| | `game_pause(game);` | So must this, or a paused game could never go on. |
| | `if (game->won \|\| game->lost \|\| game->paused) return;` | Game over or paused: nothing moves, and the clock does not count. |
| | `game_play(game, dt);` | Otherwise, play one frame. |

**Drawing the world** (Weeks 18 to 28, all unchanged)

| Function | What it does |
| -------- | ------------ |
| `game_draw_door`, `game_draw_doors` | Draw each door's slab where `door_slab_pos` says, turned 90 degrees in the walls that run the other way. |
| `game_draw_item`, `game_draw_items` | Draw each piece not yet taken, as a slowly turning gear. |
| `game_draw_exit` | Draw the pillar, green if you hold every piece and red if not. |
| `game_draw_rotor`, `game_draw_drone`, `game_draw_drones` | Draw each living drone's body and its four spinning rotors. |
| `game_draw_combat` | Draw the drones, then the blasts. |
| `game_draw_gun` (declared early) and `game_draw_viewmodel` | Clear only the depth, then draw the gun over the finished scene, so it never cuts into a wall. |
| `game_draw_world` | Everything 3D, in order, between `BeginMode3D` and `EndMode3D`. The gun is left out on the end screens. |

**The HUD**

| Function | Lines | What they do |
| -------- | ----- | ------------ |
| **`game_hud_line`** | `int width = MeasureText(text, 30);` | **New.** How wide the words are at size 30. |
| | `DrawText(text, (GetScreenWidth() - width) / 2, y, 30, RAYWHITE);` | Draw them so the same gap is left on each side. |
| **`game_hud_best`** | `int y = GetScreenHeight() / 2 + 60;` | **New.** Just under `YOU WIN`. |
| | `if (game->played <= game->best) { ... return; }` | This run is the best: say `NEW BEST TIME` and leave. |
| | The last `game_hud_line(...)` | If not: this time, and the time to beat. |
| `game_hud_win` | `const char *text`, `MeasureText`, `DrawText` | **Changed.** The big green `YOU WIN`, as before. It now takes the game... |
| | `game_hud_best(game);` | ...so it can draw the times under it. |
| **`game_radar_point`** | `to`, `ahead`, `scale`, `x`, `y`, `return` | **New.** Where a spot in the world lands on the radar (Part 8). |
| **`game_radar_blip`** | `Vector2 at = ...;` | **New.** Where the dot goes. |
| | `if (Vector2Distance(at, middle) > RADAR_SIZE) return;` | Off the map: draw nothing. |
| | `DrawCircleV(at, 5.0f, color);` | The dot. |
| **`game_radar`** | `Vector2 middle = ...;` | **New.** The top right corner. |
| | The two `DrawCircleV` lines | The dark disc, then you in the middle. |
| | The `for` loop | A red dot for each living drone. |
| `game_hud_play` | Count the pieces and living drones, draw the top line, draw the grey help line | **Changed.** The help line now says `Shift sprint, P pause`, and is split over two lines to fit the width limit. |
| | `game_radar(game);` | **New.** The radar, while playing. |
| **`game_hud_time`** | `DrawText(TextFormat("Time: %.1f", game->played), 20, 114, 22, RAYWHITE);` | **New.** The clock, under the health bar. |
| `game_hud_status` | Two rectangles for the health bar, the score, the `GOD` tag | Unchanged lines. |
| | `game_hud_time(game);` | **Changed** by this line. `game_hud_status` is drawn in every state, so the clock stays on the end screens, frozen at your final time. |
| `game_hud_lost` | The big red `GAME OVER` | Unchanged. |
| `game_hud_end` | `if (game->won) game_hud_win(game);` | **Changed.** Passes the game. |
| | The `lost` and playing lines | Unchanged. |
| | `if (game->won \|\| game->lost) game_hud_line("Press R to play again", ...);` | **New.** The hint, on both end screens, 110 pixels below the middle. |
| | `if (game->paused) game_hud_line("PAUSED - press P to go on", ...);` | **New.** Says why nothing is moving. |
| `game_crosshair` | Four short lines and a dot | Unchanged. |

**The gun** (Week 26, all unchanged)

| Function | What it does |
| -------- | ------------ |
| `game_gun_place` | Builds the gun's transform from the camera's forward, right and up directions. |
| `game_gun_pos` | Works out where to hang it: forward, right and down from the eye, pulled back while the cooldown runs. |
| `game_gun_flash` | A pale core at the muzzle, then a see-through orange glow around it. |
| `game_draw_gun` | Places the gun, draws it, and flashes if it has just fired. |

**The frame, and the three public functions**

| Function | Lines | What they do |
| -------- | ----- | ------------ |
| `game_hud` | Status, crosshair while playing, then the end messages or the play HUD | Unchanged. |
| `game_draw` | Camera, `BeginDrawing`, clear, world, HUD, `EndDrawing` | Unchanged. |
| `game_dt`, `game_frame` | Take the frame time, held to `FRAME_MAX`, then update and draw | Unchanged. |
| `game_start` | Open the window, load the world, the sounds and the models, reset | **Changed** by the next two lines. |
| | `game->best = 0.0f;` | **New.** Once only. No best time yet. |
| | `game->paused = 0;` | **New.** Once only. The game starts running. |
| `game_run` | The loop: `game_frame` until the window should close | Unchanged. |
| `game_drop_models`, `game_stop` | Unload the models, the sounds and the world; close the window | Unchanged. |

### `main.c`: the diff

```diff
--- engine/main.c
+++ WEEK031/main.c
@@ -4,20 +4,21 @@
  * Email: kevin@mytechnotalent.com
  * GitHub: https://github.com/mytechnotalent
  * File: main.c
- * Desc: The final game's start: open the game, run frames until the window
- *       closes, then clean up. Gather every inventory piece, open the doors
- *       with E, and reach the exit to win.
+ * Desc: The start of the Week 31 program: step into the engine folder for the
+ *       assets, open the modded game, run frames until the window closes,
+ *       then clean up.
  * Created: 2026-12-30
  */
 #include "game.h"
 
 /**
- * @brief Program entry point for the final game.
+ * @brief Program entry point for the Week 31 game: the engine with five mods.
  * @return Zero when the program ends well.
  */
 int main(void)
 {
     Game game;
+    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
     game_start(&game);
     game_run(&game);
     game_stop(&game);
```

### `main.c`: in full

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 31 program: step into the engine folder for the
 *       assets, open the modded game, run frames until the window closes,
 *       then clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 31 game: the engine with five mods.
 * @return Zero when the program ends well.
 */
int main(void)
{
    Game game;
    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

### Breaking Down `main.c`

| Line | What it does |
| ---- | ------------ |
| `#include "game.h"` | Everything `main` needs: the `Game` type and the three functions. It brings in `raylib.h` too. |
| `int main(void)` | Where the program starts. |
| `Game game;` | The one variable that holds the whole game. It is not cleared: its bytes are whatever was there. `game_start` fills in the fields, which is why `game->best = 0.0f;` had to be written there. |
| `ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));` | Steps from this folder into `../engine`, where the assets and shaders are. The engine's own `main.c` does not have this line, because it is already there. |
| `game_start(&game);` | Opens the window and loads everything. |
| `game_run(&game);` | Runs frames until you press Esc or close the window. |
| `game_stop(&game);` | Unloads everything and closes the window. |
| `return 0;` | Tells macOS all went well. |

---

## Part 10: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the finished game with five mods.
#
# BRIEF:
# make        builds mod, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := mod

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game, mods and all
SOURCES := main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c

# Build the program by default
all: $(PROGRAM)

# Compile and link the program with raylib and the frameworks
$(PROGRAM): $(SOURCES)
	$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@

# Remove the program that was built
clean:
	rm -f $(PROGRAM)

# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

### Breaking Down the `Makefile`

| Lines | What they do |
| ----- | ------------ |
| The `#` banner | Comments for people. `make` ignores every line that starts with `#`. |
| `PROGRAM := mod` | The name of the program to build. |
| `CC := cc` | The compiler: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on every warning, and look for `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs for windows, input, sound and graphics. The `\` joins the first line to the next. |
| `SOURCES := main.c game.c world.c ... effects.c` | All eleven C files. The list is the same as the engine's, because this week added functions and no new files. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `mod`. |
| `$(PROGRAM): $(SOURCES)` | `mod` depends on the eleven C files. If any is newer than `mod`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the target, `mod`. The line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not of files. |

> **Watch out:** the rule lists only the `.c` files. If you change only a header, such as `PLAYER_SPRINT` in `player.h`, `make` sees no newer `.c` file and builds nothing. Run `make clean` and then `make`. This catches everybody who tunes constants.

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the finished game with five mods.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, mod.
# Give the word run to start the game after it is built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of this week, where the C files live
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

# Every C file of the game, mods and all
SOURCES="main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o mod
echo "Built: mod"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./mod
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="..."` and `FRAMEWORKS="..."` | The same two lists as in the `Makefile`. |
| `cc -std=c17 ... -o mod` | The same compile-and-link command, written out in full. It always rebuilds, so it does not have the header trap that `make` has. |
| `echo "Built: mod"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./mod; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 11: Build and Run It

From the `WEEK031` folder:

```
make
```

`make` prints the one command it runs, and no warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o mod
```

Check the house standard from the `CFZME` folder:

```
python3 tools/check_standard.py WEEK031
```

```
standard: all clean
```

That one line means: every file has its header, no function is over eight lines, every function has its Doxygen comment, and the formatting matches the repo's style. Mods 3 to 7 added eleven functions and broke none of those rules.

Now run it:

```
./mod
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** you added no new models, sounds or textures. Should the files in the loading log be any different from the engine's?

They should not be, and they are not. Among raylib's lines are the same files as before:

```
INFO: FILEIO: [assets/level.glb] File loaded successfully
INFO: FILEIO: [assets/lightmap.png] File loaded successfully
INFO: FILEIO: [assets/sounds/pickup.wav] File loaded successfully
INFO: FILEIO: [assets/sounds/door.wav] File loaded successfully
INFO: FILEIO: [assets/sounds/locked.wav] File loaded successfully
INFO: FILEIO: [assets/sounds/step.wav] File loaded successfully
INFO: FILEIO: [assets/sounds/win.wav] File loaded successfully
INFO: FILEIO: [assets/sounds/shotgun.wav] File loaded successfully
INFO: FILEIO: [assets/sounds/explosion.wav] File loaded successfully
INFO: FILEIO: [assets/door.glb] File loaded successfully
INFO: FILEIO: [assets/item.glb] File loaded successfully
INFO: FILEIO: [assets/exit.glb] File loaded successfully
INFO: FILEIO: [assets/drone.glb] File loaded successfully
INFO: FILEIO: [assets/rotor.glb] File loaded successfully
INFO: FILEIO: [assets/gun.glb] File loaded successfully
```

Every line says `INFO` and `loaded successfully`. The `ChangeDirectory` line did its job.

Now play, and test each mod on purpose:

| Test | What to do | What should happen |
| ---- | ---------- | ------------------ |
| The clock | Look under the health bar as the game appears | `Time:` starts near 0.0 and counts up |
| Sprint | Hold **W**, then also hold **Shift** | You speed up, and the footsteps come faster |
| Sprint and walls | Sprint straight at a shut door | You stop. You do not pass through |
| Pause | Press **P** in front of a drone, and wait | `PAUSED`. Drones, health and clock hold still |
| Go on | Press **P** again | Everything carries on from where it was |
| Radar | Turn all the way round with the mouse | The red dots circle the white one. A drone you face is at the top |
| Radar and shooting | Burst a drone | Its dot is gone |
| R while playing | Press **R** in the middle of a run | Nothing happens |
| Win | Collect three pieces, go to the exit, press **E** | `YOU WIN`, `NEW BEST TIME`, `Press R to play again`. The clock has stopped |
| Play again | Press **R** | You are back at the start. The clock is at 0. All drones are back |
| Beat it, or not | Win again, slower | `Time: ... Best: ...` with the old best kept |
| Lose | Stand still in front of the drones | `GAME OVER` and `Press R to play again`. No time line: only a win counts |

That table is a **test plan**: a list, written before you play, of what to try and what should happen. Each row is one thing a mod promised. Write one for every mod you make.

---

## Part 12: Watch It Run

These four pictures were taken from this week's program, `mod`. A short test routine was added to a copy of it, to take the pictures with nobody at the keyboard. For the first two it lets the game run, and sets `paused` itself, just as the P key would. For the last two it removes the drones, sets the score, marks the pieces as collected, stands the player in front of the exit and uses it. It does that twice, slower the second time. So the times are short. The text on the screen is drawn by exactly the code in Part 9.

![The start of the game with a white line reading Time: 2.6 under the red health bar, a round dark radar with red dots at the top right, and two red drones flying toward the player.](img/WEEK031-FIG01.png)

**Figure 1.** Two and a half seconds into a run. Look for:

- The new line `Time: 2.6` at the top left, under the red health bar. That is `game_hud_time`.
- The grey help line above the bar. It now says `Shift sprint, P pause`.
- The radar at the top right. The white dot is you. The two red dots just above it are the two drones you can see. The row of four further up is the drones of rooms B and C, ahead of you behind walls. The two on the right are room D.
- `Drones: 8` and eight red dots: the radar and the count agree.

![The same room with the two drones close up, the words PAUSED - press P to go on across the middle, and the radar showing two red dots almost touching the white one.](img/WEEK031-FIG02.png)

**Figure 2.** Paused, a moment later. Look for:

- `PAUSED - press P to go on` across the middle.
- `Time: 3.3`. It will say 3.3 for as long as the game is paused.
- The drones are much closer than in Figure 1, and on the radar their two dots have moved down to the white one.
- The gear has turned since Figure 1, and would go on turning. That is the limit from Part 7.

![The win screen: YOU WIN in green, NEW BEST TIME: 11.0 s under it, then Press R to play again.](img/WEEK031-FIG03.png)

**Figure 3.** The first win. Look for:

- `YOU WIN` in green, and under it, in white, `NEW BEST TIME: 11.0 s`. There was no best before, so `game_record` kept this time, and `game_hud_best` found `played` equal to `best`.
- `Press R to play again` on the third line. That is the same `game_hud_line` helper, called from `game_hud_end`.
- At the top left, `Time: 11.0`. It matches the middle of the screen, and it has stopped. The second of pause is not in it.
- The health bar is a little short of full: the drones got a touch in before the pause.
- No crosshair, no gun, no radar, no help line. Those are drawn only while you play.

![The second win screen: YOU WIN, then Time: 15.7 s and Best: 11.0 s, then Press R to play again.](img/WEEK031-FIG04.png)

**Figure 4.** The second win, after a reset, and slower. Look for:

- `Time: 15.7 s   Best: 11.0 s`. This run took 15.7 seconds. That is not less than 11.0, so `game_record` changed nothing.
- The best time, 11.0, is the one from Figure 3. It lived through `game_reset`, because `game_reset_state` does not touch `best`.
- The clock at the top left says `15.7`. It was set back to zero by the reset and counted up again.

---
## Part 13: Where to Go Next

The book ends here. What you can do does not. Here are honest pointers, each to something real, with the first thing to try.

### More C

You know the heart of C: types, functions, `if`, loops, arrays, structs, pointers and strings. Three big things were left out, because the game did not need them.

| Topic | What it is | A first thing to try |
| ----- | ---------- | -------------------- |
| **Files** | Reading and writing data on the disk with `fopen`, `fprintf`, `fscanf` and `fclose`, from `<stdio.h>` | Save the best time to a file called `best.txt` when you win, and read it back in `game_start`. |
| **`malloc` and `free`** | Asking for memory while the program runs, from `<stdlib.h>`. Every array in this book had a size fixed when you compiled it (`DRONE_MAX`). With `malloc` the size can be decided while the game runs. | Read the number of drones from a file, then make an array of exactly that size. |
| **The standard library** | The functions that come with every C compiler: `<string.h>` for text, `<math.h>` for math, `<stdlib.h>` for random numbers and sorting, `<time.h>` for the date | Use `rand` to start each drone at a slightly different spot every run. |

Two books are worth owning. *The C Programming Language* by Brian Kernighan and Dennis Ritchie is short, exact and written by the people who made C. It is not a gentle book, but after 31 weeks you are ready for it. *C Programming: A Modern Approach* by K. N. King is longer, slower and has many exercises. For looking up one function, the C pages of [cppreference.com](https://en.cppreference.com/w/c) list every function of the standard library.

> **Watch out:** `malloc` is where C gets dangerous. Forget to `free` and the program leaks memory. `free` twice, or use memory after you freed it, and you have the same kind of bug as the overflow in Part 3: no warning, and trouble later, somewhere else. Go slowly, and keep building with `-Wall -Wextra`.

### More raylib

You used perhaps forty raylib functions. There are several hundred.

| Where | What is there |
| ----- | ------------- |
| The [raylib cheatsheet](https://www.raylib.com/cheatsheet/cheatsheet.html) | Every function on one page, grouped by job. Read it once from top to bottom, just to learn what exists. |
| The [raylib examples](https://www.raylib.com/examples.html) | Small complete programs, each showing one thing: a gamepad, a 2D camera, a particle effect, music that streams from a file. Each one is a single short C file you can read in ten minutes. |
| `lib/include/raylib.h` in this repo | The real header. Every function has a one-line comment. It is the cheatsheet, already on your Mac. |

A first thing to try: `DrawFPS(20, 140);` at the end of `game_hud_status`. One line, and you can see how fast your game really runs.

### More Blender

You built a level, a door, a gear, a pillar, a drone and a shotgun, by hand and by script. Two big parts of Blender were not used at all.

| Topic | What it is |
| ----- | ---------- |
| **Modelling** past boxes | Everything in this book was made of boxes and cylinders with bevels. Blender can also push and pull single points, cut loops into a shape, and sculpt it like clay. |
| **Animation** | Moving parts that are stored in the model file. The drone's rotors and the sliding doors were moved by C code. A walking creature needs a skeleton inside it and a set of poses, and raylib can load and play those. |

The [Blender manual](https://docs.blender.org/manual/) is free and complete. A first thing to try: change one number in `engine/build_props.py`, in a copy, run it with `--background`, and look at the new model. You already know how. That is a mod too.

### Game design

You have seen this week that the code is the smaller half. `DRONE_SPEED` at 1.3 or 4.0 is the same code and a different game. Deciding which is better, and why, is **game design**.

The best way to learn it is the loop from Part 1, with other people. Give your mod to a friend. Say nothing. Watch where they get stuck, where they get bored, and what they try that you never thought of. Write it down. Change one thing. Watch again.

One book: *The Art of Game Design: A Book of Lenses* by Jesse Schell. It is a book of questions to ask about your own game.

### More git

You know five commands. The free book [Pro Git](https://git-scm.com/book) covers the rest. Read chapters 1 to 3. The first new thing to learn is the **branch**: a second line of history, so you can try a risky mod without touching the version that works.

### The author's other courses

This book taught C from the top: you wrote C, and the compiler turned it into the machine's own instructions, which you looked at in LLDB. The author's other free courses start from the other end: the machine itself.

| Course | Where | What it is |
| ------ | ----- | ---------- |
| Embedded Hacking | [github.com/mytechnotalent/Embedded-Hacking](https://github.com/mytechnotalent/Embedded-Hacking) | A FREE comprehensive step-by-step embedded hacking course covering Embedded Software Development to Reverse Engineering. It has the same shape as this book: weeks, notebooks, slides and a free PDF. It runs on a small real computer, the RP2350, and it expects that you already know bare-metal assembly basics. |
| RP2350 ARM Assembler Course | [github.com/mytechnotalent/RP2350-ARM-ASM-Tutorial](https://github.com/mytechnotalent/RP2350-ARM-ASM-Tutorial) | ARM assembly on the same chip, chapter by chapter. A good bridge from this book to Embedded Hacking. |
| Reverse Engineering Self-Study Course | [github.com/mytechnotalent/Reverse-Engineering](https://github.com/mytechnotalent/Reverse-Engineering) | A FREE reverse engineering self-study course, one short lesson at a time. |

All of the author's work is at [github.com/mytechnotalent](https://github.com/mytechnotalent).

You are better prepared for those than you may think. You have stepped through machine instructions in every companion notebook of this book. You have watched a `float` overwrite an `int` and know why. A **buffer overflow** is the first thing a reverse engineer learns to look for, and you have now made one, watched it crash, and fixed it.

---

## Part 14: Look How Far You Came

### From one line to a game

In Week 1 you built a program called `works`. Its whole job was one line:

```
All your tools work.
```

That was the start: proof that a text file could become a program on your Mac.

![The finished game's win screen: YOU WIN in green letters in front of the green exit pillar, with a red drone at each edge of the picture.](img/WEEK031-FIG05.png)

**Figure 5.** The finished game, at the moment of winning. Look at what is in this one picture, and where each thing came from:

| In the picture | You built it in |
| -------------- | --------------- |
| A window, redrawn sixty times a second | Week 10 |
| A 3D view through a camera | Weeks 11 and 12 |
| The floor, the walls, the ceiling and its beams, and the stacked crates | Weeks 13 to 15 |
| The surfaces: checkered tile, rough plaster and wood | Week 16 |
| The baked light and shadow on them | Weeks 17 and 18 |
| Walls and crates you cannot walk through | Week 19 |
| The green exit pillar, and green meaning "open" | Week 22 |
| The two red drones at the left and right edges | Weeks 24 and 25 |
| The red health bar and `Score: 0` at the top left | Week 29 |
| The words `YOU WIN` | Week 22 |

`Score: 0`, with drones still in the air: this run was won without one drone destroyed. The game allows that. Nobody wrote it down as a rule. It follows from the rules you did write: the exit asks for three pieces, and it never asks about the drones.

And under the picture, where you cannot see it, is everything from Weeks 1 to 9. Every one of those things is a `struct`. Every list of them is an array. Every function that changes one takes a pointer to it. The words on the screen are strings. The decision to draw `YOU WIN` is an `if`.

### What you can do now

| Thirty-one weeks ago | Now |
| -------------------- | --- |
| A program was a thing other people made | You have written one: 21 files and about two and a half thousand lines |
| A crash was a mystery | You can stop a program in LLDB, read its memory, and say which line went wrong |
| A 3D game was magic | It is a loop: read the keys, move the numbers, draw the models. Sixty times a second |
| A 3D model was something you download | You have built a level and six props from boxes, by hand and by script |
| Changing a game was impossible | It is a copy, one change, a build, a test, and a commit |

Nothing in the game is hidden from you. You have read every line of it, and this week you changed it and it still worked. That is the difference between using a thing and owning it.

Go and make it yours.

---

## Your Turn

Do every exercise in your own copy, `mygame`, never in `engine`. Commit before each one, so that `git restore` can always take you back.

**1. Easy: a faster sprint.** In `player.h`, change `PLAYER_SPRINT` from `1.75f` to `2.5f`. Run `make`. Does anything get built? Why not, and what must you do? How fast do you run now, in meters each second?

**2. Easy: whole seconds.** Change `game_hud_time` so the clock shows no decimal: `Time: 12`, not `Time: 12.3`. You need to change two characters.

**3. Medium: name the door's number.** Do the refactor from Part 2: add `DOOR_RATE` to `door.h` and use it in `door_step`. Build, play, and check that nothing changed. Commit it with a message that says it changes nothing. Only then set it to `2.0f` and decide whether you like heavy doors.

**4. Medium: ten drones.** Do Mod 2: two more rows in `DRONE_START` and `DRONE_MAX` at 10. What does the top line of the HUD say when you start? What is the highest score you can now get?

**5. Medium: no shooting on the run.** Make sprinting cost something: while Shift is held, the gun will not fire. `game_fire` in `game.c` must ask the player module whether you are sprinting, so `player.c` needs a new **public** function. Keep every function at eight lines or fewer.

**6. Hard: gears on the radar.** Mark every piece you have not collected yet as a `GOLD` dot on the radar. Write a function `game_radar_items` that takes the game and the radar's middle, use `game_radar_blip` for each dot, and call it from `game_radar`. Keep every function at eight lines or fewer. A collected piece must leave the radar.

**7. Game: minutes and seconds.** A run can last longer than a minute. Make the clock show `Time: 1:07.4` and not `Time: 67.4`. You will need the whole minutes as an `int`, the seconds that are left over as a `float`, and a format that pads the seconds with a zero.

---

## Review

1. What are the six steps of the modding loop, and why does step 2 say "one thing"?
2. What does each of these do: `git status`, `git diff`, `git commit`, `git restore`?
3. In a diff, what do a line starting with `-` and a line starting with `+` mean?
4. Changing `HEALTH_MAX` to 200 broke the health bar. Why, and what was the fix?
5. You add a ninth row to `DRONE_START` and leave `DRONE_MAX` at 8. The compiler gives no warning. What happens when the program runs, and why?
6. Why does the sprint code live in its own function `player_pace`, and why is that function not in `player.h`?
7. What four changes does any new value on the HUD need?
8. The line `game->played += dt;` only runs after `game_update` has passed its early `return`. What does that placement do for you?
9. The game takes a second or two to load, yet the clock starts at 0. Why is the loading not counted?
10. Why is `game->best` set to zero in `game_start` and not in `game_reset_state`?
11. In Mod 6, why must `game_pause` be called before the line that returns early?
12. In `game_radar_point`, why is the distance ahead **subtracted** from `middle.y`?

The answers are at the end of the book.

---

## Key Takeaways

1. Change a game in a copy. The original is your reference and your way back.
2. Change one thing, build, play, measure, then keep or undo. Every time.
3. git is your undo button. `status` and `diff` show what you did, `commit` keeps it, `restore` throws it away.
4. Read the diff before you commit. If a line is in it that you did not mean to change, you have found a mistake for free.
5. A constant can have two effects, and two constants can be secretly tied. Search for the name before you change the number.
6. Give a magic number a name before you tune it, and commit that by itself.
7. C does not check the end of an array. A table and the size of the array it is copied into must agree, and nothing will warn you if they do not.
8. The eight-line rule finds jobs that deserve their own name. `player_pace`, `game_play` and `game_hud_line` all came from it.
9. A new value on the screen needs a field, a start value, a line that changes it and a line that draws it.
10. Where a line stands can do work for you. The clock stops because of where `+=` was put.
11. A pause is a game that draws but does not update. One more reason to return early is all it takes.
12. A new view of the game, such as a radar, needs no new data: only a change from world meters to screen pixels.
13. A game's limits are not failures. They are the list of your next mods.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Best time** | The shortest time in which the game has been won. |
| **Branch** | In git, a second line of history kept beside the first. |
| **Blip** | One dot on a radar. |
| **Buffer** | A run of memory set aside to hold something, such as an array. |
| **Buffer overflow** | Writing past the end of a buffer, into whatever memory comes next. |
| **Commit** | A saved snapshot of all your files at one moment, with a message. |
| **Constant** | A value with a name that does not change while the program runs. |
| **Diff** | A list of the lines that differ between two versions of a file. |
| **Game design** | Deciding what the rules and numbers of a game should be, and why. |
| **git** | A program that keeps the history of a folder of files. |
| **`.gitignore`** | A file that lists the names git should not keep. |
| **Magic number** | A bare number in code whose meaning must be guessed. |
| **Message** | The short note you write to describe a commit. |
| **Mirrored symmetry** | Two things placed as each other's reflection about a center line. |
| **Mod** | A change made to a game that already exists. |
| **Module** | One `.h` file and one `.c` file with one job. |
| **Pause** | To freeze a game, so nothing moves and no time passes. |
| **Radar** | A small map on the screen that shows what is around the player. |
| **Refactor** | A change that makes code clearer without changing what the program does. |
| **Repository** | A folder with a git history. Also called a repo. |
| **Sentinel** | A special value, such as 0 for "no best time yet", that stands for "nothing here". |
| **Sprint** | To run: to move faster while a key is held. |
| **Test plan** | A list, written before testing, of what to try and what should happen. |
| **Toggle** | A control that switches between two states each time it is used. |
| **Tuning** | Changing a game's numbers until it feels right. |

---

Next: [Week 31a — Every Line and Every Step in LLDB](WEEK031a.md).
