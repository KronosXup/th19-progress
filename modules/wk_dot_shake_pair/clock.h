#pragma once
struct Global {
    float rate;
    void set(float value);
};
struct Disposable {
    virtual void finish(int flag) = 0;
};
struct PauseState : Disposable {
    unsigned char unknown[0x13c];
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
    void restore(const Clock &);
    __declspec(noinline) void tick();
    __declspec(noinline) void operator--(int);
    __declspec(noinline) void operator++(int);
    __declspec(noinline) void shift(float);
    __declspec(noinline) void move(float);
};
static_assert(sizeof(Clock) == 20);

static_assert(__builtin_offsetof(PauseState, flags) == 0x140);
