#pragma once
struct TrajectoryStyle {
    int field[5];
    constexpr int impact() const { return field[3]; }
    constexpr unsigned tint() const { return unsigned(field[4]); }
    int value(int slot) const { return field[slot]; }
};
struct TrajectoryPalette { TrajectoryStyle rows[16]; };
struct TrajectorySpec {
    int animation;
    TrajectoryPalette palette;
    float radius;
    int layer,impact_family,resource_group,trail;
};
static_assert(sizeof(TrajectorySpec)==344 && __builtin_offsetof(TrajectorySpec,radius)==0x144);
extern "C" const TrajectorySpec trajectory_set[48];
