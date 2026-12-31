/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: drone.c
 * Desc: The hunter drones: small flying robots that slowly chase the player,
 *       hurt on contact, and burst when the shotgun catches them.
 * Created: 2026-12-30
 */

#include "drone.h"

#include "door.h"
#include "world.h"

#include <raymath.h>

/** Where the drones start, two in each of the four rooms. */
static const Vector3 DRONE_START[] = {
    { -3.0f, DRONE_FLY_Y, -5.0f },   // room A, mirrored about its center line
    { 3.0f, DRONE_FLY_Y, -5.0f },    // room A
    { -3.0f, DRONE_FLY_Y, -12.5f },  // room B
    { 3.0f, DRONE_FLY_Y, -12.5f },   // room B
    { 9.5f, DRONE_FLY_Y, -12.5f },   // room C
    { 15.5f, DRONE_FLY_Y, -12.5f },  // room C
    { 12.5f, DRONE_FLY_Y, -3.0f },   // room D
    { 12.5f, DRONE_FLY_Y, 3.0f },    // room D
};

/**
 * @brief Test whether a short step along a way is free of walls and crates.
 * @param pos Where the drone is.
 * @param way The way it wants to go.
 * @return One if nothing would push it back, else zero.
 */
static int drone_clear(Vector3 pos, Vector3 way)
{
    Vector3 ahead = Vector3Add(pos, Vector3Scale(Vector3Normalize(way), DRONE_PROBE));
    Vector3 held = ahead;
    world_collide(&held, DRONE_RADIUS);
    return Vector3Distance(held, ahead) < 0.001f;
}

/**
 * @brief Pick the way to fly: at the player, or sideways while that way is
 *        still blocked.
 * @param drone The drone; its dodge time runs down.
 * @param target The player position to chase.
 * @param dt The seconds since the last frame.
 * @return A unit direction on the floor, or zero to hover.
 */
static Vector3 drone_heading(Drone *drone, Vector3 target, float dt)
{
    Vector3 to = { target.x - drone->pos.x, 0.0f, target.z - drone->pos.z };
    if (drone->dodge > 0.0f && !drone_clear(drone->pos, to)) {
        drone->dodge -= dt;
        return drone->slide;
    }
    return Vector3Length(to) > DRONE_STANDOFF ? Vector3Normalize(to) : (Vector3){ 0 };
}

/**
 * @brief Fly one drone one step and set its hovering height.
 * @param drone The drone to move.
 * @param target The player position to chase.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void drone_chase(Drone *drone, Vector3 target, float dt)
{
    Vector3 way = drone_heading(drone, target, dt);
    drone->pos.x += way.x * DRONE_SPEED * dt;
    drone->pos.z += way.z * DRONE_SPEED * dt;
    drone->pos.y = DRONE_FLY_Y + 0.0625f * sinf(drone->spin * DEG2RAD * 0.125f);
}

/**
 * @brief If something pushed the drone straight back, start sliding round it,
 *        toward whichever side the player is on.
 * @param drone The drone, already pushed clear.
 * @param step The step it tried to fly.
 * @param wanted Where that step would have taken it.
 * @return Nothing.
 */
static void drone_notice(Drone *drone, Vector3 step, Vector3 wanted)
{
    Vector3 push = Vector3Subtract(drone->pos, wanted);
    float facing = Vector3DotProduct(Vector3Normalize(push), Vector3Normalize(step));
    if (facing > DRONE_HEAD_ON) return;
    Vector3 side = Vector3Normalize((Vector3){ -push.z, 0.0f, push.x });
    drone->slide = Vector3Scale(side, Vector3DotProduct(side, step) < 0.0f ? -1.0f : 1.0f);
    drone->dodge = DRONE_DODGE_TIME;
}

/**
 * @brief Fly one drone, keep it out of walls and shut doors, spin its rotors.
 * @param drone The drone to advance.
 * @param doors The doors.
 * @param door_count How many doors there are.
 * @param target The player position to chase.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
static void drone_fly(Drone *drone, Door doors[], int door_count, Vector3 target, float dt)
{
    Vector3 was = drone->pos;
    drone_chase(drone, target, dt);
    Vector3 wanted = drone->pos;
    world_collide(&drone->pos, DRONE_RADIUS);
    doors_collide(doors, door_count, &drone->pos, DRONE_RADIUS);
    drone_notice(drone, Vector3Subtract(wanted, was), wanted);
    drone->spin += DRONE_ROTOR_RATE * dt;
}

/**
 * @brief Test whether a drone sits inside the shotgun's aim cone and reach.
 * @param drone The drone to test.
 * @param from Where the shot starts.
 * @param aim The unit aim direction.
 * @return One if the drone is in range and in the cone, else zero.
 */
static int drone_in_cone(const Drone *drone, Vector3 from, Vector3 aim)
{
    Vector3 to = Vector3Subtract(drone->pos, from);
    float dist = Vector3Length(to);
    if (dist > DRONE_SHOOT_RANGE || dist < 0.001f) return 0;
    return Vector3DotProduct(Vector3Scale(to, 1.0f / dist), aim) > DRONE_SHOOT_DOT;
}

/**
 * @brief Test whether a shot can hit a drone: alive, in the cone, not hidden.
 * @param drone The drone to test.
 * @param doors The doors.
 * @param door_count How many doors there are.
 * @param from Where the shot starts.
 * @param aim The unit aim direction.
 * @return One if the shot can reach it, else zero.
 */
static int drone_in_sight(const Drone *drone, const Door doors[], int door_count, Vector3 from,
                          Vector3 aim)
{
    if (!drone->alive || !drone_in_cone(drone, from, aim)) return 0;
    return !world_blocks(from, drone->pos) && !doors_block(doors, door_count, from, drone->pos);
}

void drones_init(Drone drones[], int *count)
{
    *count = (int)(sizeof(DRONE_START) / sizeof(DRONE_START[0]));
    for (int i = 0; i < *count; i++) {
        drones[i].pos = DRONE_START[i];
        drones[i].spin = 0.0f;
        drones[i].alive = 1;
        drones[i].dodge = 0.0f;
    }
}

void drones_update(Drone drones[], int count, Door doors[], int door_count, Vector3 target,
                   float dt)
{
    for (int i = 0; i < count; i++) {
        if (drones[i].alive) drone_fly(&drones[i], doors, door_count, target, dt);
    }
}

int drones_touch(const Drone drones[], int count, Vector3 player)
{
    for (int i = 0; i < count; i++) {
        if (drones[i].alive && Vector3Distance(drones[i].pos, player) < DRONE_TOUCH) return i;
    }
    return -1;
}

int drones_shoot(Drone drones[], int count, const Door doors[], int door_count, Vector3 from,
                 Vector3 aim)
{
    int best = -1;
    for (int i = 0; i < count; i++) {
        if (!drone_in_sight(&drones[i], doors, door_count, from, aim)) continue;
        if (best < 0 || Vector3Distance(from, drones[i].pos) < Vector3Distance(from, drones[best].pos))
            best = i;
    }
    if (best >= 0) drones[best].alive = 0;
    return best;
}

int drones_alive(const Drone drones[], int count)
{
    int n = 0;
    for (int i = 0; i < count; i++)
        n += drones[i].alive;
    return n;
}
