#pragma once
struct MotionPhase {
    Clock elapsed;
    float acceleration, turn_rate;
    Vec anchor;  // captured target, or stage bounds for reflection
    union {Vec vector; struct {float vx,vy;int progress;};};
    union {int limit;int crossings;};
    int repetitions;
    union {int completed;int wrap_edges;};
    unsigned __int64 turn_mode;
    __int64 turn_option;
};
static_assert(sizeof(MotionPhase)==0x50);

struct MotionSlots {
    MotionPhase entries[14];
    MotionPhase &operator[](unsigned slot);
};
static_assert(sizeof(MotionSlots)==14*sizeof(MotionPhase));
