#pragma once
#include "vars.h"
struct LaserMotionCommand {
    Clock clock;
    float travel_value;
    Vec from;float rate;Vec acceleration;
    int life,phase, wall_flags, extra, group,options,flags;
};
static_assert(sizeof(LaserMotionCommand)==0x50 && __builtin_offsetof(LaserMotionCommand,wall_flags)==0x3c);
struct LaserMotionProgram {
    LaserMotionCommand actions[24];
    LaserMotionCommand *select(int index);
};
