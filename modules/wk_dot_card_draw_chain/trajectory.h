#pragma once
struct TrajectorySpec {
    int animation;
    unsigned char other[340];
};
static_assert(sizeof(TrajectorySpec) == 344);
extern "C" const TrajectorySpec trajectory_set[48];
