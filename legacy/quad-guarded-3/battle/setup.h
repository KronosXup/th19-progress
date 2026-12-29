#pragma once
#include "chain.h"
#include <algorithm>
#include <cmath>

struct Point {
    float x, y;
};
struct Vec {
    float x, y, z;
};
struct Offset {
    int x, y;
};
struct Side;
struct TimeState {
    int previous, current;
    float fraction;
    u32 slot, flags;
    __forceinline void set(int v) {
        if (!(flags & 1)) {
            current = 0;
            fraction = 0;
            slot = 0;
            flags |= 1;
        }
        current = v;
        fraction = float(v);
        previous = v - 1;
    }
    __forceinline void add(float value);
    void step(int);
};
extern "C" {
extern float* speed_slots[];
extern float speed_rate;
extern Side sides[2];
double __cdecl runtime_sin(double);
double __cdecl runtime_cos(double);
double __cdecl runtime_sqrt(double);
double __cdecl runtime_atan2(double, double);
double __cdecl runtime_floor(double);
}
__forceinline void TimeState::add(float value) {
    if (slot >= 1) {
        slot = 0;
    }
    float* step = speed_slots[slot];
    previous = current;
    if (step && !(*step > 0.99f && *step < 1.01f)) {
        value *= *step;
    }
    fraction += value;
    current = int(fraction);
}
static_assert(sizeof(TimeState) == 20 && sizeof(Vec) == 12);
struct CircleList;
struct AmmoList;
struct Reserve {
    u8 unused[0xa0];
    int amount;
};
struct Side {
    int index;
    void* player;
    void* other[9];
    Reserve* charge;
    CircleList* regions;
    void* last[2];
};
static_assert(sizeof(Side) == 60);
struct Region;
struct DefaultRegion {
    void initialize() noexcept;
};

#include <xmmintrin.h>
#include <emmintrin.h>
__forceinline float magnitude(float v) {
    auto mask = _mm_castsi128_ps(_mm_set1_epi32(0x7fffffff));
    return _mm_cvtss_f32(_mm_and_ps(_mm_set_ss(v), mask));
}
