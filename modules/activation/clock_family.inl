struct ClockOps;
struct SideClock {
    const ClockOps *ops;
    __declspec(dllexport) SideClock *f_4174f0(unsigned);
    __declspec(dllexport) bool f_401f20() { return false; }
    __declspec(noinline) int idle() { return 0; }
    __declspec(noinline) int idle_pair(int, int) { return 0; }
    __declspec(noinline) int idle_quad(int, int, int, int) { return 0; }
    __declspec(noinline) int dispose_effect() {
        effect.dispose();
        return 0;
    }
    Timer age;
    Motion movement;
    Handle effect;
    Identity binding;
    __declspec(dllexport) __declspec(noinline) int f_4177d0(int side) {
        assign_time(age, 0);
        effect.v = 0;
        binding.attach(side);
        return 0;
    }
};

static_assert(sizeof(SideClock) == 0x6c && __builtin_offsetof(SideClock, effect) == 0x60);
struct ClockOps {
    SideClock *(SideClock::*release)(unsigned);
    int (SideClock::*bind)(int);
    int (SideClock::*unused[5])();
    int (SideClock::*pair)(int, int);
    int (SideClock::*quad)(int, int, int, int);
    bool (SideClock::*check)();
    int (SideClock::*clear)();
};
static_assert(sizeof(ClockOps) == 44);
extern "C" const ClockOps clock_ops = {
    &SideClock::f_4174f0,
    &SideClock::f_4177d0,
    {&SideClock::idle, &SideClock::idle, &SideClock::idle, &SideClock::idle, &SideClock::idle},
    &SideClock::idle_pair,
    &SideClock::idle_quad,
    &SideClock::f_401f20,
    &SideClock::dispose_effect};
extern "C" void __cdecl release_sized(void *, unsigned) noexcept;
template <class T> __forceinline T *release_clock(T *self, unsigned flags) {
    self->ops = &clock_ops;
    if (flags & 1)
        release_sized(self, sizeof(T));
    return self;
}
SideClock *SideClock::f_4174f0(unsigned flags) { return release_clock(this, flags); }
struct ClockExtension160 : SideClock {
    __declspec(dllexport) int f_42b0f0();

    FloatLine scale;
    __declspec(dllexport) int f_416d50();
    __declspec(dllexport) int f_417840();
    __declspec(dllexport) int f_4184a0();
    __declspec(dllexport) int f_419360();
    __declspec(dllexport) int f_41b920();
    float factor;
    __declspec(dllexport) int f_416e80();
    __declspec(dllexport) int f_417980();
    __declspec(dllexport) int f_418600();
    __declspec(dllexport) int f_4194d0();
    __declspec(dllexport) int f_41ba80();
    __declspec(dllexport) SideClock *f_417090(unsigned flags) { return release_clock(this, flags); }
};
static_assert(sizeof(ClockExtension160) == 0xa0);
struct ClockExtension212 : SideClock {
    __declspec(dllexport) int f_41a280();

    FloatLine scale;
    FloatLine second;
    Byte remaining[8];
    __declspec(dllexport) ClockExtension212 *f_41aa90(unsigned flags) { return release_clock(this, flags); }
};
static_assert(sizeof(ClockExtension212) == 0xd4);
struct ClockExtension292 : SideClock {
    __declspec(dllexport) int f_41c530();

    FloatLine scale;
    Byte remaining[136];
    __declspec(dllexport) ClockExtension292 *f_41d620(unsigned flags) { return release_clock(this, flags); }
};
static_assert(sizeof(ClockExtension292) == 0x124);
struct ClockExtension168 : SideClock {
    __declspec(dllexport) int f_41dba0();
    __declspec(dllexport) int f_421210();
    __declspec(dllexport) int f_424930();
    __declspec(dllexport) int f_42c530();

    FloatLine scale;
    Byte remaining[8];
    Angle direction;
    __declspec(dllexport) ClockExtension168 *f_41ecd0(unsigned flags) { return release_clock(this, flags); }
};
static_assert(sizeof(ClockExtension168) == 0xa8);
struct ClockExtension220 : SideClock {
    __declspec(dllexport) int f_4231f0();
    __declspec(dllexport) int f_42dc80();

    FloatLine scale;
    FloatLine second;
    Byte remaining[12];
    Angle direction;
    __declspec(dllexport) ClockExtension220 *f_424490(unsigned flags) { return release_clock(this, flags); }
};
static_assert(sizeof(ClockExtension220) == 0xdc);
struct ClockExtension196 : SideClock {
    Byte state[0xc4 - sizeof(SideClock)];
    __declspec(dllexport) ClockExtension196 *f_426ff0(unsigned flags) { return release_clock(this, flags); }
};
static_assert(sizeof(ClockExtension196) == 0xc4);
struct ClockExtension172 : SideClock {
    __declspec(dllexport) int f_4276c0();

    FloatLine scale;
    Byte remaining[12];
    Angle direction;
    __declspec(dllexport) ClockExtension172 *f_428d00(unsigned flags) { return release_clock(this, flags); }
};
static_assert(sizeof(ClockExtension172) == 0xac);
struct ClockExtension200 : SideClock {
    Byte state[0xc8 - sizeof(SideClock)];
    __declspec(dllexport) ClockExtension200 *f_42a8b0(unsigned flags) { return release_clock(this, flags); }
};
static_assert(sizeof(ClockExtension200) == 0xc8);
