# Week 29: Stakes: Health, Score, the HUD, Losing and a Cheat Code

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

- Say in plain words why a game needs **risk**, **feedback** and a clear **end**
- Give the player **health** that a touching drone drains at a steady rate per second, whatever the frame rate
- Explain why health is a `float` and score is an `int`
- End the game when health reaches zero, and say exactly which parts of the frame stop and which keep going
- Add points to a **score** each time a drone is destroyed
- Draw a full **HUD**: text with numbers in it, a health bar made of two rectangles, and a big message centered with `MeasureText`
- Write a **cheat code** as a tiny **state machine** with one counter, and trace keys through it in a table
- Put every value of a game back to its start with one reset function

This week belongs to **Chapter 29: Health, score and the HUD** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 28

Last week a destroyed drone stopped vanishing quietly. It now leaves a ball of fire.

- A `Blast` is two values: `pos`, where it burns, and `life`, the seconds it has left.
- The game holds a **pool** of them: a fixed array, `Blast blasts[BLAST_MAX]`, with 8 places. Nothing is ever created or destroyed while the game runs. A place whose `life` is zero or less is **free**.
- `blast_spawn` walks the pool, takes the first free place, and sets its `life` to `BLAST_LIFE`, 0.55 seconds.
- `blasts_update` takes `dt` off the `life` of every burning blast. `blasts_draw` draws each one as two spheres that grow and fade as `life` runs down.
- `game_kill_drone` ties it together: when the shotgun hits drone `i`, it spawns a blast where the drone was and plays the explosion sound.
- A shot takes the nearest drone in the aim cone that no wall or shut door hides.

```
   the pool: 8 places, reused for ever

   +------+------+------+------+------+------+------+------+
   | 0.31 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |   <-- life
   +------+------+------+------+------+------+------+------+
    burning  free   free   free   free   free   free   free

   blast_spawn takes the first place whose life is not above zero
```

So you can walk, open doors, gather pieces, win, hear it all, be chased, aim and shoot, and watch drones burst. Play your Week 28 program for a minute and you will notice what is wrong with it. The drones crowd round you and **nothing happens**. You cannot be hurt. You cannot lose. There is no reason to shoot a drone except that it is fun the first time.

This week you fix that, and with it the game is complete.

---

## Part 1: Why a Game Needs Stakes

### What are stakes?

**Stakes** are what you stand to lose. A walk through four rooms with nothing to lose is a tour. A walk through four rooms where the drones can end your run is a game.

Game designers talk about three things that every game needs. None of them is about graphics.

| Thing | Plain meaning | In this game |
| ----- | ------------- | ------------ |
| **Risk** | Something bad can happen because of what you do or fail to do | A drone that reaches you drains your health |
| **Feedback** | The game tells you, at once, what is going on | The health bar shrinks, the score climbs |
| **A clear end** | The game stops, and says plainly whether you won or lost | `YOU WIN` or `GAME OVER` across the screen |

### Why risk?

Without risk, no choice matters. With it, every choice does. Should you run for the gear and leave the drone behind you? Should you stop and shoot first? Those are only real questions if the drone can hurt you.

Risk also has to be **fair**. A drone that ended the game the moment it touched you would feel like a trap. So the drone does not take all your health. It takes a little, steadily, for as long as it stays close. You have time to see the danger and to act.

### Why feedback?

**Feedback** is the game answering the player. Risk that you cannot see is only confusing. If your health fell and no bar showed it, the game would end "for no reason". The health bar turns a hidden number into something you can watch out of the corner of your eye.

Score is feedback of the pleasant kind. It says "that worked, do it again".

### Why a clear end?

A game without an end just stops being interesting, and the player wanders off. An end gives the whole run a shape: a beginning, a middle, and a result. This game has had one ending since the week you built the exit: you can win. This week it gets the other one.

```
                    +-----------+
        start ----> |  PLAYING  |
                    +-----------+
                      |       |
     every piece, then|       | health reaches 0
     E at the exit    |       |
                      v       v
              +---------+   +-----------+
              | YOU WIN |   | GAME OVER |
              +---------+   +-----------+
               won = 1        lost = 1
```

Both endings are one `int` each in the `Game` struct. That is all an ending is, to the program.

### The plan for the week

Every new piece of this week is small. Here is all of it:

| New thing | Where | Size |
| --------- | ----- | ---- |
| Five fields: `lost`, `health`, `score`, `god`, `cheat_len` | `game.h` | 5 lines |
| `HEALTH_MAX`, `HURT_RATE`, `DRONE_SCORE` | `game.h`, `game.c` | 3 lines |
| `game_hurt` | `game.c` | 6 lines |
| `game_cheat` | `game.c` | 6 lines |
| `game_hud_status`, `game_hud_lost` | `game.c` | 7 lines |
| One or two new lines each in `game_reset_state`, `game_kill_drone`, `game_combat`, `game_update`, `game_draw_world`, `game_hud_end`, `game_hud` | `game.c` | about 12 lines |

About forty lines of C turn a tour into a game.

---

## Part 2: Health

### What is health?

**Health** is one number that says how close the player is to losing. It starts full, at 100. Things that hurt you make it smaller. At zero, you lose.

```c
/** The health the player starts with and tops out at. */
#define HEALTH_MAX 100
```

```c
    float health;             // The player's health, from HEALTH_MAX down.
```

### What hurts the player?

One thing: a living drone that is close. You already have the test. `drones_touch` is in your `drone.c`, and until now nothing has called it:

```c
int drones_touch(const Drone drones[], int count, Vector3 player)
{
    for (int i = 0; i < count; i++) {
        if (drones[i].alive && Vector3Distance(drones[i].pos, player) < DRONE_TOUCH) return i;
    }
    return -1;
}
```

It walks the drones. For each one that is alive, it measures the straight-line distance to the player. If that is less than `DRONE_TOUCH`, 1.75 m, it returns that drone's index at once. If no drone is that close, it returns -1. As in the door search of Week 20, -1 means "none", because no index is ever -1.

Two numbers from `drone.h` work together here:

| Name | Value | Meaning |
| ---- | ----- | ------- |
| `DRONE_STANDOFF` | 1.5 m | A drone flies toward you until it is this close along the floor, then holds and hovers |
| `DRONE_TOUCH` | 1.75 m | A drone this close hurts you |

```
   top view

                 . - - - - - - .
              .                   .        the outer ring, 1.75 m:
            .       . - - - .       .      inside it a drone HURTS
           .      .           .      .
           .     .     you     .  D  .     the inner ring, 1.5 m:
           .      .           .      .     a drone STOPS here
            .       ' - - - '       .
              .                   .        D has stopped between
                 ' - - - - - - '           the rings: it hurts
```

The drone stops **inside** the ring that hurts. So a drone that has caught you keeps hurting you for as long as you stand still. You must shoot it or move away. A drone flies at 1.3 m a second and you walk at 4.0 m a second, so you can always outrun one. That is the fairness built into the numbers.

> **Look deeper:** the drone measures its 1.5 m along the floor. `drones_touch` measures in full 3D, from the drone's body at about 1.4 m up to your eye at 1.7 m up. The 0.3 m of height makes the 3D distance a little longer: the square root of (1.5 × 1.5 + 0.3 × 0.3) is about 1.53 m. That is still less than 1.75, so the stopped drone still hurts.

### How fast does health drain?

```c
/** How much health a touching drone drains each second. */
#define HURT_RATE 22.0f
```

22 health **per second**. Not per frame. This is the same idea as the player's walking speed in Week 19 and the door's slide in Week 20. A frame is not a fixed length of time, so anything that happens "over time" must be multiplied by `dt`, the seconds since the last frame:

```c
    game->health -= HURT_RATE * dt;
```

| Frame rate | `dt` | Lost each frame | Frames each second | Lost each second |
| ---------- | ---- | --------------- | ------------------ | ---------------- |
| 60 | 0.01667 | 0.3667 | 60 | 22 |
| 30 | 0.03333 | 0.7333 | 30 | 22 |
| 120 | 0.00833 | 0.1833 | 120 | 22 |

On a slow Mac and a fast Mac, the drone is equally dangerous. (The one limit: `game_dt` never passes a step longer than `FRAME_MAX`, 0.05 s, so below 20 frames a second the whole game runs in slow motion.) A full bar of 100 lasts 100 / 22 = about 4.5 seconds of contact.

> **Stop and predict:** you stand still at the start of the game and do nothing. The two drones of room A fly at you. How will your health change over the first eight seconds? Draw the shape of the graph before you read on.

Here are real numbers. They were printed by a test copy of this week's program that runs the real `game_update` with no key pressed and `dt` fixed at exactly 1/60 of a second, and prints `health` every 30 frames:

| Time (s) | Frame | `health` | A drone touching? |
| -------- | ----- | -------- | ----------------- |
| 0.5 | 30 | 100.0000 | no |
| 3.0 | 180 | 100.0000 | no |
| 3.5 | 210 | 94.1333 | yes |
| 4.0 | 240 | 83.1332 | yes |
| 4.5 | 270 | 72.1332 | yes |
| 5.0 | 300 | 61.1331 | yes |
| 5.5 | 330 | 50.1332 | yes |
| 6.0 | 360 | 39.1333 | yes |
| 6.5 | 390 | 28.1333 | yes |
| 7.0 | 420 | 17.1333 | yes |
| 7.5 | 450 | 6.1333 | yes |
| 7.78 | 467 | 0.0000 | yes: the game is lost on this frame |

The graph is flat, then a straight line down. For a little over three seconds nothing happens: the drones are still crossing the room. Then every half second costs exactly 11 health, which is 22 a second. The game is lost on frame 467.

> **Try it:** check the arithmetic. From 94.1333 to 83.1332 is 11.0 in 30 frames. 11.0 / 30 = 0.3667 a frame. 0.3667 × 60 = 22.

Two drones were touching for all of that time, not one. Health still fell at 22 a second, not 44. `drones_touch` answers "is **any** drone touching?", and `game_hurt` asks it once. Being surrounded is no worse than being caught by one. That is a design choice; one of this week's exercises changes it.

### Why is health a `float`?

Look at the table again: at 60 frames a second, one frame costs 0.3667 health. An `int` cannot hold 0.3667.

> **Stop and predict:** suppose `health` were an `int` holding 100, and the game ran `health -= 0.3667f;`. What would `health` be afterward?

C would work out 100 - 0.3667 = 99.6333, then throw away the fraction to store it in the `int`: 99. One whole point gone in one frame, which is 60 a second, not 22. And at 120 frames a second it would be 120 a second. The frame-rate independence you just built would be broken.

| | `float health` | `int health` |
| - | -------------- | ------------ |
| After one frame at 60 fps | 99.6333 | 99 |
| After one second at 60 fps | 78.0 | 40 |
| Same on every Mac? | Yes | No |

So the rule is: **a value that changes a little every frame is a `float`.** The door's `open` was one. Health is another.

`HEALTH_MAX` itself is a plain `100`, an `int`, because one hundred is a whole number. When it fills the `float`, the code says so with a cast:

```c
    game->health = (float)HEALTH_MAX;
```

### Clamping at zero

The last step before zero usually goes **past** zero. If health is 0.2 and the frame costs 0.3667, the result is -0.1667. Negative health means nothing, and the health bar would try to draw a rectangle with a negative width. So the code **clamps** it: to clamp a value is to force it back to a limit it has gone past.

```c
    if (game->health > 0.0f) return;
    game->health = 0.0f;
    game->lost = 1;
```

If health is still above zero, there is nothing more to do. If not, health is set to exactly 0 and the game is lost. You will watch a real `-0.813907623` get clamped in the LLDB notebook.

---

## Part 3: Score

### What is score?

**Score** is a count of how well you have done. Here it is simple: 100 points for each drone destroyed.

```c
/** The points earned for destroying one drone. */
#define DRONE_SCORE 100
```

```c
    int score;                // Points earned for destroying drones.
```

Score is an `int`, and now you can say why. It changes by a whole number, and only when something **happens**: an **event**. It does not creep a little every frame. Nothing about it needs a fraction.

| | Health | Score |
| - | ------ | ----- |
| Changes | A little every frame, while a drone touches | All at once, when a drone dies |
| By how much | `HURT_RATE * dt` | `DRONE_SCORE` |
| Type | `float` | `int` |
| Direction | Down | Up |

### Where does the score go up?

There is already one function that runs exactly once for each destroyed drone: `game_kill_drone`. Last week it lit the blast and played the boom. This week it gets one more line:

```c
static void game_kill_drone(Game *game, int i)
{
    blast_spawn(game->blasts, game->drones[i].pos);
    PlaySound(game->sfx.explosion);
    game->score += DRONE_SCORE;
}
```

This is the pay-off for keeping functions small and well named. "Everything that happens when a drone dies" lives in one place, so a new consequence is one new line. There are 8 drones in the level, so the best possible score is 800.

Score does nothing else in this game. It opens no door and it is not needed to win. It is pure feedback, and it gives a player who has already won a reason to play again and do better.

---

## Part 4: Losing

### What does losing change?

Losing sets one `int`:

```c
    int lost;                 // One once the player's health runs out.
```

Everything else follows from the places that **read** it. There are four, and each one treats `lost` exactly as it already treated `won`:

| Function | The line | Effect once `lost` is 1 |
| -------- | -------- | ----------------------- |
| `game_update` | `if (game->won \|\| game->lost) return;` | The world freezes |
| `game_draw_world` | `if (!game->won && !game->lost) game_draw_viewmodel(game);` | The shotgun is no longer drawn |
| `game_hud` | `if (!game->won && !game->lost) game_crosshair();` | The crosshair is no longer drawn |
| `game_hud_end` | `if (game->lost) game_hud_lost();` and the line after it | `GAME OVER` is drawn in place of the two lines of play text |

`||` means **or**: the test is true if either side is true. `&&` means **and**: true only if both sides are. `!` means **not**. So `!game->won && !game->lost` reads "not won and not lost", which is "still playing".

### What stops and what keeps going?

Here is `game_update` as it stands at the end of this week:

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

Once the game is over, the function returns on its second line. Nothing below that line runs again.

```
   +------------------ one frame after GAME OVER -------------------+
   |  UPDATE                                                        |
   |    game_cheat          still runs (it is above the return)     |
   |    game_move           STOPPED  no walking, no turning,        |
   |                                 doors stop sliding             |
   |    game_use            STOPPED  E does nothing                 |
   |    game_pickups        STOPPED  no collecting                  |
   |    game_combat         STOPPED  drones freeze, blasts freeze,  |
   |                                 no hurting, no shooting        |
   |  DRAW                                                          |
   |    game_draw_world     still runs, but leaves out the gun      |
   |    game_hud            still runs: bar, score, GAME OVER       |
   +----------------------------------------------------------------+
```

The **update** half stops. The **draw** half does not. That is why the screen does not go black: you still see the room, with the drones hanging where they were when your health ran out. The picture is redrawn 60 times a second from numbers that no longer change.

> **Look deeper:** one thing on a lost screen does still move: an uncollected gear keeps turning. Its angle is not stored in the `Game` at all. `game_draw_item` works it out from the clock on every draw, with `(float)GetTime() * 60.0f`. A drone's rotors are different: their angle is the field `spin`, which only `drones_update` changes, so they freeze with everything else.

### Is there a way back?

In the finished game: no. Once `won` or `lost` is 1, nothing sets it back to 0. To play again you close the window with **Esc** and run the program again. Adding a restart key is short, because of a function you will meet in Part 7, and it is one of this week's exercises.

---

## Part 5: The HUD in Full

### What is on the HUD?

Back in Week 20 the **HUD** (heads-up display: the flat text and shapes drawn on top of the 3D view) was one grey line. It has grown a little each week. This week it is finished:

```
   (0,0)
     +----------------------------------------------------------------+
     |  Pieces: 0 / 3   Drones: 8          <-- game_hud_play, y = 20  |
     |  Mouse aim, WASD move, ...          <-- game_hud_play, y = 54  |
     |  [#######      ]  Score: 0   GOD    <-- game_hud_status, y = 84|
     |                                                                |
     |                          |                                     |
     |                        -- --        <-- game_crosshair         |
     |                          |                                     |
     |                                                                |
     |                 GAME OVER / YOU WIN <-- game_hud_lost / _win   |
     |                                                                |
     +----------------------------------------------------------------+
                                                            (1600,900)
```

Screen positions are counted in **pixels** from the top left corner. X grows to the right. Y grows **downward**, which is the opposite of the 3D world.

| Function | Draws | When |
| -------- | ----- | ---- |
| `game_hud_status` | The health bar, the score, the `GOD` tag | Always: playing, won or lost |
| `game_crosshair` | The aiming mark at the center | Only while playing |
| `game_hud_play` | The pieces and drones counts, the controls hint | Only while playing |
| `game_hud_win` | `YOU WIN` | Only once won |
| `game_hud_lost` | `GAME OVER` | Only once lost |
| `game_hud_end` | Picks which of the last three to draw | Always |
| `game_hud` | Calls `game_hud_status`, `game_crosshair` and `game_hud_end` | Always |

### Text with numbers in it: `TextFormat`

`DrawText` draws a piece of text. But the score is a number, and it changes. You need to build the text `Score: 300` from the `int` 300, fresh, every frame.

You know how to do that for the terminal: `printf("Score: %d", score)`. raylib's `TextFormat` takes exactly the same arguments, but in place of printing the text it **hands it back**, ready to give to `DrawText`:

```c
    DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
```

| Argument of `DrawText` | Value | Meaning |
| ---------------------- | ----- | ------- |
| The text | `TextFormat("Score: %d", game->score)` | `%d` is replaced by the score |
| X | 240 | Pixels from the left edge |
| Y | 84 | Pixels down from the top edge |
| Font size | 22 | The height of the letters, in pixels |
| Colour | `RAYWHITE` | raylib's soft white |

You have used `TextFormat` in `main.c` since Week 20, to build the path of the `engine` folder.

### The health bar: two rectangles

A **health bar** shows a number as a length. It is easier to read at a glance than digits: you can tell "nearly empty" without reading anything.

It is two calls to `DrawRectangle`, which takes a top-left corner (x, y), a width, a height and a colour:

```c
    DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });
    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
```

```
   (20,86)
     +--------------------------------------------------+   the back: dark grey,
     | (22,88)                                          |   204 wide, 20 tall
     |  +---------------------------+                   |
     |  |  the fill: red            |                   |   the fill: 16 tall,
     |  +---------------------------+                   |   2 * health wide
     +--------------------------------------------------+
        <---- 2 * health pixels ---->
     <-------------------- 204 pixels ------------------>
```

The first rectangle is the **back** of the bar. It never changes. It shows how long a full bar would be, so that an empty part reads as "missing".

The second is the **fill**. It starts 2 pixels in and 2 pixels down from the back, and it is 4 pixels shorter in height, so a dark border 2 pixels wide shows all round it. Its width is `2.0f * game->health`: two pixels for each point of health.

| `health` | `2.0f * health` | After `(int)` | The bar looks |
| -------- | --------------- | ------------- | ------------- |
| 100.0 | 200.0 | 200 | Full: 200 + the two borders of 2 = the back's 204 |
| 48.6665 | 97.333 | 97 | Just under half |
| 19.7 | 39.4 | 39 | Low |
| 0.0 | 0.0 | 0 | Empty: only the dark back shows |

`DrawRectangle` wants whole pixels, so the `(int)` cast throws the fraction away. Now you can see why Part 2 clamped health at zero: a width of -1 pixel is not a thing.

A `Color` is four numbers from 0 to 255: red, green, blue, and **alpha**, which is how solid the colour is (255 is fully solid). `{ 220, 70, 60, 255 }` is a lot of red with a little green and blue: a warm red. The bar is this one red at every level of health. Making it change colour as it empties is one of this week's exercises.

### The `GOD` tag

```c
    if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });
```

If god mode is on, the word `GOD` is drawn in yellow to the right of the score. This is feedback too. A cheat that left no mark on the screen would leave you wondering whether you had typed it right. Part 6 is about how it gets switched on.

### Centering text: `MeasureText`

`DrawText` places the **left** edge of the text at the X you give. To put a message in the middle of the screen you must know how wide the text is. `MeasureText` tells you: give it the text and the font size, and it returns the width in pixels.

```c
static void game_hud_lost(void)
{
    const char *text = "GAME OVER";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 220, 70, 60, 255 });
}
```

```
   <--------------------- GetScreenWidth() = 1600 --------------------->

   |<---- 556 ---->|<------ width = 488 ------>|<---- 556 ---->|
   +---------------+---------------------------+---------------+
   |               |         GAME OVER         |               |
   +---------------+---------------------------+---------------+
                   ^
                   x = (1600 - 488) / 2 = 556
```

The space that is **left over** is the screen width less the text width. Half of the leftover goes on each side. So the left edge is at `(screen - width) / 2`. This one formula centers anything, in any direction.

The real numbers, read out of the running program with LLDB:

| Text | `MeasureText(text, 80)` | X = (1600 - width) / 2 |
| ---- | ----------------------- | ---------------------- |
| `GAME OVER` | 488 | 556 |
| `YOU WIN` | 344 | 628 |

Top to bottom, the text is 80 pixels tall, so its top edge goes at half the screen height less half of 80: `GetScreenHeight() / 2 - 40`, which is 450 - 40 = 410.

> **Watch out:** the code asks `GetScreenWidth()` and does not just say 1600. If you later change the window's size in `game_open_window`, the message stays centered without another edit.

---

## Part 6: The Cheat Code

### What is a cheat code?

A **cheat code** is a secret sequence of keys that changes the rules. Games have had them for as long as there have been games. They began as tools for the people **making** the game. A programmer who has to test the last room does not want to fight through the first three every time, so they build in a way to stop taking damage.

This game's cheat is the word **GOD**. Type G, then O, then D, and you enter **god mode**: drones can no longer hurt you.

### What must the program remember?

Not the keys you typed. Only **how far along the word you are**. That is one small number:

```c
    int god;                  // One once the GOD cheat makes the player safe.
    int cheat_len;            // How many letters of "GOD" have been typed.
```

| `cheat_len` | Meaning | The key it is waiting for |
| ----------- | ------- | ------------------------- |
| 0 | Nothing typed yet | G |
| 1 | `G` typed | O |
| 2 | `GO` typed | D |

### What is a state machine?

A **state machine** is a thing that is always in exactly one of a few **states**, and moves from one to another when something happens. A traffic light is one: green, amber, red, and a timer that moves it on. `cheat_len` is another. It has three states, and the right key moves it on.

```
              G                 O                 D
   +-----+ ------> +-----+ ------> +-----+ ------> god = 1, and
   |  0  |         |  1  |         |  2  |         back to state 0
   +-----+         +-----+         +-----+
    ^   |           ^   |           ^   |
    +---+           +---+           +---+
   any other       any other       any other
   key: stay       key: stay       key: stay
```

Here is the whole machine in C:

```c
static void game_cheat(Game *game)
{
    const int keys[3] = { KEY_G, KEY_O, KEY_D };
    if (!IsKeyPressed(keys[game->cheat_len])) return;
    game->cheat_len++;
    if (game->cheat_len < 3) return;
    game->god = 1;
    game->cheat_len = 0;
}
```

The neat part is `keys[game->cheat_len]`. The state is used as an **index** into a little table of the three keys. In state 0 the table gives `KEY_G`. In state 1 it gives `KEY_O`. In state 2 it gives `KEY_D`. So one `if` asks the right question in every state: "was the key I am waiting for pressed on this frame?"

- If not, the function returns and nothing changes.
- If so, the state moves on by one.
- If the state has reached 3, the whole word has been typed: god mode goes on, and the state goes back to 0 so that it is a legal index again.

### Tracing `G O X G O D`

A **trace** is a table that follows a piece of code step by step, by hand. Trace the keys G, O, X, G, O, D through the function.

> **Stop and predict:** the third key, X, is wrong. What happens to `cheat_len`? Does the machine go back to the start?

| Step | Key pressed | `cheat_len` before | Waiting for | The right key? | `cheat_len` after | `god` |
| ---- | ----------- | ------------------ | ----------- | -------------- | ----------------- | ----- |
| 1 | G | 0 | G | yes | 1 | 0 |
| 2 | O | 1 | O | yes | 2 | 0 |
| 3 | X | 2 | D | no | 2 | 0 |
| 4 | G | 2 | D | no | 2 | 0 |
| 5 | O | 2 | D | no | 2 | 0 |
| 6 | D | 2 | D | yes | 3, then reset to 0 | 1 |

That table is not a guess. A test copy of the program pressed those six keys, one every other frame, and printed the field before and after each call of `game_update`:

```
TRACE key=G cheat_len 0 -> 1 god=0
TRACE key=O cheat_len 1 -> 2 god=0
TRACE key=X cheat_len 2 -> 2 god=0
TRACE key=G cheat_len 2 -> 2 god=0
TRACE key=O cheat_len 2 -> 2 god=0
TRACE key=D cheat_len 2 -> 0 god=1
```

So the answer to the prediction is: **no, it does not go back.** A wrong key is simply ignored. After `G O`, the machine waits in state 2 for a D, for as long as it takes, whatever else you press. The second G and the second O were ignored too. The D then finished the word.

### Why does a wrong key not reset it?

Because this function never asks "which key was pressed?". It only asks "was **this one** key pressed?". It cannot see a wrong key at all, so it cannot react to one.

For this game that is the right behaviour, and here is why. Look at which keys you hold while you play:

| Key | Its job in the game |
| --- | ------------------- |
| W, A, S, D | Walk |
| E | Doors and the exit |
| G, O | Nothing |

You are nearly always holding a movement key. A machine that reset on every wrong key would be reset by your own walking, and the cheat could only be typed while standing still. The forgiving machine lets you type `G`, run across the room, type `O`, dodge a drone, and type `D`.

A strict machine, which does go back to the start on a wrong key, is the right choice for other jobs: a door keypad or a password should not accept `1 9 2 9 3 9 4` for `1234`. Building the strict version is this week's hard exercise, and it needs a different raylib function.

> **Watch out:** the last letter of the cheat, D, is also the "step right" key. When you finish typing GOD you take a small step to the right. You can see it in Figure 4 below: the whole view has shifted a little compared with Figure 2.

> **Look deeper:** raylib also keeps a **queue** of key presses: a waiting line, first in, first out. `GetKeyPressed()` takes the next key code off the queue, or returns 0 when it is empty. `GetCharPressed()` does the same for typed characters such as `g` or `G`. Those functions answer "**which** key?". `IsKeyPressed(key)` answers "was **this** key pressed on this frame?" and never touches the queue. The game's cheat needs only the second kind of question.

### What does god mode change?

Exactly one thing. It is the first line of `game_hurt`:

```c
    if (game->god) return;
```

With god mode on, `game_hurt` leaves before it even looks for a drone. Health never falls again, so `lost` can never be set.

| | God mode changes it? |
| - | -------------------- |
| Drones drain your health | Yes: they no longer do |
| Your health is refilled | No. It stays where it was when you typed the cheat |
| Drones stop chasing | No |
| Walls, doors, the exit | No. You must still gather every piece to win |
| Score | No |
| The HUD | Yes: the yellow `GOD` tag appears |

Real numbers again, from a test copy that waited until the drones had done some damage and then pressed G, O and D:

```
HEALTH frame=330 t=5.5 health=50.1332 lost=0 touch=0
CHEAT frame=331 cheat_len=1 god=0 health=49.7665
CHEAT frame=333 cheat_len=2 god=0 health=49.0332
CHEAT frame=335 cheat_len=0 god=1 health=48.6665
HEALTH frame=360 t=6.0 health=48.6665 lost=0 touch=0
HEALTH frame=390 t=6.5 health=48.6665 lost=0 touch=0
HEALTH frame=600 t=10.0 health=48.6665 lost=0 touch=0
```

Health was still falling while the G and the O went in. On frame 335 the D arrived, `god` became 1, and health stopped at 48.6665. Four and a half seconds later, with a drone still touching (`touch=0` means drone number 0 is in reach), it is still 48.6665.

Once on, god mode stays on. Nothing in the game switches it off again.

---

## Part 7: Starting Fresh

### What is a reset?

A **reset** puts every value that changes during play back to its starting value. The `Game` struct holds two kinds of thing:

| Kind | Examples | Loaded or set |
| ---- | -------- | ------------- |
| Things that never change | The models, the sounds | Once, in `game_start` |
| Things that change as you play | The player, doors, pieces, drones, gun, blasts, and the seven loose values below | In `game_reset` |

```c
static void game_reset_state(Game *game)
{
    game->won = 0;
    game->lost = 0;
    game->health = (float)HEALTH_MAX;
    game->score = 0;
    game->god = 0;
    game->cheat_len = 0;
    game->step_walked = 0.0f;
}
```

```c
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
```

### Why does it matter?

Remember how the game begins, in `main.c`:

```c
    Game game;
```

That line makes room for a `Game` but does **not** fill it. A local variable in C starts with whatever bytes were lying in that memory. Until `game_reset` runs, `health` could be 3.7 or -9000000, and `lost` could be anything. A field you forget to reset is a bug that shows up on some runs and not on others.

So the rule is: **every field you add to the struct gets a line in the reset.** This week adds five fields, and `game_reset_state` gets five new lines. Count them above.

`game_reset` is split in two for a plain reason: the eight-line rule. It already had six calls. Seven more assignments would not fit, so the loose values have a helper of their own.

### Why is this "restart" already?

`game_reset` does not open a window or load a file. It only writes numbers. So it could be called again at any moment, and the game would be new: full health, zero score, all eight drones back in their places, all doors shut.

The finished game calls it exactly once, from `game_start`. It has **no restart key**. But everything a restart key needs is already here, and adding one is three lines. That is one of this week's exercises, and its answer is at the end of the book.

---

## Part 8: The Code of This Week

### What is in the folder?

This week's program is called `stakes`. It is the **complete game**.

| Files | Status |
| ----- | ------ |
| `box`, `world`, `player`, `door`, `item`, `sfx`, `drone`, `weapon`, `effects` (each a `.c` and a `.h`) | Unchanged from the weeks that taught them. Not printed again. |
| `game.h`, `game.c` | Grown this week. Printed in full below. |
| `main.c` | Only its comments changed. Printed in full below. |
| `Makefile`, `build.sh` | Same list of C files as Week 28; the program has a new name. |

At the end of this week, your `game.h` and `game.c` are the same, byte for byte, as `engine/game.h` and `engine/game.c`: the finished game. You can prove it from the `CFZME` folder with `cmp`, a command that compares two files and prints nothing at all if they are identical:

```
cmp WEEK029/game.h engine/game.h
cmp WEEK029/game.c engine/game.c
```

Both print nothing. `main.c` differs from `engine/main.c` by exactly one line, the `ChangeDirectory` line you have had since Week 20. The engine's own program already lives in the `engine` folder, so it has no need to step into it.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The whole game tied together: the player, the doors, the inventory,
 *       the sounds and the textured prop models, run as one loop.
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

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 ...
 * Desc: The whole game tied together: the player, the doors, the inventory,
 *       the sounds and the textured prop models, run as one loop.
 */

```

The file header. Its `Desc` no longer says "as it stands in Week 28". It describes the whole game, because this is the whole game.

```c
#ifndef GAME_H
#define GAME_H
```

The header guard, with its `#endif` at the bottom. If the file is included twice, the second copy is skipped.

```c
#include <raylib.h>

#include "door.h"
#include "drone.h"
#include "effects.h"
#include "item.h"
#include "player.h"
#include "sfx.h"
#include "weapon.h"
```

`raylib.h` gives the `Model` type. The seven module headers give the types the struct holds: `Door`, `Drone`, `Blast`, `Item`, `Player`, `Sfx` and `Weapon`. None of these lines is new.

```c
/** The health the player starts with and tops out at. */
#define HEALTH_MAX 100
```

**New.** Full health. It lives in the header, not in `game.c`, because it describes a field of the struct just below it: `health` runs from `HEALTH_MAX` down. It has no `f` on the end, so it is an `int`. `game.c` casts it to `float` where it needs to.

```c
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
```

The moving things of the game, each from its own week: the player, the doors, the pieces, the drones, the shotgun's two timers, and last week's pool of blasts. Every array has a count beside it, except the blasts: a pool is always walked from end to end, so it needs none.

```c
    Model door_model;         // The textured sliding blast-door leaf.
    Model item_model;         // The textured inventory gear.
    Model exit_model;         // The textured exit pillar, tinted by state.
    Model drone;              // The textured hunter-drone body.
    Model rotor;              // The textured rotor, drawn on each motor.
    Model gun;                // The textured first-person shotgun.
    Sfx sfx;                  // The sound effects.
```

The six models and the set of sounds. They are loaded once and never change.

```c
    int won;                  // One once the exit has been reached.
```

The first ending, from the week you built the exit.

```c
    int lost;                 // One once the player's health runs out.
```

**New.** The second ending. It is 0 while you play and 1 from the frame your health reaches zero. Only `game_hurt` sets it to 1.

```c
    float health;             // The player's health, from HEALTH_MAX down.
```

**New.** The player's health. A `float`, because it changes by a fraction every frame.

```c
    int score;                // Points earned for destroying drones.
```

**New.** The score. An `int`, because it changes by whole numbers at events.

```c
    int god;                  // One once the GOD cheat makes the player safe.
```

**New.** 1 once the cheat has been typed. It is a **flag**: an `int` used only as "no" (0) or "yes" (1), like `won` and `lost`.

```c
    int cheat_len;            // How many letters of "GOD" have been typed.
```

**New.** The state of the cheat's state machine: 0, 1 or 2.

```c
    float step_walked;        // Distance walked since the last footstep sound.
} Game;
```

The footstep counter from the sound week, and the end of the struct.

```c
void game_start(Game *game);
void game_run(Game *game);
void game_stop(Game *game);
```

The same three public functions as ever, each with its comment above it: begin, loop, end. Five new fields went into the struct, and not one new function had to become public. `main.c` cannot tell that anything changed. That is what keeping the insides of a module private buys you.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The whole game tied together: the player, the doors, the inventory,
 *       the sounds and the textured prop models, run as one loop.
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

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Final Game");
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
 * @brief Reset the scores, health and cheat state for a fresh game.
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
 * @brief Advance the game one frame while it is still being played.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_update(Game *game, float dt)
{
    game_cheat(game);
    if (game->won || game->lost) return;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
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
 * @brief Draw the big win message across the middle of the screen.
 * @return Nothing.
 */
static void game_hud_win(void)
{
    const char *text = "YOU WIN";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80,
             (Color){ 46, 255, 138, 255 });
}

/**
 * @brief Draw the inventory count and the controls hint.
 * @param game The game to read the inventory from.
 * @return Nothing.
 */
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    int left = drones_alive(game->drones, game->drone_count);
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
}

/**
 * @brief Draw the health bar, the score and the god-mode tag.
 * @param game The game to read the status from.
 * @return Nothing.
 */
static void game_hud_status(Game *game)
{
    DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });
    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
    DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
    if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });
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
    if (game->won) game_hud_win();
    if (game->lost) game_hud_lost();
    if (!game->won && !game->lost) game_hud_play(game);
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

The file is long, but most of it is old. First the lines that are **new or changed this week**, in the order they appear in the file, every one of them. Then a table of the functions that did not change.

**The top of the file**

```c
#include "game.h"

#include "world.h"

#include <raymath.h>
#include <rlgl.h>
```

Not new. The file's own header first, then `world.h` for the level, then two system headers: `raymath.h` for the vector functions such as `Vector3Distance`, and `rlgl.h` for the low-level drawing calls that clear the depth before the gun is drawn.

```c
static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };
#define EXIT_RANGE 2.6f
#define STEP_STRIDE 1.8f
```

Not new: where the exit stands, how near you must be to use it, and how far you walk between footsteps.

```c
/** How much health a touching drone drains each second. */
#define HURT_RATE 22.0f
```

**New.** The drain, in health per second. The `f` makes it a `float`, to match `health` and `dt`. It lives in `game.c`, not `game.h`, because no other file needs it. Make it bigger and the game is harder.

```c
/** The points earned for destroying one drone. */
#define DRONE_SCORE 100
```

**New.** The points for one drone. No `f`: it is an `int`, like `score`.

**`game_open_window`**

```c
    InitWindow(1600, 900, "C From Zero - Final Game");
```

**Changed.** Only the title in the window's bar. It no longer names a week.

**`game_reset_state`**

```c
static void game_reset_state(Game *game)
{
    game->won = 0;
```

Not new. Not won yet.

```c
    game->lost = 0;
```

**New.** Not lost yet. Without this line `lost` would hold leftover memory, and on an unlucky run the game would begin on the `GAME OVER` screen.

```c
    game->health = (float)HEALTH_MAX;
```

**New.** Full health. `(float)` turns the `int` 100 into the `float` 100.0. C would do that conversion by itself here, but writing the cast shows the reader that you meant it.

```c
    game->score = 0;
```

**New.** No points yet.

```c
    game->god = 0;
```

**New.** God mode off. This is the only line in the program that sets `god` to 0.

```c
    game->cheat_len = 0;
```

**New.** No letters of the cheat typed. This one matters more than it looks. `cheat_len` is used as an array index. Leftover memory here could be 5000, and `keys[5000]` reads far outside a 3-item array.

```c
    game->step_walked = 0.0f;
}
```

Not new. No distance walked since the last footstep.

**`game_reset`**

```c
    game_reset_state(game);
```

Not a new line, and the function above it did not change: it puts the player, doors, pieces, drones, gun and blasts back, then calls the helper. All this week's resetting is inside the helper.

**`game_kill_drone`**

```c
static void game_kill_drone(Game *game, int i)
{
    blast_spawn(game->blasts, game->drones[i].pos);
    PlaySound(game->sfx.explosion);
```

Not new: last week's fire and boom, at the place where drone `i` was.

```c
    game->score += DRONE_SCORE;
}
```

**New.** `+=` adds the right side to the left side: the score goes up by 100. `game_fire` calls this function only when `drones_shoot` reports a hit, and `drones_shoot` marks a drone dead before it returns, so no drone can be counted twice.

**`game_hurt`**

```c
static void game_hurt(Game *game, float dt)
{
```

**New: the whole function.** It takes the game and `dt`, the seconds since the last frame, because the drain is "per second".

```c
    if (game->god) return;
```

In C, any number that is not zero counts as true. So `if (game->god)` means "if god mode is on". Then the function leaves at once. This single line is all that god mode does.

```c
    if (drones_touch(game->drones, game->drone_count, game->player.position) < 0) return;
```

Ask the drone module whether a living drone is within 1.75 m of the player. It returns an index, or -1. `< 0` is true only for the -1, so this line reads: "if no drone is touching, leave". The index itself is not used. All that matters is that there was one.

```c
    game->health -= HURT_RATE * dt;
```

`-=` takes the right side away from the left side. 22 health a second, times the fraction of a second this frame lasted. At 60 frames a second that is about 0.3667.

```c
    if (game->health > 0.0f) return;
```

Still alive? Then leave. This is the usual exit from the function while a drone is touching.

```c
    game->health = 0.0f;
    game->lost = 1;
}
```

These two lines run on only one frame in the whole game: the frame health reaches or passes zero. The first clamps health to exactly 0. The second ends the game. On the next frame `game_update` returns before it ever reaches `game_hurt`, so these lines cannot run twice.

Notice the shape of this function: four tests that each say "nothing to do, leave", and then the real work. A test at the top of a function that leaves early is called a **guard**. Guards keep the code flat, with no `if` inside an `if` inside an `if`.

**`game_cheat`**

```c
static void game_cheat(Game *game)
{
```

**New: the whole function.** It takes no `dt`: a key press is an event, not something that happens over time.

```c
    const int keys[3] = { KEY_G, KEY_O, KEY_D };
```

A local array of three `int` values that may not change (`const`). `KEY_G`, `KEY_O` and `KEY_D` are raylib's names for those keys. Each name stands for a number, and the number is the capital letter's ASCII code: 71, 79 and 68.

```c
    if (!IsKeyPressed(keys[game->cheat_len])) return;
```

Read it from the inside out. `game->cheat_len` is the state: 0, 1 or 2. `keys[...]` looks up the key that state is waiting for. `IsKeyPressed(...)` is true only on the one frame that key goes down. `!` flips it. So: "if the key I am waiting for did not go down on this frame, leave". On almost every frame of the game, this is where the function ends.

```c
    game->cheat_len++;
```

The right key was pressed. `++` adds one: move on to the next state.

```c
    if (game->cheat_len < 3) return;
```

If fewer than 3 letters have been typed, the word is not finished. Leave, and wait for the next letter on a later frame.

```c
    game->god = 1;
    game->cheat_len = 0;
}
```

All three letters are in. Switch god mode on. Then put the state back to 0. That last line is not tidiness: if it were missing, the next frame would look up `keys[3]`, which is one past the end of the array.

> **Watch out:** `IsKeyPressed`, not `IsKeyDown`. You met the difference in Week 20. With `IsKeyDown`, which is true on every frame a key is held, nothing would go wrong here by luck, because each state waits for a different key. But "one press, one step" is what you mean, so say it.

**`game_combat`**

```c
static void game_combat(Game *game, float dt)
{
    weapon_tick(&game->weapon, dt);
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
    blasts_update(game->blasts, dt);
```

Not new: count the gun's timers down, fly the drones toward the player, age the blasts.

```c
    game_hurt(game, dt);
```

**New.** The order matters. The drones have just moved, so the touch test uses where they are **now**.

```c
    game_fire(game);
}
```

Not new. Shooting comes after hurting. A drone that is touching you on the frame you shoot it gets in one last frame of damage, about a third of a point.

**`game_update`**

```c
static void game_update(Game *game, float dt)
{
    game_cheat(game);
```

**New.** The cheat is checked first, before anything else.

```c
    if (game->won || game->lost) return;
```

**Changed.** Last week this was `if (game->won) return;`. Now either ending stops the update.

```c
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
}
```

Not new: walk, use, collect, fight.

> **Look deeper:** `game_cheat` sits **above** the return, so it still runs after the game is over. Type GOD on the `GAME OVER` screen and `god` does become 1, and the yellow tag does appear. It does you no good: `lost` is already 1 and nothing sets it back.

**`game_draw_world`**

```c
    if (!game->won && !game->lost) game_draw_viewmodel(game);
```

**Changed.** Last week the test was `if (!game->won)`. The shotgun is now drawn only while the game is still being played. On a lost screen your hands are empty. The lines around it, which draw the level, doors, pieces, exit, drones and blasts, did not change.

**`game_hud_win`**

```c
static void game_hud_win(void)
{
    const char *text = "YOU WIN";
```

Not new, but walked here because `game_hud_lost` is its twin. `text` points at the message. Keeping it in a variable means it is written once and used twice.

```c
    int width = MeasureText(text, 80);
```

How wide the message is, in pixels, at a font size of 80. For `YOU WIN` that is 344.

```c
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80,
             (Color){ 46, 255, 138, 255 });
}
```

Draw it. X is half the leftover width: (1600 - 344) / 2 = 628. Y is half the screen height less half the text height: 450 - 40 = 410. The size is 80 again; it must match the size given to `MeasureText` or the centering will be off. The colour is a bright green.

**`game_hud_play`**

```c
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    int left = drones_alive(game->drones, game->drone_count);
```

Not new. Count the pieces collected and the drones still flying. Both are worked out fresh on every frame from the arrays, so the HUD can never disagree with the game.

```c
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
```

One `TextFormat` with three `%d` places, filled in order: pieces held, pieces in the level, drones left. Drawn at (20, 20), 24 pixels tall, in white.

```c
    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
}
```

The controls hint, a line lower, smaller and grey so it does not shout.

**`game_hud_status`**

```c
static void game_hud_status(Game *game)
{
```

**New: the whole function.** The **status** is the part of the HUD that shows how you are doing: health, score and the cheat tag.

```c
    DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });
```

The back of the health bar: a dark grey rectangle with its top-left corner at (20, 86), 204 wide and 20 tall.

```c
    DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });
```

The fill: red, 2 pixels inside the back on every side, 16 tall, and two pixels wide for every point of health. `(int)` turns the `float` width into whole pixels. This line must come **after** the back, or the back would be painted over the fill. Things drawn later cover things drawn earlier.

```c
    DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);
```

The score, just right of the bar. The bar ends at x = 224, and the text starts at 240.

```c
    if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });
}
```

The yellow tag, on the same line and further right, only while god mode is on.

**`game_hud_lost`**

```c
static void game_hud_lost(void)
{
    const char *text = "GAME OVER";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 220, 70, 60, 255 });
}
```

**New: the whole function.** It is `game_hud_win` with two things changed: the text, and the colour, which is the same red as the health bar. The width comes out as 488, so X is 556.

**`game_hud_end`**

```c
static void game_hud_end(Game *game)
{
    if (game->won) game_hud_win();
```

Not new. Won: draw the green message.

```c
    if (game->lost) game_hud_lost();
```

**New.** Lost: draw the red message.

```c
    if (!game->won && !game->lost) game_hud_play(game);
}
```

**Changed.** Last week the test was `if (!game->won)`. Neither ending yet: draw the counts and the hint. Exactly one of these three lines draws something on any frame, because the game is always in exactly one of its three states.

**`game_crosshair`**

```c
static void game_crosshair(void)
{
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
    Color c = (Color){ 240, 240, 240, 230 };
```

Not new. `cx` and `cy` are the center of the screen: (800, 450). The colour is near white with an alpha of 230, so it is very slightly see-through.

```c
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
```

Four short lines: left, right, up and down. `DrawLine` takes a start (x, y), an end (x, y) and a colour. Each line runs from 5 pixels out to 13 pixels out, so there is a gap in the middle that leaves the target in view.

```c
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
}
```

A dot 2 pixels in radius at the exact center. A `Vector2` is an x and a y, as `float` values.

**`game_hud`**

```c
static void game_hud(Game *game)
{
    game_hud_status(game);
```

**New.** The health bar, score and tag are drawn first, on every frame, in all three states. You should still be able to read your score on the `YOU WIN` screen.

```c
    if (!game->won && !game->lost) game_crosshair();
```

**Changed.** Last week the test was `if (!game->won)`. No crosshair once the game is over: there is nothing left to aim at.

```c
    game_hud_end(game);
}
```

Not new. Last, the play text or one of the two big messages.

**The functions that did not change**

Every one of these is the same, line for line, as in your Week 28 program. Each was walked through in the week that added it.

| Function | Its job in one line |
| -------- | ------------------- |
| `game_crisp_tex`, `game_crisp`, `game_prop_model` | Load one prop model, sharpen its textures, mute the shine on its non-metals and give it the level's shader |
| `game_make_models` | Load the six models: door, gear, exit, drone, rotor, gun |
| `game_reset` | Put the player, doors, pieces, drones, gun and blasts back, then call `game_reset_state` |
| `game_footsteps` | Add up the distance walked and play a step each 1.8 m |
| `game_move` | Turn, walk, collide with walls and doors, slide the doors |
| `game_try_exit` | At the exit: win if every piece is held, else play the "locked" sound |
| `game_use` | On E: toggle a near door, or else try the exit |
| `game_pickups` | Collect a piece you are standing on |
| `game_fire` | On a click, if the gun is ready: shoot, and kill the nearest drone in the aim cone that no wall or shut door hides |
| `game_draw_door`, `game_draw_doors` | Draw the four door slabs |
| `game_draw_item`, `game_draw_items` | Draw each uncollected gear, spinning |
| `game_draw_exit` | Draw the exit pillar, red or green |
| `game_draw_rotor`, `game_draw_drone`, `game_draw_drones` | Draw each living drone and its four rotors |
| `game_draw_combat` | Draw the drones, then the blasts |
| `game_draw_viewmodel` | Clear the depth, then draw the gun, so walls never cut into it |
| `game_gun_place`, `game_gun_pos`, `game_gun_flash`, `game_draw_gun` | Hang the shotgun off the camera, with its kick and flash |
| `game_draw` | One whole frame: the 3D scene, then the HUD |
| `game_dt` | The seconds since the last frame, 0.05 (`FRAME_MAX`) at most |
| `game_frame` | Update with `game_dt()`, then draw |
| `game_start`, `game_run`, `game_stop`, `game_drop_models` | Begin, loop, end |

> **Look deeper:** three comments in the finished file are a little behind the code. The comment on `game_make_models` lists five models, and the function loads six. The comment on `game_reset` does not mention the blasts. The comment on `game_hud_play` does not mention the drone count. The code is right in all three places. Comments are written by people and can fall behind. When a comment and the code disagree, believe the code.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The final game's start: open the game, run frames until the window
 *       closes, then clean up. Gather every inventory piece, open the doors
 *       with E, and reach the exit to win.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the final game.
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

```c
#include "game.h"
```

The one include. `game.h` brings in `raylib.h`, which declares the three raylib functions used below.

```c
int main(void)
{
    Game game;
```

The one `Game` variable. It holds every field of the struct, the five new ones included, and at this moment none of them has a value yet.

```c
    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
```

The line from Week 20: step from this week's folder into `../engine`, so that `assets/...` and `shaders/...` are found. Notice `TextFormat` again, building a piece of text from a pattern. This is the single line that `engine/main.c` does not have.

```c
    game_start(&game);
```

Open the window, load everything, and call `game_reset`. After this line every field has a value: health 100, score 0, not won, not lost, no cheat.

```c
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

Run frames until the window closes, give everything back, and report success. These lines are the same as in Week 20. Nine weeks of features went in underneath `main` and it never needed to change.

---

## Part 9: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the complete game, with stakes.
#
# BRIEF:
# make        builds stakes, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := stakes

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the complete game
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
| `PROGRAM := stakes` | The name of the program to build. `engine` is taken by the real game next door, so this week's program has its own name. |
| `CC := cc` | The compiler: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on every warning, and look for `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs. The `\` joins the first line to the second. |
| `SOURCES := main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c` | All eleven C files of the game. It is the same list as last week: this week added no new module, only new lines in `game.c`. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `stakes`. |
| `$(PROGRAM): $(SOURCES)` | `stakes` depends on the eleven C files. If any is newer than `stakes`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the rule's target, `stakes`. The line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not names of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the complete game, with stakes.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, stakes.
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

# Every C file of the complete game
SOURCES="main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o stakes
echo "Built: stakes"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./stakes
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="..."` | The same eleven C files as in the `Makefile`. |
| `FRAMEWORKS="..."` | The same macOS frameworks. |
| `cc -std=c17 ... -o stakes` | The same compile-and-link command, written out in full. |
| `echo "Built: stakes"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./stakes; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 10: Build and Run It

From the `WEEK029` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o stakes
```

Now run it:

```
./stakes
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** the game loads six models and seven sounds. In what order will the terminal's log name them? Look at `game_start`, `sfx_load` and `game_make_models` before you read on.

raylib prints several hundred lines. Here are the ones that name a file, in order. The start of the folder path is different on every Mac, so it is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../CFZME/WEEK029/../engine
INFO: FILEIO: [shaders/level.vs] Text file loaded successfully
INFO: FILEIO: [shaders/level.fs] Text file loaded successfully
INFO: FILEIO: [assets/level.glb] File loaded successfully
INFO: FILEIO: [assets/lightmap.png] File loaded successfully
INFO: AUDIO: Device initialized successfully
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

| Lines | What they prove |
| ----- | --------------- |
| `Working Directory: .../WEEK029/../engine` | The `ChangeDirectory` line in `main.c` ran first. |
| The two shaders, `level.glb`, `lightmap.png` | `world_load` ran: the level and its baked light are in. |
| `AUDIO: Device initialized`, then seven `.wav` files | `sfx_load` ran next, in the order of its seven lines. |
| Six `.glb` files | `game_make_models` ran last, in the order of its six lines. |

That is the order of the four calls in `game_start`: window, world, sounds, models. There is no line in the log for health, score or the cheat. They are plain numbers in memory. They cost nothing to load.

Notice what is **not** in that list: a sound for being hurt, and a sound for losing. The finished game has neither. Its feedback for damage is the bar alone.

Now play. Try each of these:

1. **Stand still.** Do not touch anything for eight seconds. The two drones of room A fly to you. Watch the bar: nothing for about three seconds, then it drains steadily, and at about eight seconds the screen says `GAME OVER`. Try to walk. You cannot. Press **Esc**.
2. **Fight back.** Run it again. Aim at a drone and click. It bursts, and the score reads 100.
3. **Run away.** Let a drone reach you, watch the bar start to fall, and walk backward with **S**. The bar stops falling as soon as you are more than 1.75 m away. It does not refill.
4. **Cheat.** Let a drone take some health, then type **G**, **O**, **D**. The yellow `GOD` tag appears and the bar stops where it is.
5. **Win.** With god mode on, take your time: gather the three pieces, open the doors with **E**, and press **E** at the exit pillar in room C.

---

## Part 11: Watch It Run

The first four pictures are of **this week's program**, `stakes`. They were taken by a test copy that keeps its window hidden, runs the real `game_update` with `dt` fixed at 1/60 of a second, and saves the picture it has drawn. In all four the player stands at the start and never moves, apart from one small step you will hear about.

![The start of the game: a full red health bar and Score: 0 at the top left, two drones by the far wall.](img/WEEK029-FIG01.png)

**Figure 1.** Half a second after the start (frame 30). Health is 100. Look for:

- The top left corner. First line: `Pieces: 0 / 3   Drones: 8`. Second line: the grey controls hint. Third line: the health bar, full and red, and `Score: 0`.
- The bar's dark border. You can just see the dark back rectangle showing round the red fill.
- The two drones, small, far off to the left and right in front of the back wall. They have only just started toward you.
- The small pale crosshair at the exact center of the picture, and the shotgun at the bottom right.

![The same view with a nearly empty health bar and two large drones close on both sides.](img/WEEK029-FIG02.png)

**Figure 2.** Frame 413, just under seven seconds in. The program printed `health=19.7000` as it took this picture. Look for:

- The health bar. Only a short red stub is left at its left end. Its width is `(int)(2.0f * 19.7)` = 39 pixels out of 200. The rest is the dark back.
- The two drones, now huge, one on each side. Each has stopped 1.5 m from you, inside the 1.75 m that hurts.
- `Score: 0` and `Drones: 8`. Nobody has fired a shot.
- Everything else is as in Figure 1. The player has not moved; the danger came to them.

![The lost screen: GAME OVER in big red letters across the middle, an empty health bar, no gun.](img/WEEK029-FIG03.png)

**Figure 3.** Half a second after health reached zero on frame 467. Look for:

- `GAME OVER` in large red letters, centered. Its left edge is at x = 556, as worked out in Part 5.
- The health bar: all dark. The fill is 0 pixels wide. `Score: 0` is still shown beside it, because `game_hud_status` draws in every state.
- What is **missing**. The two lines of play text at the top are gone. The crosshair is gone. The shotgun is gone. Those are the three `!game->won && !game->lost` tests.
- The drones, hanging exactly where they were. Nothing moves them now.
- The gear on the pedestal. It has turned since Figure 2. It is the one thing still moving, because its angle comes from the clock and not from the update.

![The same view with the health bar a little under half and the yellow word GOD beside the score.](img/WEEK029-FIG04.png)

**Figure 4.** A different run. The test copy let the drones drain health to about 50, pressed G, O and D through raylib's own key-event function, and took this picture on frame 600, four and a half seconds **after** the cheat. Look for:

- The yellow `GOD` to the right of `Score: 0`.
- The health bar: just under half. The program printed `health=48.6665` on the frame the D went in, and the same `48.6665` on this frame.
- The two drones, still as close as in Figure 2, and still "touching". They do no harm now.
- The door frame sits a little further left in the picture than it does in Figure 2. The player has moved a little to the right. That is the D of GOD doing its other job, a step to the right.

![The finished game: a low health bar, Score: 0, and a drone close in front of the player.](img/WEEK029-FIG05.png)

**Figure 5.** The **finished game**, in play. Look for:

- The health bar at roughly a third, and `Score: 0`: nothing has been shot.
- A drone close in front of the player, and the shotgun at the bottom of the picture.
- The same three lines of HUD in the same places as in your program. Your `stakes` and the finished game are the same code.

---

## Your Turn

**1. Easy: tougher drones.** In `game.c`, change `HURT_RATE` from `22.0f` to `50.0f`. Before you run it, work out how many seconds of contact a full bar now lasts. Then test it. Put it back when you are done.

**2. Easy: richer drones.** Change `DRONE_SCORE` so that each drone is worth 250 points. What is the highest score the game can now show? Why does it not matter that `DRONE_SCORE` has no `f`?

**3. Medium: a bar that changes colour.** Write a helper `game_health_color` that takes the health as a `float` and returns a `Color`: green above 50, yellow above 25, and the present red otherwise. Use it for the fill in `game_hud_status`. Remember the Doxygen comment.

**4. Medium: a number on the bar.** In `game_hud_status`, draw the health as a whole number on top of the bar with `TextFormat`. Which must you draw first, the fill or the number, and why?

**5. Medium: play again.** Add a restart key. Write a function `game_restart` that, only when the game is won or lost, calls `game_reset` if **R** was pressed. Call it from `game_update`. Where in `game_update` must the call go? Add a line of text to tell the player about the key.

**6. Hard: a strict cheat.** Rewrite `game_cheat` so that a wrong key sends the state back to 0. `IsKeyPressed` cannot do this; use `GetKeyPressed()`, which returns the code of the next key pressed, or 0 if there was none. Trace `G O X G O D` through your version in a table. Then try typing the cheat while walking, and explain what you find.

**7. Game: surrounded.** At present, two drones touching you hurt no more than one. Add a function `drones_touching` to `drone.h` and `drone.c` that returns **how many** living drones are within `DRONE_TOUCH`, and use it in `game_hurt` so that each one drains `HURT_RATE`. Is the game better or worse for it? There is no single right answer; say what you think and why.

---

## Review

1. Name the three things this week says every game needs, and give this game's example of each.
2. Why is `health` a `float` while `score` is an `int`?
3. `game_hurt` multiplies `HURT_RATE` by `dt`. What would go wrong if it did not?
4. A drone stops 1.5 m from the player, and hurts within 1.75 m. Why does the order of those two numbers matter?
5. Why does `game_hurt` set `health` to exactly `0.0f` when the player loses?
6. After `GAME OVER`, which parts of a frame still run and which do not? Which single line decides that?
7. The fill of the health bar is `(int)(2.0f * game->health)` pixels wide. How wide is it at a health of 37.5? Why is the back rectangle 204 wide and not 200?
8. `MeasureText("GAME OVER", 80)` returns 488 and the screen is 1600 wide. Where does the text's left edge go, and what is the general formula?
9. What does `cheat_len` hold, and why is it set back to 0 once the cheat is complete?
10. After typing `G` and `O`, the player presses `X`. What happens to `cheat_len` in the finished game, and why?
11. What exactly does god mode change, and what does it not change?
12. Why must every new field of the `Game` struct get a line in `game_reset_state`?

The answers are at the end of the book.

---

## Key Takeaways

1. A game needs risk, feedback and a clear end. Here that is a drone that drains health, a bar and a score that show it, and two messages that finish it.
2. Anything that happens "over time" is a rate per second multiplied by `dt`. Then it behaves the same at every frame rate.
3. A value that changes a little every frame is a `float`. A value that changes by whole steps at events is an `int`.
4. Clamp a value that can overshoot its limit. Health stops at exactly zero.
5. An ending is one flag. The whole effect of losing comes from the few lines that read `lost`.
6. When a game ends, stop the update and keep the draw. The world freezes but stays on screen.
7. A health bar is two rectangles: a fixed back, and a fill whose width is the value times a scale.
8. `TextFormat` builds text from numbers, just as `printf` does. `MeasureText` tells you its width, and `(screen - width) / 2` centers it.
9. A cheat code is a state machine with one counter. The counter is the index of the key it is waiting for.
10. Know what your state machine does with a wrong input. This one ignores it, which suits a game you play with the keyboard.
11. Put a new consequence where its event already lives. Score was one line in `game_kill_drone`.
12. Every field you add to a struct needs a starting value. Give it one in the reset, on the day you add it.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Alpha** | The fourth number of a colour: how solid it is, from 0 (invisible) to 255 (fully solid). |
| **And (`&&`)** | An operator that is true only if both of its sides are true. |
| **Cheat code** | A secret sequence of keys that changes the rules of a game. |
| **Clamp** | To force a value back to a limit it has gone past. |
| **Clear end** | A point where the game stops and plainly says whether the player won or lost. |
| **Event** | Something that happens at one moment, such as a key press or a drone being destroyed. |
| **Feedback** | The game telling the player, at once, what is going on. |
| **Flag** | An `int` used only as no (0) or yes (1). |
| **God mode** | A cheat state in which the player cannot be hurt. |
| **Guard** | A test at the top of a function that leaves early when there is nothing to do. |
| **Health** | One number that says how close the player is to losing. |
| **Health bar** | A rectangle whose length shows the player's health. |
| **HUD** | Heads-up display: the flat text and shapes drawn over the 3D view. |
| **Not (`!`)** | An operator that turns true into false and false into true. |
| **Or (`\|\|`)** | An operator that is true if either of its sides is true. |
| **Pixel** | One dot of the screen. Screen positions count pixels from the top left, with Y growing downward. |
| **Pool** | A fixed array of reusable places, so nothing is created or destroyed while the game runs. |
| **Queue** | A waiting line: the first thing in is the first thing out. |
| **Reset** | Putting every value that changes during play back to its starting value. |
| **Risk** | The chance that something bad happens because of what the player does or fails to do. |
| **Score** | A count of how well the player has done. |
| **Stakes** | What the player stands to lose. |
| **State** | One of the few conditions a state machine can be in. |
| **State machine** | A thing that is always in exactly one of a few states and moves between them when something happens. |
| **Status** | The part of the HUD that shows how the player is doing: health, score and the cheat tag. |
| **Trace** | A table that follows a piece of code step by step, by hand. |

---

Next: [Week 29a — Every Line and Every Step in LLDB](WEEK029a.md).
