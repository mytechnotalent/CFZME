# Week 18a: Every Line and Every Step in LLDB

This is the second notebook of [Week 18](WEEK018.md), *The Level in C: Loading the World and Writing a Shader*. First the **source code**, then **every line in words**, then **how to open the program in LLDB**, and then **every step**: you will watch the shader get its locations, see the model fill with eight meshes, catch the lightmap landing in the EMISSION slot, and stop inside a frame to see the eye position and the `baked` switch go to the GPU.

---

## The source code

The code of the week is in seven files: two shaders and five C files. `box.h`, `box.c`, `player.h` and `player.c` are also in the folder, unchanged; `box` is Week 19's lesson and `player` was Week 12's.

*(The comment blocks are left out here so the code is short enough to see whole. The line numbers LLDB prints later belong to the real files, comments included.)*

### `engine/shaders/level.vs`

```glsl
#version 330

in vec3 vertexPosition;
in vec2 vertexTexCoord;
in vec2 vertexTexCoord2;
in vec3 vertexNormal;
in vec4 vertexTangent;

uniform mat4 mvp;
uniform mat4 matModel;
uniform mat4 matNormal;

out vec3 fragPosition;
out vec2 fragTexCoord;
out vec2 fragTexCoord2;
out vec3 fragNormal;
out vec3 fragTangent;
out vec3 fragBitangent;

void main()
{
    fragPosition = vec3(matModel * vec4(vertexPosition, 1.0));
    fragTexCoord = vertexTexCoord;
    fragTexCoord2 = vertexTexCoord2;
    vec3 n = normalize(vec3(matNormal * vec4(vertexNormal, 0.0)));
    vec3 t = normalize(vec3(matNormal * vec4(vertexTangent.xyz, 0.0)));
    fragNormal = n;
    fragTangent = t;
    fragBitangent = cross(n, t) * vertexTangent.w;
    gl_Position = mvp * vec4(vertexPosition, 1.0);
}
```

### `engine/shaders/level.fs`

```glsl
#version 330

in vec3 fragPosition;
in vec2 fragTexCoord;
in vec2 fragTexCoord2;
in vec3 fragNormal;
in vec3 fragTangent;
in vec3 fragBitangent;

uniform sampler2D texture0; // albedo (sRGB)
uniform sampler2D texture1; // metalness
uniform sampler2D texture2; // normal (OpenGL)
uniform sampler2D texture3; // roughness
uniform sampler2D lightmap; // baked light (sRGB, scaled by LIGHT_RANGE)
uniform int baked;          // 1 while drawing the lightmapped level
uniform vec4 colDiffuse;
uniform vec3 viewPos;
uniform vec3 lightPos[4];
uniform vec3 lightColor[4];

out vec4 finalColor;

const float PI = 3.14159265359;
const float LIGHT_RANGE = 4.0; // must match build_level.py

float distribution_ggx(float ndh, float rough)
{
    float a = rough * rough;
    float a2 = a * a;
    float d = ndh * ndh * (a2 - 1.0) + 1.0;
    return a2 / (PI * d * d + 0.0001);
}

float geometry_smith(float ndv, float ndl, float rough)
{
    float k = (rough + 1.0) * (rough + 1.0) / 8.0;
    return (ndv / (ndv * (1.0 - k) + k)) * (ndl / (ndl * (1.0 - k) + k));
}

vec3 fresnel(float ct, vec3 f0)
{
    return f0 + (1.0 - f0) * pow(clamp(1.0 - ct, 0.0, 1.0), 5.0);
}

vec3 surface_normal()
{
    vec3 m = texture(texture2, fragTexCoord).rgb * 2.0 - 1.0;
    mat3 tbn = mat3(normalize(fragTangent), normalize(fragBitangent), normalize(fragNormal));
    return normalize(tbn * m);
}

void one_light(int i, vec3 n, vec3 v, vec3 f0, float rough, out vec3 diff, out vec3 spec, out vec2 relief)
{
    vec3 ld = lightPos[i] - fragPosition;
    float dist = length(ld);
    vec3 l = ld / dist;
    vec3 h = normalize(v + l);
    float ndl = max(dot(n, l), 0.0);
    float ndv = max(dot(n, v), 0.001);
    float atten = 1.0 / (1.0 + 0.035 * dist * dist);
    vec3 fr = fresnel(max(dot(h, v), 0.0), f0);
    vec3 radiance = lightColor[i] * 4.0 * atten;
    spec = distribution_ggx(max(dot(n, h), 0.0), rough) * geometry_smith(ndv, ndl, rough) * fr
           / (4.0 * ndv * ndl + 0.001) * radiance * ndl;
    diff = (1.0 - fr) / PI * radiance * ndl;
    relief = vec2(ndl, max(dot(normalize(fragNormal), l), 0.0)) * atten;
}

vec3 tone_map(vec3 x)
{
    return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

void main()
{
    vec3 albedo = pow(texture(texture0, fragTexCoord).rgb, vec3(2.2)) * colDiffuse.rgb;
    vec4 orm = texture(texture3, fragTexCoord);
    float rough = clamp(orm.g, 0.3, 1.0);
    float metal = texture(texture1, fragTexCoord).r;
    vec3 n = surface_normal();
    vec3 v = normalize(viewPos - fragPosition);
    vec3 f0 = mix(vec3(0.04), albedo, metal);
    vec3 diff = vec3(0.0);
    vec3 spec = vec3(0.0);
    vec2 relief = vec2(0.0);
    for (int i = 0; i < 4; i++) {
        vec3 d, s;
        vec2 r;
        one_light(i, n, v, f0, rough, d, s, r);
        diff += d;
        spec += s;
        relief += r;
    }
    vec3 sky = mix(vec3(0.05, 0.05, 0.06), vec3(0.32, 0.31, 0.29), reflect(-v, n).y * 0.5 + 0.5);
    vec3 color;
    vec3 base = albedo * (1.0 - metal * 0.45);
    vec3 gloss = sky * f0 * (1.0 - rough * 0.7);
    if (baked == 1) {
        vec3 light = pow(texture(lightmap, fragTexCoord2).rgb, vec3(2.2)) * LIGHT_RANGE;
        float shade = clamp(dot(light, vec3(0.333)) * 2.0, 0.0, 1.0);
        float bump = mix(1.0, clamp(relief.x / max(relief.y, 0.02), 0.5, 1.5), 0.6);
        color = base * light * bump + spec * shade + gloss * (0.3 + light);
    } else {
        color = base * (diff * PI * 0.22 + 0.06) + spec * 0.5 + gloss * 0.5;
    }
    finalColor = vec4(pow(tone_map(color), vec3(1.0 / 2.2)), 1.0);
}
```

### `world.h`

```c
#ifndef WORLD_H
#define WORLD_H

#include <raylib.h>

void world_load(void);

void world_unload(void);

void world_collide(Vector3 *pos, float radius);

void world_draw(Camera3D camera);

Shader world_textured_shader(void);

void world_mute_metal(Model model);

#endif
```

### `world.c`

```c
#include "world.h"

#include "box.h"

static const Box WORLD_BOXES[] = {
    { -6.5f, 6.0f, 19.0f, 6.5f },       // outer wall, near side
    { -6.5f, -19.0f, 19.0f, -18.5f },   // outer wall, far side
    { -6.5f, -18.5f, -6.0f, 6.0f },     // outer wall, left side
    { 18.5f, -18.5f, 19.0f, 6.0f },     // outer wall, right side
    { 6.0f, -18.5f, 6.5f, -13.625f },   // inner wall between B and C
    { 6.0f, -11.375f, 6.5f, -1.125f },  // inner wall, middle run
    { 6.0f, 1.125f, 6.5f, 6.0f },       // inner wall between A and D
    { -6.0f, -6.5f, -1.125f, -6.0f },   // inner wall between A and B
    { 1.125f, -6.5f, 6.0f, -6.0f },     // inner wall between A and B
    { 6.5f, -6.5f, 11.375f, -6.0f },    // inner wall between D and C
    { 13.625f, -6.5f, 18.5f, -6.0f },   // inner wall between D and C
    { -5.0f, -5.0f, -4.0f, -4.0f },     // crates, room A
    { -5.0f, 4.0f, -4.0f, 5.0f },
    { 4.0f, -5.0f, 5.0f, -4.0f },
    { 4.0f, 4.0f, 5.0f, 5.0f },
    { -5.0f, -17.5f, -4.0f, -16.5f },  // crates, room B
    { -5.0f, -8.5f, -4.0f, -7.5f },
    { 4.0f, -17.5f, 5.0f, -16.5f },
    { 4.0f, -8.5f, 5.0f, -7.5f },
    { 7.5f, -17.5f, 8.5f, -16.5f },  // crates, room C
    { 7.5f, -8.5f, 8.5f, -7.5f },
    { 16.5f, -17.5f, 17.5f, -16.5f },
    { 16.5f, -8.5f, 17.5f, -7.5f },
    { 7.5f, -5.0f, 8.5f, -4.0f },  // crates, room D
    { 7.5f, 4.0f, 8.5f, 5.0f },
    { 16.5f, -5.0f, 17.5f, -4.0f },
    { 16.5f, 4.0f, 17.5f, 5.0f },
    { -0.5f, -3.5f, 0.5f, -2.5f },             // pedestal, room A
    { -0.5f, -13.0f, 0.5f, -12.0f },           // pedestal, room B
    { 12.0f, -0.5f, 13.0f, 0.5f },             // pedestal, room D
    { 11.875f, -13.125f, 13.125f, -11.875f },  // exit pillar, room C
};

static const int WORLD_BOX_COUNT = sizeof(WORLD_BOXES) / sizeof(WORLD_BOXES[0]);

// The level model, its textured PBR shader, and the shader's eye-position slot.
static Model g_level;
static Shader g_level_shader;
static int g_level_view;

// The lightmap baked in Blender, and the shader switch that turns it on.
static Texture2D g_lightmap;
static int g_level_baked;

// A black 1 by 1 picture, the metalness of everything that is not a metal.
static Texture2D g_black;

static const float WORLD_LIGHT_POS[12] = {
    0.0f,
    3.5f,
    0.0f,  // room A
    0.0f,
    3.5f,
    -12.5f,  // room B
    12.5f,
    3.5f,
    -12.5f,  // room C
    12.5f,
    3.5f,
    0.0f,  // room D
};

static const float WORLD_LIGHT_COLOR[12] = {
    1.0f,
    0.96f,
    0.88f,
    1.0f,
    0.96f,
    0.88f,
    1.0f,
    0.96f,
    0.88f,
    1.0f,
    0.96f,
    0.88f,
};

static void world_light(Shader shader)
{
    int pos = GetShaderLocation(shader, "lightPos");
    int color = GetShaderLocation(shader, "lightColor");
    SetShaderValueV(shader, pos, WORLD_LIGHT_POS, SHADER_UNIFORM_VEC3, 4);
    SetShaderValueV(shader, color, WORLD_LIGHT_COLOR, SHADER_UNIFORM_VEC3, 4);
}

static void world_load_level_shader(void)
{
    g_level_shader = LoadShader("shaders/level.vs", "shaders/level.fs");
    g_level_shader.locs[SHADER_LOC_MAP_ALBEDO] = GetShaderLocation(g_level_shader, "texture0");
    g_level_shader.locs[SHADER_LOC_MAP_NORMAL] = GetShaderLocation(g_level_shader, "texture2");
    g_level_shader.locs[SHADER_LOC_MAP_ROUGHNESS] = GetShaderLocation(g_level_shader, "texture3");
    g_level_shader.locs[SHADER_LOC_MAP_EMISSION] = GetShaderLocation(g_level_shader, "lightmap");
    g_level_view = GetShaderLocation(g_level_shader, "viewPos");
    g_level_baked = GetShaderLocation(g_level_shader, "baked");
    world_light(g_level_shader);
}

static void world_crisp(void)
{
    for (int i = 0; i < g_level.materialCount; i++)
        for (int m = 0; m < 12; m++) {
            Texture2D *t = &g_level.materials[i].maps[m].texture;
            if (t->id == 0) continue;
            GenTextureMipmaps(t);
            SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);
        }
}

static void world_load_black(void)
{
    Image dot = GenImageColor(1, 1, BLACK);
    g_black = LoadTextureFromImage(dot);
    UnloadImage(dot);
}

void world_mute_metal(Model model)
{
    for (int i = 0; i < model.materialCount; i++) {
        MaterialMap *map = &model.materials[i].maps[MATERIAL_MAP_METALNESS];
        if (map->value == 0.0f) map->texture = g_black;
    }
}

static void world_load_model(void)
{
    g_level = LoadModel("assets/level.glb");
    world_crisp();
    world_mute_metal(g_level);
    for (int i = 0; i < g_level.materialCount; i++) {
        g_level.materials[i].shader = g_level_shader;
    }
}

static void world_load_lightmap(void)
{
    g_lightmap = LoadTexture("assets/lightmap.png");
    SetTextureFilter(g_lightmap, TEXTURE_FILTER_BILINEAR);
    for (int i = 0; i < g_level.materialCount; i++) {
        g_level.materials[i].maps[MATERIAL_MAP_EMISSION].texture = g_lightmap;
    }
}

void world_load(void)
{
    world_load_level_shader();
    world_load_black();
    world_load_model();
    world_load_lightmap();
}

void world_unload(void)
{
    UnloadModel(g_level);
    UnloadTexture(g_lightmap);
    UnloadTexture(g_black);
    UnloadShader(g_level_shader);
}

void world_collide(Vector3 *pos, float radius)
{
    for (int i = 0; i < WORLD_BOX_COUNT; i++) {
        box_push(WORLD_BOXES[i], pos, radius);
    }
}

static void world_set_view(Camera3D camera)
{
    float eye[3] = { camera.position.x, camera.position.y, camera.position.z };
    SetShaderValue(g_level_shader, g_level_view, eye, SHADER_UNIFORM_VEC3);
}

static void world_set_baked(int on)
{
    SetShaderValue(g_level_shader, g_level_baked, &on, SHADER_UNIFORM_INT);
}

void world_draw(Camera3D camera)
{
    world_set_view(camera);
    world_set_baked(1);
    DrawModel(g_level, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);
    world_set_baked(0);
}

Shader world_textured_shader(void)
{
    return g_level_shader;
}
```

### `game.h`

```c
#ifndef GAME_H
#define GAME_H

#include <raylib.h>

#include "player.h"

typedef struct Game {
    Player player;  // Where the player is and the way they face.
} Game;

void game_start(Game *game);

void game_run(Game *game);

void game_stop(Game *game);

#endif
```

### `game.c`

```c
#include "game.h"

#include "world.h"

static void game_open_window(void)
{
    SetConfigFlags(FLAG_MSAA_4X_HINT);
    InitWindow(1600, 900, "C From Zero - Week 18: The Level");
    SetTargetFPS(60);
    DisableCursor();
}

static void game_reset(Game *game)
{
    player_init(&game->player);
}

static void game_move(Game *game, float dt)
{
    player_turn(&game->player, dt);
    player_walk(&game->player, dt);
}

static void game_update(Game *game, float dt)
{
    game_move(game, dt);
}

static void game_draw_world(Camera3D camera)
{
    BeginMode3D(camera);
    world_draw(camera);
    EndMode3D();
}

static void game_crosshair(void)
{
    int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;
    Color c = (Color){ 240, 240, 240, 230 };
    DrawLine(cx - 13, cy, cx - 5, cy, c);
    DrawLine(cx + 5, cy, cx + 13, cy, c);
    DrawLine(cx, cy - 13, cx, cy - 5, c);
    DrawLine(cx, cy + 5, cx, cy + 13, c);
    DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);
}

static void game_hud(void)
{
    DrawText("Mouse aim, WASD move", 20, 20, 18, GRAY);
    game_crosshair();
}

static void game_draw(Game *game)
{
    Camera3D camera = player_camera(&game->player);
    BeginDrawing();
    ClearBackground((Color){ 8, 10, 14, 255 });
    game_draw_world(camera);
    game_hud();
    EndDrawing();
}

static void game_frame(Game *game)
{
    game_update(game, GetFrameTime());
    game_draw(game);
}

void game_start(Game *game)
{
    game_open_window();
    world_load();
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
    (void)game;
    world_unload();
    CloseWindow();
}
```

### `main.c`

```c
#include "game.h"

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

---

## Every line in words

### `level.vs`

- **`#version 330`** The file is GLSL 3.30. It must be the first line.
- **`in vec3 vertexPosition;`** The vertex's position, read from the mesh.
- **`in vec2 vertexTexCoord;`** The tiling UV, glTF's `TEXCOORD_0`.
- **`in vec2 vertexTexCoord2;`** The lightmap UV, glTF's `TEXCOORD_1`.
- **`in vec3 vertexNormal;`** The direction the surface faces.
- **`in vec4 vertexTangent;`** The direction of the texture's U along the surface, and a sign in `w`.
- **`uniform mat4 mvp;`** The matrix that takes a vertex all the way to the screen. raylib sets it.
- **`uniform mat4 matModel;`** The matrix that places the model in the world. raylib sets it.
- **`uniform mat4 matNormal;`** The matrix that turns directions into the world. raylib sets it.
- **`out vec3 fragPosition;`** Varying: the world position.
- **`out vec2 fragTexCoord;`** Varying: the tiling UV.
- **`out vec2 fragTexCoord2;`** Varying: the lightmap UV.
- **`out vec3 fragNormal;`** Varying: the world normal.
- **`out vec3 fragTangent;`** Varying: the world tangent.
- **`out vec3 fragBitangent;`** Varying: the world bitangent.
- **`void main()`** Runs once for every vertex.
- **`fragPosition = vec3(matModel * vec4(vertexPosition, 1.0));`** Moves the position into the world. The 1.0 marks it as a point.
- **`fragTexCoord = vertexTexCoord;`** Passes the tiling UV along unchanged.
- **`fragTexCoord2 = vertexTexCoord2;`** Passes the lightmap UV along unchanged.
- **`vec3 n = normalize(vec3(matNormal * vec4(vertexNormal, 0.0)));`** Turns the normal into the world. The 0.0 marks it as a direction. Rescales it to length one.
- **`vec3 t = normalize(vec3(matNormal * vec4(vertexTangent.xyz, 0.0)));`** The same for the tangent.
- **`fragNormal = n;`** Sends the normal on.
- **`fragTangent = t;`** Sends the tangent on.
- **`fragBitangent = cross(n, t) * vertexTangent.w;`** Builds the third arrow at right angles to both, flipped where the texture is mirrored.
- **`gl_Position = mvp * vec4(vertexPosition, 1.0);`** Says where the vertex lands on the screen. The one required job.

### `level.fs`

- **`#version 330`** GLSL 3.30 again.
- **`in vec3 fragPosition;` ... `in vec3 fragBitangent;`** The six varyings, now blended to this pixel's own values.
- **`uniform sampler2D texture0;`** The albedo picture, from material slot 0.
- **`uniform sampler2D texture1;`** The metalness picture, slot 1.
- **`uniform sampler2D texture2;`** The normal map, from slot 2.
- **`uniform sampler2D texture3;`** The roughness picture, from slot 3.
- **`uniform sampler2D lightmap;`** The baked light, from slot 5, the EMISSION slot.
- **`uniform int baked;`** The switch: 1 for the level, 0 for props.
- **`uniform vec4 colDiffuse;`** A tint. raylib sets it for every draw.
- **`uniform vec3 viewPos;`** Where the camera is. `world_set_view` sets it every frame.
- **`uniform vec3 lightPos[4];`** Where the four lamps are. `world_light` sets it once.
- **`uniform vec3 lightColor[4];`** The four lamp colours. `world_light` sets it once.
- **`out vec4 finalColor;`** This pixel's colour: the shader's one result.
- **`const float PI = 3.14159265359;`** Pi.
- **`const float LIGHT_RANGE = 4.0;`** The number the lightmap was divided by in Week 17.
- **`float distribution_ggx(float ndh, float rough)`** How many of the surface's tiny mirrors are tilted exactly right.
- **`float a = rough * rough;`** The roughness, squared.
- **`float a2 = a * a;`** Squared again.
- **`float d = ndh * ndh * (a2 - 1.0) + 1.0;`** The bottom of the fraction.
- **`return a2 / (PI * d * d + 0.0001);`** The answer. The small number stops a divide by zero.
- **`float geometry_smith(float ndv, float ndl, float rough)`** How many of those mirrors are not hidden by their neighbours.
- **`float k = (rough + 1.0) * (rough + 1.0) / 8.0;`** Turns roughness into "how much hiding".
- **`return (ndv / (ndv * (1.0 - k) + k)) * (ndl / (ndl * (1.0 - k) + k));`** The share the eye can see times the share the lamp can reach.
- **`vec3 fresnel(float ct, vec3 f0)`** How mirror-like the surface is at this angle.
- **`return f0 + (1.0 - f0) * pow(clamp(1.0 - ct, 0.0, 1.0), 5.0);`** Climbs from `f0` straight on to 1.0 at a grazing angle.
- **`vec3 surface_normal()`** The normal after the normal map has tilted it.
- **`vec3 m = texture(texture2, fragTexCoord).rgb * 2.0 - 1.0;`** Reads the normal map and stretches 0..1 to -1..1.
- **`mat3 tbn = mat3(normalize(fragTangent), normalize(fragBitangent), normalize(fragNormal));`** Builds the tangent frame as a matrix.
- **`return normalize(tbn * m);`** Turns the map's direction into a world direction of length one.
- **`void one_light(int i, ..., out vec3 diff, out vec3 spec, out vec2 relief)`** What lamp `i` does to this pixel. Three results come back through `out` parameters.
- **`vec3 ld = lightPos[i] - fragPosition;`** The arrow from the surface to the lamp.
- **`float dist = length(ld);`** How far away the lamp is.
- **`vec3 l = ld / dist;`** The direction to the lamp, at length one.
- **`vec3 h = normalize(v + l);`** The half vector, halfway between eye and lamp.
- **`float ndl = max(dot(n, l), 0.0);`** How squarely the lamp lights the surface.
- **`float ndv = max(dot(n, v), 0.001);`** How squarely the eye sees it. Never quite zero.
- **`float atten = 1.0 / (1.0 + 0.035 * dist * dist);`** The falloff with distance. Tuned by eye.
- **`vec3 fr = fresnel(max(dot(h, v), 0.0), f0);`** The mirror share for this lamp and eye.
- **`vec3 radiance = lightColor[i] * 4.0 * atten;`** The light arriving from this lamp.
- **`spec = distribution_ggx(...) * geometry_smith(...) * fr / (4.0 * ndv * ndl + 0.001) * radiance * ndl;`** The Cook-Torrance highlight.
- **`diff = (1.0 - fr) / PI * radiance * ndl;`** The diffuse light: what was not reflected, spread evenly.
- **`relief = vec2(ndl, max(dot(normalize(fragNormal), l), 0.0)) * atten;`** The light with the bumps, and the light without them.
- **`vec3 tone_map(vec3 x)`** Squeezes unlimited light into 0 to 1.
- **`return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);`** The short fit to the ACES film curve.
- **`void main()`** Runs once for every pixel.
- **`vec3 albedo = pow(texture(texture0, fragTexCoord).rgb, vec3(2.2)) * colDiffuse.rgb;`** The surface's colour, decoded to linear and tinted.
- **`vec4 orm = texture(texture3, fragTexCoord);`** Reads the roughness picture.
- **`float rough = clamp(orm.g, 0.3, 1.0);`** The roughness, never below 0.3.
- **`float metal = texture(texture1, fragTexCoord).r;`** The metalness, from the grey picture in slot 1.
- **`vec3 n = surface_normal();`** The bumped normal.
- **`vec3 v = normalize(viewPos - fragPosition);`** The direction to the eye.
- **`vec3 f0 = mix(vec3(0.04), albedo, metal);`** The straight-on reflectance: 4 percent for a non-metal, the albedo for a metal.
- **`vec3 diff = vec3(0.0);` `vec3 spec = vec3(0.0);` `vec2 relief = vec2(0.0);`** Three totals, started at zero.
- **`for (int i = 0; i < 4; i++) {`** Once for each lamp.
- **`vec3 d, s;` `vec2 r;`** Places for one lamp's three results.
- **`one_light(i, n, v, f0, rough, d, s, r);`** Asks lamp `i`.
- **`diff += d;` `spec += s;` `relief += r;`** Adds its results to the totals.
- **`vec3 sky = mix(vec3(0.05, 0.05, 0.06), vec3(0.32, 0.31, 0.29), reflect(-v, n).y * 0.5 + 0.5);`** A made-up room to reflect: dark below, warm grey above.
- **`vec3 color;`** The answer, to be filled in.
- **`vec3 base = albedo * (1.0 - metal * 0.45);`** The colour diffuse light is multiplied by.
- **`vec3 gloss = sky * f0 * (1.0 - rough * 0.7);`** The fake reflection, weaker on rough surfaces.
- **`if (baked == 1) {`** The level's path.
- **`vec3 light = pow(texture(lightmap, fragTexCoord2).rgb, vec3(2.2)) * LIGHT_RANGE;`** Reads the lightmap with the second UV set, decodes it, and undoes Week 17's divide.
- **`float shade = clamp(dot(light, vec3(0.333)) * 2.0, 0.0, 1.0);`** 1 where it is lit, 0 in deep shadow.
- **`float bump = mix(1.0, clamp(relief.x / max(relief.y, 0.02), 0.5, 1.5), 0.6);`** How much the normal map's bumps change the light here, at 60 percent strength.
- **`color = base * light * bump + spec * shade + gloss * (0.3 + light);`** Baked light, plus highlights where lit, plus reflection.
- **`} else {`** The props' path.
- **`color = base * (diff * PI * 0.22 + 0.06) + spec * 0.5 + gloss * 0.5;`** Four-lamp diffuse plus a small ambient floor, plus half-strength highlight and reflection.
- **`finalColor = vec4(pow(tone_map(color), vec3(1.0 / 2.2)), 1.0);`** Tone map, encode to sRGB, alpha 1.

### `world.h`

- **`#ifndef WORLD_H` / `#define WORLD_H` / `#endif`** The header guard.
- **`#include <raylib.h>`** Brings in `Vector3`, `Camera3D` and `Shader`.
- **`void world_load(void);`** Load the shader, the model and the lightmap.
- **`void world_unload(void);`** Give them back.
- **`void world_collide(Vector3 *pos, float radius);`** Week 19: keep the player out of the walls.
- **`void world_draw(Camera3D camera);`** Draw the level.
- **`Shader world_textured_shader(void);`** Lend the shader to another module. Used from Week 20.
- **`void world_mute_metal(Model model);`** Give every non-metal material of a model a black metalness picture.

### `world.c`

- **`#include "world.h"`** The file's own header, first.
- **`#include "box.h"`** `Box` and `box_push`, for the collision half.
- **`static const Box WORLD_BOXES[] = { ... };`** Week 19: the 31 solid rectangles of the level.
- **`static const int WORLD_BOX_COUNT = sizeof(WORLD_BOXES) / sizeof(WORLD_BOXES[0]);`** Week 19: how many rows the table has.
- **`static Model g_level;`** The loaded level model. Private to this file.
- **`static Shader g_level_shader;`** The compiled shader.
- **`static int g_level_view;`** The location of the `viewPos` uniform.
- **`static Texture2D g_lightmap;`** The lightmap texture.
- **`static int g_level_baked;`** The location of the `baked` uniform.
- **`static Texture2D g_black;`** A black 1 by 1 texture that stands for "not a metal".
- **`static const float WORLD_LIGHT_POS[12] = { ... };`** Four lamp positions, x y z four times: the center of each room, 3.5 m up.
- **`static const float WORLD_LIGHT_COLOR[12] = { ... };`** Four lamp colours, each a warm near-white.
- **`static void world_light(Shader shader)`** Gives a shader its four lamps.
- **`int pos = GetShaderLocation(shader, "lightPos");`** Looks up the positions array.
- **`int color = GetShaderLocation(shader, "lightColor");`** Looks up the colours array.
- **`SetShaderValueV(shader, pos, WORLD_LIGHT_POS, SHADER_UNIFORM_VEC3, 4);`** Copies in four `vec3` positions.
- **`SetShaderValueV(shader, color, WORLD_LIGHT_COLOR, SHADER_UNIFORM_VEC3, 4);`** Copies in four `vec3` colours.
- **`static void world_load_level_shader(void)`** Loads the shader and wires it up.
- **`g_level_shader = LoadShader("shaders/level.vs", "shaders/level.fs");`** Reads, compiles and links the two shaders.
- **`g_level_shader.locs[SHADER_LOC_MAP_ALBEDO] = GetShaderLocation(g_level_shader, "texture0");`** Slot 0's picture belongs to `texture0`.
- **`g_level_shader.locs[SHADER_LOC_MAP_NORMAL] = GetShaderLocation(g_level_shader, "texture2");`** Slot 2's picture belongs to `texture2`.
- **`g_level_shader.locs[SHADER_LOC_MAP_ROUGHNESS] = GetShaderLocation(g_level_shader, "texture3");`** Slot 3's picture belongs to `texture3`.
- **`g_level_shader.locs[SHADER_LOC_MAP_EMISSION] = GetShaderLocation(g_level_shader, "lightmap");`** Slot 5's picture belongs to `lightmap`.
- **`g_level_view = GetShaderLocation(g_level_shader, "viewPos");`** Keeps the location of `viewPos`.
- **`g_level_baked = GetShaderLocation(g_level_shader, "baked");`** Keeps the location of `baked`.
- **`world_light(g_level_shader);`** Sets the four lamps.
- **`static void world_crisp(void)`** Sharpens every texture of the level.
- **`for (int i = 0; i < g_level.materialCount; i++)`** For each material.
- **`for (int m = 0; m < 12; m++) {`** For each of its twelve map slots.
- **`Texture2D *t = &g_level.materials[i].maps[m].texture;`** Points at the texture in that slot.
- **`if (t->id == 0) continue;`** An empty slot: skip it.
- **`GenTextureMipmaps(t);`** Makes the chain of smaller copies.
- **`SetTextureFilter(*t, TEXTURE_FILTER_ANISOTROPIC_16X);`** Turns on anisotropic filtering, up to 16 reads.
- **`static void world_load_black(void)`** Makes the black texture.
- **`Image dot = GenImageColor(1, 1, BLACK);`** A one-texel black picture in ordinary memory.
- **`g_black = LoadTextureFromImage(dot);`** Copies it to the GPU.
- **`UnloadImage(dot);`** Frees the copy in ordinary memory.
- **`void world_mute_metal(Model model)`** Public: other modules call it for their own models.
- **`for (int i = 0; i < model.materialCount; i++) {`** For each material.
- **`MaterialMap *map = &model.materials[i].maps[MATERIAL_MAP_METALNESS];`** Points at its slot 1.
- **`if (map->value == 0.0f) map->texture = g_black;`** A metalness number of 0 gets the black picture, so picture and number agree.
- **`static void world_load_model(void)`** Loads the model and dresses it.
- **`g_level = LoadModel("assets/level.glb");`** Reads the meshes, materials and textures.
- **`world_crisp();`** Sharpens the textures.
- **`world_mute_metal(g_level);`** Makes the non-metals read as not metal.
- **`for (...) { g_level.materials[i].shader = g_level_shader; }`** Gives every material your shader in place of the default.
- **`static void world_load_lightmap(void)`** Loads the baked light and hands it out.
- **`g_lightmap = LoadTexture("assets/lightmap.png");`** Reads the lightmap.
- **`SetTextureFilter(g_lightmap, TEXTURE_FILTER_BILINEAR);`** Blends the four nearest texels. No mipmaps.
- **`for (...) { g_level.materials[i].maps[MATERIAL_MAP_EMISSION].texture = g_lightmap; }`** Puts the lightmap in the EMISSION slot of every material.
- **`void world_load(void)`** The public loader.
- **`world_load_level_shader(); world_load_black(); world_load_model(); world_load_lightmap();`** Shader, black picture, model, then lightmap. The order matters.
- **`void world_unload(void)`** The public unloader.
- **`UnloadModel(g_level); UnloadTexture(g_lightmap); UnloadTexture(g_black); UnloadShader(g_level_shader);`** Gives back the model, the two textures made by hand, and the shader.
- **`void world_collide(Vector3 *pos, float radius)`** Week 19.
- **`for (...) { box_push(WORLD_BOXES[i], pos, radius); }`** Week 19: push the player out of every box.
- **`static void world_set_view(Camera3D camera)`** Sends the eye position to the shader.
- **`float eye[3] = { camera.position.x, camera.position.y, camera.position.z };`** The camera's position as three floats.
- **`SetShaderValue(g_level_shader, g_level_view, eye, SHADER_UNIFORM_VEC3);`** Copies them into `viewPos`.
- **`static void world_set_baked(int on)`** Sets the lightmap switch.
- **`SetShaderValue(g_level_shader, g_level_baked, &on, SHADER_UNIFORM_INT);`** Copies one `int` into `baked`.
- **`void world_draw(Camera3D camera)`** The public draw.
- **`world_set_view(camera);`** Eye position first.
- **`world_set_baked(1);`** Lightmap path on.
- **`DrawModel(g_level, (Vector3){ 0.0f, 0.0f, 0.0f }, 1.0f, WHITE);`** Draws all eight meshes at the origin, full size, no tint.
- **`world_set_baked(0);`** Lightmap path off, ready for props.
- **`Shader world_textured_shader(void)`** A getter.
- **`return g_level_shader;`** Hands back the shader.

### `game.h`

- **`#ifndef GAME_H` / `#define GAME_H` / `#endif`** The header guard.
- **`#include <raylib.h>`** raylib's types and functions.
- **`#include "player.h"`** The `Player` type.
- **`typedef struct Game {`** Begins the type that holds the whole game.
- **`Player player;`** The player: position, yaw and pitch.
- **`} Game;`** Ends the type and names it `Game`.
- **`void game_start(Game *game);`** Open the window, load the level, reset.
- **`void game_run(Game *game);`** Run frames until the window closes.
- **`void game_stop(Game *game);`** Unload and close.

### `game.c`

- **`#include "game.h"`** The file's own header.
- **`#include "world.h"`** The level's functions.
- **`SetConfigFlags(FLAG_MSAA_4X_HINT);`** Asks for smooth edges, before the window opens.
- **`InitWindow(1600, 900, "C From Zero - Week 18: The Level");`** Opens the window.
- **`SetTargetFPS(60);`** Asks for 60 frames a second.
- **`DisableCursor();`** Hides the pointer and locks it to the window.
- **`player_init(&game->player);`** Puts the player at the start.
- **`player_turn(&game->player, dt);`** Aims with the mouse.
- **`player_walk(&game->player, dt);`** Walks with W, A, S and D. No collision follows it yet.
- **`game_move(game, dt);`** The whole update of this week.
- **`BeginMode3D(camera);`** Starts 3D drawing through the camera.
- **`world_draw(camera);`** Draws the level.
- **`EndMode3D();`** Ends 3D drawing.
- **`int cx = GetScreenWidth() / 2, cy = GetScreenHeight() / 2;`** The center of the screen.
- **`Color c = (Color){ 240, 240, 240, 230 };`** A near-white, slightly see-through colour.
- **The four `DrawLine` calls** The left, right, upper and lower arms of the crosshair, from 5 to 13 pixels out.
- **`DrawCircleV((Vector2){ (float)cx, (float)cy }, 2.0f, c);`** The dot in the middle.
- **`DrawText("Mouse aim, WASD move", 20, 20, 18, GRAY);`** The hint text.
- **`game_crosshair();`** Draws the crosshair.
- **`Camera3D camera = player_camera(&game->player);`** Builds the camera from the player.
- **`BeginDrawing();`** Starts the frame.
- **`ClearBackground((Color){ 8, 10, 14, 255 });`** Wipes it to near-black.
- **`game_draw_world(camera);`** The 3D scene.
- **`game_hud();`** The overlay.
- **`EndDrawing();`** Shows the frame.
- **`game_update(game, GetFrameTime());`** Advances the game by the time the last frame took.
- **`game_draw(game);`** Draws.
- **`game_open_window(); world_load(); game_reset(game);`** Start-up, in the only order that works.
- **`while (!WindowShouldClose()) { game_frame(game); }`** The game loop.
- **`(void)game;`** Says the parameter is unused on purpose, so the compiler does not warn.
- **`world_unload();` and `CloseWindow();`** Gives the level back and closes the window.

### `main.c`

- **`Game game;`** The one variable that holds the whole game.
- **`ChangeDirectory(TextFormat("%s../engine", GetApplicationDirectory()));`** Steps from the program's folder into `../engine`, where the assets and shaders are.
- **`game_start(&game);`** Opens and loads everything.
- **`game_run(&game);`** Runs frames until the window closes.
- **`game_stop(&game);`** Unloads and closes.
- **`return 0;`** Ends the program with success.

---

## How to open the program in LLDB

LLDB debugs the C program, which runs on the CPU. It **cannot step into a shader**. The shader runs on the GPU, where there is no debugger and no `printf`. What LLDB can show you is everything your C code hands to the shader: the locations, the textures and the uniforms. That is what you will check here. To look inside a shader you paint a value onto the screen, as in the exercises.

A game that grabs the mouse is awkward to debug. When it stops at a breakpoint its window freezes, still holding the pointer. So make a **debug copy** of the week that keeps its window hidden and leaves the mouse alone.

From the `CFZME` folder, copy the week to a folder beside it, so that `../engine` and `../lib` still lead to the same places:

```
cp -R WEEK018 WEEK018dbg
cd WEEK018dbg
```

In the copy's `game.c`, change two lines of `game_open_window`. Keep the line count the same, so LLDB's line numbers match the real file:

```c
    SetConfigFlags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_HIDDEN);
    InitWindow(1600, 900, "C From Zero - Week 18: The Level");
    SetTargetFPS(60);
    // No cursor grab in this hidden copy.
```

`FLAG_WINDOW_HIDDEN` opens the window without showing it. The `|` joins two flags into one value. The game still loads and draws every frame; you just do not see it.

Build the copy with `-g`, which puts the names and line numbers into the program for the debugger, and open it:

```
cc -g -std=c17 -Wall -Wextra -I../lib/include main.c game.c world.c player.c box.c ../lib/libraylib.a -framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal -o level
lldb ./level
```

Every piece of output below is real. It was captured from a hidden-window copy built this way. raylib's long loading log, and a few lines of macOS chatter, are left out. Delete the `WEEK018dbg` folder when you are done.

Two things about LLDB to know before you start:

- In my session LLDB did not know raylib's `enum` names such as `SHADER_LOC_MAP_ALBEDO`: it answered `use of undeclared identifier`. Use the numbers. The ones you need are in this table.
- The raylib library was not built with `-g`, so LLDB does not know what its functions return. When you call one you must say, with a cast: `(int)GetShaderLocation(...)`.

| Name | Number |
| ---- | ------ |
| `SHADER_LOC_MAP_ALBEDO` | 15 |
| `SHADER_LOC_MAP_METALNESS` | 16 |
| `SHADER_LOC_MAP_NORMAL` | 17 |
| `SHADER_LOC_MAP_ROUGHNESS` | 18 |
| `SHADER_LOC_MAP_EMISSION` | 20 |
| `MATERIAL_MAP_ALBEDO` | 0 |
| `MATERIAL_MAP_METALNESS` | 1 |
| `MATERIAL_MAP_NORMAL` | 2 |
| `MATERIAL_MAP_ROUGHNESS` | 3 |
| `MATERIAL_MAP_EMISSION` | 5 |

---

## Every step

**1. Stop where the level starts to load.**

```
(lldb) breakpoint set --name world_load
Breakpoint 1: where = level`world_load + 8 at world.c:190:5, address = 0x00000001000014ec
(lldb) run
```

raylib prints the first part of its log, and then:

```
Process 74586 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 1.1
       frame #0: 0x00000001000014ec level`world_load at world.c:190:5
   187 	
   188 	void world_load(void)
   189 	{
-> 190 	    world_load_level_shader();
    	    ^
   191 	    world_load_black();
   192 	    world_load_model();
   193 	    world_load_lightmap();
Target 0: (level) stopped.
```

The window is open (hidden), so there is a GPU to talk to. Nothing of the level is loaded yet. The arrow is on the first of the four steps.

**2. Load the shader, and look at its number.**

```
(lldb) next
Process 74586 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000014f0 level`world_load at world.c:191:5
   188 	void world_load(void)
   189 	{
   190 	    world_load_level_shader();
-> 191 	    world_load_black();
    	    ^
   192 	    world_load_model();
   193 	    world_load_lightmap();
   194 	}
Target 0: (level) stopped.
(lldb) p g_level_shader.id
(unsigned int) 6
```

`next` ran the whole of `world_load_level_shader`. In the log above the stop, raylib printed that both files were read and compiled. The shader's `id` is 6: the same `[ID 6]` as the log line `SHADER: [ID 6] Program shader loaded successfully`. The GPU knows the shader by that number.

**3. Read the four locations that tie pictures to names.**

```
(lldb) p g_level_shader.locs[15]
(int) 11
(lldb) p g_level_shader.locs[17]
(int) 10
(lldb) p g_level_shader.locs[18]
(int) 23
(lldb) p g_level_shader.locs[20]
(int) 17
```

Index 15 is `SHADER_LOC_MAP_ALBEDO`, 17 is NORMAL, 18 is ROUGHNESS and 20 is EMISSION. Each holds the location the GPU gave one sampler:

| Slot | `locs` index | Sampler name | Location |
| ---- | ------------ | ------------ | -------- |
| ALBEDO | 15 | `texture0` | 11 |
| NORMAL | 17 | `texture2` | 10 |
| ROUGHNESS | 18 | `texture3` | 23 |
| EMISSION | 20 | `lightmap` | 17 |

The numbers 11, 10, 23 and 17 mean nothing by themselves. The GPU's compiler hands them out as it pleases, and they may differ on your Mac. What matters is that none of them is -1. Each name was found.

**4. Look at the slot your code did not wire.**

```
(lldb) p g_level_shader.locs[16]
(int) 22
```

Index 16 is `SHADER_LOC_MAP_METALNESS`. `world.c` never writes it, yet it holds 22. `LoadShader` filled it in: `texture1` is one of the names raylib looks for by itself. So the metalness picture in slot 1 of each material reaches `texture1` in the shader.

**5. Read the two locations kept for every frame.**

```
(lldb) p g_level_view
(int) 12
(lldb) p g_level_baked
(int) 9
```

`viewPos` is at location 12 and `baked` is at location 9.

**6. Ask for locations yourself.**

```
(lldb) p (int)GetShaderLocation(g_level_shader, "lightPos")
(int) 4
(lldb) p (int)GetShaderLocation(g_level_shader, "lightColor")
(int) 0
(lldb) p (int)GetShaderLocation(g_level_shader, "sunshine")
(int) -1
```

You can call `GetShaderLocation` from the debugger. The two arrays that `world_light` set are at 4 and 0. `sunshine` is a name the shader does not have, so the answer is -1. Setting a uniform at -1 does nothing and reports nothing, which is why a misspelled name is such a quiet bug.

> **Watch out:** a location of 0, like the one `lightColor` got, is a perfectly good location. Only -1 means "not found". Do not test a location with `if (loc)`.

**7. Make the black picture.**

```
(lldb) next
Process 74586 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000014f4 level`world_load at world.c:192:5
   189 	{
   190 	    world_load_level_shader();
   191 	    world_load_black();
-> 192 	    world_load_model();
    	    ^
   193 	    world_load_lightmap();
   194 	}
   195 	
Target 0: (level) stopped.
(lldb) p g_black
(Texture2D)  (id = 3, width = 1, height = 1, mipmaps = 1, format = 7)
```

`next` ran `world_load_black`. `g_black` is a texture 1 texel wide and 1 high. It is texture 3, the first one made after the shader. `format = 7` means four bytes a texel: red, green, blue and alpha.

**8. The model, before and after.**

```
(lldb) p g_level.meshCount
(int) 0
(lldb) next
Process 74586 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000014f8 level`world_load at world.c:193:5
   190 	    world_load_level_shader();
   191 	    world_load_black();
   192 	    world_load_model();
-> 193 	    world_load_lightmap();
    	    ^
   194 	}
   195 	
   196 	void world_unload(void)
Target 0: (level) stopped.
(lldb) p g_level.meshCount
(int) 8
(lldb) p g_level.materialCount
(int) 9
```

Before `world_load_model` the model is empty: a `static` variable starts as all zeros. After it there are 8 meshes and 9 materials. The log said `Meshes count: 1` and `Materials count: 8 (+1 default)`. The file's one mesh has eight parts, and raylib made a mesh of each. Eight materials plus raylib's default one is 9.

**9. Look inside one mesh.**

```
(lldb) p g_level.meshes[0].vertexCount
(int) 9408
(lldb) p g_level.meshes[0].triangleCount
(int) 10386
(lldb) p g_level.meshes[0].texcoords[0]
(float) 2.9453125
(lldb) p g_level.meshes[0].texcoords2[0]
(float) 0.940275609
```

Mesh 0 has 9408 vertices and 10386 triangles. The last two lines are the U of the first vertex in each UV set. The tiling U is 2.9453125: above 1, because a tiling texture repeats, and 2.95 means "nearly three tiles along". The lightmap U is 0.940275609: between 0 and 1, as every lightmap UV must be, because each surface owns one patch of one picture and nothing repeats. Those are `TEXCOORD_0` and `TEXCOORD_1`, which become `vertexTexCoord` and `vertexTexCoord2` in the vertex shader.

**10. Look at one material's pictures.**

```
(lldb) p g_level.materials[1].maps[0].texture
(Texture2D)  (id = 4, width = 1024, height = 1024, mipmaps = 11, format = 4)
(lldb) p g_level.materials[1].maps[3].texture
(Texture2D)  (id = 5, width = 1024, height = 1024, mipmaps = 11, format = 1)
(lldb) p g_level.materials[1].maps[1].texture
(Texture2D)  (id = 6, width = 1024, height = 1024, mipmaps = 11, format = 1)
(lldb) p g_level.materials[1].maps[2].texture
(Texture2D)  (id = 7, width = 1024, height = 1024, mipmaps = 11, format = 4)
```

Material 1 is the trim. Slots 0, 3, 1 and 2: albedo, roughness, metalness and normal.

| What you see | What it means |
| ------------ | ------------- |
| `mipmaps = 11` on all four | `world_crisp` has run. Each texture has its chain of eleven sizes. |
| `format = 4` on albedo and normal | Three bytes a texel: red, green and blue. |
| `format = 1` on roughness and metalness | One byte a texel: a grey picture. This is the split described in Part 6. A grey picture gives the same number for `.r`, `.g` and `.b`. |

**11. Compare a metal with a non-metal.**

```
(lldb) p g_level.materials[1].maps[1].value
(float) 1
(lldb) p g_level.materials[2].maps[1].value
(float) 0
(lldb) p g_level.materials[2].maps[1].texture
(Texture2D)  (id = 3, width = 1, height = 1, mipmaps = 1, format = 7)
```

Material 1, the trim, has the metalness number 1, and in step 10 its slot 1 held its own grey picture. Material 2, the floor, has the number 0. Its slot 1 holds texture 3: the black dot from step 7. `world_mute_metal` put it there.

**12. Check the shader was swapped in, and the lightmap is not there yet.**

```
(lldb) p g_level.materials[1].shader.id
(unsigned int) 6
(lldb) p g_level.materials[1].maps[5].texture.id
(unsigned int) 0
```

The material's shader is number 6, yours. Slot 5, EMISSION, holds texture 0: empty. The file gave this material no emission picture, which is why the slot is free to borrow.

**13. Load the lightmap and watch it land.**

```
(lldb) next
Process 74586 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x00000001000014fc level`world_load at world.c:194:1
   191 	    world_load_black();
   192 	    world_load_model();
   193 	    world_load_lightmap();
-> 194 	}
    	^
   195 	
   196 	void world_unload(void)
   197 	{
Target 0: (level) stopped.
(lldb) p g_lightmap
(Texture2D)  (id = 36, width = 4096, height = 4096, mipmaps = 1, format = 4)
(lldb) p g_level.materials[1].maps[5].texture.id
(unsigned int) 36
(lldb) p g_level.materials[7].maps[5].texture.id
(unsigned int) 36
```

The lightmap is texture 36: 4096 by 4096, with `mipmaps = 1`. One means the full-size picture only. It has no chain, on purpose. Slot 5 of material 1 now holds texture 36, and so does slot 5 of material 7. Every material shares the one lightmap.

Both halves of the join are now in place: texture 36 is in slot 5 (this step), and `locs[20]` holds the location of `lightmap` (step 3).

**14. Stop inside the first frame.**

```
(lldb) breakpoint set --name world_set_view
Breakpoint 2: where = level`world_set_view + 36 at world.c:218:38, address = 0x0000000100001a4c
(lldb) continue
Process 74586 resuming
Process 74586 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
       frame #0: 0x0000000100001a4c level`world_set_view(camera=Camera3D @ 0x000000016fdfe42c) at world.c:218:38
   215 	 */
   216 	static void world_set_view(Camera3D camera)
   217 	{
-> 218 	    float eye[3] = { camera.position.x, camera.position.y, camera.position.z };
    	                                     ^
   219 	    SetShaderValue(g_level_shader, g_level_view, eye, SHADER_UNIFORM_VEC3);
   220 	}
   221 	
Target 0: (level) stopped.
```

**15. See how the program got here.**

```
(lldb) bt
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 2.1
   * frame #0: 0x0000000100001a4c level`world_set_view(camera=Camera3D @ 0x000000016fdfe42c) at world.c:218:38
     frame #1: 0x00000001000019a8 level`world_draw(camera=Camera3D @ 0x000000016fdfe4a0) at world.c:234:5
     frame #2: 0x00000001000012bc level`game_draw_world(camera=Camera3D @ 0x000000016fdfe524) at game.c:68:5
     frame #3: 0x000000010000121c level`game_draw(game=0x000000016fdfe5f8) at game.c:107:5
     frame #4: 0x0000000100001150 level`game_frame(game=0x000000016fdfe5f8) at game.c:120:5
     frame #5: 0x0000000100001114 level`game_run(game=0x000000016fdfe5f8) at game.c:133:9
     frame #6: 0x0000000100001050 level`main at main.c:22:5
     frame #7: 0x0000000198774f90 dyld`start + 6652
```

Read it from the bottom up: `main` called `game_run`, which called `game_frame`, which called `game_draw`, then `game_draw_world`, then `world_draw`, then `world_set_view`. That is the whole draw half of the frame diagram in Part 9, as the computer sees it. Notice the camera has a different address in frames 0, 1 and 2. A struct passed to a function is copied, so each function has its own copy.

**16. Look at the camera.**

```
(lldb) frame variable camera
(Camera3D) camera = {
  position = (x = 0, y = 1.70000005, z = 0)
  target = (x = 0, y = 1.70000005, z = -1)
  up = (x = 0, y = 1, z = 0)
  fovy = 70
  projection = 0
}
```

The eye is at (0, 1.7, 0): the middle of room A, 1.7 m up. (The 1.70000005 is the nearest `float` to 1.7.) The target is one meter away toward negative Z. This is the view of Figure 1.

**17. Fill `eye`, and look at what is about to be sent.**

```
(lldb) next
Process 74586 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = step over
       frame #0: 0x0000000100001a68 level`world_set_view(camera=Camera3D @ 0x000000016fdfe42c) at world.c:219:36
   216 	static void world_set_view(Camera3D camera)
   217 	{
   218 	    float eye[3] = { camera.position.x, camera.position.y, camera.position.z };
-> 219 	    SetShaderValue(g_level_shader, g_level_view, eye, SHADER_UNIFORM_VEC3);
    	                                   ^
   220 	}
   221 	
   222 	/**
Target 0: (level) stopped.
(lldb) frame variable eye
(float[3]) eye = ([0] = 0, [1] = 1.70000005, [2] = 0)
```

Three floats in a row. The next line copies them to location 12, the shader's `viewPos`. From then on, every pixel of this frame works out `v` from that point.

**18. Watch the `baked` switch go on and off.**

```
(lldb) breakpoint set --name world_set_baked
Breakpoint 3: where = level`world_set_baked + 20 at world.c:229:36, address = 0x0000000100001acc
(lldb) continue
Process 74586 resuming
Process 74586 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x0000000100001acc level`world_set_baked(on=1) at world.c:229:36
   226 	 */
   227 	static void world_set_baked(int on)
   228 	{
-> 229 	    SetShaderValue(g_level_shader, g_level_baked, &on, SHADER_UNIFORM_INT);
    	                                   ^
   230 	}
   231 	
   232 	void world_draw(Camera3D camera)
Target 0: (level) stopped.
(lldb) frame variable on
(int) on = 1
(lldb) continue
Process 74586 resuming
Process 74586 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = breakpoint 3.1
       frame #0: 0x0000000100001acc level`world_set_baked(on=0) at world.c:229:36
   226 	 */
   227 	static void world_set_baked(int on)
   228 	{
-> 229 	    SetShaderValue(g_level_shader, g_level_baked, &on, SHADER_UNIFORM_INT);
    	                                   ^
   230 	}
   231 	
   232 	void world_draw(Camera3D camera)
Target 0: (level) stopped.
(lldb) frame variable on
(int) on = 0
```

The first stop has `on = 1`: the switch goes on before the level is drawn. Between the two stops, `DrawModel` ran, and the GPU ran `level.fs` for every pixel of the level with `baked == 1`. The second stop has `on = 0`: the switch goes off again, ready for the props of later weeks.

**19. Read the two tables.**

```
(lldb) breakpoint disable 2 3
2 breakpoints disabled.
(lldb) p WORLD_BOX_COUNT
(const int) 31
(lldb) p WORLD_LIGHT_POS
(const float[12])  ([0] = 0, [1] = 3.5, [2] = 0, [3] = 0, [4] = 3.5, [5] = -12.5, [6] = 12.5, [7] = 3.5, [8] = -12.5, [9] = 12.5, [10] = 3.5, [11] = 0)
```

There are 31 solid boxes, waiting for Week 19. And the twelve floats of `WORLD_LIGHT_POS` read three at a time are (0, 3.5, 0), (0, 3.5, -12.5), (12.5, 3.5, -12.5) and (12.5, 3.5, 0): the four room centers, 3.5 m up.

**20. Stop the program.**

```
(lldb) kill
Process 74586 exited with status = 9 (0x00000009) killed
(lldb) quit
```

`kill` ends the game at once, so the hidden window never has to be closed by hand.

### What you saw

| Step | What it proved |
| ---- | -------------- |
| 2 to 6 | A shader's names become numbered locations. -1 means "not found", and 0 is a real location. |
| 4 | raylib wires `texture1`, the metalness sampler, by itself. |
| 7 and 11 | A material whose metalness number is 0 gets the black dot in slot 1. A metal keeps its own picture. |
| 8 to 10 | `LoadModel` makes 8 meshes and 9 materials, each mesh with two UV sets, and `world_crisp` gives every texture from the file 11 mipmaps. |
| 12 and 13 | The lightmap is one texture, with no mipmaps, placed in slot 5 of every material. |
| 14 to 18 | Every frame, the eye position and the `baked` switch are sent to the shader just before and just after the draw. |

---

Next: [Week 19](../WEEK019/WEEK019.md).
