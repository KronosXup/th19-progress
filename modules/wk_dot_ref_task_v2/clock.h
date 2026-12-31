#pragma once
struct Global {
    float rate;
    void set(float value);
};
struct FrameTask { void *entry; unsigned flags; };
struct PauseState {
    unsigned char head[8]; FrameTask *update; unsigned char unknown[0x140-12];
    unsigned flags;
};
extern "C" {
extern Global game_speed;
extern float *speed_slots[];
extern PauseState *pause_state;
}

struct Clock {
    int previous, current;
    float fraction;
    unsigned slot, flags;
    __forceinline void assign(int n) {
        if (!(flags & 1)) {
            current = 0;
            fraction = 0;
            slot = 0;
            flags |= 1;
        }
        current = n;
        fraction = float(n);
        previous = int(unsigned(n) - 1u);
    }
    __forceinline void add(float amount);
    __declspec(noinline) void set(int);
    __declspec(dllexport) void restore(const Clock &);
    __declspec(noinline) void tick();
    __declspec(noinline) void operator--(int);
    __declspec(noinline) void operator++(int);
    __declspec(noinline) void shift(float);
    __declspec(noinline) void move(float);
};
static_assert(sizeof(Clock) == 20);
