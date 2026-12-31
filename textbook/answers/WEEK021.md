## Week 21

### Review answers

1. A **model** (the gold gear, in `item.glb`), a **state** (the `Item` struct: `pos` and `taken`), and a **rule** (walk within reach and it is yours, in `items_collect`).
2. Each piece has a `taken` flag that is 0 or 1. Every frame the HUD calls `items_taken`, which adds up the flags. The sum is the number collected.
3. A counter would be a second copy of a fact the flags already hold. Two copies can disagree: one forgotten `+ 1` or `- 1` and the HUD shows the wrong number. With only the flags there is one copy, so there is nothing to get out of step.
4. `PEDESTALS` in `build_level.py` says where Blender builds the stone pedestals you see. The three pedestal rows of `WORLD_BOXES` in `world.c` are the floor squares that stop the player walking through them. `ITEM_START` in `item.c` says where each gear is drawn and collected. The x and z are the same in all three.
5. 1.25 is the height of the gear's **center**. The gear reaches 0.35 m from its center to the tip of a tooth, so its lowest point is at 1.25 - 0.35 = 0.90 m. That is 0.15 m above the pedestal's top at 0.75 m.
6. The first, `if (item->taken) return 0;`, guards against collecting the same piece again on every frame the player stands near it. The second, `if (Vector3Distance(item->pos, player) > ITEM_RANGE) return 0;`, guards against collecting a piece that is out of reach.
7. E must choose **one** door, and two doors can both be in reach, so the door code has to find the nearest. A pickup needs no choice: the pieces are more than nine meters apart and the reach is 1.4 m, so at most one piece can ever be in reach. The first one found in reach is the only one.
8. It works out the gear's turn in degrees: the seconds since the window opened, times 60. The gear turns 60 degrees a second, so one full turn of 360 degrees takes 6 seconds.
9. So that the gear turns at the same speed on every Mac. A fixed angle each frame would spin the gear twice as fast at 120 frames a second as at 60. The clock runs at the same rate everywhere. It also means the spin needs no stored angle and no update code.
10. `uv_box` in `build_level.py` reads it, and returns at once for an object that carries it. So a cylinder keeps the UV layout Blender made for it, with the side unwrapped. Without the note `uv_box` would project the texture flat onto the cylinder, and the gold would be stretched into streaks round the curved side.

### Your Turn: worked solutions

**1. Easy: a longer reach.** In `item.h`:

```c
#define ITEM_RANGE 4.0f
```

The reach along the floor is the square root of (4.0 × 4.0 - 0.45 × 0.45), which is about 3.97 m. You start exactly 3 m from the first piece, which is inside that. So the piece is collected on the very first frame, before you move. The game opens with `Pieces: 1 / 3` and an empty pedestal, and you never see the first gear at all. A reach can be too generous.

**2. Easy: a faster spin.** In `game_draw_item`:

```c
                (float)GetTime() * 180.0f, (Vector3){ 1, 1, 1 }, WHITE);
```

The gear now turns 180 degrees a second, so a full turn takes 360 / 180 = 2 seconds. It is three times as fast as before.

**3. Medium: a wheel on an axle.** In `game_draw_item`:

```c
    DrawModelEx(game->item_model, item.pos, (Vector3){ 0, 0, 1 },
                (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);
```

In room A the gear now faces you the whole time and its teeth go round like the hands of a clock. It looks like a real gear at work. But the gear's flat faces still look along Z, and you enter room D walking along X. So in room D you see the gear **edge on**: a thin gold bar with teeth sliding up and down it. With the upright Y axis the gear shows its face to every side of the room in turn, so it reads as a gear wherever you come from. That is why the game turns it about Y.

**4. Medium: a bobbing gear.** Add the header under `world.h` in `game.c`:

```c
#include "world.h"

#include <math.h>
```

and change `game_draw_item`:

```c
static void game_draw_item(Game *game, Item item)
{
    Vector3 at = item.pos;
    at.y += sinf((float)GetTime() * 2.0f) * 0.1f;
    DrawModelEx(game->item_model, at, (Vector3){ 0, 1, 0 },
                (float)GetTime() * 60.0f, (Vector3){ 1, 1, 1 }, WHITE);
}
```

`sinf` swings between -1 and 1. Times 0.1, that is 0.1 m down to 0.1 m up, so the gear's center moves between 1.15 m and 1.35 m. Its lowest tooth is then between 0.80 m and 1.00 m. The pedestal's top is at 0.75 m, so the gear never touches it: at its lowest there is still 0.05 m of air. The `2.0f` sets the speed: the sine repeats every 2 × pi / 2 seconds, about 3.1 seconds for one rise and fall.

`item` is a copy of the piece, so `at` is a copy of a copy. The real `pos` in the game's array is not changed, and the pickup still measures to the steady 1.25 m. Like the spin, the bob has no state.

**5. Medium: say when you have them all.** In `game_hud_play`:

```c
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    DrawText(TextFormat("Pieces: %d / %d", have, game->item_count), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, E for doors", 20, 54, 18, GRAY);
    if (have == game->item_count) DrawText("All pieces found!", 20, 80, 24, GREEN);
}
```

Four lines, well inside the limit. The test compares `have` with `game->item_count`, not with a typed `3`, so it stays right if you add a fourth piece.

**6. Hard: how far to the next one?** In `item.h`, above the `#endif`:

```c
/**
 * @brief Measure how far the player is from the nearest uncollected piece.
 * @param items The pieces.
 * @param count How many pieces there are.
 * @param player The player position.
 * @return The distance in meters, or -1 if every piece is taken.
 */
float items_nearest(Item items[], int count, Vector3 player);
```

In `item.c`:

```c
/**
 * @brief Keep the smaller of the best distance so far and one piece's distance.
 * @param item The piece to weigh.
 * @param player The player position.
 * @param best The nearest distance so far, or -1 if there is none yet.
 * @return The new nearest distance.
 */
static float item_nearer(Item item, Vector3 player, float best)
{
    if (item.taken) return best;
    float d = Vector3Distance(item.pos, player);
    if (best < 0.0f || d < best) return d;
    return best;
}

float items_nearest(Item items[], int count, Vector3 player)
{
    float best = -1.0f;
    for (int i = 0; i < count; i++) {
        best = item_nearer(items[i], player, best);
    }
    return best;
}
```

In `game_hud_play`, two more lines:

```c
    float gap = items_nearest(game->items, game->item_count, game->player.position);
    if (gap >= 0.0f) DrawText(TextFormat("Nearest piece: %.1f m", gap), 20, 80, 18, RAYWHITE);
```

This is the nearest search from `door_nearest` with two changes. It keeps a **distance**, not an index, because the HUD wants the distance. And `best` starts at -1, meaning "none yet", so there is no limit on how far away a piece may be. The helper skips taken pieces with a guard, just as `item_grab` does. At the start of the game the line reads `Nearest piece: 3.0 m`. When all three are taken, `items_nearest` returns -1 and the line is not drawn.

**7. Game: a ring and turned teeth.** In your copy, `clay_teeth` becomes:

```python
    for i in range(8):
        a = i / 8.0 * math.tau
        tooth = bl.add_box(f"Tooth{i}", (0.3 * math.cos(a), 0.3 * math.sin(a), 0.0), (0.1, 0.1, 0.12), material)
        tooth.rotation_euler = (0.0, 0.0, a)
```

`add_box` returns the new object, and `rotation_euler = (0.0, 0.0, a)` turns it about Z by its own angle on the circle. The teeth at 0, 90, 180 and 270 degrees look as they did, because a square turned a quarter turn is the same square. The four corner teeth are now turned 45 degrees and point straight out from the hub.

In `build_clay_gear`, after the hub is added:

```python
    ring = bp.add_ring("GearRing", (0.0, 0.0, -0.05), 0.17, 0.02, gold)
    ring.rotation_euler = (0.0, 0.0, 0.0)
```

`add_ring` turns every ring a quarter turn about X to lay it flat. Setting the rotation back to zero undoes that, so the ring's axis is along Z again, the same as the gear's. Its center is at Z = -0.05, which is the rim's front face, so half of the tube is sunk into the rim and half stands out as a raised bead round the hub. In the figure you see a gear whose eight teeth all point outward, with a thin raised ring between the hub and the teeth.
