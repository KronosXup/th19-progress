struct AttackMode {
    u8 a[0x18];
    int value;
};
struct AttackStatusChain {
    u8 a[0x1c];
    AttackMode *mode;
};
struct AttackStatus {
    u8 a[0x28];
    int frames;
    u8 b[0x7c - 0x2c];
    unsigned flags;
    int progress;
    u8 c[0xc0 - 0x84];
    AttackStatusChain *owner;
    __forceinline void expire() {
        if (flags & 1) {
            if (frames >= 60) {
                progress = 0;
                flags &= ~0x22u;
            } else if (owner->mode->value == 1)
                flags |= 0x20;
        }
    }
};
static_assert(__builtin_offsetof(DropSide, status) == 0x10 &&
              __builtin_offsetof(FocusGate, enemy_count) == 0x4c);
static_assert(__builtin_offsetof(Profile, meter) == 0x24 &&
              __builtin_offsetof(Profile, multiplier) == 0x90);
__forceinline int Profile::level() { return meter = bounds::clamp(meter, 0, 2500); }
struct AttackOperations;
__forceinline int Profile::active_count() { return active = bounds::clamp(active, 0, 10); }
__forceinline int Profile::pending_count() { return pending = bounds::clamp(pending, 0, 10); }
static_assert(__builtin_offsetof(DropSide, control) == 28 && __builtin_offsetof(Profile, active) == 0x68);
struct SideAttack {
    __declspec(dllexport) __declspec(noinline) SideAttack *support_417520();
    __forceinline int remember_initial() {
        initial = amount;
        pending = 0;
        strength = side->profile->level();
        start_count = 0;
        assign_time(elapsed, 0);
        return 0;
    }
    __declspec(dllexport) int support_4ed580();
    __declspec(dllexport) __declspec(noinline) void support_4ed640() noexcept;
    __declspec(dllexport) SideAttack *support_40d000(unsigned);
    __declspec(dllexport) int support_40d030();
    __declspec(noinline) int retire();
    __declspec(noinline) int stop();

    const AttackOperations *ops;
    int amount;
    Timer age, wait;
    Motion motion;
    Handle main_effect, emission;
    Handle spare[2];
    int strength, start_count;
    Vec offset;
    Timer elapsed;
    int initial, pending, mode, flags;
    int side_index;
    DropSide *side;
    // Read the final duration after the profile has been clamped, before either
    // interpolator is published. This qualification only controls this read.
    __forceinline int duration() const { return static_cast<const volatile int &>(amount); }
    static __forceinline void start_span(FloatLine &s, int n, float start, float v) {
        s.frames = n;
        s.method = 4;
        s.first = start;
        s.current = start;
        s.last = v;
    }
    __forceinline Bank *bank() const { return *reinterpret_cast<Bank **>(side->player + 0x44); }
    __forceinline const Vec &player_position() const {
        return *reinterpret_cast<const Vec *>(side->player + 0x68c);
    }
    __declspec(noinline) void set_amount(int minimum, int factor, int);
    __declspec(dllexport) __declspec(noinline) int bind(int which);
};
static_assert(sizeof(SideAttack) == 0xc8 && __builtin_offsetof(SideAttack, main_effect) == 0x78 &&
              __builtin_offsetof(SideAttack, side) == 0xc4);
void SideAttack::set_amount(int minimum, int factor, int) {
    int v = side->profile->level();
    float rate = float(v) / 2500.f;
    float power = float(factor);
    int value_out = int(rate * power);
    amount = value_out;
    if (amount <= minimum)
        amount = minimum;
    auto &scale = side->profile->multiplier;
    scale = bounds::clamp(scale, 0, 200);
    amount = amount * scale / 100;
}
int SideAttack::bind(int which) {
    side_index = which;
    side = &drop_sides[which];
    assign_time(age, 0);
    flags = 0;
    side->status->expire();
    ++side->focus_gate->enemy_count;
    motion.pos = player_position();
    return 0;
}
