/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: box.h
 * Desc: A flat, axis-aligned box on the floor, and the one job it does:
 *       push a walking circle back out of itself.
 * Created: 2026-12-30
 */

#ifndef BOX_H
#define BOX_H

#include <raylib.h>

/** @brief A rectangle on the floor, given by its low and high X and Z. */
typedef struct Box {
    float min_x;  // The smaller X edge, in meters.
    float min_z;  // The smaller Z edge, in meters.
    float max_x;  // The larger X edge, in meters.
    float max_z;  // The larger Z edge, in meters.
} Box;

/**
 * @brief Push a circle out of the box, the short way, if it is inside.
 * @param box The solid box to stay out of.
 * @param pos The circle center; its X and Z are moved, its Y left alone.
 * @param radius How far the circle reaches, in meters.
 * @return Nothing.
 */
void box_push(Box box, Vector3 *pos, float radius);

/**
 * @brief Test whether a straight line on the floor passes through the box.
 * @param box The box.
 * @param from One end of the line; only X and Z count.
 * @param to The other end.
 * @return One if the line goes through the box, else zero.
 */
int box_crosses(Box box, Vector3 from, Vector3 to);

#endif /* BOX_H */
