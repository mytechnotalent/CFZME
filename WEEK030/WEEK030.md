# Week 30: The Whole Machine: A Guided Tour of the Finished Engine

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

- Draw the **module map** of the finished game: all 11 `.c` files and which headers each one includes
- Name every field of the one `Game` struct and say which module fills it
- Follow the **life of the program** from `main` to `game_stop` as a call tree, and place all 47 functions of `game.c` on it
- Read `game.h`, `game.c` and `main.c` from the first line to the last and say what each line is for
- Trace one frame from start to end with real numbers taken in LLDB
- Draw the **asset pipeline**: which script makes which file, and where the textures and sounds come from
- Explain why the house rules (8-line functions, the `.h`/`.c` split, `module_action` names) paid off, with real counts
- Play the level from the first room to **YOU WIN**, and list honestly what the engine cannot do yet

This week belongs to **Chapter 30: The whole engine** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 29

Last week you added the last three things a game needs: a way to get hurt, a way to keep score, and a way to lose.

- `health` is a `float` in the `Game` struct. It starts at `HEALTH_MAX`, which is 100.
- `game_hurt` takes `HURT_RATE * dt` away from `health` on every frame that a drone is touching you. `HURT_RATE` is 22, so a touching drone costs 22 health a second.
- When `health` reaches 0, `game_hurt` sets `lost` to 1. From then on `game_update` does nothing and the HUD shows **GAME OVER**.
- `score` goes up by `DRONE_SCORE` (100) in `game_kill_drone` each time you destroy a drone.
- `game_hud_status` draws the health bar, 2 pixels wide for every point of health, and the score beside it.
- `game_cheat` watches for the keys G, O and D pressed in that order. Then it sets `god` to 1 and `game_hurt` stops taking health.

```
   +------------------ the top-left corner of the screen -------------------+
   |  Pieces: 0 / 3   Drones: 8                    <-- game_hud_play        |
   |  Mouse aim, WASD move, click to shoot, ...    <-- game_hud_play        |
   |  [##########----------]  Score: 100  GOD      <-- game_hud_status      |
   +------------------------------------------------------------------------+
```

With that, the code in your Week 29 folder is the same as the code in `engine/`. The game is finished. This week you add nothing to it. You step back and look at the whole machine.

---

## Part 1: Stepping Back

### What is different about this week?

Every week so far ended with a new program. This week has **no new program**. The code of the week is the finished game itself, and it lives where it has always lived: in the `engine` folder.

| Thing | Where it is |
| ----- | ----------- |
| The finished game's C code | `engine/*.c` and `engine/*.h` (11 `.c` files, 10 `.h` files) |
| The models, lightmap and sounds | `engine/assets/` |
| The shader | `engine/shaders/level.vs` and `engine/shaders/level.fs` |
| The scripts that made the assets | `engine/build_level.py`, `engine/build_props.py`, `engine/build_sounds.py` |
| This week's folder, `WEEK030/` | This notebook, the companion, the slides, the figures, a `Makefile` and a `build.sh` that build the engine next door, and one small tool, `module_map.py` |

You do not copy the engine into `WEEK030`. You build it and run it in `engine`.

### What is architecture?

The **architecture** of a program is the plan of its big parts: what the parts are, what each one is responsible for, and which part is allowed to talk to which. It is the view from far enough away that you cannot see single lines any more.

A house has an architecture too. You do not need to see every nail to say "the kitchen is next to the dining room and the bedrooms are upstairs". In the same way you should be able to say, without opening a file: "the doors are in `door.c`, they use `box.c` to be solid, and `game.c` is the only file that knows about all of it."

### Why look at the whole now?

For twenty weeks you looked at one new piece at a time. That is the right way to learn, but it hides something. You have never seen the finished shape all at once. This week answers four questions that only the whole can answer:

1. **Where does a thing live?** If a door misbehaves, which file do you open?
2. **Who calls whom?** When you press the mouse button, which functions run, and in what order?
3. **What does a frame cost?** Where does the time go, sixty times a second?
4. **What can this engine not do?** Where are its edges, so you know where to build next?

> **Look deeper:** a program small enough to hold in your head all at once is a rare and useful thing. The finished engine is 2,277 lines. You are about to hold all of it.

---

## Part 2: The Module Map

### What is a module?

A **module** is one job, kept in one pair of files: a `.h` file that says what the module offers, and a `.c` file that does the work. You have been writing modules since Week 3. The engine has ten of them, plus `main.c`, which has no header because nothing calls into it.

### Count them with a tool

Do not take the map on trust. This week's folder holds a small Python script, `module_map.py`, that reads the real source files and prints the facts. (Its full listing is in Part 9.) From the `WEEK030` folder:

```
python3 module_map.py
```

> **Stop and predict:** which module do you expect to be the biggest, and which one do you expect to include the most headers?

Here is its real output:

```
module      .c   .h  funcs  static  longest  includes
box         69   42      4       2        8  -
door       130   90     10       4        6  box.h
drone      192  108     12       7        8  door.h world.h
effects     56   57      5       1        6  -
game       674   75     47      44        8  door.h drone.h effects.h item.h player.h sfx.h weapon.h world.h
item        59   52      4       1        5  -
main        25    0      1       0        5  game.h
player      90   80      8       2        8  -
sfx         35   41      2       0        8  -
weapon      46   54      5       1        2  -
world      254   65     15       8        8  box.h
```

Read one row. `door` has a `.c` file of 130 lines and a `.h` file of 90 lines. `door.c` defines 10 functions, 4 of them `static` (private to the file). The longest function body is 6 lines. And the module includes one of the engine's own headers: `box.h`.

Now read the row for `game`. It is 674 lines, 47 functions, and it includes **eight** headers. Every other module includes two at most. That one row is the architecture in a single line: `game` is the hub, and everything else is a spoke.

### Who includes whom?

An arrow in the diagram below means "includes the header of". The diagram is drawn from the `includes` column above, and that column comes from the real `#include` lines.

```
                               +----------+
                               |  main.c  |
                               +----+-----+
                                    |
                                    v
  +----------------------------------------------------------------------+
  |                                game.c                                |
  |    the hub: owns the Game struct, runs the loop, draws the frame     |
  +---+--------+--------+--------+--------+--------+--------+--------+---+
      |        |        |        |        |        |        |        |
      v        v        v        v        v        v        v        v
  +------+ +------+ +------+ +-------+ +-----+ +-------+ +------+ +-------+
  |player| | item | |weapon| |effects| | sfx | | drone | | door | | world |
  +------+ +------+ +------+ +-------+ +-----+ +-+---+-+ +-+--+-+ +-+---+-+
                                                 |   |     ^  |     ^   |
                                                 |   +-----+  |     |   |
                                                 +------------|-----+   |
                                                              v         v
                                                            +-------------+
                                                            |     box     |
                                                            +-------------+
```

| Module | Includes these engine headers | Why |
| ------ | ----------------------------- | --- |
| `main` | `game.h` | It only starts, runs and stops the game. |
| `game` | `door.h` `drone.h` `effects.h` `item.h` `player.h` `sfx.h` `weapon.h` `world.h` | It holds one of everything and calls them all. |
| `drone` | `door.h` `world.h` | A drone is kept out of walls (`world_collide`) and out of shut doors (`doors_collide`), and a shot is stopped by both (`world_blocks`, `doors_block`). |
| `door` | `box.h` | A shut door is a `Box` handed to `box_push`. |
| `world` | `box.h` | Every wall and crate is a `Box` handed to `box_push`. |
| `box`, `player`, `item`, `weapon`, `effects`, `sfx` | none | Each one stands alone. |

### What are the layers?

Sort the modules by how many arrows you must follow to reach the bottom, and three **layers** appear. A layer is a group of modules at the same height. A module may call **down** into a lower layer. It never calls **up**.

```
   +---------------------------------------------------------------------+
   |  TOP      main.c, game.c            knows everything, is known by   |
   |                                     nothing                         |
   +---------------------------------------------------------------------+
   |  MIDDLE   drone                     uses door and world             |
   |           door, world               use box                         |
   +---------------------------------------------------------------------+
   |  BOTTOM   box, player, item,        know nothing about each other,  |
   |           weapon, effects, sfx      or about the game               |
   +---------------------------------------------------------------------+
```

Look for what is **missing** from the diagram:

- No lower module includes `game.h`. `door.c` has never heard of the `Game` struct.
- No two modules include each other. There is no circle anywhere.
- `player.c` does not include `world.h`. The player does not know there are walls. `game_move` walks the player and **then** asks the world to push them out.

That last point is the whole style of the engine. The small modules are simple because they know so little. All the knowledge of how the pieces fit together is in one place, `game.c`.

> **Try it:** `weapon.c` includes no header at all except its own, not even `raylib.h`. Open `engine/weapon.h` and see why: its struct is two `float`s and its functions take and return only `float`s and `int`s. You could lift `weapon.c` out of this game and drop it into any C program.

### The system headers

The second block of the tool's output shows the headers that are **not** the engine's own:

```
system and library headers
  box      math.h raylib.h
  door     math.h raylib.h raymath.h
  drone    raylib.h raymath.h
  effects  raylib.h
  game     raylib.h raymath.h rlgl.h
  item     raylib.h raymath.h
  main     -
  player   math.h raylib.h raymath.h
  sfx      raylib.h
  weapon   -
  world    raylib.h
```

| Header | What it gives | Used by |
| ------ | ------------- | ------- |
| `raylib.h` | Windows, drawing, models, sound, input, and the `Vector3` type | 8 of the 11 files |
| `raymath.h` | Vector arithmetic: `Vector3Distance`, `Vector3Add`, `Vector3CrossProduct` | `door`, `drone`, `game`, `item`, `player` |
| `math.h` | The C library's `sinf`, `cosf`, `fminf` | `box`, `door`, `player` |
| `rlgl.h` | raylib's lower layer, for clearing only the depth before the gun is drawn | `game` only |

`main` shows `-` because `main.c` includes only `game.h`, and `weapon` shows `-` because it needs nothing from outside C itself.

---

## Part 3: One Struct Owns Everything

### What does "owns" mean?

To **own** a piece of data is to be the one place where it is stored and the one place responsible for it. In this engine there are no loose game variables scattered across files. Everything the running game needs to remember is a field of one struct, `Game`, and there is exactly one `Game` variable in the whole program: the one called `game` in `main`.

```
   main()
   +---------------------------------------------------------------+
   |  Game game;     <-- the only one. 1,904 bytes on the stack.   |
   |                                                               |
   |  game_start(&game);   every function gets its address,        |
   |  game_run(&game);     so every function works on the          |
   |  game_stop(&game);    same one                                |
   +---------------------------------------------------------------+
```

The 1,904 is real. In Week 30a you will ask LLDB for `sizeof(Game)` and see that number.

### `game.h`

Here is the whole header.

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
 * Created: 2026-12-30
 */

```

The file header that every `.c` and `.h` file in the book carries: who wrote it, the file's name, and one or two lines that say what the file is for.

```c
#ifndef GAME_H
#define GAME_H
```

The header guard, from Week 3. The first time the compiler meets this file, `GAME_H` is not defined, so it reads on and defines it. If the file is included a second time, `GAME_H` is already defined and everything down to the `#endif` on the last line is skipped. Without the guard, a second include would define `struct Game` twice, which is an error.

```c
#include <raylib.h>
```

The struct below holds `Model` fields, and `Model` is a raylib type. A header must include whatever its own types need.

```c
#include "door.h"
#include "drone.h"
#include "effects.h"
#include "item.h"
#include "player.h"
#include "sfx.h"
#include "weapon.h"
```

Seven of the engine's own headers, in alphabetical order. Each one is here because the struct holds a value of a type that header defines: `Door`, `Drone`, `Blast` (from `effects.h`), `Item`, `Player`, `Sfx` and `Weapon`. Notice that `world.h` is **not** here. The `Game` struct holds no world type, so the header does not need it. `game.c` includes `world.h` itself, because only the function bodies call the world.

```c
/** The health the player starts with and tops out at. */
#define HEALTH_MAX 100
```

The one constant the header shares. It is in the header and not in `game.c` because it describes the meaning of the `health` field just below it.

```c
/** @brief Everything the running game holds. */
typedef struct Game {
```

The start of the struct. `typedef` lets you write `Game` instead of `struct Game` everywhere.

Now the 23 fields. They fall into five groups.

**Group 1: the things in the level**

```c
    Player player;            // Where the player is and the way they face.
    Door doors[DOOR_MAX];     // The sliding doors in the doorways.
    int door_count;           // How many doors are in use.
    Item items[ITEM_MAX];     // The inventory pieces to gather.
    int item_count;           // How many pieces are in use.
    Drone drones[DRONE_MAX];  // The hunter drones chasing the player.
    int drone_count;          // How many drones are in use.
```

| Field | Type | Taught | What it holds |
| ----- | ---- | ------ | ------------- |
| `player` | `Player` | Week 12 | A position, a yaw and a pitch. |
| `doors` | array of 8 `Door` | Week 20 | Room for eight doors. |
| `door_count` | `int` | Week 20 | How many of the eight are in use: 4. |
| `items` | array of 8 `Item` | Week 21 | Room for eight pieces. |
| `item_count` | `int` | Week 21 | How many are in use: 3. |
| `drones` | array of 8 `Drone` | Week 25 | Room for eight drones. |
| `drone_count` | `int` | Week 25 | How many are in use: 8. |

Each array comes with a count. This is the **array and count** pattern you have used since Week 7: the array is as big as it could ever need to be, and the count says how much of it is real. The count is not a `#define`, because each module's `_init` function works it out from its own table.

**Group 2: the gun and the fire**

```c
    Weapon weapon;            // The shotgun's fire and flash timers.
    Blast blasts[BLAST_MAX];  // The fire blasts from destroyed drones.
```

`weapon` is two countdown timers (Week 27). `blasts` is the **pool** of eight fire blasts from Week 28. A pool has no count: a blast whose `life` is zero or less is simply free.

**Group 3: the models**

```c
    Model door_model;         // The textured sliding blast-door leaf.
    Model item_model;         // The textured inventory gear.
    Model exit_model;         // The textured exit pillar, tinted by state.
    Model drone;              // The textured hunter-drone body.
    Model rotor;              // The textured rotor, drawn on each motor.
    Model gun;                // The textured first-person shotgun.
```

Six models, one for each of the six prop files in `engine/assets/`. There are four doors but one `door_model`, eight drones but one `drone`, and thirty-two rotors but one `rotor`. A model is loaded once and drawn as many times as needed.

> **Watch out:** three of the names end in `_model` and three do not. `door_model` cannot be called `door`, because a nearby loop variable and a function parameter are already called `door`. The drone, rotor and gun models came later and took the short names. It works, but it is a small unevenness. If you were starting again you would pick one style.

**Group 4: the sounds**

```c
    Sfx sfx;                  // The sound effects.
```

One struct that holds all seven sounds (Week 23).

**Group 5: the state of play**

```c
    int won;                  // One once the exit has been reached.
    int lost;                 // One once the player's health runs out.
    float health;             // The player's health, from HEALTH_MAX down.
    int score;                // Points earned for destroying drones.
    int god;                  // One once the GOD cheat makes the player safe.
    int cheat_len;            // How many letters of "GOD" have been typed.
    float step_walked;        // Distance walked since the last footstep sound.
} Game;
```

| Field | Type | Taught | What it holds |
| ----- | ---- | ------ | ------------- |
| `won` | `int` | Week 22 | 0 while playing, 1 after the exit is used with every piece. |
| `lost` | `int` | Week 29 | 0 while playing, 1 once health reaches 0. |
| `health` | `float` | Week 29 | From 100 down to 0. A `float`, because it drains a little each frame. |
| `score` | `int` | Week 29 | 100 for each drone destroyed. |
| `god` | `int` | Week 29 | 1 once the cheat is on. |
| `cheat_len` | `int` | Week 29 | How far through G, O, D the player has got: 0, 1 or 2. |
| `step_walked` | `float` | Week 23 | Meters walked since the last footstep sound. |

`won` and `lost` are two **flags**. A flag is a variable that is only ever 0 or 1 and answers one yes-or-no question.

### Who fills each field?

```
   +--------------------------- Game ---------------------------+
   |  player ................ player_init                       |
   |  doors, door_count ..... doors_init                        |
   |  items, item_count ..... items_init                        |   game_reset
   |  drones, drone_count ... drones_init                       |   fills all
   |  weapon ................ weapon_init                       |   of these
   |  blasts ................ blasts_init                       |
   |  won, lost, health, score, god, cheat_len, step_walked ... |
   |                          game_reset_state                  |
   +------------------------------------------------------------+
   |  door_model, item_model, exit_model, drone, rotor, gun ... |   game_make_models
   +------------------------------------------------------------+
   |  sfx ................... sfx_load                          |   game_start
   +------------------------------------------------------------+
```

Every field is filled by exactly one function, and all of them run inside `game_start`. That matters because of this line in `main`:

```c
    Game game;
```

A local variable in C starts with whatever bytes happened to be in that memory. `Game game;` does **not** set anything to zero. So `game_start` must fill every one of the 23 fields before the first frame reads them, and it does.

```c
void game_start(Game *game);
void game_run(Game *game);
void game_stop(Game *game);
```

The three public functions, each with its Doxygen comment in the real file. This is the whole **interface** of the module: the part other files may use. 47 functions live in `game.c`, and only these three can be called from outside.

```c
#endif /* GAME_H */
```

The end of the header guard.

---

## Part 4: The Life of the Program

### What is a call tree?

A **call tree** is a drawing of which function calls which. The function at the top is the first to run. Each function's children are the functions it calls, in the order it calls them. Read it from top to bottom and you are reading the program in the order it runs.

Here is the call tree of the whole game. Every one of the 47 functions of `game.c` is on it, and so is `main`. A name with a file in brackets is a function in another module. The number is the week that taught it.

```
main                                                                  Wk 10
|
+- game_start ............ open, load, reset                          Wk 10
|  +- game_open_window ... the window, 60 FPS, grab the mouse         Wk 10
|  +- world_load [world] . the shader, the level, the lightmap        Wk 18
|  +- sfx_load [sfx] ..... the audio device and seven sounds          Wk 23
|  +- game_make_models ... load the six prop models                   Wk 20
|  |  +- game_prop_model . load one model, give it the shader         Wk 20
|  |     +- world_mute_metal [world] . say which parts are bare metal  Wk 19
|  |     +- game_crisp ... sharpen every texture of a model           Wk 20
|  |        +- game_crisp_tex . sharpen one texture                   Wk 20
|  +- game_reset ......... put everything back to the start           Wk 10
|     +- player_init, doors_init, items_init,
|     |  drones_init, weapon_init, blasts_init [their modules]
|     +- game_reset_state  flags, health, score, cheat, footsteps     Wk 22
|
+- game_run .............. loop until the window closes               Wk 10
|  +- game_frame ......... ONE FRAME: update, then draw               Wk 10
|     |
|     +- game_dt ......... seconds since last frame, at most 0.05      Wk 25
|     +- game_update ..... change the numbers                         Wk 10
|     |  +- game_cheat ... watch for G, O, D                          Wk 29
|     |  +- game_move .... turn, walk, collide, slide the doors       Wk 12
|     |  |  +- game_footsteps . a step sound each 1.8 m               Wk 23
|     |  +- game_use ..... E: toggle a door, or else try the exit     Wk 20
|     |  |  +- game_try_exit .. win, or buzz "locked"                 Wk 22
|     |  +- game_pickups . collect a piece you stand on               Wk 21
|     |  +- game_combat .. gun timers, drones, blasts, hurt, fire     Wk 25
|     |     +- game_hurt . drain health while a drone touches         Wk 29
|     |     +- game_fire . left click: shoot                          Wk 27
|     |        +- game_kill_drone . blast, boom, 100 points           Wk 28
|     |
|     +- game_draw ....... show the numbers                           Wk 10
|        +- game_draw_world ... everything in 3D                      Wk 11
|        |  +- world_draw [world] . the level                         Wk 18
|        |  +- game_draw_doors .... each door                         Wk 20
|        |  |  +- game_draw_door .. one sliding slab                  Wk 20
|        |  +- game_draw_items .... each piece not yet taken          Wk 21
|        |  |  +- game_draw_item .. one spinning gear                 Wk 21
|        |  +- game_draw_exit ..... the pillar, red or green          Wk 22
|        |  +- game_draw_combat ... drones, then blasts               Wk 28
|        |  |  +- game_draw_drones  each living drone                 Wk 25
|        |  |  |  +- game_draw_drone . one body                       Wk 25
|        |  |  |     +- game_draw_rotor . one of its four rotors      Wk 25
|        |  |  +- blasts_draw [effects]                               Wk 28
|        |  +- game_draw_viewmodel  the gun, over a cleared depth     Wk 26
|        |     +- game_draw_gun ... place it, draw it, flash          Wk 26
|        |        +- game_gun_pos .... where to hang it               Wk 26
|        |        +- game_gun_place .. which way to turn it           Wk 26
|        |        +- game_gun_flash .. the muzzle flash               Wk 27
|        +- game_hud ........... everything flat, on top              Wk 10
|           +- game_hud_status . health bar, score, GOD tag           Wk 29
|           +- game_crosshair .. the cross in the middle              Wk 12
|           +- game_hud_end .... pick the right message               Wk 22
|              +- game_hud_win .. YOU WIN                             Wk 22
|              +- game_hud_lost . GAME OVER                           Wk 29
|              +- game_hud_play . pieces, drones, the controls hint   Wk 21
|
+- game_stop ............. give everything back                       Wk 10
   +- game_drop_models ... unload the six models                      Wk 20
   +- sfx_unload [sfx], world_unload [world]
```

Several functions grew over more than one week. The number given is the week the function first did the job it has now.

### The three acts

The tree has three big branches under `main`, and a program's life has three acts to match.

| Act | Function | How often it runs | What it does |
| --- | -------- | ----------------- | ------------ |
| 1. Begin | `game_start` | Once | Opens the window, loads every file, fills every field of `Game`. |
| 2. Loop | `game_run` | Once, but `game_frame` inside it runs about 60 times a second | Each frame: change the numbers, then draw them. |
| 3. End | `game_stop` | Once | Gives back everything that was loaded and closes the window. |

### Update, then draw

The middle of the tree has two halves, and they never mix.

```
   +------------------------------ game_frame ------------------------------+
   |                                                                        |
   |   game_update                          game_draw                       |
   |   +----------------------------+       +----------------------------+  |
   |   | READS the keyboard, mouse  |       | READS the Game struct      |  |
   |   | and the clock              |  -->  |                            |  |
   |   | WRITES the Game struct     |       | WRITES the screen          |  |
   |   | never draws                |       | never changes the game     |  |
   |   +----------------------------+       +----------------------------+  |
   +------------------------------------------------------------------------+
```

This split is why the game can freeze cleanly when you win. `game_update` returns early, so nothing changes any more. `game_draw` still runs, so the last moment stays on the screen with **YOU WIN** on top of it.

> **Look deeper:** there is one place where the draw half does touch the `Game` struct. `game_gun_place` writes the gun model's `transform` just before drawing it. That is a drawing detail stored in a convenient place, not a change to the state of play. The rule to keep is the spirit of it: nothing in `game_draw` decides what happens in the game.

---

## Part 5: `game.c` From the First Line to the Last

This is the capstone read-through. You wrote this file a few functions at a time over twenty weeks. Now read it once, whole, in order. It is long, and that is right: it is the file that ties the entire game together.

Here is the complete file, exactly as it is in `engine/game.c`.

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

The walk below goes from the top of the file to the bottom. Each function is named in bold, in the order it appears above. No line is skipped.

**The file header and the includes**

```c
#include "game.h"

#include "world.h"

#include <raymath.h>
#include <rlgl.h>
```

The file's own header comes first, as always. Including it first proves that `game.h` can stand on its own: if it forgot an include of its own, this line would fail to compile. `game.h` brings in `raylib.h` and the seven module headers. `world.h` is added here because the function bodies call `world_load`, `world_draw` and the rest. `raymath.h` gives the vector functions. `rlgl.h` is raylib's lower layer; one function near the middle of the file needs it to clear the depth before the gun is drawn.

**The six constants**

```c
static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };
```

Where the exit pillar stands: the center of room C, 1.5 m up, which is the middle of the pillar's height. `static` keeps the name private to this file. `const` means nothing may change it. It is a `const` variable and not a `#define` because it is a struct value with three parts.

```c
#define FRAME_MAX 0.05f
```

The longest step of time one frame may move the game, in seconds. A frame can take far longer than a sixtieth of a second: the first one drawn does, because every texture is sent to the graphics card then. Without a limit, everything that moves would jump as far as it could travel in all that time, far enough to jump clean past a wall or a crate. `game_dt`, near the bottom of the file, applies the limit.

```c
#define EXIT_RANGE 2.6f
#define STEP_STRIDE 1.8f
#define HURT_RATE 22.0f
#define DRONE_SCORE 100
```

| Constant | Value | Meaning | Used in |
| -------- | ----- | ------- | ------- |
| `FRAME_MAX` | 0.05 s | The longest `dt` one frame may be. | `game_dt` |
| `EXIT_RANGE` | 2.6 m | How near you must be to use the exit. The same reach as a door. | `game_try_exit` |
| `STEP_STRIDE` | 1.8 m | How far you walk between two footstep sounds. | `game_footsteps` |
| `HURT_RATE` | 22 a second | How fast a touching drone drains health. 100 / 22 is about 4.5 seconds from full to dead. | `game_hurt` |
| `DRONE_SCORE` | 100 | The points for one drone. | `game_kill_drone` |

These are the **tuning numbers** of the game: the values you change to make it harder, easier, louder or quieter. They sit together at the top so you never have to hunt for them.

**`game_open_window`**

| Line | What it does |
| ---- | ------------ |
| `SetConfigFlags(FLAG_MSAA_4X_HINT);` | Asks for smoothed edges. It must come before the window opens, because it changes how the window is made. |
| `InitWindow(1600, 900, "C From Zero - Final Game");` | Opens a window 1600 pixels wide and 900 tall with that title. Nothing can be loaded or drawn before this line. |
| `SetTargetFPS(60);` | Asks raylib to hold 60 frames a second, so `dt` is close to 1/60 of a second. |
| `DisableCursor();` | Hides the mouse pointer and keeps it inside the window, so moving the mouse can turn the player for ever without hitting the screen's edge. |

**`game_crisp_tex`**

```c
    if (t->id == 0) return;
    GenTextureMipmaps(t);
    SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);
```

`t` is a pointer to one texture. An `id` of 0 means the slot is empty, so the function leaves at once. `GenTextureMipmaps` makes a chain of smaller copies of the picture, each half the size of the one before, for use when the surface is far away. `SetTextureFilter` picks the best way of blending between them when a surface is seen at a slant. Without these two lines the floor tiles would sparkle and crawl in the distance.

**`game_crisp`**

```c
    for (int i = 0; i < model.materialCount; i++) {
        for (int m = 0; m < 12; m++)
            game_crisp_tex(&model.materials[i].maps[m].texture);
    }
```

A model has several materials. Every raylib material has 12 texture slots (colour, normal, roughness and so on). The outer loop walks the materials, the inner loop walks the 12 slots, and each slot's texture is passed by address to `game_crisp_tex`, which skips the empty ones.

**`game_prop_model`**

| Line | What it does |
| ---- | ------------ |
| `Model model = LoadModel(path);` | Reads one `.glb` file from disk: its meshes, its materials and the textures packed inside it. |
| `game_crisp(model);` | Sharpens every texture it brought. |
| `for (int i = 0; i < model.materialCount; i++)` | For each material of the model... |
| `world_mute_metal(model);` | Gives every material that says "not metal" a black metalness picture, so the shader does not treat it as metal. It must run before the next step, because it asks which materials still have no metalness picture of their own. |
| `model.materials[i].shader = world_textured_shader();` | ...replace raylib's plain shader with the level's shader, so the prop is lit by the same four lamps as the room around it. |
| `return model;` | Hands the finished model back to the caller. |

This one function is the reason the six lines of the next function can be so short.

**`game_make_models`**

```c
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
    game->exit_model = game_prop_model("assets/exit.glb");
    game->drone = game_prop_model("assets/drone.glb");
    game->rotor = game_prop_model("assets/rotor.glb");
    game->gun = game_prop_model("assets/gun.glb");
```

Six files, six models, six fields of the `Game` struct. Each path is **relative**: it has no leading `/`, so it is looked up from the folder the program was started in. That is why you run the engine from inside the `engine` folder.

**`game_reset_state`**

```c
    game->won = 0;
    game->lost = 0;
    game->health = (float)HEALTH_MAX;
    game->score = 0;
    game->god = 0;
    game->cheat_len = 0;
    game->step_walked = 0.0f;
```

Seven fields, seven lines. Not won, not lost, full health, no score, no cheat, no letters of the cheat typed, no distance walked. `(float)HEALTH_MAX` is a **cast**: it turns the `int` 100 into the `float` 100.0 so the types on both sides of `=` match. This function exists only because `game_reset` would otherwise be 13 lines long, and the house rule is 8.

**`game_reset`**

```c
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
    drones_init(game->drones, &game->drone_count);
    weapon_init(&game->weapon);
    blasts_init(game->blasts);
    game_reset_state(game);
```

One line for each module that has state, in the order the fields appear in the struct. Look at the shapes of the arguments, because they tell you what each callee needs:

| Call | It is given | Because |
| ---- | ----------- | ------- |
| `player_init(&game->player)` | The address of one struct | It fills one `Player`. |
| `doors_init(game->doors, &game->door_count)` | An array, and the address of its count | It fills the array **and** reports how many it placed. |
| `blasts_init(game->blasts)` | An array only | A pool has no count; it always clears all 8 slots. |

An array's name already stands for the address of its first element, so `game->doors` needs no `&`. A single `int` does need one.

**`game_footsteps`**

```c
    game->step_walked += moved;
    if (game->step_walked < STEP_STRIDE) return;
    game->step_walked = 0.0f;
    PlaySound(game->sfx.step);
```

`moved` is how far the player went this frame. It is added to a running total. Until the total reaches 1.8 m the function leaves. When it does, the total goes back to 0 and one footstep plays. Because the total only grows when the player really moved, standing still is silent, and so is walking into a wall.

**`game_move`**

| Line | What it does |
| ---- | ------------ |
| `Vector3 was = game->player.position;` | Remembers where the player was before anything moved. |
| `player_turn(&game->player, dt);` | Turns the player with the mouse and the arrow keys. |
| `player_walk(&game->player, dt);` | Moves the player with W, A, S and D. The player may now be inside a wall. |
| `world_collide(&game->player.position, PLAYER_RADIUS);` | Pushes the player out of all 31 solid boxes of the level. |
| `doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);` | Pushes the player out of every door that is less than half open. |
| `doors_update(game->doors, game->door_count, dt);` | Slides every door one step toward its target. |
| `game_footsteps(game, Vector3Distance(was, game->player.position));` | Measures how far the player really got, **after** the walls pushed back, and counts it toward the next footstep. |

The order is the lesson: move first, correct second, measure last.

**`game_try_exit`**

```c
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
```

Too far from the pillar: nothing happens, and no sound plays.

```c
    if (items_taken(game->items, game->item_count) < game->item_count) {
        PlaySound(game->sfx.locked);
        return;
    }
```

Close enough, but fewer pieces taken than there are pieces. Play the "locked" buzz and leave.

```c
    game->won = 1;
    PlaySound(game->sfx.win);
```

Close enough with every piece. Set the `won` flag and play the fanfare. This is the only line in the whole program that sets `won`.

**`game_use`**

```c
    if (!IsKeyPressed(KEY_E)) return;
    if (door_toggle_near(game->doors, game->door_count, game->player.position)) {
        PlaySound(game->sfx.door);
        return;
    }
    game_try_exit(game);
```

`IsKeyPressed` is true only on the one frame when the key goes down. If E was not pressed, leave. If a door was in reach, `door_toggle_near` flips it and returns 1, the door sound plays, and the function leaves. Only if **no** door was in reach does the E key go on to try the exit. One key, two jobs, with a clear rule about which comes first.

**`game_pickups`**

```c
    if (items_collect(game->items, game->item_count, game->player.position)) {
        PlaySound(game->sfx.pickup);
    }
```

There is no key for picking up. Every frame, `items_collect` checks whether the player is within 1.4 m of a piece that is not yet taken. If so it marks the piece taken and returns 1, and the chime plays.

**`game_kill_drone`**

```c
    blast_spawn(game->blasts, game->drones[i].pos);
    PlaySound(game->sfx.explosion);
    game->score += DRONE_SCORE;
```

Three things happen when a drone dies: a fire blast appears where it was, the boom plays, and the score goes up by 100. The drone's `alive` field is **not** set here. `drones_shoot` already set it to 0 when it chose this drone. `game.c` adds the three effects that the drone module knows nothing about: a blast, a sound and a score.

**`game_fire`**

```c
    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
```

Two reasons to do nothing: the left button did not go down this frame, **or** the gun is still cooling. `||` means "or".

```c
    weapon_shoot(&game->weapon);
    PlaySound(game->sfx.shotgun);
```

Start the gun's two timers (0.55 s until it can fire again, 0.06 s of muzzle flash) and play the shot.

```c
    Vector3 aim = player_forward(&game->player);
    int hit = drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,
                           game->player.position, aim);
    if (hit >= 0) game_kill_drone(game, hit);
```

`aim` is the direction the player is looking. `drones_shoot` returns the index of the nearest drone inside the aim cone that no wall or shut door hides, or -1. The doors are handed over so that it can ask which of them are shut. If the index is 0 or more, that drone gets its blast, its boom and its points. A miss still fired the gun and still made the noise.

**`game_hurt`**

| Line | What it does |
| ---- | ------------ |
| `if (game->god) return;` | With the cheat on, nothing can hurt you. |
| `if (drones_touch(...) < 0) return;` | `drones_touch` returns the index of a touching drone, or -1. No drone touching: leave. |
| `game->health -= HURT_RATE * dt;` | Take away 22 health for each second, scaled by the length of this frame. At 60 frames a second that is about 0.37 a frame. |
| `if (game->health > 0.0f) return;` | Still alive: leave. |
| `game->health = 0.0f;` | Health went to zero or below. Pin it at exactly 0 so the bar is never drawn with a negative width. |
| `game->lost = 1;` | Set the `lost` flag. This is the only line in the program that sets it. |

Four `return` lines in a row is the **guard clause** style: test for each reason to stop, one per line, and leave early. What is left at the bottom is the real work, with no nesting.

**`game_cheat`**

```c
    const int keys[3] = { KEY_G, KEY_O, KEY_D };
    if (!IsKeyPressed(keys[game->cheat_len])) return;
```

`keys` is the cheat spelled as three key codes. `cheat_len` says how many have been typed so far, so `keys[game->cheat_len]` is the **next** key the cheat is waiting for. If that key was not pressed this frame, leave.

```c
    game->cheat_len++;
    if (game->cheat_len < 3) return;
    game->god = 1;
    game->cheat_len = 0;
```

The right key was pressed, so count it. If fewer than 3 have been typed, leave and wait for the next. Otherwise switch god mode on and set the count back to 0. Setting it back matters: without that line, the next frame would read `keys[3]`, one place past the end of the array.

**`game_combat`**

```c
    weapon_tick(&game->weapon, dt);
    drones_update(game->drones, game->drone_count, game->doors, game->door_count,
                  game->player.position, dt);
    blasts_update(game->blasts, dt);
    game_hurt(game, dt);
    game_fire(game);
```

Everything to do with fighting, in order: count the gun's timers down, fly every drone toward the player and keep it out of walls and shut doors, age the fire blasts, drain health if a drone is touching, and fire if the button was clicked. `drones_update` is the only call in the file that passes one module's data (the doors) into another module (the drones).

**`game_update`**

```c
    game_cheat(game);
    if (game->won || game->lost) return;
    game_move(game, dt);
    game_use(game);
    game_pickups(game);
    game_combat(game, dt);
```

The whole update half of a frame in six lines. The second line is the freeze: once the game is won or lost, the four lines below it never run again. `game_cheat` is above the freeze, so the cheat is still watched after the game ends, though by then it can change nothing you can see.

**`game_draw_door`**

```c
    float angle = door.along_x ? 0.0f : 90.0f;
    DrawModelEx(game->door_model, door_slab_pos(door), (Vector3){ 0, 1, 0 }, angle,
                (Vector3){ 1, 1, 1 }, WHITE);
```

The door model is built with its width along X. A door in a wall that runs along Z is turned a quarter turn. `DrawModelEx` takes the model, the position (`door_slab_pos` adds the slide), the axis to turn about (Y, the upright one), the angle in degrees, the scale (full size) and the tint (`WHITE` means no change).

**`game_draw_doors`**

```c
    for (int i = 0; i < game->door_count; i++) {
        game_draw_door(game, game->doors[i]);
    }
```

Draw each of the four doors. One model, four draws.

**`game_draw_item`**

```c
    DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 1, 0 },
                (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);
```

The same call as for a door, with a different angle. `GetTime()` is the number of seconds since the window opened. Times 60, it is an angle that grows by 60 degrees every second, so the gear makes one full turn every 6 seconds. No field stores the gear's angle. It is worked out from the clock each time it is needed.

**`game_draw_items`**

```c
    for (int i = 0; i < game->item_count; i++) {
        if (!game->items[i].taken) game_draw_item(game, game->items[i]);
    }
```

Draw every piece that has not been taken. A taken piece is never removed from the array. It is simply not drawn and not collected again.

**`game_draw_exit`**

```c
    int open = items_taken(game->items, game->item_count) >= game->item_count;
    Color color = open ? (Color){ 60, 255, 150, 255 } : (Color){ 255, 70, 60, 255 };
    DrawModelEx(game->exit_model, EXIT_SPOT, (Vector3){ 0, 1, 0 }, 0.0f,
                (Vector3){ 1, 1, 1 }, color);
```

`open` is 1 when every piece has been taken. The colour is green if so and red if not. The last argument of `DrawModelEx` is the tint: every pixel of the model is multiplied by it. So one grey steel pillar becomes a red pillar or a green one with no second model and no second texture.

**`game_draw_rotor`**

```c
    Vector3 at = { drone.pos.x + sx * DRONE_MOTOR_OFF, drone.pos.y + DRONE_ROTOR_Y,
                   drone.pos.z + sz * DRONE_MOTOR_OFF };
```

`sx` and `sz` are each +1 or -1. They pick one of the drone's four corners. `at` is that corner's motor: 0.4375 m out along X, 0.4375 m out along Z, and a little above the drone's center.

```c
    DrawModelEx(game->rotor, at, (Vector3){ 0, 1, 0 }, drone.spin * sx * sz,
                (Vector3){ 1, 1, 1 }, WHITE);
```

The rotor is drawn there, turned by the drone's `spin` angle. The angle is multiplied by `sx * sz`, which is +1 on two corners and -1 on the other two. So neighbouring rotors turn in opposite directions, as they do on a real quadcopter.

**`game_draw_drone`**

```c
    DrawModelEx(game->drone, drone.pos, (Vector3){ 0, 1, 0 }, 0.0f, (Vector3){ 1, 1, 1 }, WHITE);
    for (int i = 0; i < 4; i++)
        game_draw_rotor(game, drone, (i & 1) ? 1.0f : -1.0f, (i & 2) ? 1.0f : -1.0f);
```

Draw the body, then four rotors. The loop counts 0, 1, 2, 3. `&` is the **bitwise AND** from Week 9. `i & 1` tests the lowest bit of `i` and `i & 2` tests the next bit:

| `i` | In binary | `i & 1` | `sx` | `i & 2` | `sz` |
| --- | --------- | ------- | ---- | ------- | ---- |
| 0 | 00 | 0 | -1 | 0 | -1 |
| 1 | 01 | 1 | +1 | 0 | -1 |
| 2 | 10 | 0 | -1 | 2 | +1 |
| 3 | 11 | 1 | +1 | 2 | +1 |

Four values of `i` give all four combinations of signs: the four corners.

**`game_draw_drones`**

```c
    for (int i = 0; i < game->drone_count; i++) {
        if (game->drones[i].alive) game_draw_drone(game, game->drones[i]);
    }
```

Draw every drone that is still alive. Like a taken piece, a dead drone stays in the array and is skipped.

**`game_draw_combat`**

```c
    game_draw_drones(game);
    blasts_draw(game->blasts);
```

The drones, then the fire. The blasts are see-through, and a see-through thing must be drawn **after** whatever is behind it, so the fire comes last.

**The forward declaration**

```c
/** Hang the textured shotgun off the camera; defined below. */
static void game_draw_gun(Game *game);
```

This line ends in a semicolon and has no body. It is a **forward declaration**: it tells the compiler that a function with this name and shape exists further down the file. The next function calls `game_draw_gun`, but `game_draw_gun` is defined later, after its three helpers. C reads a file from top to bottom and must know a function's shape before it sees a call to it. This is the only forward declaration in the engine.

**`game_draw_viewmodel`**

| Line | What it does |
| ---- | ------------ |
| `rlDrawRenderBatchActive();` | Sends everything raylib has queued so far to the graphics card, so the scene is finished before anything changes. |
| `rlColorMask(false, false, false, false);` | Tells the card to write no colour: not red, green, blue or alpha. |
| `rlClearScreenBuffers();` | Clears the screen. With colour switched off, only the **depth** is cleared. The picture stays. |
| `rlColorMask(true, true, true, true);` | Switches colour writing back on. |
| `game_draw_gun(game);` | Draws the gun. |

The **depth test** is the check that hides a pixel when something nearer is already drawn there, and the **depth buffer** is where the card remembers how near each pixel is. After the clear it remembers nothing about the room, so no wall can hide any part of the gun. The test itself stays on, so the near parts of the gun still hide its far parts. A **viewmodel** is the model of the thing in the player's hands. Without this function, the barrel would poke into the wall whenever you stood close to one.

**`game_draw_world`**

| Line | What it does |
| ---- | ------------ |
| `BeginMode3D(camera);` | Everything from here to `EndMode3D` is drawn in 3D, as seen through the camera. |
| `world_draw(camera);` | The level: floor, walls, ceiling, crates. One model, lit by the lightmap. |
| `game_draw_doors(game);` | The four doors. |
| `game_draw_items(game);` | The pieces not yet taken. |
| `game_draw_exit(game);` | The exit pillar. |
| `game_draw_combat(game);` | The drones, then the fire blasts. |
| `if (!game->won && !game->lost) game_draw_viewmodel(game);` | The gun, but only while the game is still being played. |
| `EndMode3D();` | Back to flat, 2D drawing. |

The order runs from solid to see-through to "always on top". At 8 lines, this is one of the seven functions in the engine that sit exactly at the limit.

**`game_hud_win`**

```c
    const char *text = "YOU WIN";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80,
             (Color){ 46, 255, 138, 255 });
```

`MeasureText` says how many pixels wide the text will be at size 80. To center something, start it at half of (the screen's width less its own width). The text is 80 pixels tall, so starting 40 pixels above the middle centers it up and down too. The colour is a bright green.

**`game_hud_play`**

```c
    int have = items_taken(game->items, game->item_count);
    int left = drones_alive(game->drones, game->drone_count);
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
```

Two counts are worked out fresh each frame: pieces taken and drones alive. `TextFormat` works like `printf` but hands the text back instead of printing it. The first `DrawText` puts the counts at (20, 20) in size 24. The second puts the controls hint just below, smaller and grey. Neither count is stored in the `Game` struct. They are counted from the arrays each time, so they can never be out of step with them.

**`game_hud_status`**

| Line | What it draws |
| ---- | ------------- |
| `DrawRectangle(20, 86, 204, 20, (Color){ 40, 40, 40, 255 });` | The dark background of the health bar: 204 wide and 20 tall. |
| `DrawRectangle(22, 88, (int)(2.0f * game->health), 16, (Color){ 220, 70, 60, 255 });` | The red bar, 2 pixels inside the background on every side. Its width is 2 pixels for each point of health: 200 at full health, 0 at none. |
| `DrawText(TextFormat("Score: %d", game->score), 240, 84, 22, RAYWHITE);` | The score, to the right of the bar. |
| `if (game->god) DrawText("GOD", 404, 84, 22, (Color){ 255, 220, 60, 255 });` | A yellow tag, only while god mode is on. |

**`game_hud_lost`**

```c
    const char *text = "GAME OVER";
    int width = MeasureText(text, 80);
    DrawText(text, (GetScreenWidth() - width) / 2, GetScreenHeight() / 2 - 40, 80, (Color){ 220, 70, 60, 255 });
```

The same three steps as `game_hud_win`, with different words and the red of the health bar.

**`game_hud_end`**

```c
    if (game->won) game_hud_win();
    if (game->lost) game_hud_lost();
    if (!game->won && !game->lost) game_hud_play(game);
```

Three states, three lines. Won: the win message. Lost: the game-over message. Neither: the playing HUD. `&&` means "and", so the third line reads "not won **and** not lost".

**`game_crosshair`**

```c
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
    Color c = (Color){ 240, 240, 240, 230 };
```

`cx` and `cy` are the exact center of the screen. `c` is a near-white that is slightly see-through: the fourth number, 230 out of 255, is how solid it is.

```c
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
```

Four short lines (left, right, up, down), each running from 13 pixels out to 5 pixels out, and a 2-pixel dot in the middle. The gap between 5 and the dot keeps the very center clear so you can see what you are aiming at.

**`game_gun_place`**

```c
    Vector3 r = Vector3Normalize(Vector3CrossProduct(f, (Vector3){ 0, 1, 0 }));
    Vector3 u = Vector3CrossProduct(r, f);
```

`f` is the direction the camera looks: "forward". The **cross product** of two directions is a third direction at right angles to both. Forward crossed with straight-up gives the camera's "right", `r`. It is **normalized** (scaled to a length of exactly 1), because the cross product of two directions that are not at right angles comes out short. Right crossed with forward gives the camera's own "up", `u`, which tilts as you look up and down.

```c
    float s = 0.85f;
    Matrix m = { r.x * s, u.x * s, -f.x * s, p.x, r.y * s, u.y * s, -f.y * s, p.y,
                 r.z * s, u.z * s, -f.z * s, p.z, 0.0f, 0.0f, 0.0f, 1.0f };
    gun->transform = m;
```

`s` shrinks the gun to 85% of its modelled size. A `Matrix` is a grid of 16 numbers that turns, scales and moves a model all at once. Read its four columns: the gun's X axis becomes `r`, its Y axis becomes `u`, its Z axis becomes `-f`, and it is moved to the point `p`. The gun was modelled in Blender with its barrel pointing along -Z, so sending Z to `-f` points the barrel along `f`: forward. The last line stores the matrix in the model, and the next draw uses it.

**`game_gun_pos`**

| Line | What it does |
| ---- | ------------ |
| `Camera3D cam = player_camera(&game->player);` | The camera, for its position: the player's eye. |
| `Vector3 r = ...;` and `Vector3 u = ...;` | The same right and up as in `game_gun_place`. |
| `float reach = 0.42f - game->weapon.cooldown * 0.06f;` | How far in front of the eye to hold the gun. Just after a shot `cooldown` is 0.55, so the gun is pulled back about 3 cm. As the timer runs down it slides forward again. That is the kick. |
| `Vector3 p = Vector3Add(cam.position, Vector3Scale(f, reach));` | Start at the eye and go `reach` meters forward. |
| `p = Vector3Add(p, Vector3Scale(r, 0.16f));` | Then 16 cm to the right. |
| `return Vector3Add(p, Vector3Scale(u, -0.22f));` | Then 22 cm down, and hand the point back. |

Forward, right, down: the place where a right-handed player would hold a gun.

**`game_gun_flash`**

```c
    // The core first: the see-through glow drawn after it blends over it.
    DrawSphere(tip, 0.05f, (Color){ 255, 245, 200, 255 });
    DrawSphere(tip, 0.09f, (Color){ 255, 180, 60, 150 });
```

Two balls at the end of the barrel: a solid pale yellow one 5 cm in radius, then an orange one 9 cm in radius whose fourth number, 150 out of 255, makes it see-through. The order matters. The depth test is on, so a ball drawn inside another is only seen if it is drawn first and the one around it lets light through. The result is a hot core in an orange glow.

**`game_draw_gun`**

| Line | What it does |
| ---- | ------------ |
| `Vector3 f = player_forward(&game->player);` | The direction the player looks. |
| `Vector3 p = game_gun_pos(game, f);` | Where to hang the gun. |
| `game_gun_place(&game->gun, f, p);` | Turn and place the model with a matrix. |
| `DrawModel(game->gun, (Vector3){ 0, 0, 0 }, 1.0f, WHITE);` | Draw it. The position is zero and the scale is 1 because the matrix already holds both. |
| `if (game->weapon.muzzle > 0.0f) game_gun_flash(Vector3Add(p, Vector3Scale(f, 0.74f)));` | While the flash timer is running, draw the flash 0.74 m further forward: the end of the barrel. |

**`game_hud`**

```c
    game_hud_status(game);
    if (!game->won && !game->lost) game_crosshair();
    game_hud_end(game);
```

The health bar and score are always drawn, even on the win and game-over screens. The crosshair is drawn only while playing. Then the right message or the playing HUD.

**`game_draw`**

| Line | What it does |
| ---- | ------------ |
| `Camera3D camera = player_camera(&game->player);` | Build this frame's camera from where the player is and which way they face. |
| `BeginDrawing();` | Start a new frame. |
| `ClearBackground((Color){ 8, 10, 14, 255 });` | Wipe the last frame away to a very dark blue-grey. |
| `game_draw_world(game, camera);` | Everything in 3D. |
| `game_hud(game);` | Everything flat, on top. |
| `EndDrawing();` | Show the finished frame, and wait if needed so the game holds 60 frames a second. |

**`game_dt`**

```c
    float dt = GetFrameTime();
    return dt > FRAME_MAX ? FRAME_MAX : dt;
```

`GetFrameTime()` is the number of seconds the last frame took. `?:` is the choose-one operator: if `dt` is more than `FRAME_MAX` the answer is `FRAME_MAX`, otherwise it is `dt` itself. So a very slow frame moves the game by 0.05 seconds and no more, and the game falls a little behind the clock for that one frame.

**`game_frame`**

```c
    game_update(game, game_dt());
    game_draw(game);
```

One frame, two lines. The value from `game_dt` is the `dt` that is handed down through `game_update` to every function that moves something.

**`game_start`**

```c
    game_open_window();
    world_load();
    sfx_load(&game->sfx);
    game_make_models(game);
    game_reset(game);
```

The order is forced:

```
   game_open_window     nothing can be loaded until a window exists
          |
          v
      world_load        creates the shader
          |
          v
   game_make_models     every prop borrows that shader
```

`sfx_load` could go anywhere after the window. `game_reset` comes last by habit; it touches no files.

**`game_run`**

```c
    while (!WindowShouldClose()) {
        game_frame(game);
    }
```

The game loop from Week 10. `WindowShouldClose` becomes true when you press Esc or close the window. Until then, run frame after frame. A whole play session happens inside these three lines.

**`game_drop_models`**

```c
    UnloadModel(game->door_model);
    ...
    UnloadModel(game->gun);
```

Six `UnloadModel` calls, one for each `game_prop_model` call in `game_make_models`, in the same order. Every load has its unload.

**`game_stop`**

```c
    game_drop_models(game);
    sfx_unload(&game->sfx);
    world_unload();
    CloseWindow();
```

`game_start` in reverse: the models, the sounds, the level, and the window last of all, because unloading needs a window just as loading did.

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

One include. `main` needs the `Game` type and the three public functions, and `game.h` has all four.

```c
int main(void)
{
    Game game;
```

`main` is where every C program starts. `Game game;` makes the one variable that holds the whole game. It is a local variable, so it lives on the stack for as long as `main` runs, which is the whole life of the program.

```c
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

The three acts, then 0 to tell the shell that all went well. `&game` is the address of the struct, so all three functions work on the same one.

This `main` has one line fewer than the `main` you wrote in your week folders. Yours began with `ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));` so that a program in `WEEK029` could find the files in `engine`. The engine's own `main` does not need that line, because the engine is already in the `engine` folder.

> **Watch out:** it also means the engine finds its files only when it is started **from** the `engine` folder. The paths in the code, such as `assets/level.glb`, are relative. `./build.sh run` takes care of that for you, because the script's first step is to `cd` into its own folder.

---

## Part 6: The Other Modules, One Table Each

The other nine modules were each printed in full in the week that taught them. They are not printed again. Here is one table for each: every function, what it does, and where it was taught. A name in **bold** is public (declared in the header). The others are `static` helpers.

### `box` (Week 19): a rectangle on the floor

| Function | Purpose |
| -------- | ------- |
| `box_resolve` | Move a point to the nearer edge of a grown box. |
| `box_clip` | Cut a line down to the part between one box's two sides. |
| **`box_crosses`** | 1 if a line from one point to another passes through a box. |
| **`box_push`** | Grow a box by a radius; if the point is inside, push it out. |

### `player` (Week 12): where you are and which way you face

| Function | Purpose |
| -------- | ------- |
| `player_step` | Move the player a distance along a flat direction. |
| **`player_init`** | Put the player at (0, 1.7, 0), facing -Z, looking level. |
| **`player_forward`** | The direction the player looks, including up and down. |
| **`player_right`** | The flat direction to the player's right. |
| `player_clamp` | Keep the up-and-down look within 1.3 radians of level. |
| **`player_turn`** | Turn with the mouse and the arrow keys. |
| **`player_walk`** | Move with W, A, S and D at 4 m a second. |
| **`player_camera`** | Build a raylib camera at the player's eye. |

### `world` (Weeks 18 and 19): the level, its shader and its walls

| Function | Purpose |
| -------- | ------- |
| `world_light` | Give the shader the four room lamps. |
| `world_load_level_shader` | Load the shader and connect its texture slots. |
| `world_crisp` | Sharpen every texture of the level. |
| `world_load_black` | Make a small black picture, once. |
| **`world_mute_metal`** | Give every non-metal material that black picture as its metalness. |
| `world_load_model` | Load `level.glb` and give it the shader. |
| `world_load_lightmap` | Load `lightmap.png` and hand it to every material. |
| **`world_load`** | Do the three loads above, in order. |
| **`world_unload`** | Give back the model, the lightmap and the shader. |
| **`world_collide`** | Push a point out of all 31 solid boxes. |
| **`world_blocks`** | 1 if one of the walls crosses the line between two points. |
| `world_set_view` | Tell the shader where the eye is, for highlights. |
| `world_set_baked` | Tell the shader whether the next draw uses the lightmap. |
| **`world_draw`** | Draw the level with the lightmap on, then turn it off for the props. |
| **`world_textured_shader`** | Hand the shader to `game.c` for the props. |

### `door` (Week 20): four sliding doors

| Function | Purpose |
| -------- | ------- |
| `door_box` | The floor box a shut door fills. |
| `door_weigh` | Note one door as nearest so far, if it is closer. |
| `door_nearest` | Find the nearest door within 2.6 m. |
| `door_step` | Slide one door a fraction of the way to its target. |
| **`doors_init`** | Copy the four starting doors into the game. |
| **`door_toggle_near`** | Flip the target of the nearest door in reach. |
| **`doors_update`** | Step every door. |
| **`doors_collide`** | Push a point out of every door less than half open. |
| **`doors_block`** | 1 if a door less than half open crosses the line between two points. |
| **`door_slab_pos`** | Where to draw one door's slab right now. |

### `item` (Week 21): three pieces to collect

| Function | Purpose |
| -------- | ------- |
| `item_grab` | Take one piece if it is untaken and within 1.4 m. |
| **`items_init`** | Copy the three starting pieces into the game. |
| **`items_collect`** | Try every piece; return 1 if one was just taken. |
| **`items_taken`** | Count the pieces taken so far. |

### `sfx` (Week 23): seven sounds

| Function | Purpose |
| -------- | ------- |
| **`sfx_load`** | Open the audio device and load the seven `.wav` files. |
| **`sfx_unload`** | Unload the seven sounds and close the audio device. |

### `drone` (Week 25, shooting in Week 27, touching in Week 29): eight hunters

| Function | Purpose |
| -------- | ------- |
| `drone_clear` | Test whether a short step along a way is free of walls and crates. |
| `drone_heading` | Pick the way to fly: at the player, or sideways while that way is blocked. |
| `drone_chase` | Fly one drone a step that way until it is 1.5 m from the player, and bob it up and down. |
| `drone_notice` | If something pushed the drone straight back, start it sliding round. |
| `drone_fly` | One drone's frame: chase, push out of walls and doors, notice, spin. |
| `drone_in_cone` | Test whether a drone is within 16 m and inside the aim cone. |
| `drone_in_sight` | Test that a drone is alive, in the cone and not behind a wall or shut door. |
| **`drones_init`** | Place the eight drones, two in each room. |
| **`drones_update`** | Call `drone_fly` for every living drone. |
| **`drones_touch`** | The index of a living drone within 1.75 m of the player, or -1. |
| **`drones_shoot`** | Kill the nearest drone the shot can reach and return its index, or -1. |
| **`drones_alive`** | Count the drones still flying. |

### `weapon` (Week 27): two timers

| Function | Purpose |
| -------- | ------- |
| `weapon_lower` | Count one timer down, never below zero. |
| **`weapon_init`** | Set both timers to zero. |
| **`weapon_tick`** | Count both timers down by `dt`. |
| **`weapon_ready`** | 1 if the cooldown has run out. |
| **`weapon_shoot`** | Start the cooldown (0.55 s) and the flash (0.06 s). |

### `effects` (Week 28): a pool of fire blasts

| Function | Purpose |
| -------- | ------- |
| `blast_draw` | Draw one blast as two fading, growing spheres, the yellow core first. |
| **`blasts_init`** | Mark all eight slots free. |
| **`blast_spawn`** | Start a blast in the first free slot. |
| **`blasts_update`** | Age every burning blast by `dt`. |
| **`blasts_draw`** | Draw every blast still burning. |

Count the bold names: 2 + 6 + 7 + 6 + 3 + 2 + 5 + 4 + 4 = 39. Add the 3 public functions of `game` and `main` itself, and that is 43 functions that are not `static`. The other 69 are private helpers. Most of the engine is hidden from most of the engine.

---

## Part 7: One Frame, Traced End to End

### Setting the scene

Reading code tells you what **can** happen. A trace tells you what **did** happen. A **trace** is a record of one real run: which functions ran, and what the numbers were.

The numbers below are real. They were read with LLDB from a debug copy of the engine whose window is hidden (Week 30a shows every command). A hidden window gets no keys and no mouse, so the scene was set up from the debugger, the same way you would set it up with your hands:

1. The player was moved to (0, 1.7, -4.6): standing in room A, just in front of the door to room B.
2. `door_toggle_near` was called once, as if E had been pressed. It returned 1, and door 2's `target` became 1.
3. The game was left to run. The two drones of room A flew at the player. LLDB stopped the program on the first frame in which `health` changed.

That frame is the one traced here.

```
   top view of room A on the traced frame (not to scale)

                door 2, sliding open (open = 0.983)
        =============|          |=================    z = -6.25

                D0            P            D1         P  z = -4.6, D  z = -4.80
                                                      P = player, D = drone
                          +---------+
                          | pedestal|                 z = -3
                          +---------+
                x=-1.70       x=0       x=1.70
```

### The update half

| Step | Function | What it read | What it did | Value after |
| ---- | -------- | ------------ | ----------- | ----------- |
| 1 | `game_frame` | `game_dt()` | Passed `dt` down | `dt` = 0.0169209577 s |
| 2 | `game_cheat` | No key pressed | Left on its second line | `cheat_len` = 0 |
| 3 | `game_update` | `won` = 0, `lost` = 0 | Carried on | |
| 4 | `game_move` | No keys, no mouse | Player did not move; 31 wall boxes and 4 doors tested; no push | position = (0, 1.7, -4.6) |
| 5 | `doors_update` | Door 2: `target` = 1 | Slid door 2 a step | `open` = 0.982859134 |
| 6 | `game_footsteps` | `moved` = 0 | Added 0 | `step_walked` = 0 |
| 7 | `game_use` | E not pressed | Left on its first line | |
| 8 | `game_pickups` | Piece 0 is 1.66 m away; the reach is 1.4 m | Took nothing | `items[0].taken` = 0 |
| 9 | `weapon_tick` | Both timers 0 | Stayed at 0 | `cooldown` = 0, `muzzle` = 0 |
| 10 | `drones_update` | Player position | `drone_fly` for each of 8 drones: chase, push out of walls and doors | drone 0 at (-1.705, 1.398, -4.798) |
| 11 | `game_hurt` | `god` = 0; `drones_touch` returned 0 | Drained health | `health`: 100 → 99.6277389 |
| 12 | `game_fire` | No click | Left on its first line | |

Check step 11 with a calculator. `HURT_RATE * dt` is 22 × 0.0169209577 = 0.372261. And 100 - 0.372261 = 99.627739. LLDB printed 99.6277389. A `float` holds about seven significant digits, which is what you see.

Now check the touch. Drone 0 is at (-1.705, 1.398, -4.798) and the player's eye is at (0, 1.7, -4.6).

| Along | Difference |
| ----- | ---------- |
| X | 1.705 m |
| Y | 0.302 m |
| Z | 0.198 m |

The distance is the square root of (1.705² + 0.302² + 0.198²), which is 1.743 m. `DRONE_TOUCH` is 1.75 m. The drone had just crossed the line by 7 millimeters, and that is exactly why this was the first frame to take health.

> **Look deeper:** the two drones started at (-3, 1.4, -5) and (3, 1.4, -5), mirror images across the room's center line, and they are still mirror images: -1.705 and +1.705, both at z = -4.798. The same code run on mirrored numbers gives mirrored results.

### The draw half

| Step | Function | What it drew |
| ---- | -------- | ------------ |
| 13 | `game_draw` | Built the camera at the player's eye; cleared the screen |
| 14 | `world_draw` | The level: 1 mesh |
| 15 | `game_draw_doors` | 4 doors of 3 meshes each; door 2 drawn 0.983 × 2.5 = 2.46 m along X, almost hidden in the wall |
| 16 | `game_draw_items` | 3 gears of 10 meshes each |
| 17 | `game_draw_exit` | The pillar, 7 meshes, tinted red (0 of 3 pieces) |
| 18 | `game_draw_drones` | 8 drones: a body of 30 meshes and 4 rotors of 2 meshes each |
| 19 | `blasts_draw` | Nothing: no blast was burning |
| 20 | `game_draw_viewmodel` | The gun, 7 meshes, over a cleared depth; no flash (`muzzle` = 0) |
| 21 | `game_hud_status` | A red bar (int)(2 × 99.628) = 199 pixels wide; "Score: 0" |
| 22 | `game_crosshair` | Four lines and a dot |
| 23 | `game_hud_play` | "Pieces: 0 / 3   Drones: 8" and the hint |
| 24 | `EndDrawing` | Showed the frame |

The mesh counts are the ones raylib prints when it loads each file (you will see that log in Part 10). One point of health was lost in the bar already: 199 pixels, not 200, because the cast to `int` cuts off the fraction.

Twenty-four steps, start to end, in about one sixtieth of a second. Then `game_run` goes round its loop and it all happens again.

---

## Part 8: The Asset Pipeline

### What is an asset? What is a pipeline?

An **asset** is a file the game loads that is not code: a model, a picture, a sound. A **pipeline** is the chain of steps that turns raw material into the files the game loads. The C code is only half of the project. The other half is three Python scripts in the `engine` folder that **make** the assets.

```
   RAW MATERIAL                 SCRIPT                      WHAT THE GAME LOADS
   (engine/textures)            (engine/)                   (engine/assets)

   +------------------+      +-----------------+      +-------------------------+
   | ambientCG        |      |                 | ---> | level.glb      24.1 MB  |
   | texture sets     | ---> | build_level.py  |      | lightmap.png   33.6 MB  |
   | (CC0)            |      | (in Blender)    | ---> |   4096 x 4096 pixels    |
   |                  |      +--------+--------+      +-------------------------+
   | colour           |               |
   | roughness        |               | prints the collision boxes
   | metalness        |               v
   | normal           |      world.c: WORLD_BOXES[]   (copied in by hand)
   |                  |
   |                  |      +-----------------+      +-------------------------+
   |                  | ---> | build_props.py  | ---> | drone.glb      14.0 MB  |
   +------------------+      | (in Blender,    |      | rotor.glb       5.9 MB  |
                             |  borrows from   |      | door.glb       10.5 MB  |
                             |  build_level)   |      | item.glb        6.0 MB  |
                             +-----------------+      | exit.glb        5.1 MB  |
                                                      | gun.glb         7.7 MB  |
                                                      +-------------------------+

   +------------------+      +-----------------+      +-------------------------+
   | Mixkit clips     |      | build_sounds.py |      | sounds/pickup.wav       |
   | (Mixkit Free     | ---> | (plain Python   | ---> | door.wav    locked.wav  |
   |  License), MP3   |      |  and ffmpeg)    |      | step.wav    win.wav     |
   +------------------+      +-----------------+      | shotgun.wav             |
                                                      | explosion.wav           |
                                                      +-------------------------+
```

| Script | Taught in | Runs in | Makes |
| ------ | --------- | ------- | ----- |
| `build_level.py` | Weeks 13 to 17 | Blender, headless | `level.glb` (the four rooms as one mesh with 8 materials) and `lightmap.png` (the baked light) |
| `build_props.py` | Weeks 20, 21, 22, 24 and 26 | Blender, headless | Six prop models, one `.glb` each |
| `build_sounds.py` | Week 23 | Plain Python, with `ffmpeg` | Seven `.wav` files |

One model and one picture for the level, six prop models, seven sounds: fifteen files, 108 MB in all. Almost all of that is texture pictures packed inside the `.glb` files, and the lightmap.

### Where the raw material comes from

Nothing in the game was taken without permission. The file `engine/assets/CREDITS.md` records it:

| Material | Source | License | What that means |
| -------- | ------ | ------- | --------------- |
| Textures | ambientCG (ambientcg.com) | **CC0 1.0**, public domain | Free for any use. No credit is required. |
| Sounds | Mixkit (mixkit.co) | **Mixkit Free License** | Free to use inside a project, commercial or not, with no credit. Not to be resold or handed out on their own. |

A **license** is the set of rules the maker of a thing gives you for using it. Reading the license is part of the job, every time. The ten texture sets are Tiles074, Plaster001, Concrete044C, MetalPlates001, MetalPlates004, PaintedMetal004, Metal007, Metal032, Wood062 and Planks020.

### The one manual link in the chain

Look at the arrow in the diagram that goes **down** from `build_level.py` to `world.c`. The script knows where every wall and crate is, because it built them. Its function `print_solids` prints them as lines of C:

```python
    for name, x0, z0, x1, z1 in SOLIDS:
        print(f"    {{ {x0}f, {z0}f, {x1}f, {z1}f }},  // {name}")
```

Those printed lines were pasted into `world.c` as the table `WORLD_BOXES`. The comment above the table says so: "as printed by build_level.py". So the picture you see (from `level.glb`) and the walls you bump into (from `WORLD_BOXES`) come from the same numbers, but by two different roads.

> **Watch out:** that paste is done by a person. If you move a wall in `build_level.py`, rebuild the level, and forget to paste the new boxes into `world.c`, you will see the wall in one place and bump into it in another. Part 14 comes back to this.

### Rebuilding everything

You never need to run the pipeline to play: the finished files are already in `engine/assets`. But you can, and the commands are short. From the `engine` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_level.py
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_props.py
python3 -I build_sounds.py
```

The first one bakes a 4096 by 4096 lightmap with 192 light samples a pixel and takes several minutes. The third needs `ffmpeg` and a network connection.

---

## Part 9: The Code of This Week

This week's own code is small: one Python tool and two build files. None of it is part of the game.

### `module_map.py`

```python
#!/usr/bin/env python3
"""Print a map of the finished engine, read from its real source files.

For every module (a ``.c`` file and the ``.h`` file of the same name) the map
shows how many lines each file holds, how many functions the ``.c`` file
defines, how many of those are private (``static``), the longest function body
in non-blank lines, and which of the engine's own headers the module includes.
A second table lists each module's functions by name, and a last line gives the
totals. Nothing is written: the script only reads.

Run it from the week's folder; it finds the engine next door::

    python3 module_map.py

Or point it at any folder of C files::

    python3 module_map.py ../engine
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

#: The folder read when no folder is given: the engine beside this week.
DEFAULT_DIR: Path = Path(__file__).resolve().parent.parent / "engine"
#: The pattern of a line that includes one of the engine's own headers.
OWN_INCLUDE: re.Pattern[str] = re.compile(r'^#include "([a-z_]+\.h)"')
#: The pattern of a line that includes a system or library header.
SYS_INCLUDE: re.Pattern[str] = re.compile(r"^#include <([a-z_.]+)>")


@dataclass
class Module:
    """The facts of one module, gathered from its ``.c`` and ``.h`` files.

    Attributes:
        name: The module's name, such as ``door``.
        c_lines: How many lines the ``.c`` file holds.
        h_lines: How many lines the ``.h`` file holds; zero if there is none.
        funcs: One tuple per function: name, body lines, is-static.
        uses: The engine headers the module includes, its own left out.
        system: The system and library headers the module includes.
    """

    name: str
    c_lines: int
    h_lines: int
    funcs: list[tuple[str, int, bool]]
    uses: list[str]
    system: list[str]


def read_lines(path: Path) -> list[str]:
    """Read a file as a list of lines, or an empty list if it is missing.

    Args:
        path: The file to read.

    Returns:
        The lines of the file without their line endings.
    """
    if not path.exists():
        return []
    return path.read_text().split("\n")[:-1]


def includes(lines: list[str], pattern: re.Pattern[str]) -> list[str]:
    """List the headers a file includes that match a pattern, in file order.

    Args:
        lines: The lines of one C file.
        pattern: Either OWN_INCLUDE or SYS_INCLUDE.

    Returns:
        The header names, such as ``door.h`` or ``raylib.h``.
    """
    found = [pattern.match(line) for line in lines]
    return [m.group(1) for m in found if m]


def signature_start(lines: list[str], brace: int) -> int:
    """Find the line where a function's signature starts.

    A signature may be wrapped over two lines, so the search walks up from the
    opening brace to the line that holds the ``(`` of the parameter list.

    Args:
        lines: The lines of one C file.
        brace: The index of the function's opening ``{`` line.

    Returns:
        The index of the first line of the signature.
    """
    k = brace - 1
    while k > 0 and "(" not in lines[k]:
        k -= 1
    return k


def functions(lines: list[str]) -> list[tuple[str, int, bool]]:
    """List every function defined in a C file.

    The house style puts a function's braces alone in column one, so a line
    that is exactly ``{`` opens a body and the next line that is exactly ``}``
    closes it. Tables such as ``DOOR_START[] = {`` do not match.

    Args:
        lines: The lines of one C file.

    Returns:
        One tuple per function: its name, the number of non-blank lines in its
        body, and whether it is ``static``.
    """
    out: list[tuple[str, int, bool]] = []
    for i, line in enumerate(lines):
        if line != "{":
            continue
        end = lines.index("}", i)
        k = signature_start(lines, i)
        name = lines[k].split("(")[0].split()[-1].lstrip("*")
        body = [text for text in lines[i + 1 : end] if text.strip()]
        out.append((name, len(body), lines[k].startswith("static")))
    return out


def module_row(source: Path) -> Module:
    """Gather the facts of one module from its ``.c`` and ``.h`` files.

    Args:
        source: The module's ``.c`` file.

    Returns:
        The module's name, line counts, functions and includes.
    """
    c_lines = read_lines(source)
    h_lines = read_lines(source.with_suffix(".h"))
    own = includes(c_lines + h_lines, OWN_INCLUDE)
    uses = sorted({name for name in own if name != source.stem + ".h"})
    system = sorted(set(includes(c_lines + h_lines, SYS_INCLUDE)))
    return Module(source.stem, len(c_lines), len(h_lines), functions(c_lines), uses, system)


def print_table(rows: list[Module]) -> None:
    """Print one line of counts for each module.

    Args:
        rows: The modules, as made by module_row.

    Returns:
        None.
    """
    print(f"{'module':<9}{'.c':>5}{'.h':>5}{'funcs':>7}{'static':>8}{'longest':>9}  includes")
    for row in rows:
        private = sum(1 for f in row.funcs if f[2])
        longest = max(f[1] for f in row.funcs)
        uses = " ".join(row.uses) or "-"
        print(f"{row.name:<9}{row.c_lines:>5}{row.h_lines:>5}{len(row.funcs):>7}{private:>8}{longest:>9}  {uses}")


def print_system(rows: list[Module]) -> None:
    """Print the system and library headers each module includes.

    Args:
        rows: The modules, as made by module_row.

    Returns:
        None.
    """
    print()
    print("system and library headers")
    for row in rows:
        print(f"  {row.name:<9}{' '.join(row.system) or '-'}")


def print_functions(rows: list[Module]) -> None:
    """Print every function of every module with its body length.

    Args:
        rows: The modules, as made by module_row.

    Returns:
        None.
    """
    print()
    print("functions (name: body lines; * marks a public one)")
    for row in rows:
        names = ", ".join(f"{'' if f[2] else '*'}{f[0]}:{f[1]}" for f in row.funcs)
        print(f"  {row.name}: {names}")


def print_totals(rows: list[Module]) -> None:
    """Print the totals over every module.

    Args:
        rows: The modules, as made by module_row.

    Returns:
        None.
    """
    funcs = [f for row in rows for f in row.funcs]
    c_total = sum(row.c_lines for row in rows)
    h_total = sum(row.h_lines for row in rows)
    lengths = sorted(f[1] for f in funcs)
    print()
    print(f"total: {len(rows)} .c files, {c_total} lines of .c, {h_total} lines of .h, {c_total + h_total} in all")
    print(f"functions: {len(funcs)}, of which {sum(1 for f in funcs if f[2])} static")
    print(f"body lines: longest {lengths[-1]}, median {lengths[len(lengths) // 2]}, sum {sum(lengths)}")
    print(f"bodies of exactly 8 lines: {lengths.count(8)}; bodies over 8 lines: {sum(1 for n in lengths if n > 8)}")


def main() -> None:
    """Read the folder named on the command line and print its module map.

    Returns:
        None.
    """
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DIR
    rows = [module_row(source) for source in sorted(folder.glob("*.c"))]
    print_table(rows)
    print_system(rows)
    print_functions(rows)
    print_totals(rows)


if __name__ == "__main__":
    main()
```

### Breaking Down `module_map.py`

```python
#!/usr/bin/env python3
"""Print a map of the finished engine, read from its real source files.
...
"""
```

The first line is the **shebang**: it tells the shell to run this file with `python3`. The text in triple quotes is the module docstring. It says what the script prints and how to run it.

```python
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path
```

The first line lets type hints such as `list[str]` work on older Pythons. Then four tools from Python's own library: `re` for text patterns, `sys` for the command line, `dataclass` for a simple record type, and `Path` for file paths.

```python
DEFAULT_DIR: Path = Path(__file__).resolve().parent.parent / "engine"
```

`__file__` is the path of this script. `.resolve()` makes it a full path. `.parent` is the script's folder, `WEEK030`. `.parent` again is `CFZME`. `/ "engine"` steps down into `engine`. So the script finds the engine wherever you run it from.

```python
OWN_INCLUDE: re.Pattern[str] = re.compile(r'^#include "([a-z_]+\.h)"')
SYS_INCLUDE: re.Pattern[str] = re.compile(r"^#include <([a-z_.]+)>")
```

Two **patterns**. A pattern (also called a regular expression) describes the shape of a piece of text. The first matches a line that starts (`^`) with `#include "`, then a name made of small letters and underscores ending in `.h`, then `"`. The round brackets capture the name. The second is the same for `#include <...>`. In C, quotes mean "one of our own headers" and angle brackets mean "a system or library header", so the two patterns sort the includes into the two kinds.

```python
@dataclass
class Module:
    ...
    name: str
    c_lines: int
    h_lines: int
    funcs: list[tuple[str, int, bool]]
    uses: list[str]
    system: list[str]
```

A **dataclass** is Python's version of a C struct: a named bundle of fields. One `Module` holds the facts about one module. `funcs` is a list of **tuples**; a tuple is a small fixed group of values. Each one is a function's name, the number of lines in its body, and whether it is `static`.

```python
def read_lines(path: Path) -> list[str]:
    ...
    if not path.exists():
        return []
    return path.read_text().split("\n")[:-1]
```

Read a file and split it into lines. If the file does not exist, return an empty list; that is how `main.c`, which has no `main.h`, gets a `.h` count of 0. A file ends with a newline, so splitting on newlines leaves one empty piece at the end. `[:-1]` drops it, and the count matches what `wc -l` prints.

```python
def includes(lines: list[str], pattern: re.Pattern[str]) -> list[str]:
    ...
    found = [pattern.match(line) for line in lines]
    return [m.group(1) for m in found if m]
```

Try the pattern on every line. `match` gives a match object when the line fits and `None` when it does not. The second line keeps only the real matches and takes the captured name out of each with `group(1)`.

```python
def signature_start(lines: list[str], brace: int) -> int:
    ...
    k = brace - 1
    while k > 0 and "(" not in lines[k]:
        k -= 1
    return k
```

Given the line number of a function's opening `{`, walk upward until a line holds a `(`. That is the line where the function's name and parameter list begin. Usually it is the very next line up. For a signature wrapped onto two lines, such as `door_weigh`, it is two lines up.

```python
def functions(lines: list[str]) -> list[tuple[str, int, bool]]:
    ...
    out: list[tuple[str, int, bool]] = []
    for i, line in enumerate(lines):
        if line != "{":
            continue
```

This is the heart of the tool, and it leans on the house style. In this book a function's opening brace is always alone on its line, in the first column. Nothing else in the code ever is: a table such as `DOOR_START[] = {` has text before its brace, and an `if` has its brace at the end of the line. So a line that is exactly `{` always opens a function. `enumerate` gives each line together with its number.

```python
        end = lines.index("}", i)
        k = signature_start(lines, i)
        name = lines[k].split("(")[0].split()[-1].lstrip("*")
```

`end` is the first line after `i` that is exactly `}`: the function's closing brace. `k` is the signature line. The third line digs the name out of it: take everything before the first `(`, split that into words, take the last word, and strip any `*` from its front. From `static Model game_prop_model(const char *path)` that gives `game_prop_model`.

```python
        body = [text for text in lines[i + 1 : end] if text.strip()]
        out.append((name, len(body), lines[k].startswith("static")))
    return out
```

The body is every line between the braces that is not blank. Its length is the number the 8-line rule is about. The tuple records the name, that length, and whether the signature starts with `static`.

```python
def module_row(source: Path) -> Module:
    ...
    c_lines = read_lines(source)
    h_lines = read_lines(source.with_suffix(".h"))
    own = includes(c_lines + h_lines, OWN_INCLUDE)
    uses = sorted({name for name in own if name != source.stem + ".h"})
    system = sorted(set(includes(c_lines + h_lines, SYS_INCLUDE)))
    return Module(source.stem, len(c_lines), len(h_lines), functions(c_lines), uses, system)
```

Gather everything about one module. `with_suffix(".h")` turns `door.c` into `door.h`. The includes are collected from **both** files, because a module depends on whatever either of its files includes. `source.stem` is the file name without its ending, so the fourth line drops the module's own header from the list. The curly brackets make a **set**, which keeps each name once, and `sorted` puts the names in order.

```python
def print_table(rows: list[Module]) -> None:
    ...
    print(f"{'module':<9}{'.c':>5}{'.h':>5}{'funcs':>7}{'static':>8}{'longest':>9}  includes")
    for row in rows:
        private = sum(1 for f in row.funcs if f[2])
        longest = max(f[1] for f in row.funcs)
        uses = " ".join(row.uses) or "-"
        print(f"{row.name:<9}{row.c_lines:>5}{row.h_lines:>5}{len(row.funcs):>7}{private:>8}{longest:>9}  {uses}")
```

Print the heading, then one line for each module. In an f-string, `:<9` means "pad to 9 characters, text on the left" and `:>5` means "pad to 5, text on the right". That is what lines the columns up. `private` counts the static functions, `longest` is the biggest body, and `" ".join(...) or "-"` prints a dash when the list is empty.

```python
def print_system(rows: list[Module]) -> None:
def print_functions(rows: list[Module]) -> None:
```

Two more printers of the same shape. `print_system` lists the system headers of each module. `print_functions` lists every function as `name:lines`, with a `*` in front of the public ones. You saw the first one's output in Part 2 and you will see the second's in Part 11.

```python
def print_totals(rows: list[Module]) -> None:
    ...
    funcs = [f for row in rows for f in row.funcs]
    c_total = sum(row.c_lines for row in rows)
    h_total = sum(row.h_lines for row in rows)
    lengths = sorted(f[1] for f in funcs)
```

Flatten all the functions of all the modules into one list, add up the line counts, and sort the body lengths. Once the lengths are sorted, the longest is the last one, `lengths[-1]`, and the **median** (the middle value) is the one halfway along.

```python
    print(f"total: {len(rows)} .c files, ...")
    print(f"functions: {len(funcs)}, of which {sum(1 for f in funcs if f[2])} static")
    print(f"body lines: longest {lengths[-1]}, median {lengths[len(lengths) // 2]}, sum {sum(lengths)}")
    print(f"bodies of exactly 8 lines: {lengths.count(8)}; bodies over 8 lines: {sum(1 for n in lengths if n > 8)}")
```

Four lines of totals. The last one is the test of the house rule: how many bodies are exactly at the limit, and how many are over it.

```python
def main() -> None:
    ...
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DIR
    rows = [module_row(source) for source in sorted(folder.glob("*.c"))]
    print_table(rows)
    print_system(rows)
    print_functions(rows)
    print_totals(rows)


if __name__ == "__main__":
    main()
```

`sys.argv` is the command line as a list. If you gave a folder, use it; if not, use the engine. `folder.glob("*.c")` finds every `.c` file. One `Module` is made for each, and the four printers run. The last two lines call `main` only when the file is run as a script.

> **Try it:** the tool works on any folder written in the house style. Run `python3 module_map.py ../WEEK020` and watch the game as it stood ten weeks ago: 6 files, far fewer functions.

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the finished game of the book, which lives in ../engine.
#
# BRIEF:
# make        builds the engine next door by running its Makefile.
# make map    prints the module map of the engine's source files.
# make clean  removes the engine program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The folder that holds the finished game
ENGINE := ../engine

# Build the engine by default
all:
	$(MAKE) -C $(ENGINE)

# Print the module map, read from the engine's real source files
map:
	python3 module_map.py $(ENGINE)

# Remove the engine program that was built
clean:
	$(MAKE) -C $(ENGINE) clean

# Mark the rules that do not make a file of their own name
.PHONY: all map clean
```

### Breaking Down the `Makefile`

| Lines | What they do |
| ----- | ------------ |
| The `#` banner | Comments for people. `make` ignores every line that starts with `#`. |
| `ENGINE := ../engine` | The folder that holds the finished game, one step up and one step down from here. |
| `all:` and `$(MAKE) -C $(ENGINE)` | The first rule is the default, so plain `make` runs it. `$(MAKE)` is `make` itself, and `-C` means "change into this folder first". So the rule says: go to `../engine` and run `make` there. The engine's own `Makefile` knows the eleven source files and the link line. This file does not repeat them. |
| `map:` and `python3 module_map.py $(ENGINE)` | `make map` prints the module map. |
| `clean:` and `$(MAKE) -C $(ENGINE) clean` | `make clean` asks the engine's `Makefile` to delete the built program. |
| `.PHONY: all map clean` | Says that `all`, `map` and `clean` are names of jobs, not names of files. |

A `Makefile` that calls another `Makefile` is called a **recursive make**. It keeps the truth in one place. If a twelfth `.c` file is ever added, only `engine/Makefile` changes.

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the finished game of the book, which lives in ../engine.
#
# BRIEF:
# This week adds no program of its own. The script steps into
# the engine folder next door and runs the engine's own build
# script. Give the word run to start the game after it is built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of this week, and the engine folder beside it
HERE="$(cd "$(dirname "$0")" && pwd)"
ENGINE="$HERE/../engine"

# Hand the work, and the word run if it was given, to the engine's script
"$ENGINE/build.sh" "${1:-}"
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` | Find the folder this script is in, as a full path, wherever you ran it from. |
| `ENGINE="$HERE/../engine"` | The engine folder beside it. |
| `"$ENGINE/build.sh" "${1:-}"` | Run the engine's own `build.sh`, passing along the first word you typed, if any. `${1:-}` means "the first argument, or nothing if there is none", which keeps `set -u` from complaining. So `./build.sh run` here becomes `./build.sh run` there. |

---

## Part 10: Build and Run It

### Build

From the `WEEK030` folder:

```
make
```

> **Stop and predict:** the engine was already built last week and nothing has changed since. What will `make` do?

```
/Applications/Xcode.app/Contents/Developer/usr/bin/make -C ../engine
make[1]: Nothing to be done for `all'.
```

The first line is this week's `Makefile` handing the job next door. (The long path is where `make` lives on the author's Mac; yours may differ.) The second is the engine's `Makefile` answering: the program `engine` is newer than every one of its source files, so there is nothing to do. That is `make` working as it should.

If the program had not been built yet, or a source file had changed, you would see the engine's one compile command instead, with no warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o engine
```

Eleven `.c` files, one library, seven frameworks, one program.

### Check the standard

From the `CFZME` folder:

```
python3 tools/check_standard.py engine
```

```
standard: all clean
```

### Run

```
cd ../engine
./engine
```

Or, from `WEEK030`, in one step: `./build.sh run`. A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** `game_start` calls `game_open_window`, `world_load`, `sfx_load`, `game_make_models`, in that order. In what order will the file names appear in the log?

raylib prints a long log as it loads. Here are the lines that name a file or count its parts, in order. The first folder path is different on every Mac and is cut here to `...`:

```
INFO: SYSTEM: Working Directory: .../engine
INFO: FILEIO: [shaders/level.vs] Text file loaded successfully
INFO: FILEIO: [shaders/level.fs] Text file loaded successfully
INFO: SHADER: [ID 6] Program shader loaded successfully
INFO: FILEIO: [assets/level.glb] File loaded successfully
INFO:     > Meshes count: 1
INFO:     > Materials count: 8 (+1 default)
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
INFO:     > Meshes count: 3
INFO:     > Materials count: 3 (+1 default)
INFO: FILEIO: [assets/item.glb] File loaded successfully
INFO:     > Meshes count: 10
INFO:     > Materials count: 2 (+1 default)
INFO: FILEIO: [assets/exit.glb] File loaded successfully
INFO:     > Meshes count: 7
INFO:     > Materials count: 2 (+1 default)
INFO: FILEIO: [assets/drone.glb] File loaded successfully
INFO:     > Meshes count: 30
INFO:     > Materials count: 4 (+1 default)
INFO: FILEIO: [assets/rotor.glb] File loaded successfully
INFO:     > Meshes count: 2
INFO:     > Materials count: 2 (+1 default)
INFO: FILEIO: [assets/gun.glb] File loaded successfully
INFO:     > Meshes count: 7
INFO:     > Materials count: 3 (+1 default)
```

The log is the call tree of `game_start`, written out by the program itself.

| Lines of the log | The call that made them |
| ---------------- | ----------------------- |
| The two shader files, `level.glb`, `lightmap.png` | `world_load` |
| `AUDIO: Device initialized` and the seven `.wav` files | `sfx_load`, in the order of its seven `LoadSound` lines |
| The six prop `.glb` files | `game_make_models`, in the order of its six lines |

Every line says `INFO`. A line that begins `WARNING` and names a file would mean the file was not found.

---

## Part 11: The House Rules, and Why They Paid Off

Since Week 3 this book has held you to three rules. They felt strict. Now the whole program is in front of you, and you can measure what they bought.

### Rule 1: no function body longer than 8 lines

The bottom of `module_map.py`'s output is the measurement:

```
total: 11 .c files, 1630 lines of .c, 664 lines of .h, 2294 in all
functions: 113, of which 70 static
body lines: longest 8, median 4, sum 494
bodies of exactly 8 lines: 7; bodies over 8 lines: 0
```

| Fact | Number |
| ---- | ------ |
| Functions in the engine | 112 |
| Longest body | 8 lines |
| Bodies of exactly 8 lines | 7 |
| Bodies over 8 lines | 0 |
| Median body | 4 lines |
| All the body lines added together | 490 |

Half of all the functions in a finished 3D game are four lines long or shorter. And only 490 of the engine's 1,615 lines of `.c` are code inside function bodies. The rest is comments, signatures, braces, blank lines and tables. `python3 tools/check_standard.py engine` checks the same rule from the other side and prints `standard: all clean`.

Here is every function with its length, from the third block of the tool's output:

```
functions (name: body lines; * marks a public one)
  box: box_resolve:8, box_clip:4, *box_crosses:3, *box_push:6
  door: door_box:5, door_weigh:5, door_nearest:6, door_step:2, *doors_init:4, *door_toggle_near:4, *doors_update:3, *doors_collide:3, *doors_block:4, *door_slab_pos:4
  drone: drone_clear:4, drone_heading:6, drone_chase:4, drone_notice:6, drone_fly:7, drone_in_cone:4, drone_in_sight:2, *drones_init:7, *drones_update:3, *drones_touch:4, *drones_shoot:8, *drones_alive:4
  effects: blast_draw:5, *blasts_init:3, *blast_spawn:6, *blasts_update:3, *blasts_draw:3
  game: game_open_window:4, game_crisp_tex:3, game_crisp:4, game_prop_model:6, game_make_models:6, game_reset_state:7, game_reset:7, game_footsteps:4, game_move:7, game_try_exit:7, game_use:6, game_pickups:3, game_kill_drone:3, game_fire:7, game_hurt:6, game_cheat:6, game_combat:6, game_update:6, game_draw_door:3, game_draw_doors:3, game_draw_item:2, game_draw_items:3, game_draw_exit:4, game_draw_rotor:4, game_draw_drone:3, game_draw_drones:3, game_draw_combat:2, game_draw_viewmodel:5, game_draw_world:8, game_hud_win:4, game_hud_play:4, game_hud_status:4, game_hud_lost:3, game_hud_end:3, game_crosshair:7, game_gun_place:6, game_gun_pos:7, game_gun_flash:3, game_draw_gun:5, game_hud:3, game_draw:6, game_dt:2, game_frame:2, *game_start:5, *game_run:3, game_drop_models:6, *game_stop:4
  item: item_grab:4, *items_init:4, *items_collect:4, *items_taken:5
  main: *main:5
  player: player_step:2, *player_init:3, *player_forward:2, *player_right:1, player_clamp:2, *player_turn:7, *player_walk:7, *player_camera:8
  sfx: *sfx_load:8, *sfx_unload:8
  weapon: weapon_lower:2, *weapon_init:2, *weapon_tick:2, *weapon_ready:1, *weapon_shoot:2
  world: world_light:4, world_load_level_shader:8, world_crisp:7, world_load_black:3, *world_mute_metal:4, world_load_model:6, world_load_lightmap:5, *world_load:4, *world_unload:4, *world_collide:3, *world_blocks:4, world_set_view:2, world_set_baked:1, *world_draw:4, *world_textured_shader:1

total: 11 .c files, 1630 lines of .c, 664 lines of .h, 2294 in all
functions: 113, of which 70 static
body lines: longest 8, median 4, sum 494
bodies of exactly 8 lines: 7; bodies over 8 lines: 0
```

What did the rule buy?

| It bought | How you saw it this week |
| --------- | ------------------------ |
| **Names for ideas.** To get under 8 lines you must cut a function in two and name the pieces. | The call tree in Part 4 reads like a description of the game, because every step has a name. |
| **Backtraces that explain themselves.** | In Week 30a a backtrace from deep inside reads `main` → `game_run` → `game_frame` → `game_update` → `game_combat` → `drones_update` → `drone_fly` → `drone_chase`: a sentence. |
| **A place to stop.** A breakpoint goes on a function. Small functions are many places to stop. | You can stop on `game_hurt` alone, without wading through the rest of the update. |
| **Nowhere for a bug to hide.** | You can read `game_hurt` in ten seconds and be sure what it does. |

> **Look deeper:** the rule has a cost, and it is honest to say so. `game_reset_state` exists only because `game_reset` would have been too long. `game_draw_combat` is two lines that could have lived in `game_draw_world` if that function were allowed ten. A few functions are split for the rule's sake and not for the reader's. The trade is still a very good one.

### Rule 2: every module is a `.h` and a `.c`

The `.h` holds the structs and the comment-and-declaration of each public function. The `.c` holds the bodies and the private helpers. The count tells the story: 69 of the 112 functions are `static`.

| It bought | How you saw it this week |
| --------- | ------------------------ |
| **A small surface.** `game.c` can call only the 39 public functions of the nine modules below it. | Part 6 fits a whole module in a table of a few rows. |
| **Freedom to change the insides.** A `static` helper can be renamed or rewritten and no other file can tell. | `door_step` could change its easing formula tomorrow and `game.c` would not need to be touched. |
| **A map you can draw.** Dependencies are `#include` lines, and a script can read them. | The whole of Part 2. |
| **No circles.** | The diagram in Part 2 has no arrow pointing up. |

### Rule 3: names are `module_action`

Every function's name starts with the name of the file it lives in.

| It bought | How you saw it this week |
| --------- | ------------------------ |
| **You always know where to look.** `drones_touch` is in `drone.c`. You do not search. | Reading `game_hurt`, you knew at once which file to open for the touch test. |
| **A call shows the layers.** | In `game_move`, the prefixes read `player_`, `player_`, `world_`, `doors_`, `doors_`, `game_`: the hub calling down into three modules, in order. |
| **Plurals carry meaning.** `doors_` works on the whole array, `door_` on one door. | `doors_update` loops; `door_step` does one. |

The three rules work together. Small functions need names. Names need a system. And a system of names is only possible when each thing has one home.

---

## Part 12: Performance at a First Look

### What is the budget?

At 60 frames a second, one frame has 1/60 of a second: 16.7 milliseconds. That is the **frame budget**. Everything in `game_frame` must fit inside it. If it does not, the game drops frames and feels jerky.

### What does a frame cost?

Count first, then measure.

**Counting the update.** The costliest thing the update does is collision.

| Who | Boxes tested each frame |
| --- | ----------------------- |
| The player | 31 walls and crates + 4 doors = 35 |
| Each living drone | 31 + 4 = 35 |
| All 8 drones and the player | 9 × 35 = 315 |

So at most 315 calls to `box_push` a frame. Each one is four comparisons and, rarely, a push.

**Counting the draw.** raylib draws a model one mesh at a time. Each mesh is one **draw call**: one order sent to the graphics card. The mesh counts come from the loading log in Part 10.

| What | Meshes each | How many | Draw calls |
| ---- | ----------- | -------- | ---------- |
| The level | 1 | 1 | 1 |
| Doors | 3 | 4 | 12 |
| Pieces | 10 | 3 | 30 |
| The exit | 7 | 1 | 7 |
| Drone bodies | 30 | 8 | 240 |
| Rotors | 2 | 32 | 64 |
| The gun | 7 | 1 | 7 |
| **Total at the start of a game** | | | **361** |

Look at where the number comes from. The whole level, four rooms of walls, floors, beams and crates, is **one** draw call, because `build_level.py` joined it into one mesh. The eight drones are 304 of the 361: 84% of the frame's draw calls. Every drone you destroy makes the frame cheaper by 38.

**Measuring.** A hidden-window copy of the engine was given a few temporary lines that read the clock with `GetTime()` around the update and around the drawing calls, and averaged 300 frames. On the author's Mac (an Apple M2 Max), with the drones chasing a player who stood still:

| Part of the frame | Average time | Share of the 16.7 ms budget |
| ----------------- | ------------ | --------------------------- |
| `game_update` (all 315 box tests and the rest) | about 2.7 microseconds | about 0.02% |
| The drawing calls of `game_draw`, on the CPU | about 1.09 milliseconds | about 7% |

A microsecond is a millionth of a second. The update, with all its collision, is about four hundred times cheaper than the drawing. Your numbers will differ on your Mac, and the time the graphics card itself spends is not in this table. But the shape is the lesson: **in this game, the update is free and the frame is spent drawing**. If the game were ever slow, you would not start by speeding up `box_push`.

> **Watch out:** the engine is compiled with no optimization switch. Its `Makefile` has no `-O2`. It does not need one.

### How do you show the frame rate?

raylib has a one-line answer. Add this as the last line of `game_hud_status` in a copy of your game:

```c
    DrawFPS(20, 120);
```

`DrawFPS` draws the current **FPS** (frames per second) at the pixel position you give it. Here that is just under the health bar. `game_hud_status` has 4 lines, so a fifth still fits the house rule. If you want the number itself, `GetFPS()` returns it as an `int`, and `GetFrameTime()` returns the seconds the last frame took.

> **Try it:** add the line, run the game, and destroy drones. Does the number change? On most Macs it stays pinned at 60, because `SetTargetFPS(60)` makes `EndDrawing` wait out the rest of each frame's budget. A frame rate that sits at the target tells you there is time to spare. It does not tell you how much. For that you must measure, as above.

---

## Part 13: Watch It Run: Playing the Level from Start to Win

### The map

Here is the whole level from above. You start at **S**, in the middle of room A, facing "up" on this map (toward negative Z).

```
              x = 0            x = 6.25            x = 12.5

          +-----------------+----+-----------------+
          |     Room B      |    |     Room C      |
 z=-12.5  |      (2)       door 1      [X]         |
          |                 |    |                 |
          +------door 2-----+----+------door 3-----+   z = -6.25
          |      (1)        |    |                 |
 z=0      |       S        door 0      (3)         |
          |     Room A      |    |     Room D      |
          +-----------------+----+-----------------+

     (1) (2) (3)  the three pieces        [X]  the exit pillar
```

| Thing | Where (x, z) | Room |
| ----- | ------------ | ---- |
| You start | (0, 0) | A |
| Piece 1 | (0, -3) | A |
| Piece 2 | (0, -12.5) | B |
| Piece 3 | (12.5, 0) | D |
| The exit | (12.5, -12.5) | C |
| Door 0 | (6.25, 0) | between A and D |
| Door 1 | (6.25, -12.5) | between B and C |
| Door 2 | (0, -6.25) | between A and B |
| Door 3 | (12.5, -6.25) | between D and C |

The rooms make a ring, so there are two ways round. This walk goes A, B, C, D and back to C.

### The eleven pictures

The eleven figures below are from the **finished game**. Each one was set up by a script and taken on its own, so each shows one moment clearly. They are in the order of the story, but they are not frames of one continuous game: the counters at the top left are right for each picture and do not add up from one to the next.

**Step 1. Look around.**

![The view from the start of room A: a checkered floor, a gear on a pedestal, two drones, two crate stacks and a shut door.](img/WEEK030-FIG01.png)

**Figure 1.** The first frame, standing at S. Look for:

- The HUD at the top left: `Pieces: 0 / 3`, `Drones: 8`, the controls hint, a full red health bar and `Score: 0`. That is `game_hud_play` and `game_hud_status`.
- The gold gear on its pedestal straight ahead. That is piece 1, at (0, -3).
- A red drone on each side of it. Those are the two drones of room A, at their starting places.
- The shut door behind the gear (door 2), and a crate stack at each side.
- The shotgun at the bottom right, drawn by `game_draw_viewmodel`, and the small crosshair in the center.

**Step 2. The drones come for you.**

![Two red quadcopter drones close in front of the player in room A.](img/WEEK030-FIG02.png)

**Figure 2.** A few seconds later. Both drones have flown at you and now hover near you. Look for:

- The four rotors on each drone, each on its own motor. That is `game_draw_rotor`, four times a drone.
- The drones hold a short distance away. That is the 1.5 m standoff in `drone_chase`.
- The health bar is still full in this picture. It will not stay that way: within 1.75 m, a drone drains it.

**Step 3. Shoot.**

![The shotgun firing: a bright round flash at the end of the barrel, with a drone just behind it.](img/WEEK030-FIG03.png)

**Figure 3.** The frame of a left click. Look for:

- The bright ball at the end of the barrel: a pale core in a see-through orange glow. Those are the two spheres of `game_gun_flash`. They are on screen for 0.06 seconds.
- The gun sits a little closer to you than in Figure 2, so it looks slightly bigger. That is the kick: `game_gun_pos` shortens `reach` while the cooldown is high.

**Step 4. A drone bursts.**

![An orange ball of fire in the air in a corner of the room; the HUD reads Drones: 7 and Score: 100.](img/WEEK030-FIG04.png)

**Figure 4.** Just after a hit. Look for:

- The orange ball in the air where the drone was, with a brighter middle. That is a `Blast`, drawn by `blast_draw` as two spheres. It grows and fades over 0.55 seconds; this is early in its life, so it is still small and solid.
- The HUD: `Drones: 7` and `Score: 100`. `drones_shoot` cleared the drone's `alive`, and `game_kill_drone` added the 100.
- The gear on its pedestal at the lower right, and a shut door behind it with its red lock plate.

**Step 5. What happens if you do not shoot.**

![A drone very close to the player; the red health bar at the top left is down to about a third.](img/WEEK030-FIG05.png)

**Figure 5.** A drone has been touching you for a few seconds. Look for:

- The health bar: only about a third of it is still red. The dark part is the background rectangle of `game_hud_status` showing through.
- `Drones: 8` and `Score: 0`: in this picture nothing has been shot.
- The drone fills the middle of the view. It is inside the 1.75 m touch distance.

Back away from a drone and the draining stops at once. Health never comes back.

**Step 6. Take piece 1.**

![A close view of the gold gear floating above its dark pedestal, with a drone on each side.](img/WEEK030-FIG06.png)

**Figure 6.** Walking up to the pedestal. Look for:

- The gear floats above the pedestal's dark top. It turns slowly: `game_draw_item` works its angle out from the clock.
- You cannot walk through the pedestal. It is one of the 31 boxes in `WORLD_BOXES`.

There is no key to press. Step within 1.4 m and `game_pickups` takes it: the chime plays, the gear vanishes, and the HUD reads `Pieces: 1 / 3`.

**Step 7. Open door 2.** Walk round the pedestal to the door in the far wall. Stand close and press **E**.

![A doorway seen from close up, the door almost fully slid away to the right, with the next room in view.](img/WEEK030-FIG07.png)

**Figure 7.** A moment after pressing E. Look for:

- The thin bright strip of steel just inside the right-hand post. That is the last edge of the slab, about to vanish into the wall. `open` is close to 1.
- Room B through the opening: its own gear on its own pedestal, and one of its drones.

![The same doorway with the door fully open and nothing in the opening.](img/WEEK030-FIG08.png)

**Figure 8.** The same doorway, fully open. Look for:

- The strip of steel is gone. The slab is thinner than the wall, so all of it hides inside.
- The drone beyond has moved. An open door lets drones through as well as you: `drones_update` tests the same doors.

**Step 8. Take piece 2.** Walk into room B. Its two drones are waiting; shoot them or keep moving. Piece 2 is on the pedestal in the middle of the room, at (0, -12.5). The HUD reads `Pieces: 2 / 3`.

**Step 9. Through door 1 into room C.** Turn right (toward positive X), walk to the door in that wall, and press **E**. Room C has no piece. It has the exit pillar in its middle.

![A tall dark red pillar close up in the middle of a room, with drones at the left and right edges.](img/WEEK030-FIG09.png)

**Figure 9.** The exit, locked. Look for:

- The pillar is **red**. `game_draw_exit` tints it red while pieces are missing. (In this picture the HUD reads `Pieces: 0 / 3`.)
- A drone at each edge of the picture: the two drones of room C.

Press E here now and you hear the "locked" buzz from `game_try_exit`, and nothing else happens.

**Step 10. Take piece 3.** Go on through door 3, in the wall toward positive Z, into room D. Piece 3 is on the pedestal in the middle, at (12.5, 0). The HUD reads `Pieces: 3 / 3`. Go back through door 3 to room C.

![The same pillar, now green; the HUD reads Pieces: 3 / 3.](img/WEEK030-FIG10.png)

**Figure 10.** The exit, open. Look for:

- The pillar is **green**. It is the same model with a different tint. Nothing was loaded and nothing was swapped.
- `Pieces: 3 / 3` at the top left.
- `Drones: 8`. You do not have to destroy a single drone to win. The exit only counts pieces.

**Step 11. Win.** Stand within 2.6 m of the pillar and press **E**.

![The green pillar with the words YOU WIN in large green letters across the middle of the screen.](img/WEEK030-FIG11.png)

**Figure 11.** The game is won. Look for:

- **YOU WIN**, centered, from `game_hud_win`.
- The health bar and the score are still at the top left. `game_hud_status` is drawn in every state.
- Three things are gone: the `Pieces` line and the hint (`game_hud_play` is skipped), the crosshair, and the gun. Each of them is behind the test `!game->won && !game->lost`.
- The drones are still in the picture, and they have stopped. `game_update` returns on its second line now, so nothing in the world moves again.

Press **Esc** to quit.

---

## Part 14: Honest Limits

A finished program is not a perfect one. Knowing exactly where your engine stops is as useful as knowing how it works, because that edge is where the next thing gets built. Every item below was checked, either by reading the code or by running it. Where LLDB output is shown, it is real: it comes from the hidden-window debug copy, with positions set from the debugger. The lines LLDB prints each time the program stops are left out.

### The level

**1. There is one level, and it is written into the C code.** The walls are the table `WORLD_BOXES` in `world.c`. The doors are `DOOR_START` in `door.c`. The pieces are `ITEM_START` in `item.c`, the drones are `DRONE_START` in `drone.c`, the exit is `EXIT_SPOT` in `game.c`, and the four lamps are `WORLD_LIGHT_POS` in `world.c`. A second level means editing six tables in five files and compiling again. There is also `WORLD_WALL_COUNT`, a number written by hand that says how many entries at the front of `WORLD_BOXES` are walls. Nothing is read from a level file.

**2. The picture and the collision are joined by hand.** As Part 8 showed, the boxes that `build_level.py` prints are pasted into `world.c` by a person.

**3. Collision is flat.** A `Box` has an X and a Z and no height. Nothing can be jumped over or ducked under, and there are no stairs. The player's height never changes.

### The fight

**4. A drone can hurt you through a wall.** `drones_touch` tests distance only. A wall is 0.5 m thick, a drone's center can be 0.75 m from it, and yours can be 0.35 m from it. That is 1.6 m apart, less than the 1.75 m touch distance. Here drone 0 has been marked dead, to keep it out of the answer, and drone 2 has been put in room B:

```
(lldb) expr game->drones[2].pos = (Vector3){ -3.0f, 1.4f, -7.25f }
(Vector3) $2 = (x = -3, y = 1.39999998, z = -7.25)
(lldb) p drones_touch(game->drones, game->drone_count, (Vector3){ -3.0f, 1.7f, -5.65f })
(int) 2
```

The test point is in room A against the wall, and the answer is "drone 2 is touching". Also, `drones_touch` returns the **first** touching drone, so three drones on top of you hurt exactly as much as one.

**5. Only walls and shut doors stop a shot.** `world_blocks` tests the eleven walls at the front of `WORLD_BOXES` and nothing after them, and a `Box` has no height that could say how tall a crate is. So a shot passes through crates, pedestals and the exit pillar. Here a crate stack stands between the player and drone 4:

```
(lldb) expr game->drones[4].pos = (Vector3){ -4.5f, 1.4f, -2.0f }
(Vector3) $4 = (x = -4.5, y = 1.39999998, z = -2)
(lldb) p drones_shoot(game->drones, game->drone_count, game->doors, game->door_count, (Vector3){ -4.5f, 1.7f, -5.6f }, (Vector3){ 0.0f, -0.0830f, 0.9965f })
(int) 4
(lldb) p game->drones[4].alive
(int) 0
```

It returned 4, and the drone is dead. The test also looks at the line to the drone's **center** only, a door counts as open for a shot from halfway, one shot never destroys more than one drone, and the gun never runs out of shells.

**6. Drones do not plan a way to you.** A drone flies at the player, and when something pushes it straight back it slides sideways until the way is clear. That gets it round a crate or a pedestal: with the doors open, every drone in your own room reaches you. It does not tell the drone where a doorway is. Here door 0 is open, the player stands in room A at (0, 1.7, 4), and drone 6 starts in room D at (12.5, 1.4, 4). Its position is read after 600 frames and again after 600 more:

```
(lldb) p game->drones[6].pos
(Vector3)  (x = 9.25, y = 1.45415318, z = 3.76010895)
(lldb) p game->drones[6].pos
(Vector3)  (x = 9.56020259, y = 1.46054959, z = 3.29215956)
```

After 1,200 frames it is still in room D, more than 9 m from the player, going back and forth. Finding a route through doorways is called **path-finding**, and the engine has none.

**7. Drones pass through each other, and through you.** Nothing collides a drone with another drone or with the player. Two drones can hover in the same spot.

### Playing

**8. You cannot play again.** `game_reset` is called once, from `game_start`. After **YOU WIN** or **GAME OVER**, `game_update` returns early for ever. The only way to play again is to quit and start the program again.

### Light and surface

**9. The props cast no shadows and take no baked light.** The lightmap was baked in Blender for the level alone. `world_draw` switches the shader's `baked` flag off before any prop is drawn, and the props are lit directly by the four lamps. A drone throws no shadow on the floor. Opening a door does not change the light in either room.

### The small print

**10. The cheat is forgiving.** `game_cheat` only checks for the next key it is waiting for. A wrong key does not start the count again. So G, then anything at all, then O, then anything, then D still works. And D is also the "walk right" key: press G and O at any time, and your next step to the right turns god mode on. God mode stops damage. It does not give health back.

**11. The engine must be started from its own folder.** Its paths are relative, and `engine/main.c` has no `ChangeDirectory` line.

**12. The window is a fixed 1600 by 900,** and most of the HUD is placed at fixed pixel positions.

### Why list all this?

Because each of these is a door, not a wall. Each one is a good next change to make to a program that is truly yours, some of them small and some, like path-finding, a project of their own. That is where Week 31 begins.

---

## Your Turn

**1. Easy: run the map.** Run `python3 module_map.py` and, without looking at this notebook, answer from its output: which module has the most functions, which has the shortest longest-function, and which two modules does `drone` include?

**2. Easy: map an older week.** Run `python3 module_map.py ../WEEK020`. How many functions did `game.c` have in Week 20? How many has it now? Which modules did not exist yet?

**3. Medium: draw a call tree.** On paper, draw the call tree of `drones_update` in `engine/drone.c`, down to `box_resolve`. Then write the longest chain of calls you can find from `main` to `box_resolve`. How many functions deep is it?

**4. Medium: show the frame rate.** In a copy of the engine (copy the whole `engine` folder to `engine_mine` beside it), add `DrawFPS(20, 120);` to `game_hud_status`. Build and run. Then change `SetTargetFPS(60)` to `SetTargetFPS(30)` and run again. What changes on the screen, and what changes in how the game feels?

**5. Medium: no touching through walls.** In your copy, cure limit 4. Make `drones_touch` ignore a drone that has a wall between it and the player. Which function of `world.c` already answers that question? Keep every function at 8 lines or fewer.

**6. Hard: play again.** In your copy, cure limit 8. Make the R key start a fresh game, but only after the game is won or lost. Which existing function does almost all the work? Keep every function at 8 lines or fewer.

**7. Game: a crowd hurts more.** `drones_touch` stops at the first drone it finds, so three drones hurt as much as one. In your copy, write `drones_touching`, which counts the drones touching the player, and make `game_hurt` drain 22 health a second for each of them.

---

## Review

1. What is a module in this engine, and how many are there?
2. Which module includes the most of the engine's headers, and why is that the right shape for the program?
3. `player.c` does not include `world.h`. How, then, are walls solid to the player?
4. How many `Game` variables are there in the program, where is it declared, and why must `game_start` fill every field?
5. Name the three public functions of `game.h` and say how many times each runs.
6. In `game_update`, which line freezes the game after a win, and why is `game_cheat` above it?
7. Why does `game_move` measure the distance walked **after** the collision calls?
8. What does `game_draw_viewmodel` clear before it draws the gun, and what would you see if it did not?
9. At the start of a game, about how many draw calls does a frame make, and which objects cause most of them?
10. Name three things the finished engine cannot do, and for each say which function you would change first.

The answers are at the end of the book.

---

## Key Takeaways

1. The engine is 11 `.c` files and 2,277 lines. One module, `game`, includes eight headers; every other module includes two at most.
2. Dependencies run one way: down. No module includes `game.h`, and no two modules include each other.
3. One `Game` struct, declared once in `main`, owns all 23 pieces of state. Every function gets its address.
4. A program's life has three acts: `game_start` once, `game_frame` sixty times a second, `game_stop` once.
5. A frame is two halves. The update reads input and writes the struct. The draw reads the struct and writes the screen.
6. Every load has an unload, and the unloads run in the reverse order.
7. Half the game is not C: three Python scripts turn CC0 textures and licensed sounds into the fifteen files the game loads.
8. The 8-line rule gave 112 functions with a median body of 4 lines, and a call tree that reads like a description of the game.
9. In this game the update costs microseconds and the drawing costs a millisecond. Measure before you speed anything up.
10. Knowing honestly what your program cannot do is the start of the next version.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Architecture** | The plan of a program's big parts: what each is for and which may talk to which. |
| **Array and count** | An array as big as it could ever need to be, with an `int` that says how much of it is in use. |
| **Asset** | A file the game loads that is not code: a model, a picture, a sound. |
| **Call tree** | A drawing of which function calls which, in the order the calls happen. |
| **Cast** | Writing a type in brackets before a value to turn it into that type, as in `(float)HEALTH_MAX`. |
| **Cross product** | An operation on two directions that gives a third direction at right angles to both. |
| **Dataclass** | In Python, a named bundle of fields, like a C struct. |
| **Depth buffer** | The memory in which the graphics card keeps how near each pixel already drawn is. |
| **Depth test** | The graphics card's check that hides a pixel when something nearer is already drawn there. |
| **Draw call** | One order sent to the graphics card to draw one mesh. |
| **Flag** | A variable that is only ever 0 or 1 and answers one yes-or-no question. |
| **Forward declaration** | A function's signature with a semicolon and no body, placed before its first use. |
| **FPS** | Frames per second: how many times a second the game updates and draws. |
| **Frame budget** | The time one frame may take: 16.7 milliseconds at 60 FPS. |
| **Guard clause** | A test at the top of a function that returns early when there is nothing to do. |
| **Interface** | The part of a module that other files may use: what its header declares. |
| **Layer** | A group of modules at the same height in the include diagram. Calls go down, never up. |
| **License** | The rules the maker of a thing gives you for using it. |
| **Median** | The middle value of a sorted list. |
| **Module** | One job kept in one pair of files, a `.h` and a `.c`. |
| **Normalize** | To scale a direction so that its length is exactly 1. |
| **Own** | To be the one place where a piece of data is stored and looked after. |
| **Pattern** | A description of the shape of a piece of text; also called a regular expression. |
| **Pipeline** | The chain of steps that turns raw material into the files a game loads. |
| **Pool** | A fixed array of slots that are reused; a slot is free when its life has run out. |
| **Recursive make** | A `Makefile` rule that runs `make` in another folder. |
| **Set** | In Python, a collection that keeps each value once. |
| **Shebang** | The first line of a script, starting `#!`, that names the program to run it with. |
| **Trace** | A record of one real run: which functions ran and what the values were. |
| **Tuning numbers** | The constants you change to adjust how a game plays. |
| **Tuple** | In Python, a small fixed group of values. |
| **Viewmodel** | The model of the thing in the player's hands, drawn on top of the world. |

---

Next: [Week 30a — Every Line and Every Step in LLDB](WEEK030a.md).
