/*
 * Copyright (c) 2026 Kevin Thomas
 * Author: Kevin Thomas
 * Email: kevin@mytechnotalent.com
 * GitHub: https://github.com/mytechnotalent
 * File: box.c
 * Desc: A flat, axis-aligned box on the floor, and the one job it does:
 *       push a walking circle back out of itself.
 * Created: 2026-12-30
 */

#include "box.h"

#include <math.h>

/**
 * @brief Move the point to the nearer edge of the grown box.
 * @param pos The point to move; its X and Z may change.
 * @param lx The low X edge of the grown box.
 * @param hx The high X edge of the grown box.
 * @param lz The low Z edge of the grown box.
 * @param hz The high Z edge of the grown box.
 * @return Nothing.
 */
static void box_resolve(Vector3 *pos, float lx, float hx, float lz, float hz)
{
    float px = fminf(pos->x - lx, hx - pos->x);
    float pz = fminf(pos->z - lz, hz - pos->z);
    if (px < pz) {
        pos->x = (pos->x - lx < hx - pos->x) ? lx : hx;
    }
    else {
        pos->z = (pos->z - lz < hz - pos->z) ? lz : hz;
    }
}

/**
 * @brief Narrow the part of a line that lies between two edges on one axis.
 * @param start Where the line begins on this axis.
 * @param step How far the line goes on this axis.
 * @param lo The low edge.
 * @param hi The high edge.
 * @param enter The fraction of the line where it gets inside; may rise.
 * @param leave The fraction where it gets out again; may fall.
 * @return One while some of the line is still inside, else zero.
 */
static int box_clip(float start, float step, float lo, float hi, float *enter, float *leave)
{
    float a = (lo - start) / step, b = (hi - start) / step;
    *enter = fmaxf(*enter, fminf(a, b));
    *leave = fminf(*leave, fmaxf(a, b));
    return *enter <= *leave;
}

int box_crosses(Box box, Vector3 from, Vector3 to)
{
    float enter = 0.0f, leave = 1.0f;
    return box_clip(from.x, to.x - from.x, box.min_x, box.max_x, &enter, &leave) &&
           box_clip(from.z, to.z - from.z, box.min_z, box.max_z, &enter, &leave);
}

void box_push(Box box, Vector3 *pos, float radius)
{
    float lx = box.min_x - radius, hx = box.max_x + radius;
    float lz = box.min_z - radius, hz = box.max_z + radius;
    if (pos->x <= lx || pos->x >= hx || pos->z <= lz || pos->z >= hz) {
        return;
    }
    box_resolve(pos, lx, hx, lz, hz);
}
