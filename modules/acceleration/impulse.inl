static __forceinline Vec scaled(float s, const Vec &v) { return Vec(v.x * s, v.y * s, v.z * s); }
static __forceinline void add_to(Vec &out, const Vec &inc) {
    out.x += inc.x;
    out.y += inc.y;
    out.z += inc.z;
}
static __forceinline float length(const Vec &a) { return length_root(a.x * a.x + a.y * a.y); }
struct EffectPath {
    u8 source[0x6c];
    Vec velocity;
    float angle, scale, offset, pace;
    u8 tail[0x98 - 0x88];
    Effects effects;
    u8 more[0x820 - 0x98 - sizeof(Effects)];
    unsigned long long motion_flags;
    __declspec(dllexport) int f_525900();
    __declspec(dllexport) int f_52e540();
    __declspec(dllexport) int f_52e6c0();
};
static_assert(__builtin_offsetof(EffectPath, effects) == 0x98 &&
              __builtin_offsetof(EffectPath, motion_flags) == 0x820);
static_assert(__builtin_offsetof(Projectile, effects) == 0xae8 &&
              __builtin_offsetof(Projectile, motion_flags) == 0x6a8);
static_assert(__builtin_offsetof(Projectile, velocity) == 0x65c &&
              __builtin_offsetof(Projectile, direction) == 0x668);
int EffectPath::f_525900() {
    auto &time = effects.select(1)->time;
    int end = effects.select(1)->life;
    if (time.current >= end) {
        motion_flags &= ~(1ull << 2);
        return 1;
    }
    float s = game_speed;
    pace += s * effects.select(1)->shift;
    add_to(velocity, scaled(game_speed, effects.select(1)->acceleration));
    if (float(runtime_abs(velocity.x)) > .0001f || float(runtime_abs(velocity.y)) > .0001f) {
        float result = float(runtime_atan2(double(velocity.y), double(velocity.x)));
        angle = result;
    }
    effects.select(1)->time++;
    return 0;
}

int EffectPath::f_52e540() {
    auto &time = effects.select(10)->time;
    int end = effects.select(10)->life;
    if (time.current >= end) {
        motion_flags &= ~(1ull << 21);
        return 1;
    }
    float s = game_speed;
    pace += s * effects.select(10)->shift;
    add_to(velocity, scaled(game_speed, effects.select(10)->acceleration));
    if (float(runtime_abs(velocity.x)) > .0001f || float(runtime_abs(velocity.y)) > .0001f) {
        float result = float(runtime_atan2(double(velocity.y), double(velocity.x)));
        angle = result;
    }
    effects.select(10)->time++;
    return 0;
}

int EffectPath::f_52e6c0() {
    auto &time = effects.select(1)->time;
    int end = effects.select(1)->life;
    if (time.current >= end) {
        motion_flags &= ~(1ull << 2);
        return 1;
    }
    float s = game_speed;
    pace += s * effects.select(1)->shift;
    add_to(velocity, scaled(game_speed, effects.select(1)->acceleration));
    if (float(runtime_abs(velocity.x)) > .0001f || float(runtime_abs(velocity.y)) > .0001f) {
        float result = float(runtime_atan2(double(velocity.y), double(velocity.x)));
        angle = result;
    }
    effects.select(1)->time++;
    return 0;
}

int Projectile::f_4f0c80() {
    auto &time = effects.select(10)->time;
    int end = effects.select(10)->life;
    if (time.current >= end) {
        motion_flags &= ~(1ull << 21);
        return 1;
    }
    float s = game_speed;
    direction.x += s * effects.select(10)->shift;
    add_to(velocity, scaled(game_speed, effects.select(10)->acceleration));
    if (float(runtime_abs(velocity.x)) > .0001f || float(runtime_abs(velocity.y)) > .0001f) {
        angle = wrap(float(runtime_atan2(double(velocity.y), double(velocity.x))));
        direction.x = length(velocity);
    }
    effects.select(10)->time++;
    return 0;
}

int Projectile::f_4f0eb0() {
    auto &time = effects.select(1)->time;
    int end = effects.select(1)->life;
    if (time.current >= end) {
        motion_flags &= ~(1ull << 2);
        return 1;
    }
    float s = game_speed;
    direction.x += s * effects.select(1)->shift;
    add_to(velocity, scaled(game_speed, effects.select(1)->acceleration));
    if (float(runtime_abs(velocity.x)) > .0001f || float(runtime_abs(velocity.y)) > .0001f) {
        angle = wrap(float(runtime_atan2(double(velocity.y), double(velocity.x))));
        direction.x = length(velocity);
    }
    effects.select(1)->time++;
    return 0;
}
