// Static MSVC comparison group. This image has no startup routine.
#include "setup.h"
#include "angles.inl"
#include "contact.inl"
#include "motion.inl"
#include "regions.inl"
#include "player.inl"

// Unscored callers expose both one-shot and looped use to the whole-program optimizer.
extern "C" __declspec(dllexport) void sample_motion(Motion* motion, Avatar* player, Point* point,
                                                    float* result, int n) {
    for (int i = 0; i < n; ++i) {
        if (i == 0) {
            motion[i].f_4d49e0();
        } else {
            motion[i].f_4d4a00();
        }
        result[i] = player->f_54a0c0(point + i);
    }
}
__declspec(dllexport) void cos_once(float* result, const float* in) {
    result[0] = f_404420(in[0]);
}
__declspec(dllexport) void sin_once(float* result, const float* in) {
    result[0] = f_404450(in[0]);
}
__declspec(dllexport) void length_once(float* result, const float* in) {
    result[0] = f_405000(in[0]);
}
__declspec(dllexport) void length_batch(float* result, const float* in, int count) {
    for (int i = 0; i < count; i++) {
        result[i] = f_405000(in[i]);
    }
}
__declspec(dllexport) void aim_once(float* result, const Point* in) {
    result[0] = f_407490(in[0].y, in[0].x);
}
__declspec(dllexport) void turn2_once(Point* result, const Point* in, float theta) {
    f_4d5200(result, in, theta);
}
__declspec(dllexport) void turn2_batch(Point* result, const Point* in, float theta, int count) {
    for (int i = 0; i < count; i++) {
        f_4d5200(result + i, in + i, theta);
    }
}
__declspec(dllexport) void turn3_once(Vec* result, const Vec* in, float theta) {
    f_4d5170(result, in, theta);
}
__declspec(dllexport) void turn3_batch(Vec* result, const Vec* in, float theta, int count) {
    for (int i = 0; i < count; i++) {
        f_4d5170(result + i, in + i, theta);
    }
}
__declspec(dllexport) void corners2_once(Point* result, const Point* in, float theta) {
    f_4d5290(result, in, theta);
}
__declspec(dllexport) void corners2_batch(Point* result, const Point* in, float theta, int count) {
    for (int i = 0; i < count; i++) {
        f_4d5290(result + i * 4, in + i * 4, theta);
    }
}
__declspec(dllexport) void corners3_once(Vec* result, const Vec* in, float theta) {
    f_4d50d0(result, in, theta);
}
__declspec(dllexport) void corners3_batch(Vec* result, const Vec* in, float theta, int count) {
    for (int i = 0; i < count; i++) {
        f_4d50d0(result + i * 4, in + i * 4, theta);
    }
}
extern "C" __declspec(dllexport) void sample_step(Motion* m) {
    m->f_4d4a00();
}

template <class Clock> inline void apply_step(Clock& clock, float delta, float start) {
    clock.current = static_cast<int>(start + delta);
    clock.fraction = start + delta;
}

void TimeState::step(int) {
    if (slot >= 1) {
        slot = 0;
    }
    float* s = speed_slots[slot];
    previous = current;
    if (s) {
        if (*s > 0.99f && *s < 1.01f) {
            current = int(unsigned(current) + 1u);
            fraction += 1.0f;
        } else {
            apply_step(*this, *s, fraction);
        }
        return;
    }
    current = int(unsigned(current) + 1u);
    fraction += 1.0f;
}
