## Week 28

### Review answers

1. An **effect** is something shown or played for a moment only so you can tell that a thing happened. It changes no rule of the game: you cannot bump into it and it cannot hurt you. A door blocks you and a drone chases you, so they need collision and lasting state. A blast needs a position and a countdown.
2. They are worked out from `life` each time the blast is drawn. `p = 1.0f - life / BLAST_LIFE` is the progress from 0 to 1. The radius is `0.35f + p * 1.0f`, and the alpha is `1.0f - p`. Nothing but `pos` and `life` is stored.
3. An **object pool** is a fixed array of ready-made slots that are borrowed, used and reused, in place of asking for new memory. The code clears it (`blasts_init`), borrows a slot (`blast_spawn`), ages the slots (`blasts_update`) and draws them (`blasts_draw`). A slot returns itself by running out of life.
4. Any two of these. The time `malloc` takes is not fixed, so now and then a frame can stutter. It can fail, and the code must cope. Every block must be handed back with `free`, and a forgotten one is a memory leak. A pointer can be used after its block has been freed, which reads garbage or crashes.
5. Its `life` is zero or less. The same field is the countdown and the "busy" flag. Every function in `effects.c` uses the one test `life > 0.0f`.
6. The loop skips all eight slots with `continue`, runs out, and the function returns having written nothing. The new blast is silently dropped. No old blast is replaced, nothing crashes and nothing is printed. The drone is still destroyed and the boom still plays, because both happen outside `blast_spawn`.
7. `life / BLAST_LIFE` = 0.11 / 0.55 = 0.2, so `p` = 1 - 0.2 = **0.8**. The radius is 0.35 + 0.8 × 1.0 = **1.15 m**. The alpha is 1 - 0.8 = **0.2**, which `Fade` stores as 51 out of 255.
8. result = new color × alpha + old color × (1 - alpha), worked out for red, green and blue. With alpha 0 the result is the old color: the new thing is invisible. With alpha 1 the result is the new color: the old one is covered.
9. For two reasons that work together. Blending mixes the new color with whatever is **already** at the pixel, so the solid things must be there first. And the depth buffer does not know about alpha: a see-through thing drawn early writes its distance down, and anything farther away that is drawn later fails the depth test. You would get the fire blended with the empty background and nothing behind it, as in Figure 6.
10. You would see one flat orange disc and no core. The shell would be drawn first and, being bigger, its near side is closer to your eye than any part of the core. It writes that distance into the depth buffer, see-through or not. Every pixel of the core is then farther away and fails the depth test. Drawing the farther sphere first avoids this.

### Your Turn: worked solutions

**1. Easy: a longer burn.** In `effects.h`:

```c
#define BLAST_LIFE 2.0f
```

The fire reaches the **same** size: 1.35 m. The radius depends on `p`, and `p` still runs from 0 to 1, because `blast_draw` divides by the same `BLAST_LIFE` that `blast_spawn` sets. Only the speed changes. The radius now gains 1.0 m in 2.0 s, which is 0.5 m a second, where before it gained 1.0 m in 0.55 s, about 1.8 m a second. The fade is slower by the same amount. There is one more change: the gun still cools down in 0.55 s, so now you can destroy a second drone while the first fire is still burning. For the first time, slot 1 of the pool is used.

**2. Easy: a bigger bang.** In `blast_draw`:

```c
    float r = 0.35f + p * 3.0f;
```

At the end of its life `p` is 1, so the radius is 0.35 + 3.0 = 3.35 m. That is a ball 6.7 m across in a room 12 m wide and 4 m high. From close up you are inside it before it has finished growing. The start is unchanged: at `p` = 0 the radius is still 0.35 m.

**3. Medium: a brighter core.**

```c
static void blast_draw(const Blast *blast)
{
    float p = 1.0f - blast->life / BLAST_LIFE;  // 0 at birth, 1 at the end
    float r = 0.35f + p * 1.0f;
    DrawSphere(blast->pos, r * 0.6f, Fade((Color){ 255, 230, 120, 255 }, 1.0f - p));
    DrawSphere(blast->pos, r, Fade((Color){ 255, 140, 30, 255 }, (1.0f - p) * 0.5f));
}
```

On frame 0 `p` is 0, so the core is solid: (255, 230, 120). The shell's alpha is 0.5, which `Fade` stores as 127, or 0.498. Red: 255 × 0.498 + 255 × 0.502 = 255. Green: 140 × 0.498 + 230 × 0.502 = 185. Blue: 30 × 0.498 + 120 × 0.502 = 75. The middle is (255, 185, 75), a golden yellow, inside an orange ring that you can already see through. Before the change the fire started as a solid orange ball.

**4. Medium: count the fires.** In `effects.h`:

```c
/**
 * @brief Count how many blasts are burning.
 * @param blasts The blast pool.
 * @return The number of slots with life left.
 */
int blasts_burning(const Blast blasts[]);
```

In `effects.c`:

```c
int blasts_burning(const Blast blasts[])
{
    int n = 0;
    for (int i = 0; i < BLAST_MAX; i++) {
        if (blasts[i].life > 0.0f) n++;
    }
    return n;
}
```

In `game.c`:

```c
static void game_hud_play(Game *game)
{
    int have = items_taken(game->items, game->item_count);
    int left = drones_alive(game->drones, game->drone_count);
    int fire = blasts_burning(game->blasts);
    DrawText(TextFormat("Pieces: %d / %d   Drones: %d   Fire: %d", have, game->item_count, left, fire), 20, 20, 24, RAYWHITE);
    DrawText("Mouse aim, WASD move, click to shoot, E for doors/exit", 20, 54, 18, GRAY);
}
```

The largest number is **1**. A blast is spawned only by a shot. The shot sets `cooldown` to 0.55 and the blast's `life` to 0.55 on the same frame, and both lose the same `dt` every frame after that. So the gun becomes ready on the very frame the fire runs out, and the next blast goes into the same slot 0.

**5. Medium: fill the pool.** In `weapon.h` and `effects.h`:

```c
#define WEAPON_COOLDOWN 0.1f
```

```c
#define BLAST_LIFE 3.0f
```

Now the gun is ready ten times a second and each fire lasts three seconds, so `Fire:` climbs by one with every drone you destroy while the earlier fires are still burning. With `BLAST_MAX` set to `2`, the first two kills light two fires. The third kill finds both slots busy. `blast_spawn` drops the blast, so there is **no third fire**: the drone just vanishes, as it did in Week 27. The **third boom still plays**, because `PlaySound` is in `game_kill_drone`, not in `blast_spawn`, and it does not know or care that the pool was full. Changing `BLAST_MAX` also changes the size of the array in `Game`, because the field is `Blast blasts[BLAST_MAX]`.

**6. Hard: ease the growth.**

```c
static void blast_draw(const Blast *blast)
{
    float p = 1.0f - blast->life / BLAST_LIFE;  // 0 at birth, 1 at the end
    float e = 1.0f - (1.0f - p) * (1.0f - p);
    float r = 0.35f + e * 1.0f;
    DrawSphere(blast->pos, r * 0.6f, Fade((Color){ 255, 230, 120, 255 }, 1.0f - p));
    DrawSphere(blast->pos, r, Fade((Color){ 255, 140, 30, 255 }, 1.0f - p));
}
```

| `p` | `1 - p` | `(1 - p)` squared | `e` | Radius (m) | Linear radius (m) |
| --- | ------- | ----------------- | --- | ---------- | ----------------- |
| 0 | 1 | 1 | 0 | 0.35 | 0.35 |
| 0.25 | 0.75 | 0.5625 | 0.4375 | 0.7875 | 0.60 |
| 0.5 | 0.5 | 0.25 | 0.75 | 1.10 | 0.85 |
| 0.75 | 0.25 | 0.0625 | 0.9375 | 1.2875 | 1.10 |
| 1 | 0 | 0 | 1 | 1.35 | 1.35 |

The start and the end are the same as before. In between, the eased radius is always ahead. It covers three quarters of its growth in the first half of the life, and only the last quarter in the second half. The fire bursts out and then hangs. The alpha still uses the plain `p`, so the fade stays steady.

**7. Game: a puff on a miss.** A new helper keeps `game_fire` inside eight lines:

```c
/**
 * @brief Light a small blast a short way along the aim, for a shot that missed.
 * @param game The game to light the blast in.
 * @param aim The unit direction of the shot.
 * @return Nothing.
 */
static void game_puff(Game *game, Vector3 aim)
{
    Vector3 at = Vector3Add(game->player.position, Vector3Scale(aim, 3.0f));
    blast_spawn(game->blasts, at);
}
```

It goes above `game_fire`, which gains one line:

```c
static void game_fire(Game *game)
{
    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT) || !weapon_ready(&game->weapon)) return;
    weapon_shoot(&game->weapon);
    PlaySound(game->sfx.shotgun);
    Vector3 aim = player_forward(&game->player);
    int hit = drones_shoot(game->drones, game->drone_count, game->doors, game->door_count,
                           game->player.position, aim);
    if (hit >= 0) game_kill_drone(game, hit);
    if (hit < 0) game_puff(game, aim);
}
```

`aim` has a length of one, so `Vector3Scale(aim, 3.0f)` is an arrow 3 m long, and adding it to the eye position gives a point 3 m in front of you. The puff needs no boom: nothing was destroyed, and the shot has already made its own sound. Notice that the pool did not have to change at all. It stores and draws fire, and does not care who asked for it. The puff is the same size as a drone's blast; to make it smaller you would add a size to the `Blast` struct, which is a good next step.
