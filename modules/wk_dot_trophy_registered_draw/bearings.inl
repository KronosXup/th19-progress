template <int Frames, int Curve>
static __forceinline void begin_bearing(FloatLine &s, float v, float Initial) {
    s.frames = Frames;
    s.method = Curve;
    s.first = Initial;
    s.current = Initial;
    s.last = v;
}
static_assert(__builtin_offsetof(ClockExtension160, scale) == 0x6c);
static_assert(__builtin_offsetof(ClockExtension168, scale) == 0x6c);
static_assert(__builtin_offsetof(ClockExtension168, direction) == 164);
static_assert(__builtin_offsetof(ClockExtension172, scale) == 0x6c);
static_assert(__builtin_offsetof(ClockExtension172, direction) == 168);
static_assert(__builtin_offsetof(ClockExtension212, scale) == 0x6c);
static_assert(__builtin_offsetof(ClockExtension220, scale) == 0x6c);
static_assert(__builtin_offsetof(ClockExtension220, direction) == 216);
static_assert(__builtin_offsetof(ClockExtension292, scale) == 0x6c);
// Each concrete release method preserves its declared return type.
template <typename Release> struct BearingMethods {
    Release drop;
    int (SideClock::*bind)(int);
    int (SideClock::*actions[5])();
    int (SideClock::*pair)(int, int);
    int (SideClock::*quad)(int, int, int, int);
    bool (SideClock::*check)();
    int (SideClock::*clear)();
};
extern "C" __declspec(dllexport) const BearingMethods<decltype(&ClockExtension212::support_41aa90)>
    bearing_41a280 = {&ClockExtension212::support_41aa90,
                      &SideClock::support_4177d0,
                      {static_cast<int (SideClock::*)()>(&ClockExtension212::support_41a280), nullptr,
                       &SideClock::idle, &SideClock::idle, &SideClock::dispose_effect},
                      nullptr,
                      nullptr,
                      &SideClock::support_401f20,
                      &SideClock::dispose_effect};
static_assert(sizeof(bearing_41a280) == 44);
int ClockExtension212::support_41a280() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {11, -1});
    effect = h;
    {
        begin_scale<30, 3>(scale);
        int count = strength(binding.context->profile);
        scale.last = float(count) * 32.f / 100.f;
        assign_time(scale.time, 0);
    }
    {
        begin_scale<30, 3>(second);
        int count = strength(binding.context->profile);
        second.last = float(count) * 32.f / 100.f;
        assign_time(second.time, 0);
    }
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    assign_time(age, 0);
    return 0;
}
extern "C" __declspec(dllexport) const BearingMethods<decltype(&ClockExtension292::support_41d620)>
    bearing_41c530 = {&ClockExtension292::support_41d620,
                      &SideClock::support_4177d0,
                      {static_cast<int (SideClock::*)()>(&ClockExtension292::support_41c530), nullptr, nullptr,
                       &SideClock::idle, &SideClock::dispose_effect},
                      nullptr,
                      nullptr,
                      nullptr,
                      nullptr};
static_assert(sizeof(bearing_41c530) == 44);
int ClockExtension292::support_41c530() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {13, -1});
    effect = h;
    {
        int count = strength(binding.context->profile);
        begin_bearing<10, 6>(scale, float(count) * 50.f / 100.f, 1.f);
        assign_time(scale.time, 0);
    }
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    const float &x = *reinterpret_cast<const float *>(binding.context->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -pi / 2.f - (pi / 180.f) * 6.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 6.f - pi / 2.f;
    else
        theta = -pi / 2.f;
    movement.heading.value = wrap(theta);
    movement.speed = 1.f;
    assign_time(age, 0);
    return 0;
}
extern "C" __declspec(dllexport) const BearingMethods<decltype(&ClockExtension168::support_41ecd0)>
    bearing_41dba0 = {&ClockExtension168::support_41ecd0,
                      &SideClock::support_4177d0,
                      {static_cast<int (SideClock::*)()>(&ClockExtension168::support_41dba0), nullptr,
                       &SideClock::idle, &SideClock::idle, &SideClock::dispose_effect},
                      nullptr,
                      nullptr,
                      &SideClock::support_401f20,
                      &SideClock::dispose_effect};
static_assert(sizeof(bearing_41dba0) == 44);
int ClockExtension168::support_41dba0() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {8, -1});
    effect = h;
    {
        int count = strength(binding.context->profile);
        begin_bearing<10, 6>(scale, float(count) * 50.f / 100.f, 1.f);
        assign_time(scale.time, 0);
    }
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    const float &x = *reinterpret_cast<const float *>(binding.context->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    movement.heading.value = wrap(direction.value);
    movement.speed = 0.f;
    assign_time(age, 0);
    return 0;
}
extern "C" __declspec(dllexport) const BearingMethods<decltype(&ClockExtension168::support_41ecd0)>
    bearing_421210 = {&ClockExtension168::support_41ecd0,
                      &SideClock::support_4177d0,
                      {static_cast<int (SideClock::*)()>(&ClockExtension168::support_421210), nullptr,
                       &SideClock::idle, &SideClock::idle, &SideClock::dispose_effect},
                      nullptr,
                      nullptr,
                      &SideClock::support_401f20,
                      &SideClock::dispose_effect};
static_assert(sizeof(bearing_421210) == 44);
int ClockExtension168::support_421210() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {13, -1});
    effect = h;
    {
        int count = strength(binding.context->profile);
        begin_bearing<10, 4>(scale, float(count) * 88.f / 100.f, 1.f);
        assign_time(scale.time, 0);
    }
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    const float &x = *reinterpret_cast<const float *>(binding.context->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    movement.heading.value = wrap(direction.value);
    movement.speed = 0.f;
    assign_time(age, 0);
    return 0;
}
extern "C" __declspec(dllexport) const BearingMethods<decltype(&ClockExtension220::support_424490)>
    bearing_4231f0 = {&ClockExtension220::support_424490,
                      &SideClock::support_4177d0,
                      {static_cast<int (SideClock::*)()>(&ClockExtension220::support_4231f0), nullptr,
                       &SideClock::idle, &SideClock::idle, &SideClock::dispose_effect},
                      nullptr,
                      nullptr,
                      &SideClock::support_401f20,
                      &SideClock::dispose_effect};
static_assert(sizeof(bearing_4231f0) == 44);
int ClockExtension220::support_4231f0() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {14, -1});
    effect = h;
    {
        int count = strength(binding.context->profile);
        begin_bearing<10, 4>(second, float(count) * 32.f / 100.f, 1.f);
        assign_time(second.time, 0);
    }
    {
        int count = strength(binding.context->profile);
        begin_bearing<10, 4>(scale, float(count) * 96.f / 100.f, 1.f);
        assign_time(scale.time, 0);
    }
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    const float &x = *reinterpret_cast<const float *>(binding.context->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    movement.heading.value = wrap(direction.value);
    movement.speed = 0.f;
    assign_time(age, 0);
    return 0;
}
extern "C" __declspec(dllexport) const BearingMethods<decltype(&ClockExtension168::support_41ecd0)>
    bearing_424930 = {&ClockExtension168::support_41ecd0,
                      &SideClock::support_4177d0,
                      {static_cast<int (SideClock::*)()>(&ClockExtension168::support_424930), nullptr,
                       &SideClock::idle, &SideClock::idle, &SideClock::dispose_effect},
                      nullptr,
                      nullptr,
                      &SideClock::support_401f20,
                      &SideClock::dispose_effect};
static_assert(sizeof(bearing_424930) == 44);
int ClockExtension168::support_424930() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {15, -1});
    effect = h;
    {
        int count = strength(binding.context->profile);
        begin_bearing<600, 0>(scale, float(count) * 600.f / 100.f, 16.f);
        assign_time(scale.time, 0);
    }
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    const float &x = *reinterpret_cast<const float *>(binding.context->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    movement.heading.value = wrap(direction.value);
    movement.speed = 0.f;
    assign_time(age, 0);
    return 0;
}
extern "C" __declspec(dllexport) const BearingMethods<decltype(&ClockExtension172::support_428d00)>
    bearing_4276c0 = {&ClockExtension172::support_428d00,
                      &SideClock::support_4177d0,
                      {static_cast<int (SideClock::*)()>(&ClockExtension172::support_4276c0), nullptr,
                       &SideClock::idle, &SideClock::idle, &SideClock::dispose_effect},
                      nullptr,
                      nullptr,
                      &SideClock::support_401f20,
                      &SideClock::dispose_effect};
static_assert(sizeof(bearing_4276c0) == 44);
int ClockExtension172::support_4276c0() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {10, -1});
    effect = h;
    {
        int count = strength(binding.context->profile);
        begin_bearing<10, 4>(scale, float(count) * 32.f / 100.f, 1.f);
        assign_time(scale.time, 0);
    }
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    const float &x = *reinterpret_cast<const float *>(binding.context->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    movement.heading.value = wrap(direction.value);
    movement.speed = 0.f;
    assign_time(age, 0);
    return 0;
}
extern "C" __declspec(dllexport) const BearingMethods<decltype(&ClockExtension160::support_417090)>
    bearing_42b0f0 = {&ClockExtension160::support_417090,
                      &SideClock::support_4177d0,
                      {static_cast<int (SideClock::*)()>(&ClockExtension160::support_42b0f0), nullptr,
                       &SideClock::idle, &SideClock::idle, &SideClock::dispose_effect},
                      nullptr,
                      nullptr,
                      &SideClock::support_401f20,
                      &SideClock::dispose_effect};
static_assert(sizeof(bearing_42b0f0) == 44);
int ClockExtension160::support_42b0f0() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {10, -1});
    effect = h;
    {
        int count = strength(binding.context->profile);
        begin_bearing<10, 4>(scale, float(count) * 56.f / 100.f, 1.f);
        assign_time(scale.time, 0);
    }
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    movement.speed = 0.f;
    assign_time(age, 0);
    return 0;
}
extern "C" __declspec(dllexport) const BearingMethods<decltype(&ClockExtension168::support_41ecd0)>
    bearing_42c530 = {&ClockExtension168::support_41ecd0,
                      &SideClock::support_4177d0,
                      {static_cast<int (SideClock::*)()>(&ClockExtension168::support_42c530), nullptr,
                       &SideClock::idle, &SideClock::idle, &SideClock::dispose_effect},
                      nullptr,
                      nullptr,
                      &SideClock::support_401f20,
                      &SideClock::dispose_effect};
static_assert(sizeof(bearing_42c530) == 44);
int ClockExtension168::support_42c530() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {12, -1});
    effect = h;
    {
        int count = strength(binding.context->profile);
        begin_bearing<30, 4>(scale, float(count) * 120.f / 100.f, 1.f);
        assign_time(scale.time, 0);
    }
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    const float &x = *reinterpret_cast<const float *>(binding.context->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 14.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 14.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    movement.heading.value = wrap(direction.value);
    movement.speed = 0.f;
    assign_time(age, 0);
    return 0;
}
extern "C" __declspec(dllexport) const BearingMethods<decltype(&ClockExtension220::support_424490)>
    bearing_42dc80 = {&ClockExtension220::support_424490,
                      &SideClock::support_4177d0,
                      {static_cast<int (SideClock::*)()>(&ClockExtension220::support_42dc80), nullptr,
                       &SideClock::idle, &SideClock::idle, &SideClock::dispose_effect},
                      nullptr,
                      nullptr,
                      &SideClock::support_401f20,
                      &SideClock::dispose_effect};
static_assert(sizeof(bearing_42dc80) == 44);
int ClockExtension220::support_42dc80() {
    effect.dispose();
    Handle h;
    auto *library = *reinterpret_cast<Bank **>(binding.context->player + 0x44);
    create_at_layer(library, &h, library->number, {11, -1});
    effect = h;
    {
        int count = strength(binding.context->profile);
        begin_bearing<20, 4>(scale, float(count) * 128.f / 100.f, 1.f);
        assign_time(scale.time, 0);
    }
    {
        int count = strength(binding.context->profile);
        begin_bearing<20, 4>(second, float(count) * 64.f / 100.f, 1.f);
        assign_time(second.time, 0);
    }
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    const float &x = *reinterpret_cast<const float *>(binding.context->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 16.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 16.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    movement.heading.value = wrap(direction.value);
    movement.speed = 0.f;
    assign_time(age, 0);
    return 0;
}
