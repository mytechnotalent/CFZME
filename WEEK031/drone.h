/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: drone.h
 * Desc: The hunter drones: small flying robots that slowly chase the player,
 *       hurt on contact, and burst when the shotgun catches them.
 * Created: 2026-12-30
 */

#ifndef DRONE_H
#define DRONE_H

#include <raylib.h>

#include "door.h"

/** The most drones the level can hold. */
#define DRONE_MAX 8
/** How fast a drone flies toward the player, in meters each second. */
#define DRONE_SPEED 1.3f
/** The height a drone hovers at, in meters. */
#define DRONE_FLY_Y 1.4f
/** How close a drone flies before it holds and hovers, in meters. */
#define DRONE_STANDOFF 1.5f
/** How near a drone must be to hurt the player, in meters. */
#define DRONE_TOUCH 1.75f
/** The drone's body radius, for pushing it out of walls and shut doors. */
#define DRONE_RADIUS 0.75f
/** The longest a blocked drone slides sideways, in seconds. */
#define DRONE_DODGE_TIME 3.0f
/** A push this directly against the flight means the drone is blocked. */
#define DRONE_HEAD_ON -0.97f
/** How far ahead a sliding drone looks for a clear way, in meters. */
#define DRONE_PROBE 0.3f
/** How far each motor sits from the drone's center along X and Z, in meters. */
#define DRONE_MOTOR_OFF 0.4375f
/** How high the rotors sit above the drone's center, in meters. */
#define DRONE_ROTOR_Y 0.1640625f
/** How fast the rotors turn, in degrees each second. */
#define DRONE_ROTOR_RATE 1440.0f
/** How far the shotgun reaches a drone, in meters. */
#define DRONE_SHOOT_RANGE 16.0f
/** How tight the shotgun cone is, as the smallest aim-to-drone dot. */
#define DRONE_SHOOT_DOT 0.95f

/** @brief One hunter drone flying the level. */
typedef struct Drone {
    Vector3 pos;    // Where the drone hovers, in world space.
    float spin;     // The rotor angle, in degrees, for drawing.
    int alive;      // One while the drone is still flying.
    Vector3 slide;  // The way to slide while going around something.
    float dodge;    // Seconds of sliding left.
} Drone;

/**
 * @brief Place the drones around the rooms and report how many.
 * @param drones The array to fill, at least DRONE_MAX long.
 * @param count Set to the number of drones placed.
 * @return Nothing.
 */
void drones_init(Drone drones[], int *count);

/**
 * @brief Fly every living drone a step toward the player and spin its rotors.
 * @param drones The drones.
 * @param count How many drones there are.
 * @param doors The doors, so a drone is blocked by a shut one.
 * @param door_count How many doors there are.
 * @param target The player position to chase.
 * @param dt The seconds since the last frame.
 * @return Nothing.
 */
void drones_update(Drone drones[], int count, Door doors[], int door_count, Vector3 target,
                   float dt);

/**
 * @brief Find a living drone close enough to touch the player.
 * @param drones The drones.
 * @param count How many drones there are.
 * @param player The player position.
 * @return The index of a touching drone, or -1 if none.
 */
int drones_touch(const Drone drones[], int count, Vector3 player);

/**
 * @brief Destroy the nearest living drone in the aim cone that no wall or
 *        shut door hides.
 * @param drones The drones.
 * @param count How many drones there are.
 * @param doors The doors, which stop a shot while shut.
 * @param door_count How many doors there are.
 * @param from Where the shot starts, in world space.
 * @param aim The unit direction the player is aiming.
 * @return The index of the drone destroyed, or -1 if none was hit.
 */
int drones_shoot(Drone drones[], int count, const Door doors[], int door_count, Vector3 from,
                 Vector3 aim);

/**
 * @brief Count how many drones are still flying.
 * @param drones The drones.
 * @param count How many drones there are.
 * @return The number still alive.
 */
int drones_alive(const Drone drones[], int count);

#endif /* DRONE_H */
