![image](https://github.com/mytechnotalent/CFZME/blob/main/CFZME.png?raw=true)

<br>

---
**LEGAL DISCLAIMER:**
The information, tools, and code provided in this repository and course are strictly for educational, research, and defensive purposes only.

You are explicitly prohibited from using any materials contained herein to access, test, modify, or exploit any device, network, or system that you do not own 100% or for which you do not have explicit, documented, and legally binding authorization to interact with.

By using this repository and course, you acknowledge and agree that:
1. Any illegal, unauthorized, or malicious use of this information is solely your responsibility.
2. The author(s) and contributor(s) of this repository and course shall not be held liable for any damages, legal repercussions, criminal charges, or unauthorized actions resulting from the use, misuse, or abuse of the contents herein.
3. You will comply with all applicable local, state, national, and international laws regarding cybersecurity and computer fraud.

**IF YOU DO NOT AGREE WITH THESE TERMS, DO NOT USE THIS REPOSITORY AND COURSE.**

---

<br>

## FREE Reverse Engineering Self-Study Course [HERE](https://github.com/mytechnotalent/Reverse-Engineering)

<br>

# C from Zero (Mac Edition)
A FREE step-by-step C course for the Mac, from your very first program to your own first-person 3D game: four lit rooms, sliding doors, gear pieces to collect, hunter drones, a shotgun and a way out. It is made for people who have never programmed.

One small step at a time. Every week shows its full code and explains every line in words, then runs it in the debugger LLDB. The level and the models are built step by step in Blender.

![Drones hovering in one of the rooms](https://github.com/mytechnotalent/CFZME/blob/main/textbook/img/play/play-drones.png?raw=true)

![Firing the shotgun](https://github.com/mytechnotalent/CFZME/blob/main/textbook/img/play/play-shoot.png?raw=true)

<br>

# FREE Book [Download](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf)

The book has 31 chapters, one for each week. Each week also has a second notebook, `WEEKNNNa.md`, that reads its code line by line and then steps through it. These are bound into the back of the book as an appendix.

<br>

# Required Skills

- **Basic Computer Use:** You can open a program, type a text, save a file, and find a folder.
- **Reading and Simple Math:** You can add, subtract, multiply and divide. Everything else is explained when it is needed.
- **Patience:** Type the programs yourself. Mistakes are a part of learning.

You do **not** need to know any programming language.

<br>

# Hardware

- A **Mac** with Apple Silicon or Intel, running a recent macOS.
- About **2 GB** of free space for the tools and this course.

<br>

# Development Environment Setup

1. **Command Line Tools**, for the Clang compiler, `make` and `lldb`:

```bash
xcode-select --install
```

2. **An editor**: [Visual Studio Code](https://code.visualstudio.com) with the *C/C++* extension, or any editor you like.
3. **Blender** (free), from Week 13 on, from [blender.org](https://www.blender.org).
4. **raylib** is already here, vendored in `lib/`, so there is nothing else to install.

## Get the Course

```bash
git clone https://github.com/mytechnotalent/CFZME.git ~/CFZME
```

## Play the Finished Game

```bash
cd ~/CFZME/engine
./build.sh run
```

Move with **W A S D**, look with the **mouse**, **click** to shoot, **E** for doors and the exit. Collect all three pieces, then reach the exit pillar.

## Your First Program

```bash
cd ~/CFZME/WEEK001
make
./works
```

<br>

# How the Repository Is Organized

| Folder or file | What it holds |
| --- | --- |
| `WEEK001` to `WEEK031` | One folder for each week: notebook, companion, slides and code |
| `textbook` | The FREE book as a single PDF, and the answers |
| `engine` | The finished game and the Blender scripts that build its level and models |
| `lib` | raylib, vendored |
| `tools` | Builds the book and the slides, draws the cover, checks the code style |

<br>

# Syllabus

## Week 1

Your Workshop: Installing Clang, Make and an Editor and Running Your First Program

### Week 1 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK001/WEEK001-SLIDES.pdf)

### Week 1 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK001/WEEK001.md)

### Week 1a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK001/WEEK001a.md)

### Chapter 1: Your workshop

This chapter covers installing Apple's Command Line Tools and building, running and first debugging a program split into header, source and main file.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 2

Numbers and Words: Variables, Types, and Printing Values

### Week 2 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK002/WEEK002-SLIDES.pdf)

### Week 2 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK002/WEEK002.md)

### Week 2a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK002/WEEK002a.md)

### Chapter 2: Numbers and words

This chapter covers variables, the basic types, arithmetic and printing values with printf.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 3

Your Own Functions: Define Once, Call Many Times

### Week 3 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK003/WEEK003-SLIDES.pdf)

### Week 3 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK003/WEEK003.md)

### Week 3a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK003/WEEK003a.md)

### Chapter 3: Your own functions

This chapter covers writing your own functions, parameters, return values, headers and building several files into one program.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 4

Making Decisions: if, else, and Comparisons

### Week 4 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK004/WEEK004-SLIDES.pdf)

### Week 4 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK004/WEEK004.md)

### Week 4a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK004/WEEK004a.md)

### Chapter 4: Making decisions

This chapter covers comparisons, logical operators, if, else and switch, so a program can choose.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 5

Doing It Again: while and for Loops

### Week 5 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK005/WEEK005-SLIDES.pdf)

### Week 5 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK005/WEEK005.md)

### Week 5a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK005/WEEK005a.md)

### Chapter 5: Loops

This chapter covers while, for and do loops, break and continue, and the idea behind a game loop.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 6

Many Values, One Name: Arrays

### Week 6 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK006/WEEK006-SLIDES.pdf)

### Week 6 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK006/WEEK006.md)

### Week 6a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK006/WEEK006a.md)

### Chapter 6: Arrays

This chapter covers arrays: many values under one name, indexes, and walking them with a loop.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 7

Keeping Things Together: Structs

### Week 7 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK007/WEEK007-SLIDES.pdf)

### Week 7 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK007/WEEK007.md)

### Week 7a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK007/WEEK007a.md)

### Chapter 7: Structs

This chapter covers structs: grouping related values into one type, arrays of structs, and how the game state is built from them.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 8

Reaching the Real Thing: Pointers

### Week 8 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK008/WEEK008-SLIDES.pdf)

### Week 8 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK008/WEEK008.md)

### Week 8a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK008/WEEK008a.md)

### Chapter 8: Pointers

This chapter covers addresses and pointers: changing the real value instead of a copy.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 9

Words in the Machine: Strings and Text

### Week 9 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK009/WEEK009-SLIDES.pdf)

### Week 9 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK009/WEEK009.md)

### Week 9a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK009/WEEK009a.md)

### Chapter 9: Strings

This chapter covers strings as arrays of characters, the string functions, and building text for the screen.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 10

A Window and the Game Loop: Meet raylib

### Week 10 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK010/WEEK010-SLIDES.pdf)

### Week 10 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK010/WEEK010.md)

### Week 10a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK010/WEEK010a.md)

### Chapter 10: A window and the game loop

This chapter covers raylib, linking a library, opening a window, the game loop, frame time and keyboard input.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 11

Into the Third Dimension: Vectors and the 3D Camera

### Week 11 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK011/WEEK011-SLIDES.pdf)

### Week 11 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK011/WEEK011.md)

### Week 11a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK011/WEEK011a.md)

### Chapter 11: The 3D camera

This chapter covers vectors, sine and cosine, and the 3D camera.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 12

First Person: The Player, WASD and Mouse Look

### Week 12 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK012/WEEK012-SLIDES.pdf)

### Week 12 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK012/WEEK012.md)

### Week 12a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK012/WEEK012a.md)

### Chapter 12: The player

This chapter covers the player: yaw and pitch, WASD movement and mouse look.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 13

Meet Blender: Your First Box, by Hand and by Script

### Week 13 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK013/WEEK013-SLIDES.pdf)

### Week 13 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK013/WEEK013.md)

### Week 13a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK013/WEEK013a.md)

### Chapter 13: Meet Blender

This chapter covers Blender by hand and by Python script, and loading your first model in C.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 14

Four Rooms: Floor, Ceiling, Walls and Doorways

### Week 14 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK014/WEEK014-SLIDES.pdf)

### Week 14 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK014/WEEK014.md)

### Week 14a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK014/WEEK014a.md)

### Chapter 14: The level shell

This chapter covers building the four-room shell: floor, ceiling, walls, doorways and door casings.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 15

Finishing the Rooms: Mouldings, Beams, Crates and a Proof Against Z-Fighting

### Week 15 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK015/WEEK015-SLIDES.pdf)

### Week 15 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK015/WEEK015.md)

### Week 15a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK015/WEEK015a.md)

### Chapter 15: Room finish

This chapter covers mouldings, beams, crates and pedestals, and a proof that no two faces fight for the same plane.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 16

Surfaces: Materials, Textures, UV Maps and Bevels

### Week 16 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK016/WEEK016-SLIDES.pdf)

### Week 16 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK016/WEEK016.md)

### Week 16a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK016/WEEK016a.md)

### Chapter 16: Materials and textures

This chapter covers materials, textures, UV maps and bevels.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 17

Light You Bake Once: Lamps, Cycles and the Lightmap

### Week 17 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK017/WEEK017-SLIDES.pdf)

### Week 17 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK017/WEEK017.md)

### Week 17a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK017/WEEK017a.md)

### Chapter 17: Baked lighting

This chapter covers baking the light: lamps, Cycles and the lightmap.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 18

The Level in C: Loading the World and Writing a Shader

### Week 18 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK018/WEEK018-SLIDES.pdf)

### Week 18 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK018/WEEK018.md)

### Week 18a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK018/WEEK018a.md)

### Chapter 18: Loading the level

This chapter covers loading the level in C and writing the shader that draws it.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 19

Solid Walls: Boxes, Circles and Collision

### Week 19 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK019/WEEK019-SLIDES.pdf)

### Week 19 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK019/WEEK019.md)

### Week 19a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK019/WEEK019a.md)

### Chapter 19: Collision

This chapter covers collision: a circle for the player, boxes for the walls, and sliding along them.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 20

Doors: A Sliding Blast Door You Open with E

### Week 20 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK020/WEEK020-SLIDES.pdf)

### Week 20 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK020/WEEK020.md)

### Week 20a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK020/WEEK020a.md)

### Chapter 20: Doors

This chapter covers sliding doors, from the model to the E key.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 21

Pieces to Collect: A Gear, a Pedestal and an Inventory

### Week 21 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK021/WEEK021-SLIDES.pdf)

### Week 21 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK021/WEEK021.md)

### Week 21a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK021/WEEK021a.md)

### Chapter 21: Pieces and inventory

This chapter covers the gear pieces, their pedestals and the inventory.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 22

The Way Out: An Exit Pillar and Winning the Game

### Week 22 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK022/WEEK022-SLIDES.pdf)

### Week 22 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK022/WEEK022.md)

### Week 22a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK022/WEEK022a.md)

### Chapter 22: The exit and winning

This chapter covers the exit pillar, the game state and winning.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 23

Sound: Footsteps, Doors and a Win Fanfare

### Week 23 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK023/WEEK023-SLIDES.pdf)

### Week 23 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK023/WEEK023.md)

### Week 23a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK023/WEEK023a.md)

### Chapter 23: Sound

This chapter covers sound: samples, WAV files and playing them at the right moment.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 24

Building the Enemy: A Quadcopter Drone in Blender

### Week 24 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK024/WEEK024-SLIDES.pdf)

### Week 24 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK024/WEEK024.md)

### Week 24a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK024/WEEK024a.md)

### Chapter 24: The drone model

This chapter covers modelling the quadcopter drone and its rotor in Blender.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 25

Hunters: Drones That Fly, Chase and Keep Their Distance

### Week 25 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK025/WEEK025-SLIDES.pdf)

### Week 25 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK025/WEEK025.md)

### Week 25a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK025/WEEK025a.md)

### Chapter 25: Drones in the game

This chapter covers drones that fly, chase and keep their distance.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 26

The Shotgun: A Model in Your Hands

### Week 26 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK026/WEEK026-SLIDES.pdf)

### Week 26 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK026/WEEK026.md)

### Week 26a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK026/WEEK026a.md)

### Chapter 26: The shotgun model

This chapter covers the shotgun model and drawing it in front of the camera.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 27

Pull the Trigger: Cooldowns, an Aim Cone and the Dot Product

### Week 27 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK027/WEEK027-SLIDES.pdf)

### Week 27 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK027/WEEK027.md)

### Week 27a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK027/WEEK027a.md)

### Chapter 27: Shooting

This chapter covers shooting: a cooldown, the dot product and an aim cone.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 28

Boom: Explosions, Object Pools and Things That Fade

### Week 28 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK028/WEEK028-SLIDES.pdf)

### Week 28 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK028/WEEK028.md)

### Week 28a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK028/WEEK028a.md)

### Chapter 28: Effects

This chapter covers explosions, object pools and things that fade.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 29

Stakes: Health, Score, the HUD, Losing and a Cheat Code

### Week 29 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK029/WEEK029-SLIDES.pdf)

### Week 29 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK029/WEEK029.md)

### Week 29a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK029/WEEK029a.md)

### Chapter 29: Health, score and the HUD

This chapter covers health, score, the HUD, losing and a cheat code.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 30

The Whole Machine: A Guided Tour of the Finished Engine

### Week 30 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK030/WEEK030-SLIDES.pdf)

### Week 30 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK030/WEEK030.md)

### Week 30a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK030/WEEK030a.md)

### Chapter 30: The whole engine

This chapter is a guided tour of the finished engine, from main to the last frame.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

## Week 31

Make It Yours: Modding the Game and Where to Go Next

### Week 31 Slides [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK031/WEEK031-SLIDES.pdf)

### Week 31 Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK031/WEEK031.md)

### Week 31a Notebook [HERE](https://github.com/mytechnotalent/CFZME/blob/main/WEEK031/WEEK031a.md)

### Chapter 31: Make it yours

This chapter covers changing the game safely and where to go next.

-> Click [HERE](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf) to read the FREE pdf book.

<br>

# License

[MIT License](https://github.com/mytechnotalent/CFZME/blob/main/LICENSE) for the course, the book and the programs by Kevin Thomas.

raylib, the textures and the sounds come from others and keep their own licenses. See [CREDITS.md](https://github.com/mytechnotalent/CFZME/blob/main/CREDITS.md).
