## Week 15

### Review answers

1. **Base**, from 0.0 m. **Wainscot**, from 0.25 m. **Rail**, from 1.0 m. **Crown**, from 3.75 m (it ends at 4.0, the top of the wall).
2. **Proud** means standing out past the face of something else. The crown stands proudest: 1/8 m (0.125) out from the wall face. The base and rail stand 1/16 m and the wainscot 1/32 m.
3. It decides whether the moulding must stop at doorways. If the moulding starts below `DOOR_H` (3.0 m) it gets the doorways on its side from `side_doors`, and `spans` cuts a gap at each. If it starts at 3.0 m or above it gets `()`, no doorways, and runs in one piece. The **crown** starts at 3.75 m, so it alone runs straight across.
4. The **indent**. The pilaster line is inside both `for sx` and `for sz`, so it runs 2 × 2 = 4 times. The beam line is indented one step less: it is inside `for sx` only, so it runs twice.
5. A **depth buffer** is one number for each pixel of the screen: the distance of the nearest thing drawn at that pixel so far. For each pixel of each new triangle it answers "is this nearer than what is already there?" If yes, the pixel is painted and the number is replaced. If no, the new colour is thrown away.
6. They must lie in the **same plane**, look the **same way**, and **share an area** (overlap by more than an edge).
7. The two faces look **opposite** ways: the big crate's top looks up and the small crate's bottom looks down. They are pressed face to face, and neither can ever be seen. Z-fighting needs two faces that look the same way.
8. `covered` looks for **one other box** whose opposite face sits in the same plane, pressed against the two fighting faces, and which is big enough to cover the whole shared rectangle. The **ceiling** excuses the tops of the beams and crowns (and of the lamps and their rims): its low face is at y = 4.0 and it spans the whole level.
9. Because every size in the level is a **binary fraction**, which a float stores exactly. Two faces meant to be at 3.75 are both stored as exactly 3.75, so `==` is true. With sizes such as 0.1 the stored values could differ in the last digit and `==` would miss the fight.
10. `BOXES` holds every box you can **see**: a name, a low corner and a high corner, in 3D. `SOLIDS` holds every floor rectangle you can **bump into**: a name and four numbers, with no height. A crown moulding (or a beam, or a lamp) is in `BOXES` only. The exit pillar is in `SOLIDS` only: it is a prop built in a later week, but its footprint is recorded now.

### Your Turn: worked solutions

**1. Easy: find the fight.** Your numbers will differ. The two places used for the figures of the chapter were x = 0.75, z = 3.00 looking straight at the crates (clean: the grey crate wins the whole strip) and x = 2.50, z = 2.30 looking down and across (broken: blocks of orange show through the grey on the front face). The lesson is that both views are of the same file.

**2. Easy: red crates.**

```python
    "crate": (0.80, 0.10, 0.10),
```

Every crate turns red, in all four rooms. The line is in `build_furniture`:

```python
                crate_stack(f"R{r}Crate{sx}{sz}", cx + sx * 4.5, cz + sz * 4.5, mat["crate"])
```

All sixteen stacks are given `mat["crate"]`, the one material stored under that key. Sixteen stacks share one material, so one colour changes them all.

**3. Medium: a plaque.** In `main`:

```python
    build_stage(4, mat)
    bl.slab("Plaque", (-1.0, 1.0), (1.5, 2.5), (5.875, 6.0), mat["trim"])
    bl.check_coplanar()
```

The check prints:

```
coplanar check: 195 boxes, 0 visible coplanar pairs
```

No fight. The plaque's back face is at z = 6.0 and so is the wall's face, but the plaque's back is a **high** Z face (it looks toward +Z, into the wall) and the wall's face is a **low** Z face (it looks toward -Z, into the room). They look opposite ways. They are pressed face to face, like the small crate on the big one. The plaque's front, at z = 5.875, shares its plane with the crown's front, but the plaque is between y = 1.5 and 2.5 and the crown between 3.75 and 4.0, so they share no area.

**4. Medium: a shelf.** With the shelf from y = 1.0 to 1.125 the check prints:

```
coplanar check: 195 boxes, 2 visible coplanar pairs
```

and stops with:

```
Z-FIGHT: R0RailN0 / Shelf axis 1 at 1.125; R0RailN0 / Shelf axis 1 at 1.0
```

The shelf fights the **rail** of room A's north wall, twice: their tops are both at y = 1.125 and their bottoms both at y = 1.0 (axis 1 is Y). The rail fills z from 5.9375 to 6.0 and the shelf fills z from 5.75 to 6.0, so in that last sixteenth of a meter both boxes have a top and a bottom in the same planes. To fix it, lift the shelf so it sits on the rail:

```python
    bl.slab("Shelf", (-1.0, 1.0), (1.125, 1.1875), (5.75, 6.0), mat["trim"])
```

Now the shelf's bottom (looking down) rests on the rail's top (looking up): opposite ways. The check prints `195 boxes, 0 visible coplanar pairs`.

**5. Hard: a third beam.** With the beam from y = 3.75 to 4.0:

```
coplanar check: 195 boxes, 2 visible coplanar pairs
Z-FIGHT: R0CrownN0 / R0BeamMine axis 1 at 3.75; R0CrownS0 / R0BeamMine axis 1 at 3.75
```

Two pairs: the beam's underside against the underside of the crown at each end of the room, north and south, both at y = 3.75. The beam's top is also in the crown's top plane, at y = 4.0, but the ceiling covers that. The engine's beams hang lower than the crown, so do the same:

```python
    bl.slab("R0BeamMine", (1.375, 1.625), (3.625, 4.0), (-6.0, 6.0), mat["trim"])
```

The beam now passes through the crown and comes out below it. The check prints `195 boxes, 0 visible coplanar pairs`.

**6. Hard: equal prouds.** The check prints:

```
coplanar check: 194 boxes, 0 visible coplanar pairs
```

Still no fight, which surprises most people. Apply the three tests to the base and the wainscot. Same plane: yes, both fronts are now 0.0625 m out. Same way: yes, both look into the room. Shared area: **no**. The base's front runs from y = 0 to 0.25 and the wainscot's from y = 0.25 to 1.0. They meet along a line and share no area, so `overlap` returns `None`. Two faces side by side in one plane make one flat surface, and that is not a fight. So the different prouds are not there to stop z-fighting. They are there for the look: with equal prouds the base, panel and rail are one flat band, with no ledges.

**7. Game: one more stack.** With `bl.crate_stack("Mine", 12.5, -3.0, mat["crate"])` the check prints `196 boxes, 0 visible coplanar pairs`, and the table gains one row at the very **end**, after the exit pillar, because your call came after `build_furniture`:

```
    { 12.0f, -3.5f, 13.0f, -2.5f },  // crate
```

That is the big crate's footprint: 12.5 ± 0.5 on X and -3.0 ± 0.5 on Z. Moved to `(5.125, 5.125)`, your stack overlaps the stack the engine already put at (4.5, 4.5), and the check stops:

```
coplanar check: 196 boxes, 1 visible coplanar pairs
Z-FIGHT: R0Crate1.01.0Big / MineBig axis 1 at 1.0
```

The two big crates both have their tops at y = 1.0 and they overlap from 4.625 to 5.0 on X and on Z. Their bottoms overlap too, but the floor covers those. The two small crates do not overlap at all (4.25 to 4.75 against 4.875 to 5.375), so they are not in the message.
