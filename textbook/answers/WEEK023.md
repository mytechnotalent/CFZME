## Week 23

### Review answers

1. A **sample** is one number that says where the speaker cone should be at one instant: zero is at rest, positive is pushed out, negative is pulled in. A sample rate of 44,100 Hz means 44,100 of those numbers are played every second.
2. 88,200 bytes. There are 44,100 samples in a second, each sample is 16 bits, which is 2 bytes, and mono means one channel: 44,100 × 2 × 1 = 88,200.
3. Any one of these. The effects are short, so compressing them saves very little: all seven together are under one megabyte. A WAV holds the plain samples, so there is nothing to decode before playing. And a WAV is simple enough that you can read and check every number in it with a few lines of Python.
4. raylib prepares each sound for the device as it loads it: it converts the file's 16-bit mono samples to the device's own format (32-bit float, stereo). That cannot be done until the device is open. It is the same rule as opening the window before loading a texture.
5. The fanfare is 2.5 seconds long. If `PlaySound` waited for it to finish, the game would freeze for 2.5 seconds, with no frames drawn, before `YOU WIN` could appear. Because it returns at once, the next frames are drawn normally while the sound plays on.
6. Walking goes on for many frames. Calling `PlaySound` on a sound that is already playing restarts it from its beginning. Sixty restarts a second would be a buzz of the first sixtieth of a second of the clip, not a footstep.
7. 1.8 m ÷ 4.0 m/s = 0.45 seconds. At 60 frames a second that is 0.45 × 60 = 27 frames.
8. Because the collision code can move the player back. If you hold W against a wall, `player_walk` moves you into the wall and `world_collide` pushes you out again, and you end the frame where you began. Measured after the collisions, the distance is 0 and there are no footsteps. Measured straight after `player_walk`, the game would count distance you never traveled, and you would hear steps while standing against the wall.
9. `items_collect` returns 1 only on the frame a piece is collected, and on that same call it marks the piece `taken`. On every later frame the piece is skipped and the answer is 0, so the `if` is false and `PlaySound` is not reached.
10. As those two files state it: you may use the sounds for free in commercial and non-commercial projects, and you do not have to give attribution. You may not resell or redistribute the sounds on a stand-alone basis, which means by themselves, such as in a sound pack. Bundled inside a larger work such as this game, they are allowed.

### Your Turn: worked solutions

**1. Easy: shorter strides.** In `game.c`:

```c
#define STEP_STRIDE 0.9f
```

4.0 ÷ 0.9 is about 4.4 footsteps a second, and the time between them is 0.9 ÷ 4.0 = 0.225 seconds, which is 13.5 frames. That is **shorter** than the 0.35-second clip. So every `PlaySound` arrives while the last footstep is still playing and restarts it. You never hear the end of a step, and the walk sounds hurried and chopped. The stride and the length of the clip have to be chosen together.

**2. Easy: read the door.** `python3 wave_plot.py door` begins:

```
door.wav: 55831 samples at 44100 Hz = 1.266 s
loudest sample: 22289 of 32767
```

`afinfo` reports `audio packets: 55831` and `audio data file offset: 78`. So 55,831 × 2 = 111,662 bytes of samples, plus a 78-byte header, is 111,740 bytes. That is the size `ls -l` prints for `door.wav`.

**3. Medium: a silent mode.** The call must come **after** `InitAudioDevice`, because there is no device to turn down before that. But `sfx_load` already has eight lines: one to open the device and seven to load. A ninth line would break the rule. So the line goes in the caller, `game_start` in `game.c`, right after the sounds are loaded:

```c
void game_start(Game *game)
{
    game_open_window();
    world_load();
    sfx_load(&game->sfx);
    SetMasterVolume(0.3f);
    game_make_models(game);
    game_reset(game);
}
```

That is six lines, and `sfx.c` stays exactly as it is in `engine`. The master volume turns down everything raylib plays, so one line quietens all seven sounds.

**4. Medium: steps that are not all the same.** In `game_footsteps`:

```c
static void game_footsteps(Game *game, float moved)
{
    game->step_walked += moved;
    if (game->step_walked < STEP_STRIDE) return;
    game->step_walked = 0.0f;
    SetSoundPitch(game->sfx.step, (float)GetRandomValue(90, 110) / 100.0f);
    PlaySound(game->sfx.step);
}
```

`GetRandomValue(90, 110)` gives a whole number from 90 to 110. The cast to `float` and the division by `100.0f` turn it into 0.90 to 1.10. Without the cast, `95 / 100` would be integer division and give 0. A higher pitch also plays the clip a little faster, and a lower one a little slower, so each step differs slightly in length too.

**5. Medium: diagonal walking.** `player_walk` moves you 4 m/s forward **and** 4 m/s to the right. The two are at a right angle, so the speed along the diagonal is the square root of (4 × 4 + 4 × 4), which is about 5.66 m/s. The time between footsteps is then 1.8 ÷ 5.66 = 0.318 seconds. That is a little **shorter** than the 0.35-second clip, so each `PlaySound` is called on a sound that has not quite finished. raylib restarts the sound from its beginning, and the quiet tail of every step is cut off. You hear faster steps, which suits moving faster. (Many games make the diagonal speed the same as the straight speed. That is a change to `player_walk`, not to the sound code.)

**6. Hard: a sound for the wall.** One way. "Hard into a wall" here means: the player tried to move, and really moved less than a quarter of that distance. A new field remembers whether the player was already pressed against something on the last frame, so the sound plays once per bump.

In `game.h`, one more field in the `Game`:

```c
    int bumped;            // One while the player is pressed against a wall.
```

In `game.c`, `game_reset_state` gives it a starting value:

```c
    game->bumped = 0;
```

Two new helpers go above `game_move`:

```c
/**
 * @brief Buzz once when the player walks hard into something solid.
 * @param game The game whose bump flag and sound to use.
 * @param tried How far the player tried to move this frame, in meters.
 * @param moved How far the player really moved this frame, in meters.
 * @return Nothing.
 */
static void game_bump(Game *game, float tried, float moved)
{
    int hit = tried > 0.0f && moved < tried * 0.25f;
    if (hit && !game->bumped) PlaySound(game->sfx.locked);
    game->bumped = hit;
}

/**
 * @brief Measure the frame's real movement and play the sounds it calls for.
 * @param game The game to play sounds in.
 * @param was Where the player stood before moving.
 * @param want Where the player would stand if nothing were solid.
 * @return Nothing.
 */
static void game_moved(Game *game, Vector3 was, Vector3 want)
{
    float moved = Vector3Distance(was, game->player.position);
    game_footsteps(game, moved);
    game_bump(game, Vector3Distance(was, want), moved);
}
```

And `game_move` remembers one more position, taken after the walk and before the collisions:

```c
static void game_move(Game *game, float dt)
{
    Vector3 was = game->player.position;
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
    Vector3 want = game->player.position;
    world_collide(&game->player.position, PLAYER_RADIUS);
    doors_collide(game->doors, game->door_count, &game->player.position, PLAYER_RADIUS);
    doors_update(game->doors, game->door_count, dt);
    game_moved(game, was, want);
}
```

`was` to `want` is how far the player **tried** to go. `was` to the final position is how far they **went**. `game_move` is now exactly eight lines, which is why the two measurements moved into `game_moved`. The line `game->bumped = hit;` is what makes this an event: while you keep leaning on the wall, `hit` stays 1, `bumped` is already 1, and the sound is not played again. Step back and `bumped` returns to 0, ready for the next bump. Sliding along a wall at a slant still moves you most of the distance you tried, so it does not count as a bump. This code compiles cleanly with the week's flags; play it and tune the `0.25f` by ear.

**7. Game: your own envelope.** In `wave_plot2.py`, `draw` skips a row whose every column is filled, and a new function counts the loud samples:

```python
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
        if "#" in marks and " " not in marks:
            continue
        lines.append(f"{round(FULL * row / rows):6d} |{marks}|")
    return lines


def loud_seconds(data: list[int], rate: int) -> float:
    """Work out how long a sound is louder than half of full strength.

    Args:
        data: The samples to scan.
        rate: The sample rate, in hertz.

    Returns:
        The seconds of samples whose size is more than half of FULL.
    """
    return sum(1 for s in data if abs(s) > FULL // 2) / rate
```

and `report` prints one more line after the loudest sample:

```python
    print(f"louder than half: {loud_seconds(data, rate):.3f} s")
```

Run on all seven sounds, the new line reads:

| Sound | Louder than half |
| ----- | ---------------- |
| `step` | 0.003 s |
| `door` | 0.002 s |
| `pickup` | 0.000 s |
| `locked` | 0.002 s |
| `win` | 0.012 s |
| `shotgun` | 0.000 s |
| `explosion` | 0.020 s |

The explosion stays loud the longest, and it is also the clip with the loudest target (-14 LUFS) in `build_sounds.py`. But look how small every number is. Even in a loud sound, almost all the samples are small, because a wave spends most of its time swinging **through** the middle, and only its crests reach high. That is why the envelope plot uses the **peak** of each slice and not every sample. Loudness to the ear is about the crests and how often they come, not about how many samples are large.
