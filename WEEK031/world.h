/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: world.h
 * Desc: The static level: the Blender model and its textured PBR shader, the
 *       solid walls and crates to stay out of, and the shared prop shader.
 * Created: 2026-12-30
 */

#ifndef WORLD_H
#define WORLD_H

#include <raylib.h>

/**
 * @brief Load the level model, the PBR shader, and set the one light.
 * @return Nothing.
 */
void world_load(void);

/**
 * @brief Unload the level model and the shader.
 * @return Nothing.
 */
void world_unload(void);

/**
 * @brief Push the player out of every solid wall and crate.
 * @param pos The player position to keep clear; X and Z may change.
 * @param radius How wide the player is, in meters.
 * @return Nothing.
 */
void world_collide(Vector3 *pos, float radius);

/**
 * @brief Draw the whole level, each mesh with its own metallic look.
 * @param camera The camera to view from, for the shader's eye position.
 * @return Nothing.
 */
void world_draw(Camera3D camera);

/**
 * @brief Give the textured PBR shader, so props can be drawn with it too.
 * @return The loaded shader.
 */
Shader world_textured_shader(void);

/**
 * @brief Give every non-metal material of a model a black metalness picture.
 *        Call it after world_load, and after the model's mipmaps are made.
 * @param model The model whose materials to set.
 * @return Nothing.
 */
void world_mute_metal(Model model);

/**
 * @brief Test whether a wall stands between two points.
 * @param from One point.
 * @param to The other point.
 * @return One if a wall is in the way, else zero.
 */
int world_blocks(Vector3 from, Vector3 to);

#endif /* WORLD_H */
