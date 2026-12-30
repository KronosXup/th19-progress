#pragma once
struct TrajectorySpec {
    int animation;
    unsigned char shape_fields[0x144-4];
    float radius;
    unsigned char other[0x158-0x148];
};
static_assert(sizeof(TrajectorySpec)==344 && __builtin_offsetof(TrajectorySpec,radius)==0x144);
extern "C" const TrajectorySpec trajectory_set[48];
