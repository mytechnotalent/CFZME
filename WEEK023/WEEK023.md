# Week 23: Sound: Footsteps, Doors and a Win Fanfare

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

- Explain what **digital sound** is: a long list of numbers called samples, played back at a fixed sample rate
- Read the four facts of any sound file: sample rate, bit depth, channels and length, and work out its size in bytes
- Say why the game keeps its sounds as **WAV** files and where **MP3** fits in
- Start and stop the Mac's **audio device** with raylib, and load, play and unload a `Sound`
- Keep every sound of the game in one small struct, `Sfx`, with one function to load them and one to free them
- Play a **footstep** every 1.8 meters by adding up the distance the player really moved
- Give the door, the pickup, the locked exit and the win each its own sound, with one line of C apiece
- Read `build_sounds.py`, the script that fetched the clips, and say exactly what their license allows

This week belongs to **Chapter 23: Sound** of the [FREE book](https://github.com/mytechnotalent/CFZME/blob/main/textbook/C-from-Zero-Mac-Edition.pdf).

---

## Review from Week 22

Last week the game got an ending.

- The **exit pillar** stands in the middle of room C, at `EXIT_SPOT`. It is drawn red while pieces are still missing and green once you hold all three.
- Pressing **E** does one of two things. `game_use` first asks `door_toggle_near` for a door in reach. Only if there is none does it call `game_try_exit`.
- `game_try_exit` asks two questions. Are you within `EXIT_RANGE` (2.6 m) of the pillar? Do you hold every piece? Only two yeses set `game->won = 1`.
- `won` is a **flag**: an `int` that is 0 or 1. Once it is 1, `game_update` returns at its first line, so the world freezes, and the HUD draws `YOU WIN` in the middle of the screen.
- `game_reset_state` puts `won` back to 0 for a fresh game. `game_reset` calls it after it has reset the player, the doors and the pieces.

```
   press E
      |
      v
   a door in reach? --yes--> toggle it, done
      |
      no
      v
   within 2.6 m of the exit? --no--> nothing happens
      |
      yes
      v
   all 3 pieces? --no--> nothing happens (the pillar stays red)
      |
      yes
      v
   won = 1   -->  "YOU WIN"
```

It all works, and it is all silent. A door slides away without a sound. You walk without footsteps. You win and hear nothing. Look at the two "nothing happens" arrows: the player presses E at a red pillar and the game gives no answer at all. This week every one of those moments gets a sound, and the game suddenly feels twice as real.

---

## Part 1: What Sound Is

### What is sound?

**Sound** is air being pushed and pulled, very fast. When you clap, your hands squeeze the air between them. That squeeze travels outward like a ripple on a pond. When it reaches your ear, it pushes your eardrum in and out, and your brain calls that a clap.

A speaker makes sound the other way round. A paper cone moves **out** to squeeze the air and **in** to stretch it. Move the cone the right way and it can copy any sound there is.

So to play a sound, a computer needs to answer one question, over and over: *where should the speaker cone be right now?*

### What is a sample?

A **sample** is one number that says where the cone should be at one instant. Zero means the cone is at rest. A positive number means pushed out. A negative number means pulled in. A big number means a long way, which you hear as loud.

**Digital sound** is nothing but a long list of samples. Here are sixteen real ones, from the middle of the game's footstep sound. You will print these yourself in Part 2:

```
 sample    value
 ------   ------
  4000      -105     .
  4001      2115     .       #
  4002      3429     .           #
  4003      3902     .             #
  4004      4836     .                #
  4005      4598     .               #
  4006      2755     .         #
  4007      1463     .     #
  4008        95     .
  4009      -953  #  .
  4010      -707   # .
  4011      -553   # .
  4012     -1838 #   .
  4013     -3222     .          (off the left of this small picture)
  4014     -3466     .
  4015     -3321     .
                     ^
                     0 = the cone at rest
```

Read down the list and you can see the cone swing out to 4836, come back through zero, and swing in to -3466. That swing is a **wave**. A sound file is thousands of such swings, written down one number at a time.

### What is the sample rate?

The **sample rate** is how many samples are played each second. It is measured in **hertz**, written **Hz**, which means "times per second". All the game's sounds use 44,100 Hz, the rate of a music CD.

That is a lot of numbers. The sixteen samples above last 16 / 44100 of a second, which is about a third of a thousandth of a second. A sample rate works like the frame rate of a film. A film shows 24 still pictures a second and your eye sees smooth motion. A speaker is sent 44,100 positions a second and your ear hears smooth sound.

| Sample rate | Where you meet it |
| ----------- | ----------------- |
| 8,000 Hz | An old telephone line: voices sound thin |
| 22,050 Hz | Old games: a little dull |
| 44,100 Hz | Music CDs, and this game |
| 48,000 Hz | Film and video |

A higher rate can hold higher-pitched sounds, and it makes bigger files.

### What does 16-bit mean?

Each sample must be stored in some number of bits. The **bit depth** is how many. The game's sounds are **16-bit**: every sample is one 16-bit signed integer. C has a type for exactly this: `short`, a smaller cousin of `int`.

Sixteen bits give 65,536 different values, from -32,768 to 32,767. So the cone has 65,536 places it can be. That is fine enough that your ear cannot hear the steps between them.

| Bit depth | Values | Range |
| --------- | ------ | ----- |
| 8-bit | 256 | -128 to 127 |
| 16-bit | 65,536 | -32,768 to 32,767 |

A sample of 32,767 is the loudest a 16-bit sound can be. Anything louder is cut flat at that limit, which is called **clipping**, and it sounds like a harsh crackle.

### What is mono?

A **channel** is one stream of samples for one speaker. **Mono** means one channel. **Stereo** means two: one for the left ear and one for the right.

The game's sounds are mono. A footstep does not need a left and a right. Mono files are half the size, and raylib plays a mono sound equally out of both speakers.

### How big is a sound?

Now you can work out the size of any sound with one multiplication:

```
   bytes = seconds  x  sample rate  x  bytes per sample  x  channels
```

For this game that is `seconds x 44100 x 2 x 1`, or 88,200 bytes for every second of sound. A one-second sound effect is about the size of a small photo.

> **Stop and predict:** the footstep is 15,434 samples long. How many bytes of sound data is that? How long does it last? Hold on to your answers for Part 2.

### What is a WAV file?

A **WAV** file is the simplest sound file there is. It has a short **header**, a few dozen bytes that state the sample rate, the bit depth and the number of channels. After the header come the samples, one after another, exactly as they are. Nothing is squeezed. Sound stored that way, as plain samples, is called **PCM**.

```
   +----------------------+----------------------------------------------+
   | header               | samples                                      |
   | 44100 Hz, 16-bit,    | 64, -39, -169, -216, -304, -411, -475, ...   |
   | 1 channel            | two bytes each, one after another            |
   +----------------------+----------------------------------------------+
     a few dozen bytes       everything else
```

### What is an MP3 file?

An **MP3** file holds the same kind of sound, **compressed**: made smaller by leaving out detail the ear is unlikely to miss. An MP3 is often a tenth the size of the WAV. The price is that a program must **decode** it, which means doing arithmetic to turn it back into samples, before it can play.

| | WAV | MP3 |
| - | --- | --- |
| What is inside | The samples themselves | A squeezed description of the samples |
| Size | Large: 88,200 bytes a second here | About a tenth of that |
| To play it | Read the samples and go | Decode first |
| Quality | Exact | Very close, not exact |
| Best for | Short sound effects | Long music, downloads |

The game uses WAV for its effects. They are short, so their size does not matter: all seven together are under one megabyte. And a WAV is so simple that you can open one and read every number in it yourself, which you are about to do.

---

## Part 2: The Game's Seven Sounds

The sounds live in `engine/assets/sounds`. You are going to inspect them with real commands. Nothing in this part plays a sound or changes a file.

### What files are there?

From the `WEEK023` folder:

```
ls -l ../engine/assets/sounds
```

```
total 1720
-rw-r--r--@ 1 kevinthomas  staff  111740 Dec 30 14:31 door.wav
-rw-r--r--@ 1 kevinthomas  staff  194118 Dec 30 14:31 explosion.wav
-rw-r--r--@ 1 kevinthomas  staff  105918 Dec 30 14:31 locked.wav
-rw-r--r--@ 1 kevinthomas  staff  123558 Dec 30 14:31 pickup.wav
-rw-r--r--@ 1 kevinthomas  staff   77252 Dec 30 14:31 shotgun.wav
-rw-r--r--@ 1 kevinthomas  staff   30912 Dec 30 14:31 step.wav
-rw-r--r--@ 1 kevinthomas  staff  224304 Dec 30 14:31 win.wav
```

The owner name and the dates will be your own. The fifth column is the size in bytes. Seven files:

| File | When the game plays it | Used from |
| ---- | ---------------------- | --------- |
| `step.wav` | Every 1.8 m you walk | This week |
| `door.wav` | A door starts to open or shut | This week |
| `pickup.wav` | You collect a piece | This week |
| `locked.wav` | You try the exit without every piece | This week |
| `win.wav` | You win | This week |
| `shotgun.wav` | The shotgun fires | Week 27 |
| `explosion.wav` | A drone bursts | Week 28 |

The last two are loaded this week and never played. There is no shotgun and there are no drones yet. They wait, ready, for Weeks 27 and 28.

### What does macOS say about a file?

Your Mac comes with a tool called `afinfo`, short for "audio file info". It reads a sound file's header and prints what it finds:

```
afinfo ../engine/assets/sounds/step.wav
```

```
File:           ../engine/assets/sounds/step.wav
File type ID:   WAVE
Num Tracks:     1
----
Data format:     1 ch,  44100 Hz, Int16
                no channel layout.
estimated duration: 0.349977 sec
audio bytes: 30868
audio packets: 15434
bit rate: 705600 bits per second
packet size upper bound: 2
maximum packet size: 2
audio data file offset: 44
optimized
source bit depth: I16
----
```

| Line | What it tells you |
| ---- | ----------------- |
| `File type ID: WAVE` | It is a WAV file. |
| `1 ch, 44100 Hz, Int16` | One channel (mono), 44,100 samples a second, each a 16-bit integer. |
| `estimated duration: 0.349977 sec` | About a third of a second. |
| `audio bytes: 30868` | The samples take 30,868 bytes. |
| `audio packets: 15434` | There are 15,434 samples. `afinfo` calls a sample a packet. |
| `bit rate: 705600 bits per second` | 44,100 samples x 16 bits = 705,600 bits each second. |
| `audio data file offset: 44` | The samples begin at byte 44. So the header is 44 bytes long. |

Now check your prediction. 15,434 samples x 2 bytes = 30,868 bytes. And 15,434 / 44,100 = 0.349977 seconds. And the whole file: 44 bytes of header + 30,868 bytes of samples = 30,912 bytes, which is exactly what `ls -l` printed. Every byte of the file is accounted for.

### Reading all seven with Python

Python has a small built-in library called `wave` that reads WAV headers. Type this in the terminal. The first line starts Python and tells it to read what follows up to the line `EOF`:

```
python3 - <<'EOF'
import wave
for name in ("step", "door", "pickup", "locked", "win", "shotgun", "explosion"):
    with wave.open(f"../engine/assets/sounds/{name}.wav", "rb") as w:
        n = w.getnframes()
        print(f"{name:10s} {w.getframerate()} Hz  {w.getnchannels()} channel  {w.getsampwidth() * 8} bit  {n:6d} samples  {n / w.getframerate():.3f} s")
EOF
```

```
step       44100 Hz  1 channel  16 bit   15434 samples  0.350 s
door       44100 Hz  1 channel  16 bit   55831 samples  1.266 s
pickup     44100 Hz  1 channel  16 bit   61740 samples  1.400 s
locked     44100 Hz  1 channel  16 bit   52920 samples  1.200 s
win        44100 Hz  1 channel  16 bit  112113 samples  2.542 s
shotgun    44100 Hz  1 channel  16 bit   38587 samples  0.875 s
explosion  44100 Hz  1 channel  16 bit   97020 samples  2.200 s
```

| Line of the script | What it does |
| ------------------ | ------------ |
| `import wave` | Brings in Python's WAV library. |
| `for name in (...)` | Does the lines below once for each of the seven names. |
| `with wave.open(..., "rb") as w:` | Opens the file for **r**eading in **b**inary and calls it `w`. The `with` closes it again afterwards. |
| `n = w.getnframes()` | The number of samples. The library calls a sample a **frame**. That is a different thing from a frame of the game. |
| `w.getframerate()` | The sample rate. |
| `w.getnchannels()` | The number of channels. |
| `w.getsampwidth() * 8` | The width of a sample in bytes, times 8 to give bits. |
| `n / w.getframerate()` | Samples divided by samples-per-second: the length in seconds. |

All seven have the same rate, the same depth and one channel. Only the lengths differ. The footstep is the shortest by far, and you will see in Part 6 why that matters.

### Seeing the numbers themselves

Now print the samples. This is where the table in Part 1 came from:

```
python3 - <<'EOF'
import struct, wave
with wave.open("../engine/assets/sounds/step.wav", "rb") as w:
    n = w.getnframes()
    data = struct.unpack(f"<{n}h", w.readframes(n))
print(len(data))
print(data[:8])
print(data[4000:4016])
print(min(data), max(data))
EOF
```

```
15434
(64, -39, -169, -216, -304, -411, -475, -441)
(-105, 2115, 3429, 3902, 4836, 4598, 2755, 1463, 95, -953, -707, -553, -1838, -3222, -3466, -3321)
-31038 31619
```

`w.readframes(n)` reads the raw bytes of all `n` samples. `struct.unpack` turns bytes into numbers. Its first argument describes the bytes: `<` means the low byte comes first, and `h` means a 16-bit signed integer. So `"<15434h"` means "15,434 shorts". The last line prints the smallest and the largest sample: -31,038 and 31,619. Both are close to the 16-bit limits, so this is a loud sound that just avoids clipping.

> **Look deeper:** you can even read the header byte by byte. `xxd -l 48 ../engine/assets/sounds/step.wav` prints the first 48 bytes:
>
> ```
> 00000000: 5249 4646 b878 0000 5741 5645 666d 7420  RIFF.x..WAVEfmt 
> 00000010: 1000 0000 0100 0100 44ac 0000 8858 0100  ........D....X..
> 00000020: 0200 1000 6461 7461 9478 0000 4000 d9ff  ....data.x..@...
> ```
>
> On the second row, `44ac 0000` is the sample rate. The low byte is first, so read it backwards: hex `0000AC44` is 44,100. On the third row, after the word `data` and four bytes of length, come the samples: `4000` is 64 and `d9ff` is -39. Those are the first two numbers Python printed.

### `wave_plot.py`: a picture of a sound

Fifteen thousand numbers are too many to read. A picture helps. The script `wave_plot.py` in this week's folder draws the **envelope** of a sound: an outline of how loud it is from start to end.

```python
#!/usr/bin/env python3
"""Draw the loudness of one of the game's sound files as text.

A WAV file is a long list of numbers called samples. This script reads every
sample of one of the files in ``engine/assets/sounds``, cuts the list into
equal slices, finds the loudest sample in each slice, and draws one column of
``#`` marks per slice. The outline you get is called the envelope of the sound.

Run it from the ``WEEK023`` folder with the name of a sound::

    python3 wave_plot.py step

It only reads the file. It changes nothing and it plays nothing.
"""

from __future__ import annotations

import struct
import sys
import wave
from pathlib import Path

#: The folder that holds the game's sound files.
SOUNDS: Path = Path(__file__).resolve().parent.parent / "engine" / "assets" / "sounds"
#: How many columns wide the picture is.
COLUMNS: int = 64
#: How many rows tall the picture is.
ROWS: int = 8
#: The largest value a 16-bit sample can hold.
FULL: int = 32767


def read_samples(path: Path) -> tuple[list[int], int]:
    """Read every sample of a mono 16-bit WAV.

    Args:
        path: The WAV file to read.

    Returns:
        The samples as signed ints, and the sample rate.
    """
    with wave.open(str(path), "rb") as wav:
        frames = wav.getnframes()
        data = list(struct.unpack(f"<{frames}h", wav.readframes(frames)))
        return data, wav.getframerate()


def envelope(data: list[int], columns: int) -> list[int]:
    """Find the loudest sample in each of a number of equal slices.

    Args:
        data: The samples to scan.
        columns: How many slices to cut the samples into.

    Returns:
        The largest absolute sample value of each slice, in order.
    """
    size = len(data) // columns
    return [max(abs(s) for s in data[i * size : (i + 1) * size]) for i in range(columns)]


def draw(peaks: list[int], rows: int) -> list[str]:
    """Turn a list of peaks into rows of text, the top row first.

    Args:
        peaks: The loudest value of each column, from 0 to FULL.
        rows: How many rows tall to draw.

    Returns:
        One string per row; a ``#`` where the column reaches that row.
    """
    lines = []
    for row in range(rows, 0, -1):
        floor = FULL * (row - 1) / rows
        marks = "".join("#" if peak > floor else " " for peak in peaks)
        lines.append(f"{round(FULL * row / rows):6d} |{marks}|")
    return lines


def report(name: str) -> None:
    """Print the facts and the envelope of one sound file.

    Args:
        name: The name of the sound, without ``.wav``.

    Returns:
        None.
    """
    data, rate = read_samples(SOUNDS / f"{name}.wav")
    seconds = len(data) / rate
    print(f"{name}.wav: {len(data)} samples at {rate} Hz = {seconds:.3f} s")
    print(f"loudest sample: {max(abs(s) for s in data)} of {FULL}")
    print("\n".join(draw(envelope(data, COLUMNS), ROWS)))
    print(f"       0 s{' ' * (COLUMNS - 12)}{seconds:.3f} s")


def main() -> None:
    """Plot the sound named on the command line, or the footstep.

    Returns:
        None.
    """
    report(sys.argv[1] if len(sys.argv) > 1 else "step")


if __name__ == "__main__":
    main()
```

### Breaking Down `wave_plot.py`

```python
#!/usr/bin/env python3
"""Draw the loudness of one of the game's sound files as text.
...
"""
```

The first line says the file is a Python 3 script. The text in triple quotes is the **docstring**: the script's description of itself. It says what the script does and how to run it.

```python
from __future__ import annotations

import struct
import sys
import wave
from pathlib import Path
```

The first line lets the type hints use modern spellings such as `list[int]`. Then four libraries: `struct` to turn bytes into numbers, `sys` to read the words you typed on the command line, `wave` to read WAV files and `Path` to build file paths.

```python
SOUNDS: Path = Path(__file__).resolve().parent.parent / "engine" / "assets" / "sounds"
COLUMNS: int = 64
ROWS: int = 8
FULL: int = 32767
```

Four values that never change. `__file__` is the path of the script itself. `.parent` is its folder, `WEEK023`. `.parent` again is `CFZME`. Then down into `engine/assets/sounds`. The picture will be 64 columns wide and 8 rows tall, and `FULL` is the loudest a 16-bit sample can be.

```python
def read_samples(path: Path) -> tuple[list[int], int]:
    with wave.open(str(path), "rb") as wav:
        frames = wav.getnframes()
        data = list(struct.unpack(f"<{frames}h", wav.readframes(frames)))
        return data, wav.getframerate()
```

The same three steps you typed by hand: open the file, count the samples, unpack the bytes into a list of numbers. It returns two things together: the samples and the sample rate. This function is copied from `engine/build_sounds.py`, which you will read in Part 7.

```python
def envelope(data: list[int], columns: int) -> list[int]:
    size = len(data) // columns
    return [max(abs(s) for s in data[i * size : (i + 1) * size]) for i in range(columns)]
```

`size` is how many samples fall in one column. `//` is division that throws away the remainder. For the footstep that is 15434 // 64 = 241 samples. The second line builds a list with one entry for each column. `data[i * size : (i + 1) * size]` is the slice of samples for column `i`. `abs(s)` makes a negative sample positive, because a cone pulled in by 3000 is just as loud as one pushed out by 3000. `max` keeps the biggest. The biggest sample in a slice is called its **peak**.

```python
def draw(peaks: list[int], rows: int) -> list[str]:
    lines = []
    for row in range(rows, 0, -1):
        floor = FULL * (row - 1) / rows
        marks = "".join("#" if peak > floor else " " for peak in peaks)
        lines.append(f"{round(FULL * row / rows):6d} |{marks}|")
    return lines
```

This turns the peaks into rows of text, the top row first. `range(rows, 0, -1)` counts 8, 7, 6 down to 1. `floor` is the loudness at the bottom edge of that row. A column gets a `#` in a row if its peak is higher than that edge. So a loud column is a tall stack of `#` marks and a quiet one is short. The last line of the loop puts the loudness of the row's top edge on the left as a label.

```python
def report(name: str) -> None:
    data, rate = read_samples(SOUNDS / f"{name}.wav")
    seconds = len(data) / rate
    print(f"{name}.wav: {len(data)} samples at {rate} Hz = {seconds:.3f} s")
    print(f"loudest sample: {max(abs(s) for s in data)} of {FULL}")
    print("\n".join(draw(envelope(data, COLUMNS), ROWS)))
    print(f"       0 s{' ' * (COLUMNS - 12)}{seconds:.3f} s")
```

Read the file, work out its length, print two lines of facts, print the picture, and print a time scale underneath.

```python
def main() -> None:
    report(sys.argv[1] if len(sys.argv) > 1 else "step")


if __name__ == "__main__":
    main()
```

`sys.argv` is the list of words on the command line. `sys.argv[1]` is the first word after the script's name. If you gave none, the script plots the footstep. The last two lines run `main` when the file is run as a program.

### Run it

```
python3 wave_plot.py step
```

```
step.wav: 15434 samples at 44100 Hz = 0.350 s
loudest sample: 31619 of 32767
 32767 |                                 #    ##                        |
 28671 |                 ##              #  # ##                        |
 24575 |                 ####            #  # ##    #                   |
 20479 |                 #### #       ####  #### # ##                   |
 16384 |            #   #########     #### ##########  # #              |
 12288 |           ## ###########     #### ########### # #              |
  8192 |           ###############    ####################              |
  4096 |################################################################|
       0 s                                                    0.350 s
```

That is one footstep on stones, and you can see its shape: a quiet start, a burst of crunch, a short dip, a second burst, and a quiet tail. The whole thing is over in a third of a second.

Now the win sound:

```
python3 wave_plot.py win
```

```
win.wav: 112113 samples at 44100 Hz = 2.542 s
loudest sample: 26798 of 32767
 32767 |                                                                |
 28671 |               ##                        #                      |
 24575 |   #           ##           ##          ###                     |
 20479 |  ###         ###          ###         ####                     |
 16384 |  ###         #####        ####        ####   ###               |
 12288 | ##### #### ###########   ##### #####  ############             |
  8192 | ######################################################         |
  4096 |################################################################|
       0 s                                                    2.542 s
```

Four clear humps, evenly spaced: four beats. This is the **fanfare**, a short tune that announces something good. You can read a tune's rhythm off its envelope without hearing a note of it.

> **Try it:** run `python3 wave_plot.py locked` and `python3 wave_plot.py door`. One of them starts at full strength and steps down like a staircase. The other swells up and fades away. Which is which, and does each shape suit its job?

---

## Part 3: raylib's Audio Functions

raylib has a whole audio half that you have not touched yet. This week uses five of its functions and one of its types.

### What is the audio device?

The **audio device** is the Mac's sound output: the part of the machine that takes samples and turns them into speaker movement. Before a program can play anything, it must open a connection to that device, just as it had to open a window before it could draw.

| Function | What it does | Its window cousin |
| -------- | ------------ | ----------------- |
| `InitAudioDevice()` | Opens the connection to the sound output | `InitWindow` |
| `CloseAudioDevice()` | Closes it | `CloseWindow` |

When the device opens, raylib also starts a second worker inside your program whose only job is to keep feeding samples to the speakers. That is why a sound keeps playing smoothly while your game loop is busy drawing.

### What is a `Sound`?

A `Sound` is raylib's type for one sound effect that is loaded and ready to play. Here it is from `lib/include/raylib.h`:

```c
typedef struct AudioStream {
    rAudioBuffer *buffer;       // Pointer to internal data used by the audio system
    rAudioProcessor *processor; // Pointer to internal data processor, useful for audio effects

    unsigned int sampleRate;    // Frequency (samples per second)
    unsigned int sampleSize;    // Bit depth (bits per sample): 8, 16, 32 (24 not supported)
    unsigned int channels;      // Number of channels (1-mono, 2-stereo, ...)
} AudioStream;

typedef struct Sound {
    AudioStream stream;         // Audio stream
    unsigned int frameCount;    // Total number of frames (considering channels)
} Sound;
```

You already know every field by its plain name. `sampleRate`, `sampleSize` and `channels` are the three facts from Part 1. `frameCount` is the number of samples. `buffer` is a pointer to the samples themselves, held in memory by raylib. You never touch the fields. You pass the whole `Sound` to raylib's functions.

A `Sound` is like a `Model`. The file on disk is read **once**, at the start. After that the samples sit in memory, and playing the sound is instant.

### The three `Sound` functions

| Function | What it does | Its model cousin |
| -------- | ------------ | ---------------- |
| `Sound LoadSound(const char *fileName)` | Reads a sound file into memory and returns a `Sound` | `LoadModel` |
| `void PlaySound(Sound sound)` | Starts the sound playing, now, from its beginning | `DrawModel` |
| `void UnloadSound(Sound sound)` | Frees the memory the sound used | `UnloadModel` |

Two facts about `PlaySound` shape this whole week.

**It does not wait.** `PlaySound` starts the sound and returns at once. The game does not stop for 2.5 seconds while the fanfare plays. The second worker plays it while your loop runs on.

**Different sounds mix.** If a footstep and a door are playing at the same moment, you hear both. But if you call `PlaySound` on a sound that is **already** playing, that sound jumps back to its beginning. One `Sound` is one voice.

```
   time  ------------------------------------------------------------>

   PlaySound(door)   |=========== door, 1.27 s ===========|
   PlaySound(step)        |= step =|     |= step =|     |= step =|

   what you hear:    door and steps together, mixed by raylib
```

> **Watch out:** `PlaySound` must be called **once**, at the moment the thing happens. If you called it on every frame while a door was open, the sound would restart sixty times a second and you would hear a buzz. Every sound this week is tied to an **event**, a thing that happens on one frame, and never to a state that lasts.

### What about volume and pitch?

raylib can also make a sound quieter or change how high it sounds, with `SetSoundVolume` and `SetSoundPitch`. The game does not call either. Every clip was set to the right loudness once, when its file was made, as you will see in Part 7. So the C code only ever has to say "play". You will try `SetSoundPitch` yourself in Your Turn.

---

## Part 4: `sfx.h` and `sfx.c`

**Sfx** is a common short spelling of "sound effects". The module `sfx` has one job: own every sound in the game. These two files are in this week's folder exactly as they are in `engine`.

### `sfx.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: sfx.h
 * Desc: The game's sound effects, loaded from the .wav files that
 *       build_sounds.py generates, and the audio device they play on.
 * Created: 2026-12-30
 */

#ifndef SFX_H
#define SFX_H

#include <raylib.h>

/** @brief Every sound effect the game plays. */
typedef struct Sfx {
    Sound pickup;     // A piece of inventory is collected.
    Sound door;       // A door slides open or shut.
    Sound locked;     // The exit is tried before the inventory is full.
    Sound step;       // A footstep while the player walks.
    Sound win;        // The level is won.
    Sound shotgun;    // The shotgun fires.
    Sound explosion;  // A drone bursts into fire.
} Sfx;

/**
 * @brief Start the audio device and load every sound effect.
 * @param sfx The set of sounds to fill.
 * @return Nothing.
 */
void sfx_load(Sfx *sfx);

/**
 * @brief Unload every sound effect and close the audio device.
 * @param sfx The set of sounds to free.
 * @return Nothing.
 */
void sfx_unload(Sfx *sfx);

#endif /* SFX_H */
```

### Breaking Down `sfx.h`

```c
#ifndef SFX_H
#define SFX_H
```

The header guard, with the matching `#endif` on the last line. If two files include `sfx.h`, the second copy is skipped.

```c
#include <raylib.h>
```

The struct below is made of `Sound`s, so the compiler must know what a `Sound` is.

```c
typedef struct Sfx {
    Sound pickup;     // A piece of inventory is collected.
    Sound door;       // A door slides open or shut.
    Sound locked;     // The exit is tried before the inventory is full.
    Sound step;       // A footstep while the player walks.
    Sound win;        // The level is won.
```

One struct holds every sound, each under a name that says when it plays. The first five are this week's. Why a struct, and not seven separate variables? Because now the whole set travels as one thing. The `Game` holds one `Sfx`. One pointer to it reaches all seven sounds. And a line such as `PlaySound(game->sfx.door)` reads almost like English.

```c
    Sound shotgun;    // The shotgun fires.
    Sound explosion;  // A drone bursts into fire.
} Sfx;
```

The last two fields are for things you have not built. They are here because `sfx.h` is the finished file from `engine`, and it never needs to change again. This week they are loaded and left alone. Week 27 plays `shotgun`. Week 28 plays `explosion`.

```c
void sfx_load(Sfx *sfx);
```

The first public function. It takes a **pointer** to an `Sfx`, because its job is to fill in the caller's struct. Handed a copy, it would fill the copy, and the caller's sounds would stay empty. This is the same reason `doors_init` takes the array it fills.

```c
void sfx_unload(Sfx *sfx);
```

The second public function, the mirror of the first: free every sound and close the device.

### `sfx.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: sfx.c
 * Desc: The game's sound effects, loaded from the .wav files that
 *       build_sounds.py generates, and the audio device they play on.
 * Created: 2026-12-30
 */

#include "sfx.h"

void sfx_load(Sfx *sfx)
{
    InitAudioDevice();
    sfx->pickup = LoadSound("assets/sounds/pickup.wav");
    sfx->door = LoadSound("assets/sounds/door.wav");
    sfx->locked = LoadSound("assets/sounds/locked.wav");
    sfx->step = LoadSound("assets/sounds/step.wav");
    sfx->win = LoadSound("assets/sounds/win.wav");
    sfx->shotgun = LoadSound("assets/sounds/shotgun.wav");
    sfx->explosion = LoadSound("assets/sounds/explosion.wav");
}

void sfx_unload(Sfx *sfx)
{
    UnloadSound(sfx->pickup);
    UnloadSound(sfx->door);
    UnloadSound(sfx->locked);
    UnloadSound(sfx->step);
    UnloadSound(sfx->win);
    UnloadSound(sfx->shotgun);
    UnloadSound(sfx->explosion);
    CloseAudioDevice();
}
```

### Breaking Down `sfx.c`

```c
#include "sfx.h"
```

The file's own header, first. It brings `raylib.h` with it.

```c
void sfx_load(Sfx *sfx)
{
    InitAudioDevice();
```

Open the audio device. This line **must** come before any `LoadSound`. raylib prepares each sound for the device as it loads it, so the device has to exist first. It is the same rule as "open the window before you load a texture".

```c
    sfx->pickup = LoadSound("assets/sounds/pickup.wav");
```

Read `pickup.wav` from disk into memory, and store the `Sound` that comes back in the `pickup` field. `sfx->pickup` means "the `pickup` field of the struct that `sfx` points at". The path is relative, so it is looked up from the working directory, which `main` sets to the `engine` folder.

```c
    sfx->door = LoadSound("assets/sounds/door.wav");
    sfx->locked = LoadSound("assets/sounds/locked.wav");
    sfx->step = LoadSound("assets/sounds/step.wav");
    sfx->win = LoadSound("assets/sounds/win.wav");
```

The same line four more times, for the other four sounds of this week. Each field name matches its file name, so a wrong pairing would be easy to spot.

```c
    sfx->shotgun = LoadSound("assets/sounds/shotgun.wav");
    sfx->explosion = LoadSound("assets/sounds/explosion.wav");
}
```

The two sounds that wait for Weeks 27 and 28. They are loaded now so that this file is finished. Loading a sound you do not play costs a little memory and nothing else.

That is eight lines: one to open the device and seven to load. The body is exactly at the eight-line limit of the house standard.

> **Look deeper:** what if a file is missing? `LoadSound` does not crash. It prints a `WARNING` line in the log and hands back an empty `Sound`, and `PlaySound` on an empty sound does nothing. The game runs, silently. So when a sound is missing, read the log first.

```c
void sfx_unload(Sfx *sfx)
{
    UnloadSound(sfx->pickup);
    UnloadSound(sfx->door);
    UnloadSound(sfx->locked);
    UnloadSound(sfx->step);
    UnloadSound(sfx->win);
    UnloadSound(sfx->shotgun);
    UnloadSound(sfx->explosion);
```

Give back the memory of all seven sounds, in the order they were loaded. Every `LoadSound` has its `UnloadSound`, just as every `LoadModel` has its `UnloadModel`.

```c
    CloseAudioDevice();
}
```

Close the device **last**. Loading went "device, then sounds". Unloading goes "sounds, then device". Things are taken down in the reverse of the order they were put up, like taking off your shoes before your socks.

---

## Part 5: Where Each Sound Plays

### Five events, five sounds

A sound belongs to an **event**: something that happens on one frame. Here are this week's five events and the function that already knows about each:

| Event | The function that detects it | The sound |
| ----- | ---------------------------- | --------- |
| The player has walked another 1.8 m | `game_footsteps` (new) | `step` |
| E toggled a door | `game_use` | `door` |
| A piece was collected | `game_pickups` | `pickup` |
| E at the exit, pieces missing | `game_try_exit` | `locked` |
| E at the exit, all pieces held | `game_try_exit` | `win` |

Four of the five need **no new logic at all**. The code from Weeks 20 to 22 already makes each decision. All this week does is add one `PlaySound` line at the spot where the decision is made.

```
   +------------------------- one frame --------------------------+
   |  UPDATE                                                      |
   |    game_move                                                 |
   |      remember where the player was                      NEW  |
   |      turn, walk, collide with walls and doors                |
   |      slide the doors                                         |
   |      game_footsteps: far enough? PlaySound(step)        NEW  |
   |    game_use                                                  |
   |      E toggled a door?          PlaySound(door)         NEW  |
   |      else game_try_exit                                      |
   |        pieces missing?          PlaySound(locked)       NEW  |
   |        all pieces?   won = 1,   PlaySound(win)          NEW  |
   |    game_pickups                                              |
   |      collected a piece?         PlaySound(pickup)       NEW  |
   |  DRAW                                                        |
   |    nothing changes: sound is not drawn                       |
   +--------------------------------------------------------------+
```

### Why are footsteps different?

A door opening is an event. Winning is an event. But walking is not an event. It is something that goes on for many frames. If you played the step sound on every frame the player moved, it would restart sixty times a second.

So the game has to **make** events out of walking. The idea is the one your own legs use: a step happens every so much distance.

```
   distance walked since the last step sound  (step_walked)

   0 m                     1.8 m
   |------------------------|
   +---->                            frame 1:  +0.067 m   total 0.067
   +-------->                        frame 2:  +0.067 m   total 0.133
   +------------>                    frame 3:  +0.067 m   total 0.200
        ...                            ...
   +------------------------->       frame 27: total 1.8  -> STEP! back to 0
```

The game keeps one `float`, `step_walked`. Each frame it adds the distance the player moved. When the total reaches the **stride**, the distance of one step, it plays the sound and starts counting again from zero. A number that only ever adds up like this is called an **accumulator**.

### The real numbers

| Value | Where it is set | Number |
| ----- | --------------- | ------ |
| Walking speed | `PLAYER_SPEED` in `player.h` | 4.0 m a second |
| Stride | `STEP_STRIDE` in `game.c` | 1.8 m |
| Frame rate | `SetTargetFPS(60)` | 60 frames a second |
| Length of the step sound | `step.wav` | 0.35 s |

From these four you can work out everything about the rhythm:

- Distance moved in one frame: 4.0 / 60 = 0.067 m.
- Frames for one stride: 1.8 / 0.067 = 27 frames.
- Time for one stride: 1.8 / 4.0 = 0.45 s.
- Steps each second: 4.0 / 1.8 = about 2.2.

So when you hold W you hear a footstep every 0.45 seconds. The sound itself lasts 0.35 seconds. That leaves a tenth of a second of quiet between steps:

```
   0 s          0.45 s         0.90 s         1.35 s
   |=== step ===|..|=== step ===|..|=== step ===|..|
     0.35 s    0.10 s
                quiet
```

The clip is shorter than the gap between plays, so one footstep always finishes before the next begins. That is not luck. The clip was cut to 0.35 seconds on purpose, in Part 7.

### Why measure distance, and not time?

You could play a step every 0.45 seconds while W is held. Measuring distance is better, for three reasons:

| Situation | A timer would | The distance counter does |
| --------- | ------------- | ------------------------- |
| You walk into a wall and keep holding W | Keep stepping while you stand still | Stay silent: you did not move |
| You slide slowly along a wall | Step at full speed | Step more slowly, matching how far you go |
| A later week changes `PLAYER_SPEED` | Need its number changed too | Just work |

The trick that makes this work is **where** the distance is measured: after the collision code has run. So the game counts the distance you really traveled, never the distance you tried to travel.

---

## Part 6: The Code of This Week

The files `box.c`, `box.h`, `world.c`, `world.h`, `player.c`, `player.h`, `door.c`, `door.h`, `item.c` and `item.h` are in this week's folder exactly as you left them in Week 22. They are not printed again. `sfx.h` and `sfx.c` are in Part 4. The three files below tie everything together.

### What is new in `game.h` and `game.c`

Compared with Week 22, this week adds about thirty lines and changes a handful. Here is every place, so you can find them in the full files:

| Where | What changed |
| ----- | ------------ |
| `game.h` | `#include "sfx.h"`; two new fields, `Sfx sfx;` and `float step_walked;` |
| Top of `game.c` | The constant `STEP_STRIDE` |
| `game_open_window` | The window title says Week 23 |
| `game_reset_state` | Sets `step_walked` to 0 |
| `game_footsteps` | A whole new function |
| `game_move` | A new first line and a new last line |
| `game_try_exit` | Two `PlaySound` lines |
| `game_use` | One `PlaySound` line |
| `game_pickups` | An `if` round the call, and one `PlaySound` line |
| `game_start` | `sfx_load(&game->sfx);` |
| `game_stop` | `sfx_unload(&game->sfx);` |

Everything else is Week 22's file, untouched.

### `game.h`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.h
 * Desc: The game as it stands in Week 23: the player, the sliding doors, the
 *       pieces, the exit and now the sound effects, run as one loop.
 * Created: 2026-12-30
 */

#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "door.h"
#include "item.h"
#include "player.h"
#include "sfx.h"

/** @brief Everything the running game holds. */
typedef struct Game {
    Player player;         // Where the player is and the way they face.
    Door doors[DOOR_MAX];  // The sliding doors in the doorways.
    int door_count;        // How many doors are in use.
    Item items[ITEM_MAX];  // The inventory pieces to gather.
    int item_count;        // How many pieces are in use.
    Model door_model;      // The textured sliding blast-door leaf.
    Model item_model;      // The textured inventory gear.
    Model exit_model;      // The textured exit pillar, tinted by state.
    Sfx sfx;               // The sound effects.
    int won;               // One once the exit has been reached.
    float step_walked;     // Distance walked since the last footstep sound.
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
| `#include "door.h"`, `"item.h"`, `"player.h"` | The struct holds doors, pieces and a player, so it must know those types. |
| `#include "sfx.h"` | **New.** The struct now holds an `Sfx`, so it must know that type too. |
| `Player player;` | The player: a position, a yaw and a pitch. |
| `Door doors[DOOR_MAX];` and `int door_count;` | The four doors of Week 20. |
| `Item items[ITEM_MAX];` and `int item_count;` | The three pieces of Week 21. |
| `Model door_model;`, `item_model;`, `exit_model;` | The three prop models: the door, the gear and the exit pillar. |
| `Sfx sfx;` | **New.** All seven sounds, as one field. The game owns its sounds just as it owns its models. |
| `int won;` | The win flag of Week 22. |
| `float step_walked;` | **New.** The accumulator: meters walked since the last footstep sound. It is a `float` because distances are fractions of a meter. |
| `game_start`, `game_run`, `game_stop` | The three public functions. Only the comment on `game_start` changed: it now mentions the sounds. |

### `game.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: game.c
 * Desc: The game as it stands in Week 23: the player, the sliding doors, the
 *       pieces, the exit and now the sound effects, run as one loop.
 * Created: 2026-12-30
 */

#include "game.h"

#include "world.h"

#include <raymath.h>

/** Where the exit pillar stands, in the middle of room C. */
static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };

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
    InitWindow(1600, 900, "C From Zero - Week 23: Sound");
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
 * @brief Load the door, gear and exit models, each fully textured.
 * @param game The game that owns the models.
 * @return Nothing.
 */
static void game_make_models(Game *game)
{
    game->door_model = game_prop_model("assets/door.glb");
    game->item_model = game_prop_model("assets/item.glb");
    game->exit_model = game_prop_model("assets/exit.glb");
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
 * @brief Put the player, doors and inventory back to the start.
 * @param game The game to reset.
 * @return Nothing.
 */
static void game_reset(Game *game)
{
    player_init(&game->player);
    doors_init(game->doors, &game->door_count);
    items_init(game->items, &game->item_count);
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
 * @brief Draw the whole 3D scene: level, doors, pieces and the exit.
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
    DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, E for doors/exit", 20, 54, 18, GRAY);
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
 * @brief Draw the screen overlay for the state the game is in.
 * @param game The game to read the state from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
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

Each function is named in bold, in the order it appears in the file above. Functions that have not changed since Week 22 get a short reminder. The new lines are walked one by one.

**The includes**

```c
#include "game.h"

#include "world.h"

#include <raymath.h>
```

The file's own header, then `world.h` for the level functions, then `raymath.h` for `Vector3Distance`. `game.h` already brought in `sfx.h`, and with it `PlaySound`. No new include is needed in this file.

**The constants**

```c
static const Vector3 EXIT_SPOT = { 12.5f, 1.5f, -12.5f };

#define EXIT_RANGE 2.6f
```

From Week 22: where the exit pillar stands, and how near you must be to use it.

```c
#define STEP_STRIDE 1.8f
```

**New.** The stride: how many meters the player walks between footstep sounds. It has a name so that the line that uses it explains itself. It is a `#define` at the top of `game.c` and not in a header, because no other file needs it.

**`game_open_window`**

Unchanged but for the title. `SetConfigFlags` asks for smooth edges, `InitWindow` opens a 1600 by 900 window, `SetTargetFPS(60)` asks for sixty frames a second and `DisableCursor` hides the pointer so the mouse can aim.

**`game_crisp_tex`, `game_crisp`, `game_prop_model`, `game_make_models`**

Unchanged. Together they load the door, the gear and the exit pillar, sharpen their textures, give them the level's shader and, through `world_mute_metal`, give any material that is not a metal a black metalness picture.

**`game_reset_state`**

```c
    game->won = 0;
```

From Week 22: a fresh game has not been won.

```c
    game->step_walked = 0.0f;
```

**New.** A fresh game has walked no distance. Without this line the field would hold whatever happened to be in that memory, and that could be a huge number. Then the very first frame would play a footstep while you stood still. Rule: every field of the `Game` gets a starting value in a reset function.

**`game_reset`**

Unchanged. It resets the player, the doors and the pieces, then calls `game_reset_state`.

**`game_footsteps`**

This is the new function of the week, all four lines of it.

```c
static void game_footsteps(Game *game, float moved)
```

It takes the game and one number: `moved`, how far the player moved this frame, in meters. It is `static`, so only `game.c` can call it.

```c
    game->step_walked += moved;
```

Add this frame's distance to the running total. `+=` means "add to what is already there". At walking speed `moved` is about 0.067. When you stand still it is 0, and the total does not change.

```c
    if (game->step_walked < STEP_STRIDE) return;
```

Not a full stride yet? Leave. On 26 frames out of every 27, the function ends here. This early `return` is the same pattern as `if (!IsKeyPressed(KEY_E)) return;` in `game_use`: deal with the common "nothing to do" case first, and get out.

```c
    game->step_walked = 0.0f;
```

A full stride has been walked. Start counting the next one from zero.

```c
    PlaySound(game->sfx.step);
```

And play the footstep. `game->sfx.step` reads as: the game's sound effects' step sound.

> **Stop and predict:** you walk 1.0 m, stop for ten seconds, then walk another 1.0 m. When do you hear a step? (The answer: 0.8 m into the second walk. Standing still adds 0, so the 1.0 m is remembered. `step_walked` is never reset by stopping.)

**`game_move`**

```c
    Vector3 was = game->player.position;
```

**New.** Before anything moves, remember where the player is. `was` is a copy of the position: three floats. A copy, not a pointer, so it will not change when the player does.

```c
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    world_collide(&game->player.position, PLAYER_RADIUS);
    doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);
    doors_update(game->doors, game->door_count, dt);
```

Unchanged from Week 20: turn, walk, get pushed out of walls, get pushed out of shut doors, slide the doors.

```c
    game_footsteps(game, Vector3Distance(was, game->player.position));
```

**New.** Now measure. `Vector3Distance` gives the straight-line distance between two points: where the player was at the top of the function and where they are now. That distance goes to `game_footsteps` as `moved`.

The position of this line matters. It comes **after** both collision calls. Suppose you hold W against a wall. `player_walk` moves you 0.067 m into the wall. `world_collide` pushes you 0.067 m back out. You end the frame where you began, the distance is 0, and no footsteps play. If the measuring were done right after `player_walk`, you would hear yourself marching on the spot.

Turning does not count either. `player_turn` changes the yaw, not the position.

This function is now seven lines. One more and it would have to be split.

**`game_try_exit`**

```c
    if (Vector3Distance(game->player.position, EXIT_SPOT) > EXIT_RANGE) return;
```

Unchanged. Too far from the pillar: leave, in silence. That is right. Pressing E in the middle of an empty room should do nothing.

```c
    if (items_taken(game->items, game->item_count) < game->item_count) {
        PlaySound(game->sfx.locked);
        return;
    }
```

The `PlaySound` line is **new**. You are at the pillar and you pressed E, but pieces are missing. Last week this was a silent `return`, and a player could not tell whether the game had even noticed the key. Now the game answers with a buzz. A sound that tells the player what just happened is called **feedback**, and this is the most useful one in the game: it says "right place, not yet".

```c
    game->won = 1;
    PlaySound(game->sfx.win);
```

The second line is **new**. You are in reach and hold every piece: set the flag and play the fanfare. Remember that `PlaySound` does not wait. The function returns at once, and the 2.5 seconds of music play on while the next frames draw `YOU WIN`.

The fanfare can never play twice. Once `won` is 1, `game_update` returns at its first line, so `game_use` is never called again, and neither is this function.

**`game_use`**

```c
    if (!IsKeyPressed(KEY_E)) return;
```

Unchanged. `IsKeyPressed` is true on only the one frame the key goes down. This is what makes E an event, and it is why each press gives exactly one sound.

```c
    if (door_toggle_near(game->doors, game->door_count, game->player.position)) {
        PlaySound(game->sfx.door);
        return;
    }
```

The `PlaySound` line is **new**. `door_toggle_near` returns 1 if it toggled a door and 0 if no door was in reach. The sound plays only inside the `if`, so only when a door really moved. The same sound serves for opening and for shutting.

```c
    game_try_exit(game);
```

Unchanged. No door in reach, so try the exit.

**`game_pickups`**

```c
    if (items_collect(game->items, game->item_count, game->player.position)) {
        PlaySound(game->sfx.pickup);
    }
```

Last week this function was the one line `items_collect(...);` and its answer was thrown away. `items_collect` has always returned 1 on the frame a piece is collected and 0 otherwise. This week that answer is finally used: the `if` is **new**, and so is the `PlaySound` inside it.

This function runs on every frame, and yet the pickup sound plays once. Why? Because `items_collect` marks the piece `taken` as it returns 1. On the next frame that piece is skipped and the answer is 0 again. The function turns "standing on a piece", a state, into "just collected a piece", an event.

**`game_update`**

Unchanged. If the game is won, do nothing. Otherwise move, use and pick up, in that order.

**`game_draw_door`, `game_draw_doors`, `game_draw_item`, `game_draw_items`, `game_draw_exit`, `game_draw_world`**

Unchanged. Sound is not drawn, so nothing in the drawing half of the frame moves.

**`game_hud_win`, `game_hud_play`, `game_hud_end`, `game_hud`**

Unchanged. `YOU WIN` in the middle when won, and otherwise the piece count and the hint.

**`game_draw` and `game_frame`**

Unchanged. One frame is one update, then one draw.

**`game_start`**

```c
    game_open_window();
    world_load();
    sfx_load(&game->sfx);
    game_make_models(game);
    game_reset(game);
```

The third line is **new**. `&game->sfx` is the address of the `sfx` field inside the game, which is the pointer `sfx_load` wants. After this line the audio device is open and all seven sounds are in memory. It sits with the other loading calls. Its exact place among them is free, because sounds need neither the window nor the shader. It only has to come before the first frame.

**`game_run`**

Unchanged. Run frames until the window closes.

**`game_drop_models` and `game_stop`**

```c
    game_drop_models(game);
    sfx_unload(&game->sfx);
    world_unload();
    CloseWindow();
```

The second line is **new**. Free the seven sounds and close the audio device, on the way out.

### `main.c`

```c
/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: main.c
 * Desc: The start of the Week 23 game: step into the engine folder for the
 *       assets, open the game, run frames until the window closes, clean up.
 * Created: 2026-12-30
 */

#include "game.h"

/**
 * @brief Program entry point for the Week 23 game: the level, now with sound.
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

One include is enough. `game.h` brings in `raylib.h`.

```c
    Game game;
```

The one `Game` variable. It now also holds the seven sounds and the footstep counter.

```c
    ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));
```

Make `engine` the working directory, measured from where the program itself is. This line now does one more job than it did last week: it is why `sfx_load` finds `assets/sounds/step.wav`.

```c
    game_start(&game);
    game_run(&game);
    game_stop(&game);
    return 0;
```

Start, run, stop, and return 0. Apart from the comments, `main.c` has not changed since Week 20. All the new work is behind `game_start` and `game_stop`.

---

## Part 7: Where the Sound Files Come From

You did not record these sounds, and neither did the author. They come from **Mixkit** (https://mixkit.co), a website of free video clips, music and sound effects. The script `engine/build_sounds.py` fetched them and turned them into the seven WAV files.

> **Watch out:** do **not** run `build_sounds.py` this week. It downloads from the internet and **overwrites** the WAV files in `engine/assets/sounds`. You already have the finished files. This part is for reading and understanding.

### What is a license?

A **license** is the set of rules that says what you may do with something another person made. Every sound, picture and font you find online has one, even when nobody shows it to you. "It was on the internet" is not a license.

The clips are under the **Mixkit Free License**. Here is what the two files in the repo say about it, word for word. From the docstring of `build_sounds.py`:

> Each effect is a real, recorded clip from Mixkit (https://mixkit.co), whose free license lets you use the sounds in commercial and non-commercial projects with no attribution; they may not be resold or redistributed on a stand-alone basis, but bundled inside this game they are fine.

And from `engine/assets/CREDITS.md`:

> Sound effects are from **Mixkit** (https://mixkit.co) under the **Mixkit Free License**: free to use in commercial and non-commercial projects with no attribution; not for stand-alone resale. See build_sounds.py for the clip ids.

Take those sentences apart:

| The words | What they mean |
| --------- | -------------- |
| "commercial and non-commercial projects" | You may use the sounds in a project whether or not it earns money. |
| "no attribution" | **Attribution** means naming where something came from. The license does not demand it. The game credits Mixkit in `CREDITS.md` anyway, which is good manners. |
| "may not be resold or redistributed on a stand-alone basis" | You may not sell or hand out the sound files **by themselves**, for example as a "sound pack". |
| "bundled inside this game they are fine" | Sounds that are part of a larger work, here a game, are allowed. |

> **Watch out:** a license can change, and this book is not legal advice. Before you use a sound in a project of your own, read the license on the website you took it from, on that day.

### What is ffmpeg?

**ffmpeg** is a free command-line program that converts sound and video from almost any format to almost any other. The script uses it to turn each downloaded MP3 into a WAV. You do not need ffmpeg to play the game, only to rebuild the sounds.

### `build_sounds.py`, the whole file

```python
#!/usr/bin/env python3
"""Fetch the game's sound effects from Mixkit and write them as .wav files.

Each effect is a real, recorded clip from Mixkit (https://mixkit.co), whose
free license lets you use the sounds in commercial and non-commercial projects
with no attribution; they may not be resold or redistributed on a stand-alone
basis, but bundled inside this game they are fine. The clips are downloaded as
MP3, normalised and trimmed with ffmpeg, and written as 16-bit mono WAV into
``assets/sounds`` so raylib (which is built here without MP3 support) can load
them. The footstep source is a loop, so a single step is cut out of it.

Needs ffmpeg on the PATH. Run it with the system Python, isolated::

    python3 -I build_sounds.py

It overwrites the .wav files in ``assets/sounds`` next to this script.
"""

from __future__ import annotations

import struct
import subprocess
import wave
from pathlib import Path
from urllib.request import Request, urlopen

# ---------------------------------------------------------------------------
# Sources and format
# ---------------------------------------------------------------------------

#: Where the sound files are written.
OUT_DIR: Path = Path(__file__).resolve().parent / "assets" / "sounds"
#: A temporary folder for the downloaded MP3s and the full footstep loop.
TMP_DIR: Path = OUT_DIR / "_src"
#: The sample rate every effect is written at, in hertz.
RATE: int = 44100
#: A browser-like agent, since Mixkit serves its assets to normal clients.
AGENT: str = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/605.1.15"
#: How long a single extracted footstep lasts, in seconds.
STEP_LEN: float = 0.35
#: The Mixkit id of the stones-footstep loop a single step is cut from.
STEP_ID: int = 1270

#: Each effect: its Mixkit sound id, the seconds to keep (None for all) and the
#: target loudness in LUFS. The names match the files sfx.c loads.
SOUNDS: dict[str, tuple[int, float | None, int]] = {
    "shotgun": (1666, None, -15),
    "explosion": (1687, 2.2, -14),
    "door": (1523, 1.8, -16),
    "pickup": (2066, 1.4, -16),
    "win": (2059, 2.6, -15),
    "locked": (948, 1.2, -16),
}


def mixkit_url(sound_id: int) -> str:
    """Return the preview-MP3 URL for a Mixkit sound id.

    Args:
        sound_id: The numeric id of the sound on Mixkit.

    Returns:
        The full URL of that sound's MP3.
    """
    return f"https://assets.mixkit.co/active_storage/sfx/{sound_id}/{sound_id}-preview.mp3"


def download(sound_id: int, dest: Path) -> None:
    """Download one Mixkit MP3 to a file.

    Args:
        sound_id: The numeric id of the sound on Mixkit.
        dest: The path to write the MP3 to.

    Returns:
        None.
    """
    request = Request(mixkit_url(sound_id), headers={"User-Agent": AGENT})
    with urlopen(request, timeout=60) as response:  # noqa: S310 (trusted host)
        dest.write_bytes(response.read())


def ffmpeg(args: list[str]) -> None:
    """Run ffmpeg with the given arguments, quietly, raising on failure.

    Args:
        args: The ffmpeg arguments after the program name.

    Returns:
        None.
    """
    subprocess.run(["ffmpeg", "-y", *args], check=True, capture_output=True)


def to_wav(src: Path, dest: Path, seconds: float | None, lufs: int) -> None:
    """Convert an MP3 to a normalised, trimmed, 16-bit mono WAV.

    Args:
        src: The source MP3 path.
        dest: The WAV path to write.
        seconds: Seconds to keep from the start, or None for the whole clip.
        lufs: The target integrated loudness, in LUFS.

    Returns:
        None.
    """
    trim = ["-t", str(seconds)] if seconds is not None else []
    norm = f"loudnorm=I={lufs}:TP=-1.5"
    ffmpeg(["-i", str(src), *trim, "-ac", "1", "-ar", str(RATE), "-af", norm, "-c:a", "pcm_s16le", str(dest)])


def read_samples(path: Path) -> tuple[list[int], int]:
    """Read every sample of a mono 16-bit WAV.

    Args:
        path: The WAV file to read.

    Returns:
        The samples as signed ints, and the sample rate.
    """
    with wave.open(str(path), "rb") as wav:
        frames = wav.getnframes()
        data = list(struct.unpack(f"<{frames}h", wav.readframes(frames)))
        return data, wav.getframerate()


def loudest_offset(data: list[int], window: int) -> int:
    """Find where the loudest window of samples begins.

    Args:
        data: The samples to scan.
        window: The window length, in samples.

    Returns:
        The start index of the loudest window.
    """
    best = 0
    best_at = 0
    for i in range(0, len(data) - window, int(0.01 * RATE)):
        energy = sum(abs(data[j]) for j in range(i, i + window, 16))
        if energy > best:
            best = energy
            best_at = i
    return best_at


def write_samples(path: Path, data: list[int]) -> None:
    """Write samples as a mono 16-bit WAV.

    Args:
        path: The WAV path to write.
        data: The samples to write.

    Returns:
        None.
    """
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(struct.pack(f"<{len(data)}h", *data))


def build_step(src: Path) -> None:
    """Cut a single footstep out of the stones-footstep loop.

    Args:
        src: The MP3 of the footstep loop.

    Returns:
        None.
    """
    full = TMP_DIR / "step_full.wav"
    ffmpeg(["-i", str(src), "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", str(full)])
    data, rate = read_samples(full)
    window = int(STEP_LEN * rate)
    start = max(0, loudest_offset(data, window) - int(0.03 * rate))
    write_samples(OUT_DIR / "step.wav", data[start : start + window])


def build() -> None:
    """Download, convert and write every sound effect.

    Returns:
        None.
    """
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    for name, (sound_id, seconds, lufs) in SOUNDS.items():
        mp3 = TMP_DIR / f"{name}.mp3"
        download(sound_id, mp3)
        to_wav(mp3, OUT_DIR / f"{name}.wav", seconds, lufs)
    step_mp3 = TMP_DIR / "step.mp3"
    download(STEP_ID, step_mp3)
    build_step(step_mp3)
    print(f"wrote {len(SOUNDS) + 1} sounds to {OUT_DIR}")


if __name__ == "__main__":
    build()
```

### Breaking Down `build_sounds.py`

**The docstring**

```python
#!/usr/bin/env python3
"""Fetch the game's sound effects from Mixkit and write them as .wav files.
```

The first line says this is a Python 3 script. The docstring's first line says, in one sentence, what the script is for. Its second paragraph states the license, which you read above. Then it gives the plan in one sentence: download as MP3, normalise and trim with ffmpeg, write 16-bit mono WAV, and cut one footstep out of a loop.

```python
Needs ffmpeg on the PATH. Run it with the system Python, isolated::

    python3 -I build_sounds.py

It overwrites the .wav files in ``assets/sounds`` next to this script.
```

How to run it, and a fair warning. The `-I` runs Python **isolated**: it ignores stray Python files and settings lying about in the folder, so the script behaves the same on every machine.

> **Look deeper:** the docstring gives a reason for choosing WAV: it says raylib is built here without MP3 support. The copy of raylib in `lib/` can in fact read MP3 files as well. WAV is still the right choice for these seven clips, for the reasons in Part 1: short effects gain little from compression, a WAV needs no decoding, and you can check every number in one with a few lines of Python.

**The imports**

```python
from __future__ import annotations

import struct
import subprocess
import wave
from pathlib import Path
from urllib.request import Request, urlopen
```

| Import | What the script uses it for |
| ------ | --------------------------- |
| `from __future__ import annotations` | Lets type hints such as `float \| None` work on older Pythons. |
| `struct` | Turning bytes into numbers and back. |
| `subprocess` | Running another program, here ffmpeg. |
| `wave` | Reading and writing WAV files. |
| `Path` | Building file paths. |
| `Request`, `urlopen` | Asking a web server for a file. |

**The constants**

```python
OUT_DIR: Path = Path(__file__).resolve().parent / "assets" / "sounds"
TMP_DIR: Path = OUT_DIR / "_src"
```

`OUT_DIR` is where the finished WAVs go: the `assets/sounds` folder beside the script. `TMP_DIR` is a folder inside it, `_src`, for the downloaded MP3s. A **temporary** file is one a program needs only while it works.

```python
RATE: int = 44100
```

The sample rate of every output file. This is why all seven lines of your Python table said 44100 Hz.

```python
AGENT: str = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/605.1.15"
```

When a program asks a web server for a file, it says what kind of program it is. That short text is called the **user agent**. This one is the text the Safari browser sends, because, as the comment says, Mixkit serves its files to normal clients.

```python
STEP_LEN: float = 0.35
STEP_ID: int = 1270
```

The length of one footstep in seconds, and the number Mixkit gives to the clip the footstep is cut from. Here is the 0.35 seconds you measured in Part 2.

```python
SOUNDS: dict[str, tuple[int, float | None, int]] = {
    "shotgun": (1666, None, -15),
    "explosion": (1687, 2.2, -14),
    "door": (1523, 1.8, -16),
    "pickup": (2066, 1.4, -16),
    "win": (2059, 2.6, -15),
    "locked": (948, 1.2, -16),
}
```

A **dictionary**: a table that looks values up by name. Each row has a name and three values:

| Name | Mixkit id | Seconds to keep | Loudness target |
| ---- | --------- | --------------- | --------------- |
| `shotgun` | 1666 | `None`: all of it | -15 |
| `explosion` | 1687 | 2.2 | -14 |
| `door` | 1523 | 1.8 | -16 |
| `pickup` | 2066 | 1.4 | -16 |
| `win` | 2059 | 2.6 | -15 |
| `locked` | 948 | 1.2 | -16 |

The names are the file names that `sfx.c` loads. The **id** is the number in the address of the clip's page on Mixkit. `None` is Python's word for "no value".

The loudness target is in **LUFS**, a unit that measures how loud a whole clip sounds to a person. The numbers are negative, and nearer to zero is louder. So the explosion, at -14, is the loudest effect, and the door, the pickup and the buzz, at -16, are the quietest. This table is where the game's **mix** is decided: how loud each sound is next to the others. It is why the C code never has to set a volume.

Compare the "seconds to keep" with what you measured:

| Name | Keep at most | Measured | Why |
| ---- | ------------ | -------- | --- |
| `explosion` | 2.2 s | 2.200 s | The clip was longer, so it was cut. |
| `pickup` | 1.4 s | 1.400 s | Cut. |
| `locked` | 1.2 s | 1.200 s | Cut. |
| `door` | 1.8 s | 1.266 s | The clip was already shorter than the limit. |
| `win` | 2.6 s | 2.542 s | Already shorter. |
| `shotgun` | all | 0.875 s | Kept whole. |

The footstep is not in the table. It needs special care and has its own function.

**`mixkit_url`**

```python
def mixkit_url(sound_id: int) -> str:
    return f"https://assets.mixkit.co/active_storage/sfx/{sound_id}/{sound_id}-preview.mp3"
```

Build the web address of one clip. An `f"..."` string puts the value of `sound_id` wherever `{sound_id}` appears. For the door, id 1523, the address ends in `sfx/1523/1523-preview.mp3`.

**`download`**

```python
def download(sound_id: int, dest: Path) -> None:
    request = Request(mixkit_url(sound_id), headers={"User-Agent": AGENT})
```

Prepare the request: the address, and the user agent to send with it.

```python
    with urlopen(request, timeout=60) as response:  # noqa: S310 (trusted host)
        dest.write_bytes(response.read())
```

Send it and wait up to 60 seconds for an answer. `response.read()` is every byte of the MP3. `dest.write_bytes` saves those bytes to the file `dest`. The comment at the end of the first line tells a code-checking tool that opening this address is on purpose.

**`ffmpeg`**

```python
def ffmpeg(args: list[str]) -> None:
    subprocess.run(["ffmpeg", "-y", *args], check=True, capture_output=True)
```

Run ffmpeg with some arguments. `-y` tells ffmpeg to overwrite an existing file without asking. `*args` spreads the list out into separate words. `check=True` makes Python stop with an error if ffmpeg fails. `capture_output=True` keeps ffmpeg's long chatter off the screen.

**`to_wav`**

```python
def to_wav(src: Path, dest: Path, seconds: float | None, lufs: int) -> None:
    trim = ["-t", str(seconds)] if seconds is not None else []
```

If a length was given, `trim` is the two words `-t 1.8` (for the door). If it was `None`, `trim` is an empty list and adds nothing.

```python
    norm = f"loudnorm=I={lufs}:TP=-1.5"
```

The name and settings of ffmpeg's loudness filter. To **normalise** a sound is to raise or lower its volume to hit a target. `I=-16` is the LUFS target. `TP=-1.5` holds the very loudest instant a little below the limit, so the result never clips.

```python
    ffmpeg(["-i", str(src), *trim, "-ac", "1", "-ar", str(RATE), "-af", norm, "-c:a", "pcm_s16le", str(dest)])
```

The one ffmpeg command that does all the work. For the door it becomes:

```
ffmpeg -y -i door.mp3 -t 1.8 -ac 1 -ar 44100 -af loudnorm=I=-16:TP=-1.5 -c:a pcm_s16le door.wav
```

| Piece | Meaning |
| ----- | ------- |
| `-i door.mp3` | The **i**nput file. |
| `-t 1.8` | Keep at most the first 1.8 seconds. |
| `-ac 1` | **A**udio **c**hannels: 1. Mono. |
| `-ar 44100` | **A**udio **r**ate: 44,100 Hz. |
| `-af loudnorm=...` | **A**udio **f**ilter: normalise the loudness. |
| `-c:a pcm_s16le` | The audio format to write: PCM, **s**igned **16**-bit, **l**ittle-**e**ndian (low byte first). |
| `door.wav` | The output file. |

Every fact you measured in Part 2 is set on this one line: one channel, 44,100 Hz, 16 bits, plain PCM.

**`read_samples`**

```python
def read_samples(path: Path) -> tuple[list[int], int]:
    with wave.open(str(path), "rb") as wav:
        frames = wav.getnframes()
        data = list(struct.unpack(f"<{frames}h", wav.readframes(frames)))
        return data, wav.getframerate()
```

You know this one. It is the function `wave_plot.py` borrowed: open a WAV, count its samples, unpack them into a list of numbers, and return the list with the sample rate.

**`loudest_offset`**

The footstep clip on Mixkit is a **loop**: several seconds of someone walking on stones, many steps one after another. The game needs a single step. This function finds the best one.

```python
def loudest_offset(data: list[int], window: int) -> int:
    best = 0
    best_at = 0
```

`window` is how many samples long the piece to find is. `best` is the highest loudness found so far and `best_at` is where it began. Both start at 0. This is the "keep the best so far" search you wrote for `door_nearest` in Week 20, in Python.

```python
    for i in range(0, len(data) - window, int(0.01 * RATE)):
```

Try a window starting at sample 0, then at 441, then 882, and so on. `int(0.01 * RATE)` is 441 samples, a hundredth of a second. The loop stops while a whole window still fits.

```python
        energy = sum(abs(data[j]) for j in range(i, i + window, 16))
```

Measure how loud this window is: add up the sizes of its samples. `range(i, i + window, 16)` takes only every 16th sample, which is sixteen times faster and gives nearly the same answer.

```python
        if energy > best:
            best = energy
            best_at = i
    return best_at
```

If this window is louder than the best so far, it becomes the best. At the end, return where the loudest window began.

```
   the loop:   step      step         STEP          step      step
               ..##......##..........####...........##........##....
                                   |<-- window -->|
                                    slid along 441 samples at a time;
                                    the loudest position wins
```

**`write_samples`**

```python
def write_samples(path: Path, data: list[int]) -> None:
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(struct.pack(f"<{len(data)}h", *data))
```

The mirror of `read_samples`. Open a file for **w**riting in **b**inary. Write the header facts: 1 channel, 2 bytes a sample, 44,100 Hz. Then `struct.pack`, the opposite of `unpack`, turns the list of numbers back into bytes, and `writeframes` writes them.

**`build_step`**

```python
def build_step(src: Path) -> None:
    full = TMP_DIR / "step_full.wav"
    ffmpeg(["-i", str(src), "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", str(full)])
```

Convert the whole footstep loop to a mono 16-bit WAV in the temporary folder. There is no trim and no normalising here: the script wants the loop as it is.

```python
    data, rate = read_samples(full)
    window = int(STEP_LEN * rate)
```

Read the loop's samples. The window is 0.35 seconds of them. `int` throws away any fraction, and in a computer's floating-point arithmetic 0.35 x 44100 comes out a hair under 15,435. So the window is 15,434 samples. That is the exact number `afinfo` showed you.

```python
    start = max(0, loudest_offset(data, window) - int(0.03 * rate))
```

Find where the loudest window begins, then back up by 0.03 seconds (1,323 samples). That keeps the quiet moment just before the foot lands, so the step does not start with a click. `max(0, ...)` makes sure backing up can never give a negative position.

```python
    write_samples(OUT_DIR / "step.wav", data[start : start + window])
```

Cut that one window out of the list and write it as `step.wav`. Look again at the plot of `step.wav` in Part 2. The quiet lead-in on its left is the 0.03 seconds this line kept.

**`build`**

```python
def build() -> None:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
```

Make the temporary folder, and do not complain if it is already there.

```python
    for name, (sound_id, seconds, lufs) in SOUNDS.items():
        mp3 = TMP_DIR / f"{name}.mp3"
        download(sound_id, mp3)
        to_wav(mp3, OUT_DIR / f"{name}.wav", seconds, lufs)
```

For each of the six rows of the table: name the MP3 file, download the clip into it, and convert it to a finished WAV.

```python
    step_mp3 = TMP_DIR / "step.mp3"
    download(STEP_ID, step_mp3)
    build_step(step_mp3)
    print(f"wrote {len(SOUNDS) + 1} sounds to {OUT_DIR}")
```

Then the seventh sound: download the footstep loop and cut one step from it. The last line reports the count, six from the table plus one.

```python
if __name__ == "__main__":
    build()
```

Run `build` when the file is run as a program.

> **Look deeper:** in Part 2, `afinfo` said the samples of `step.wav` begin at byte 44. Run `afinfo ../engine/assets/sounds/door.wav` and you will see `audio data file offset: 78`. Why the difference? `step.wav` was written by Python's `wave` library, which writes the smallest header there is. The other six were written by ffmpeg, which adds a 34-byte note to the header saying which program made the file. Check it: the door has 55,831 samples, so 55,831 x 2 + 78 = 111,740 bytes, which is its size in `ls -l`.

---

## Part 8: The Build Files

### `Makefile`

```make
# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the program of this week: the game with sound effects.
#
# BRIEF:
# make        builds sound, linking raylib and the frameworks.
# make clean  removes the program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The program of this week
PROGRAM := sound

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the game as it stands this week
SOURCES := main.c game.c world.c player.c door.c item.c sfx.c box.c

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
| `PROGRAM := sound` | The name of the program to build. |
| `CC := cc` | The compiler to use: Clang, under its usual name `cc`. |
| `CFLAGS := -std=c17 -Wall -Wextra -I../lib/include` | The compiler's switches: use the C17 standard, turn on every warning, and look for headers such as `raylib.h` in `../lib/include`. |
| `RAYLIB := ../lib/libraylib.a` | The ready-built raylib library, shared by every week. Its audio half was inside it all along. |
| `FRAMEWORKS := -framework Cocoa ...` | The parts of macOS that raylib needs. Look at the fourth one: `CoreAudio` is the part of macOS that plays sound. It has been on this line since Week 10, linked and waiting. This week it finally has work to do. |
| `SOURCES := main.c game.c world.c player.c door.c item.c sfx.c box.c` | Every C file of the week. `sfx.c` is the new one. Leave it out and the linker will say `sfx_load` is an undefined symbol. |
| `all: $(PROGRAM)` | The first rule is the default. Plain `make` builds `sound`. |
| `$(PROGRAM): $(SOURCES)` | `sound` depends on the eight C files. If any is newer than `sound`, rebuild. |
| `$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@` | The one command that compiles and links everything. `$@` stands for the rule's target, `sound`. This line must start with a tab. |
| `clean:` and `rm -f $(PROGRAM)` | `make clean` deletes the built program. |
| `.PHONY: all clean` | Says that `all` and `clean` are names of jobs, not names of files. |

### `build.sh`

```bash
#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the game with sound effects.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, sound.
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
SOURCES="main.c game.c world.c player.c door.c item.c sfx.c box.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o sound
echo "Built: sound"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./sound
fi
```

### Breaking Down `build.sh`

| Lines | What they do |
| ----- | ------------ |
| `#!/bin/bash` | Says the file is a script for the `bash` shell. |
| `set -euo pipefail` | Stop at the first command that fails, and treat a misspelled variable as an error. |
| `HERE="$(cd "$(dirname "$0")" && pwd)"` and `cd "$HERE"` | Find the folder this script is in and go there, so the script works from anywhere. |
| `SOURCES="..."` | The same list of eight C files as in the `Makefile`, `sfx.c` included. |
| `FRAMEWORKS="..."` | The same frameworks, `CoreAudio` among them. |
| `cc -std=c17 ... -o sound` | The same compile-and-link command, written out in full. |
| `echo "Built: sound"` | Prints a line so you know it worked. |
| `if [ "${1:-}" = "run" ]; then ./sound; fi` | If you typed `./build.sh run`, start the game after building it. |

---

## Part 9: Build and Run It

From the `WEEK023` folder:

```
make
```

`make` prints the one command it runs, and nothing else. No warnings:

```
cc -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c door.c item.c sfx.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o sound
```

Turn your volume to a comfortable level, then run it:

```
./sound
```

A window opens and takes hold of your mouse. Press **Esc** to quit.

> **Stop and predict:** `sfx_load` calls `InitAudioDevice` and then `LoadSound` seven times. `game_start` calls `sfx_load` after `world_load` and before `game_make_models`. Where in the log do you expect the sound lines to be: before the level, between the level and the door model, or at the very end? In what order will the seven files be named?

Here is the audio part of the log, complete. It comes right after the level's lightmap and right before `assets/door.glb`:

```
INFO: AUDIO: Device initialized successfully
INFO:     > Backend:       miniaudio | Core Audio
INFO:     > Format:        32-bit IEEE Floating Point -> 32-bit IEEE Floating Point
INFO:     > Channels:      2 -> 2
INFO:     > Sample rate:   44100 -> 44100
INFO:     > Periods size:  1323
INFO: FILEIO: [assets/sounds/pickup.wav] File loaded successfully
INFO: WAVE: Data loaded successfully (44100 Hz, 16 bit, 1 channels)
INFO: FILEIO: [assets/sounds/door.wav] File loaded successfully
INFO: WAVE: Data loaded successfully (44100 Hz, 16 bit, 1 channels)
INFO: FILEIO: [assets/sounds/locked.wav] File loaded successfully
INFO: WAVE: Data loaded successfully (44100 Hz, 16 bit, 1 channels)
INFO: FILEIO: [assets/sounds/step.wav] File loaded successfully
INFO: WAVE: Data loaded successfully (44100 Hz, 16 bit, 1 channels)
INFO: FILEIO: [assets/sounds/win.wav] File loaded successfully
INFO: WAVE: Data loaded successfully (44100 Hz, 16 bit, 1 channels)
INFO: FILEIO: [assets/sounds/shotgun.wav] File loaded successfully
INFO: WAVE: Data loaded successfully (44100 Hz, 16 bit, 1 channels)
INFO: FILEIO: [assets/sounds/explosion.wav] File loaded successfully
INFO: WAVE: Data loaded successfully (44100 Hz, 16 bit, 1 channels)
```

| Line | What it proves |
| ---- | -------------- |
| `AUDIO: Device initialized successfully` | `InitAudioDevice` ran and the Mac's sound output answered. |
| `Backend: miniaudio \| Core Audio` | raylib plays sound through a small library called miniaudio, which talks to macOS's Core Audio. That is the `-framework CoreAudio` of the `Makefile`. |
| `Format: 32-bit IEEE Floating Point`, `Channels: 2` | The Mac's output wants stereo samples stored as floats. This is the format of the **device**, not of your files. |
| `Sample rate: 44100 -> 44100` | The device runs at 44,100 Hz. Your files are 44,100 Hz too, so no samples have to be made up. Your Mac's output may report a different rate here. |
| `[assets/sounds/pickup.wav] File loaded successfully` | The file was found. The order is the order of the lines in `sfx_load`: pickup, door, locked, step, win, shotgun, explosion. |
| `WAVE: Data loaded successfully (44100 Hz, 16 bit, 1 channels)` | raylib read the header and found the same three facts you found with `afinfo` and Python. |

Your files are 16-bit mono, and the device wants 32-bit float stereo. raylib converts each sound **once**, as it loads it. That is why the device has to be open before the first `LoadSound`.

Every line says `INFO`. If a file were missing you would see a `WARNING` line with its name, and that one sound would be silent.

When you quit, one more audio line appears near the end of the log, from `sfx_unload`:

```
INFO: AUDIO: Device closed successfully
```

Now play, and listen:

1. Hold **W**. You hear footsteps on stone, a little more than two a second.
2. Walk into a wall and keep holding W. The footsteps stop, because you are not moving.
3. Walk at the gold gear in room A. As you reach it you hear the pickup sound, and the counter becomes `Pieces: 1 / 3`.
4. Stand at the door ahead and press **E**. You hear the door as it starts to slide. Press E again to shut it: the same sound.
5. Press **E** in the middle of a room, far from any door. Silence. Nothing was in reach.
6. Go to the red pillar in room C with pieces still missing and press **E**. You hear a short buzz.
7. Collect all three pieces, go back to the pillar, now green, and press **E**. The fanfare plays over `YOU WIN`.

---

## Part 10: Watch It Run

The game looks the same as it did last week. Sound does not show in a picture. So each of these four pictures is a moment that **makes** a sound, and under each is what you should hear. All four were taken from this week's `sound` program.

![Room A seen from near the start: a gold gear floats above a dark pedestal in front of a shut steel door, with a checkered floor and Pieces: 0 / 3 at the top left.](img/WEEK023-FIG01.png)

**Figure 1.** Walking toward the first piece in room A. Look for:

- The counter at the top left: `Pieces: 0 / 3`.
- The gold gear floating over its dark pedestal, with the shut door to room B behind it.

**What you should hear:** footsteps, one every 0.45 seconds, as you walk in. Then, half a meter further on, the pickup sound. The gear vanishes on the same frame that sound starts, because both happen in `items_collect` and the line after it.

![A doorway seen from very close with the steel door half slid to the right, room B visible through the gap, and Pieces: 1 / 3 at the top left.](img/WEEK023-FIG02.png)

**Figure 2.** Standing at the door between rooms A and B, a quarter of a second after pressing E. Look for:

- The riveted steel slab, already slid about half way to the right, with room B showing through the gap on the left.
- The second gear on its pedestal in the middle of room B.
- The counter: `Pieces: 1 / 3`. The first pickup sound has already played.

**What you should hear:** the door sound, which began on the frame you pressed E. It lasts 1.27 seconds, longer than the door takes to look open, so it is still playing in this picture. There are no footsteps. You are standing still.

![The exit pillar seen from close up, glowing red, with wooden crates in the corners of the room behind it and Pieces: 2 / 3 at the top left.](img/WEEK023-FIG03.png)

**Figure 3.** At the exit pillar in room C with one piece still missing. Look for:

- The pillar is red.
- The counter: `Pieces: 2 / 3`.

**What you should hear:** when you press E here, the locked buzz, 1.2 seconds long. Nothing on the screen changes at all. Before this week, pressing E here did nothing you could notice. The sound is the only sign that the game heard you, and it sends you off to find the last piece.

![The same exit pillar now glowing green, with the words YOU WIN in large green letters across the middle of the screen.](img/WEEK023-FIG04.png)

**Figure 4.** The same spot with all three pieces, half a second after pressing E. Look for:

- The pillar is green.
- `YOU WIN` across the middle. The piece counter and the hint are gone, because the HUD draws the win message in their place.

**What you should hear:** the fanfare, two and a half seconds long. The world is frozen: `won` is 1 and `game_update` returns at once. But the fanfare plays to its end, because the sound runs on its own once `PlaySound` has started it.

### Proof without ears

How do you test sound in a program without listening? You make each `PlaySound` leave a line in the log. In a test copy of this week's game, the player was walked along a set path by a few extra lines of code, and every call to `PlaySound` printed the frame number and the player's position. Here are the first lines of that log, just as it printed them:

```
SFX: frame 55  PlaySound(game->sfx.pickup)  at (0.00, -1.74)
SFX: frame 56  PlaySound(game->sfx.step)  at (0.00, -1.81)
SFX: frame 85  PlaySound(game->sfx.step)  at (1.20, -2.54)
SFX: frame 113  PlaySound(game->sfx.step)  at (1.02, -4.25)
SFX: frame 131  PlaySound(game->sfx.door)  at (0.01, -4.79)
SFX: frame 211  PlaySound(game->sfx.step)  at (0.01, -5.47)
SFX: frame 238  PlaySound(game->sfx.step)  at (0.01, -7.29)
SFX: frame 265  PlaySound(game->sfx.step)  at (0.00, -9.11)
SFX: frame 292  PlaySound(game->sfx.step)  at (0.00, -10.93)
SFX: frame 296  PlaySound(game->sfx.pickup)  at (0.00, -11.20)
```

The two numbers in brackets are the player's x and z. Read the four footsteps from frame 211 to frame 292, on the straight walk through room B:

| Check | From the log | From Part 5 |
| ----- | ------------ | ----------- |
| Frames between steps | 238 - 211 = 27, 265 - 238 = 27, 292 - 265 = 27 | 27 frames |
| Distance between steps | 7.29 - 5.47 = 1.82 m, then 1.82 m, then 1.82 m | 1.8 m |

The distance is 1.82 and not 1.80 because a step can only happen on a whole frame. The counter passes 1.8 part way through a frame's 0.067 m, and the little extra is thrown away when it is set back to 0.

Now look at frames 131 to 211. The door sound plays at frame 131 and the next step is 80 frames later. The test player stood still there, waiting for the door, so `step_walked` stood still too.

The same log ends like this, at the green pillar:

```
SFX: frame 965  PlaySound(game->sfx.step)  at (12.50, -10.31)
SFX: frame 967  PlaySound(game->sfx.win)  at (12.50, -10.38)
```

One fanfare, and then no more lines of any kind. Thirty-three sounds were played in the whole walk: 25 footsteps, 3 doors, 3 pickups, 1 locked buzz, 1 fanfare and nothing twice by mistake.

In the companion notebook you will get the same proof a different way, with a breakpoint on `PlaySound` itself.

---

## Your Turn

**1. Easy: shorter strides.** In `game.c`, change `STEP_STRIDE` from `1.8f` to `0.9f`. Predict first: how many footsteps a second will you hear, and what is the time between them? Compare that time with the 0.35 s length of the clip. Rebuild and listen. Put it back when you are done.

**2. Easy: read the door.** Run `python3 wave_plot.py door` and `afinfo ../engine/assets/sounds/door.wav`. How many samples does the door sound have? Multiply by 2 and add the header size `afinfo` reports. Does it match the size in `ls -l`?

**3. Medium: a silent mode.** raylib has `SetMasterVolume(float volume)`, where 1.0 is full and 0.0 is silent. Add one line to `sfx_load` that sets the master volume to 0.3. Where in the function must it go, and why? Can you add it and keep to the eight-line rule?

**4. Medium: steps that are not all the same.** Hearing the identical clip over and over sounds like a machine. raylib's `SetSoundPitch(Sound sound, float pitch)` plays a sound higher (above 1.0) or lower (below 1.0). In `game_footsteps`, just before `PlaySound`, set the step's pitch to a random value between 0.9 and 1.1. Use `GetRandomValue(90, 110)`, which returns an `int`.

**5. Medium: diagonal walking.** Hold W and D together. `player_walk` moves you along both directions at once, so you travel faster than 4 m a second. Work out the diagonal speed, then the time between footsteps. Is that time longer or shorter than the clip? What will `PlaySound` do when it is called on a sound that has not finished?

**6. Hard: a sound for the wall.** Play `locked` when the player walks hard into a wall. In `game_move` you know how far the player **tried** to go (`PLAYER_SPEED * dt` while a key is held) and how far they really went. Decide what "hard into a wall" means in numbers. Make sure the sound plays once per bump, not on every frame of leaning on the wall. You will need one more field in the `Game`.

**7. Game: your own envelope.** Copy `wave_plot.py` to `wave_plot2.py`. Change it so the bottom row is left out of the picture when every column is filled, and add a line that prints how many seconds of the sound are louder than half of `FULL`. Run it on all seven sounds. Which sound stays loud the longest?

---

## Review

1. What is a sample, and what does a sample rate of 44,100 Hz mean?
2. The game's sounds are 16-bit mono. How many bytes does one second of such a sound take at 44,100 Hz, and why?
3. Give one reason the game keeps its sound effects as WAV files and not MP3 files.
4. Why must `InitAudioDevice` be called before the first `LoadSound`?
5. `PlaySound` returns at once. Why does that matter for the win fanfare?
6. Why can a footstep not simply be played on every frame the player moves?
7. `STEP_STRIDE` is 1.8 and `PLAYER_SPEED` is 4.0. How long is the gap between two footsteps, and how many frames is that at 60 frames a second?
8. In `game_move`, why is the distance measured after `world_collide` and `doors_collide`, and not straight after `player_walk`?
9. `game_pickups` runs on every frame. Why does the pickup sound play only once for each piece?
10. In your own words, what does the Mixkit Free License allow, and what does it forbid, as `build_sounds.py` and `CREDITS.md` state it?

The answers are at the end of the book.

---

## Key Takeaways

1. Digital sound is a list of numbers. Each sample says where the speaker cone should be at one instant.
2. Four facts describe a sound: sample rate, bit depth, channels and length. Multiply them and you have its size in bytes.
3. A WAV file is a short header followed by the plain samples. You can read every number in one with a few lines of Python.
4. raylib's sound follows the pattern you already know from models: open the device, load once, use many times, unload, close.
5. `PlaySound` starts a sound and returns at once. Different sounds mix. Playing a sound that is already playing restarts it.
6. Tie every sound to an event, a thing that happens on one frame. Never play a sound from a state that lasts many frames.
7. Something continuous, such as walking, is turned into events with an accumulator: add up, compare with a limit, reset.
8. Measure what really happened, after collision, not what the player asked for.
9. Sound is feedback. The locked buzz tells the player "right place, not yet" when nothing on the screen changes.
10. Decide loudness when the files are made, so the code only has to say "play".
11. Everything you did not make yourself has a license. Read it, follow it, and give credit.

---

## Glossary

| Term | Definition |
| ---- | ---------- |
| **Accumulator** | A variable that adds up a little each frame until it reaches a limit. |
| **Attribution** | Naming where something came from and who made it. |
| **Audio device** | The computer's sound output, which a program must open before it can play anything. |
| **Bit depth** | How many bits store one sample. The game's sounds are 16-bit. |
| **Channel** | One stream of samples for one speaker. |
| **Clipping** | The harsh crackle when a sound is louder than the largest value a sample can hold. |
| **Compressed** | Made smaller by leaving out or re-coding detail. |
| **Decode** | To turn a compressed sound back into samples. |
| **Dictionary** | A Python table that looks values up by name. |
| **Digital sound** | Sound stored as a list of numbers. |
| **Docstring** | The description in triple quotes at the top of a Python file or function. |
| **Envelope** | The outline of how loud a sound is from its start to its end. |
| **Event** | Something that happens on one frame, such as a key going down or a piece being collected. |
| **Fanfare** | A short tune that announces something good. |
| **Feedback** | A sound or picture that tells the player what just happened. |
| **ffmpeg** | A free command-line program that converts sound and video between formats. |
| **Flag** | An `int` that is 0 or 1 and records whether something has happened. |
| **Frame (of sound)** | One sample for every channel at one instant. In a mono file, a frame is one sample. |
| **Header** | The first bytes of a file, which describe the data that follows. |
| **Hertz (Hz)** | Times per second. |
| **License** | The rules that say what you may do with something another person made. |
| **Loop** | A sound clip made to be repeated, such as several footsteps in a row. |
| **LUFS** | A unit for how loud a whole clip sounds to a person. Nearer to zero is louder. |
| **Mix** | How loud each sound is next to the others. |
| **Mono** | One channel. |
| **MP3** | A compressed sound file, about a tenth the size of a WAV. |
| **Normalise** | To raise or lower a sound's volume to reach a target loudness. |
| **PCM** | Sound stored as plain samples, with no compression. |
| **Peak** | The largest sample in a stretch of sound. |
| **Sample** | One number that says where the speaker cone should be at one instant. |
| **Sample rate** | How many samples are played each second. |
| **Sfx** | Short for sound effects. |
| **Sound** | Air being pushed and pulled very fast; also raylib's type for one loaded sound effect. |
| **Stereo** | Two channels, left and right. |
| **Stride** | The distance covered by one step. |
| **Temporary file** | A file a program needs only while it works. |
| **User agent** | The short text a program sends to a web server to say what kind of program it is. |
| **WAV** | The simplest sound file: a short header and then the samples. |
| **Wave** | The repeated swing of a sound, out and in, seen as numbers that rise and fall. |

---

Next: [Week 23a — Every Line and Every Step in LLDB](WEEK023a.md).
