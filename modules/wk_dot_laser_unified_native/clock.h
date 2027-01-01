#pragma once
struct ScalarValue {
    float rate;
    __declspec(noinline) float support_404000() const;
};
struct Global : ScalarValue {
    void set(float value);
};
struct PauseState {
    unsigned char unknown[0x140];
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
    inline void clear() noexcept {
        previous=0;current=0;fraction=0.f;slot=0;flags=0;
    }
    float& writable_fraction() {
        if ((flags&1)==0) { current=0;fraction=0.f;slot=0;flags|=1; }
        return fraction;
    }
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
    int support_40e130(int period) const;
    inline Clock &operator++();
    inline void add(float amount);
    void operator-=(int count);
    float fraction_value() const;
    __declspec(noinline) void support_40e260(float);
    __declspec(noinline) void set(int);
    __declspec(dllexport) void restore(const Clock &);
    __declspec(noinline) void tick();
    __declspec(noinline) void operator--(int);
    __declspec(noinline) void operator++(int);
    __declspec(noinline) void shift(float);
    __declspec(noinline) void move(float);
};
static_assert(sizeof(Clock) == 20);
