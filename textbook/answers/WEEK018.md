## Week 18

### Review answers

1. A position (`POSITION`), a normal (`NORMAL`), the tiling UVs (`TEXCOORD_0`), the lightmap UVs (`TEXCOORD_1`) and a tangent (`TANGENT`). In the vertex shader they are `vertexPosition`, `vertexNormal`, `vertexTexCoord`, `vertexTexCoord2` and `vertexTangent`.
2. The vertex shader runs once for every vertex. Its one required job is to write `gl_Position`: where the vertex lands on the screen. The fragment shader runs once for every pixel a triangle covers. Its one required job is to write the pixel's colour, here `finalColor`.
3. A varying is a value the vertex shader writes to an `out` variable and the fragment shader reads from an `in` variable of the same name. Between the two, the GPU interpolates it: each pixel receives a blend of the three corner values, weighted by how close the pixel is to each corner.
4. A uniform is a shader value set from the C program. It is the same for every vertex and every pixel of one draw. `world.c` sets `lightPos` and `lightColor` (once, in `world_light`), `viewPos` (every frame, in `world_set_view`) and `baked` (twice a frame, in `world_set_baked`). raylib itself sets `mvp`, `matModel`, `matNormal` and `colDiffuse`.
5. Pictures are stored on the bent sRGB scale, but adding and multiplying light is only correct on the straight, linear scale. The power 2.2 decodes a picture to linear on the way in. The power 1/2.2 encodes the answer back to sRGB for the screen on the way out.
6. It tells you how squarely the lamp's light lands on the surface: 1 when the lamp is straight along the normal, 0 when the light skims the surface, negative when the lamp is behind it. `max(..., 0.0)` turns the negative values into zero, so a lamp behind a surface adds no light instead of taking light away.
7. Week 17 divided the baked light by `LIGHT_RANGE` (4.0) so values up to 4.0 would fit in a PNG that holds only 0 to 1. The shader multiplies by the same number to get the real light back. It must always match `LIGHT_RANGE` in `build_level.py`.
8. The baked path reads light that Blender worked out ahead of time from the lightmap. It has soft shadows and bounced light and costs one texture read, but it only suits things that never move: the level. The dynamic path works out the light of the four lamps afresh every frame. It has no shadows and no bounced light, but it works for anything, wherever it is: the moving props.
9. First, the texture is put in the material's EMISSION slot: `materials[i].maps[MATERIAL_MAP_EMISSION].texture = g_lightmap`. Second, the shader is told which name belongs to that slot: `locs[SHADER_LOC_MAP_EMISSION] = GetShaderLocation(shader, "lightmap")`. EMISSION is used because raylib has no slot named "lightmap", the level's materials leave EMISSION empty, it is an ordinary flat texture slot, and its meaning (light a surface gives off) is close.
10. Mipmaps cure aliasing: the sparkle and crawl of a far texture when one screen pixel covers many texels. Anisotropic filtering cures the blur mipmaps cause on surfaces seen at a low angle. The lightmap gets neither because it is an atlas of unrelated patches; a mipmap would average neighbouring patches together and light would leak across their edges. Baked light also changes slowly, so it does not shimmer.

### Your Turn: worked solutions

**1. Easy: your own crosshair.** Each arm ran from 5 to 13 pixels out, which is 8 long. To make it 12 long, change every 13 to 17. The colour is the `Color` line:

```c
    Color c = (Color){ 60, 255, 60, 230 };
    DrawLine(cx - 17, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 17, cy, c);
    DrawLine(cx, cy - 17, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 17, c);
```

Four numbers changed in the arms (each 13 became 17), and three in the colour. The body is still seven lines.

**2. Easy: no tone map.** The last line of `main` in `my.fs` becomes:

```glsl
    finalColor = vec4(pow(color, vec3(1.0 / 2.2)), 1.0);
```

The change is gentler than you might expect. I compared the start view with and without the tone map: no pixel changed by more than 0.11 on a scale of 0 to 1, because most of this level's light is below 1.0. What does change is the contrast. The tone map makes dark values darker and middle values brighter (0.18 becomes 0.27). Without it the picture is flatter and paler: the dark ceiling comes out lighter, and the bright floor and walls come out a little duller. Anything above 1.0, such as the lamp panel and the middle of a floor highlight, is now cut off at flat white with no gentle roll toward it.

**3. Medium: see the lightmap.** The block becomes:

```glsl
    if (baked == 1) {
        vec3 light = pow(texture(lightmap, fragTexCoord2).rgb, vec3(2.2)) * LIGHT_RANGE;
        float shade = clamp(dot(light, vec3(0.333)) * 2.0, 0.0, 1.0);
        float bump = mix(1.0, clamp(relief.x / max(relief.y, 0.02), 0.5, 1.5), 0.6);
        color = base * light * bump + spec * shade + gloss * (0.3 + light);
        color = light;
    } else {
```

From the start position the floor and the walls are nearly white: they are the best-lit surfaces. The ceiling is a warm tan, dimmer than the walls, most likely because a lamp fixed to the ceiling shines down and the ceiling gets mostly light bounced up from the room. The crates are pale grey, with the lines between their planks showing. The steel trim (door frames, rails, beams and the pedestal top) is black, with small pale dots where its rivets are. So the bake stored almost no light for the trim, which is why the trim is nearly black in the finished picture.

**4. Medium: the switch.** In `world_draw`:

```c
    world_set_baked(0);
    DrawModel(g_level, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    world_set_baked(0);
```

This is Figure 4. Things that are wrong with the light now:

- There are no shadows. The corners behind crates are as bright as open wall.
- There is no bounced light, only a flat ambient floor of 0.06, so every surface in a room has much the same tone.
- The lamps shine through walls. Each pixel adds up all four lamps as if the walls were not there.
- The steel trim has changed from near-black to blue-grey, so the level no longer matches the look it was tuned for.

**5. Medium: no mipmaps.**

```c
    g_level = LoadModel("assets/level.glb");
    // world_crisp();
```

In a single still frame the difference is small. I compared the start view with and without `world_crisp`: only about two pixels in a hundred changed noticeably, as scattered bright and dark specks in fine detail such as rivets and the grain of the plaster. The large checker tiles hardly change, because they are much bigger than a pixel even at the far wall. I could only compare still frames. What mipmaps are for shows when you move: each of those specks is a pixel that picked one texel out of many, and as you walk it picks a different one each frame, so the fine detail in the distance flickers.

**6. Hard: paint the metalness.** The last line of `main` in `my.fs` becomes:

```glsl
    finalColor = vec4(vec3(metal), 1.0);
```

From the start position the trim is white: the door frame, the rails, the beams and the pedestal top and foot. Everything else is black, including the crates. Only the trim is metal.

Then comment out the call in `world_load_model`:

```c
    world_crisp();
    // world_mute_metal(g_level);
```

Now the floor, the walls, the ceiling, the lower wall panels and the stone of the pedestal turn white too. Their metalness **number** in the file is 0, but the picture raylib put in slot 1 is plain white, and the shader reads only the picture. The trim stays white because it really is metal. The crates stay black because their material has the number 1 and a metalness map of its own, which is black. With the real shader and the line still commented out, the start view is a little darker: its average brightness fell from 0.264 to 0.255 on a scale of 0 to 1.

**7. Game: where am I?** `game_hud` takes the game:

```c
/**
 * @brief Draw the screen overlay: the hint, the position, then the crosshair.
 * @param game The game to read the player position from.
 * @return Nothing.
 */
static void game_hud(Game *game)
{
    Vector3 p = game->player.position;
    DrawText("Mouse aim, WASD move", 20, 20, 18, GRAY);
    DrawText(TextFormat("x %.1f  z %.1f", p.x, p.z), 20, 44, 18, RAYWHITE);
    game_crosshair();
}
```

and in `game_draw` the call becomes `game_hud(game);`. Walk forward from the start, a little to the right of the doorway, until the far wall swallows you. The HUD reads something like `x 3.0  z -6.2`. Look for a row of `WORLD_BOXES` whose X range holds 3.0 and whose Z range holds -6.2:

```c
    { 1.125f, -6.5f, 6.0f, -6.0f },     // inner wall between A and B
```

3.0 is between 1.125 and 6.0, and -6.2 is between -6.5 and -6.0. You are inside that box. Next week `box_push` makes the same test and moves you back out.
