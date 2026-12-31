#pragma once
struct Global {
    float rate;
    void set(float value);
};
struct PauseState {
    struct Control {unsigned unknown,flags;};
    unsigned char initial[8];Control *control; unsigned char unknown[0x140-12];
    unsigned flags;
    int attack_pause;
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
    inline void assign(int n) {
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
    inline void add(float amount);
    __declspec(dllexport) void support_415bf0(int);
    __declspec(noinline) void set(int);
    __declspec(dllexport) void restore(const Clock &);
    __declspec(noinline) void tick();
    __declspec(noinline) void operator--(int);
    __declspec(noinline) void operator++(int);
    __declspec(noinline) void shift(float);
    __declspec(noinline) void move(float);
};
static_assert(sizeof(Clock) == 20);
