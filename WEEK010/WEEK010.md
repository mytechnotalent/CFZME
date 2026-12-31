# Week 10: A Window and the Game Loop: Meet raylib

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

- Say what a **library** is, and name its two parts: a **header** and a prebuilt **archive**
- Read every piece of the command that builds a raylib program: `-I`, the `.a` file, and each macOS **framework**
- Open a **window** with `InitWindow` and close it with `CloseWindow`
- Write the **game loop**, and say what one **frame** is
- Explain **frames per second** and **delta time**, and say why movement is multiplied by `dt`
- Find any point on the screen with **screen coordinates**, where y grows downward
- Draw a rectangle, text and a number on the screen, in a color you made yourself
- Read the keyboard two ways: `IsKeyDown` for holding, `IsKeyPressed` for tapping

This week belongs to **Chapter 10: A window and the game loop** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 9

Last week you learned how C holds text.

- A **string** is an array of `char` with a zero byte, `'\0'`, after the last character.
- `char name[16]` is an array you own and may change. `const char *title` is a pointer to text you may only read.
- `snprintf` is `printf` into a buffer. It builds text from numbers, and it never writes past the end.

```c
void greeting_hud(char *line, int size, int have, int total, int drones)
{
    snprintf(line, size, "Pieces: %d / %d   Drones: %d", have, total, drones);
}
```

That function built the status line of a game and printed it in the Terminal:

```
Pieces: 0 / 3   Drones: 8
```

At the end of the week you also read one line of the finished game:

```c
DrawText(TextFormat("Pieces: %d / %d   Drones: %d", have, game->item_count, left), 20, 20, 24, RAYWHITE);
```

It builds the same text. But it does not print it in the Terminal. It **draws** it, in a window, 20 pixels from the left and 20 from the top.

Every program you have written so far has lived in the Terminal. It printed some lines and it ended. This week your program opens a window of its own, draws in it sixty times a second, and listens to the keyboard. `DrawText` and `TextFormat` are not part of C. They come from a **library** called raylib. So that is where the week begins.

---

## Part 1: What a Library Is

### What is a library?

A **library** is code that someone else wrote, tested and packed up so that your program can call it.

Think of a kitchen. You can cook a meal without building the oven first. Somebody else built the oven. You only need to know which knob does what.

```
        YOUR PROGRAM                          THE LIBRARY
   +---------------------+             +------------------------+
   |  game.c             |    calls    |  InitWindow            |
   |                     | ----------> |  DrawText              |
   |  "open a window"    |             |  DrawRectangle         |
   |  "draw a square"    |             |  IsKeyDown             |
   |  "is a key down?"   |             |  ... hundreds more     |
   +---------------------+             +------------------------+
     about 190 lines,                     written by other people,
     written by you                       ready to use
```

Opening a window on a Mac is a big job. The program has to talk to macOS, ask for a piece of the screen, set up the graphics card, and listen for the keyboard and the mouse. That is thousands of lines. A library does all of it behind one function call.

### You have used a library since Week 1

`printf` is a library function. You never wrote it. It lives in the **C standard library**, the library that comes with every C compiler.

| | The C standard library | raylib |
| --- | --- | --- |
| A function from it | `printf` | `InitWindow` |
| Its header | `<stdio.h>` | `<raylib.h>` |
| Where the code lives | Inside macOS | In the file `lib/libraylib.a` |
| Does the compiler find it by itself? | Yes | **No. You must tell it where to look.** |

That last row is the new thing this week. The compiler knows where the standard library is. It does not know where raylib is. Part 2 is about how you tell it.

### What is raylib?

**raylib** is a free library for making games in C. It opens windows, draws shapes, text and 3D models, plays sounds, and reads the keyboard and the mouse. Its author, Ramon Santamaria, wrote it to teach people to program games. Every function has a plain name that says what it does.

| You want to | You call |
| ----------- | -------- |
| Open a window | `InitWindow` |
| Draw a rectangle | `DrawRectangle` |
| Draw some text | `DrawText` |
| Ask if a key is held down | `IsKeyDown` |
| Close the window | `CloseWindow` |

The whole finished game of this book is built on raylib.

### The two parts of a library

A library reaches you as two things.

```
   +-----------------------------+        +-----------------------------+
   |  THE HEADER                 |        |  THE ARCHIVE                |
   |  lib/include/raylib.h       |        |  lib/libraylib.a            |
   |                             |        |                             |
   |  Text you can read.         |        |  Machine code. You cannot   |
   |  The DECLARATION of every   |        |  read it. The DEFINITION    |
   |  function: its name, what   |        |  of every function, already |
   |  it takes, what it gives.   |        |  compiled.                  |
   |                             |        |                             |
   |  Read by the COMPILER.      |        |  Read by the LINKER.        |
   +-----------------------------+        +-----------------------------+
```

You met these two words in Week 3. A **declaration** says a function exists and how to call it. A **definition** is the function's body. In Week 3 the declarations were in `greet.h` and the definitions were in `greet.c`. A library is the same idea, with one difference: the `.c` files have already been compiled for you.

**Prebuilt** means "compiled ahead of time". You do not compile raylib. You only link it.

### What is in the `lib` folder?

Look in the `lib` folder at the top of the book's folder. From `CFZME`:

```
ls -l lib lib/include
```

```
lib/:
total 3992
drwxr-xr-x  5 you  staff      160 Dec 29 22:22 include
-r--r--r--@ 1 you  staff  2040880 Dec 29 22:22 libraylib.a

lib/include/:
total 968
-rw-r--r--@ 1 you  staff  137895 Dec 29 23:40 raylib.h
-rw-r--r--@ 1 you  staff   93916 Dec 29 23:40 raymath.h
-rw-r--r--@ 1 you  staff  259591 Dec 29 23:40 rlgl.h
```

| File | Size | What it is |
| ---- | ---- | ---------- |
| `lib/libraylib.a` | about 2 MB | The archive: all of raylib, compiled for a Mac with Apple silicon |
| `lib/include/raylib.h` | 138 KB | The header: every function you may call |
| `lib/include/raymath.h` | 94 KB | A second header, for vector math. You will use it from Week 11. |
| `lib/include/rlgl.h` | 260 KB | A third header, for low-level drawing. The finished game uses it once. |

raylib is **vendored**. That means a copy of the library is kept inside the project's own folder, not installed somewhere else on the Mac. You do not have to install anything. Every week of the book uses this one copy, and everybody who has the book has exactly the same version.

### The header: `raylib.h`

`raylib.h` is a plain text file. Open it in your editor. It is 1764 lines long, and 619 of those lines declare a function. Here is the one that opens a window:

```c
RLAPI void InitWindow(int width, int height, const char *title);  // Initialize window and OpenGL context
```

Read it like any declaration from Week 3. The function is named `InitWindow`. It takes two `int` values and a string. It returns `void`: nothing.

The word `RLAPI` at the front is new. It is a `#define` in the same file. On a Mac, with the library used the way this book uses it, it is defined as nothing at all:

```c
    #define RLAPI       // Functions defined as 'extern' by default (implicit specifiers)
```

So the compiler sees the line with `RLAPI` taken out. It is only there so that the same header also works on Windows, where a library function sometimes needs an extra word in front.

> **Try it:** count the declarations yourself. From `CFZME`, run `grep -c "^RLAPI" lib/include/raylib.h`. It prints `619`.

### The archive: `libraylib.a`

A file that ends in `.a` is an **archive**: one file with many **object files** packed inside it. An **object file** is what the compiler makes from one `.c` file: machine code that has not been linked yet. In Week 3 the compiler made one for `main.c` and one for `greet.c`, and the linker joined them.

You can list what is inside an archive with the tool `ar`:

```
ar -t lib/libraylib.a
```

```
__.SYMDEF
rcore.c.o
rshapes.c.o
rtext.c.o
rtextures.c.o
raudio.c.o
rmodels.c.o
context.c.o
init.c.o
input.c.o
monitor.c.o
platform.c.o
vulkan.c.o
window.c.o
egl_context.c.o
osmesa_context.c.o
null_init.c.o
null_monitor.c.o
null_window.c.o
null_joystick.c.o
macos_time.c.o
posix_module.c.o
posix_thread.c.o
cocoa_init.m.o
cocoa_joystick.m.o
cocoa_monitor.m.o
cocoa_window.m.o
nsgl_context.m.o
```

The first line, `__.SYMDEF`, is the archive's index. The other 27 lines are object files.

| Object files | What they hold |
| ------------ | -------------- |
| `rcore.c.o` | The window, the timer and the input: `InitWindow`, `GetFrameTime`, `IsKeyDown` |
| `rshapes.c.o` | Flat shapes: `DrawRectangle` |
| `rtext.c.o` | Text: `DrawText`, `TextFormat`, `DrawFPS` |
| `rtextures.c.o`, `rmodels.c.o`, `raudio.c.o` | Pictures, 3D models and sound, for later weeks |
| The other 21 | A second library named GLFW that raylib carries inside it. GLFW is the part that talks to macOS. The names with `cocoa` in them are the Mac part. |

Now ask the archive whether it really holds the function you want. The tool `nm` lists the names inside a compiled file:

```
nm lib/libraylib.a 2>/dev/null | grep " T _InitWindow"
```

```
000000000001dc34 T _InitWindow
```

There it is. The `T` means the code of the function is **defined** here. The `_` in front of the name is added by the Mac to every C function. (The `2>/dev/null` hides some notes `nm` prints about the archive.)

> **Look deeper:** `nm lib/libraylib.a 2>/dev/null | grep -c " T "` counts every function defined in the archive. It prints `2367`. Only 619 of those are in the header for you to call. The rest are raylib's own helpers, the same way `greeting_trim` was a private helper of `greeting.c` last week.

### Who needs which part?

```
     game.c  ---- #include <raylib.h> ---->  COMPILER
                                                |
                  "InitWindow takes two ints    |   makes
                   and a string. Good, this     v
                   call is correct."         game.o   (calls InitWindow, but
                                                |      does not contain it)
                                                v
     libraylib.a  ------------------------>  LINKER
                  "Here is the code of          |
                   InitWindow. I will join      v
                   it to your program."      window   (the finished program)
```

| Step | Reads | Its question |
| ---- | ----- | ------------ |
| The **compiler** | The header, `raylib.h` | "Is this call written correctly?" |
| The **linker** | The archive, `libraylib.a` | "Where is the code of this function?" |

Leave out the header and the compiler stops. Leave out the archive and the linker stops. You will make both mistakes on purpose in a moment, and read what each one says.

---

## Part 2: The Link Line, Piece by Piece

### The whole command

Here is the one command that builds this week's program. `make` runs it for you, but you should be able to read every word.

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o window
```

| Piece | Old or new | What it does |
| ----- | ---------- | ------------ |
| `cc` | Old | Runs the compiler, Clang. |
| `-std=c17` | Old | Use the C17 rules. |
| `-Wall -Wextra` | Old | Turn on the warnings. |
| `-I../lib/include` | **New** | Also look for headers in the folder `../lib/include`. |
| `main.c game.c` | Old | Your C files. |
| `../lib/libraylib.a` | **New** | The raylib archive, for the linker. |
| `-framework Cocoa` and six more | **New** | Seven libraries that are part of macOS. |
| `-o window` | Old | Name the finished program `window`. |

Three new pieces. Take them one at a time.

### `-I../lib/include`: where the header is

Your code says:

```c
#include <raylib.h>
```

The compiler has a short list of folders where it looks for headers. `stdio.h` is in one of them. `raylib.h` is not. The switch `-I` (a capital letter i, for "include") adds one more folder to the list.

`../lib/include` is a **relative path**: it starts from the folder you are in. `..` means "the folder above this one". So from `WEEK010`, the path means "go up to `CFZME`, then into `lib`, then into `include`".

```
   CFZME/
   +-- lib/
   |   +-- include/
   |   |   +-- raylib.h      <--- -I../lib/include points here
   |   +-- libraylib.a       <--- ../lib/libraylib.a is this file
   +-- WEEK010/
       +-- main.c            <--- you are here
       +-- game.c
       +-- game.h
```

> **Stop and predict:** what will happen if you leave `-I../lib/include` out of the command? Which tool will complain: the compiler or the linker?

Here is the real answer:

```
In file included from main.c:11:
./game.h:14:10: fatal error: 'raylib.h' file not found
   14 | #include <raylib.h>
      |          ^~~~~~~~~~
1 error generated.
```

The **compiler**. It could not find the header, so it stopped before it compiled a single line of your code. A `fatal error` is one that stops the compiler at once.

> **Look deeper:** in Week 3 you wrote `#include "greet.h"` with quotes, and here it is `#include <raylib.h>` with angle brackets. Quotes say "this header is mine: look in my own folder first". Angle brackets say "this header belongs to a library: look in the list of library folders". `-I` adds to that list.

### `../lib/libraylib.a`: where the code is

The header only promised that `InitWindow` exists. The archive holds the code. You hand the archive to the command exactly as if it were one more `.c` file. The compiler sees that it ends in `.a`, does not try to compile it, and passes it on to the linker.

The linker then does something clever. It does not copy all 27 object files into your program. It takes only the ones your program needs, plus the ones those need.

> **Stop and predict:** leave `../lib/libraylib.a` out. The header is still found. Which tool complains now?

```
Undefined symbols for architecture arm64:
  "_BeginDrawing", referenced from:
      _game_draw in game-77ff65.o
  "_ClearBackground", referenced from:
      _game_draw in game-77ff65.o
  "_CloseWindow", referenced from:
      _game_stop in game-77ff65.o
  "_DrawFPS", referenced from:
      _game_hud in game-77ff65.o
  "_DrawRectangle", referenced from:
      _game_draw_square in game-77ff65.o
  "_DrawText", referenced from:
      _game_hud in game-77ff65.o
      _game_hud in game-77ff65.o
  "_EndDrawing", referenced from:
      _game_draw in game-77ff65.o
  "_GetFrameTime", referenced from:
      _game_frame in game-77ff65.o
  "_InitWindow", referenced from:
      _game_open_window in game-77ff65.o
  "_IsKeyDown", referenced from:
      _game_axis in game-77ff65.o
      _game_axis in game-77ff65.o
      _game_axis in game-77ff65.o
      _game_axis in game-77ff65.o
  "_IsKeyPressed", referenced from:
      _game_use in game-77ff65.o
  "_SetConfigFlags", referenced from:
      _game_open_window in game-77ff65.o
  "_SetTargetFPS", referenced from:
      _game_open_window in game-77ff65.o
  "_TextFormat", referenced from:
      _game_hud in game-77ff65.o
  "_WindowShouldClose", referenced from:
      _game_run in game-77ff65.o
ld: symbol(s) not found for architecture arm64
clang: error: linker command failed with exit code 1 (use -v to see invocation)
```

The **linker**. `ld` is its name. A **symbol** is the linker's word for the name of a function or a variable. Every symbol in that list is a raylib function your code calls. The compiler was happy, because the header declared them all. The linker went looking for their code and found none.

This error message is also a useful map. Read it again: it lists all 15 raylib functions this week's program uses, and under each one, the function of yours that calls it. `_IsKeyDown` is listed four times under `_game_axis`, because `game_axis` calls it four times. (The `-77ff65` in `game-77ff65.o` is a made-up name for a temporary file. Yours will differ.)

> **Watch out:** this is the same error you made on purpose in Week 3 when you left `greet.c` out of the build. "Undefined symbols" always means the same thing: a function was declared and called, but its code was never given to the linker.

### What is a framework?

A **framework** is Apple's word for a library that is part of macOS. Every Mac already has them, in the folder `/System/Library/Frameworks`. You do not give the linker a path to a framework. You give its name after the switch `-framework`, and the linker knows where to look.

raylib does not draw on the screen by magic. To open a window it must ask macOS. To learn that a key went down it must ask macOS. Those requests go to frameworks. So a program that uses raylib must be linked with the frameworks raylib uses.

```
   your code  -->  raylib  -->  macOS frameworks  -->  screen, keyboard,
   (game.c)       (the .a)      (Cocoa, IOKit ...)     speakers, graphics card
```

Here are all seven.

| Framework | What it is for |
| --------- | -------------- |
| `Cocoa` | The Mac's application framework: windows, the menu bar, and the events that say "a key went down" or "the mouse moved" |
| `IOKit` | Talking to hardware: game controllers, and facts about the display |
| `CoreVideo` | The timing of the display: when the screen is ready for the next picture |
| `CoreAudio` | Sound going out to the speakers |
| `OpenGL` | Drawing with the graphics card. raylib draws everything through OpenGL. |
| `QuartzCore` | The layer of the window that the picture is put into |
| `Metal` | Apple's own graphics system. On a Mac, OpenGL itself runs on top of Metal. |

### What happens if you leave a framework out?

Try it. Each row below is a real experiment: the full command with one framework taken away.

| Framework left out | What the linker said |
| ------------------ | -------------------- |
| `Cocoa` | 107 undefined symbols |
| `IOKit` | 22 undefined symbols |
| `QuartzCore` | 1 undefined symbol |
| `CoreVideo`, `CoreAudio`, `OpenGL` or `Metal` | Nothing. On the author's Mac the program still linked. |

Here are the first lines of the error with `IOKit` left out:

```
Undefined symbols for architecture arm64:
  "_IODisplayCreateInfoDictionary", referenced from:
      __glfwPollMonitorsCocoa in libraylib.a[26](cocoa_monitor.m.o)
  "_IOHIDDeviceCopyMatchingElements", referenced from:
      _matchCallback in libraylib.a[25](cocoa_joystick.m.o)
```

Read where the calls come from: `libraylib.a[26](cocoa_monitor.m.o)`. That is object file number 26 inside the archive. The missing function was not called by **your** code. It was called by **raylib's** code. That is why you need the frameworks even though your own files never mention them.

And here is the whole error with `QuartzCore` left out:

```
Undefined symbols for architecture arm64:
  "_OBJC_CLASS_$_CAMetalLayer", referenced from:
       in libraylib.a[27](cocoa_window.m.o)
ld: symbol(s) not found for architecture arm64
clang: error: linker command failed with exit code 1 (use -v to see invocation)
```

One name, and the whole build fails.

Why did the last four frameworks not matter to the linker? Because the linker only checks names that are written into the object files. raylib reaches some parts of macOS in other ways, for example by asking for a function by name while the program is already running. The linker cannot see that. This book keeps all seven on the line for two reasons. The line is then exactly the same as the one in `engine/Makefile`, which builds the finished game. And a build that works "because of how the library happens to be made today" is a build that breaks tomorrow.

### Two ways of linking

Build the program and ask it what it still needs from the Mac. The tool is `otool`, with the switch `-L`:

```
otool -L window
```

```
window:
	/System/Library/Frameworks/Cocoa.framework/Versions/A/Cocoa (compatibility version 1.0.0, current version 24.0.0)
	/System/Library/Frameworks/IOKit.framework/Versions/A/IOKit (compatibility version 1.0.0, current version 275.0.0)
	/System/Library/Frameworks/CoreVideo.framework/Versions/A/CoreVideo (compatibility version 1.2.0, current version 780.2.0)
	/System/Library/Frameworks/CoreAudio.framework/Versions/A/CoreAudio (compatibility version 1.0.0, current version 1.0.0)
	/System/Library/Frameworks/OpenGL.framework/Versions/A/OpenGL (compatibility version 1.0.0, current version 1.0.0)
	/System/Library/Frameworks/QuartzCore.framework/Versions/A/QuartzCore (compatibility version 1.2.0, current version 1223.20.11)
	/System/Library/Frameworks/Metal.framework/Versions/A/Metal (compatibility version 1.0.0, current version 384.7.0)
	/usr/lib/libSystem.B.dylib (compatibility version 1.0.0, current version 1359.40.3)
	/System/Library/Frameworks/AppKit.framework/Versions/C/AppKit (compatibility version 45.0.0, current version 2775.30.113)
	/System/Library/Frameworks/CoreFoundation.framework/Versions/A/CoreFoundation (compatibility version 150.0.0, current version 5027.2.9)
	/System/Library/Frameworks/CoreGraphics.framework/Versions/A/CoreGraphics (compatibility version 64.0.0, current version 2050.2.3)
	/System/Library/Frameworks/CoreServices.framework/Versions/A/CoreServices (compatibility version 1.0.0, current version 1226.0.0)
	/System/Library/Frameworks/Foundation.framework/Versions/C/Foundation (compatibility version 300.0.0, current version 5027.2.9)
	/usr/lib/libobjc.A.dylib (compatibility version 1.0.0, current version 228.0.0)
```

The version numbers on your Mac may differ. Look at what is in the list and what is not.

- The first seven lines are your seven frameworks, in the order you wrote them.
- `libSystem` is where `printf` lives. It has been in every program you have built since Week 1.
- The last few came along because `Cocoa` is built from them.
- **raylib is not in the list.**

raylib is missing because it is no longer a separate thing. Its code was copied into `window`. That is why `window` is 848,984 bytes, when your Week 9 program was a small fraction of that.

| | Static linking | Dynamic linking |
| --- | --- | --- |
| What it means | The library's code is **copied into** your program when you build | Your program only **notes the name** of the library, and macOS joins them when the program starts |
| This week | `libraylib.a` | The seven frameworks |
| Good | The program needs nothing extra to run | The program is small, and every program shares one copy |
| Bad | The program is bigger | The library must be on the Mac that runs it |

**Static linking** is used for raylib, so anyone with a Mac can run your game without installing raylib. **Dynamic linking** is used for the frameworks, which is safe because every Mac has them.

---

## Part 3: A Window

### What is a window?

A **window** is a rectangle of the screen that belongs to your program. macOS draws the title bar and the three colored buttons. Everything inside is yours.

The screen is made of **pixels**: tiny dots, each of which can show one color. A window's size is counted in pixels. This week's window is 1600 pixels wide and 900 pixels tall.

> **Stop and predict:** how many pixels is that in all?

1600 × 900 = 1,440,000. Nearly a million and a half dots, and your program decides the color of every one of them, sixty times a second. You will not set them one by one. You will say "fill this rectangle" and "draw this text", and raylib works out which pixels that means.

### `InitWindow`: open it

```c
InitWindow(1600, 900, "C From Zero - Week 10: A Window");
```

| Argument | Value | Meaning |
| -------- | ----- | ------- |
| `width` | `1600` | How wide the inside of the window is, in pixels |
| `height` | `900` | How tall it is, in pixels |
| `title` | `"C From Zero - Week 10: A Window"` | The words in the title bar. A string, as in Week 9. |

After this one line there is a window on your screen. `InitWindow` also sets up everything raylib needs for drawing, the timer and the keyboard. That is why it must be called **before** any other drawing or input function. Nothing works until the window exists.

### `SetConfigFlags`: ask before you open

```c
SetConfigFlags(FLAG_MSAA_4X_HINT);
```

Some choices about a window can only be made before it is opened. `SetConfigFlags` is how you make them. A **flag** is a yes-or-no choice with a name.

`FLAG_MSAA_4X_HINT` asks for **anti-aliasing**: a way to make slanted edges look smooth. Pixels sit in a square grid, so a slanted line drawn on them looks like a staircase. With anti-aliasing the graphics card works out each edge pixel four times and blends the results, which softens the steps.

```
   without anti-aliasing            with anti-aliasing

            ##                               .#
          ##                               .##.
        ##                               .##.
      ##                               .##.
    ##                                 #.

   hard steps                       the '.' pixels are a blend
                                    of the line and the background
```

The word `HINT` at the end is honest. It is a request. If the graphics card cannot do it, the window opens anyway.

> **Watch out:** this week you draw one square with level and upright edges, and those fall exactly on the pixel grid. So you will see no difference from this line yet. It is here because the finished game opens its window with exactly these lines. From next week on there are slanted edges everywhere.

### `CloseWindow`: give it back

```c
CloseWindow();
```

This closes the window and gives back everything `InitWindow` took. Every `InitWindow` is matched by one `CloseWindow`, at the very end of the program.

### A window that will not stay

You now know enough to open a window. Here is the smallest program that does:

```c
#include <raylib.h>

int main(void)
{
    InitWindow(1600, 900, "Hello");
    CloseWindow();
    return 0;
}
```

It is correct, and it is useless. The window opens, and on the very next line it closes. The program reaches the end of `main` and stops, as every program does.

A program that shows a window must **not** reach the end until the user says so. It needs a loop.

---

## Part 4: The Game Loop

### What is a frame?

Take a pad of paper. Draw a ball on the first sheet. On the next sheet, draw it a little to the right. Do it again on fifty sheets. Now flick through the pad with your thumb. The ball moves.

Nothing really moved. You looked at fifty still pictures, quickly. That is how every film and every game works.

A **frame** is one still picture of the game. The game draws a frame, shows it, then draws the next one with everything moved a tiny bit.

```
   frame 1          frame 2          frame 3          frame 4
  +----------+     +----------+     +----------+     +----------+
  |          |     |          |     |          |     |          |
  | []       |     |   []     |     |     []   |     |       [] |
  |          |     |          |     |          |     |          |
  +----------+     +----------+     +----------+     +----------+
       shown one after another, 60 every second: the square "moves"
```

### What is the game loop?

The **game loop** is the loop that makes one frame each time round. It is a `while` loop, the kind you met in Week 5. Here is the real one from this week's code, and from the finished game. They are the same four lines.

```c
void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}
```

Read it aloud: "while the window should **not** close, run one frame". The `!` is "not", from Week 4.

In Week 5 your loops counted to a number and stopped. This loop does not count. It does not know how many times it will go round. It asks one question before every frame, and it stops when the answer changes.

### `WindowShouldClose`: the question

`WindowShouldClose` returns true in two cases:

| What the user did | What happens |
| ----------------- | ------------ |
| Clicked the red close button of the window | `WindowShouldClose()` returns true |
| Pressed the **Esc** key | `WindowShouldClose()` returns true |
| Anything else | It returns false, and the loop goes round again |

Its declaration in `raylib.h` is:

```c
RLAPI bool WindowShouldClose(void);                               // Check if application should close (KEY_ESCAPE pressed or windows close icon clicked)
```

The return type is `bool`. You saw this word once, in a note in Week 4. A **`bool`** is a type with only two values: `true`, which is the number 1, and `false`, which is the number 0. So you can put a `bool` straight into an `if` or a `while`, as you would an `int` flag.

### What happens inside one frame?

A game does three jobs every frame, always in this order.

```
        +-----------------------------------------------+
        |                                               |
        v                                               |
   +---------+       +----------+       +--------+      |
   |  INPUT  | ----> |  UPDATE  | ----> |  DRAW  | -----+
   +---------+       +----------+       +--------+
   Which keys        Change the         Show the
   are down?         numbers.           numbers.
```

| Job | The question it answers | This week |
| --- | ----------------------- | --------- |
| **Input** | What is the player doing? | Are the arrow keys down? Was Space tapped? |
| **Update** | What do the numbers become? | Move the square's `x` and `y`. Swap its color. |
| **Draw** | What does the player see? | Wipe the window. Draw the square. Draw the text. |

To **update** is to change the values that describe the game. To **draw** is to turn those values into a picture.

The two are kept strictly apart. The update never draws. The draw never changes a number. This one habit is what keeps a big game readable, and you will see it in every week from here to the end.

### Drawing one frame

Every frame is drawn between two calls, with a wipe at the start:

```c
BeginDrawing();
ClearBackground(GAME_BG);
/* ... draw things here ... */
EndDrawing();
```

| Call | What it does |
| ---- | ------------ |
| `BeginDrawing()` | "I am about to draw a frame." |
| `ClearBackground(color)` | Fill the whole window with one color. This wipes away the last frame. |
| `EndDrawing()` | "The frame is finished. Show it." Then wait, if the frame was quick, so that the game keeps to its speed. |

Think of a whiteboard. `ClearBackground` wipes it. The draw calls write on it. `EndDrawing` turns it round to face the class.

> **Stop and predict:** what would you see if you took out the `ClearBackground` line and then moved the square?

Nothing would wipe the old picture, so the old squares would stay where they were. The moving square would leave a smear behind it. Exercise 5 asks you to try it.

> **Look deeper:** the comment on `EndDrawing` in `raylib.h` says "swap buffers (double buffering)". A **buffer** here is a block of memory that holds one picture. raylib keeps two. You draw on one that is hidden, while the other is on the screen. `EndDrawing` swaps them. That is why you never see a half-drawn frame.

### The same loop you already know

Put the pieces together and a windowed program has this shape:

```
   open the window                    InitWindow
   WHILE the window should not close  WindowShouldClose
       input                          IsKeyDown, IsKeyPressed
       update                         change the numbers
       draw                           BeginDrawing ... EndDrawing
   close the window                   CloseWindow
```

You read `game_run` and `game_frame` back in Week 5, as an example of a `while` loop. Now you can run them.

---

## Part 5: Frames Per Second and Delta Time

### What is FPS?

**FPS** stands for **frames per second**: how many frames the game draws each second. It is also called the **frame rate**.

| FPS | What it looks like |
| --- | ------------------ |
| 10 | Jerky. You can see each picture. |
| 30 | Acceptable. Many console games run at 30. |
| 60 | Smooth. The normal goal for a game. |

### `SetTargetFPS`: ask for a steady speed

```c
SetTargetFPS(60);
```

Your Mac could draw this week's frame thousands of times a second. That would waste power and warm the Mac for nothing. `SetTargetFPS(60)` tells raylib to aim for 60 frames a second and no more.

> **Stop and predict:** if there are 60 frames in one second, how long may each frame take? Give the answer in milliseconds. (A **millisecond** is a thousandth of a second.)

1 second ÷ 60 = 0.016667 seconds = 16.667 milliseconds. When the program starts, raylib prints that very number in the Terminal:

```
INFO: TIMER: Target time per frame: 16.667 milliseconds
```

If your frame is ready in 1 millisecond, `EndDrawing` waits the other 15.667. That wait is how the speed is held.

> **Watch out:** it is a **target**, not a promise. If a frame takes 40 milliseconds to make, raylib cannot give the time back. And the measured rate is rarely exactly 60. The screenshots at the end of this week show 56 and 57.

### What is delta time?

**Delta time** is the time that went by since the last frame, in seconds. "Delta" is the Greek letter Δ, which mathematicians use to mean "the change in". Programmers shorten it to **`dt`**.

raylib measures it for you:

```c
float dt = GetFrameTime();
```

| Frame rate | `dt` (seconds) | In milliseconds |
| ---------- | -------------- | --------------- |
| 30 FPS | 0.033333 | 33.3 |
| 60 FPS | 0.016667 | 16.7 |
| 120 FPS | 0.008333 | 8.3 |

`dt` is always a small number, and it is a `float`, because it is a fraction of a second.

### Why movement is multiplied by `dt`

This is the most important idea of the week. Take your time with it.

Say you want the square to move right. The simple way is to add a fixed number of pixels every frame:

```c
game->x += 5.0f;      /* WRONG: 5 pixels per FRAME */
```

On your Mac at 60 FPS, that is 5 × 60 = 300 pixels every second. Now a friend runs your game on an older Mac that manages only 30 FPS. And another friend has a fast screen that runs at 120.

| Mac | FPS | Pixels per frame | Pixels per **second** |
| --- | --- | ---------------- | --------------------- |
| Old | 30 | 5 | 150 |
| Yours | 60 | 5 | 300 |
| Fast | 120 | 5 | 600 |

The same game runs at half speed on one Mac and double speed on another. In a race, the player with the fastest Mac wins. That is a broken game.

The fix is to stop thinking in pixels **per frame** and to think in pixels **per second**. Decide that the square moves at 400 pixels per second. Then, each frame, move it by the speed times the time that went by:

```c
game->x += 400.0f * dt;      /* RIGHT: 400 pixels per SECOND */
```

| Mac | FPS | `dt` | Pixels per frame (400 × `dt`) | Pixels per **second** |
| --- | --- | ---- | ----------------------------- | --------------------- |
| Old | 30 | 0.033333 | 13.33 | 13.33 × 30 = 400 |
| Yours | 60 | 0.016667 | 6.67 | 6.67 × 60 = 400 |
| Fast | 120 | 0.008333 | 3.33 | 3.33 × 120 = 400 |

The slow Mac takes fewer, bigger steps. The fast Mac takes more, smaller steps. All three squares cover the same distance in the same time.

```
   one second on the old Mac (30 frames):
   |----|----|----|----|-- ... --|----|     30 big steps  = 400 pixels

   one second on the fast Mac (120 frames):
   |-|-|-|-|-|-|-|-|-|-|-|- ... -|-|-|-|   120 small steps = 400 pixels
```

It is the rule you already know from a car journey: **distance = speed × time**. A car at 60 miles per hour for half an hour goes 30 miles. A square at 400 pixels per second for 0.016667 seconds goes 6.67 pixels.

> **Stop and predict:** the window is 1600 pixels wide and the square is 80 wide. At 400 pixels per second, how long does the square take to go from the left edge to the right edge?

The square's left edge travels from 0 to 1600 - 80 = 1520. And 1520 ÷ 400 = 3.8 seconds. On every Mac.

> **Look deeper:** on the very first frame there is no "last frame" to measure from, so `GetFrameTime()` returns 0. The square moves 400 × 0 = 0 pixels on that frame. Nothing breaks. You will see that zero in LLDB in Week 10a.

### The rule

Anything that changes **over time** is multiplied by `dt`: a position, an angle, a timer, a door sliding open. Anything that happens **once** is not: a color swap on a key tap, a score going up by one.

---

## Part 6: Screen Coordinates

### Where is (0, 0)?

To draw something you must say where. A place on the screen is given by two numbers, `x` and `y`, counted in pixels. Together they are the **screen coordinates** of a point.

In math class, y grows **upward**. On a screen it is the other way. The **origin**, the point (0, 0), is the **top-left** corner. `x` grows to the right. `y` grows **downward**.

```
     (0,0) ------------------------- x grows this way ---------> (1599,0)
       +----------------------------------------------------------+
       |                                                          |
       |                                                          |
   y   |                      (800,450)                           |
 grows |                          .   the middle                  |
 this  |                                                          |
  way  |                                                          |
   |   |                                                          |
   v   +----------------------------------------------------------+
     (0,899)                                                 (1599,899)
```

It is the same order in which you read a page: start at the top left, go right along a line, and move down to the next line.

| Point | x | y |
| ----- | - | - |
| Top-left corner | 0 | 0 |
| Top-right corner | 1599 | 0 |
| Bottom-left corner | 0 | 899 |
| The middle | 800 | 450 |

The last pixel across is 1599, not 1600, for the same reason the last element of an array of 1600 is number 1599: counting starts at 0.

> **Watch out:** "move the square **up**" means make `y` **smaller**. Everybody gets this backwards at least once.

### Where is a rectangle?

A rectangle is placed by its **top-left corner**, and then given a width and a height.

```
            x = 760
               |
               v
   y = 410 --> +----------+  ^
               |          |  |
               |  square  |  | 80
               |          |  |
               +----------+  v
               <--- 80 --->

   the square covers x from 760 to 840, and y from 410 to 490
```

So the square's `x` and `y` are **not** its middle. They are its top-left corner. That matters twice this week.

### Putting the square in the middle

To center a thing, the empty space must be the same on both sides. The window is 1600 wide and the square is 80 wide, so 1600 - 80 = 1520 pixels are left over. Half go on the left.

| | Sum | Result |
| --- | --- | ------ |
| `x` | (1600 - 80) ÷ 2 | 760 |
| `y` | (900 - 80) ÷ 2 | 410 |

Check it against the diagram above. The square runs from 760 to 840. The middle of that is 800, which is the middle of the window.

### Keeping the square inside the window

Nothing stops `x` from becoming -500 or 9000. The square would simply be drawn where you cannot see it. To keep it in view, `x` must stay between two limits.

```
   x = 0                                                  x = 1520
   |                                                          |
   v                                                          v
   +----------+-----------------------------------------------+----------+
   |  square  |                                               |  square  |
   +----------+-----------------------------------------------+----------+
   0                                                                  1600

   The lowest x is 0. The highest x is 1520, NOT 1600,
   because x is the LEFT edge, and the square is 80 wide.
```

| | Lowest | Highest | Why the highest |
| --- | ------ | ------- | --------------- |
| `x` | 0 | 1520 | 1600 - 80 |
| `y` | 0 | 820 | 900 - 80 |

Holding a value between a lowest and a highest limit is called **clamping** it. A **clamp** is three lines:

```c
if (value < low) return low;
if (value > high) return high;
return value;
```

If the value is too small, hand back the low limit. If it is too big, hand back the high limit. If it is fine, hand it back as it is.

| `value` | `low` | `high` | Result |
| ------- | ----- | ------ | ------ |
| 800 | 0 | 1520 | 800 |
| 1700 | 0 | 1520 | 1520 |
| -25 | 0 | 1520 | 0 |

You will use this small function for the rest of the book. Next week it holds a camera between a nearest and a farthest distance. In Week 12 it stops the player from looking further up than straight up.

---

## Part 7: Color, Shapes and Text

### What is a `Color`?

Every pixel is lit by three tiny lights: one red, one green and one blue. Any color you can see on a screen is a mix of those three.

raylib holds a color in a `struct`, the tool from Week 7. Here it is, copied from `raylib.h`:

```c
typedef struct Color {
    unsigned char r;        // Color red value
    unsigned char g;        // Color green value
    unsigned char b;        // Color blue value
    unsigned char a;        // Color alpha value
} Color;
```

Four fields. Each is an `unsigned char`: one byte, holding a whole number from 0 to 255.

| Field | Meaning | 0 is | 255 is |
| ----- | ------- | ---- | ------ |
| `r` | Red | No red | Full red |
| `g` | Green | No green | Full green |
| `b` | Blue | No blue | Full blue |
| `a` | **Alpha**: how solid the color is | Invisible | Fully solid |

You make a `Color` the way you made any struct in Week 7, with the values in braces, in the order of the fields:

```c
Color red = { 255, 0, 0, 255 };
```

| Color | r | g | b | a |
| ----- | - | - | - | - |
| Black | 0 | 0 | 0 | 255 |
| White | 255 | 255 | 255 | 255 |
| Pure red | 255 | 0 | 0 | 255 |
| Yellow (red and green light together) | 255 | 255 | 0 | 255 |

> **Look deeper:** in Week 9 you learned that a `char` is one byte and that a byte is a number. A `Color` is four bytes side by side. There is nothing more to it. You will see those four bytes in LLDB.

### The four colors of this book

This week's program uses the four colors of the book's cover and slides.

| Name in the code | Where it is used | r | g | b | Web code |
| ---------------- | ---------------- | - | - | - | -------- |
| `GAME_BG` | The background | 10 | 14 | 20 | `#0a0e14` |
| `GAME_CYAN` | The square | 25 | 227 | 255 | `#19e3ff` |
| `GAME_PINK` | The square after Space | 255 | 46 | 139 | `#ff2e8b` |
| `GAME_GREEN` | The text | 47 | 255 | 138 | `#2fff8a` |

A **web code** such as `#19e3ff` is the same three numbers written in **hexadecimal**, the base-16 way of writing numbers, two digits for each color. `19` is red, `e3` is green and `ff` is blue. In base 16, `ff` is 15 × 16 + 15 = 255, and `19` is 1 × 16 + 9 = 25. You do not need to do that sum by hand. You only need to know that a designer's `#19e3ff` and your `{ 25, 227, 255, 255 }` are one and the same color.

Look at `GAME_BG`: 10, 14, 20. All three are close to 0, so it is nearly black. Blue is a little higher than the others, so it is a very dark blue.

### `DrawRectangle`

```c
DrawRectangle(760, 410, 80, 80, GAME_CYAN);
```

| Argument | Value | Meaning |
| -------- | ----- | ------- |
| `posX` | 760 | The x of the top-left corner |
| `posY` | 410 | The y of the top-left corner |
| `width` | 80 | How wide, in pixels |
| `height` | 80 | How tall, in pixels |
| `color` | `GAME_CYAN` | The color to fill it with |

The first four are `int`. A pixel is a whole thing: there is no pixel number 760.5.

### `DrawText`

You met this at the end of Week 9.

```c
DrawText("Hello", 20, 20, 20, GAME_GREEN);
```

| Argument | Value | Meaning |
| -------- | ----- | ------- |
| `text` | `"Hello"` | The string to draw |
| `posX` | 20 | The x of the top-left corner of the text |
| `posY` | 20 | The y of the top-left corner of the text |
| `fontSize` | 20 | How tall the letters are, in pixels |
| `color` | `GAME_GREEN` | The color of the letters |

raylib has a simple built-in font, so you need no font file.

### `TextFormat`: text with numbers in it

`DrawText` draws a string. But the square's position is two `float` values, not a string. `TextFormat` builds the string:

```c
TextFormat("x: %.0f  y: %.0f  frame: %d", game->x, game->y, game->frames)
```

It works like `printf`, with the same placeholders. But it prints nothing. It hands back a `const char *` that points at the finished text, kept in a buffer inside raylib. You hand that pointer straight to `DrawText`.

| Placeholder | Takes | Shows |
| ----------- | ----- | ----- |
| `%.0f` | A `float` | The number with **no** digits after the point: 760, not 760.000000 |
| `%d` | An `int` | A whole number |

It is last week's `snprintf`, with the buffer looked after for you.

> **Watch out:** the text is built fresh **every frame**. It has to be, because the numbers change every frame. A frame is a new picture from nothing.

### `DrawFPS`

```c
DrawFPS(20, 80);
```

This draws the frame rate raylib has measured, such as `60 FPS`, with its top-left corner at (20, 80). It takes no color: raylib picks one itself. It is the quickest way to see whether your game is keeping to its speed.

### Draw order

raylib draws in the order you call it, and a later thing covers an earlier thing, like paint.

```
   1. ClearBackground     the whole window, dark
   2. the square          on top of the background
   3. the text            on top of the square
```

This week's code draws the square **before** the text. So if you move the square up into the top-left corner, the text stays readable on top of it. Draw them the other way round and the square would hide the words.

---

## Part 8: The Keyboard

### Two questions you can ask about a key

raylib lets you ask about any key in two different ways.

| Function | Its question | True for how long |
| -------- | ------------ | ----------------- |
| `IsKeyDown(key)` | "Is this key held down **right now**?" | Every frame, for as long as you hold it |
| `IsKeyPressed(key)` | "Did this key go down **on this frame**?" | One frame only, however long you hold it |

Here is one key press, held for six frames, seen frame by frame:

```
   frame           1    2    3    4    5    6    7    8    9
   the key              [=========== held ===========]

   IsKeyDown       0    1    1    1    1    1    1    0    0
   IsKeyPressed    0    1    0    0    0    0    0    0    0
                        ^
                        the one frame on which the key went down
```

| You want | Use | Why |
| -------- | --- | --- |
| To move while a key is held | `IsKeyDown` | The move must happen on **every** frame of the hold |
| To do a thing once per tap | `IsKeyPressed` | The thing must happen on **one** frame only |

> **Stop and predict:** this week the Space bar swaps the square's color. Suppose you used `IsKeyDown` for that by mistake, and held Space for half a second. At 60 FPS, how many times would the color swap?

Half a second is 30 frames, so 30 swaps. The square would flicker between the two colors, and which one it ended on would be luck. With `IsKeyPressed` it swaps once.

### Names for keys

Each key has a name in `raylib.h`:

| Name | Key | The number behind the name |
| ---- | --- | -------------------------- |
| `KEY_RIGHT` | Right arrow | 262 |
| `KEY_LEFT` | Left arrow | 263 |
| `KEY_DOWN` | Down arrow | 264 |
| `KEY_UP` | Up arrow | 265 |
| `KEY_W`, `KEY_A`, `KEY_S`, `KEY_D` | The letter keys | 87, 65, 83, 68 |
| `KEY_SPACE` | Space bar | 32 |
| `KEY_ESCAPE` | Esc | 256 |

A key name is just a whole number with a readable label, so you can store one in an `int`. In `raylib.h` the names are made with the word `enum`, which is C's way of giving names to a list of whole numbers.

> **Look deeper:** look at the letter keys. `KEY_A` is 65, and in Week 9 you learned that `'A'` is 65. `KEY_SPACE` is 32, and a space character is 32. That is no accident. For the keys that type a character, raylib uses the ASCII number of that character.

### Two keys for one direction

Many players like the arrow keys. Many like W, A, S and D. This week's game takes both. The `||` operator from Week 4 means "or":

```c
if (IsKeyDown(KEY_LEFT) || IsKeyDown(KEY_A)) axis -= 1.0f;
```

"If the Left arrow is down, **or** the A key is down."

### A direction as a number

Left and right are opposites along one line. That line is called an **axis**. This week's code turns the keys of one axis into a single number:

| Keys held | The number |
| --------- | ---------- |
| Neither | 0 |
| Only the "negative" key (Left, or Up) | -1 |
| Only the "positive" key (Right, or Down) | +1 |
| Both at once | -1 + 1 = 0 |

It starts at 0, subtracts 1 for one side and adds 1 for the other. Holding both sides cancels out, and the square stands still, which is what a player expects.

Then the move is one multiplication:

```
   new x  =  old x  +  direction  ×  speed  ×  dt
                         -1, 0, +1    400      about 0.0167
```

If the direction is 0, the whole product is 0 and `x` does not change. No `if` is needed.

Why are **Left** and **Up** the negative keys? Look back at Part 6. `x` grows to the right, so left is less. `y` grows downward, so up is less.

---

## Part 9: The Code of This Week

This week's program is called `window`. It is five files in the `WEEK010` folder.

| File | What it holds |
| ---- | ------------- |
| `game.h` | The sizes, the `Game` struct, and the three functions `main` may call |
| `game.c` | Everything else: the window, the loop, the input, the update and the draw |
| `main.c` | `main`, six lines long |
| `Makefile` | The build, for `make` |
| `build.sh` | The same build, as a script |

The three files `game.h`, `game.c` and `main.c` are the start of the real game. From now until the end of the book they keep these names, and every week adds to them.

```
   main.c                 game.c
   +-------------+        +-----------------------------------------------+
   | main        |        | game_start --> game_open_window, game_reset   |
   |  game_start | -----> |                                               |
   |  game_run   | -----> | game_run ----> game_frame                     |
   |  game_stop  | -----> |                  |--> game_update             |
   +-------------+        |                  |      |--> game_move        |
                          |                  |      |      |--> game_axis |
                          |                  |      |      |--> game_clamp|
                          |                  |      |--> game_use         |
                          |                  |--> game_draw               |
                          |                         |--> game_draw_square |
                          |                         |--> game_hud         |
                          | game_stop                                     |
                          +-----------------------------------------------+
```

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 10: a window, a game loop, and one
 *       square that the keyboard moves.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

/** How wide the window is, in pixels. */
#define GAME_WIDTH 1600
/** How tall the window is, in pixels. */
#define GAME_HEIGHT 900
/** How long each side of the square is, in pixels. */
#define SQUARE_SIZE 80
/** How fast the square moves, in pixels per second. */
#define SQUARE_SPEED 400.0f

/** @brief Everything the running game holds. */
typedef struct Game {
    float x;     // The square's left edge, in pixels from the window's left.
    float y;     // The square's top edge, in pixels from the window's top.
    int pink;    // One while the square is pink, zero while it is cyan.
    int frames;  // How many frames have been run so far.
} Game;

/**
 * @brief Open the window and put the square at its start.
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
 * @brief Close the window and print how many frames were run.
 * @param game The game to stop.
 * @return Nothing.
 */
void game_stop(Game *game);

#endif /* GAME_H */
```

### Breaking Down the Code: `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: game.h
 * Desc: The game as it stands in Week 10: a window, a game loop, and one
 *       square that the keyboard moves.
 * Created: 2026-12-30
 */

```

The file header that every file of the book carries. `Desc` says in one sentence what the file is for.

```c
#ifndef GAME_H
#define GAME_H
```

The include guard from Week 3. If this header is pasted into a file twice, the second copy is skipped. The matching `#endif` is the last line.

```c
#include <raylib.h>
```

The one line that brings in all of raylib: 619 function declarations, the `Color` struct, and the key names. It is in the header, not only in `game.c`, so that any file that includes `game.h` gets raylib too. Without this line, every raylib name in the program would be unknown to the compiler.

```c
/** How wide the window is, in pixels. */
#define GAME_WIDTH 1600
/** How tall the window is, in pixels. */
#define GAME_HEIGHT 900
```

Two named constants for the size of the window. They are used in two places: once to open the window, and once to work out how far the square may go. If the numbers were typed twice, one day somebody would change one and forget the other, and the square would stop short of the edge or run off it.

```c
/** How long each side of the square is, in pixels. */
#define SQUARE_SIZE 80
```

The square is 80 pixels wide and 80 tall. One number serves for both, which is what makes it a square.

```c
/** How fast the square moves, in pixels per second. */
#define SQUARE_SPEED 400.0f
```

The speed. Read its comment: pixels per **second**, not per frame. The `.0f` makes it a `float`, because it will be multiplied by `dt`, which is a `float`.

```c
/** @brief Everything the running game holds. */
typedef struct Game {
```

This begins the struct that holds the whole game. This week the whole game is four numbers. In the finished game the struct of this same name has 23 fields: the player, the doors, the drones, the score. It grows a little every week.

```c
    float x;     // The square's left edge, in pixels from the window's left.
    float y;     // The square's top edge, in pixels from the window's top.
```

Where the square is. These are `float`, not `int`, and that is on purpose. At 60 FPS the square moves 6.67 pixels a frame. If `x` were an `int`, the .67 would be thrown away on every frame, and the square would move to the right at 360 pixels per second, not 400. The position is kept exact as a `float`, and it is turned into whole pixels only at the moment of drawing.

```c
    int pink;    // One while the square is pink, zero while it is cyan.
```

A flag, as in Week 4: an `int` that is only ever 0 or 1.

```c
    int frames;  // How many frames have been run so far.
} Game;
```

A counter that goes up by one each frame. The last line ends the struct and names the type `Game`.

```c
void game_start(Game *game);
void game_run(Game *game);
void game_stop(Game *game);
```

The three public functions, each with its Doxygen comment above it: begin, loop, end. Each takes a `Game *`, a pointer to the game, as in Week 8, so that it can change the real game and not a copy. These three declarations are **identical** to the ones in the finished game's `game.h`.

`game.c` has fourteen functions. Only these three are in the header. The other eleven are private helpers.

```c
#endif /* GAME_H */
```

The end of the include guard.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 10: a window, a game loop, and one
 *       square that the keyboard moves.
 * Created: 2026-12-30
 */

#include "game.h"

#include <stdio.h>

/** The color the window is wiped to at the start of every frame. */
static const Color GAME_BG = { 10, 14, 20, 255 };

/** The color of the square as it starts. */
static const Color GAME_CYAN = { 25, 227, 255, 255 };

/** The color of the square after the space bar is pressed. */
static const Color GAME_PINK = { 255, 46, 139, 255 };

/** The color of the text on the screen. */
static const Color GAME_GREEN = { 47, 255, 138, 255 };

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(GAME_WIDTH, GAME_HEIGHT, "C From Zero - Week 10: A Window");
    SetTargetFPS(60);
}

/**
 * @brief Put the square back in the middle of the window, cyan, at frame zero.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    game->x = (GAME_WIDTH - SQUARE_SIZE) / 2.0f;
    game->y = (GAME_HEIGHT - SQUARE_SIZE) / 2.0f;
    game->pink = 0;
    game->frames = 0;
}

/**
 * @brief Read two pairs of opposite keys as one direction.
 * @param back_a The first key that means the negative direction.
 * @param back_b The second key that means the negative direction.
 * @param on_a The first key that means the positive direction.
 * @param on_b The second key that means the positive direction.
 * @return Minus one, zero or plus one.
 */
static float game_axis(int back_a, int back_b, int on_a, int on_b)
{
    float axis = 0.0f;
    if (IsKeyDown(back_a) || IsKeyDown(back_b)) axis -= 1.0f;
    if (IsKeyDown(on_a) || IsKeyDown(on_b)) axis += 1.0f;
    return axis;
}

/**
 * @brief Hold a value between a lowest and a highest value.
 * @param value The value to hold.
 * @param low The lowest value allowed.
 * @param high The highest value allowed.
 * @return The value, or the nearer limit if it was outside them.
 */
static float game_clamp(float value, float low, float high)
{
    if (value < low) return low;
    if (value > high) return high;
    return value;
}

/**
 * @brief Move the square with the arrow keys or WASD, then hold it in the window.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_move(Game *game, float dt)
{
    float step = SQUARE_SPEED * dt;
    game->x += game_axis(KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D) * step;
    game->y += game_axis(KEY_UP, KEY_W, KEY_DOWN, KEY_S) * step;
    game->x = game_clamp(game->x, 0.0f, GAME_WIDTH - SQUARE_SIZE);
    game->y = game_clamp(game->y, 0.0f, GAME_HEIGHT - SQUARE_SIZE);
}

/**
 * @brief On the space bar, swap the square between cyan and pink.
 * @param game The game to act on.
 * @return Nothing.
 */
static void game_use(Game *game)
{
    if (!IsKeyPressed(KEY_SPACE)) return;
    game->pink = !game->pink;
}

/**
 * @brief Advance the game one frame.
 * @param game The game to advance.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_update(Game *game, float dt)
{
    game_move(game, dt);
    game_use(game);
    game->frames++;
}

/**
 * @brief Draw the square where it is now, in the color it has now.
 * @param game The game holding the square.
 * @return Nothing.
 */
static void game_draw_square(Game *game)
{
    Color color = GAME_CYAN;
    if (game->pink) color = GAME_PINK;
    DrawRectangle((int)game->x, (int)game->y, SQUARE_SIZE, SQUARE_SIZE, color);
}

/**
 * @brief Draw the screen overlay: the controls, the numbers and the frame rate.
 * @param game The game to read the numbers from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    DrawText("Arrows or WASD move, Space changes color, Esc quits", 20, 20, 20, GAME_GREEN);
    DrawText(TextFormat("x: %.0f  y: %.0f  frame: %d", game->x, game->y, game->frames),
             20, 50, 20, GAME_GREEN);
    DrawFPS(20, 80);
}

/**
 * @brief Draw one whole frame: the background, the square, then the text.
 * @param game The game to draw.
 * @return Nothing.
 */
static void game_draw(Game *game)
{
    BeginDrawing();
    ClearBackground(GAME_BG);
    game_draw_square(game);
    game_hud(game);
    EndDrawing();
}

/**
 * @brief Run one frame: advance the game, then draw it.
 * @param game The game to run.
 * @return Nothing.
 */
static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}

void game_start(Game *game)
{
    game_open_window();
    game_reset(game);
}

void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}

void game_stop(Game *game)
{
    CloseWindow();
    printf("Frames run: %d\n", game->frames);
}
```

### Breaking Down the Code: `game.c`

```c
#include "game.h"

#include <stdio.h>
```

The file's own header comes first, then a blank line, then the system headers. `game.h` brings in raylib. `stdio.h` is here for one call to `printf`, in the last function of the file.

```c
/** The color the window is wiped to at the start of every frame. */
static const Color GAME_BG = { 10, 14, 20, 255 };
```

This makes one `Color` named `GAME_BG`, with red 10, green 14, blue 20 and alpha 255. Two words stand in front of it, both from Week 6. `static` at the top of a file means "only this file may use it". `const` means "nothing may change it". Together they make a private constant. It is written outside every function, so every function in the file can use it.

```c
/** The color of the square as it starts. */
static const Color GAME_CYAN = { 25, 227, 255, 255 };

/** The color of the square after the space bar is pressed. */
static const Color GAME_PINK = { 255, 46, 139, 255 };

/** The color of the text on the screen. */
static const Color GAME_GREEN = { 47, 255, 138, 255 };
```

The other three colors of the palette, made the same way. Giving a color a name means the drawing code can say `GAME_CYAN` and not four numbers that nobody can read. To change the look of the whole program, you change these four lines.

> **Look deeper:** why are these `static const` variables and not `#define`s like `GAME_WIDTH`? A `#define` is plain text that is pasted in. A `Color` is a struct, and a struct needs a type. A `const` variable has one. The finished game does the same for the place of its exit: `static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };`.

**`game_open_window`**

```c
static void game_open_window(void)
{
```

`static` in front of a function means only this file may call it, as you learned in Week 5. The function takes nothing and returns nothing. Its Doxygen comment sits right above it, because a private function has no place in the header.

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT);
```

Ask for smooth edges. This must come before the window is opened. Put it after `InitWindow` and it is too late: the window already exists, without the choice.

```c
    InitWindow(GAME_WIDTH, GAME_HEIGHT, "C From Zero - Week 10: A Window");
```

Open a window 1600 pixels wide and 900 tall, with that title. From this line on, there is a window on the screen and every other raylib function may be used.

```c
    SetTargetFPS(60);
}
```

Ask for 60 frames a second. Without this line the loop would run as fast as the Mac can go. The game would still be correct, because every move is multiplied by `dt`. But the Mac would work flat out to draw thousands of frames that no screen can show.

**`game_reset`**

```c
static void game_reset(Game *game)
{
    game->x = (GAME_WIDTH - SQUARE_SIZE) / 2.0f;
    game->y = (GAME_HEIGHT - SQUARE_SIZE) / 2.0f;
```

Put the square in the middle. `game` is a pointer, so its fields are reached with `->`, the arrow from Week 8. The sums are the ones from Part 6: (1600 - 80) ÷ 2 = 760 and (900 - 80) ÷ 2 = 410.

Look at the `2.0f`. In Week 6 you learned that an `int` divided by an `int` throws the fraction away. Dividing by the `float` `2.0f` keeps it. Here 1520 ÷ 2 has no fraction, so both ways would give 760. But change `SQUARE_SIZE` to 75 and the true answer is 762.5. With `2.0f` you get it.

```c
    game->pink = 0;
    game->frames = 0;
}
```

Start cyan, and start the frame counter at zero. This function matters more than it looks. `main` makes its `Game` variable without giving it values, so until `game_reset` runs, all four fields hold whatever was left in that memory. In Week 10a you will see that garbage for yourself.

**`game_axis`**

```c
static float game_axis(int back_a, int back_b, int on_a, int on_b)
{
```

This is the "direction as a number" from Part 8. It takes four key names. They are `int` parameters, because a key name is a whole number. `back_a` and `back_b` are the two keys for the negative direction. `on_a` and `on_b` are the two for the positive direction. It returns a `float`: -1, 0 or +1.

```c
    float axis = 0.0f;
```

Start from 0, which means "no direction".

```c
    if (IsKeyDown(back_a) || IsKeyDown(back_b)) axis -= 1.0f;
```

If either of the negative keys is held down, take 1 away. `IsKeyDown`, not `IsKeyPressed`: the move must go on for as long as the key is held.

```c
    if (IsKeyDown(on_a) || IsKeyDown(on_b)) axis += 1.0f;
    return axis;
}
```

If either of the positive keys is held, add 1. Then hand the result back. If keys on both sides are down, both lines run: 0 - 1 + 1 = 0.

Why is this a function at all? Because it is needed twice: once for left and right, and once for up and down. Define once, call many times.

**`game_clamp`**

```c
static float game_clamp(float value, float low, float high)
{
    if (value < low) return low;
    if (value > high) return high;
    return value;
}
```

The clamp from Part 6. Remember from Week 3 that `return` ends the function at once. So if the first test is true, the other two lines never run. Only a value that passes both tests reaches the last line and is handed back unchanged.

**`game_move`**

```c
static void game_move(Game *game, float dt)
{
    float step = SQUARE_SPEED * dt;
```

`step` is how far the square may move on **this** frame: speed × time. At 60 FPS that is 400 × 0.016667 = 6.67 pixels. This is the line that makes the game run at the same speed on every Mac.

```c
    game->x += game_axis(KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D) * step;
```

Read it from the inside out. `game_axis` looks at Left and A on one side, Right and D on the other, and gives -1, 0 or +1. That is multiplied by `step`. The result is added to `x`. So: Right held, `x` grows by 6.67. Left held, `x` shrinks by 6.67. Neither, `x` gets 0 added and stays put.

```c
    game->y += game_axis(KEY_UP, KEY_W, KEY_DOWN, KEY_S) * step;
```

The same for `y`. **Up** and W are the negative keys here, because y grows downward: to go up the screen, `y` must get smaller.

```c
    game->x = game_clamp(game->x, 0.0f, GAME_WIDTH - SQUARE_SIZE);
    game->y = game_clamp(game->y, 0.0f, GAME_HEIGHT - SQUARE_SIZE);
}
```

Now hold the square inside the window. `x` may be anything from 0 to 1600 - 80 = 1520. `y` may be anything from 0 to 900 - 80 = 820. The order of the lines matters: move first, clamp second. Then by the end of the function the square is always inside. Without these two lines you could drive the square off the edge and lose it.

> **Look deeper:** hold Right and Down together. The square moves 6.67 pixels right **and** 6.67 pixels down in one frame. By the Pythagorean theorem the slanted distance is the square root of (6.67 × 6.67 + 6.67 × 6.67), which is about 9.43 pixels. So the square goes about 41% faster on a slant than along a straight line. Many real games have had this flaw. Exercise 6 asks you to fix it.

**`game_use`**

```c
static void game_use(Game *game)
{
    if (!IsKeyPressed(KEY_SPACE)) return;
```

"If Space did **not** go down on this frame, leave now." This is an **early return**: a `return` at the top of a function that gets the dull case out of the way first. `IsKeyPressed` is used here, not `IsKeyDown`, so that one tap gives one swap.

```c
    game->pink = !game->pink;
}
```

This line is reached only on a frame when Space went down. The `!` is "not" from Week 4: not-0 is 1, and not-1 is 0. So the line flips the flag to its other value. To **toggle** something is to flip it to its other state.

The finished game has a function with this same name. There, it watches the E key and opens a door.

**`game_update`**

```c
static void game_update(Game *game, float dt)
{
    game_move(game, dt);
    game_use(game);
    game->frames++;
}
```

The whole **update** half of a frame, in three lines: move the square, check for the color swap, and count the frame. `dt` is passed on to `game_move`, which needs it. `game_use` does not take it, because a color swap happens once, not over time. No line in this function draws anything.

**`game_draw_square`**

```c
static void game_draw_square(Game *game)
{
    Color color = GAME_CYAN;
    if (game->pink) color = GAME_PINK;
```

Choose the color. Start by supposing cyan. If the flag is set, change the choice to pink. `color` is a local variable of type `Color`. Assigning one struct to another copies all four of its bytes, as you saw in Week 7.

```c
    DrawRectangle((int)game->x, (int)game->y, SQUARE_SIZE, SQUARE_SIZE, color);
}
```

Draw the square: top-left corner at (`x`, `y`), 80 wide, 80 tall, in the chosen color. `DrawRectangle` wants `int` values for the position, and `x` and `y` are `float`. The `(int)` is a cast, from Week 6: "turn this value into an `int`". It cuts off the fraction, so 766.67 becomes 766. The `float` in the struct is not changed. Only the copy handed to `DrawRectangle` is cut.

**`game_hud`**

A **HUD** (heads-up display) is the flat text and shapes that a game draws on top of its picture: the score, the health, the hints.

```c
static void game_hud(Game *game)
{
    DrawText("Arrows or WASD move, Space changes color, Esc quits", 20, 20, 20, GAME_GREEN);
```

The first line of text: the controls. It never changes, so a string literal goes straight to `DrawText`. It is drawn 20 pixels from the left, 20 from the top, 20 pixels tall, in green.

```c
    DrawText(TextFormat("x: %.0f  y: %.0f  frame: %d", game->x, game->y, game->frames),
             20, 50, 20, GAME_GREEN);
```

The second line of text, 30 pixels lower, at y = 50. This one changes every frame, so `TextFormat` builds it first from three values: `x` and `y` with no digits after the point, and the frame count. The call is long, so it is split across two lines. C does not mind where a line is broken between arguments.

```c
    DrawFPS(20, 80);
}
```

The third line, another 30 pixels lower: the measured frame rate.

**`game_draw`**

```c
static void game_draw(Game *game)
{
    BeginDrawing();
    ClearBackground(GAME_BG);
```

Start a frame, and wipe the whole window to the dark background color.

```c
    game_draw_square(game);
    game_hud(game);
    EndDrawing();
}
```

Draw the square, then the text on top of it, then show the finished frame. This is the whole **draw** half of a frame. No line in it changes a field of the game.

**`game_frame`**

```c
static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}
```

One frame: update, then draw. `GetFrameTime()` is called right inside the brackets, and what it returns becomes the `dt` of `game_update`. This is the only place in the program where the clock is read. Every function that needs the time is handed it as a parameter.

**`game_start`**

```c
void game_start(Game *game)
{
    game_open_window();
    game_reset(game);
}
```

The first public function. It has no `static` and no comment here, because its comment and declaration are in `game.h`. It opens the window, then sets the starting values.

**`game_run`**

```c
void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}
```

The game loop. While the user has not asked to close the window, run one more frame. The program spends nearly all of its life inside these four lines.

**`game_stop`**

```c
void game_stop(Game *game)
{
    CloseWindow();
    printf("Frames run: %d\n", game->frames);
}
```

Close the window, then print one line in the Terminal with the number of frames that were run. The `printf` is here so that you can see, in a place you already know, that the loop really went round that many times.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 10 game: open the game, run frames until the
 *       window closes, then clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 10 game: a window and a square.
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

### Breaking Down the Code: `main.c`

```c
#include "game.h"
```

One include is enough. `main` calls only the three functions that `game.h` declares.

```c
    Game game;
```

The one variable that holds the whole game. It is made here, in `main`, and it lives until `main` ends, which is the whole run of the program. Note that it is not given any values on this line.

```c
    game_start(&game);
```

`&game` is the address of the variable, from Week 8. `game_start` gets a pointer, so it fills in the **real** `game`, not a copy. After this line the window is open and the four fields have their starting values.

```c
    game_run(&game);
```

This one call is where the program stays until you press Esc or click the close button. It may run for a second or for an hour.

```c
    game_stop(&game);
    return 0;
}
```

Close the window, print the frame count, and return 0 to say that all went well.

`main` does not know what a square is, or a color, or a key. It knows three words: start, run, stop.

### `Makefile`

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: a window and a game loop.
#
# BRIEF:
# make        builds window, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := window

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week, and the header they share
SOURCES := main.c game.c
HEADERS := game.h

# Build the program by default
all: $(PROGRAM)

# Compile and link the program with raylib and the frameworks
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@

# Remove the program that was built
clean:
	rm -f $(PROGRAM)

# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

### Breaking Down the Code: `Makefile`

```makefile
# =============================================================
# FILE: Makefile
# ...
# =============================================================
```

The banner. Every line that starts with `#` is a comment, and `make` skips it.

```makefile
# The program of this week
PROGRAM := window
```

A Makefile variable that holds the name of the program to build. Later lines write `$(PROGRAM)` to use it.

```makefile
# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include
```

`CC` is the compiler. `CFLAGS` holds its switches. The first three are the ones you have used since Week 1. The fourth, `-I../lib/include`, is **new**: it is the switch from Part 2 that tells the compiler where `raylib.h` is.

```makefile
# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
```

**New.** A variable that holds the path of the raylib archive.

```makefile
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal
```

**New.** The seven frameworks from Part 2, in one variable. The `\` at the end of the first line means "this goes on to the next line". To `make`, the two lines are one.

```makefile
# Every C file of the game as it stands this week, and the header they share
SOURCES := main.c game.c
HEADERS := game.h
```

The C files and the header, as in Week 3. When a later week adds `player.c`, it is added to `SOURCES`.

```makefile
# Build the program by default
all: $(PROGRAM)
```

The first rule in a Makefile is the one that plain `make` runs. This one says: to make `all`, make `window`.

```makefile
# Compile and link the program with raylib and the frameworks
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@
```

The rule that does the work. The first line says that `window` depends on `main.c`, `game.c` and `game.h`: if any of them is newer than `window`, build again. The second line is the command, and it must start with a tab. `make` swaps each `$(...)` for its value, and `$@` for the name of the thing being made. What comes out is exactly the long command from Part 2.

```makefile
# Remove the program that was built
clean:
	rm -f $(PROGRAM)
```

`make clean` deletes the program. `rm -f` removes a file and does not complain if it is not there.

```makefile
# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

This tells `make` that `all` and `clean` are the names of jobs, not of files.

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: a window and a game loop.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, window.
# Give the word run to start the program after it is built.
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
SOURCES="main.c game.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o window
echo "Built: window"

# Run the program if asked to
if [ "${1:-}" = "run" ]; then
    ./window
fi
```

### Breaking Down the Code: `build.sh`

```bash
#!/bin/bash
```

The first line of a script names the program that runs it: the shell `bash`.

```bash
# Stop at the first failed command
set -euo pipefail
```

Three safety switches. `-e` stops the script as soon as a command fails. `-u` stops it if it uses a variable that was never set. `-o pipefail` makes a chain of commands count as failed if any part fails. Without this line the script would print "Built" even after a compile error.

```bash
# Folder of this week, where the C files live
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
```

`$0` is the path of the script itself. `dirname` cuts the file name off, leaving the folder. `cd` goes there and `pwd` prints its full path, which is stored in `HERE`. Then the script moves into that folder. This matters more this week than ever before: the build uses the relative path `../lib`, and a relative path only works from the right starting folder. With these lines you can run the script from anywhere.

```bash
# Every C file of the game as it stands this week
SOURCES="main.c game.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"
```

The same two lists as in the `Makefile`, as shell variables.

```bash
# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o window
echo "Built: window"
```

The compile-and-link command, written out. `$SOURCES` and `$FRAMEWORKS` are swapped for their lists. `echo` then prints a line so you know the build worked. Because of `set -e`, that line is only reached if the build did work.

```bash
# Run the program if asked to
if [ "${1:-}" = "run" ]; then
    ./window
fi
```

`$1` is the first word you typed after the script's name. `${1:-}` means "the first word, or nothing if there was none", which keeps the `-u` switch happy. If the word is `run`, the script starts the program. `fi` ends the `if`: it is `if` backwards.

---

## Part 10: The Same Shape as the Finished Game

The finished game is in the `engine` folder. Its `game.c` is 655 lines long. Open it and look for the functions you just wrote.

### The window

This week:

```c
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(GAME_WIDTH, GAME_HEIGHT, "C From Zero - Week 10: A Window");
    SetTargetFPS(60);
}
```

The finished game, `engine/game.c`:

```c
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Final Game");
    SetTargetFPS(60);
    DisableCursor();
}
```

The same three lines, with a different title, and one more line. `DisableCursor` hides the mouse pointer so that the mouse can aim. You will add it in Week 12.

### One frame

This week:

```c
static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}
```

The finished game:

```c
static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}
```

Not one character is different.

### The loop

This week, and the finished game:

```c
void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}
```

Again, identical.

### `main`

The finished game's `main`, from `engine/main.c`:

```c
int main(void)
{
    Game game;
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

Identical to yours.

### What changes, then?

Only what is **inside** update and draw. Here is the finished game's `game_update`:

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

You know two of those lines already: `game_move(game, dt)` and `game_use(game)`. In the finished game `game_move` walks a player through rooms and not a square across a window, but it has the same name, takes the same `dt`, and sits in the same place.

| | This week | The finished game |
| --- | --- | --- |
| `main` | start, run, stop | The same |
| `game_run` | `while (!WindowShouldClose())` | The same |
| `game_frame` | update, then draw | The same |
| `game_update` | 3 lines | 6 lines |
| `game_draw` | A square and three lines of text | A 3D level, doors, drones, a gun, and a HUD |
| The `Game` struct | 4 fields | 23 fields |

This week you built the skeleton. Every week from here hangs something new on it.

---

## Part 11: Build and Run It

### Step 1: Go to the folder

```
cd WEEK010
```

### Step 2: Build

```
make
```

`make` prints the one command it runs:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o window
```

Nothing else. No warnings. Find the three new pieces from Part 2 in that line: `-I../lib/include`, `../lib/libraylib.a`, and the seven frameworks.

### Step 3: Predict, then run

> **Stop and predict:** before you run it, answer three questions. Where in the window will the square be? What will the second line of text say on the first frame? And how long must you hold the Right arrow to reach the right edge?

```
./window
```

A window opens. The square is in the middle. The answers:

- The square's top-left corner is at x 760, y 410, which puts the square in the middle of the window.
- The text says `x: 760  y: 410  frame: 1`. The frame counter is already 1, not 0, because `game_update` adds one **before** `game_draw` draws.
- From 760 to 1520 is 760 pixels. At 400 pixels per second that is 760 ÷ 400 = 1.9 seconds.

### Step 4: Try the controls

1. Hold the **Right arrow**. The square glides right and stops dead at the edge. The text shows `x: 1520`.
2. Hold **Down**. The square stops at the bottom. The text shows `y: 820`.
3. Hold **W** and **A** together. The square goes up and left on a slant, to the top-left corner: `x: 0  y: 0`. The text stays readable on top of the square.
4. Hold **Left** and **Right** together. The square stands still.
5. Tap **Space**. The square turns pink. Tap it again: cyan.
6. **Hold** Space down. The color swaps once, and no more.
7. Watch the third line of text. It should read close to `60 FPS`.
8. Press **Esc**. The window closes.

### Step 5: Read the Terminal

While the window was open, raylib wrote a log in the Terminal: 54 lines for a run of this program. Every line of raylib's starts with `INFO:`. Here are the ones that matter, in order:

```
INFO: Initializing raylib 6.2
INFO:     > Screen size:  1600 x 900
INFO:     > Render size:  1600 x 900
INFO: TIMER: Target time per frame: 16.667 milliseconds
INFO: Window closed successfully
Frames run: 181
```

| Line | Which line of your code caused it |
| ---- | --------------------------------- |
| `Initializing raylib 6.2` | `InitWindow`. The version of the library in `lib/` is 6.2. |
| `Screen size:  1600 x 900` | `InitWindow(GAME_WIDTH, GAME_HEIGHT, ...)` |
| `Target time per frame: 16.667 milliseconds` | `SetTargetFPS(60)` |
| `Window closed successfully` | `CloseWindow()` |
| `Frames run: 181` | Your own `printf`, in `game_stop` |

The last line is the only one without `INFO:` in front, because it is the only one your own code printed. Your number will be different every time. This run lasted 181 frames, which at 60 frames a second is about three seconds. Leave the window open for a minute and you will see a number near 3600.

> **Watch out:** a line that starts `WARNING:` means raylib could not do something it was asked to do. This week's program should print none.

### Step 6: See `make` skip work

```
make
```

```
make: Nothing to be done for `all'.
```

Nothing changed since the last build, so `make` does nothing.

### Step 7: The other way to build

```
./build.sh
```

```
Built: window
```

And `./build.sh run` builds the program and starts it.

### Step 8: Clean up

```
make clean
```

```
rm -f window
```

---

## Part 12: Watch It Run

The three pictures below are real frames of this week's program. In each one the square was put at a place by hand, to show you one thing.

![A dark window with three lines of green text at the top left and a cyan square in the middle.](img/WEEK010-FIG01.png)

**Figure 1.** The program just after it starts. Look for:

- The square is in the middle of the window, and it is cyan.
- The second line of text reads `x: 760  y: 410  frame: 59`. Those are the two numbers you worked out in Part 6. The square has not been moved, and 59 frames have gone by: about one second.
- The third line reads `57 FPS`, in a darker green that raylib chose by itself. It is not 60. The target is a target.
- The background is not pure black. It is the very dark blue of `GAME_BG`.
- The top-left corner of the first letter is 20 pixels in and 20 pixels down. That is the (20, 20) you gave `DrawText`.

![The same window with a pink square pushed into the bottom-right corner.](img/WEEK010-FIG02.png)

**Figure 2.** The square in the bottom-right corner. For this picture the square was sent to x 5000, y 5000, far outside the window, and `game_move` pulled it back. Look for:

- The text reads `x: 1520  y: 820`. Those are the two highest values the clamp allows: 1600 - 80 and 900 - 80.
- The square touches the right edge and the bottom edge exactly. No part of it is cut off, and there is no gap.
- The square is pink. The `pink` flag is 1.
- The frame counter reads 119. One more second has gone by.

![The same window with a cyan square to the left of the middle.](img/WEEK010-FIG03.png)

**Figure 3.** The square at x 240, y 360, and cyan again. Look for:

- The text reads `x: 240  y: 360  frame: 179`.
- The square's left edge is 240 pixels from the left of the window. Its top edge is 360 pixels from the **top**. Measure down, not up.
- The three lines of text have not moved at all between the three pictures. Only their numbers changed. The text is drawn at fixed places. The square is drawn wherever `x` and `y` say.

Now look at where this is going.

![A first-person view of a room with a checkered floor, two red drones, a gold gear on a pedestal, and text and a red bar at the top left.](img/WEEK010-FIG04.png)

**Figure 4.** The finished game, at the end of the book. This is not this week's program. Look for:

- The window is the same size as yours: 1600 by 900.
- The top-left corner has a HUD, just as yours does: `Pieces: 0 / 3   Drones: 8`, a line of help text, a red bar and `Score: 0`. That text is drawn with the same `DrawText` and `TextFormat` you used this week. The red bar is drawn with `DrawRectangle`.
- Everything else in the picture is 3D, drawn between `BeginDrawing` and `EndDrawing` in the same `game_draw`.

Your square and this room are driven by the same loop.

---

## Your Turn

Do these in order. Build with `make` after each one, and fix every warning before you move on. Put the code back as it was before you start the next one, unless the exercise says to keep it.

**1. Easy: a faster square.** In `game.h`, change `SQUARE_SPEED` from `400.0f` to `800.0f`. Before you run it, predict how long the square now takes to go from the left edge to the right edge. Then time it.

**2. Easy: your own color.** In `game.c`, change the four numbers of `GAME_CYAN` to `255, 225, 75, 255`. Predict the color from the numbers before you look: lots of red, lots of green, little blue. Then change the title of the window to your own name.

**3. Medium: show the delta time.** Add a fourth line to `game_hud`, at y = 110, that shows `dt` in milliseconds with one digit after the point, such as `dt: 16.7 ms`. You will need `GetFrameTime()`, a multiplication, `TextFormat` and the placeholder `%.1f`.

**4. Medium: a reset key.** Make the **R** key put the square back in the middle, cyan, with the frame counter at zero. The function that does all of that already exists. Change `game_use` so that it checks two keys. Which of the two key functions is right here, and why?

**5. Medium: break it three ways.** Make each change, look, and put it back.

- Delete the `ClearBackground(GAME_BG);` line. Build. Read the warning the compiler gives you. Then run it and hold the Right arrow.
- In `game_use`, change `IsKeyPressed` to `IsKeyDown`. Hold Space.
- Change `SetTargetFPS(60)` to `SetTargetFPS(30)`. Does the square cross the window in a different time? Why, or why not?

**6. Hard: fix the slant.** The square moves about 41% faster when two direction keys are held (see the note under `game_move`). Fix it. When both directions are in use at once, multiply the step by `0.7071f`, which is 1 divided by the square root of 2. Put the sum in a small helper named `game_step`, and remember the eight-line rule.

**7. Game: a square that moves by itself.** Give the `Game` struct two more fields, `vx` and `vy`: the square's own speed across and down, in pixels per second. Set them to `300.0f` and `200.0f` in `game_reset`. Write a function `game_bounce(Game *game, float dt)` that moves the square by its own speed, and turns the speed round (`vx = -vx`) whenever the square reaches an edge. Call it from `game_update`. You have just made the first thing in your game that moves without being told to.

---

## Review

1. What are the two parts of a library, and which tool reads each one?
2. What does `-I../lib/include` do? Which tool complains if you leave it out, and what does it say?
3. What does "Undefined symbols" mean, and which tool says it?
4. What is a framework? Why must your program link with `Cocoa` when your own code never calls it?
5. What is a frame? What are the three jobs a game does in every frame, in order?
6. What two things make `WindowShouldClose()` return true?
7. What is `dt`? At 60 frames a second, about how big is it?
8. Why is `game->x += 5.0f;` a mistake, and what is the right way to write the move?
9. Where is the point (0, 0) of a window, and which way does y grow?
10. The window is 1600 wide and the square is 80 wide. Why is the highest `x` allowed 1520 and not 1600?
11. What is the difference between `IsKeyDown` and `IsKeyPressed`? Which one moves the square, and which one swaps its color?
12. Why are `x` and `y` in the `Game` struct `float` and not `int`?

The answers are at the end of the book.

---

## Key Takeaways

1. A library is code somebody else wrote. It comes as a header, which the compiler reads, and an archive of compiled code, which the linker reads.
2. `-I` tells the compiler where the header is. The `.a` file gives the linker the code. Miss the first and you get "file not found". Miss the second and you get "Undefined symbols".
3. A framework is a library that is part of macOS. raylib calls the frameworks, so a raylib program must link with them.
4. `InitWindow` opens the window and must come before all drawing and input. `CloseWindow` matches it at the end.
5. A game is a loop. Each time round is one frame: input, then update, then draw.
6. A frame is drawn between `BeginDrawing` and `EndDrawing`, and it starts with `ClearBackground`, because every frame is a new picture from nothing.
7. `dt` is the seconds since the last frame. Multiply everything that changes over time by `dt`, and the game runs at the same speed on every Mac.
8. Think in units per **second**, never per frame.
9. On a screen, (0, 0) is the top-left corner and y grows **downward**. A rectangle is placed by its top-left corner.
10. A clamp holds a value between two limits. Move first, then clamp.
11. A `Color` is four bytes: red, green, blue and alpha, each from 0 to 255.
12. `IsKeyDown` is true for the whole hold. `IsKeyPressed` is true for one frame. Use the first to move and the second to toggle.
13. Keep update and draw apart. Update changes the numbers. Draw only shows them.
14. `main`, `game_run` and `game_frame` are already exactly as they are in the finished game. From here on, the book only fills in update and draw.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Alpha** | The fourth number of a color: how solid it is, from 0 (invisible) to 255 (fully solid). |
| **Anti-aliasing** | Blending the pixels along an edge so that a slanted line does not look like a staircase. |
| **Archive** | A file ending in `.a` that holds many object files packed together. |
| **Axis** | One line of movement, such as left-right or up-down. |
| **`bool`** | A type with two values, `true` (1) and `false` (0). |
| **Buffer** | A block of memory. Here, one that holds a whole picture of the window. |
| **Clamp** | To hold a value between a lowest and a highest limit. |
| **Delta time (`dt`)** | The time since the last frame, in seconds. |
| **Draw** | To turn the game's values into a picture. |
| **Dynamic linking** | Linking in which the program only notes a library's name, and the library is joined to it when the program starts. |
| **Early return** | A `return` at the top of a function that gets a simple case out of the way first. |
| **Flag** | A yes-or-no choice with a name. |
| **FPS** | Frames per second: how many frames are drawn each second. |
| **Frame** | One still picture of the game. |
| **Frame rate** | Another name for FPS. |
| **Framework** | Apple's word for a library that is part of macOS. |
| **Game loop** | The loop that makes one frame each time round. |
| **Header** | The text file of a library that declares its functions. |
| **Hexadecimal** | The base-16 way of writing numbers, used in web color codes. |
| **HUD** | Heads-up display: the flat text and shapes drawn on top of the game's picture. |
| **Library** | Code that someone else wrote and packed up so that your program can call it. |
| **Millisecond** | A thousandth of a second. |
| **Object file** | The compiled, not yet linked, machine code of one source file. |
| **Origin** | The point (0, 0). On a screen it is the top-left corner. |
| **Pixel** | One of the tiny dots a screen is made of. |
| **Prebuilt** | Compiled ahead of time, so that you only have to link it. |
| **raylib** | The free C library for games that this book uses. |
| **Relative path** | A path that starts from the folder you are in. `..` means the folder above. |
| **Screen coordinates** | The `x` and `y` of a point in a window, in pixels from the top-left corner. |
| **Static linking** | Linking in which the library's code is copied into your program. |
| **Symbol** | The linker's word for the name of a function or a variable. |
| **Toggle** | To flip something to its other state. |
| **Update** | To change the values that describe the game. |
| **Vendored** | Kept as a copy inside the project's own folder. |
| **Web code** | A color written as `#` and six hexadecimal digits, such as `#19e3ff`. |
| **Window** | A rectangle of the screen that belongs to your program. |

---

Next: [Week 10a — Every Line and Every Step in LLDB](WEEK010a.md).
