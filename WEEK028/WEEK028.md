# Week 28: Boom: Explosions, Object Pools and Things That Fade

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

- Say what an **effect** is, and why it needs far less code than a door or a drone
- Build an **object pool**: a fixed array of slots that the game reuses forever
- Explain why a game avoids asking for new memory inside its loop
- Say exactly what happens when every slot of the pool is busy
- Turn one countdown, `life`, into a **size** and a **transparency**, and work the numbers by hand
- Describe a color with four numbers, and blend a see-through color over a solid one
- Explain the **depth buffer**, why see-through things are drawn after solid ones, and why the farther one goes first
- Add a fire blast and a boom to the game with one new function and five new lines

This week belongs to **Chapter 28: Effects** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 27

Last week the shotgun learned to hit things.

- `weapon_shoot` starts two countdowns: `cooldown` at 0.55 s and `muzzle` at 0.06 s. `weapon_tick` lowers both by `dt` every frame. The gun may fire again only when `cooldown` is back at zero.
- `game_fire` runs on a left click. It asks `player_forward` for the **aim**: a vector of length one that points where you look.
- `drones_shoot` walks the drones. For each living drone, `drone_in_cone` builds the vector from you **to** the drone, makes it length one, and takes its **dot product** with the aim. `world_blocks` and `doors_block` then ask whether a wall or a shut door hides it.
- The dot product of two vectors of length one is the cosine of the angle between them. It is 1.0 when they point the same way and gets smaller as they spread apart.
- A drone is hit when the dot product is more than `DRONE_SHOOT_DOT` (0.95) and the drone is within `DRONE_SHOOT_RANGE` (16 m). Of the drones that pass and are in sight, the nearest has its `alive` set to 0.

```
        the aim (length 1)
   you o--------------------------->
        \  angle
         \
          \   to the drone (made length 1)
           v
           D          dot = cos(angle)      hit if dot > 0.95
```

So at the end of Week 27 a hit drone simply stops being drawn. One frame it is there. The next frame it is not. It works, but it feels like switching off a lamp. This week the drone goes out with a ball of fire and a boom.

---

## Part 1: What an Effect Is

### What is an effect?

An **effect** is something the game shows for a moment only so that you can see or hear that a thing happened. An effect changes nothing in the rules. You cannot bump into it. It cannot hurt you. If you deleted every effect, the game would play exactly the same. It would just feel dead.

| Thing | Changes the rules? | Lives for | Needs collision? |
| ----- | ------------------ | --------- | ---------------- |
| A door | Yes: it blocks you | The whole game | Yes |
| A drone | Yes: it chases you | Until it is shot | Yes |
| A blast | No | 0.55 seconds | No |

That last row is why this week's module is the shortest in the engine. `effects.c` has five functions and none is longer than six lines.

### What does one blast need to remember?

Two values. Where it is, and how long it has left.

```
   +--------------------- Blast ----------------------+
   |  pos    (x, y, z)    where the fire burns         |
   |  life   seconds      how long it has left;        |
   |                      zero or less means "free"    |
   +---------------------------------------------------+
```

There is no size in the struct. There is no color and no transparency. All three are **worked out** from `life` at the moment the blast is drawn. One number that counts down drives everything you see.

### The life of one blast

```
   life = 0.55            life = 0.275             life = 0.0
   (just spawned)         (half way)               (over)

        ##                    . . .                    .   .
       ####                 .       .               .         .
        ##                  .       .               .         .
                              . . .                    .   .

   small, solid           bigger, see-through      biggest, gone
   radius 0.35 m          radius 0.85 m            radius 1.35 m
```

The ball starts small and solid. It grows the whole time, and it fades the whole time. At the very end it is at its biggest and completely invisible, so you never see it stop. That is the trick of every puff of smoke and every spark in every game: **grow and fade together**.

### You have seen this timer before

Last week's gun has two timers that count down by `dt` each frame. `life` is the third timer of exactly the same kind.

| Timer | Starts at | Counts down in | When it reaches zero |
| ----- | --------- | -------------- | -------------------- |
| `weapon.cooldown` | 0.55 s | `weapon_tick` | The gun may fire again |
| `weapon.muzzle` | 0.06 s | `weapon_tick` | The muzzle flash stops being drawn |
| `blast.life` | 0.55 s | `blasts_update` | The blast stops being drawn and its slot is free |

The pattern is always the same three steps. **Set** the timer when the thing starts. **Subtract** `dt` every frame. **Test** it against zero to decide what to do. Learn it once and you can make flashes, cooldowns, fades, delays and countdown clocks.

> **Stop and predict:** the gun's cooldown is 0.55 s and a blast's life is 0.55 s. One shot can destroy at most one drone. How many blasts can be burning at the same moment? Hold your answer. Part 2 checks it.

---

## Part 2: The Object Pool

### Where do you keep things that come and go?

Doors are easy to store. There are four when the game starts and four when it ends. Blasts are different. There are none, then there is one, then it is gone, then there is another. The game needs somewhere to put a blast when it appears.

C offers two ways.

**Way 1: ask for memory when you need it.** The C library has a function, `malloc`, that asks the operating system for a fresh block of memory while the program runs, and a partner, `free`, that hands the block back. A game could call `malloc` for every new blast and `free` when it fades.

**Way 2: keep a fixed array and reuse it.** Decide the most blasts you will ever show at once. Make an array that big, once. When a blast is needed, find a slot that is not in use and fill it. When the blast ends, mark the slot as not in use. Nothing is ever asked for and nothing is ever handed back.

Way 2 is called an **object pool**. A **pool** is a fixed set of ready-made things that are borrowed, used, and returned to be borrowed again. Each place in the array is called a **slot**.

```
   the pool: Blast blasts[BLAST_MAX], with BLAST_MAX = 8

   +------+------+------+------+------+------+------+------+
   | [0]  | [1]  | [2]  | [3]  | [4]  | [5]  | [6]  | [7]  |
   | 0.31 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |   <-- life
   | BUSY | free | free | free | free | free | free | free |
   +------+------+------+------+------+------+------+------+
```

Think of the eight lockers at a swimming pool. Nobody builds a locker when you arrive and nobody knocks it down when you leave. You take the first empty one, and later someone else uses the same locker.

### Why do games avoid `malloc` inside the loop?

The game loop must finish 60 times a second. That leaves 16.7 milliseconds for each frame, every frame. Asking for memory in the middle of that has four costs.

| Cost of `malloc` in the loop | What goes wrong | How the pool avoids it |
| ---------------------------- | --------------- | ---------------------- |
| The time it takes is not fixed | Most calls are quick, but now and then one is slow, and that frame stutters | Finding a slot is a loop of at most 8 steps, every time |
| It can fail | If no memory is left, `malloc` gives back nothing and your code must cope | The array already exists; there is nothing to fail |
| Every block must be handed back | Forget one `free` and the program holds a little more memory each time. This is called a **memory leak** | There is nothing to hand back |
| A pointer can outlive its block | Use a block after `free` and the program reads garbage or crashes | A slot never goes away; it only changes from busy to free |

For 16 bytes that live for half a second, none of that risk is worth taking. A pool has a cost of its own: it uses its full memory all the time, and it has a hard limit. For our blasts that cost is 8 × 16 = 128 bytes.

### How does a slot say "I am free"?

Many pools keep a separate flag in each slot, such as `int active`. This one does not need to. The `life` timer already holds the answer:

```
   life > 0      the blast is burning       the slot is BUSY
   life <= 0     the blast is over          the slot is FREE
```

One field does two jobs. It is the countdown **and** it is the flag. This is the same idea as the drone's `alive`, but with no extra field to keep in step.

### The four things you do to a pool

| Action | Function | What it does |
| ------ | -------- | ------------ |
| Clear it | `blasts_init` | Set every `life` to 0, so all 8 slots are free |
| Borrow a slot | `blast_spawn` | Find the first slot with `life <= 0`; write the position and set `life` to 0.55 |
| Age the slots | `blasts_update` | Subtract `dt` from every `life` that is above 0 |
| Show the slots | `blasts_draw` | Draw every slot whose `life` is above 0 |

Notice there is no "return a slot" function. A blast returns its own slot simply by running out of life.

### What happens when all eight slots are busy?

Read `blast_spawn` carefully. You will see it in full in Part 5, but here are its six lines:

```c
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) continue;
        blasts[i].pos = pos;
        blasts[i].life = BLAST_LIFE;
        return;
    }
```

The loop looks at each slot. If the slot is busy, `continue` skips to the next one. If all eight are busy, the loop simply runs out of slots and ends. There is no code after it. The function returns having done **nothing at all**.

So the exact answer is: **the ninth blast is silently dropped.** No blast is drawn for it. No old blast is cut short to make room. Nothing is overwritten, nothing crashes, and no message is printed. The drone is still destroyed and the boom still plays, because those happen outside `blast_spawn`.

That is a deliberate choice, and for an effect it is the right one. Nobody playing notices that one fireball out of nine is missing. Compare the other things a full pool could do:

| Choice when the pool is full | Good for | Used here? |
| ---------------------------- | -------- | ---------- |
| Drop the new one | Effects, where a missing one is never noticed | **Yes** |
| Replace the oldest one | Bullet holes, footprints | No |
| Stop the program with an error | Things the game cannot do without | No |

### Can the pool ever fill up in this game?

Now check your prediction from Part 1.

A blast is spawned only when a shot destroys a drone. After a shot, `cooldown` is set to 0.55. In the same frame, the new blast's `life` is set to 0.55. From then on both are lowered by the same `dt` on every frame. So they reach zero **on the same frame**. The moment the gun is able to fire again, the last blast has just run out.

```
   time  --------------------------------------------------------->

   cooldown  0.55 \_______________ 0   0.55 \_______________ 0
   life [0]  0.55 \_______________ 0   0.55 \_______________ 0
                  ^                    ^
                shot 1               shot 2: slot 0 is free again
```

The answer is **one**. In this game, only one blast ever burns at a time, and it always lands in slot 0. That was tested by running the two real modules, `weapon.c` and `effects.c`, for 200,000 frames and firing on the first frame the gun was ready, every time. The test printed:

```
shots 6393, most blasts burning at once 1, highest slot used 0
```

So why is `BLAST_MAX` 8 and not 1? Because the pool should not depend on a lucky match between two numbers in two different files. If you ever shorten the cooldown, lengthen the blast, or add a weapon that hits two drones, the other seven slots are already there. Eight matches `DRONE_MAX`: there can never be more blasts than there were drones.

> **Try it:** in Week 28a you will fill all eight slots by hand in LLDB, ask for a ninth, and see for yourself that nothing changes.

---

## Part 3: A Lifetime Becomes a Size and a Fade

### From seconds left to "how far through"

`life` counts **down** from 0.55 to 0. That is handy for the timer, but awkward for drawing. For drawing you want a number that counts **up** from 0 to 1: how far through its life the blast is. Call it `p`, for **progress**.

```c
    float p = 1.0f - blast->life / BLAST_LIFE;  // 0 at birth, 1 at the end
```

Take it in two steps.

- `life / BLAST_LIFE` is the **fraction of life left**. With `life` = 0.55 it is 0.55 / 0.55 = 1. With `life` = 0 it is 0.
- `1.0f - ...` turns "fraction left" into "fraction used". 1 becomes 0, and 0 becomes 1.

Changing a value into the range 0 to 1 like this is called **normalizing** it. It is worth the one line, because every sum after it is simple. A normalized number does not care whether the blast lasts 0.55 seconds or 5 seconds.

### From progress to radius

```c
    float r = 0.35f + p * 1.0f;
```

The radius starts at 0.35 m and gains `p` × 1.0 m. So it grows from 0.35 m to 1.35 m. The `* 1.0f` changes nothing in the arithmetic. It is written out so you can see the shape of the formula: **start + progress × growth**. To make the blast grow by two meters, you would change that one number to `2.0f`.

For scale: the drone's body radius is 0.75 m (`DRONE_RADIUS`). The fire starts smaller than the drone and ends nearly twice its size.

### From progress to transparency

The **alpha** of a color is how solid it is, from 0 (invisible) to 1 (fully solid). You will meet it properly in Part 4. The blast's alpha is:

```c
    1.0f - p
```

When `p` is 0, alpha is 1: solid. When `p` is 1, alpha is 0: invisible. Since `p` is already "fraction used", `1.0f - p` is "fraction left". The alpha is simply the fraction of life the blast has left.

### Work the numbers

| Moment | `life` | `life / 0.55` | `p` | Radius `r` (m) | Inner radius `r * 0.6` (m) | Alpha `1 - p` |
| ------ | ------ | ------------- | --- | -------------- | -------------------------- | ------------- |
| Just spawned | 0.55 | 1.0 | 0.0 | 0.35 | 0.21 | 1.0 |
| Half way | 0.275 | 0.5 | 0.5 | 0.85 | 0.51 | 0.5 |
| The end | 0.0 | 0.0 | 1.0 | 1.35 | 0.81 | 0.0 |

Check the middle row by hand. 0.275 / 0.55 = 0.5. Then 1 - 0.5 = 0.5. Then 0.35 + 0.5 × 1.0 = 0.85. Then 0.85 × 0.6 = 0.51.

> **Stop and predict:** at 60 frames a second, `dt` is 1/60 s. On how many frames is one blast drawn? (0.55 × 60 = 33.)

Here are real values, printed by this week's program as it ran one blast with `dt` fixed at exactly 1/60 s. Frame 0 is the frame of the shot.

| Frame | `life` | Age (s) | `p` | Radius (m) | Alpha | Alpha out of 255 |
| ----- | ------ | ------- | --- | ---------- | ----- | ---------------- |
| 0 | 0.550000 | 0.000000 | 0.000000 | 0.350000 | 1.000000 | 255 |
| 1 | 0.533333 | 0.016667 | 0.030303 | 0.380303 | 0.969697 | 247 |
| 16 | 0.283333 | 0.266667 | 0.484849 | 0.834849 | 0.515151 | 131 |
| 17 | 0.266667 | 0.283333 | 0.515152 | 0.865152 | 0.484848 | 123 |
| 30 | 0.050000 | 0.500000 | 0.909091 | 1.259091 | 0.090909 | 23 |
| 32 | 0.016667 | 0.533333 | 0.969697 | 1.319697 | 0.030303 | 7 |
| 33 | -0.000000 | 0.550000 | 1.000000 | 1.350000 | -0.000000 | 0 |

The blast is drawn on frames 0 to 32. That is 33 frames. On frame 33 its `life` is no longer above zero, so it is **not drawn**. The last row is what the formulas would give, but no sphere is ever drawn with those values. The biggest sphere you really see has a radius of 1.32 m and an alpha of 7 out of 255, which is as good as invisible.

Each frame the radius grows by 1/33 m, about 3 cm, and the alpha drops by 1/33.

### Is there any easing?

No. In Week 20 the door moved a **fraction of what was left** each frame, so it started fast and slowed down. That was easing. The blast does not do that. Its radius and its alpha each change by the **same amount** every frame. A change at a steady rate is called **linear**, because a graph of it is a straight line.

```
   radius                                  alpha
   1.35 |                    /             1.0 |\
        |                 /                    |   \
        |              /                       |      \
        |           /                          |         \
   0.35 |________/                         0.0 |____________\___
        0      time     0.55                   0     time    0.55
```

Linear is the right choice here. The whole thing is over in about half a second, and the fade already softens the end. One of this week's exercises adds easing so you can compare.

> **Look deeper:** `life` can end a little **below** zero. If `life` is 0.01 and `dt` is 0.0167, the new value is -0.0067. The code does not clamp it back to 0 the way `weapon_lower` does for the gun. It does not need to. The only tests are `life > 0.0f`, and they are false for zero and for every negative number.

---

## Part 4: How the Fire Is Drawn

### Spheres, not pictures

Many games draw an explosion as a flat picture that always turns to face the camera. That flat picture is called a **billboard**. This engine does something simpler. A blast is drawn as plain **spheres**: 3D balls, in one flat color, with no texture and no lighting. raylib draws one with a single call:

```c
DrawSphere(center, radius, color);
```

`blast_draw` calls it twice, at the same center:

| Call | Radius | Color (red, green, blue) | Looks like |
| ---- | ------ | ------------------------ | ---------- |
| First | `r * 0.6f` | 255, 230, 120 | Pale yellow: the **core** |
| Second | `r` | 255, 140, 30 | Orange: the **shell** |

The result is a pale, hot core inside an orange shell, like a candle flame. The order of the two calls matters a great deal, and you will see why in a few pages.

A sphere drawn this way does not use the level's shader. It gets none of the baked light and no shadows. That is right for fire. Fire is not lit by the room. Fire **is** the light.

### What is a color?

You have written `Color` values since your first window: four numbers, each from 0 to 255.

```
   (Color){ 255, 140, 30, 255 }
             |    |    |   |
             |    |    |   +--- alpha: 255 = solid, 0 = invisible
             |    |    +------- blue:   a little
             |    +------------ green:  about half
             +----------------- red:    all of it          = orange
```

The fourth number is the **alpha**. In C it is stored as 0 to 255. In sums it is easier to think of it as 0.0 to 1.0, which is the stored value divided by 255.

raylib's `Fade` does the converting for you:

```c
Fade(color, alpha)      // the same color, with its alpha set to alpha * 255
```

So `Fade((Color){ 255, 140, 30, 255 }, 0.5f)` is orange with a stored alpha of 127: half see-through orange. `Fade` keeps only the whole part of `alpha * 255`, so 127.5 becomes 127.

### What is alpha blending?

A screen cannot show a see-through pixel. Every pixel on the screen is one solid color. So to draw something see-through, the graphics card **mixes** the new color with the color that is already at that pixel. This mixing is called **alpha blending**.

```
   result = new color × alpha  +  old color × (1 - alpha)
```

The sum is done three times, once each for red, green and blue.

- Alpha 1.0: the result is all new color. The old color is covered.
- Alpha 0.0: the result is all old color. The new color does nothing.
- Alpha 0.5: half of each.

Here it is with real numbers, measured from this week's screenshots. Pixel (800, 350) is a patch of the pale wall, just above where the drone hovers. Before the shot its color is (146, 133, 111). On frame 17 the orange shell covers that pixel, with color (255, 140, 30) at alpha 123 out of 255, which is 0.482.

| Channel | New × alpha | Old × (1 - alpha) | Sum | Measured in the screenshot |
| ------- | ----------- | ----------------- | --- | -------------------------- |
| Red | 255 × 0.482 = 123.0 | 146 × 0.518 = 75.6 | 198.6 | 199 |
| Green | 140 × 0.482 = 67.5 | 133 × 0.518 = 68.9 | 136.4 | 136 |
| Blue | 30 × 0.482 = 14.5 | 111 × 0.518 = 57.5 | 72.0 | 72 |

The sum gives (199, 136, 72), and so does the screenshot. The formula is not a rough idea of what the graphics card does. It **is** what the graphics card does.

### What is the depth buffer?

There is one more thing the graphics card keeps for every pixel besides its color: how **far away** the thing drawn there is. This second grid of numbers is called the **depth buffer**.

Before the card colors a pixel, it runs the **depth test**:

```
   is the new thing NEARER than what is already at this pixel?

      yes  -->  color the pixel, and write the new distance down
      no   -->  leave the pixel alone
```

This is why you never see the room behind a wall, whatever order the walls are drawn in. The nearest thing always wins.

The depth test knows nothing about alpha. A see-through sphere writes its distance into the depth buffer exactly as a steel door does. Remember that. It explains the next two sections.

### Why are see-through things drawn after solid ones?

Put the two rules together.

1. Blending mixes the new color with whatever is **already** at the pixel.
2. The depth test stops anything **farther away** from being drawn later.

Suppose the blast were drawn first, before the level. By rule 1, it would blend with the only thing there: the empty background color, (8, 10, 14), almost black. By rule 2, when the wall behind it was drawn afterwards, the wall would fail the depth test and be thrown away. You would get a dark disc with no room behind it.

That is not a guess. Figure 6 in Part 9 is a picture of exactly that. And the sum agrees: 255 × 0.482 + 8 × 0.518 = 127.1 red, 140 × 0.482 + 10 × 0.518 = 72.7 green, 30 × 0.482 + 14 × 0.518 = 21.7 blue. The orange ring in Figure 6 measures (127, 73, 22).

So the rule for every 3D game is:

```
   1. Draw everything SOLID first, in any order.    (the depth test sorts it out)
   2. Draw everything SEE-THROUGH after that.       (so there is something to blend with)
```

### In what order does the engine draw?

Here is `game_draw_world` from this week's `game.c`, with what each line draws.

```
   BeginMode3D(camera);
   world_draw(camera);          1. the level              solid
   game_draw_doors(game);       2. the four doors         solid
   game_draw_items(game);       3. the gears              solid
   game_draw_exit(game);        4. the exit pillar        solid
   game_draw_combat(game);      5. the drones             solid
                                6. the blasts             SEE-THROUGH    <-- NEW
   game_draw_viewmodel(game);   7. the shotgun            solid, over a cleared depth
   EndMode3D();
```

And `game_draw_combat` itself is two lines: `game_draw_drones`, then `blasts_draw`. Every solid thing in the world is drawn before the first blast. The blasts are the last thing in the **world**.

The shotgun comes after them, and that is correct too. The gun is not in the world. It is in your hands, in front of everything. `game_draw_viewmodel` clears only the depth and then draws it, so no wall and no fire can hide it. A blast must never cover your own gun, so the gun is drawn on top.

> **Look deeper:** raylib does not send a `DrawSphere` to the graphics card at once. It collects simple shapes in a list called the **render batch** and sends the whole list later. A model, drawn with `DrawModelEx`, is sent at once. So the blasts really reach the graphics card at the first line of `game_draw_viewmodel`, which is `rlDrawRenderBatchActive()`: "send the batch now". You met that line with the shotgun. This means the batch gives you some protection: calling `blasts_draw` too early still looks right, as long as nothing sends the batch before the level is drawn. Do not lean on that. Write the calls in the right order, as the engine does, and the picture is right however raylib chooses to send it.

### Which sphere goes first?

Now go back to the two spheres. They share a center. The pale core is drawn **first**, with radius `r * 0.6f`. The orange shell is drawn **second**, with radius `r`.

```
   side view (you are on the left)

                    . - ~ ~ ~ - .
                 .'      shell    '.           1. the core is drawn. It passes the
               /       . - - .       \            depth test and writes its distance.
   eye  o---->A      B  core   )      |
               \       ' - - '       /         2. the shell is drawn. Its near side,
                 '.               .'              at A, is NEARER than the core at B.
                    ' - . . . - '                 It passes too, and blends over it.
```

Suppose the order were the other way round. The shell would be drawn first and would write down the distance of A. Then every point of the core, such as B, would be farther away than that. The core would fail the depth test at every pixel, and you would never see it, even though the shell is see-through. The depth test does not know about alpha.

So the rule of the last section has a second half:

```
   see-through things over see-through things:  draw the FARTHER one first
```

### What do you see in the middle?

In the middle of the fire a pixel is blended **twice**: first the core over the wall, then the shell over that result. Take pixel (800, 380) on frame 17. The wall there is (169, 154, 132), and both spheres have alpha 0.482.

| Step | Red | Green | Blue |
| ---- | --- | ----- | ---- |
| Core over wall | 255 × 0.482 + 169 × 0.518 = 210.5 | 230 × 0.482 + 154 × 0.518 = 190.7 | 120 × 0.482 + 132 × 0.518 = 126.2 |
| Shell over that | 255 × 0.482 + 210.5 × 0.518 = 231.9 | 140 × 0.482 + 190.7 × 0.518 = 166.3 | 30 × 0.482 + 126.2 × 0.518 = 79.8 |
| Measured | 232 | 166 | 80 |

Without the core that pixel would be (210, 147, 83), which is what Figure 5 shows. With it, the pixel is brighter and yellower.

On frame 0 the alpha is 1. The shell is then completely solid and hides the core: the fire starts as a flat orange ball. As the shell fades, the core shows through it.

> **Try it:** on frame 30 the alpha is 0.090. Work out the green at pixel (800, 380): first 230 × 0.090 + 154 × 0.910, then 140 × 0.090 + (your answer) × 0.910. The screenshot has 159.

The muzzle flash of last week is also two spheres at one center, core first. Its core is solid, alpha 255, and its glow always has alpha 150. Nothing fades: the flash looks the same on every frame it is drawn.

---

## Part 5: The Effects Module

### `effects.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: effects.h
 * Desc: The fire blasts left when a drone is destroyed: a short pool of
 *       expanding, fading spheres the game spawns, ticks and draws.
 * Created: 2026-12-30
 */

#ifndef EFFECTS_H
#define EFFECTS_H

#include <raylib.h>

/** The most fire blasts that can burn at once. */
#define BLAST_MAX 8
/** How long one blast lasts, in seconds. */
#define BLAST_LIFE 0.55f

/** @brief One expanding ball of fire. */
typedef struct Blast {
    Vector3 pos;  // Where the blast burns, in world space.
    float life;   // Seconds of life left; zero or less means free.
} Blast;

/**
 * @brief Clear the whole blast pool so every slot is free.
 * @param blasts The pool to clear, BLAST_MAX long.
 * @return Nothing.
 */
void blasts_init(Blast blasts[]);

/**
 * @brief Light a new blast at a point, reusing a free slot if there is one.
 * @param blasts The blast pool.
 * @param pos Where the blast should burn.
 * @return Nothing.
 */
void blast_spawn(Blast blasts[], Vector3 pos);

/**
 * @brief Age every burning blast toward going out.
 * @param blasts The blast pool.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void blasts_update(Blast blasts[], float dt);

/**
 * @brief Draw every burning blast as expanding, fading fire spheres.
 * @param blasts The blast pool.
 * @return Nothing.
 */
void blasts_draw(const Blast blasts[]);

#endif /* EFFECTS_H */
```

### Breaking Down `effects.h`

| Lines | What they do |
| ----- | ------------ |
| The `/* ... */` block at the top | The file header every file in this book carries: who wrote it, the file's name and its job. |
| `#ifndef EFFECTS_H`, `#define EFFECTS_H`, and `#endif` at the bottom | The header guard. If this file is included twice, the second copy is skipped. |
| `#include <raylib.h>` | Brings in `Vector3`, the x, y, z type used for the blast's position. |

```c
/** The most fire blasts that can burn at once. */
#define BLAST_MAX 8
```

The size of the pool. The array in `game.h` is `Blast blasts[BLAST_MAX]`, and every loop in `effects.c` runs to `BLAST_MAX`. Because both use the same name, they can never disagree. Change this one number and the array and all four loops change with it.

```c
/** How long one blast lasts, in seconds. */
#define BLAST_LIFE 0.55f
```

How long a blast burns. The `f` makes it a `float`. This name is used in two places: `blast_spawn` sets a new blast's `life` to it, and `blast_draw` divides by it to get the progress. Using one name for both is what makes `p` run from exactly 0 to exactly 1. If spawn used 0.55 and draw divided by 0.5, a new blast would start with `p` at -0.1 and a radius smaller than it should be.

```c
/** @brief One expanding ball of fire. */
typedef struct Blast {
    Vector3 pos;  // Where the blast burns, in world space.
    float life;   // Seconds of life left; zero or less means free.
} Blast;
```

This is the struct from the box diagram in Part 1. `pos` is three `float` values and `life` is one, so a `Blast` is four `float` values: 16 bytes. **World space** means the coordinates of the level itself, the same x, y, z that walls, doors and drones use. The comment on `life` states the pool's rule in six words: zero or less means free.

The rest of the header declares the four public functions.

| Function | Its job in one line |
| -------- | ------------------- |
| `blasts_init` | Mark all eight slots free. |
| `blast_spawn` | Start one blast at a point, in the first free slot, if there is one. |
| `blasts_update` | Take `dt` off the life of every burning blast. |
| `blasts_draw` | Draw every burning blast. |

Read the comment on `blast_spawn` again: "reusing a free slot **if there is one**". Those four words are the header's honest warning that a spawn can do nothing.

The names follow the book's rule. `blasts_` works on the whole pool. `blast_` works on one blast. Every function takes `Blast blasts[]`, the pool, as its first parameter. Two of them write to the pool. `blasts_draw` only reads it, so its parameter is `const Blast blasts[]`: the compiler will refuse any line in it that tries to change a blast.

> **Look deeper:** none of these functions takes a count. `doors_init` and `drones_init` report how many are in use, and every door and drone function is given that count. The pool does not need one. All eight slots always exist, and each slot's own `life` says whether it is in use.

### `effects.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: effects.c
 * Desc: The fire blasts left when a drone is destroyed: a short pool of
 *       expanding, fading spheres the game spawns, ticks and draws.
 * Created: 2026-12-30
 */

#include "effects.h"

/**
 * @brief Draw one blast as an outer orange and inner yellow fire sphere.
 * @param blast The blast to draw.
 * @return Nothing.
 */
static void blast_draw(const Blast *blast)
{
    float p = 1.0f - blast->life / BLAST_LIFE;  // 0 at birth, 1 at the end
    float r = 0.35f + p * 1.0f;
    // The core first: the see-through shell drawn after it blends over it.
    DrawSphere(blast->pos, r * 0.6f, Fade((Color){ 255, 230, 120, 255 }, 1.0f - p));
    DrawSphere(blast->pos, r, Fade((Color){ 255, 140, 30, 255 }, 1.0f - p));
}

void blasts_init(Blast blasts[])
{
    for (int i = 0; i < BLAST_MAX; i++) {
        blasts[i].life = 0.0f;
    }
}

void blast_spawn(Blast blasts[], Vector3 pos)
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) continue;
        blasts[i].pos = pos;
        blasts[i].life = BLAST_LIFE;
        return;
    }
}

void blasts_update(Blast blasts[], float dt)
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) blasts[i].life -= dt;
    }
}

void blasts_draw(const Blast blasts[])
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) blast_draw(&blasts[i]);
    }
}
```

### Breaking Down `effects.c`

```c
#include "effects.h"
```

The file's own header, and nothing else. `effects.h` already includes `raylib.h`, which gives `Vector3`, `Color`, `DrawSphere` and `Fade`. This file needs no maths library: the only arithmetic is `+`, `-`, `*` and `/`.

```c
static void blast_draw(const Blast *blast)
{
```

`blast_draw` draws **one** blast. It is `static`, so only this file can call it. Other files call `blasts_draw`, which decides which blasts to draw. It comes first in the file because C must see a function before it is used, and `blasts_draw` at the bottom uses it. The parameter is a pointer to a `const Blast`: the function may look at the blast but not change it. Drawing never changes the game.

```c
    float p = 1.0f - blast->life / BLAST_LIFE;  // 0 at birth, 1 at the end
```

The progress, from Part 3. `blast->life` reads the `life` field through the pointer. Division happens before subtraction, so this is 1 minus (life over 0.55). Without this line the next three would each have to repeat the sum.

```c
    float r = 0.35f + p * 1.0f;
```

The radius: 0.35 m at the start, plus up to 1.0 m of growth.

```c
    // The core first: the see-through shell drawn after it blends over it.
    DrawSphere(blast->pos, r * 0.6f, Fade((Color){ 255, 230, 120, 255 }, 1.0f - p));
```

The comment records why the order is what it is, so that nobody swaps the lines later. Then read the call from the inside out.

| Piece | What it gives |
| ----- | ------------- |
| `(Color){ 255, 230, 120, 255 }` | Solid pale yellow. The `(Color){ ... }` form makes a `Color` value on the spot, without a named variable. |
| `1.0f - p` | The alpha as a fraction: 1 at the start, 0 at the end. |
| `Fade(..., 1.0f - p)` | The same yellow with its alpha set to that fraction. |
| `DrawSphere(blast->pos, r * 0.6f, ...)` | A ball of that color, centered on the blast, six tenths of the radius: the core. |

```c
    DrawSphere(blast->pos, r, Fade((Color){ 255, 140, 30, 255 }, 1.0f - p));
}
```

The shell: the same center, the full radius `r`, orange, the same alpha. It is drawn second because it is nearer to your eye than the core, so it blends over the core. This is the line that gives the fire its size. Without it you would see only the small core.

```c
void blasts_init(Blast blasts[])
{
    for (int i = 0; i < BLAST_MAX; i++) {
        blasts[i].life = 0.0f;
    }
}
```

Walk all eight slots and set each `life` to zero. Now every slot is free. Notice what it does **not** do: it does not touch `pos`. It does not have to. A slot with no life is never drawn, so its position is never read. `blast_spawn` writes a fresh position before the slot is used.

Without this function, the eight `life` values would hold whatever happened to be in memory. The `Game` variable lives in `main` and is not cleared for you. A leftover value above zero would show a blast at a random place at the start of the game.

```c
void blast_spawn(Blast blasts[], Vector3 pos)
{
    for (int i = 0; i < BLAST_MAX; i++) {
```

`blast_spawn` starts a blast at `pos`. The loop looks at the slots in order: 0, 1, 2, and so on.

```c
        if (blasts[i].life > 0.0f) continue;
```

Is this slot busy? If so, `continue` jumps straight to the next turn of the loop. The three lines below are skipped for this slot.

```c
        blasts[i].pos = pos;
        blasts[i].life = BLAST_LIFE;
        return;
    }
}
```

These lines run only for a **free** slot. The first copies the position in: all three `float` values in one assignment. The second sets the life to 0.55, which also marks the slot busy. The third, `return`, leaves the function at once. That `return` matters. Without it the loop would carry on and fill **every** free slot with the same blast, and eight spheres would be drawn on top of each other.

If the loop finishes without finding a free slot, the function reaches its closing brace and returns. Nothing was written. That is the "dropped" case from Part 2.

Searching from slot 0 each time is called **first fit**: take the first one that fits. It means the low slots are reused the most. In this game, as you saw, slot 0 is reused every time.

```c
void blasts_update(Blast blasts[], float dt)
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) blasts[i].life -= dt;
    }
}
```

Once a frame, take `dt` seconds off every blast that is still burning. `-=` means "subtract and store back". The `if` leaves free slots alone. That test is not only tidy. Without it, a free slot's `life` would sink lower and lower for the whole game, to -100, then -1000. It would still count as free, so nothing would look wrong, but there is no reason to keep changing a number nobody reads.

```c
void blasts_draw(const Blast blasts[])
{
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) blast_draw(&blasts[i]);
    }
}
```

Once a frame, draw every blast that is still burning. `&blasts[i]` is the address of slot `i`, which is what `blast_draw` asks for. The test is the same `life > 0.0f` as everywhere else in the file. That one test, written four times, is the whole of the pool's bookkeeping.

The test also protects the sums in `blast_draw`. A blast with a `life` below zero would have a `p` above 1 and an alpha below 0. It never gets there, because this line never sends it.

---

## Part 6: Wiring the Blasts into the Game

### Where do the blasts go in a frame?

Every frame the game **updates** and then **draws**. The pool joins both halves, and it is cleared once when the game starts.

```
   +--------------------------- one frame ----------------------------+
   |  UPDATE  (game_update)                                           |
   |    game_move        walk, collide, slide the doors               |
   |    game_use         E: a door, or the exit                       |
   |    game_pickups     collect a gear                               |
   |    game_combat                                                   |
   |      weapon_tick      count the gun's two timers down            |
   |      drones_update    fly the drones                             |
   |      blasts_update    count every blast's life down         NEW  |
   |      game_fire        click: shoot, and if a drone is hit...     |
   |        game_kill_drone                                      NEW  |
   |          blast_spawn    borrow a slot at the drone's place  NEW  |
   |          PlaySound      the boom                            NEW  |
   |  DRAW  (game_draw)                                               |
   |    game_draw_world                                               |
   |      level, doors, gears, exit                                   |
   |      game_draw_combat                                            |
   |        game_draw_drones                                          |
   |        blasts_draw      the fire, after everything solid    NEW  |
   |      game_draw_viewmodel   the shotgun, on top                   |
   |    game_hud           crosshair and text                         |
   +------------------------------------------------------------------+
```

Look at the order inside `game_combat`. `blasts_update` comes **before** `game_fire`. So a blast that is spawned this frame is not aged this frame. It is drawn for the first time with its full `life` of 0.55: `p` is exactly 0, the radius is exactly 0.35 m and the alpha is exactly 1. That is frame 0 in the table in Part 3.

### What is new this week?

The files `box`, `world`, `player`, `door`, `item`, `sfx`, `drone` and `weapon` are in this week's folder exactly as they were in Week 27. They are not printed again. `effects.h` and `effects.c` are new, and you have just read them. In `game.h`, `game.c` and `main.c`, this is everything that changed:

| File | Change | Lines of code |
| ---- | ------ | ------------- |
| `game.h` | `#include "effects.h"` | 1 new |
| `game.h` | The field `Blast blasts[BLAST_MAX];` in `Game` | 1 new |
| `game.c` | `blasts_init(game->blasts);` in `game_reset` | 1 new |
| `game.c` | The new function `game_kill_drone` | 2 new in its body |
| `game.c` | `game_fire` keeps the answer of `drones_shoot` and calls `game_kill_drone` | 1 changed, 1 new |
| `game.c` | `blasts_update(game->blasts, dt);` in `game_combat` | 1 new |
| `game.c` | `blasts_draw(game->blasts);` in `game_draw_combat` | 1 new |
| `game.c` | The window title says Week 28 | 1 changed |
| `main.c` | Only the comments say Week 28 | 0 |

Eight new lines and two changed ones. Everything else is as you left it. The three files are shown whole below, so you can check your own against them.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 28: everything through shooting, plus
 *       the pool of fire blasts that destroyed drones leave behind.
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
    float step_walked;        // Distance walked since the last footstep sound.
} Game;

/**
 * @brief Open the window, load the level, the sounds and the props, and reset.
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
| File header, `#ifndef GAME_H`, `#define GAME_H`, `#endif` | The usual header and guard. |
| `#include <raylib.h>` | For the `Model` type. |
| `#include "door.h"`, `"drone.h"`, `"item.h"`, `"player.h"`, `"sfx.h"`, `"weapon.h"` | One for each kind of thing the struct holds. They are in alphabetical order so a missing one is easy to spot. |
| `#include "effects.h"` | **New.** Brings in `Blast` and `BLAST_MAX`. Without it the compiler stops at the `blasts` field with "unknown type name 'Blast'". |
| `Player player;` | The player: a position, a yaw and a pitch. |
| `Door doors[DOOR_MAX];` and `int door_count;` | The doors, and how many are in use. |
| `Item items[ITEM_MAX];` and `int item_count;` | The gears to collect, and how many there are. |
| `Drone drones[DRONE_MAX];` and `int drone_count;` | The drones, and how many there are. |
| `Weapon weapon;` | The shotgun's two timers. |
| `Blast blasts[BLAST_MAX];` | **New.** The pool: room for eight blasts, 128 bytes, inside the `Game` itself. It has no partner count, because each slot's `life` says whether it is in use. |
| `Model door_model;` to `Model gun;` | The six models loaded from `.glb` files. |
| `Sfx sfx;` | The seven sounds. |
| `int won;` | 1 once you have reached the open exit. |
| `float step_walked;` | The distance walked since the last footstep sound. |
| `game_start`, `game_run`, `game_stop` | The three public functions. `main` calls only these. |

The pool is **inside** the `Game` struct. The `Game` is one variable in `main`. So the memory for all eight blasts exists from the first line of the program to the last. Nothing is ever asked for, and nothing is ever handed back. That is the whole point of Part 2, seen in one line of a header.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 28: everything through shooting, plus
 *       the fire blast a destroyed drone leaves behind.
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

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 28: Effects");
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
 * @brief Load the door, gear, exit, drone, rotor and gun models, each textured.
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
 * @brief Reset the win flag and the footstep counter for a fresh game.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset_state(Game *game)
{
    game->won = 0;
    game->step_walked = 0.0f;
}

/**
 * @brief Put the player, doors, inventory, drones, gun and blasts back to the start.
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
 * @brief Burst a destroyed drone: a fire blast and a boom.
 * @param game The game to light the blast in.
 * @param i The index of the drone that was hit.
 * @return Nothing.
 */
static void game_kill_drone(Game *game, int i)
{
    blast_spawn(game->blasts, game->drones[i].pos);
    PlaySound(game->sfx.explosion);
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
 * @brief Tick the gun, fly the drones, age the blasts, then fire.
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
    if (game->won) return;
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
    if (!game->won) game_draw_viewmodel(game);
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
 * @brief Draw the inventory count, the drone count and the controls hint.
 * @param game The game to read the inventory and the drones from.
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
 * @brief Draw whichever of the win message or the playing HUD the state calls for.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud_end(Game *game)
{
    if (game->won) game_hud_win();
    if (!game->won) game_hud_play(game);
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
 * @brief Draw the screen overlay: the crosshair while playing, then the HUD.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    if (!game->won) game_crosshair();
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

Each function is named in bold, in the order it appears in the file. Functions you wrote in earlier weeks get a short reminder of every line. The four that changed this week are marked **NEW** or **CHANGED** and are walked a line at a time.

**The includes and constants**

| Line | What it does |
| ---- | ------------ |
| `#include "game.h"` | The file's own header, first. It brings in every module's header, now with `effects.h` among them. |
| `#include "world.h"` | The level: load, draw, collide. |
| `#include <raymath.h>` | Vector maths such as `Vector3Distance` and `Vector3Add`. |
| `#include <rlgl.h>` | raylib's lower layer, for `rlDrawRenderBatchActive`, `rlColorMask` and `rlClearScreenBuffers`. |
| `static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };` | Where the exit pillar stands: the middle of room C. |
| `#define FRAME_MAX 0.05f` | The longest step one frame may take, in seconds (Week 25). |
| `#define EXIT_RANGE 2.6f` | How near you must be to use the exit. |
| `#define STEP_STRIDE 1.8f` | How far you walk between footstep sounds. |

**`game_open_window`**

| Line | What it does |
| ---- | ------------ |
| `SetConfigFlags(FLAG_MSAA_4X_HINT);` | Asks for smoother edges, before the window opens. |
| `InitWindow(1600, 900, "C From Zero - Week 28: Effects");` | **Changed.** Opens the window. Only the title is different. |
| `SetTargetFPS(60);` | Asks for 60 frames a second, so `dt` is near 1/60. |
| `DisableCursor();` | Hides the pointer and keeps it in the window, so the mouse can aim. |

**`game_crisp_tex`**, **`game_crisp`**, **`game_prop_model`**

From Week 20. `game_crisp_tex` leaves at once if the slot has no texture (`id == 0`), then makes mipmaps and picks the sharpest filter. `game_crisp` walks every material of a model and each of its 12 texture slots. `game_prop_model` loads a `.glb` file, sharpens its textures, gives every material the level's shader, calls `world_mute_metal` so that only metals shine, and returns the model.

**`game_make_models`**

Six lines, one model each: the door, the gear, the exit pillar, the drone body, the rotor and the gun. There is no seventh line this week. A blast has no model. It is drawn from two `DrawSphere` calls and nothing is loaded from disk.

**`game_reset_state`**

| Line | What it does |
| ---- | ------------ |
| `game->won = 0;` | The game is not won yet. |
| `game->step_walked = 0.0f;` | No distance walked toward the next footstep. |

**`game_reset`** (CHANGED)

```c
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    drones_init(game->drones, &game->drone_count);
    weapon_init(&game->weapon);
```

Five lines from earlier weeks. Each puts one kind of thing back to its starting state: the player in room A, four shut doors, three gears, eight drones, a gun that is ready to fire.

```c
    blasts_init(game->blasts);
```

**New.** Clear the pool. `game->blasts` is the array. An array handed to a function is handed over as the address of its first slot, so `blasts_init` works on the game's own eight blasts and not on a copy. Compare this call with the line above it: `weapon_init` needs an `&` because `weapon` is a single struct, and `blasts_init` does not because `blasts` is an array.

Without this line the eight `life` values would start as leftover memory, as the breakdown of `blasts_init` said.

```c
    game_reset_state(game);
```

Last, the two plain values from the function above.

**`game_footsteps`**

Adds the distance moved this frame to `step_walked`. If the total is still less than one stride, it leaves. Otherwise it sets the total back to 0 and plays the step sound.

**`game_move`**

Remembers where the player `was`. Turns and walks the player. Pushes them out of walls with `world_collide` and out of shut doors with `doors_collide`. Slides the doors one step with `doors_update`. Hands the distance really moved to `game_footsteps`.

**`game_try_exit`**

Leaves if the player is farther than `EXIT_RANGE` from the exit. If some gears are still not taken, plays the `locked` sound and leaves. Otherwise sets `won` to 1 and plays the `win` sound.

**`game_use`**

Leaves unless E was pressed this frame. If a door was in reach and was toggled, plays the door sound and leaves. Otherwise tries the exit.

**`game_pickups`**

If `items_collect` reports that a gear was collected this frame, plays the pickup sound.

**`game_kill_drone`** (NEW)

```c
static void game_kill_drone(Game *game, int i)
{
```

This function is new. It holds everything that happens when a drone is destroyed, apart from the destroying itself, which `drones_shoot` has already done. It takes the game and `i`, the index of the drone that was hit.

Why a function of its own for two lines? Because "a drone was destroyed" is an **event** with a growing list of results. This week the list is fire and noise. Next week it gains points. Every result has one home, and `game_fire` stays short.

```c
    blast_spawn(game->blasts, game->drones[i].pos);
```

Borrow a slot from the pool and start a blast **where the drone is**. `game->drones[i].pos` is the hit drone's position. It is still good to read: `drones_shoot` set the drone's `alive` to 0, but it did not move it or wipe it. The drone's slot keeps its last position for the rest of the game. So the fire appears exactly where the drone was hovering.

The position is passed **by value**: `blast_spawn` gets its own copy of the three numbers and stores them in the blast. The blast does not point at the drone. That is what you want. The two have nothing more to do with each other.

```c
    PlaySound(game->sfx.explosion);
}
```

Play the boom. `game->sfx.explosion` is one of the seven sounds in the `Sfx` struct. It was loaded by `sfx_load`, from `assets/sounds/explosion.wav`, when the game started. In fact it has been loaded every week since the sound module arrived, because `sfx.c` is the finished engine's file. This is the first week anything plays it.

Notice where the sound is played: **here**, at the event, in the same place as the fire. It is not played from `blast_spawn`. `effects.c` knows how to store and draw fire and nothing else. It does not know there is a game, a drone or a sound. `game.c` is the only file that knows all the modules, so it is the one that ties them together. The sound also does not care whether the pool had a free slot. A dropped blast still booms.

On a hit, two sounds start on the same frame: the shotgun, from `game_fire`, and the explosion, from here.

> **Look deeper:** the finished game has one more line in this function, `game->score += DRONE_SCORE;`. Score belongs to Week 29, so it is left out here. You will add it next week, along with health, losing and the full HUD.

**`game_fire`** (CHANGED)

```c
    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
    weapon_shoot(&game->weapon);
    PlaySound(game->sfx.shotgun);
    Vector3 aim = player_forward(&game->player);
```

Four lines from Week 27. Leave unless the left button went down this frame **and** the gun has cooled down. Start the gun's two timers. Play the shot. Work out the aim.

```c
    int hit = drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,
                           game->player.position, aim);
```

**Changed.** Last week this line called `drones_shoot` and threw its answer away. The function has always returned the index of the drone it destroyed, or -1 if the shot missed. Now the answer is kept in `hit`.

```c
    if (hit >= 0) game_kill_drone(game, hit);
```

**New.** An index is never negative, so `hit >= 0` means "a drone was destroyed". Then, and only then, burst it. A shot that misses makes its own bang and its own flash, but no fire and no boom.

**`game_combat`** (CHANGED)

```c
    weapon_tick(&game->weapon, dt);
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
```

From earlier weeks. Count the gun's timers down. Fly every living drone toward the player.

```c
    blasts_update(game->blasts, dt);
```

**New.** Count every burning blast down by the same `dt`. This is the line that makes a blast end. Without it, a blast would stay at `life` 0.55 for ever: a solid orange ball hanging in the air, and its slot never free again. After eight kills the pool would be full for good.

Look at the three lines together: `weapon_tick`, `drones_update`, `blasts_update`. Each hands the same `dt` to one module and lets it move its own things forward. The gun's timers and the blast's timer get the same `dt` on every frame, which is why they stay exactly in step.

```c
    game_fire(game);
```

Last, fire. Because this is after `blasts_update`, a new blast keeps its full 0.55 for its first picture.

**`game_update`**

If the game is won, leave: nothing moves any more. Otherwise move, use, pick up, and fight, in that order.

**`game_draw_door`**, **`game_draw_doors`**

From Week 20. The angle is 0 for a door that slides along X and 90 for one that slides along Z. `DrawModelEx` draws the door model at the slab's position, turned about Y. The second function does that for each door.

**`game_draw_item`**, **`game_draw_items`**

Draws the gear model at a gear's position, turned by 60 degrees for every second the game has run, so it spins. The second function does that for each gear that is not yet taken.

**`game_draw_exit`**

`open` is 1 when every gear is taken. The tint is green if open and red if not. The exit model is drawn at `EXIT_SPOT` with that tint.

**`game_draw_rotor`**, **`game_draw_drone`**, **`game_draw_drones`**

`game_draw_rotor` works out one motor's place from the drone's position and the two signs `sx` and `sz`, and draws a rotor there, turned by the drone's `spin`. `game_draw_drone` draws the body, then loops four times to draw the four rotors. `game_draw_drones` does that for each drone that is still `alive`. A destroyed drone is skipped here. That skip is why the drone vanishes on the very frame the blast appears.

**`game_draw_combat`** (CHANGED)

```c
    game_draw_drones(game);
```

From Week 27. Draw the living drones. They are solid.

```c
    blasts_draw(game->blasts);
```

**New.** Draw the burning blasts. They are see-through, so they come after the drones, and after the level, doors, gears and exit that `game_draw_world` drew before calling this function. This line is second for the reason Part 4 gave: there must already be something to blend with.

Without this line the blasts would still be spawned and still be counted down. The game would play the same. You would just never see one. An effect you cannot see is not an effect.

**The declaration of `game_draw_gun`**

One line that tells the compiler `game_draw_gun` exists, because `game_draw_viewmodel` calls it before its body appears further down.

**`game_draw_viewmodel`**

| Line | What it does |
| ---- | ------------ |
| `rlDrawRenderBatchActive();` | Send everything collected so far to the graphics card. This week that includes the blast spheres. |
| `rlColorMask(false, false, false, false);` | Stop any color from being written. |
| `rlClearScreenBuffers();` | Clear the screen buffers. With color held back, only the depth is wiped. |
| `rlColorMask(true, true, true, true);` | Let color be written again. |
| `game_draw_gun(game);` | Draw the gun, and the muzzle flash if its timer is running. |

Nothing here changed this week, but the first line matters more than it did last week. It is the moment the fire really reaches the screen, while the depth of the level is still there to test against.

**`game_draw_world`**

`BeginMode3D` starts the 3D view through the camera. Then the level, the doors, the gears, the exit, and the combat (drones, then blasts). Then the gun, unless the game is won. `EndMode3D` ends the 3D view. This is the order listed in Part 4.

**`game_hud_win`**

Measures the text `YOU WIN` at size 80 and draws it centered on the screen in green.

**`game_hud_play`**

Counts the gears taken and the drones alive, and draws them as one line of white text, then the controls hint in grey under it. Destroy a drone and the `Drones:` number drops by one on the same frame the fire appears.

**`game_hud_end`**

If the game is won, draw the win message. If not, draw the playing text.

**`game_crosshair`**

Finds the middle of the screen, then draws four short lines and a dot around it in near-white.

**`game_gun_place`**, **`game_gun_pos`**, **`game_gun_flash`**, **`game_draw_gun`**

From the weeks of the shotgun. `game_gun_place` builds the gun's rotation from the forward, right and up directions and stores it in the model's `transform`. `game_gun_pos` hangs the gun forward, right and down from the eye, and pulls it back a little while `cooldown` is running: the recoil. `game_gun_flash` draws the two small spheres of the muzzle flash. `game_draw_gun` calls the first two, draws the gun, and draws the flash while `muzzle` is above zero.

Look once more at that last test: `if (game->weapon.muzzle > 0.0f)`. It is `blasts_draw`'s test, on a different timer. Same pattern.

**`game_hud`**

Draws the crosshair unless the game is won, then the text.

**`game_draw`**

Builds the camera from the player. `BeginDrawing` starts the frame. `ClearBackground` wipes it to (8, 10, 14), a very dark blue-grey. That is the color a blast would blend with if it were drawn too early. Then the 3D world, then the HUD. `EndDrawing` shows the frame.

**`game_dt`** and **`game_frame`**

`game_dt` gives the seconds since the last frame, held to `FRAME_MAX` at most (Week 25). `game_frame` updates with that as `dt`, then draws. This `dt` is the number that reaches `blasts_update`.

**`game_start`**

Open the window, load the level, load the sounds, load the models, reset. `game_reset` is last, and it now clears the pool.

**`game_run`**

Run frames until the window is closed or Esc is pressed.

**`game_drop_models`**, **`game_stop`**

Unload the six models, the sounds and the level, then close the window. There is nothing to unload for the blasts. The pool was never loaded and never asked for. It goes away with the `Game` variable when `main` ends.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 28 game: step into the engine folder for the
 *       assets, open the game, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 28 game: shoot a drone, watch it burst.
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

Only two comment lines changed from Week 27.

| Line | What it does |
| ---- | ------------ |
| `#include "game.h"` | The one include. It brings in `raylib.h` and every module. |
| `Game game;` | The one variable that holds the whole game, **including the eight blasts**. It is not set to anything here. That is why `game_reset` must clear the pool. |
| `ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));` | Make `../engine`, measured from the folder that holds the program, the working directory. The relative paths `assets/...` and `shaders/...` are then found there. |
| `game_start(&game);` | Open, load, reset. |
| `game_run(&game);` | Run frames until the window closes. |
| `game_stop(&game);` | Unload and close. |
| `return 0;` | Tell the system all went well. |

---

## Part 7: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the game with fire blasts.
#
# BRIEF:
# make        builds blast, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := blast

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week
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
| `PROGRAM := blast` | The name of the program to build. |
| `CC := cc` | The compiler to use: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | Use the C17 standard, turn on every warning, and look for headers such as `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs. The `\` at the end of the first line joins it to the next. |
| `SOURCES := main.c game.c ... weapon.c effects.c` | Every C file of the week. `effects.c` is the new one, at the end. Leave it out and the linker cannot find `blast_spawn`, `blasts_draw`, `blasts_init` or `blasts_update`, and no program is made. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `blast`. |
| `$(PROGRAM): $(SOURCES)` | `blast` depends on the eleven C files. If any is newer than `blast`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the rule's target, `blast`. This line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not names of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the game with fire blasts.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, blast.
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

# Every C file of the game as it stands this week
SOURCES="main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o blast
echo "Built: blast"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./blast
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="..."` | The same list as in the `Makefile`, with `effects.c` at the end. |
| `FRAMEWORKS="..."` | The same frameworks, on one line. |
| `cc -std=c17 ... -o blast` | The same compile-and-link command, written out in full. |
| `echo "Built: blast"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./blast; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 8: Build and Run It

From the `WEEK028` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o blast
```

Now run it:

```
./blast
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** the program prints a log as it loads. Last week's log named seven sound files and six prop models. This week adds fire. What new file do you expect to see loaded?

None. Here are the lines that say a file was loaded, in order, from a real run. The start of the folder path is different on every Mac, so it is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../WEEK028/../engine
INFO: FILEIO: [shaders/level.vs] Text file loaded successfully
INFO: FILEIO: [shaders/level.fs] Text file loaded successfully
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

| Line | What it proves |
| ---- | -------------- |
| `Working Directory: .../WEEK028/../engine` | The `ChangeDirectory` line in `main.c` ran first. |
| `[assets/sounds/explosion.wav]` | The boom is loaded. It is the seventh sound. |
| Six `.glb` lines after the sounds | The six prop models. |
| No line for a blast | The fire has no model, no texture and no file. It is made of numbers at the moment it is drawn. |

Now play:

1. You start in room A. Two drones are ahead of you, left and right, and they are already coming.
2. Put the crosshair on one and **click**. The drone is gone. In its place is an orange ball that swells and fades in about half a second. You hear the shot and the boom together.
3. Look at the top left. `Drones: 8` is now `Drones: 7`.
4. Click again at once. Nothing happens: the gun is cooling down. It is ready again at the moment the fire has gone.
5. Shoot the second drone from close up. The fire fills much more of the screen and you can see the room through it.
6. Click at the floor by your feet. You hear the shot and see the flash at the muzzle, but there is no fire and no boom. `game_kill_drone` was not called.

> **Watch out:** nothing in this week's program can hurt you. The drones fly up to you and hover. Health and losing arrive in Week 29.

---

## Part 9: Watch It Run

The first four pictures show **one blast**, from just before the shot to just before the end. They were taken from this week's own program, not from the finished game. To get them, a copy of the program was run with a hidden window. It turned the player to face the nearest drone, fired on a chosen frame, stepped every frame by exactly 1/60 s so the timing is known, and saved the picture on chosen frames. The drone was 4.5 m away. The numbers under each figure are the ones that copy printed for that same frame.

![Room A seen from the start: a red drone with four rotors hovers ahead beside a stack of crates, with the shotgun at the bottom right.](img/WEEK028-FIG01.png)

**Figure 1.** One frame before the shot. Look for:

- The drone, straight ahead at the center of the screen, beside the stack of wooden crates. It has a red body and four rotors.
- The text at the top left: `Pieces: 0 / 3   Drones: 8`.
- The shotgun at the bottom right, and the gold gear on its pedestal in front of the steel door on the right.

![The same view one frame later: a solid orange ball where the drone was, and a flash, pale in the middle with an orange glow, at the end of the shotgun.](img/WEEK028-FIG02.png)

**Figure 2.** Frame 0: the frame of the shot. `life` = 0.55, `p` = 0, radius 0.35 m, alpha 255 out of 255. Look for:

- The drone is gone, in a single frame. `game_draw_drones` skipped it because `alive` is 0.
- A solid orange ball sits exactly where the drone was, with the crosshair in the middle of it. You cannot see the wall through it: alpha is 1.
- The ball is one flat orange. There is no shading, because `DrawSphere` uses no lighting. The core is there, but the solid shell hides it.
- The text now reads `Drones: 7`.
- At the end of the gun there is a second, smaller round light: a pale core in a see-through orange glow, partly behind the barrel. That is last week's muzzle flash.
- The gun has moved compared with Figure 1. That is last week's recoil, driven by `cooldown`.

![The ball is now a much larger, see-through orange disc with a paler core in its middle; the wall and its dark trim show through.](img/WEEK028-FIG03.png)

**Figure 3.** Frame 17: just past half way. `life` = 0.2667, `p` = 0.5152, radius 0.8652 m, alpha 123 out of 255. Look for:

- The disc is about two and a half times as wide as in Figure 2. The radius went from 0.35 m to 0.87 m.
- A paler, yellower core sits in the middle, inside the orange ring.
- You can see through it. The dark band along the wall runs straight across behind the fire, and the edge of the crate stack shows through its left side.
- The lower half of the disc looks darker than the upper half. The fire itself is not darker there. The **wall behind it** is darker down there, and blending mixes the two. The pixel sums in Part 4 were measured from this picture.
- The muzzle flash is gone. Its timer is only 0.06 s long.
- The gear on the right has turned since Figure 2.

![The disc is now very large and so faint that it is only a slight warm tint on the wall, a little stronger in the middle.](img/WEEK028-FIG04.png)

**Figure 4.** Frame 30: almost over. `life` = 0.05, `p` = 0.9091, radius 1.2591 m, alpha 23 out of 255. Look for:

- You have to look for it. There is a large, faint, warm circle on the wall around the crosshair, wider than the whole stack of crates, with the fainter edge of the core inside it.
- It is at nearly its largest size and nearly invisible. Three frames later it is not drawn at all, and you cannot tell which frame that was. That is what "grow and fade together" buys you.
- The drone is gone and the count still reads `Drones: 7`.

The next two pictures are **experiments**. Each was made by changing a scratch copy of the code in one small way. They are not what the game looks like.

![The same half-way moment, but the disc is one even orange with no paler core.](img/WEEK028-FIG05.png)

**Figure 5.** An experiment: the same frame as Figure 3, with the two `DrawSphere` lines of `blast_draw` **swapped**, so the orange shell is drawn first. Look for:

- One even orange disc. The core has vanished.
- Why: the shell is drawn first and writes its distance down. The core is farther away, fails the depth test, and is never drawn. Compare Figure 3.

![The same half-way moment, but the disc is a dark brown ring around a lighter brown middle, and nothing behind it can be seen.](img/WEEK028-FIG06.png)

**Figure 6.** An experiment: the same frame as Figure 3, with the blasts drawn and sent to the graphics card **before** the level. Look for:

- The ring is a flat, dark brown. It measures (127, 73, 22), which is the orange blended with the near-black background, as worked out in Part 4. The middle is lighter, (189, 128, 48): core over background, then shell over that.
- You cannot see the wall through it at all. The wall was drawn afterwards, behind the sphere, and failed the depth test there.
- The alpha is the same 123 as in Figure 3. A see-through thing drawn too early does not look see-through. This one picture is the reason for the rule "solid first, see-through after".

![The finished game: an orange ball of fire with a paler core in the middle of a room, with a wooden crate stack on the left, a sliding door and a gear piece on the right, the shotgun below, and the counts, red bar and score at the top left.](img/WEEK028-FIG07.png)

**Figure 7.** The **finished game** at the end of the book, not this week's program. Look for:

- A blast a few meters away: an orange ball with a paler core, where a drone was a moment ago.
- The line where the wall's dark rail shows faintly through the lower part of the ball. The ball is see-through.
- `Drones: 7` at the top left. There were eight before the shot.
- The red bar and `Score: 100`. Those are next week's work. Your screen this week has the two lines of text and nothing else on top of the 3D view, apart from the crosshair.

---

## Your Turn

**1. Easy: a longer burn.** In `effects.h`, change `BLAST_LIFE` from `0.55f` to `2.0f`. Rebuild and shoot a drone. What changed about the size the fire reaches? What changed about how fast it grows? Put it back when you are done.

**2. Easy: a bigger bang.** In `blast_draw`, change `p * 1.0f` to `p * 3.0f`. Predict the radius at the end of the blast's life before you run it. Stand close to a drone and shoot.

**3. Medium: a brighter core.** In your copy of `effects.c`, give the shell only half the alpha: `(1.0f - p) * 0.5f`. Leave the core as it is. Before you run it, work out with the blending formula what color the middle of the fire has on frame 0. Then shoot a drone and compare.

**4. Medium: count the fires.** Add a function `blasts_burning` to `effects.h` and `effects.c` that returns how many blasts have a `life` above zero. In `game_hud_play`, show it as a third value on the first line: `Fire: N`. Play for a while. What is the largest number you ever see, and why?

**5. Medium: fill the pool.** In `weapon.h`, change `WEAPON_COOLDOWN` from `0.55f` to `0.1f`, and in `effects.h` change `BLAST_LIFE` to `3.0f`. Now you can fire faster than the fire fades. With exercise 4 in place, watch the count. Then change `BLAST_MAX` to `2` and destroy three drones quickly. What happens to the third fire? What happens to the third boom?

**6. Hard: ease the growth.** Make the fire burst out fast and then slow down, the way the door did in Week 20. In `blast_draw`, after `p` is worked out, add a line that makes an eased value `e = 1.0f - (1.0f - p) * (1.0f - p)` and use `e` in place of `p` for the **radius only**. Fill in a table of `e` and the radius for `p` = 0, 0.25, 0.5, 0.75 and 1. Then run it.

**7. Game: a puff on a miss.** Give the pool a second use. When a shot destroys no drone, spawn a blast 3 m in front of the player along the aim, so a miss leaves a puff in the air. You will need `Vector3Add` and `Vector3Scale`, and no function may be longer than eight lines. Does the puff need its own boom?

---

## Review

1. What is an effect, and how is it different from a door or a drone?
2. A `Blast` has only `pos` and `life`. Where do its size and its transparency come from?
3. What is an object pool, and what four things does this week's code do to one?
4. Give two reasons a game avoids calling `malloc` inside its loop.
5. How does a slot in the blast pool show that it is free?
6. All eight slots are busy and `blast_spawn` is called. What exactly happens?
7. At `life` = 0.11, what are `p`, the radius, and the alpha?
8. Write the alpha blending formula. What is the result when alpha is 0, and when it is 1?
9. Why are see-through things drawn after solid things?
10. `blast_draw` draws the pale core before the orange shell. What would you see if the two lines were swapped, and why?

The answers are at the end of the book.

---

## Key Takeaways

1. An effect only shows that something happened. It changes no rule of the game, so it needs no collision and very little state.
2. A blast is a position and a countdown. Its size and its transparency are worked out from the countdown when it is drawn.
3. An object pool is a fixed array of slots that are reused for ever. Nothing is asked for and nothing is handed back while the game runs.
4. Let one field do two jobs when it can: `life` is both the timer and the "busy" flag.
5. Decide what a full pool does, and write it down. This one drops the new blast, silently.
6. Normalize a timer to the range 0 to 1 first. After that, "start + progress × growth" gives any size, and "1 - progress" gives a fade.
7. Grow and fade together, and nobody sees the effect end.
8. Blending is `new × alpha + old × (1 - alpha)`. It needs something old to blend with.
9. The depth buffer does not know about alpha. Draw solid things first and see-through things after, the farther one first.
10. Set a timer, subtract `dt` every frame, test against zero. The cooldown, the muzzle flash and the blast are the same three steps.
11. Look at what your program really draws. The picture, not the code, is the result.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Alpha** | The fourth number of a color: how solid it is, from 0 (invisible) to 255, or 0.0 to 1.0 in sums. |
| **Alpha blending** | Mixing a new color with the color already at a pixel: new × alpha + old × (1 - alpha). |
| **Billboard** | A flat picture in a 3D world that always turns to face the camera. |
| **Depth buffer** | A grid that stores, for every pixel, how far away the thing drawn there is. |
| **Depth test** | The check that lets a pixel be colored only if the new thing is nearer than what is already there. |
| **Effect** | Something shown or played for a moment only so you can tell that a thing happened. |
| **Event** | A thing that happens at one moment in the game, such as a drone being destroyed. |
| **First fit** | Taking the first free slot found when searching from the start. |
| **Linear** | Changing by the same amount each step, so its graph is a straight line. |
| **Memory leak** | Memory a program asked for and never handed back. |
| **Normalizing** | Changing a value into the range 0 to 1. |
| **Object pool** | A fixed array of ready-made slots that are borrowed, used and reused, in place of asking for new memory. |
| **Pool** | A fixed set of things that are borrowed and returned. |
| **Progress** | How far through its life something is, from 0 at the start to 1 at the end. |
| **Render batch** | raylib's list of simple shapes waiting to be sent to the graphics card together. |
| **Slot** | One place in a pool's array. |
| **Sphere** | A 3D ball; here drawn in one flat color with `DrawSphere`. |
| **World space** | The coordinates of the level itself, shared by walls, doors, drones and blasts. |

---

Next: [Week 28a — Every Line and Every Step in LLDB](WEEK028a.md).
