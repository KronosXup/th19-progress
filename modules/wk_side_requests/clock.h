#pragma once
struct Global {
    float rate;
    void set(float value);
};
struct PauseState {
    unsigned char unknown[0x140];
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
    void set(int);
    __declspec(dllexport) void restore(const Clock &);
    void tick();
    void operator--(int);
    void operator++(int);
    void shift(float);
    void move(float);
};
static_assert(sizeof(Clock) == 20);
