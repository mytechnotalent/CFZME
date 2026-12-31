## Week 14

### Review answers

1. The **shell** is the level with nothing in it: the bare structure. This one is made of **slabs** (one floor, one ceiling), **walls** (15 boxes, of which 4 are **lintels** over the doorways) and **casings** (16 boxes: two posts, a header and a sill for each of four doorways). 2 + 15 + 16 = 33 boxes.
2. `PITCH` is the distance from one room's center to the next: 12.5 m. It is `CELL + WALL_T`, one room plus one wall. Because it is worked out and not typed, changing the size of a room or the thickness of a wall moves every room and every doorway by itself, and the number cannot be right in one place and wrong in another.
3. A computer stores numbers in binary, so it holds halves, quarters and eighths **exactly**. Pieces of the level are placed by sums (a center plus 1.25, a center minus 1.25), and two pieces only meet with no crack if the sums give the very same number. With tenths they may not: `0.1 + 0.2` gives `0.30000000000000004`, which is not equal to `0.3`.
4. The center is `(low + high) / 2` and the size is `high - low`.
5. After the sort the list reads along the wall: the wall's start, then for each doorway where its gap begins and where it ends, then the wall's end. So the stretch from number 0 to number 1 is solid (start of wall to first gap), 1 to 2 is a gap, 2 to 3 is solid, 3 to 4 is a gap, and 4 to 5 is solid. Taking the pairs that start at an even index gives the solid parts and skips the gaps.
6. One slab has no **seam** anywhere, so there is no join to walk across in a doorway. It already lies under every wall and every doorway, so no extra little floors are needed there. And it has one top face at y = 0, so there are no separate floors to keep at the same height.
7. A **lintel** is the piece of wall that carries on above a doorway, from 3 m up to 4 m. The line `pieces += [((d - DOOR_W / 2.0, d + DOOR_W / 2.0), (DOOR_H, WALL_H)) for d in doors]` makes one for each doorway.
8. The first call, with 1.25 (half of `DOOR_W`), gives the wall boxes you **see**: it leaves the full rough opening. The second, with 1.125 (`clear`, half the clear opening), gives the rectangles for **collision**: each reaches 0.125 m further into the doorway, to the inside face of the casing post that will stand there.
9. `CASE_LAP` stops the post's inside face lying in the same plane as the wall's cut edge: the post reaches 0.125 m into the opening, so the cut edge is buried inside it. `CASE_PROUD` stops the post's front lying in the same plane as the wall's face: the casing stands 0.125 m out from the wall on both sides.
10. The viewer has no lights. Every face of one material is the same flat grey all over, so the corner where two walls meet would be invisible. The black lines along the edges of every triangle show where each box begins and ends.

### Your Turn: worked solutions

**1. Easy: spans on paper.**

```
edges = [a, b]              [-6.0, 6.0]
after the doorway at 0      [-6.0, 6.0, -1.25, 1.25]
after edges.sort()          [-6.0, -1.25, 1.25, 6.0]
```

The pairs 0-1 and 2-3 are the spans. The real function agrees:

```
>>> bl.spans(-6.0, 6.0, (0.0,), 1.25)
[(-6.0, -1.25), (1.25, 6.0)]
```

`InnerHL` runs along X, so the span is the x pair and `fixed`, (-6.5, -6), is the z pair. The lintel is from 3 to 4 in height. Its low corner is (-1.25, 3, -6.5) and its high corner is (1.25, 4, -6).

**2. Easy: read your feet.** Doorway 3 is centered at (12.5, -6.25), so in the middle of the opening the HUD reads `x 12.50   z -6.25`. It is hard to stand on the exact spot; anything within a few hundredths is fine. You are standing inside the thickness of the wall: z runs from -6.5 to -6 there.

**3. Easy: count the boxes.**

```python
    bl.wall("Far", (-h - t, -h), (-h - t, h + t), True, mat, (0.0,))
```

The room had 7 boxes: 1 floor, `Near`, `Far`, `Left`, and 3 for `Right`. `Far` now becomes 3 boxes (two tall pieces and a lintel) in place of 1, so the room has 9. Figure 2 should now show a second doorway, in the middle of the far wall.

**4. Medium: wider doorways.**

```python
def main() -> None:
    bl.DOOR_W = 3.5
    OUT.mkdir(parents=True, exist_ok=True)
```

Half the door width is now 1.75. A wall from z = -6 to z = 6 with a doorway at 0 has tall pieces from -6 to -1.75 and from 1.75 to 6, and a lintel from -1.75 to 1.75. The real `wall` gives exactly that, and the collision spans move with it:

```
('W0', (6.0, 0.0, -6.0), (6.5, 4.0, -1.75))
('W1', (6.0, 0.0, 1.75), (6.5, 4.0, 6.0))
('W2', (6.0, 3.0, -1.75), (6.5, 4.0, 1.75))
('W', 6.0, -6.0, 6.5, -1.625)
('W', 6.0, 1.625, 6.5, 6.0)
```

You did not have to change `casing` because it never holds the number 2.5. It works `inner` out from `DOOR_W` each time it runs, so the posts moved out to 1.625 by themselves. That is the reward for naming a size once.

**5. Medium: which room am I in?** In `game.c`, above `game_hud`:

```c
/**
 * @brief Name the room a point on the floor is in.
 * @param p The point to test.
 * @return The room's name as a string.
 */
static const char *game_room(Vector3 p)
{
    if (p.x < 6.25f && p.z > -6.25f) return "Room A";
    if (p.x < 6.25f) return "Room B";
    if (p.z > -6.25f) return "Room D";
    return "Room C";
}
```

And one more line at the end of `game_hud`:

```c
    DrawText(game_room(p), 20, 68, 18, GRAY);
```

The first test catches room A: left of the upright inner wall and on the near side of the other one. If that fails but x is still less than 6.25, it must be room B. Otherwise the player is on the right, and z decides between D and C. The helper has four lines and `game_hud` now has four, so both are well inside the eight-line rule. The name changes as you cross the middle of a doorway.

**6. Hard: break `spans`.**

```
edges = [a, b]              [0.0, 10.0]
after the doorway at 9.5    [0.0, 10.0, 8.5, 10.5]
after edges.sort()          [0.0, 8.5, 10.0, 10.5]
```

```
>>> bl.spans(0.0, 10.0, (9.5,), 1.0)
[(0.0, 8.5), (10.0, 10.5)]
```

The first pair is right: solid from 0 to 8.5. The second is wrong. The gap should run from 8.5 to 10.5, but the wall ends at 10, so the wall's own end landed in the **middle** of the sorted list. The pairing then reads 10 to 10.5 as solid: half a meter of wall hanging in the air beyond the end of the wall, with the real doorway only 1.5 m wide beside it.

A check at the top of `spans` that every gap lies inside the wall would catch it:

```python
    assert all(a <= g - half and g + half <= b for g in gaps)
```

It does not catch two gaps that overlap each other; that needs a second check.

**7. Game: case your own doorway.** From the four boxes printed in Part 7, with center = (low + high) / 2 and size = high - low:

| Object | Location X, Y, Z | Dimensions X, Y, Z |
| ------ | ---------------- | ------------------ |
| `Case0PostL` | 6.25, 1.625, -1.3125 | 0.75, 3.25, 0.375 |
| `Case0PostR` | 6.25, 1.625, 1.3125 | 0.75, 3.25, 0.375 |
| `Case0Head` | 6.25, 3.0625, 0 | 0.75, 0.375, 2.25 |
| `Case0Sill` | 6.25, 0.03125, 0 | 0.75, 0.0625, 2.25 |

Add each as a cube, type the Location and Dimensions, and apply the scale. Make `PostR` from `PostL` with **Shift+D** and one changed sign. In the viewer the frame stands out from both faces of your wall, and the cut edges of `Right0` and `Right1` can no longer be seen.
