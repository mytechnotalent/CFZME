/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: player.c
 * Desc: The player: where they stand, the way they face, how they walk and
 *       turn, and the first-person camera built from them.
 * Created: 2026-12-30
 */

#include "player.h"

#include <raymath.h>
#include <math.h>

/**
 * @brief Move the player a distance along a flat direction.
 * @param player The player to move.
 * @param dir The flat direction to move along.
 * @param dist How far to move, in meters.
 * @return Nothing.
 */
static void player_step(Player *player, Vector3 dir, float dist)
{
    player->position.x += dir.x * dist;
    player->position.z += dir.z * dist;
}

void player_init(Player *player)
{
    player->position = (Vector3){ 0.0f, PLAYER_EYE, 0.0f };
    player->yaw = 0.0f;
    player->pitch = 0.0f;
}

Vector3 player_forward(const Player *player)
{
    float cp = cosf(player->pitch);
    return (Vector3){ sinf(player->yaw) * cp, sinf(player->pitch), -cosf(player->yaw) * cp };
}

Vector3 player_right(const Player *player)
{
    return (Vector3){ cosf(player->yaw), 0.0f, sinf(player->yaw) };
}

/**
 * @brief Hold the up-and-down look within the limit the player can crane to.
 * @param player The player to clamp.
 * @return Nothing.
 */
static void player_clamp(Player *player)
{
    if (player->pitch > PLAYER_PITCH) player->pitch = PLAYER_PITCH;
    if (player->pitch < -PLAYER_PITCH) player->pitch = -PLAYER_PITCH;
}

void player_turn(Player *player, float dt)
{
    player->yaw += GetMouseDelta().x * PLAYER_MOUSE;
    player->pitch -= GetMouseDelta().y * PLAYER_MOUSE;
    if (IsKeyDown(KEY_LEFT)) player->yaw -= PLAYER_TURN * dt;
    if (IsKeyDown(KEY_RIGHT)) player->yaw += PLAYER_TURN * dt;
    if (IsKeyDown(KEY_UP)) player->pitch += PLAYER_TURN * dt;
    if (IsKeyDown(KEY_DOWN)) player->pitch -= PLAYER_TURN * dt;
    player_clamp(player);
}

/**
 * @brief Give the player's speed this frame: faster while Shift is held.
 * @return The speed, in meters each second.
 */
static float player_pace(void)
{
    int sprint = IsKeyDown(KEY_LEFT_SHIFT) || IsKeyDown(KEY_RIGHT_SHIFT);
    return sprint ? PLAYER_SPEED * PLAYER_SPRINT : PLAYER_SPEED;
}

void player_walk(Player *player, float dt)
{
    float step = player_pace() * dt;
    Vector3 flat = { sinf(player->yaw), 0.0f, -cosf(player->yaw) };
    Vector3 right = player_right(player);
    if (IsKeyDown(KEY_W)) player_step(player, flat, step);
    if (IsKeyDown(KEY_S)) player_step(player, flat, -step);
    if (IsKeyDown(KEY_D)) player_step(player, right, step);
    if (IsKeyDown(KEY_A)) player_step(player, right, -step);
}

Camera3D player_camera(const Player *player)
{
    Vector3 look = player_forward(player);
    Camera3D camera = { 0 };
    camera.position = player->position;
    camera.target = Vector3Add(player->position, look);
    camera.up = (Vector3){ 0.0f, 1.0f, 0.0f };
    camera.fovy = 70.0f;
    camera.projection = CAMERA_PERSPECTIVE;
    return camera;
}
