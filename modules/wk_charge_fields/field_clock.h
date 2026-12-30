#pragma once
struct Global {
    float rate;
};
extern "C" {
extern Global game_speed;
extern float *speed_slots[];
}

struct Clock {
    int previous, current;
    float fraction;
    unsigned slot, flags;
    __declspec(noinline) void operator++(int);
};
static_assert(sizeof(Clock) == 20);
