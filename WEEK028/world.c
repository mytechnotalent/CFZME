/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: world.c
 * Desc: The static level: the Blender model dressed in CC0 PBR textures, the
 *       one textured shader that lights the level and every prop, and the
 *       solid walls and crates the player must stay out of.
 * Created: 2026-12-30
 */

#include "world.h"

#include "box.h"

/** The solid walls, crates and plinths, as printed by build_level.py. */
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

/** How many boxes at the front of the list are walls, too tall to shoot over. */
#define WORLD_WALL_COUNT 11

/** How many solid boxes the level holds. */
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

/** One warm lamp set high in each of the four rooms. */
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

/** The colour of each of the four room lamps, a warm near-white. */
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

/**
 * @brief Give a shader the four room lights, one lamp over each room.
 * @param shader The shader whose light uniforms to set.
 * @return Nothing.
 */
static void world_light(Shader shader)
{
    int pos = GetShaderLocation(shader, "lightPos");
    int color = GetShaderLocation(shader, "lightColor");
    SetShaderValueV(shader, pos, WORLD_LIGHT_POS, SHADER_UNIFORM_VEC3, 4);
    SetShaderValueV(shader, color, WORLD_LIGHT_COLOR, SHADER_UNIFORM_VEC3, 4);
}

/**
 * @brief Load the level shader and bind its colour, metal, normal and light maps.
 * @return Nothing.
 */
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

/**
 * @brief Give every level texture mipmaps and anisotropic filtering.
 * @return Nothing.
 */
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

/**
 * @brief Make the black 1 by 1 picture that stands for "not a metal".
 * @return Nothing.
 */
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

/**
 * @brief Load the level model and give every material the textured shader.
 * @return Nothing.
 */
static void world_load_model(void)
{
    g_level = LoadModel("assets/level.glb");
    world_crisp();
    world_mute_metal(g_level);
    for (int i = 0; i < g_level.materialCount; i++) {
        g_level.materials[i].shader = g_level_shader;
    }
}

/**
 * @brief Load the baked lightmap and hand it to every level material.
 * @return Nothing.
 */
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

int world_blocks(Vector3 from, Vector3 to)
{
    for (int i = 0; i < WORLD_WALL_COUNT; i++) {
        if (box_crosses(WORLD_BOXES[i], from, to)) return 1;
    }
    return 0;
}

/**
 * @brief Send the camera position to the shader for its specular light.
 * @param camera The camera the level is seen through.
 * @return Nothing.
 */
static void world_set_view(Camera3D camera)
{
    float eye[3] = { camera.position.x, camera.position.y, camera.position.z };
    SetShaderValue(g_level_shader, g_level_view, eye, SHADER_UNIFORM_VEC3);
}

/**
 * @brief Tell the shader whether the next draws use the baked lightmap.
 * @param on One for the lightmapped level, zero for the moving props.
 * @return Nothing.
 */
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
