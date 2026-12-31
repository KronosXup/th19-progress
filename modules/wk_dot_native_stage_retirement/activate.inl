static_assert(__builtin_offsetof(Profile, strength) == 0x8c && __builtin_offsetof(DropSide, player) == 4 &&
              __builtin_offsetof(DropSide, profile) == 0x2c);
static_assert(__builtin_offsetof(Object, stretch) == 0x54 &&
              __builtin_offsetof(ClockExtension160, scale) == 0x6c);

static __forceinline int strength(Profile *profile) {
    int &x = profile->strength;
    return x = bounds::clamp(x, 0, 200);
}
template <int Frames, int Curve> static __forceinline void begin_scale(FloatLine &s) {
    s.frames = Frames;
    s.method = Curve;
    s.first = 1.f;
}
static __forceinline void begin_cross(FloatLine &s, float v) {
    s.frames = 30;
    s.method = 6;
    s.first = 1.f;
    s.current = 1.f;
    s.last = v;
}
int ClockExtension160::support_416d50() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {15, -1});
    effect = h;
    begin_scale<20, 4>(scale);
    int count = strength(binding.context->profile);
    scale.last = float(count) * 64.f / 100.f;
    assign_time(scale.time, 0);
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    return 0;
}
int ClockExtension160::support_417840() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {15, -1});
    effect = h;
    begin_scale<20, 4>(scale);
    int count = strength(binding.context->profile);
    scale.last = float(count) * 14.f / 100.f;
    assign_time(scale.time, 0);
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    movement.pos.y = 0.f;
    factor = 1.f;
    return 0;
}
int ClockExtension160::support_4184a0() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {16, -1});
    effect = h;
    begin_scale<60, 2>(scale);
    int count = strength(binding.context->profile);
    scale.last = float(count) * 128.f / 100.f;
    assign_time(scale.time, 0);
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    assign_time(age, 0);
    return 0;
}
int ClockExtension160::support_419360() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {11, -1});
    effect = h;
    int count = strength(binding.context->profile);
    begin_cross(scale, float(count) * 30.f / 100.f);
    assign_time(scale.time, 0);
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    assign_time(age, 0);
    return 0;
}
int ClockExtension160::support_41b920() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {11, -1});
    effect = h;
    begin_scale<30, 6>(scale);
    int count = strength(binding.context->profile);
    scale.last = float(count) * 48.f / 100.f;
    assign_time(scale.time, 0);
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    assign_time(age, 0);
    return 0;
}
