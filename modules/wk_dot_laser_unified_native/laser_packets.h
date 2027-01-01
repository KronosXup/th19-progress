#pragma once
#include <array>
#include "vars.h"
#include "field_types.h"
struct InfiniteFieldLaser {
    Vec position,velocity;
    float angle,length,width,delta,offset;
    float speed=8.f;
    int timing_a,timing_b,timing_c,timing_d;
    int effect,override_id,reserved;
    float argument;
    int style,resource,variant;
    unsigned flags;
    std::array<FieldDirective,24> commands;
    int group;
};
struct LineFieldLaser {
    Vec position;
    float angle,width,delta,first,last,speed;
    int resource,variant;
    float extra;
    int kind;
    unsigned flags;
    std::array<FieldDirective,24> commands;
    int group,script,mode;
};
static_assert(sizeof(InfiniteFieldLaser)==0x484 && __builtin_offsetof(InfiniteFieldLaser,commands)==0x60);
static_assert(sizeof(LineFieldLaser)==0x464 && __builtin_offsetof(LineFieldLaser,commands)==0x38);
