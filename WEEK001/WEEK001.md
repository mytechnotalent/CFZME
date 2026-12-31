# Week 1: Your Workshop: Installing Clang, Make and an Editor and Running Your First Program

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

- Say what a **program**, a **source file**, a **compiler** and an **editor** are
- Open the **Terminal** and move around your Mac with `pwd`, `ls` and `cd`
- Install Apple's **Command Line Tools** and check that `cc`, `make` and `lldb` are there
- Read a first C program that is split into three files: `works.h`, `works.c` and `main.c`
- Build that program with `make`, and run it with `./works`
- Read a **compiler error** and find the line it points to
- Stop a running program on a line of your choice in the debugger, **LLDB**

This week belongs to **Chapter 1: Your workshop** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Part 1: Where This Book Is Going

This book teaches you the C language on your Mac. You do not need to know anything about programming. You need a Mac, some patience, and the habit of trying things out.

At the end of the book you will have built a game. Not a toy that prints text: a first-person game, in 3D, that you walk through. You will have typed every line of it, and you will know what every line does. Nothing will be hidden from you.

### The game you will have built by the end of this book

![The first room of the finished game](img/WEEK001-FIG01.png)

*Figure 1: The first room of the finished game, seen through the player's eyes.*

This is the first thing you see when the finished game starts. Look at it for a moment, part by part.

| Where in the picture | What it is |
| -------------------- | ---------- |
| Top left, first line | `Pieces: 0 / 3` and `Drones: 8`. There are three pieces to collect and eight drones in the level. |
| Top left, second line | The controls: mouse to aim, `W` `A` `S` `D` to move, click to shoot, `E` for doors and the exit. |
| Top left, the red bar | Your health. Next to it is your score, which starts at `0`. |
| Middle of the room | A gold gear on a stand. That is one of the pieces you must collect. |
| Behind the gear | A steel door in a black frame. A second steel door is on the right wall. |
| Left and right of the door | Two red drones with four rotors each, and two stacks of wooden crates. |
| Bottom right | The black barrel of your shotgun. |
| The rest | A checkered floor, a wall with a dark stripe, beams on the ceiling, and a lamp that lights the room. |

![Drones coming at the player](img/WEEK001-FIG02.png)

*Figure 2: The same room a moment later. The drones have come for you.*

In the second picture you are standing in the same place, but the drones are not. Both have left their spots by the crates and flown toward you. The nearest one fills the middle of the screen. The gear and the door are still there behind them. The counters at the top have not changed, because you have not shot anything or picked anything up yet.

The whole game works like this:

| The game has | What you do with it |
| ------------ | ------------------- |
| Four rooms | Walk through them |
| Doors | Open them with `E` |
| Drones | Keep away from them, or shoot them |
| A shotgun | Click to fire it |
| Pieces | Collect every one |
| An exit | Reach it with all the pieces to win |

### How do you get from here to there?

One small step at a time. The finished game is about two thousand lines of C. That sounds like a lot. But it is made of about a hundred small parts, and no part is longer than eight lines. Each week you learn one new idea and write one small program that uses it.

```
   Week 1          Week 2         Week 3         ...        the last weeks
+-----------+   +-----------+   +-----------+             +----------------+
| your      |   | values    |   | your own  |             | rooms, doors,  |
| workshop  |-->| and       |-->| functions |-->  ...  -->| drones, a      |
| (today)   |   | printing  |   |           |             | shotgun, a win |
+-----------+   +-----------+   +-----------+             +----------------+
  one line        a few lines     three files                the game in
  of text         of numbers      that work                  the pictures
                                  together
```

This week's program prints one line of text. That is all. But to get that one line on the screen you will install every tool, type three files, build them into a program, run it, break it on purpose, and stop it in the middle with a debugger. Those are the same moves you will make on the last day of the book.

---

## Part 2: How This Book Works

### Every week has the same shape

After a few weeks you will know your way around without thinking about it.

| Section | What it is for |
| ------- | -------------- |
| **What You'll Learn This Week** | The goals, as a short list |
| **Review** (from Week 2 on) | A reminder of last week, because you remember what you use again |
| **Part 1, Part 2, ...** | The ideas, one at a time, each under a question such as "What is a compiler?" |
| **The Code of This Week** | Every file of the week's program, in full, and then every line explained |
| **Build and Run It** | The exact commands to type, and the exact output you should see |
| **Watch It Run** | The program in action |
| **Your Turn** | Exercises, from easy to hard |
| **Review** | Questions. The answers are at the end of the book. |
| **Key Takeaways** and **Glossary** | The week in a few sentences, and every new word with its meaning |

### Four boxes you will see again and again

> **Stop and predict:** you are asked to say what will happen *before* you run something. Do it, out loud or on paper. It is the best way to learn, even when you are wrong. Most of all when you are wrong.

> **Try it:** a small job for you at the computer, right now.

> **Watch out:** a mistake that many people make.

> **Look deeper:** more detail, for the curious. You can skip these the first time.

### Two notebooks for every week

Every week has two notebooks. This one, `WEEK001.md`, teaches the ideas. The second one, [Week 1a](WEEK001a.md), shows the program one more time, puts **every line into words**, and then walks through it **one step at a time** in the debugger. In the PDF book, the second notebook is the part of the chapter called **The program, step by step**.

### The rules of this book's code

All the C code in this book follows the same few rules. You will meet each one properly later. For now, just know that they exist, so that nothing surprises you.

| Rule | What it means | Where you learn it fully |
| ---- | ------------- | ------------------------ |
| Every program is split into files | A `.h` file, a `.c` file and a `main.c`, never one big file | Week 3 |
| No part is longer than eight lines | Big jobs are split into small, named jobs | Week 3 |
| Every file starts with a comment | It says who wrote the file and what it is for | This week |
| Zero warnings | If the compiler complains, you fix it before you go on | This week |

Because of the first rule, even your very first program is three files. That is on purpose. It is the layout of the finished game, so you may as well see it on day one.

> **Watch out:** you do not have to understand every word the first time. Type it, run it, look at what it does, and read the explanation again. Understanding comes from doing, not from staring.

---

## Part 3: What a Program Is

### What is a program?

A **program** is a list of orders for a computer. The computer does the orders one after another, in order, very fast. It does exactly what the orders say. It never guesses what you meant.

Think of a recipe.

```
   +---------------------------+        +---------------------------+
   |  A RECIPE                 |        |  A PROGRAM                |
   |                           |        |                           |
   |  1. Crack two eggs.       |        |  1. Print a line of text. |
   |  2. Stir them.            |        |  2. Hand back a zero.     |
   |  3. Pour into the pan.    |        |                           |
   |                           |        |                           |
   |  A cook follows it,       |        |  A processor follows it,  |
   |  step by step.            |        |  step by step.            |
   +---------------------------+        +---------------------------+
```

The part of the computer that follows the orders is the **processor**. It is a chip inside your Mac. Every app you have ever used, every game, every web page, is a program that the processor is following.

### What does a processor understand?

Only numbers. To a processor, an order is a number, and a program is a very long row of numbers. Orders in that form are called **machine code**.

People cannot read machine code well. Here are the first four orders of this week's finished program, exactly as the processor gets them, next to the C that you will write:

```
   machine code (what the processor reads)      C (what you will write)
   ---------------------------------------      -----------------------
   d10083ff a9017bfd 910043fd 52800008 ...      works_hello();
                                                return 0;
```

Each group of eight signs on the left is one order, written as a number. (The letters `a` to `f` are extra digits, a short way of writing big numbers that you will learn later in the book.) You can see that it means something to the processor and nothing to you.

So nobody writes machine code by hand. We write in a language made for people, and let a tool turn it into numbers.

### What is C?

**C** is a programming language: a small set of words and signs, with strict rules, in which you write orders for a computer. C is more than fifty years old, and it is everywhere. The system that runs your Mac is written mostly in C and languages that grew out of C.

Why does this book use C?

| Reason | What it means for you |
| ------ | --------------------- |
| C is small | There are only a few dozen words to learn |
| C is close to the machine | You can see what the computer really does with your code |
| C is fast | Games need speed, and C gives it |
| C is honest | It hides very little from you, so you really learn how things work |

### What is a source file?

The text you write is called **source code**. A file that holds source code is a **source file**. A source file in C has a name that ends in `.c`, such as `main.c`.

A source file is plain text. You could print it on paper and read it. The computer cannot run it. It must first be turned into machine code.

### What is a compiler?

A **compiler** is a program that reads your source code and writes machine code. It is a translator. To **compile** a file is to run the compiler on it.

```
   +-------------+         +--------------+         +-------------+
   |  main.c     |         |              |         |   works     |
   |  works.c    | ------> |   COMPILER   | ------> |             |
   |             |         |              |         |  a program  |
   | source code |         | (translator) |         | you can run |
   +-------------+         +--------------+         +-------------+
     you can read it                                 the processor
                                                     can read it
```

The compiler on your Mac is called **Clang**. You start it by typing the short command `cc`, which stands for "C compiler".

The compiler is also a very strict proofreader. If your source code breaks one of C's rules, the compiler does not guess what you meant. It stops, and it tells you the file, the line, and what is wrong. You will see that happen in Part 11, on purpose.

> **Look deeper:** the compiler does not do the last step alone. A second tool, the **linker**, joins the compiled pieces into one program. You never have to start the linker yourself: `cc` does it for you. You will learn about it in Week 3.

### What is an executable?

The file the compiler writes is a program you can run. Such a file is called an **executable**. On a Mac, an executable that you build yourself has a name with no ending: not `works.c`, not `works.app`, just `works`.

So this week you will work with these kinds of files:

| File | Ends in | Who reads it | Made by |
| ---- | ------- | ------------ | ------- |
| Source file | `.c` | You, and the compiler | You, in an editor |
| Header file | `.h` | You, and the compiler | You, in an editor |
| Executable | Nothing | The processor | The compiler |

You will meet the header file in Part 8.

### To build, to run

Two words you will use every day from now on:

- To **build** a program is to turn its source files into an executable.
- To **run** a program is to start the executable, so that the processor follows its orders.

```
   write  ---->  build  ---->  run  ---->  look at what happened
     ^                                              |
     |                                              |
     +----------------- change it ------------------+
```

That loop is what programming is. You will go around it thousands of times.

---

## Part 4: The Terminal

### What is the Terminal?

You are used to telling your Mac what to do by clicking on things. There is a second way: you type a line of text and press `Return`. The app in which you do that is called the **Terminal**.

Programmers use the Terminal all the time, because the tools of this book (the compiler, `make`, the debugger) have no windows and no buttons. You start them by typing their names.

To open the Terminal:

1. Press `Command` + `Space`. A search bar opens.
2. Type `Terminal`.
3. Press `Return`.

A plain window opens with a little text in it and a cursor. It is waiting for you.

### What is a shell?

Inside the Terminal window runs a program called the **shell**. The shell reads the line you type, works out what you asked for, does it, and then waits for the next line. On a Mac the shell is called `zsh`.

| Word | What it is |
| ---- | ---------- |
| Terminal | The window |
| Shell | The program inside the window that reads what you type |

### What is the prompt?

The **prompt** is the short piece of text the shell prints when it is ready for you. It usually shows your name, the name of the folder you are in, and ends with a `%` sign. Yours will not look exactly like anyone else's.

In this book, the lines you type are shown in grey boxes, without the prompt:

```
cc --version
```

That means: type `cc --version` and press `Return`.

### What is a command?

A **command** is one line that you give to the shell. It has up to three parts:

```
      ls        -l        WEEK001
      |          |           |
      v          v           v
   the name   an option   what to work on
   of a tool
```

| Part | What it is | Example |
| ---- | ---------- | ------- |
| The name | Which tool to start | `ls` |
| An **option** | A switch that changes how the tool works. It starts with `-` or `--`. | `-l`, `--version` |
| The rest | What the tool should work on | `WEEK001` |

The parts are split by spaces. That is why names with spaces in them are awkward in the Terminal, and why the files in this book have none.

### Folders and paths

Your files live in folders, and folders live inside other folders. You know this from the Finder. In the Terminal, a folder is also called a **directory**. The two words mean the same thing.

A **path** is the way to a file or folder, written as a row of folder names split by `/`.

```
   /                         <-- the top of the disk
   +-- Users
       +-- yourname          <-- your home folder, also written  ~
           +-- Desktop
           +-- Documents
           +-- CFZME         <-- the course (you will get it in Part 7)
               +-- WEEK001
               |   +-- main.c
               |   +-- works.c
               |   +-- works.h
               +-- WEEK002
               +-- ...
```

Your **home folder** is the folder that belongs to you. Its short name is `~`. So `~/CFZME/WEEK001` means "in my home folder, in `CFZME`, the folder `WEEK001`".

The shell is always "in" one folder. That folder is the **working directory**. When you type a file name, the shell looks for it there.

### The six commands you need this week

| Command | Say it as | What it does |
| ------- | --------- | ------------ |
| `pwd` | "print working directory" | Prints the path of the folder you are in |
| `ls` | "list" | Lists the files and folders in the folder you are in |
| `cd NAME` | "change directory" | Moves you into the folder `NAME` |
| `cd ..` | | Moves you up one folder. `..` means "the folder that holds this one". |
| `cd ~` | | Moves you to your home folder |
| `clear` | | Wipes the window clean. Nothing is deleted. |

> **Try it:** in the Terminal, type `pwd` and press `Return`. The shell prints a path that starts with `/Users/` and then your user name. That is your home folder. Now type `ls`. You will see names you know from the Finder, such as `Desktop` and `Documents`. The Terminal and the Finder show the same files. They are two windows onto one disk.

### Three keys that save you time

| Key | What it does |
| --- | ------------ |
| `Tab` | Finishes a name for you. Type `cd Desk` and press `Tab`, and the shell writes `cd Desktop/`. |
| Up arrow | Brings back the last command you typed. Press it again to go further back. |
| `Control` + `C` | Stops a program that is running and gives you the prompt back. |

> **Watch out:** the Terminal cares about capital letters in commands. `LS` is not `ls`. Type the commands exactly as they are shown.

---

## Part 5: Install the Tools

You need three tools. Apple gives you all of them for free, in one package called the **Command Line Tools**.

| Tool | Command | What it does | You use it |
| ---- | ------- | ------------ | ---------- |
| The compiler, Clang | `cc` | Turns C source code into a program | Every week |
| `make` | `make` | Runs the compiler for you, with the right settings | Every week |
| The debugger, LLDB | `lldb` | Runs your program one line at a time so you can watch it | Every week, in the second notebook |

You need a Mac and a few gigabytes of free space. If the Mac is not yours, ask its owner first.

### Step 1: Ask for the tools

In the Terminal, type this line and press `Return`:

```
xcode-select --install
```

| Piece | Meaning |
| ----- | ------- |
| `xcode-select` | Apple's tool for managing its programming tools |
| `--install` | The option that says "install the Command Line Tools" |

### Step 2: Click through the window

A small window appears and asks whether you want to install the tools.

1. Click **Install**.
2. Read the license and click **Agree**.
3. Wait. The Mac downloads the tools and installs them. This can take several minutes.
4. Click **Done** when it says the software was installed.

> **Watch out:** if the Terminal answers that the command line tools are already installed, that is good news, not an error. Somebody installed them before you. Go on to Step 3.

### Step 3: Check the compiler

Now ask each tool for its version. This is how you check that a tool is installed: if it can tell you its version, it is there.

```
cc --version
```

On the Mac this book was written on, the answer is:

```
Apple clang version 21.0.0 (clang-2100.4.1.1)
Target: arm64-apple-darwin27.3.0
Thread model: posix
InstalledDir: /Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin
```

| Line | What it tells you |
| ---- | ----------------- |
| `Apple clang version 21.0.0` | The compiler is Clang, in Apple's edition, and this is its version |
| `Target: arm64-apple-darwin27.3.0` | The kind of processor and system it writes machine code for. `arm64` is the processor family in every Apple Silicon Mac. |
| `Thread model: posix` | A detail you can ignore |
| `InstalledDir: ...` | The folder where the compiler lives |

Your numbers may be different, and that is fine. The version changes whenever Apple updates the tools. Your `InstalledDir` line will most likely be shorter and start with `/Library/Developer/CommandLineTools`. (The Mac above also has Apple's big Xcode app, which brings its own copy of the same tools.) What matters is the first line: it must say `clang`.

### Step 4: Check `make`

```
make --version
```

```
GNU Make 3.81
Copyright (C) 2006  Free Software Foundation, Inc.
This is free software; see the source for copying conditions.
There is NO warranty; not even for MERCHANTABILITY or FITNESS FOR A
PARTICULAR PURPOSE.

This program built for i386-apple-darwin11.3.0
```

The first line is the one that matters: `GNU Make`, and a version. The rest is a legal note. The last line names an older kind of Mac. It is only a label inside the tool, and `make` works fine on your Mac all the same.

### Step 5: Check the debugger

```
lldb --version
```

```
lldb-2103.0.34.407
Apple Swift version 6.4.2 (swiftlang-6.4.2.1.9 clang-2100.4.1.1)
```

The first line is the version of LLDB. The second line is about Swift, another language that LLDB can also debug. You can ignore it.

### What if a check fails?

| What you see | What it means | What to do |
| ------------ | ------------- | ---------- |
| A version, as above | The tool is installed | Go on |
| `command not found` | The shell does not know that name | Check your spelling first. Then run `xcode-select --install` again and wait for the window to say it is done. |
| A window that offers to install the tools | They are not installed yet | Click **Install** |

> **Try it:** press the up arrow three times. You should see `cc --version` again. Press `Return` to run it once more. You will use the up arrow a lot.

---

## Part 6: An Editor

### What is an editor?

An **editor** is a program in which you write and change text. You write your source code in it. A good editor for code:

- Saves **plain text**: just the letters, with no fonts, no bold and no page layout hidden in the file
- Shows line numbers, because the compiler talks to you in line numbers
- Colors the words of C so that the code is easier to read

> **Watch out:** a word processor such as Pages or Word is **not** an editor for code. It saves hidden layout along with your letters, and it swaps the straight quotes `"` for curly ones. The compiler can read neither.

### Which editor?

Any plain-text editor will do. This book suggests a free one: **Visual Studio Code**.

1. Go to `https://code.visualstudio.com` and download the Mac version.
2. Open the downloaded file. Drag **Visual Studio Code** into your **Applications** folder.
3. Open it from Applications. The first time, your Mac asks whether you trust it. Click **Open**.
4. Click the **Extensions** icon in the bar on the left, search for `C/C++`, and click **Install**. That extension is what colors your C code.

To work on a week, choose **File**, then **Open Folder...**, and pick the week's folder. The files appear in a list on the left. Click one to open it.

| You want to | Do this |
| ----------- | ------- |
| Save the file | `Command` + `S` |
| Undo a change | `Command` + `Z` |
| Jump to a line number | `Control` + `G`, type the number, press `Return` |
| Open a Terminal inside the editor | **Terminal**, then **New Terminal** |

> **Watch out:** the compiler reads the file on the disk, not the text on your screen. If you change a file and forget to save it, you will build the old version and wonder why nothing changed. **Save before every build.**

---

## Part 7: Get the Course Folder

All the files of this book live together in one folder called `CFZME`. It holds a folder for each week, the finished game, and the tools that build the book.

### Step 1: Download it

The Command Line Tools brought along a tool called **Git**. Git keeps track of the versions of a project, and it can copy a whole project from the internet onto your Mac. To copy a project that way is to **clone** it.

Type this as one line:

```
git clone https://github.com/mytechnotalent/CFZME.git ~/CFZME
```

| Piece | Meaning |
| ----- | ------- |
| `git` | The tool |
| `clone` | The job: copy a whole project |
| `https://github.com/mytechnotalent/CFZME.git` | Where the project is |
| `~/CFZME` | Where to put it: a folder called `CFZME` in your home folder |

### Step 2: Go into this week's folder

```
cd ~/CFZME/WEEK001
```

### Step 3: Look around

```
ls
```

```
build.sh
deck.json
img
main.c
Makefile
slides
WEEK001-SLIDES.pdf
WEEK001.md
WEEK001a.md
works.c
works.h
```

(Your `ls` may print the names side by side, in columns. They are shown one to a line here.)

| Name | What it is |
| ---- | ---------- |
| `works.h`, `works.c`, `main.c` | The three C files of this week's program |
| `Makefile`, `build.sh` | The two files that build the program |
| `WEEK001.md` | This notebook |
| `WEEK001a.md` | The second notebook |
| `WEEK001-SLIDES.pdf`, `slides`, `deck.json` | The slides for the week |
| `img` | The pictures in this notebook |

### Should you type the code or just read it?

Type it. The files are already there, so that you can always compare. But your hands learn the shape of the language by typing, and you will make the small mistakes that everyone makes, which is exactly how you learn to fix them.

A good way to do it:

1. Make a folder of your own next to the week's folder: `mkdir ~/CFZME/mywork` and then `cd ~/CFZME/mywork`. (`mkdir` means "make directory".)
2. Type each file from Part 9 into that folder with your editor.
3. If something will not build, compare your file with the one in `WEEK001`, character by character.

---

## Part 8: A First Look at C

Before you read the code, here are the few ideas it uses. Each one gets a short explanation now. Each one comes back in full in a later week.

### What is a statement?

A **statement** is one order in C. Most statements end with a **semicolon**, the sign `;`. The semicolon is to C what the full stop is to a sentence.

```c
return 0;
```

That is one statement. Leave the semicolon off, and the compiler does not know where the order ends.

### What is a function?

A **function** is a group of statements with a name. You will learn to write your own in Week 3. This week you only need to know three things:

1. A function has a name, such as `works_hello`.
2. A function has a **body**: the statements that belong to it, between the **braces** `{` and `}`.
3. You run a function by writing its name followed by round brackets: `works_hello();`. Running a function is called **calling** it.

```
   void works_hello(void)        <-- the name is works_hello
   {                             <-- the body starts
       printf("...");            <-- a statement in the body
   }                             <-- the body ends
```

This week's program has only two functions of its own, `main` and `works_hello`, and it borrows a third one, `printf`.

### What is `main`?

Every C program has exactly one function called **`main`**. It is where the program starts. When you run the program, the system calls `main`, and `main` calls everything else. When `main` ends, the program ends.

### What is `printf`?

**`printf`** is a function that prints text in the Terminal. The name means "print formatted". You did not write it. It comes with the compiler, in a collection of ready-made functions called the **standard library**.

```c
printf("All your tools work.\n");
```

The text between the double quotes is a **string**: a run of letters that C treats as one piece of text. `printf` prints the string, letter by letter.

### What is `\n`?

Look at the end of the string: `\n`. Those two signs are not printed as a backslash and an `n`. Together they stand for one invisible sign: the **newline**, which ends the line and moves to the start of the next one. It is what the `Return` key does when you type.

| You write | It means |
| --------- | -------- |
| `\n` | End this line and go to the start of the next one |

A pair of signs that starts with a backslash and stands for one special sign is called an **escape sequence**. `\n` is the one you will use most.

### What is a comment?

A **comment** is text in a source file that the compiler skips. It is there for people. C has two ways to write one:

| Form | Where it ends | Example |
| ---- | ------------- | ------- |
| `/* ... */` | At the `*/`, even many lines later | `/* WORKS_H */` |
| `// ...` | At the end of the line | `// This is a comment.` |

In this book, every file starts with a comment that says who wrote it and what it is for. And every function has a comment above it that says what it does.

### What is `#include`?

Before the compiler can let you call `printf`, it must know that `printf` exists. That knowledge is written down in a file called `stdio.h`, which came with your tools. The line

```c
#include <stdio.h>
```

means: "paste the whole text of the file `stdio.h` right here." After that line, the compiler knows `printf`.

Lines that start with `#` are handled by the **preprocessor**, a step that edits the text of your file before the compiler proper reads it.

### What is a header file?

A file whose name ends in `.h` is a **header file**. A header is a list of what one part of a program can do. It does not hold the working code. It holds only the names, so that other files know what they are allowed to call.

Think of a restaurant.

```
+---------------------------+        +---------------------------+
|  works.h   (the menu)     |        |  works.c   (the kitchen)  |
|                           |        |                           |
|  void works_hello(void);  |        |  void works_hello(void)   |
|                           |        |  {                        |
|  It says what you can     |        |      printf("...");       |
|  order. Nothing is        |        |  }                        |
|  cooked here.             |        |  The dish is made here.   |
+---------------------------+        +---------------------------+
```

The menu and the kitchen go together. This book calls such a pair of files a **module**. This week's module is called `works`. The third file, `main.c`, is the customer: it reads the menu and orders.

```
                 +----------------+
                 |    works.h     |    the menu
                 +----------------+
                   ^            ^
       reads it    |            |    reads it
                   |            |
          +------------+    +------------+
          |   main.c   |    |  works.c   |
          |            |    |            |
          | orders the |    | cooks the  |
          | dish       |    | dish       |
          +------------+    +------------+
                   \            /
                    \          /
                     v        v
                  +--------------+
                  |    works     |    the program
                  +--------------+
```

Two forms of `#include` exist, and now you can tell them apart:

| Form | Where the compiler looks | Use it for |
| ---- | ------------------------ | ---------- |
| `#include <stdio.h>` | In the system's folders | Headers that came with your tools |
| `#include "works.h"` | In the folder of your own file first | Headers that you wrote |

> **Look deeper:** why split one line of printing across three files? For this tiny program, one file would do. But the game at the end of the book is made of ten modules, each a `.h` and a `.c`, plus a `main.c`. The layout you learn today is the layout of the game. You will learn the full reasons in Week 3.

---

## Part 9: The Code of This Week

This week's program is called `works`. It prints one line. It is made of three C files and two build files.

| File | What is in it |
| ---- | ------------- |
| `works.h` | The list of what the `works` module can do: one function |
| `works.c` | The body of that function |
| `main.c` | The start of the program, which calls the function |
| `Makefile` | The recipe that `make` follows to build the program |
| `build.sh` | A script that builds the same program without `make` |

### `works.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: works.h
 * Desc: The list of what the works module can do: print one line of proof.
 * Created: 2026-12-30
 */

#ifndef WORKS_H
#define WORKS_H

/**
 * @brief Print one line that proves every tool in your workshop works.
 * @return Nothing.
 */
void works_hello(void);

#endif /* WORKS_H */
```

### Breaking Down the Code: `works.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
```

The file starts with a comment. It opens with `/*` on the first line. Everything after that is skipped by the compiler, until the closing `*/`. The stars at the start of each line are only decoration: they make the block easy to see. These four lines say whose work the file is and where to find the author.

```c
 * File: works.h
 * Desc: The list of what the works module can do: print one line of proof.
 * Created: 2026-12-30
 */

```

The rest of the comment: the name of the file, one line that says what the file is for, and the day it was made. The `*/` on the last line ends the comment. Every `.c` and `.h` file in this book starts with this block. Without it the program would still build, but a reader who opened the file would have to guess its purpose.

```c
#ifndef WORKS_H
#define WORKS_H
```

These two lines, together with the `#endif` at the bottom, are called an **include guard**. Every header in this book has one. The guard makes sure that the text of this header is used only once, even if it is included twice by accident. Read the two lines as: "if the name `WORKS_H` has not been seen yet, carry on, and remember the name from now on." The guard's name is the file name in capitals with `_H` on the end. You will learn exactly how the guard works in Week 3. For now, treat these three lines as the wrapping that every header comes in.

```c
/**
 * @brief Print one line that proves every tool in your workshop works.
 * @return Nothing.
 */
```

Another comment. This one starts with `/**`, two stars, and it sits right above a function. It is that function's instruction sheet. The line after `@brief` says in one sentence what the function does. The line after `@return` says what the function hands back, and this one hands back nothing. A comment in this form is called a **Doxygen comment**, after a tool that can turn such comments into a manual. Every function in this book has one.

```c
void works_hello(void);
```

This is the one line in the file that matters to the compiler. It is a **declaration**: it announces that a function called `works_hello` exists, without saying what is inside it. Read it piece by piece:

| Piece | Meaning |
| ----- | ------- |
| `void` (in front) | The function hands nothing back |
| `works_hello` | The function's name |
| `(void)` | The function takes nothing in |
| `;` | The announcement ends here. There is no body. |

`void` is C's word for "nothing". The name `works_hello` has two halves: `works` is the module it belongs to, and `hello` is what it does. Every function name in this book is built that way, so the name always tells you which file to open. Without this line, `main.c` would not be allowed to call `works_hello`. You will see the exact error in Your Turn.

```c
#endif /* WORKS_H */
```

The last line of the include guard. It closes the `#ifndef` from the top. The comment after it is a reminder of which guard is being closed. Without this line, the compiler would reach the end of the file still waiting for it, and stop with an error.

### `works.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: works.c
 * Desc: The body of the one function listed in works.h.
 * Created: 2026-12-30
 */

#include "works.h"

#include <stdio.h>

void works_hello(void)
{
    printf("All your tools work.\n");
}
```

### Breaking Down the Code: `works.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: works.c
 * Desc: The body of the one function listed in works.h.
 * Created: 2026-12-30
 */

```

The file header again, with this file's own name and purpose. (The middle lines are the same as before, so they are cut short here with `...`.)

```c
#include "works.h"
```

Paste in the text of `works.h`, this module's own header. The double quotes tell the compiler to look in the same folder as this file. A `.c` file always includes its own header **first**. That lets the compiler compare the menu with the kitchen: if the header promised one thing and this file did another, the build would stop.

```c
#include <stdio.h>
```

Paste in the text of `stdio.h`, the system header that announces `printf`. The name is short for "standard input and output". The angle brackets `<` and `>` tell the compiler to look in the system's folders. A blank line keeps it apart from your own header. Without this line, the compiler would reach `printf` below, find that nobody had announced it, and stop with an error.

```c
void works_hello(void)
{
```

The first line is the same as the declaration in the header, with one difference: there is no semicolon at the end. That is because a body follows. The `{` on the next line opens the body. A function written out with its body is called a **definition**. The header holds the declaration. This file holds the definition.

```c
    printf("All your tools work.\n");
```

The one statement in the body, and the one line in the whole program that does something you can see. It calls `printf` and gives it a string. `printf` prints `All your tools work.` and then the newline, so that whatever is printed next starts on a fresh line. The line is pushed in by four spaces. C does not need that, but people do: the spaces show at a glance that this line is inside the braces. The `;` ends the statement.

```c
}
```

The closing brace ends the body. When the processor gets here, `works_hello` is finished, and the program carries on at the place that called it.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The program's start: print one line to show that the tools work.
 * Created: 2026-12-30
 */

#include "works.h"

/**
 * @brief Program entry point. Prints one line of proof, then ends.
 * @return Zero when the program ends well.
 */
int main(void)
{
    works_hello();
    return 0;
}
```

### Breaking Down the Code: `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: main.c
 * Desc: The program's start: print one line to show that the tools work.
 * Created: 2026-12-30
 */

```

The file header for `main.c`.

```c
#include "works.h"
```

Paste in the menu, so that the compiler knows `works_hello` exists and how it must be called. Notice what is **not** here: `#include <stdio.h>`. This file never calls `printf` itself, so it does not need it. A file includes only what it uses.

```c
/**
 * @brief Program entry point. Prints one line of proof, then ends.
 * @return Zero when the program ends well.
 */
```

The Doxygen comment for `main`. `main` has no header file of its own, so its comment sits right above it. "Entry point" means the place where the program is entered: where it starts.

```c
int main(void)
{
```

The start of `main`. Compare it with `void works_hello(void)`. The shape is the same, but the first word is different: `int` instead of `void`.

| Piece | Meaning |
| ----- | ------- |
| `int` | The function hands back a whole number. `int` is short for "integer", the word for a whole number. |
| `main` | The name. This exact name, in small letters, is what the system looks for. |
| `(void)` | It takes nothing in |
| `{` | The body starts |

```c
    works_hello();
```

Call `works_hello`. The processor leaves `main` here, goes to `works.c`, runs the body of `works_hello` (which prints the line), and then comes back. The round brackets are empty because the function takes nothing, but they must be there. Without them it is not a call.

```c
    return 0;
```

**`return`** ends a function and hands a value back. Here it ends `main`, which ends the program, and hands back the number `0`. That number goes to the system that started your program. By long custom, zero means "all went well", and any other number means "something went wrong". You will read that number yourself in Part 10.

```c
}
```

The closing brace of `main`.

So the whole program takes this path:

```
   you type ./works
        |
        v
   main.c:   int main(void)
             {
                 works_hello();  ------>  works.c:   void works_hello(void)
                                                     {
                                                         printf("All your tools work.\n");
                 (back in main)  <------             }
                 return 0;
             }
        |
        v
   the program ends, and 0 goes back to the system
```

### `Makefile`

Typing the compiler command by hand every time is slow, and it is easy to get wrong. The tool **`make`** does it for you. It reads a file called a **Makefile**, which is a recipe for building a program.

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# make        builds the works program with Clang.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := works

# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra

# Every C file of the program, and the header they share
SOURCES := main.c works.c
HEADERS := works.h

# Build the program by default
all: $(PROGRAM)

# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@

# Remove the program that was built
clean:
	rm -f $(PROGRAM)

# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

### Breaking Down the Code: `Makefile`

A Makefile is not C. It has its own small language. Do not try to learn all of it today. Read each block once, and come back when you need it.

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week from its three files.
```

In a Makefile, a line that starts with `#` is a comment. This is the top of the banner: a line of `=` signs as a frame, the name of the file, and what the file does.

```makefile
# BRIEF:
# make        builds the works program with Clang.
# make clean  removes the program that was built.
```

The short manual: the two commands you can give, and what each one does.

```makefile
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================
```

Who wrote the file, when it was made, when it was last changed, and the bottom of the frame.

```makefile
# The program of this week
PROGRAM := works
```

The comment says what the block is for. Every block in the build files of this book has such a comment. The second line makes a **Makefile variable**: a name that stands for a piece of text. From here on, wherever the Makefile says `$(PROGRAM)`, `make` reads `works`. If you ever rename the program, you change this one line.

```makefile
# The C compiler and the flags that turn on every warning
CC := cc
CFLAGS := -std=c17 -Wall -Wextra
```

Two more names. `CC` is the compiler to run. `CFLAGS` holds the options to give it. An option for a compiler is also called a **flag**.

| Flag | Meaning |
| ---- | ------- |
| `-std=c17` | Use the rules of C as they were set down in 2017 |
| `-Wall` | Turn on the usual warnings |
| `-Wextra` | Turn on some more warnings |

A **warning** is the compiler saying "this is allowed, but it looks like a mistake." In this book you want to hear every one of them.

```makefile
# Every C file of the program, and the header they share
SOURCES := main.c works.c
HEADERS := works.h
```

`SOURCES` lists every `.c` file of the program. `HEADERS` lists the header. When a later week adds a module, its two files are added here.

```makefile
# Build the program by default
all: $(PROGRAM)
```

This is a **rule**. A rule says how to make one thing. The part before the colon is the **target**: the thing to make. The part after the colon is what the target needs first. So this rule says: "to make `all`, first make `works`." Because it is the first rule in the file, it is the one that runs when you type just `make`.

```makefile
# Compile every C file and link them into one program
$(PROGRAM): $(SOURCES) $(HEADERS)
	$(CC) $(CFLAGS) $(SOURCES) -o $@
```

The rule that does the real work. Its first line says: "`works` is made from `main.c`, `works.c` and `works.h`." `make` looks at the time each of those files was last saved. If any of them is newer than `works`, or if `works` does not exist yet, the second line runs. If not, there is nothing to do, and `make` says so.

The second line is the command. `$@` is short for "the target of this rule", which is `works`. With every name filled in, the line becomes:

```
cc -std=c17 -Wall -Wextra main.c works.c -o works
```

| Piece | Meaning |
| ----- | ------- |
| `cc` | Start the compiler |
| `-std=c17 -Wall -Wextra` | The flags from above |
| `main.c works.c` | The source files to compile |
| `-o works` | Write the output into a file called `works`. The `o` is for "output". |

Notice that `works.h` is on the rule's first line but not in the command. A header is never given to the compiler directly. It gets there through `#include`. It is listed on the first line so that `make` builds again when you change the header.

> **Watch out:** the command line in a rule must start with a real `Tab`, not with spaces. If you use spaces, `make` stops with `Makefile:32: *** missing separator.  Stop.` The number is the line with the spaces.

```makefile
# Remove the program that was built
clean:
	rm -f $(PROGRAM)
```

The rule for `make clean`. It needs nothing first, so nothing follows the colon. Its command deletes the built program: `rm` removes a file, and `-f` means "do not complain if the file is not there." Your source files are not touched.

```makefile
# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

`all` and `clean` are names of jobs, not names of files. This line tells `make` so. Without it, if a file called `clean` ever turned up in the folder, `make clean` would look at it, decide it was up to date, and do nothing.

### `build.sh`

A **script** is a text file full of commands for the shell. Instead of typing the commands one by one, you run the script, and the shell reads them from the file. This script builds the same program as the Makefile. It is here so that you can see the same job done a second way.

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# Clang compiles main.c and works.c and links them into one
# program called works that you can run. This does the same
# job as make, for a reader who would rather run a script.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="works"
SOURCES="main.c works.c"

# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"

# Say that the build worked
echo "Built: $PROGRAM"
```

### Breaking Down the Code: `build.sh`

```bash
#!/bin/bash
```

The first line of a script names the program that should read it. This one says: "run me with `bash`", a shell that is on every Mac. The two signs `#!` at the very start are what mark the line as special.

```bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week from its three files.
```

The top of the banner, in the same shape as the Makefile's. In a script, too, a line that starts with `#` is a comment.

```bash
# BRIEF:
# Clang compiles main.c and works.c and links them into one
# program called works that you can run. This does the same
# job as make, for a reader who would rather run a script.
```

What the script does, in three lines.

```bash
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================
```

Who wrote it and when, and the bottom of the frame.

```bash
# Stop at the first failed command
set -euo pipefail
```

Three safety switches in one line. `-e` stops the script as soon as a command fails. `-u` stops it if it uses a name that was never set. `-o pipefail` makes a chain of commands count as failed if any part of it fails. Without this line, the script would carry on after a compiler error and print `Built: works` when nothing had been built.

```bash
# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="works"
SOURCES="main.c works.c"
```

Three names, each standing for a piece of text. The first is the hardest line in the file, so take it from the inside out: `$0` is the path of the script itself. `dirname` cuts the file name off and keeps the folder. `cd` goes into that folder, and `pwd` prints its full path. So `HERE` ends up holding the folder the script lives in, wherever that is on your Mac. `PROGRAM` and `SOURCES` mean the same as in the Makefile.

```bash
# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"
```

First move into the week's folder, so that the script works no matter where you start it from. Then run the compiler, with the same flags and the same files as the Makefile. A `$` in front of a name means "put the text of that name here", so the shell reads the line as `cc -std=c17 -Wall -Wextra main.c works.c -o works`.

```bash
# Say that the build worked
echo "Built: $PROGRAM"
```

`echo` prints a line of text. Because of the safety switches, this line is reached only if the compiler finished without an error. So when you see `Built: works`, it is true.

---

## Part 10: Build and Run It

### Step 1: Go to the folder

Open the Terminal and move into the week's folder:

```
cd ~/CFZME/WEEK001
```

### Step 2: Build by hand, once

Before you let `make` do the work, do it yourself one time, so that you know what `make` is doing for you. Type:

```
cc main.c works.c -o works
```

> **Stop and predict:** what will the compiler print when everything is correct?

Press `Return`. The compiler prints nothing at all. You just get the prompt back.

That is how these tools talk: **silence means success.** A tool that has nothing to complain about says nothing.

Now list the folder with `ls`. There is one new name in it: `works`. That is your executable. The compiler made it from your two `.c` files.

### Step 3: Run it

```
./works
```

```
All your tools work.
```

That line came from your program. The path it took: the shell started `works`, the system called `main`, `main` called `works_hello`, and `works_hello` called `printf`.

### Why the `./`?

`.` is the short name for "the folder I am in". So `./works` means "the file `works`, right here."

If you type just `works`, the shell answers `command not found: works`. That seems odd, because the file is right there. But for a plain name, the shell looks only in a fixed list of system folders, where tools such as `ls` and `cc` live. It does not look in the folder you are in. That is a safety rule: a file that happens to be lying in a folder should not be run by accident. With `./` you say exactly which file you mean.

### Step 4: Read the number that `main` handed back

Right after your program ends, type:

```
echo $?
```

```
0
```

`$?` is the shell's name for "the number the last program handed back". It is the `0` from `return 0;` in `main.c`. That number is called the program's **exit status**.

### Step 5: Build with `make`

Delete the program you built by hand, and let `make` build it:

```
rm works
make
```

```
cc -std=c17 -Wall -Wextra main.c works.c -o works
```

`make` prints each command it runs. This is the command from the Makefile, with every name filled in. It is the command you typed by hand, plus the three flags. There are no warnings and no errors.

Run it again, and you get the same line:

```
./works
```

```
All your tools work.
```

### Step 6: See `make` skip work

> **Stop and predict:** you have changed nothing. What will `make` do if you run it a second time?

```
make
```

```
make: Nothing to be done for `all'.
```

`works` is newer than `main.c`, `works.c` and `works.h`, so there is nothing to build. `make` only builds when something has changed. For three small files that saves no time worth talking about. For the game, with its many files, it will.

### Step 7: The other way to build

The script does the same job:

```
./build.sh
```

```
Built: works
```

It also needs the `./`, for the same reason as `./works`: it is a file in this folder, not a system tool.

### Step 8: Clean up

```
make clean
```

```
rm -f works
```

The executable is gone. Your source files are untouched, and you can build it again whenever you like.

### The whole week on one screen

| You type | What happens |
| -------- | ------------ |
| `cd ~/CFZME/WEEK001` | You go to the week's folder |
| `make` | The program is built |
| `./works` | The program runs |
| `echo $?` | You see the number `main` handed back |
| `./build.sh` | The program is built, the other way |
| `make clean` | The built program is deleted |

---

## Part 11: When the Compiler Says No

Sooner or later you will type something wrong. Everyone does, every day, for as long as they program. So it is worth breaking the program on purpose once, while nothing is at stake, to see what happens.

### What is a compiler error?

A **compiler error** is the compiler's message that your source code breaks a rule of C. After an error, no program is built. You fix the source file, and build again.

### Make one on purpose

Open `works.c` in your editor. Take the semicolon off the end of the `printf` line, so that it reads:

```c
    printf("All your tools work.\n")
```

Save the file, and build:

```
make
```

```
cc -std=c17 -Wall -Wextra main.c works.c -o works
works.c:16:37: error: expected ';' after expression
   16 |     printf("All your tools work.\n")
      |                                     ^
      |                                     ;
1 error generated.
make: *** [works] Error 1
```

### How to read it

Do not skim it. Read it from left to right, one piece at a time.

```
   works.c : 16 : 37 : error: expected ';' after expression
      |      |    |      |              |
      |      |    |      |              +-- what is wrong
      |      |    |      +-- how bad: an error stops the build
      |      |    +-- the column: count 37 characters along the line
      |      +-- the line number
      +-- the file
```

| Line of the message | What it tells you |
| ------------------- | ----------------- |
| `works.c:16:37: error: expected ';' after expression` | In `works.c`, on line 16, at column 37, a semicolon was expected |
| `   16 \|     printf("All your tools work.\n")` | The line itself, copied from your file |
| `      \|                                     ^` | A `^` that points at the exact spot |
| `      \|                                     ;` | The compiler's suggestion: put a `;` here |
| `1 error generated.` | How many errors there were |
| `make: *** [works] Error 1` | `make` saying that the command failed, so `works` was not built |

The compiler told you the file, the line, the column, the problem, and the fix. Compiler errors are not insults. They are directions.

Type `ls`, and you will see that there is no `works` in the folder. A program is never built from code with an error in it.

Now put the semicolon back, save, and run `make` again. The build is silent, and the program is back.

### One slip, many messages

Sometimes one small slip makes the compiler print several messages. Here is what it prints when the closing `"` is missing instead:

```c
    printf("All your tools work.\n);
```

```
cc -std=c17 -Wall -Wextra main.c works.c -o works
works.c:16:12: warning: missing terminating '"' character [-Winvalid-pp-token]
   16 |     printf("All your tools work.\n);
      |            ^
works.c:16:12: error: expected expression
works.c:17:2: error: expected ';' after expression
   17 | }
      |  ^
      |  ;
works.c:17:2: error: expected '}'
works.c:15:1: note: to match this '{'
   15 | {
      | ^
1 warning and 3 errors generated.
make: *** [works] Error 1
```

One missing sign, four complaints. Without the closing quote, the compiler thinks the string runs on to the end of the line. It swallows the `)` and the `;`, and then nothing that follows makes sense.

> **Watch out:** always fix the **first** message first, and build again. The later messages are often only echoes of the first one. Here the first message names the real problem exactly: `missing terminating '"' character`. Fix that, and all four vanish.

### Errors and warnings

| | Error | Warning |
| --- | --- | --- |
| It means | The code breaks a rule of C | The code is allowed, but looks like a mistake |
| Is a program built? | No | Yes |
| What you do | Fix it | Fix it too. The rule of this book is zero warnings. |

### The three most common slips in Week 1

| Slip | The first message says |
| ---- | ---------------------- |
| A missing `;` | `expected ';' after expression` |
| A missing `"` | `missing terminating '"' character` |
| A missing `}` | `expected '}'` |

> **Try it:** break your program in each of these three ways, one at a time. Read the message, find the line number in your editor, fix it, and build again. Ten minutes of this now will save you hours later.

---

## Part 12: Watch It Run: A First Look at LLDB

Your program starts, prints its line, and ends, all in far less time than a blink. What if you could stop it in the middle?

### What is a debugger?

A mistake in a program is called a **bug**. A **debugger** is a tool that runs your program under your control: it can stop the program at a line you choose, run it one line at a time, and show you what is going on inside. The debugger on your Mac is called **LLDB**.

You will use LLDB in the second notebook of every week. Today is only a first look: one stop, one step.

### Step 1: Build with `-g`

LLDB needs notes inside the program that tie the machine code back to the lines of your source files. The flag `-g` tells the compiler to add those notes. From the week's folder:

```
cc -g -std=c17 -Wall -Wextra main.c works.c -o works
```

### Step 2: Open the program in LLDB

```
lldb ./works
```

LLDB answers with a line that names your program, and then its own prompt:

```
(lldb)
```

Your program is **not** running yet. LLDB is waiting for you.

### Step 3: Choose a place to stop

A **breakpoint** is a mark that tells the debugger "stop here." Put one on `main`:

```
(lldb) breakpoint set --name main
Breakpoint 1: where = works`main + 24 at main.c:18:5, address = 0x0000000100000478
```

LLDB found `main` and tells you where it will stop: in `main.c`, on line 18. That is the first line of the body of `main`. (The long number at the end may be different on your Mac. Ignore it.)

### Step 4: Run

```
(lldb) run
```

```
Process 30553 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x0000000100000478 works`main at main.c:18:5
   15  	 */
   16  	int main(void)
   17  	{
-> 18  	    works_hello();
    	    ^
   19  	    return 0;
   20  	}
Target 0: (works) stopped.
```

(LLDB also prints one line that says the process was launched. It is left out here. The number after `Process` will be different on your Mac.)

Your program started and then froze. LLDB shows you your own source file, and an arrow `->` at line 18.

> **Watch out:** the arrow marks the line that will run **next**. It has not run yet. Look: nothing has been printed.

### Step 5: Run one line

> **Stop and predict:** `next` runs the line the arrow is on. What will appear on the screen, and where will the arrow be afterwards?

```
(lldb) next
All your tools work.
Process 30553 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100000480 works`main at main.c:19:5
   16  	int main(void)
   17  	{
   18  	    works_hello();
-> 19  	    return 0;
    	    ^
   20  	}
Target 0: (works) stopped.
```

There is your line of text. It appeared at the exact moment that line 18 ran, and not before. The arrow has moved on to line 19, `return 0;`.

### Step 6: Let it finish

```
(lldb) continue
Process 30553 resuming
Process 30553 exited with status = 0 (0x00000000)
```

`continue` lets the program run on freely. It ran `return 0;` and ended. Read the last line: `exited with status = 0`. That is the exit status again, the `0` from your `return 0;`, this time reported by LLDB.

### Step 7: Leave

```
(lldb) quit
```

Building with `-g` leaves a folder called `works.dSYM` next to the program. It holds the notes for LLDB. Remove both when you are done:

```
rm -rf works works.dSYM
```

### What you just did

| You typed | What it did |
| --------- | ----------- |
| `breakpoint set --name main` | Marked the start of `main` as a place to stop |
| `run` | Started the program. It stopped at the mark. |
| `next` | Ran one line of your source |
| `continue` | Let the program run to its end |
| `quit` | Left LLDB |

You stopped a running program, looked at it, moved it forward by one line, and watched the output appear. The second notebook, [Week 1a](WEEK001a.md), goes further: it steps **into** `works_hello`, so that you land inside `works.c`, and it shows you which function is waiting for which.

### Back to the game

Look at the two pictures in Part 1 once more. That game is built in exactly the way you built `works` today: source files and headers, a Makefile, the same compiler, the same flags. Its `main.c` is five lines long. It calls a function to start the game, a function to run it, and a function to stop it. Yours calls one function to print a line. The difference is size, not kind.

---

## Your Turn

Do these in order. Build with `make` after each change, and fix every error and warning before you move on. If you get lost, compare your files with the ones in `WEEK001`.

1. **Easy.** Change the text. In `works.c`, change `All your tools work.` to a sentence with your own name in it. Build and run. Which of the three C files did you have to change? Which did you not have to touch?

2. **Easy.** Take away the newline. Remove the `\n` from the string, build, and run. Look closely at what comes right after the full stop, and at where your prompt ends up. Put the `\n` back.

3. **Medium.** Print two lines. Add a second `printf` statement to the body of `works_hello`, below the first, with the text `Now the real work starts.` Predict the output before you run it.

4. **Medium.** Call it twice. Go back to one `printf`. In `main.c`, write the line `works_hello();` two times, one below the other. Predict the output. How many times is the text written in your source files, and how many times is it printed?

5. **Medium.** Hand back a different number. In `main.c`, change `return 0;` to `return 7;`. Build, run, and then type `echo $?`. Change it back to `0` afterwards.

6. **Hard.** Break it three ways, and read each first message. Put each one right before you try the next.
   - In `works.c`, misspell `printf` as `print`.
   - In `works.c`, delete the line `#include <stdio.h>`.
   - In `main.c`, delete the line `#include "works.h"`.

7. **Game.** The finished game shows a line of help at the top of the screen (look at Figure 1). Make `works_hello` print two lines: first `Pieces: 0 / 3   Drones: 8`, and below it `Mouse aim, WASD move, click to shoot, E for doors/exit`. You have just written the game's first words, in a terminal. Later in the book the same words will be drawn over a 3D room.

---

## Review

1. What is the difference between a source file and an executable?
2. What does a compiler do?
3. What is the difference between the Terminal and the shell?
4. Which one command installs the compiler, `make` and LLDB on a Mac? How do you check afterwards that the compiler is there?
5. What do the three C files of this week's program each hold?
6. What does `#include <stdio.h>` do, and why does `works.c` need it?
7. What does `\n` mean inside a string?
8. Which function does every C program start in, and what does `return 0;` at its end mean?
9. Why do you type `./works` and not just `works`?
10. The compiler prints `works.c:16:37: error: expected ';' after expression`. What do `works.c`, `16` and `37` tell you?

The answers are at the end of the book.

---

## Key Takeaways

1. A program is a list of orders for the processor. The processor understands only machine code, which is numbers.
2. You write source code in C, in plain-text files, with an editor. The compiler translates it into an executable.
3. The Terminal is a window in which you type commands. The shell is the program inside it that reads them.
4. `xcode-select --install` installs the Command Line Tools: the compiler `cc`, the build tool `make`, and the debugger `lldb`. Ask each for its `--version` to check that it is there.
5. Every program in this book is split into a header (`.h`), a source file with the bodies (`.c`), and a `main.c`.
6. A header is the menu: it lists what a module can do. `#include` pastes a header into the file that needs it.
7. Every C program starts in `main`. `return 0;` ends it and tells the system that all went well.
8. `printf` prints a string. `\n` inside the string ends the line.
9. `make` reads the Makefile and runs the compiler for you. It builds only when a file has changed.
10. You run a program in the folder you are in with `./` and its name.
11. Silence from the compiler means success. An error names the file, the line and the column. Fix the first one first.
12. LLDB can stop your program on any line and run it one line at a time.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Body** | The statements of a function, between `{` and `}`. |
| **Braces** | The signs `{` and `}`, which open and close a body. |
| **Breakpoint** | A mark that tells the debugger to stop the program at a certain place. |
| **Bug** | A mistake in a program. |
| **Build** | To turn the source files of a program into an executable. |
| **C** | The programming language of this book. |
| **Call** | To run a function by writing its name and round brackets. |
| **Clang** | The C compiler on a Mac. You start it with `cc`. |
| **Clone** | To copy a whole project from the internet with Git. |
| **Command** | One line that you give to the shell. |
| **Command Line Tools** | Apple's free package with the compiler, `make`, LLDB and Git. |
| **Comment** | Text in a file that the compiler skips. It is there for people. |
| **Compile** | To run the compiler on a source file. |
| **Compiler** | A program that reads source code and writes machine code. |
| **Compiler error** | The compiler's message that the code breaks a rule of C. No program is built. |
| **Debugger** | A tool that runs a program under your control, one line at a time. |
| **Declaration** | A line that announces that a function exists, without its body. |
| **Definition** | A function written out with its body. |
| **Directory** | Another word for folder. |
| **Doxygen comment** | A `/** ... */` comment above a function that says what the function does. |
| **Editor** | A program for writing and changing plain text. |
| **Escape sequence** | A backslash and a second sign that together stand for one special sign, such as `\n`. |
| **Executable** | A file that holds a program in machine code, ready to run. |
| **Exit status** | The number a program hands back to the system when it ends. Zero means all went well. |
| **Flag** | An option for the compiler, such as `-Wall`. |
| **Function** | A group of statements with a name. |
| **Git** | A tool that keeps track of the versions of a project and can copy a project from the internet. |
| **Header file** | A `.h` file that lists what a module can do. |
| **Home folder** | The folder that belongs to you. Its short name is `~`. |
| **Include guard** | The `#ifndef`, `#define` and `#endif` lines that make sure a header's text is used only once. |
| **`#include`** | The line that pastes the text of a header into a file. |
| **Linker** | The tool that joins compiled pieces into one program. `cc` starts it for you. |
| **LLDB** | The debugger on a Mac. |
| **Machine code** | Orders for the processor, in the form of numbers. |
| **`main`** | The function in which every C program starts. |
| **`make`** | A tool that reads a Makefile and runs the build commands for you. |
| **Makefile** | The recipe that `make` follows to build a program. |
| **Makefile variable** | A name in a Makefile that stands for a piece of text. |
| **Module** | A `.h` file and a `.c` file that belong together, such as `works.h` and `works.c`. |
| **Newline** | The invisible sign that ends a line. In a string it is written `\n`. |
| **Option** | A switch, starting with `-` or `--`, that changes how a command works. |
| **Path** | The way to a file or folder, written as folder names split by `/`. |
| **Plain text** | Text that is only letters and signs, with no hidden layout. |
| **Preprocessor** | The step that handles the `#` lines before the compiler reads the code. |
| **`printf`** | The standard library function that prints text. |
| **Processor** | The chip in the computer that follows the orders of a program. |
| **Program** | A list of orders for a computer. |
| **Prompt** | The text the shell prints when it is ready for your next command. |
| **`return`** | The statement that ends a function and hands a value back. |
| **Rule** | A part of a Makefile that says what to build, what it needs, and the command to run. |
| **Run** | To start an executable, so that the processor follows its orders. |
| **Script** | A text file of commands for the shell. |
| **Semicolon** | The sign `;`, which ends a statement. |
| **Shell** | The program inside the Terminal that reads and carries out your commands. |
| **Source code** | The text of a program, as a person writes it. |
| **Source file** | A file that holds source code. In C its name ends in `.c`. |
| **Standard library** | The collection of ready-made functions, such as `printf`, that comes with the compiler. |
| **Statement** | One order in C. Most statements end with a semicolon. |
| **String** | A run of letters between double quotes, such as `"All your tools work.\n"`. |
| **Target** | The thing a Makefile rule builds, written before the colon. |
| **Terminal** | The app in which you type commands. |
| **Visual Studio Code** | A free editor for code. |
| **Warning** | The compiler's message that code is allowed but looks like a mistake. |
| **Working directory** | The folder the shell is in right now. |

---

Next: [Week 1a — Every Line and Every Step in LLDB](WEEK001a.md).
