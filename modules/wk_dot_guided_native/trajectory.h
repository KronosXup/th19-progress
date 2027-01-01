#pragma once
struct TrajectoryStyle { int sprites[3]; int impact; unsigned tint;
    int value(int slot) const {
        if (slot < 3) return sprites[slot];
        return slot == 3 ? impact : int(tint);
    } };
struct TrajectoryPalette { TrajectoryStyle rows[16]; };
struct TrajectorySpec {
    int animation;
    TrajectoryPalette palette;
    float radius;
    int layer,impact_family,resource_group,trail;
};
static_assert(sizeof(TrajectorySpec)==344 && __builtin_offsetof(TrajectorySpec,radius)==0x144);
extern "C" const TrajectorySpec trajectory_set[48];
