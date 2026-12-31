# Week 13: Meet Blender: Your First Box, by Hand and by Script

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

- Install **Blender** on a Mac and check its version from Terminal
- Name the four parts of the Blender window, and orbit, pan and zoom the 3D view with a trackpad or a mouse
- Add a cube, read and type its **Location** and **Dimensions**, and move, scale and rotate it with G, S and R
- Say why every size in this book is a **binary fraction** of a meter, and why this project treats **Y** as up
- Export a scene to a **glTF** file with the two options that matter
- Read a short **Python** script: imports, variables, tuples, functions with type hints, docstrings and `for` loops
- Run Blender **headless** with a script, and explain every line of the real `clear_scene`, `add_box` and `export` functions of the level builder
- Load a model in C with `LoadModel`, draw it with `DrawModel`, give it back with `UnloadModel`, and pass a file name to your program with `argc` and `argv`

This week belongs to **Chapter 13: Meet Blender** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 12

Last week you built the **player** module, `player.h` and `player.c`.

- A `Player` is five numbers: a `position` (x, y, z), a `yaw` (the turn left and right) and a `pitch` (the look up and down).
- `player_init` puts the player at (0, 1.7, 0), facing -Z. The 1.7 is the eye height.
- `player_turn` aims with the mouse or the arrow keys. `player_walk` moves with W, A, S and D.
- `player_camera` builds a fresh `Camera3D` from the player every frame.

```
                 -Z  (yaw 0 faces this way)
                  ^
                  |
                  |
   -X  <----------o---------->  +X   (the player's right at yaw 0)
                  |
                  |     o = the player at (0, 1.7, 0)
                  v
                 +Z
```

You walked on an open grid with four coloured cubes for landmarks. Those cubes were drawn by code: one `DrawCube` call each. That works for four cubes. It does not work for a building. The finished game's level has hundreds of boxes, with textures and baked light.

Nobody types a building into a C file. You **model** it in another program, save it to a file, and let the game load the file. That other program is Blender, and this week you meet it.

`player.h` and `player.c` are in this week's folder again, and they have not changed by one byte.

---

## Part 1: What Blender Is, and How to Get It

### What is Blender?

**Blender** is a free program for making 3D things: shapes, materials, lights, pictures and films. It runs on a Mac, it costs nothing, and you may use what you make with it for anything.

To **model** is to build a 3D shape. The shape you build is called a **model**. In this book, Blender has one job: it makes the models, and your C program shows them.

```
+-------------------+        +-----------------+        +-------------------+
|      BLENDER      |        |    box.glb      |        |   YOUR C PROGRAM  |
|                   |        |                 |        |                   |
|  you build boxes  | -----> |  a file that    | -----> |  LoadModel reads  |
|  by hand or with  | export |  holds the      |  load  |  it, DrawModel    |
|  a Python script  |        |  shapes         |        |  draws it         |
+-------------------+        +-----------------+        +-------------------+
```

There are two ways to tell Blender what to build:

| Way | How | Good for |
| --- | --- | -------- |
| **By hand** | You click and type in the Blender window | Learning what each tool does, and trying ideas |
| **By script** | You write the steps in a Python file, and Blender runs the file | Getting the same result every time, with exact numbers |

You will do both this week, and build the same small scene each way. The game's level is built by a script, `engine/build_level.py`. But a script is only a list of the same steps you would do by hand. So you learn the hand steps first.

### Installing Blender on a Mac

1. Open a web browser and go to `blender.org`. Click **Download**.
2. Choose the macOS version for your Mac's chip. A Mac from 2020 or later almost certainly has **Apple Silicon**. To check, click the Apple menu and then **About This Mac**. If the line says `Chip: Apple M1` (or M2, M3 and so on), choose Apple Silicon.
3. The download is a file that ends in `.dmg`. Double-click it. A small window opens with the Blender icon and a shortcut to your **Applications** folder.
4. Drag the Blender icon onto the Applications shortcut. That copies Blender into `/Applications`.
5. Close the small window. You can drag the `.dmg` file to the Trash.

This book uses **Blender 5**. A newer version will also work for the steps this week.

> **Watch out:** the first time you open a program you downloaded, macOS may ask "Are you sure you want to open it?" Click **Open**. It asks only once.

### Checking it from Terminal

On a Mac, an app such as `Blender.app` is really a folder. The program itself is a file deep inside it. This is the full path:

```
/Applications/Blender.app/Contents/MacOS/Blender
```

Ask it for its version. Type this in Terminal, all on one line:

```
/Applications/Blender.app/Contents/MacOS/Blender --version
```

It prints a page of text and opens no window. Here are the first lines, on the Mac this book was written on:

```
Blender 5.2.3 LTS
	build date: 2026-10-22
	build time: 01:31:22
	build commit date: 2026-10-21
	build commit time: 09:21
	build hash: e13b728c6880
	build branch: blender-v5.2-release
	build platform: Darwin
	build type: Release
```

| Line | What it tells you |
| ---- | ----------------- |
| `Blender 5.2.3 LTS` | The version. The first number is the one that matters: 5. |
| `build platform: Darwin` | Darwin is the core of macOS. This is a Mac build. |
| `build type: Release` | The normal, finished kind of build. |

Your numbers may be newer. If Terminal answers `No such file or directory`, Blender is not in `/Applications`. Go back to step 4.

> **Look deeper:** this is the same idea as `cc --version` in Week 1. A program that answers when you ask for its version is installed and ready. You will type this long path again in Part 8, to run a script.

---

## Part 2: A Tour of the Window

Open Blender by double-clicking it in Applications. A small picture, the **splash screen**, sits in the middle. Click anywhere outside it and it goes away.

Blender's window is split into areas. Each area is called an **editor**. Four of them are open when Blender starts.

```
+-------------------------------------------------+------------------+
|  File  Edit  Render  Window  Help               |                  |
+-------------------------------------------------+    OUTLINER      |
|                                                 |  (the list of    |
|                                                 |   every object)  |
|                                                 +------------------+
|                 3D VIEWPORT                     |                  |
|          (where you see and build)              |   PROPERTIES     |
|                                                 |  (the settings   |
|                                                 |   of the thing   |
|                                                 |   you selected)  |
+-------------------------------------------------+                  |
|  TIMELINE  (for animation; not used this week)  |                  |
+-------------------------------------------------+------------------+
```

| Editor | Where it is | What it is for |
| ------ | ----------- | -------------- |
| **3D Viewport** | The big area in the middle | You look at the scene here, and you build here. Almost all your time is spent in it. |
| **Outliner** | Top right | A list of every object in the scene, by name. Click a name to select that object. |
| **Properties** | Bottom right | The settings of the selected object, the scene and the render. It has a column of small icons, one for each page of settings. |
| **Timeline** | Along the bottom | For things that move over time. This book animates in C, not in Blender, so you can ignore it. |

### What is in the scene when Blender starts?

A **scene** is everything Blender is holding at the moment. An **object** is one thing in the scene. A new scene is not empty. It has three objects, and the Outliner lists them:

| Object | What it is |
| ------ | ---------- |
| `Camera` | Where a rendered picture is taken from |
| `Cube` | A grey cube in the middle of the world. People call it the **default cube**. |
| `Light` | A lamp, so that a rendered picture is not black |

This was checked by asking Blender itself for the names of its starting objects. It answered `['Camera', 'Cube', 'Light']`.

### What is the grid on the floor?

The 3D Viewport shows a grey grid. Each square of the grid is **one meter** on a side. The red line is the **X axis** and the green line is the **Y axis**. Where they cross is the **origin**: the point (0, 0, 0), the middle of the world.

In the top right corner of the viewport there is a small ball with three coloured arms, marked X, Y and Z. It is the **navigation gizmo**. It always shows which way the three axes point, however you turn the view.

> **Watch out:** one rule of Blender's window catches everyone. **A key press goes to the editor that the mouse pointer is over.** If you press a key and nothing happens, or something odd happens, look at where your pointer is. For every key in this chapter, keep the pointer over the 3D Viewport.

---

## Part 3: Moving Around and Selecting

### The three moves of the view

You cannot build what you cannot see from the right side. There are three ways to move your view, and they have the same names in every 3D program.

| Move | What it does |
| ---- | ------------ |
| **Orbit** | Swings your view round the scene, like walking round a table while looking at its middle |
| **Pan** | Slides your view sideways or up and down, without turning |
| **Zoom** | Moves your view nearer or further away |

None of these moves anything in the scene. They only move **you**.

| Move | Laptop trackpad | Mouse with a wheel |
| ---- | --------------- | ------------------ |
| Orbit | Drag with two fingers | Hold the wheel down and drag |
| Pan | Hold **Shift**, drag with two fingers | Hold **Shift**, hold the wheel down and drag |
| Zoom | Pinch with two fingers, or hold **Ctrl** and drag with two fingers | Roll the wheel |

You can also drag the navigation gizmo to orbit, and click one of its coloured arms to look straight along that axis.

> **Try it:** orbit all the way round the default cube. Then pan until it leaves the middle of the view. Then zoom far out until it is a dot. You are lost on purpose. Now move the pointer over the viewport and press the **Home** key (on a laptop: **fn** and the left arrow). The view jumps back to show everything. If that key does nothing, choose **View > Frame All** from the menu at the top left of the viewport.

### Looking straight along an axis

Blender uses the number pad for fixed views.

| Key | View |
| --- | ---- |
| Numpad **1** | From the front |
| Numpad **3** | From the right |
| Numpad **7** | From the top |
| Numpad **5** | Switch between **perspective** (far things look smaller, as in the game) and **orthographic** (far things stay the same size, as on a building plan) |
| Numpad **.** | Zoom to the selected object |

A laptop has no number pad. There are three ways round that:

| Way | How |
| --- | --- |
| The menu | **View > Viewpoint > Front**, **Right** or **Top**. It is the same thing as the keys. |
| The gizmo | Click the X, Y or Z arm of the navigation gizmo. |
| The top-row numbers | Open **Edit > Preferences**, click **Input**, and tick **Emulate Numpad**. Now the 1, 3, 7 and 5 keys above the letters act as the number pad. |

### Selecting

To **select** an object is to pick it as the thing your next action applies to.

| Action | How |
| ------ | --- |
| Select one object | Click it in the viewport, or click its name in the Outliner |
| Select everything | Press **A** |
| Select nothing | Hold **Option** and press **A**, or click on empty space |

A selected object has a bright outline round it. The last object you selected is the **active object**. Remember those two words. The script in Part 8 uses them: after it adds a cube, it asks Blender for "the active object" to get hold of the cube it just made.

---

## Part 4: Your First Box, by Hand

In this part you build a tiny scene by hand: a 1 m crate with a small lid on it, standing on a floor slab. In Part 9 a script builds the very same scene. In Part 13 you walk round it in your own C program.

### What is a mesh?

A **mesh** is a shape made of three kinds of parts:

| Part | What it is | A cube has |
| ---- | ---------- | ---------- |
| **Vertex** | A corner point. The plural is **vertices**. | 8 |
| **Edge** | A straight line between two vertices | 12 |
| **Face** | A flat piece of surface with edges all round it | 6 |

```
            v-----------v
           /|          /|          v = a vertex (8 of them)
          / |         / |          each line = an edge (12)
         v-----------v  |          each flat side = a face (6)
         |  |        |  |
         |  v--------|--v
         | /         | /
         |/          |/
         v-----------v
```

Every solid thing in the finished game is a mesh, and almost every mesh in its level is a box. A box is all you need to build a room.

### Step 1: empty the scene

1. Move the pointer over the 3D Viewport.
2. Press **A**. Everything is selected: the camera, the cube and the light.
3. Press **X**. A small menu appears. Choose **Delete**.

The scene is now empty. **X** is the delete key in Blender. (The **Delete** key works too.)

Why throw the default cube away when you are about to add a cube? Because you should know how to start from nothing. The script starts from nothing too.

### Step 2: add a cube

1. Press **Shift+A**. This opens the **Add** menu. (It is also at the top of the viewport: **Add**.)
2. Choose **Mesh > Cube**.

A cube appears at the origin.

![A large orange cube standing on a grey studio floor.](img/WEEK013-FIG01.png)

**Figure 1.** The cube that **Add > Mesh > Cube** gives you. It is **2 m** on every edge, and its center is at the origin. (This picture, like the next three, was rendered by a script, with Y as up and a studio floor placed under the cube. The cube in your viewport is grey, and it sits half above Blender's grid and half below it, because its center is at the origin.)

> **Stop and predict:** the cube is 2 m wide and its center is at X = 0. Where is its left face? Where is its right face?

At X = -1 and X = +1. A box always reaches **half its size** each way from its center. You will meet this sum again in the script.

### Step 3: read its numbers in the N panel

Press **N**. A narrow panel slides out of the right edge of the viewport. It is called the **Sidebar**, and everyone calls it the **N panel**. Click its **Item** tab.

```
+---------------------------+
|  Transform                |
|                           |
|  Location:                |
|     X      0 m            |
|     Y      0 m            |
|     Z      0 m            |
|                           |
|  Rotation:                |
|     X      0°             |
|     Y      0°             |
|     Z      0°             |
|                           |
|  Scale:                   |
|     X      1.000          |
|     Y      1.000          |
|     Z      1.000          |
|                           |
|  Dimensions:              |
|     X      2 m            |
|     Y      2 m            |
|     Z      2 m            |
+---------------------------+
```

| Group | What it says |
| ----- | ------------ |
| **Location** | Where the object's center is, in meters from the origin |
| **Rotation** | How far it is turned about each axis, in degrees |
| **Scale** | How much it is stretched along each axis. 1 means "not stretched". |
| **Dimensions** | How big it is along each axis, in meters, after the stretch |

These boxes are not only for reading. Click in one, type a number, and press **Return**. The object changes. This is the most exact way to work in Blender, and it is how this book works: **you type numbers; you do not drag things roughly into place.**

### Step 4: make it 1 m with S

The crate should be 1 m, and the cube is 2 m. So it must become half as big.

1. Make sure the cube is selected and the pointer is over the viewport.
2. Press **S**. The cube starts to grow and shrink as you move the mouse. Do not click.
3. Type `0.5` and press **Return**.

**S** is for **scale**: to make something bigger or smaller. Typing a number after it gives an exact amount. Look at the N panel now:

| Group | Before | After `S 0.5` |
| ----- | ------ | ------------- |
| Scale | 1.000, 1.000, 1.000 | 0.500, 0.500, 0.500 |
| Dimensions | 2 m, 2 m, 2 m | 1 m, 1 m, 1 m |

The cube is 1 m now. But look at **Scale**: it says 0.5. Blender did not rebuild the mesh. It kept the 2 m mesh and wrote a note on the object: "show me at half size".

That note causes trouble later, because some tools measure the mesh and ignore the note. So you remove it:

4. Press **Ctrl+A** and choose **Scale**.

This is called **applying the scale**. Blender bakes the stretch into the mesh itself, so the vertices really move, and it sets the note back to 1. Dimensions still says 1 m, and Scale now says 1.000. The mesh is truly 1 m.

> **Look deeper:** hold on to this idea: "the size can live in the object's note, or in the mesh itself". In Part 8 you will see that the level script never writes the note at all. It changes the mesh directly, with one line, and the reason is the same.

### Step 5: lift it onto the ground with G

The crate's center is at the origin, so half of it is below the ground. It must go up by half its height: 0.5 m. In this project **Y is up**. (Part 5 explains why. For now, trust it.)

1. Press **G**. The cube follows the mouse. Do not click.
2. Press **Y**. A green line appears: the cube can now move only along the Y axis.
3. Type `0.5` and press **Return**.

**G** is for **grab**: to move something. Pressing an axis letter after G locks the move to that axis. The N panel now says Location Y = 0.5 m.

You could also have clicked in the **Location Y** box and typed `0.5`. Both ways give the same result. Use the one you like.

![A smaller orange cube standing on the grey floor.](img/WEEK013-FIG02.png)

**Figure 2.** The same cube after `S 0.5` and `G Y 0.5`, seen from the same place as Figure 1. Each edge is now 1 m, half of what it was, and the cube stands with its bottom face on the ground at Y = 0.

### The three letters: G, S and R

| Key | Name | Does | With a typed number |
| --- | ---- | ---- | ------------------- |
| **G** | Grab | Moves | `G X 2` and Return moves it 2 m along X |
| **S** | Scale | Resizes | `S 0.5` and Return halves it; `S Y 2` and Return doubles it along Y only |
| **R** | Rotate | Turns | `R Y 45` and Return turns it 45 degrees about the Y axis |

All three work the same way: press the letter, press an axis letter if you want only one axis, type a number, press **Return**. To give up half way, press **Esc**, and nothing changes. To take back something you finished, press **Cmd+Z**.

> **Try it:** press `R`, `Y`, type `45`, press Return. The crate turns like a box on a turntable. Now press **Cmd+Z** to undo it. Every box in the game's level is **axis-aligned**: its edges run along X, Y and Z, never at an angle. That is what will make walls easy to bump into in Week 19. So the level uses G and S, and almost never R.

### Step 6: name it

Press **F2**, type `Crate`, and press **Return**. Look at the Outliner: the object is now called `Crate`. Names matter. Soon there will be dozens of boxes.

### Step 7: the floor slab

1. Press **Shift+A** and choose **Mesh > Cube**. A new 2 m cube appears at the origin, with the crate half inside it. That is fine.
2. In the N panel, under **Dimensions**, type **X** `8`, **Y** `0.25`, **Z** `8`. Press **Tab** to jump from one box to the next.
3. Under **Location**, type **X** `0`, **Y** `-0.125`, **Z** `0`.
4. Press **Ctrl+A** and choose **Scale**.
5. Press **F2** and name it `Floor`.

A **slab** is a wide, thin box. This one is 8 m by 8 m and a quarter of a meter thick.

> **Stop and predict:** the slab is 0.25 m thick and its center is at Y = -0.125. Where is its top face?

At -0.125 + 0.125 = **0**. The slab's top is exactly at the ground, which is exactly where the crate's bottom is. The crate stands on the floor with no gap and no overlap.

![The orange cube standing on a pale grey slab that covers most of the darker studio floor.](img/WEEK013-FIG03.png)

**Figure 3.** The floor slab added. It is the paler grey surface under the crate. You can see its far edges and its far corner against the darker studio floor behind it.

### Step 8: the lid

1. Press **Shift+A** and choose **Mesh > Cube**.
2. Set **Dimensions** to **X** `0.5`, **Y** `0.25`, **Z** `0.5`.
3. Set **Location** to **X** `0`, **Y** `1.125`, **Z** `0`.
4. Press **Ctrl+A** and choose **Scale**.
5. Press **F2** and name it `Lid`.

The crate's top is at Y = 1. The lid is 0.25 m tall, so its center goes at 1 + 0.125 = 1.125.

![The orange cube with a small blue box on the middle of its top.](img/WEEK013-FIG04.png)

**Figure 4.** The lid added: the small blue box in the middle of the crate's top. It is half as wide as the crate, so it leaves a border of a quarter of a meter all the way round.

### The whole scene as a table

| Object | Location (X, Y, Z) | Dimensions (X, Y, Z) |
| ------ | ------------------ | -------------------- |
| `Floor` | 0, -0.125, 0 | 8, 0.25, 8 |
| `Crate` | 0, 0.5, 0 | 1, 1, 1 |
| `Lid` | 0, 1.125, 0 | 0.5, 0.25, 0.5 |

Look at the X and Z columns of Location: every one is 0. All three boxes are centered on the same upright line. So the scene is **symmetric**: its left half is a mirror image of its right half, and its front half mirrors its back half.

> **Watch out:** your Blender viewport will not look like Figures 3 and 4. In the viewport the floor slab stands upright like a wall, and the crate and lid stick out of its side. Nothing is wrong. Blender's window draws **Z** as up, and you built with **Y** as up. Part 5 explains, and the export in Part 6 keeps your numbers exactly as you typed them.

### A first look at Edit Mode

So far you have worked in **Object Mode**: you moved and sized whole objects. There is another mode.

1. Click the `Crate` to select it.
2. Press **Tab**.

The crate's corners turn into dots and its edges into lines you can click. This is **Edit Mode**. In it you change the mesh itself: you can pick one vertex, one edge or one face and move it. The keys **1**, **2** and **3** above the letters choose which of the three you pick.

3. Press **Tab** again to go back to Object Mode.

| Mode | You work on | Used in this book for |
| ---- | ----------- | --------------------- |
| **Object Mode** | Whole objects | Almost everything: adding, placing and sizing boxes |
| **Edit Mode** | The vertices, edges and faces inside one object | Looking closely. The scripts do their mesh work in code. |

That is all you need of Edit Mode for now. The thing to remember is that **Tab** switches it on and off. If G and S ever start to behave strangely, you are probably in Edit Mode by accident. Press Tab.

---

## Part 5: Meters, Binary Fractions, and Which Way Is Up

### One unit is one meter

Blender measures in **meters**. One square of its grid is 1 m. raylib has no unit of its own: a `1.0f` is just a number. So this book makes one promise and keeps it everywhere:

**One unit is one meter, in Blender and in C.**

That is why last week's eye height is `1.7f` and the walking speed is `4.0f`: 1.7 m and 4 m each second. A crate that is 1 m in Blender is 1 m in the game, and comes up to about the player's waist.

### What is a binary fraction?

Look back at the numbers in the scene: 8, 1, 0.5, 0.25, 0.125, 1.125. They were chosen with care. None of them is a number like 0.1 or 0.3.

A **binary fraction** is a fraction you get by halving: 1/2, 1/4, 1/8, 1/16 and so on, or a sum of those.

| Fraction | As a decimal | Halvings of 1 |
| -------- | ------------ | ------------- |
| 1/2 | 0.5 | one |
| 1/4 | 0.25 | two |
| 1/8 | 0.125 | three |
| 1/16 | 0.0625 | four |
| 1/32 | 0.03125 | five |

A computer stores numbers in **binary**: with the digits 0 and 1 only. In binary, each place after the point is worth half of the one before it. So a binary fraction fits a `float` **exactly**, with nothing left over. Most other fractions do not.

You already know this problem from ordinary numbers. Try to write one third as a decimal: 0.3333... It never ends, so you have to stop somewhere, and what you wrote is slightly wrong. In binary, **one tenth** has the same problem. It never ends. The computer stops after a fixed number of digits and stores something close to 0.1.

You can see it. Python comes with the Mac's developer tools, and it can print many digits. In Terminal:

```
python3 -c 'print(f"{0.1:.20f}")'
```

```
0.10000000000000000555
```

```
python3 -c 'print(f"{0.125:.20f}")'
```

```
0.12500000000000000000
```

The stored 0.1 is a little too big. The stored 0.125 is exactly right.

### Why does a tiny error matter?

Because errors add up, and then two numbers that should be the same are not.

> **Stop and predict:** is 0.1 + 0.2 equal to 0.3? Is 0.125 + 0.25 equal to 0.375?

```
python3 -c "print(0.1 + 0.2)"
```

```
0.30000000000000004
```

```
python3 -c "print(0.1 + 0.2 == 0.3)"
```

```
False
```

```
python3 -c "print(0.125 + 0.25 == 0.375)"
```

```
True
```

With tenths, the sum misses. With binary fractions, it lands exactly.

Now think about a level. The same place is worked out in more than one way. The right face of one box is "its center plus half its width". The left face of the box beside it is "its own center minus half its own width". Those two faces are meant to touch. If the two sums come out a hair apart, there is a crack you can see light through, or a sliver where two surfaces overlap and flicker.

```
   box A                 box B
   center + half         center - half
        |                     |
        v                     v
   -----+                     +-----
        |  <-- must be the -> |
   -----+      SAME number    +-----
```

The same goes for mirrored halves. A room has a wall at 6.25 m to the left of its middle and one 6.25 m to the right. If every number in the sums is a binary fraction, the two walls land at exactly -6.25 and +6.25, and the left half of the room is a perfect mirror of the right.

So the rule of this book is: **every size and every position is a binary fraction of a meter.** In the finished level, every number is a multiple of 1/32 m.

| Allowed | Not allowed | Use instead |
| ------- | ----------- | ----------- |
| 0.5, 0.25, 0.125, 0.375, 2.5, 6.25 | 0.1 | 0.125 |
| | 0.3 | 0.25 or 0.3125 |
| | 0.7 | 0.75 |

> **Look deeper:** 0.375 is in the "allowed" column. It is not a single halving, but it is 1/4 + 1/8, a sum of halvings, so it is exact too. A quick test for any number: keep doubling it. If you reach a whole number, it is a binary fraction. 0.375 doubles to 0.75, then 1.5, then 3. It passes. 0.1 doubles to 0.2, 0.4, 0.8, 1.6, 3.2, 6.4, 12.8... and never gets there.

### Which way is up?

Every 3D program has to pick which axis points at the sky. They did not all pick the same one.

| Program or format | Up axis |
| ----------------- | ------- |
| Blender's window | **Z** |
| raylib (and your `Camera3D`, with `up` = (0, 1, 0)) | **Y** |
| The glTF file format | **Y** |

```
     Blender's window                 raylib and glTF

          Z (up)                          Y (up)
          |                               |
          |                               |
          o------ X                       o------ X
         /                               /
        Y  (away from you)              Z  (toward you)
```

Blender's exporter has a switch for this, called **+Y Up**. When it is on, the exporter turns the whole scene on its way out, so that Blender's Z becomes the file's Y. That works. But it means every position has two forms: the one you typed in Blender and a different one in C, with two axes swapped and one sign flipped. You would have to convert in your head for the rest of the book.

This project does the simple thing instead. **It builds with Y as up from the start, and switches the exporter's turn off.** A number you type in Blender, or write in a script, is the same number in the file and the same number in C.

| | The usual way (+Y Up on) | This project (+Y Up off) |
| --- | --- | --- |
| The crate's center in Blender | (0, 0, 0.5) | (0, 0.5, 0) |
| The crate's center in C | (0, 0.5, 0) | (0, 0.5, 0) |
| In Blender's window it looks | Upright | Lying on its side |
| Numbers to convert in your head | All of them | None |

The price is the one in the last-but-one row. Blender's window still draws Z as up, so your scene looks tipped over in it. That is a small price. The level is built by a script, and a script does not care what the window looks like. And the figures in this book are rendered with a camera that treats Y as up, so they look the way the game does.

---

## Part 6: Exporting to glTF

### What is glTF?

To **export** is to save your work in a format that another program can read. Blender's own files end in `.blend`, and raylib cannot read those.

**glTF** is a free, open file format for 3D models. It was made for exactly this job: carrying a model from the program that made it to the program that shows it. It comes in two kinds:

| Ending | What it is |
| ------ | ---------- |
| `.gltf` | A text file, usually with more files beside it |
| `.glb` | The **binary** kind: everything packed into one file |

This book always uses `.glb`. One model, one file.

### Exporting by hand

1. Choose **File > Export > glTF 2.0 (.glb/.gltf)**. A file window opens. Its right-hand side holds the export options.
2. Set **Format** to **glTF Binary (.glb)**.
3. Open the **Transform** section and **untick +Y Up**.
4. Go to this week's folder, `WEEK013`, and into a folder called `out` inside it. (Make the folder if it is not there.)
5. Name the file `box_mine.glb` and click **Export glTF 2.0**.

| Option | Set it to | Why |
| ------ | --------- | --- |
| **Format** | glTF Binary (.glb) | One file that holds everything |
| **+Y Up** | Off | Keep the numbers exactly as you typed them, as Part 5 explained |

Those are the two that matter this week. Leave every other option as it is. Later weeks turn on one more, for textures.

> **Watch out:** **+Y Up** is ticked when you first open the export window. If you forget to untick it, the scene is turned on its way out, and in your C program the floor slab stands up like a wall.

You now have a model file made entirely by hand. Keep it. In Part 13 you will open it in your own viewer.

### By hand, and by script

Here is everything you did, and the line of Python that does the same thing. The next three parts explain the right-hand column.

| By hand | In the script |
| ------- | ------------- |
| A, X, Delete | `bl.clear_scene()` |
| Shift+A, Mesh, Cube, type Dimensions and Location, apply Scale, name it | `bl.add_box(name, center, size, material)` |
| File, Export, glTF 2.0, Binary, untick +Y Up | `bpy.ops.export_scene.gltf(...)` |

---

## Part 7: A First Look at Python

### Why a second language?

**Python** is a programming language, like C. Blender has Python built into it: anything you can do with a click, a line of Python can do too. So the script that builds the game's level is written in Python, not in C.

You are not going to become a Python programmer this week. You need to **read** it, well enough to follow the level scripts of the next four weeks and to change their numbers. You already know variables, functions, loops and strings from C. Python has all of them. It just spells them differently.

| | C | Python |
| --- | --- | ------ |
| How it runs | Compiled first into a program, then run | Run straight from the text, a line at a time, by a program called the **interpreter** |
| A block of code | Between `{` and `}` | **Indented** by four spaces, after a line that ends with `:` |
| End of a statement | `;` | The end of the line |
| A comment | `// ...` or `/* ... */` | `# ...` |
| A variable's type | Must be written: `float x = 2.0f;` | Optional: `x = 2.0` or `x: float = 2.0` |
| A function | `float half(float length)` | `def half(length: float) -> float:` |
| Nothing | `void` | `None` |
| Text | `"double quotes"` only | `"double"` or `'single'` quotes |

The biggest change is the second row. In C the indentation is only for people; the braces do the work. **In Python the indentation is the braces.** Lines that are indented the same amount belong to the same block. Get the spaces wrong and the program is wrong.

### `first.py`

Here is a whole Python program. It is in this week's folder. It works out where the two faces of a box are on each axis, the sum from Part 4.

```python
#!/usr/bin/env python3
"""Print the low and high edge of a box on each axis: a first Python program.

Run it from the ``WEEK013`` folder::

    python3 first.py
"""

from __future__ import annotations

from pathlib import Path

#: The folder this script lives in.
HERE: Path = Path(__file__).resolve().parent

#: The center and the size of one box, as x, y, z in meters.
CENTER: tuple[float, float, float] = (0.0, -0.125, 0.0)
SIZE: tuple[float, float, float] = (8.0, 0.25, 8.0)


def half(length: float) -> float:
    """Return half of a length.

    Args:
        length: The length to halve, in meters.

    Returns:
        Half of the length, in meters.
    """
    return length / 2.0


def main() -> None:
    """Print the script's folder, then the box's two edges on each axis.

    Returns:
        None.
    """
    print(f"This script lives in {HERE.name}")
    for k in range(3):
        low = CENTER[k] - half(SIZE[k])
        high = CENTER[k] + half(SIZE[k])
        print(f"axis {k}: low {low} high {high}")


if __name__ == "__main__":
    main()
```

### Breaking Down the Code: `first.py`

```python
#!/usr/bin/env python3
```

The same kind of first line as in `build.sh`: it names the program that runs this file. Here it says "find `python3` and run me with it". Python itself treats the line as a comment, because it starts with `#`.

```python
"""Print the low and high edge of a box on each axis: a first Python program.

Run it from the ``WEEK013`` folder::

    python3 first.py
"""
```

Text between two sets of three double quotes is a string that may run over many lines. When such a string is the first thing in a file, or the first thing inside a function, it is a **docstring**: the description of that file or function. It does the job that the file header and the Doxygen comments do in C. Python ignores what it says. It is for the reader.

```python
from __future__ import annotations
```

A housekeeping line that every script in this book has. It tells Python to treat the type hints (you will meet them in a moment) as plain notes and not to work them out while the program runs. Without it, some of the hints in the level scripts would fail on older versions of Python.

```python
from pathlib import Path
```

To **import** is to bring in code that someone else wrote, so that you can use it. It is Python's `#include`. A file of Python code that can be imported is called a **module**. This line says: "from the module `pathlib`, bring in the thing called `Path`." `Path` is a type that holds the path of a file or a folder. `pathlib` comes with Python.

There are two spellings of import, and you will see both:

| Line | After it, you write |
| ---- | ------------------- |
| `import sys` | `sys.path` (the module's name, a dot, then the thing) |
| `from pathlib import Path` | `Path` (just the thing) |
| `import build_level as bl` | `bl.add_box` (a short name you chose, a dot, then the thing) |

```python
#: The folder this script lives in.
HERE: Path = Path(__file__).resolve().parent
```

The first line is a comment. (`#:` is a plain `#` comment. The colon is a habit of this book's scripts that marks "this comment describes the variable below".)

The second line makes a **variable** called `HERE`. Read it in three pieces:

| Piece | Meaning |
| ----- | ------- |
| `HERE` | The variable's name. Capitals mean "set once, never changed", like a `#define` in C. |
| `: Path` | A **type hint**: a note that says "this holds a `Path`". |
| `= Path(__file__).resolve().parent` | The value. |

`__file__` is a name Python fills in for you: the path of the file that is running. `Path(__file__)` turns that text into a `Path`. `.resolve()` makes it a full path, starting from the top of the disk. `.parent` is the folder that holds it. So `HERE` is the `WEEK013` folder, wherever you put it. It is the same trick as `HERE="$(cd "$(dirname "$0")" && pwd)"` in `build.sh`.

The dots are the same dots as in C's `game.player`: "the thing on the right, belonging to the thing on the left". In Python a value can own functions as well as fields, which is why you can write `.resolve()` after a path.

> **Look deeper:** a type hint is a **note**, not a rule. Python does not check it. You could write `HERE: Path = 42` and Python would run it. In C the type is a law the compiler enforces. In Python it is a label for the reader, and for tools that check code. This book writes a hint on every variable and every function anyway, so that you always know what kind of value you are looking at.

```python
#: The center and the size of one box, as x, y, z in meters.
CENTER: tuple[float, float, float] = (0.0, -0.125, 0.0)
SIZE: tuple[float, float, float] = (8.0, 0.25, 8.0)
```

Two more variables, and a new kind of value. A **tuple** is a fixed row of values, written in round brackets with commas between them. `(0.0, -0.125, 0.0)` is a tuple of three numbers. It is Python's quick way of writing what C would need a struct for: "these three numbers belong together".

The hint `tuple[float, float, float]` says "a tuple of exactly three floats". A Python `float` is a number with a fraction. It is the size of a C `double`, twice as exact as a C `float`.

You read one value out of a tuple the way you read an array in C, with square brackets and an index from zero: `SIZE[0]` is 8.0, `SIZE[1]` is 0.25, `SIZE[2]` is 8.0. You cannot change a tuple once it is made. Python stops you if you try.

These are the numbers of the floor slab from Part 4.

```python
def half(length: float) -> float:
```

`def` starts the definition of a **function**. Compare it with C:

```
   C:        float  half ( float length )
              |      |       |     |
   Python:   def    half ( length: float )  ->  float :
```

| Piece | Meaning |
| ----- | ------- |
| `def` | "Here comes a function." |
| `half` | Its name. |
| `(length: float)` | One parameter called `length`, hinted as a float. The name comes first and the type after, the other way round from C. |
| `-> float` | The hint for what it returns. |
| `:` | The body starts on the next line, indented. |

```python
    """Return half of a length.

    Args:
        length: The length to halve, in meters.

    Returns:
        Half of the length, in meters.
    """
```

The function's docstring. It is indented, so it is inside the function. It has the same three parts as a Doxygen comment:

| Doxygen in C | Docstring in Python |
| ------------ | ------------------- |
| `@brief` | The first line |
| `@param name ...` | A line under `Args:` |
| `@return ...` | The text under `Returns:` |

```python
    return length / 2.0
```

The whole body: one line. `return` means what it means in C. There is no semicolon and no closing brace. The function ends where the indentation ends.

```python
def main() -> None:
    """Print the script's folder, then the box's two edges on each axis.

    Returns:
        None.
    """
```

A function called `main`, which takes nothing and returns `None`, Python's word for "nothing". Unlike in C, the name `main` is not special to Python. It is only a habit. The last two lines of the file are what make it run.

```python
    print(f"This script lives in {HERE.name}")
```

`print` is Python's `printf`. It prints its text and then moves to a new line by itself, so there is no `\n`. The `f` in front of the quotes makes this an **f-string**: wherever it has `{ }`, Python puts in the value of what is between the braces. Compare:

| C | Python |
| --- | ------ |
| `printf("Score: %d\n", total);` | `print(f"Score: {total}")` |

`HERE.name` is the last part of the path: the folder's own name.

```python
    for k in range(3):
```

A **`for` loop**. `range(3)` gives the numbers 0, 1, 2, so this is Python's way to write C's `for (int k = 0; k < 3; k++)`. The line ends with a colon, and the lines indented under it are the loop's body. They run three times: with `k` as 0, then 1, then 2. Those are the three axes: X, Y and Z.

```python
        low = CENTER[k] - half(SIZE[k])
        high = CENTER[k] + half(SIZE[k])
```

Two lines, indented twice: once for the function and once for the loop. Each makes a variable with no type hint. (Short-lived variables inside a function are often left without one.) `CENTER[k]` is the box's center on this axis. `half(SIZE[k])` calls your function with the box's size on this axis. The low face is the center minus half the size. The high face is the center plus half the size.

```python
        print(f"axis {k}: low {low} high {high}")
```

Still inside the loop. Print the axis number and the two faces. Three sets of braces, three values put in.

```python
if __name__ == "__main__":
    main()
```

The last two lines are at the left edge again, so they are outside every function. Python runs a file from the top down. Up to here it has only **defined** things: three variables and two functions. Nothing has been printed. These lines are what start the work.

`__name__` is another name Python fills in. Its value depends on how the file is being used:

| How the file is used | `__name__` is | So `main()` |
| -------------------- | ------------- | ----------- |
| Run directly: `python3 first.py` | `"__main__"` | Runs |
| Imported by another file: `import first` | `"first"` | Does not run |

So the two lines mean "if this file is the one being run, call `main`". This matters a great deal this week. In Part 9 your script **imports** the level script `build_level.py` in order to borrow its functions. Because `build_level.py` ends with these same two lines, importing it does not set off a build of the whole game level.

### Run it

From the `WEEK013` folder:

```
python3 first.py
```

> **Stop and predict:** the box is 8 m wide and 0.25 m tall, and its center is at (0, -0.125, 0). What will the three lines say?

```
This script lives in WEEK013
axis 0: low -4.0 high 4.0
axis 1: low -0.25 high 0.0
axis 2: low -4.0 high 4.0
```

The slab reaches from -4 to +4 on X and on Z, and from -0.25 up to exactly 0.0 on Y. Its top is at the ground. That is the "Stop and predict" from Part 4, worked out by a program.

No `make`, no compiler. You ran the text itself.

---

## Part 8: Blender as a Script

### What is `bpy`?

**`bpy`** is the Python module that is Blender. The name is short for "Blender Python". Through it, a script can reach everything the window can.

`bpy` exists only **inside** Blender. If you run a script that says `import bpy` with plain `python3`, it fails, because your Mac's Python has never heard of it. So Blender scripts are run **by Blender**.

Three parts of `bpy` do almost all the work this week:

| Part | What it holds | By hand it is |
| ---- | ------------- | ------------- |
| `bpy.ops` | **Operators**: the actions. Every menu item and every key is one. | Clicking a menu item |
| `bpy.context` | What is going on right now: the scene, the selection, the active object | Looking at what is highlighted |
| `bpy.data` | Everything the file holds: every object, mesh and material | The Outliner's list |

### What does headless mean?

**Headless** means "with no window". Blender can start, run a script, and quit, without ever showing its window. You ask for that with two switches:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_box.py
```

| Piece | Meaning |
| ----- | ------- |
| `/Applications/.../Blender` | The Blender program, by its full path, as in Part 1 |
| `--background` | Do not open the window |
| `--python build_box.py` | Run this script, then quit |

The script does in a second what took you several minutes by hand, and it does it the same way every time.

### The real level builder

The script that builds the finished game's level is `engine/build_level.py`. It is about a thousand lines long, and Weeks 14 to 17 go through it. This week you need only three of its functions and one of its variables. Here they are, exactly as they stand in that file.

At the top of the file, among the imports:

```python
import bpy
from mathutils import Matrix
```

A little further down:

```python
#: Every box added so far, as name, low corner, high corner, for the checker.
BOXES: list[tuple[str, tuple[float, ...], tuple[float, ...]]] = []
#: Every solid the player collides with, as name, min x, min z, max x, max z.
SOLIDS: list[tuple[str, float, float, float, float]] = []
```

And the functions:

```python
def clear_scene() -> None:
    """Remove everything so the build starts from an empty world.

    Returns:
        None.
    """
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    BOXES.clear()
    SOLIDS.clear()


def add_box(
    name: str,
    location: tuple[float, float, float],
    size: tuple[float, float, float],
    material: bpy.types.Material,
) -> bpy.types.Object:
    """Add a cube, scale it to a size in meters, and give it a material.

    Args:
        name: The object's name, as it appears in the glTF.
        location: The center of the box as x, y, z in meters.
        size: The box's extent as width, height, depth in meters.
        material: The material to apply to the whole box.

    Returns:
        The new box object.
    """
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    box = bpy.context.active_object
    box.name = name
    box.data.transform(Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    box.data.materials.append(material)
    lo = tuple(location[k] - size[k] / 2.0 for k in range(3))
    hi = tuple(location[k] + size[k] / 2.0 for k in range(3))
    BOXES.append((name, lo, hi))
    return box
```

```python
def export() -> None:
    """Write the whole scene to ``assets/level.glb`` next to this script.

    Returns:
        None.
    """
    out = Path(__file__).resolve().parent / "assets" / "level.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        export_yup=False,
        export_tangents=True,
        export_normals=True,
        export_texcoords=True,
    )
    print(f"wrote {out}")
```

### Breaking Down the Code: the imports and the registry

```python
import bpy
from mathutils import Matrix
```

Bring in Blender itself, and bring in `Matrix` from `mathutils`, a maths module that comes with Blender. A **matrix** is a grid of numbers that describes a change of shape or place: a stretch, a turn or a move. You will use one, in one line, and that line is explained when you get to it.

```python
#: Every box added so far, as name, low corner, high corner, for the checker.
BOXES: list[tuple[str, tuple[float, ...], tuple[float, ...]]] = []
```

A **list** is a row of values that can grow and shrink. It is written in square brackets. `[]` is a list with nothing in it. A tuple is fixed; a list is not.

The type hint is long, so read it from the outside in:

| Piece | Meaning |
| ----- | ------- |
| `list[ ... ]` | A list of... |
| `tuple[str, ..., ...]` | ...tuples of three things. The first is a `str`, Python's word for a string: the box's name. |
| `tuple[float, ...]` | The second and third are each a tuple of floats. Here the `...` means "however many". |

`BOXES` is a **registry**: a record that is added to every time something is made. Each time `add_box` makes a box, it writes one row here: the box's name, its low corner and its high corner. Nothing in Blender needs this list. It is the script's own notebook. In Week 15 a function called `check_coplanar` reads it to prove that no two boxes in the level show the same flat surface in the same place. This week you will simply print it.

```python
#: Every solid the player collides with, as name, min x, min z, max x, max z.
SOLIDS: list[tuple[str, float, float, float, float]] = []
```

A second registry: the floor rectangles that the player must not walk into. It is filled in Week 14 and used by the C code in Week 19. It is shown here only because `clear_scene` empties it.

### Breaking Down the Code: `clear_scene`

```python
def clear_scene() -> None:
    """Remove everything so the build starts from an empty world.

    Returns:
        None.
    """
```

A function that takes nothing and returns nothing, with its docstring. It is Step 1 of Part 4.

```python
    bpy.ops.object.select_all(action="SELECT")
```

Run the operator "select all". This is the **A** key. `action="SELECT"` is a **keyword argument**: an argument passed by its name. C has nothing like it. In C you must remember that the third argument is the height. In Python you can write `height=3.0`, and the call explains itself. Blender's operators are almost always called this way.

```python
    bpy.ops.object.delete(use_global=False)
```

Run the operator "delete". This is **X**, then **Delete**. It deletes what is selected, and the line above selected everything. `use_global=False` means "delete from this scene only", which is what the menu does.

Without these two lines, a script run inside a new Blender would build its boxes around the default cube, the camera and the light, and all three would end up in the exported file.

```python
    BOXES.clear()
    SOLIDS.clear()
```

Empty both registries. `.clear()` removes every row from a list. The scene and the notebook must agree: if the scene is empty, the list of boxes must be empty too. Without these lines, a script that builds two things in a row would still have the first thing's boxes in its notebook when it built the second.

### Breaking Down the Code: `add_box`

```python
def add_box(
    name: str,
    location: tuple[float, float, float],
    size: tuple[float, float, float],
    material: bpy.types.Material,
) -> bpy.types.Object:
```

The signature, spread over six lines because it is long. Python lets anything inside brackets run over as many lines as you like. Four parameters:

| Parameter | Hint | What it is |
| --------- | ---- | ---------- |
| `name` | `str` | The object's name, such as `"Crate"` |
| `location` | A tuple of three floats | The **center** of the box: x, y, z in meters |
| `size` | A tuple of three floats | How big the box is along x, y and z, in meters |
| `material` | `bpy.types.Material` | What the surface looks like. A **material** is the description of a surface: its colour, and how shiny or rough it is. |

`-> bpy.types.Object` says it returns a Blender object: the new box.

```python
    """Add a cube, scale it to a size in meters, and give it a material.
    ...
    """
```

The docstring: one line of description, then `Args:` with a line for each of the four parameters, then `Returns:`.

```python
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
```

Run the operator "add a cube". This is **Shift+A, Mesh, Cube**. Two keyword arguments change what you get:

| Argument | Meaning | By hand you got |
| -------- | ------- | --------------- |
| `size=1.0` | Each edge is 1 m | A 2 m cube, which you then had to shrink |
| `location=location` | Put its center at the place the caller asked for | A cube at the origin, which you then had to move |

`location=location` looks odd. The left one is the name of the operator's argument. The right one is this function's own parameter. It reads "set your `location` to my `location`".

Why 1 m? Because of the line after next. A cube that is exactly 1 by 1 by 1 becomes exactly the size you want when you multiply it by that size.

```python
    box = bpy.context.active_object
```

The operator made a cube, but it did not hand it back. So ask Blender for the **active object**. As Part 3 said, that is the last object selected, and a newly added object is always selected. So this is the new cube. `box` now refers to it.

```python
    box.name = name
```

Name it. This is **F2**. The name shows in the Outliner and is carried into the glTF file.

```python
    box.data.transform(Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
```

This is the most important line of the function, and it is the "apply the scale" of Part 4, done in one move.

Read it from the inside out.

`(size[0], size[1], size[2], 1.0)` is a tuple of four numbers: the three sizes and a 1.

`Matrix.Diagonal(...)` builds a matrix with those four numbers down its diagonal and zeros everywhere else. For the floor slab, Blender prints it like this:

```
<Matrix 4x4 (8.0000, 0.0000, 0.0000, 0.0000)
            (0.0000, 0.2500, 0.0000, 0.0000)
            (0.0000, 0.0000, 8.0000, 0.0000)
            (0.0000, 0.0000, 0.0000, 1.0000)>
```

A matrix of this shape means one simple thing: "multiply every x by 8, every y by 0.25, and every z by 8". The fourth number, the 1, belongs to the part of a matrix that moves things, and 1 there means "do not move anything".

`box.data` is the object's **mesh**: its vertices, edges and faces. An object in Blender is in two layers:

```
+----------------------------------+
|  OBJECT        (box)             |
|    name       "Floor"            |
|    location   (0, -0.125, 0)     |
|    scale      (1, 1, 1)          |   <-- the "note" from Part 4
|                                  |
|    +--------------------------+  |
|    |  MESH      (box.data)    |  |
|    |    8 vertices            |  |
|    |    12 edges              |  |
|    |    6 faces               |  |
|    +--------------------------+  |
+----------------------------------+
```

`box.data.transform(...)` applies the matrix to **every vertex of the mesh**. The vertices themselves move. The cube's corner at (-0.5, -0.5, -0.5) becomes (-4, -0.125, -4). The vertices are measured from the object's center, so the box grows evenly about its center and stays where it was put.

### Why not just set the object's scale?

There is a shorter line that seems to do the same: `box.scale = (8.0, 0.25, 8.0)`. That is the **S** key without the Ctrl+A. Both ways were tried in Blender on a 1 m cube, and Blender was asked for the result:

| | `box.scale = (8, 0.25, 8)` | `box.data.transform(...)` |
| --- | --- | --- |
| The object's scale | (8.0, 0.25, 8.0) | (1.0, 1.0, 1.0) |
| The object's dimensions | (8.0, 0.25, 8.0) | (8.0, 0.25, 8.0) |
| The mesh's first vertex | (-0.5, -0.5, -0.5) | (-4.0, -0.125, -4.0) |

Both boxes **look** 8 by 0.25 by 8. But look at the last row. With the object scale, the mesh is still a 1 m cube wearing a note that says "draw me stretched". With `data.transform`, the mesh really is the slab, and the note says "not stretched".

That difference matters for everything that comes after:

| Later step | With a stretched 1 m cube | With a true-size mesh |
| ---------- | ------------------------- | --------------------- |
| Rounding the edges (Week 16) | The rounding is stretched too: 32 times wider along the slab's length than through its thickness | The same width on every edge |
| Laying a texture in meters (Week 16) | The texture is measured on the 1 m cube and comes out stretched | One meter of mesh is one meter of texture |
| Reading a vertex | You must multiply by the scale to know where it really is | The number you read is the place |

So the rule in this project is: **the object's scale is always 1, and the mesh holds the true size in meters.** One line keeps that rule for every box in the game.

```python
    box.data.materials.append(material)
```

Give the mesh its material. A mesh has a list of materials, and `.append(...)` adds one to the end of a list. A new cube's list is empty, so this becomes its first and only material, and the whole box wears it.

```python
    lo = tuple(location[k] - size[k] / 2.0 for k in range(3))
    hi = tuple(location[k] + size[k] / 2.0 for k in range(3))
```

Work out the box's two opposite corners. This is the sum from `first.py`, written more tightly. The part inside `tuple( ... )` is a `for` loop folded into one line. Read it from the right: "for `k` in 0, 1, 2, work out `location[k] - size[k] / 2.0`, and make a tuple of the three answers."

| | Long form, as in `first.py` | Short form, as here |
| --- | --- | --- |
| Loop | `for k in range(3):` | `... for k in range(3)` at the end |
| Sum | `low = CENTER[k] - half(SIZE[k])` | `location[k] - size[k] / 2.0` at the start |
| Result | Three separate values | One tuple of three |

`lo` is the corner with the lowest x, y and z. `hi` is the corner with the highest. Two corners are enough to describe a whole axis-aligned box.

```python
    BOXES.append((name, lo, hi))
```

Write the box into the registry. The double brackets are not a mistake. The inner pair makes one tuple, `(name, lo, hi)`. The outer pair belongs to the call. So one row, a tuple of three things, is added to the list.

```python
    return box
```

Hand the new object back, in case the caller wants to do more with it.

### Breaking Down the Code: `export`

```python
def export() -> None:
    """Write the whole scene to ``assets/level.glb`` next to this script.

    Returns:
        None.
    """
```

A function that takes nothing and returns nothing. Its docstring says where the file goes.

```python
    out = Path(__file__).resolve().parent / "assets" / "level.glb"
```

Build the path of the file to write. You know the first half from `first.py`: the folder this script is in. The `/` is new. Between a `Path` and a string, `/` does not divide. It **joins**: "this folder, then `assets` inside it, then `level.glb` inside that". So `out` is `engine/assets/level.glb`.

```python
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        export_yup=False,
        export_tangents=True,
        export_normals=True,
        export_texcoords=True,
    )
```

Run the operator "export glTF". This is **File > Export > glTF 2.0**, and each keyword argument is one of the options on the right of the file window.

| Argument | In the window | Meaning |
| -------- | ------------- | ------- |
| `filepath=str(out)` | The file name box | Where to write. `str(...)` turns the `Path` back into plain text, which is what the operator wants. |
| `export_format="GLB"` | **Format: glTF Binary (.glb)** | One packed file |
| `export_yup=False` | **+Y Up**, unticked | Do not turn the scene. Keep the numbers as written. |
| `export_tangents=True` | **Tangents**, ticked | Extra data for the surface detail that Week 16 adds |
| `export_normals=True` | **Normals**, ticked | Which way each face points, for lighting |
| `export_texcoords=True` | **UVs**, ticked | Where a texture goes on each face, also for Week 16 |

`True` and `False` are Python's words for yes and no. They start with a capital letter.

The two that matter today are the same two as in Part 6: the format, and `export_yup=False`. Forget that one and the level comes into the game lying on its side.

```python
    print(f"wrote {out}")
```

Say where the file went. It is the last thing the script prints, so you can see at a glance that the export ran.

> **Watch out:** this function always writes to `engine/assets/level.glb`: the real game's level. Your script this week must **not** call it, or your three boxes would replace the game's four rooms. So `build_box.py` borrows `clear_scene` and `add_box`, and has a small `export` of its own that writes into this week's `out` folder.

---

## Part 9: The Script of This Week: `build_box.py`

This script builds the scene of Part 4: the floor slab, the crate and the lid. It borrows the real `clear_scene` and `add_box` from the level builder, so the boxes are made exactly the way the game's walls will be made.

### `build_box.py`

```python
#!/usr/bin/env python3
r"""Build the Week 13 scene in Blender: a crate and a lid on a floor slab.

This is the first Blender script of the book. It makes three boxes with the
real ``clear_scene`` and ``add_box`` functions of ``engine/build_level.py``,
the script that builds the game's level in the coming weeks. Every size is a
binary fraction of a meter, the scene is mirror-symmetric about the origin,
and Y is up, the same as in the game.

Run it headless, with no Blender window, from the ``WEEK013`` folder::

    /Applications/Blender.app/Contents/MacOS/Blender \
        --background --python build_box.py

It writes ``out/box.glb`` and prints the low and high corner of every box.
"""

from __future__ import annotations

import sys
from pathlib import Path

import bpy

#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import build_level as bl  # noqa: E402 (needs the path line above first)

#: The glTF file this script writes.
OUT: Path = HERE / "out" / "box.glb"

#: Three numbers that belong together: x, y, z or red, green, blue.
Triple = tuple[float, float, float]

#: Each box as name, center, size and colour. Centers and sizes are in meters.
PARTS: tuple[tuple[str, Triple, Triple, Triple], ...] = (
    ("Floor", (0.0, -0.125, 0.0), (8.0, 0.25, 8.0), (0.35, 0.37, 0.40)),
    ("Crate", (0.0, 0.5, 0.0), (1.0, 1.0, 1.0), (0.80, 0.40, 0.10)),
    ("Lid", (0.0, 1.125, 0.0), (0.5, 0.25, 0.5), (0.15, 0.45, 0.80)),
)


def paint(name: str, rgb: Triple) -> bpy.types.Material:
    """Make a plain material of one flat colour.

    Args:
        name: The material's name, as it appears in the glTF.
        rgb: The colour as red, green, blue, each from 0 to 1.

    Returns:
        The new material.
    """
    mat = bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    return mat


def build() -> None:
    """Empty the scene, then add every box in PARTS.

    Returns:
        None.
    """
    bl.clear_scene()
    for name, center, size, rgb in PARTS:
        bl.add_box(name, center, size, paint(name, rgb))


def report() -> None:
    """Print the low and high corner of every box that was added.

    Returns:
        None.
    """
    for name, lo, hi in bl.BOXES:
        print(f"{name}: low {lo} high {hi}")


def export() -> None:
    """Write the whole scene to ``out/box.glb`` next to this script.

    Returns:
        None.
    """
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(OUT),
        export_format="GLB",
        export_yup=False,
    )
    print(f"wrote {OUT}")


def main() -> None:
    """Build the scene, print its boxes and export it to glTF.

    Returns:
        None.
    """
    build()
    report()
    export()


if __name__ == "__main__":
    main()
```

### Breaking Down the Code: `build_box.py`

```python
#!/usr/bin/env python3
r"""Build the Week 13 scene in Blender: a crate and a lid on a floor slab.
...
It writes ``out/box.glb`` and prints the low and high corner of every box.
"""
```

The first line names the interpreter, as in `first.py`. Then the module's docstring: what the script builds, how to run it, and what it writes. The `r` in front of the quotes makes it a **raw** string, in which a backslash is just a backslash. It is there because the run command in the docstring ends a line with `\`.

```python
from __future__ import annotations
```

The housekeeping line for type hints, as before.

```python
import sys
from pathlib import Path

import bpy
```

Three imports. `sys` is a module about Python itself; one line below needs it. `Path` you know. `bpy` is Blender. The blank line keeps the modules that come with Python apart from the one that comes with Blender, the same habit as keeping your own header apart from the system headers in C.

```python
#: The folder of this week, and the engine folder next to it.
HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine"))
import build_level as bl  # noqa: E402 (needs the path line above first)
```

Three lines that work as a team. They are how one script borrows from another that lives in a different folder.

`HERE` is the `WEEK013` folder, as in `first.py`.

`sys.path` is a list of folders. When Python meets an `import`, it looks through those folders, in order, for a file with that name. The `engine` folder is not on the list. `HERE.parent` is the folder above `WEEK013`, and `/ "engine"` steps down into `engine`. `sys.path.insert(0, ...)` puts that folder at place 0: the front of the list.

Now `import build_level as bl` can find `engine/build_level.py`. `as bl` gives it a short name. From here on, `bl.add_box` means "the `add_box` function of `build_level.py`".

The comment at the end is for a style-checking tool. Such tools want every import at the very top of a file. This one cannot be at the top, because it only works after the line above it has run. `# noqa: E402` tells the tool "I know. Leave this line alone."

> **Look deeper:** when this import runs, Python runs all of `build_level.py` from top to bottom. That defines its functions and its `BOXES` list. But its last two lines are `if __name__ == "__main__":` and `main()`, and here its `__name__` is `"build_level"`, not `"__main__"`. So the level is **not** built. You get the tools without setting off the job.

```python
#: The glTF file this script writes.
OUT: Path = HERE / "out" / "box.glb"
```

The path of the file to write: the `out` folder inside this week's folder, and `box.glb` inside that. The `/` joins, as in the engine's `export`.

```python
#: Three numbers that belong together: x, y, z or red, green, blue.
Triple = tuple[float, float, float]
```

A name for a type. `tuple[float, float, float]` is long, and the next line would need it three times. This line says "from now on, `Triple` means that". It is the same idea as `typedef` in C.

```python
#: Each box as name, center, size and colour. Centers and sizes are in meters.
PARTS: tuple[tuple[str, Triple, Triple, Triple], ...] = (
    ("Floor", (0.0, -0.125, 0.0), (8.0, 0.25, 8.0), (0.35, 0.37, 0.40)),
    ("Crate", (0.0, 0.5, 0.0), (1.0, 1.0, 1.0), (0.80, 0.40, 0.10)),
    ("Lid", (0.0, 1.125, 0.0), (0.5, 0.25, 0.5), (0.15, 0.45, 0.80)),
)
```

The whole scene, as a table. `PARTS` is a tuple of rows, and each row is itself a tuple of four things:

| Place in the row | Type | For the crate |
| ---------------- | ---- | ------------- |
| 0 | `str` | `"Crate"`: its name |
| 1 | `Triple` | `(0.0, 0.5, 0.0)`: its center |
| 2 | `Triple` | `(1.0, 1.0, 1.0)`: its size |
| 3 | `Triple` | `(0.80, 0.40, 0.10)`: its colour |

The hint reads "a tuple of rows; each row is a string and three triples; and `...` means any number of rows".

The centers and sizes are the numbers you typed into the N panel in Part 4. Check them against the table there. A **colour** is three numbers from 0 to 1: how much red, green and blue. (0.80, 0.40, 0.10) is a lot of red, some green and a little blue: orange. The floor is a dark blue-grey, and the lid is blue.

This is the same idea as the tables of `struct` values you have written in C. To add a box to the scene, you add a row. No other line of the script has to change.

> **Look deeper:** the colours are **not** binary fractions, and that is fine. Nothing has to line up with a colour. The rule in Part 5 is for sizes and positions.

```python
def paint(name: str, rgb: Triple) -> bpy.types.Material:
    """Make a plain material of one flat colour.
    ...
    """
```

A function that takes a name and a colour and returns a new Blender material. `add_box` insists on being given a material, so the script needs a way to make the simplest one there is. Week 16 makes real ones, with textures.

```python
    mat = bpy.data.materials.new(name)
```

Ask Blender for a new, empty material with this name. `bpy.data.materials` is the collection of every material in the file, and `.new(...)` adds one to it and hands it back.

```python
    bsdf = mat.node_tree.nodes["Principled BSDF"]
```

A Blender material is built from small blocks called **nodes**. A new material comes with one node that does almost everything, called **Principled BSDF**. This line gets hold of it by its name. The square brackets look something up by name here, where on a tuple they looked something up by number.

```python
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
```

Set the node's **Base Color** input: the plain colour of the surface. It wants four numbers: red, green, blue and **alpha**. Alpha is how solid the colour is, and 1.0 is fully solid. So the line takes the three numbers of `rgb` and adds a 1.0.

By hand, this is the **Material** tab of the Properties editor: click **New**, then click the **Base Color** swatch and pick a colour.

```python
    return mat
```

Hand the finished material back.

```python
def build() -> None:
    """Empty the scene, then add every box in PARTS.
    ...
    """
    bl.clear_scene()
```

The function that builds the scene. Its first line calls the level builder's `clear_scene`: select everything, delete it, and empty the registries.

```python
    for name, center, size, rgb in PARTS:
        bl.add_box(name, center, size, paint(name, rgb))
```

A `for` loop over the table, with a new trick. `PARTS` holds three rows, so the loop runs three times. Each row is a tuple of four things, and writing four names after `for` **unpacks** it: the first thing goes into `name`, the second into `center`, the third into `size` and the fourth into `rgb`.

The body is one line with two calls. The inner one, `paint(name, rgb)`, runs first and makes a material named after the box. The outer one, `bl.add_box(...)`, adds the cube, names it, resizes its mesh, gives it that material, and records it in `BOXES`.

On the first trip round the loop, the line is really this:

```python
        bl.add_box("Floor", (0.0, -0.125, 0.0), (8.0, 0.25, 8.0), paint("Floor", (0.35, 0.37, 0.40)))
```

`add_box` returns the new object, and this line does nothing with it. That is allowed, in Python as in C.

```python
def report() -> None:
    """Print the low and high corner of every box that was added.
    ...
    """
    for name, lo, hi in bl.BOXES:
        print(f"{name}: low {lo} high {hi}")
```

Read the level builder's registry and print it. Each row of `bl.BOXES` is a tuple of three things, so three names unpack it. This is the script checking its own work: these are the corners `add_box` worked out, and you can compare them with what you expect.

```python
def export() -> None:
    """Write the whole scene to ``out/box.glb`` next to this script.
    ...
    """
    OUT.parent.mkdir(parents=True, exist_ok=True)
```

This week's own export. Its first line makes sure the `out` folder exists. `OUT.parent` is the folder that will hold the file. `.mkdir(...)` makes a folder, like the `mkdir` command in Terminal. `parents=True` means "make any missing folders above it too". `exist_ok=True` means "and do not complain if it is already there". Without this line, the first run on a fresh copy of the book would fail, because there would be no `out` folder to write into.

```python
    bpy.ops.export_scene.gltf(
        filepath=str(OUT),
        export_format="GLB",
        export_yup=False,
    )
```

The same operator as the engine's `export`, with the two options that matter this week: one binary file, and no turning of the scene. The three options for textures are left out, because these boxes have none.

```python
    print(f"wrote {OUT}")
```

Say where the file went.

```python
def main() -> None:
    """Build the scene, print its boxes and export it to glTF.
    ...
    """
    build()
    report()
    export()
```

The whole job as three steps. It reads like the `main` of your C programs: build it, report it, export it.

```python
if __name__ == "__main__":
    main()
```

If this file is the one being run, do the job. And it will be: Blender runs the file you name after `--python` as the main file.

### Run it

From the `WEEK013` folder, on one line:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_box.py
```

> **Stop and predict:** `report` prints the low and high corner of each box. The lid is 0.5 by 0.25 by 0.5, with its center at (0, 1.125, 0). What are its two corners?

No window opens. Blender prints about twenty lines. Most are its own notes about the export. These are the ones your script printed:

```
Floor: low (-4.0, -0.25, -4.0) high (4.0, 0.0, 4.0)
Crate: low (-0.5, 0.0, -0.5) high (0.5, 1.0, 0.5)
Lid: low (-0.25, 1.0, -0.25) high (0.25, 1.25, 0.25)
```

and, near the end, a line that starts with `wrote` and ends with the full path of `WEEK013/out/box.glb`. The very last line is `Blender quit`.

Read the three rows against each other:

| Check | The numbers |
| ----- | ----------- |
| The floor's top is the crate's bottom | Floor high y = 0.0, Crate low y = 0.0 |
| The crate's top is the lid's bottom | Crate high y = 1.0, Lid low y = 1.0 |
| Every box is mirrored about the middle | Each low x is minus the high x; the same for z |

Every number ends cleanly. No 0.30000000000000004 anywhere. That is what binary fractions buy you.

The file `out/box.glb` is 5,060 bytes. It holds three boxes and three colours, and no pictures.

### Reading a Python error, on purpose

Sooner or later a script of yours will fail. Make one fail now, while nothing depends on it.

Open `build_box.py` and, in `build`, change `bl.add_box` to `bl.add_bx`. Save, and run the same Blender command. This time the output ends like this (the start of each path is cut to `...`):

```
Traceback (most recent call last):
  File ".../WEEK013/build_box.py", line 108, in <module>
    main()
    ~~~~^^
  File ".../WEEK013/build_box.py", line 102, in main
    build()
    ~~~~~^^
  File ".../WEEK013/build_box.py", line 68, in build
    bl.add_bx(name, center, size, paint(name, rgb))
    ^^^^^^^^^
AttributeError: module 'build_level' has no attribute 'add_bx'. Did you mean: 'add_box'?
```

This is a **traceback**: Python's report of where it was when something went wrong. It is the call stack you know from LLDB's `bt`, printed the other way up.

| Read | What it says |
| ---- | ------------ |
| The **last** line first | What went wrong: the module `build_level` has nothing called `add_bx`. Python even guesses what you meant. |
| The lines above it, from the bottom up | Where: line 68, in `build`, which was called from line 102 in `main`, which was called from line 108 at the top level of the file. |
| The `^^^^` marks | The exact piece of the line that failed |

```
   LLDB's bt (C)                    Python's traceback
   -------------                    ------------------
   frame #0: build      <- newest   File ..., in <module>   <- oldest
   frame #1: main                   File ..., in main
   frame #2: start      <- oldest   File ..., in build      <- newest
                                    AttributeError: ...     <- the reason
```

Two things are different from C. First, the mistake was found **when the line ran**, not before. There is no compiler to read the whole file in advance. `clear_scene` had already run and emptied the scene before Python reached the bad line. Second, no file was written: the script stopped at the error and never reached `export`.

Change `add_bx` back to `add_box`, save, and run it once more to make sure it works again.

> **Watch out:** the rule for reading a traceback is **bottom line first**. Beginners read from the top, get lost in file paths, and miss the one line that says what is wrong.

### The figures of this week

Figures 1 to 4 were rendered by a second script in this week's folder, `box_figs.py`. It imports `build_box.py` for the table of boxes, `build_level.py` for `add_box`, and the render studio `engine/book_render.py` for the lights and the camera. Then it builds the scene one step at a time and renders a picture after each step. From the `WEEK013` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python box_figs.py
```

It writes `img/WEEK013-FIG01.png` to `img/WEEK013-FIG04.png`, and takes a minute or so. Change a number in the `PARTS` table of `build_box.py`, run it again, and look at what you made.

---

## Part 10: A Model in C

You have a file, `out/box.glb`. Now the C side: a small program called `viewer` that loads the file and lets you walk round what is in it.

### What is a `Model`?

`Model` is a raylib type, a struct, that holds a loaded 3D model. Here are the fields of it that matter this week, from `raylib.h`:

```c
typedef struct Model {
    Matrix transform;       // Local transform matrix

    int meshCount;          // Number of meshes
    int materialCount;      // Number of materials
    Mesh *meshes;           // Meshes array
    Material *materials;    // Materials array
    int *meshMaterial;      // Mesh material number
    ...
} Model;
```

| Field | What it holds | For `box.glb` |
| ----- | ------------- | ------------- |
| `meshCount` | How many meshes | 3: the crate, the floor and the lid |
| `meshes` | A pointer to the first of an array of `Mesh` | Each `Mesh` holds the vertices and triangles of one box |
| `materialCount` | How many materials | 4: raylib's own plain white one, then your three colours |
| `materials` | A pointer to the first of an array of `Material` | Each one holds a colour |
| `meshMaterial` | A pointer to an array of `int`, one for each mesh | Which material each mesh wears |
| `transform` | A matrix that moves or turns the whole model | "Change nothing" |

You know every piece of this from Weeks 6 to 8: a struct, with counts and pointers to arrays. The struct itself is small. The big data, the thousands of numbers that are the vertices, lives somewhere else in memory, and the struct points to it.

```
   Model (small)                       somewhere else in memory (big)
+------------------+
| meshCount = 3    |              +---------+---------+---------+
| meshes ----------+------------> | Mesh 0  | Mesh 1  | Mesh 2  |
| materialCount= 4 |              +---------+---------+---------+
| materials -------+--------+
| meshMaterial ----+---+    |     +-------+-------+-------+-------+
+------------------+   |    +---> | Mat 0 | Mat 1 | Mat 2 | Mat 3 |
                       |          +-------+-------+-------+-------+
                       |
                       |          +---+---+---+
                       +--------> | 1 | 2 | 3 |   mesh 0 wears material 1, ...
                                  +---+---+---+
```

### A model has a life of three steps

| Step | Function | When | How often |
| ---- | -------- | ---- | --------- |
| Load | `LoadModel` | At the start, after the window is open | Once |
| Draw | `DrawModel` | Inside `BeginMode3D` ... `EndMode3D` | Every frame |
| Unload | `UnloadModel` | At the end, before the window closes | Once |

It is the same shape as the window itself: `InitWindow` once, draw every frame, `CloseWindow` once.

### What is `LoadModel`?

```c
Model LoadModel(const char *fileName);
```

It takes the path of a model file and returns a filled-in `Model`. It does three jobs:

1. It opens the file and reads it. It knows the glTF format, among others.
2. It asks for memory and fills it with the vertices, the triangles and the materials.
3. It copies the meshes onto the **graphics card**, the part of the Mac that draws, so that drawing them later is fast.

Job 3 is why `LoadModel` must come **after** `InitWindow`. Before the window is open there is no connection to the graphics card to copy anything to.

Loading is slow, by a computer's standards: a file has to be read from the disk. Never call `LoadModel` inside the game loop. Load once, and draw the same `Model` every frame.

### What is `DrawModel`?

```c
void DrawModel(Model model, Vector3 position, float scale, Color tint);
```

| Parameter | Meaning | This week |
| --------- | ------- | --------- |
| `model` | The model to draw | The loaded one |
| `position` | Where to put the model's own origin in the world | (0, 0, 0): exactly where Blender had it |
| `scale` | How much bigger or smaller to draw it | 1.0: the size Blender gave it |
| `tint` | A colour that every colour of the model is multiplied by | `WHITE`: change nothing |

With (0, 0, 0), 1.0 and `WHITE`, the model appears in the game exactly as it was built: same place, same size, same colours. A point that was at (0, 1.125, 0) in the script is at (0, 1.125, 0) in the game. That is the promise of Part 5, kept.

The **tint** multiplies. White is "times one", so the colours come through unchanged. Black is "times zero", so everything turns black. The viewer uses that on purpose in a moment.

### What is `DrawModelWires`?

```c
void DrawModelWires(Model model, Vector3 position, float scale, Color tint);
```

The same four parameters. It draws only the **edges of the triangles**, as thin lines, and fills nothing in.

The viewer needs it for an honest reason. Your boxes have a colour but there is no **light** in the scene yet. With no light, every face of the crate is exactly the same orange, and you cannot tell where one face ends and the next begins. The crate would look like a flat orange shape. Drawing the edges in black on top shows you the form. Real lighting arrives in Week 17.

The lines also show you something true about how the graphics card thinks.

### What is a triangle doing in my box?

A graphics card draws only **triangles**. So on the way out of Blender, each four-sided face of a box is cut along a diagonal into two triangles.

```
      a face in Blender              the same face in the file

      +-----------+                  +-----------+
      |           |                  |         / |
      |           |      ----->      |      /    |
      |           |                  |   /       |
      +-----------+                  +-----------+
        1 face                         2 triangles
```

A box has 6 faces, so it has **12 triangles**.

And the vertices? A cube has 8 corners, but the file stores **24** vertices for each box. Each corner is stored three times, once for each of the three faces that meet there. That is because a vertex in the file carries more than a position. It also carries which way its face points, and where a texture goes on it, and those are different for each of the three faces. Weeks 16 and 17 use that extra data.

| | In Blender | In the file, and in C |
| --- | --- | --- |
| Faces | 6 | 12 triangles |
| Vertices | 8 | 24 |

### What is `UnloadModel`?

```c
void UnloadModel(Model model);
```

It gives back everything `LoadModel` asked for: the memory, and the copies on the graphics card. Call it once, when you are done with the model, and **before** `CloseWindow`, for the same reason that loading comes after `InitWindow`.

To **unload** is to give back what a load took. In this book every load has its unload, even at the very end of a program, where macOS would clean up anyway. It is a habit that will save you in bigger programs.

### What are `argc` and `argv`?

Until now every `main` in this book has been `int main(void)`: it takes nothing. But `main` can also be handed the words you typed on the **command line**, the line in Terminal that starts the program.

```c
int main(int argc, char *argv[])
```

| Parameter | Short for | What it is |
| --------- | --------- | ---------- |
| `argc` | argument count | How many words were on the command line |
| `argv` | argument vector | An array of strings: the words themselves |

The first word, `argv[0]`, is always the program itself. Your own words start at `argv[1]`.

```
   you type:      ./viewer   out/level.glb

                     |            |
                     v            v
                  argv[0]      argv[1]            argc = 2
```

| You type | `argc` | `argv[0]` | `argv[1]` |
| -------- | ------ | --------- | --------- |
| `./viewer` | 1 | `"./viewer"` | Nothing there |
| `./viewer out/level.glb` | 2 | `"./viewer"` | `"out/level.glb"` |

The type `char *argv[]` is two things you know, put together. `char *` is a string, from Week 9. `[]` makes it an array, from Week 6. So `argv` is an array of strings.

> **Watch out:** always check `argc` before you read `argv[1]`. If no word was typed, there is no `argv[1]`, and a program that uses it anyway will crash or misbehave.

Why does the viewer need this? Because Weeks 14 to 17 each build a bigger model, and you will want to look at every one. If the file name were fixed in the code, you would have to edit and rebuild the viewer each time. With `argv`, one viewer shows any model:

```
./viewer                    shows out/box.glb, the default
./viewer out/box_mine.glb   shows the one you exported by hand
```

A value that is used when you give none is called a **default**.

---

## Part 11: The Code of This Week

The viewer is made of five C files and two build files.

| File | What is in it | New this week? |
| ---- | ------------- | -------------- |
| `player.h`, `player.c` | The player from Week 12 | No. Copied unchanged. |
| `game.h` | The `Game` struct and the four public functions | Changed |
| `game.c` | The bodies: window, model, loop | Changed |
| `main.c` | The start of the program | Changed |
| `Makefile`, `build.sh` | The build | The program's name only |

`player.h` and `player.c` are the same files as last week, byte for byte, and Week 12 explains every line of them. They are not printed again here. `player.c` includes only its own header, `raymath.h` and `math.h`, so it needs nothing else to come along with it.

What changed in the `game` module since Week 12, in one table:

| Week 12 | Week 13 |
| ------- | ------- |
| `Game` holds a `Player` | `Game` holds a `Player` and a `Model` |
| The world is a grid and four cubes, drawn by code | The world is a model, loaded from a file |
| `game_start(game)` | `game_start(game, path)`: it is told which file to load |
| `game_stop` only closes the window | `game_stop` unloads the model first |
| `main(void)` | `main(int argc, char *argv[])` |
| A crosshair and a line showing X, Z and yaw | One line of hint text |

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The model viewer of Week 13: the player and one model loaded from a
 *       glTF file, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

/** The model file to show when none is named on the command line. */
#define GAME_MODEL "out/box.glb"
/** How far back from the middle of the model the player starts, in meters. */
#define GAME_BACK 3.0f

/** @brief Everything the running viewer holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model model;    // The model loaded from the glTF file.
} Game;

/**
 * @brief Pick the model file: the first command-line word, or the default.
 * @param argc How many words were on the command line.
 * @param argv The words of the command line; the first is the program.
 * @return The path of the model file to load.
 */
const char *game_model_path(int argc, char *argv[]);

/**
 * @brief Open the window, load the model, and reset the player.
 * @param game The game to start.
 * @param path The glTF file to load, such as "out/box.glb".
 * @return Nothing.
 */
void game_start(Game *game, const char *path);

/**
 * @brief Run frames until the window is closed.
 * @param game The game to run.
 * @return Nothing.
 */
void game_run(Game *game);

/**
 * @brief Unload the model and close the window.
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
 * Desc: The model viewer of Week 13: the player and one model loaded from a
 *       glTF file, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H
```

The file header and the top of the include guard, as in every header since Week 3.

```c
#include <raylib.h>

#include "player.h"
```

`raylib.h` brings in the type `Model`. `player.h` brings in the type `Player`. The struct below has one field of each type, so the compiler must know both before it gets there.

```c
/** The model file to show when none is named on the command line. */
#define GAME_MODEL "out/box.glb"
```

The default model, as a named constant. A `#define` can stand for a string as well as a number. This is a **relative path**: it does not start with `/`, so it is looked up from the **working directory**, the folder you were in when you started the program. That is why you run the viewer from the `WEEK013` folder: from there, `out/box.glb` is the file your script wrote.

```c
/** How far back from the middle of the model the player starts, in meters. */
#define GAME_BACK 3.0f
```

`player_init` puts the player at X = 0, Z = 0. That is the middle of the scene, which is where the crate stands. You would start with your head inside the crate. This constant is how far to step back.

```c
/** @brief Everything the running viewer holds. */
typedef struct Game {
    Player player;  // Where the player is and the way they face.
    Model model;    // The model loaded from the glTF file.
} Game;
```

The `Game` struct, with one new field: the `Model`. Putting the model in the struct means every function that is handed the game can reach it, with no global variable.

```c
/**
 * @brief Pick the model file: the first command-line word, or the default.
 * @param argc How many words were on the command line.
 * @param argv The words of the command line; the first is the program.
 * @return The path of the model file to load.
 */
const char *game_model_path(int argc, char *argv[]);
```

A new public function. It takes the two parameters of `main`, exactly as `main` receives them, and returns a string: the path to load. The return type `const char *` is "a piece of text that the caller will only read".

```c
/**
 * @brief Open the window, load the model, and reset the player.
 * @param game The game to start.
 * @param path The glTF file to load, such as "out/box.glb".
 * @return Nothing.
 */
void game_start(Game *game, const char *path);
```

`game_start` has a second parameter now: the path of the model to load. Last week it had nothing to load.

```c
/**
 * @brief Run frames until the window is closed.
 * @param game The game to run.
 * @return Nothing.
 */
void game_run(Game *game);

/**
 * @brief Unload the model and close the window.
 * @param game The game to stop.
 * @return Nothing.
 */
void game_stop(Game *game);

#endif /* GAME_H */
```

`game_run` and `game_stop` are declared as they were. Only the comment on `game_stop` has changed, because it has a model to unload now. The last line closes the include guard.

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The model viewer of Week 13: the player and one model loaded from a
 *       glTF file, run as one loop.
 * Created: 2026-12-30
 */

#include "game.h"

const char *game_model_path(int argc, char *argv[])
{
    if (argc > 1) return argv[1];
    return GAME_MODEL;
}

/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 13: Model Viewer");
    SetTargetFPS(60);
    DisableCursor();
}

/**
 * @brief Put the player back to the start, a few steps back from the model.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    player_init(&game->player);
    game->player.position.z = GAME_BACK;
}

/**
 * @brief Turn and walk the player.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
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
}

/**
 * @brief Draw the whole 3D scene: the model, then its edges as black lines.
 * @param game The game to draw.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
    DrawModel(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    DrawModelWires(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, BLACK);
    EndMode3D();
}

/**
 * @brief Draw the screen overlay: the one-line controls hint.
 * @return Nothing.
 */
static void game_hud(void)
{
    DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);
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
    game_hud();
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

void game_start(Game *game, const char *path)
{
    game_open_window();
    game->model = LoadModel(path);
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
    UnloadModel(game->model);
    CloseWindow();
}
```

### Breaking Down the Code: `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: game.c
 * ...
 */

#include "game.h"
```

The file header, then this module's own header, first as always. `game.h` includes `raylib.h` and `player.h`, so this one line brings in everything the file needs.

```c
const char *game_model_path(int argc, char *argv[])
{
    if (argc > 1) return argv[1];
    return GAME_MODEL;
}
```

Two lines choose the file.

`if (argc > 1) return argv[1];` asks: "was there more than one word on the command line?" One word is only the program's own name. More than one means you typed something after it. If so, hand back `argv[1]`, the first word after the program, and the function ends there.

`return GAME_MODEL;` runs only if the `if` did not return. Nothing was typed, so hand back the default, `"out/box.glb"`.

This is the check from Part 10: `argv[1]` is read only after `argc` has shown that it exists.

```c
/**
 * @brief Open the window and ask for a steady sixty frames a second.
 * @return Nothing.
 */
static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 13: Model Viewer");
    SetTargetFPS(60);
    DisableCursor();
}
```

The same four lines as last week, with a new title for the window. `SetConfigFlags(FLAG_MSAA_4X_HINT)` asks for smooth edges, and must come before the window is opened. `InitWindow` opens a window of 1600 by 900. `SetTargetFPS(60)` asks for sixty frames a second. `DisableCursor` captures the mouse so that it can turn the player without end. `static` means only this file can call the function.

```c
/**
 * @brief Put the player back to the start, a few steps back from the model.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    player_init(&game->player);
    game->player.position.z = GAME_BACK;
}
```

`player_init(&game->player);` sets the player at (0, 1.7, 0), facing -Z, with a level look. That line is last week's.

`game->player.position.z = GAME_BACK;` is new. It moves the player to Z = 3. Read the arrows and dots from the left: `game` is a pointer to the game, `->player` is the player inside it, `.position` is the player's position, and `.z` is one of its three numbers. The player faces -Z, and stepping to +Z is stepping **backward**. So the player ends up 3 m back from the middle, looking at it.

`player.c` was not touched to do this. The player module says where a player normally starts. The game decides that this game wants something else, and changes one number afterward.

```c
/**
 * @brief Turn and walk the player.
 * @param game The game to move.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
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
}
```

Both unchanged from Week 12. `game_move` turns the player with the mouse or arrow keys, then walks them with W, A, S and D. `dt` is the time the last frame took, so the speed is the same on any Mac. `game_update` is the place where everything that changes in a frame is called. This week that is still only the movement.

```c
/**
 * @brief Draw the whole 3D scene: the model, then its edges as black lines.
 * @param game The game to draw.
 * @param camera The camera to view from.
 * @return Nothing.
 */
static void game_draw_world(Game *game, Camera3D camera)
{
    BeginMode3D(camera);
```

This is the function that changed the most. Last week it drew a grid and four cubes. It also takes the game now, because the model is inside the game.

`BeginMode3D(camera);` switches raylib to drawing in 3D, as seen through this camera. Everything up to `EndMode3D` is placed in the world in meters.

```c
    DrawModel(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
```

Draw the model, solid. The four arguments are the four parameters from Part 10: the model, the position (0, 0, 0), the scale 1.0, and the tint `WHITE`. `(Vector3){ 0.0f, 0.0f, 0.0f }` is a compound literal, the struct value written on the spot that you met last week.

This one line draws all three boxes. `DrawModel` goes through every mesh in the model, and draws each with its own material.

```c
    DrawModelWires(game->model, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, BLACK);
```

Draw the same model again in the same place, as lines only. The tint is `BLACK`. Every colour times black is black, so all the lines are black whatever colour the box is. They land exactly on the edges of the solid boxes drawn a moment before.

Without this line you would see three flat patches of colour and no edges at all.

```c
    EndMode3D();
}
```

Back to flat, 2D drawing, for the text.

```c
/**
 * @brief Draw the screen overlay: the one-line controls hint.
 * @return Nothing.
 */
static void game_hud(void)
{
    DrawText("Mouse aim, WASD move, Esc quits", 20, 20, 18, GRAY);
}
```

The HUD is one line this week. `DrawText` takes the text, the X and Y of its top left corner in pixels, the height of the letters in pixels, and a colour. Last week's crosshair and position readout are left out: this program is a tool for looking at models, and they would be in the way.

```c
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
    game_hud();
    EndDrawing();
}
```

One frame's drawing, in the same order as last week.

- `Camera3D camera = player_camera(&game->player);` builds this frame's camera from the player.
- `BeginDrawing();` starts the frame.
- `ClearBackground((Color){ 8, 10, 14, 255 });` wipes the last frame away with a very dark blue.
- `game_draw_world(game, camera);` draws the 3D scene. The only change in this function is here: the game is passed along too.
- `game_hud();` draws the text over it.
- `EndDrawing();` shows the finished frame and waits, to keep to sixty frames a second.

```c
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
```

Unchanged. One frame is "update, then draw". `GetFrameTime()` is the `dt`.

```c
void game_start(Game *game, const char *path)
{
    game_open_window();
    game->model = LoadModel(path);
    game_reset(game);
}
```

Start-up, with the new middle line. The order matters.

- `game_open_window();` must be first. `LoadModel` needs the window, because it copies the meshes to the graphics card.
- `game->model = LoadModel(path);` loads the file named by `path` and stores the returned `Model` in the game. `LoadModel` returns a whole struct, and the `=` copies it into the field. From here until `UnloadModel`, the game owns the model.
- `game_reset(game);` puts the player at the start.

```c
void game_run(Game *game)
{
    while (!WindowShouldClose()) {
        game_frame(game);
    }
}
```

The game loop, unchanged: run frames until you press Esc or close the window.

```c
void game_stop(Game *game)
{
    UnloadModel(game->model);
    CloseWindow();
}
```

The clean-up, in the reverse of the order things were made. The model was loaded after the window opened, so it is unloaded before the window closes. Last week this function had a line `(void)game;` to say "I know I am not using this parameter". It is gone, because the parameter is used now.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 13 model viewer: pick the model file, open the
 *       viewer, run frames until the window closes, then clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the model viewer.
 * @param argc How many words were on the command line.
 * @param argv The words of the command line; the first is the program.
 * @return Zero when the program ends well.
 */
int main(int argc, char *argv[])
{
    Game game;
    game_start(&game, game_model_path(argc, argv));
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

### Breaking Down the Code: `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * ...
 * File: main.c
 * ...
 */

#include "game.h"
```

The file header, and the one header `main.c` needs.

```c
/**
 * @brief Program entry point for the model viewer.
 * @param argc How many words were on the command line.
 * @param argv The words of the command line; the first is the program.
 * @return Zero when the program ends well.
 */
int main(int argc, char *argv[])
{
```

`main` with its two parameters, for the first time in this book. They get a `@param` line each, like any other parameters. You do not call `main` yourself, so you do not fill them in. macOS does, from the line you typed in Terminal.

```c
    Game game;
```

The one variable that holds everything: the player and the model.

```c
    game_start(&game, game_model_path(argc, argv));
```

Two calls in one line. The inner one runs first: `game_model_path(argc, argv)` looks at the command line and returns the path to load. That string becomes the second argument of `game_start`, which opens the window and loads it. `main` hands `argc` and `argv` straight on and makes no decision itself.

```c
    game_run(&game);
    game_stop(&game);
    return 0;
}
```

Run until the window closes, clean up, and tell macOS that all went well. Start, run, stop: the same three steps as the `main` of the finished game.

---

## Part 12: The Build Files

The viewer is built from the same three C files as last week's program, so the build files change in name only.

### `Makefile`

```makefile
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the walk-around model viewer.
#
# BRIEF:
# make        builds viewer, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := viewer

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the viewer
SOURCES := main.c game.c player.c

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

### Breaking Down the Code: `Makefile`

```makefile
# =============================================================
# FILE: Makefile
# ...
# =============================================================
```

The banner: what the file is, and the two ways to use it.

```makefile
# The program of this week
PROGRAM := viewer
```

The name of the program to build. This is the line that changed since last week.

```makefile
# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include
```

The compiler and its flags. `-std=c17 -Wall -Wextra` are the C rules and the warnings, as in every week. `-I../lib/include` tells the compiler where `raylib.h` and `raymath.h` are: in the `lib/include` folder, one level up, shared by every week.

```makefile
# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal
```

`RAYLIB` is the raylib library itself: the already-compiled bodies of `InitWindow`, `LoadModel`, `DrawModel` and the rest. `FRAMEWORKS` lists the parts of macOS that raylib uses for windows, input, sound and graphics. The `\` at the end of a line means "this carries on to the next line".

```makefile
# Every C file of the viewer
SOURCES := main.c game.c player.c
```

The three `.c` files. The Python scripts are **not** here. `make` builds the C program. Blender runs the scripts. They are two separate tools that meet only at the file `out/box.glb`.

```makefile
# Build the program by default
all: $(PROGRAM)

# Compile and link the program with raylib and the frameworks
$(PROGRAM): $(SOURCES)
	$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@
```

The first rule makes plain `make` build the viewer. The second does the work: it compiles the three C files and links them with raylib and the frameworks into one program. `$@` is the rule's target, `viewer`. The command line starts with a real Tab.

```makefile
# Remove the program that was built
clean:
	rm -f $(PROGRAM)

# Mark the rules that do not make a file of their own name
.PHONY: all clean
```

`make clean` deletes the built program. It leaves `out/box.glb` alone: that file was made by Blender, not by `make`. `.PHONY` says that `all` and `clean` are jobs, not files.

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the walk-around model viewer.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, viewer.
# Give the word run to start the viewer after it is built.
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

# Every C file of the viewer
SOURCES="main.c game.c player.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o viewer
echo "Built: viewer"

# Run the viewer if asked to
if [ "${1:-}" = "run" ]; then
    ./viewer
fi
```

### Breaking Down the Code: `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
# ...
# =============================================================
```

Run this script with `bash`, then the banner.

```bash
# Stop at the first failed command
set -euo pipefail
```

The three safety switches: stop on a failed command, on an unset variable, and on a failed part of a chain.

```bash
# Folder of this week, where the C files live
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
```

Work out the folder the script is in, and move into it. This matters twice over this week. The compile finds its `.c` files. And `./build.sh run` then starts the viewer **from the week's folder**, which is where the relative path `out/box.glb` must be looked up from.

```bash
# Every C file of the viewer
SOURCES="main.c game.c player.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"
```

The same two lists as in the Makefile, as shell variables.

```bash
# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o viewer
echo "Built: viewer"
```

The same command `make` runs, then one line to say it worked. `$SOURCES` and `$FRAMEWORKS` have no quotes round them, so that the shell splits each into its separate words.

```bash
# Run the viewer if asked to
if [ "${1:-}" = "run" ]; then
    ./viewer
fi
```

`$1` is the first word after the script's name: the shell's own `argv[1]`. `${1:-}` means "the first word, or nothing if there is none", which keeps `set -u` from stopping the script when you give no word. If the word is `run`, the viewer is started.

---

## Part 13: Build and Run It

### Step 1: make the model

The viewer needs a model to view. If you have not run the script yet, do it now, from the `WEEK013` folder:

```
/Applications/Blender.app/Contents/MacOS/Blender --background --python build_box.py
```

Check that the file is there:

```
ls out
```

```
box.glb
```

### Step 2: build the viewer

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c player.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o viewer
```

### Step 3: predict, then run

> **Stop and predict:** the script made three boxes with three colours. How many meshes will raylib say it loaded? How many materials?

```
./viewer
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

raylib prints a log in the terminal. Most of it describes your Mac. These are the lines that come from the new code:

```
INFO: FILEIO: [out/box.glb] File loaded successfully
INFO: MODEL: [out/box.glb] Model basic data (glb) loaded successfully
INFO:     > Meshes count: 3
INFO:     > Materials count: 3 (+1 default)
INFO: VAO: [ID 2] Mesh uploaded successfully to VRAM (GPU)
INFO: VAO: [ID 3] Mesh uploaded successfully to VRAM (GPU)
INFO: VAO: [ID 4] Mesh uploaded successfully to VRAM (GPU)
```

| Line | What it proves |
| ---- | -------------- |
| `[out/box.glb] File loaded successfully` | The file was found and read. Job 1 of `LoadModel`. |
| `Meshes count: 3` | Three boxes in Blender became three meshes in C. |
| `Materials count: 3 (+1 default)` | Your three colours, and raylib's own white one in front of them. Four in all. |
| `Mesh uploaded successfully to VRAM (GPU)`, three times | Each mesh was copied to the graphics card. Job 3 of `LoadModel`. **VRAM** is the graphics card's memory. |

And when you press Esc, these come from `game_stop`:

```
INFO: VAO: [ID 2] Unloaded vertex array data from VRAM (GPU)
INFO: VAO: [ID 3] Unloaded vertex array data from VRAM (GPU)
INFO: VAO: [ID 4] Unloaded vertex array data from VRAM (GPU)
INFO: MODEL: Unloaded model (and meshes) from RAM and VRAM
INFO: Window closed successfully
```

Three uploads, three unloads. Then the window closes: the model first, the window second, as `game_stop` wrote it.

### Step 4: walk round it

1. **Do nothing.** You stand on the grey floor, 3 m from the crate, looking straight at it.
2. **Hold A** for a second, then **move the mouse right** until the crate is in the middle again. You are looking at its corner.
3. **Keep going** all the way round. The lid stays in the middle of the crate's top from every side.
4. **Walk at the crate with W.** You go straight through it. Nothing is solid yet. That is Week 19.
5. **Walk off the edge of the floor.** You do not fall. There is no gravity in this game: `player_walk` only ever changes X and Z.
6. **Look down** by pulling the mouse toward you, and find the long black line across the floor. It is the diagonal that cuts the floor's top face into two triangles.

### Step 5: view a different file

Now give the viewer a word on the command line. If you exported `box_mine.glb` by hand in Part 6:

```
./viewer out/box_mine.glb
```

`argc` is 2 this time, and `game_model_path` returns `argv[1]`. If your hand-built scene matches the script's, the two look the same. If your floor stands up like a wall, you left **+Y Up** ticked when you exported.

### Step 6: a file that is not there

```
./viewer out/nope.glb
```

The window still opens. The log says why it is empty:

```
WARNING: FILEIO: [out/nope.glb] Failed to open file
WARNING: MESH: [out/nope.glb] Failed to load model mesh(es) data
WARNING: MATERIAL: [out/nope.glb] Failed to load model material data, default to white material
```

`LoadModel` does not stop your program when a file is missing. It prints warnings and returns a `Model` with **no meshes** in it. `DrawModel` then has nothing to draw, so you see the dark background and the line of text, and nothing else.

> **Watch out:** an empty dark window almost always means a wrong path. Read the log for a line that starts with `WARNING`. The most common cause this week is running the viewer from the wrong folder. `out/box.glb` is a relative path, so it only works from inside `WEEK013`.

### Step 7: the other way to build, and cleaning up

```
./build.sh
```

```
Built: viewer
```

`./build.sh run` builds and then starts the viewer. When you have finished:

```
make clean
```

```
rm -f viewer
```

---

## Part 14: Watch It Run

These three pictures are from this week's program, showing the `box.glb` that `build_box.py` wrote. Each was made by setting the player's position, yaw and pitch to fixed values.

![The start: an orange crate with a blue lid on a grey floor, seen from the front against a dark background.](img/WEEK013-FIG05.png)

**Figure 5.** The view when the viewer starts: the player at (0, 1.7, 3), yaw 0, pitch 0. Look for:

- The crate, straight ahead and low in the picture. Your eye is at 1.7 m and the crate is only 1 m tall, so you look over it and can see its top.
- The blue lid, centered on the crate. It is half as wide.
- The black line from corner to corner of the crate's front face, and of the lid's. Each face is two triangles.
- The far edge of the grey floor, 7 m in front of you, and the dark background beyond it. The floor is 8 m square and you are standing on it, 1 m from its near edge.
- The line of hint text at the top left.
- Every face of the crate is the same flat orange. There is no light and no shadow. Only the black lines tell the top from the front.

![The crate and lid seen from one corner, with a black line running along the floor toward the viewer.](img/WEEK013-FIG06.png)

**Figure 6.** After walking round to a corner: the player at (2.5, 1.7, 2.5), turned an eighth of a turn to the left and looking a little down. Look for:

- Two sides of the crate at once, and its top. The upright black line down the middle is the crate's nearest corner edge.
- Two sides of the lid, above the same corner.
- The black line that runs along the floor from the crate toward the bottom of the picture. That is the diagonal of the floor's top face. You are standing on it, because you are at X = 2.5, Z = 2.5, and the diagonal runs through every point where X equals Z.
- The scene is symmetric: the left side of the picture mirrors the right.

![A close view down onto the corner of the crate and the lid, with the triangle lines clear on every face.](img/WEEK013-FIG07.png)

**Figure 7.** Close in, looking down: the player at (1, 1.7, 1), pitch about -43 degrees. Look for:

- The top of the lid, with its diagonal. Two triangles.
- The top of the crate, showing as an orange border round the lid. The lid sits on the crate's top face.
- The diagonals on the two side faces of the crate and of the lid. Count the faces you can see on the crate: three. Six triangles.
- The floor has no grid and no detail. It is one slab with one colour. Next week it becomes the floor of a room.

---

## Your Turn

Rebuild the model with the Blender command after each change to `build_box.py`, and look at it with `./viewer`. For the C exercises, build with `make` and fix every warning.

**1. Easy: a bigger lid.** In the `PARTS` table of `build_box.py`, make the lid 0.75 m wide and deep, and leave it 0.25 m tall. Run the script. Predict the lid's low and high corners before you read them.

**2. Easy: a different colour.** Make the crate green. Change only its colour in `PARTS`.

**3. Medium: break the rule and see it.** Make the lid 0.3 m tall: change its size to `(0.5, 0.3, 0.5)` and its center to `(0.0, 1.15, 0.0)`, which is the crate's top plus half of 0.3. Run the script and read the corners that `report` prints. Is the lid's bottom at exactly 1.0? Put the lid back when you are done.

**4. Medium: a second crate.** Add two rows to `PARTS`: a second 1 m crate and a mirror image of it on the other side of the middle, so that the scene stays symmetric. Keep every number a binary fraction. How many meshes does the viewer's log report now?

**5. Medium: say what is loaded.** Add a second line of text to the viewer's HUD: `Meshes: 3`, with the real count from the model. `game_hud` takes nothing at the moment, so you must pass it the game. Use `TextFormat`, as Week 12's HUD did.

**6. Hard: one model, drawn twice.** In `game_draw_world`, draw the model a second time, 10 m to the right, at half size and tinted red. You need a different position, scale and tint. Keep the function inside eight lines: put the two draws of one copy into a helper, `game_draw_copy`, and call it twice.

**7. Game: by hand, start to finish.** Build a different small scene by hand in the Blender window: a table from five boxes, a top and four legs. Use only binary fractions. Make it symmetric. Export it to `out/table.glb` with **+Y Up** unticked, and walk round it with `./viewer out/table.glb`.

---

## Review

1. Name the four editors that are open when Blender starts, and say what each is for.
2. What do orbit, pan and zoom each do? Do they change the scene?
3. What do the keys G, S, R, X, N and Tab do in the 3D Viewport?
4. After `S 0.5` on a new cube, the N panel shows Dimensions of 1 m and a Scale of 0.5. What does "applying the scale" change, and why does the level script use `box.data.transform(...)` and never set the object's scale?
5. What is a binary fraction? Why does this book use only binary fractions for sizes and positions?
6. Which axis is up in Blender's window, and which in raylib? What does this project do about it, and which export option does that depend on?
7. In Python, what marks the lines that belong to a function or a loop?
8. What does `if __name__ == "__main__":` do, and why does it matter when `build_box.py` imports `build_level.py`?
9. What do `LoadModel`, `DrawModel` and `UnloadModel` do, and why must `LoadModel` come after `InitWindow`?
10. You type `./viewer out/level.glb`. What are `argc`, `argv[0]` and `argv[1]`? Why does `game_model_path` test `argc` first?

The answers are at the end of the book.

---

## Key Takeaways

1. A game's world is modelled in another program and loaded from a file. Blender makes the model; C shows it.
2. In Blender you type numbers. Location is where the center is; Dimensions is how big it is; a box reaches half its size each way from its center.
3. G moves, S scales, R rotates, X deletes, N opens the numbers, Tab switches Edit Mode. A key goes to the editor under the pointer.
4. One unit is one meter, in Blender and in C.
5. Every size and position is a binary fraction of a meter. Halves, quarters and eighths are exact in a `float`; tenths are not.
6. This project builds with Y as up and exports with **+Y Up** off, so a number is the same in Blender, in the file and in C.
7. Python marks blocks by indentation. `def` makes a function, a tuple is a fixed row of values, and `for x in ...:` loops.
8. A script is the hand steps written down: `clear_scene` is A, X; `add_box` is Shift+A, the N panel and Ctrl+A; the export operator is File > Export.
9. Keep the true size in the mesh and the object's scale at 1. `data.transform` does that in one line.
10. Read a Python traceback from the bottom line up.
11. A model has three steps in C: `LoadModel` once after the window opens, `DrawModel` every frame, `UnloadModel` once before it closes.
12. `argc` and `argv` hand `main` the words of the command line. Check `argc` before you read `argv[1]`.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Active object** | In Blender, the last object selected. A newly added object is the active object. |
| **Alpha** | The fourth number of a colour: how solid it is. |
| **Applying the scale** | In Blender, baking an object's stretch into its mesh and setting its scale back to 1. |
| **`argc`** | The first parameter of `main`: how many words were on the command line. |
| **`argv`** | The second parameter of `main`: the words of the command line, as an array of strings. |
| **Axis-aligned** | With every edge running along the X, Y or Z axis, never at an angle. |
| **Binary** | The way a computer stores numbers, using only the digits 0 and 1. |
| **Binary fraction** | A fraction made by halving, such as 1/2, 1/4 or 1/8, or a sum of those. It is exact in a `float`. |
| **Blender** | A free program for making 3D models. |
| **`bpy`** | The Python module that is Blender. It exists only inside Blender. |
| **Colour** | Three numbers from 0 to 1: how much red, green and blue. |
| **Command line** | The line you type in Terminal to start a program. |
| **Default** | The value that is used when you give none. |
| **Default cube** | The cube that is in every new Blender scene. |
| **Docstring** | A string in triple quotes at the top of a Python file or function that describes it. |
| **Edge** | A straight line between two vertices of a mesh. |
| **Edit Mode** | The Blender mode for changing the vertices, edges and faces inside one object. |
| **Editor** | One area of the Blender window, such as the 3D Viewport or the Outliner. |
| **Export** | To save work in a format that another program can read. |
| **F-string** | A Python string with `f` in front, in which `{name}` is replaced by a value. |
| **Face** | A flat piece of a mesh's surface, with edges all round it. |
| **`for` loop** | In Python, `for x in things:` runs its indented body once for each item. |
| **Function** | In Python, a named piece of code made with `def`. |
| **glTF** | A free, open file format for 3D models. Its one-file binary kind ends in `.glb`. |
| **Grab** | Blender's word for moving something: the G key. |
| **Graphics card** | The part of the computer that draws. |
| **Headless** | Running a program with no window. |
| **Import** | In Python, to bring in another file's code so that you can use it. |
| **Indented** | Set in from the left edge by spaces. In Python, indentation marks a block. |
| **Interpreter** | The program that runs Python code straight from its text. |
| **Keyword argument** | In Python, an argument passed by name, such as `size=1.0`. |
| **List** | In Python, a row of values in square brackets that can grow and shrink. |
| **Material** | The description of a surface: its colour, and how shiny or rough it is. |
| **Matrix** | A grid of numbers that describes a stretch, a turn or a move. |
| **Mesh** | A shape made of vertices, edges and faces. |
| **Model** | A 3D shape. As a verb: to build one. In raylib, the struct that holds a loaded one. |
| **Module** | In Python, a file of code that can be imported. |
| **N panel** | The Sidebar of the 3D Viewport, opened with N. Its Item tab shows Location, Rotation, Scale and Dimensions. |
| **Navigation gizmo** | The small ball with X, Y and Z arms in the corner of the 3D Viewport. |
| **Node** | One of the small blocks a Blender material is built from. |
| **`None`** | Python's word for "nothing". |
| **Object** | One thing in a Blender scene. It has a name, a location and a scale, and holds a mesh. |
| **Object Mode** | The Blender mode for working on whole objects. |
| **Operator** | One action in Blender. Every menu item and key is one, and a script calls them through `bpy.ops`. |
| **Orbit** | To swing the view round the scene. |
| **Origin** | The point (0, 0, 0). |
| **Orthographic** | A view in which far things are drawn the same size as near things. |
| **Outliner** | The Blender editor that lists every object by name. |
| **Pan** | To slide the view sideways or up and down. |
| **Perspective** | A view in which far things look smaller. |
| **Properties** | The Blender editor that shows the settings of the selected object and the scene. |
| **Python** | The programming language that Blender scripts are written in. |
| **Registry** | A record that is added to each time something is made, such as the `BOXES` list. |
| **Relative path** | A file path with no leading slash, looked up from the working directory. |
| **Scale** | To make something bigger or smaller. Also the stretch stored on a Blender object. |
| **Scene** | Everything Blender is holding at the moment. |
| **Select** | To pick an object as the thing your next action applies to. |
| **Slab** | A wide, thin box. |
| **Splash screen** | The small picture in the middle of the window when Blender starts. |
| **Symmetric** | Having one half that is the mirror image of the other. |
| **Timeline** | The Blender editor for things that move over time. |
| **Tint** | A colour that every colour of a drawn model is multiplied by. |
| **Traceback** | Python's report of where the program was when an error happened. |
| **Triangle** | A flat shape with three corners. The only shape a graphics card draws. |
| **Tuple** | In Python, a fixed row of values in round brackets, such as `(8.0, 0.25, 8.0)`. |
| **Type hint** | In Python, a note that says what type a variable or parameter holds. Python does not enforce it. |
| **Unload** | To give back what a load took. |
| **Unpack** | In Python, to split a tuple into separate named variables. |
| **Variable** | In Python, a name that refers to a value. |
| **Vertex** | A corner point of a mesh. The plural is vertices. |
| **VRAM** | The graphics card's own memory. |
| **Working directory** | The folder a running program looks in for relative paths. |
| **3D Viewport** | The Blender editor where you see and build the scene. |

---

Next: [Week 13a — Every Line and Every Step in LLDB](WEEK013a.md).
