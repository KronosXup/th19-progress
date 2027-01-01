extern "C" void *__cdecl clear_bytes(void *, int, unsigned);
template <const ClockOps *Methods> struct BoundEffect : ClockExtension160 {
    __forceinline BoundEffect() {
        clear_bytes(this, 0, sizeof(*this));
        age.begin();
        movement.reset();
        effect.v = 0;
        scale.time.previous = 0;
        scale.time.current = 0;
        scale.time.fraction = 0.f;
        scale.time.slot = 0;
        binding.attach(0);
        ops = Methods;
        scale.first = 0;
        scale.last = 0;
        scale.a = 0;
        scale.b = 0;
        scale.current = 0;
        scale.time.flags = 0;
        scale.frames = 0;
        scale.method = 0;
        factor = 0;
    }
};
template <const ClockOps *Methods> struct EffectValue : BoundEffect<Methods> {
    __forceinline EffectValue() : BoundEffect<Methods>() {}
};
template <const ClockOps *Methods> __forceinline SideClock *make_effect(int side) {
    using Effect = EffectValue<Methods>;
    static_assert(sizeof(Effect) == 0xa0);
    SideClock *result;
    {
        debug_memory_resource resource;
        void *slot = resource.allocate(sizeof(Effect), alignof(Effect));
        result = ::new (slot) Effect();
    }
    if (result) {
        (result->*result->ops->bind)(side);
    }
    return result;
}

extern "C" const ClockOps role_416e80 = {
    static_cast<SideClock *(SideClock::*)(unsigned)>(&ClockExtension160::support_417090),
    &SideClock::support_4177d0,
    {static_cast<int (SideClock::*)()>(&ClockExtension160::support_416d50),
     static_cast<int (SideClock::*)()>(&ClockExtension160::support_416e80), &SideClock::idle, &SideClock::idle,
     &SideClock::dispose_effect},
    nullptr,
    nullptr,
    &SideClock::support_401f20,
    &SideClock::dispose_effect};
__declspec(dllexport) SideClock *support_53c140(int side) { return make_effect<&role_416e80>(side); }
int ClockExtension160::support_416e80() {
    float v = scale.support_402c30();
    if (auto *p = animation->lookup(effect)) {
        p->stretch.x = v;
        p->stretch.y = v;
    }

    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));

    if (auto *p = animation->lookup(effect))
        p->world = movement.pos;
    factor = v;
    age++;
    return 0;
}

extern "C" const ClockOps role_417980 = {
    static_cast<SideClock *(SideClock::*)(unsigned)>(&ClockExtension160::support_417090),
    &SideClock::support_4177d0,
    {static_cast<int (SideClock::*)()>(&ClockExtension160::support_417840),
     static_cast<int (SideClock::*)()>(&ClockExtension160::support_417980), &SideClock::idle, &SideClock::idle,
     &SideClock::dispose_effect},
    nullptr,
    nullptr,
    &SideClock::support_401f20,
    &SideClock::dispose_effect};
__declspec(dllexport) SideClock *support_53d660(int side) { return make_effect<&role_417980>(side); }
int ClockExtension160::support_417980() {
    float v = scale.support_402c30();
    if (auto *p = animation->lookup(effect)) {
        p->stretch.x = v;
        p->stretch.y = 1.f;
    }

    movement.baseline(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    if (auto *p = animation->lookup(effect))
        p->world = movement.pos;
    factor = v;
    age++;
    return 0;
}

extern "C" const ClockOps role_418600 = {
    static_cast<SideClock *(SideClock::*)(unsigned)>(&ClockExtension160::support_417090),
    &SideClock::support_4177d0,
    {static_cast<int (SideClock::*)()>(&ClockExtension160::support_4184a0),
     static_cast<int (SideClock::*)()>(&ClockExtension160::support_418600), &SideClock::idle, &SideClock::idle,
     &SideClock::dispose_effect},
    nullptr,
    nullptr,
    &SideClock::support_401f20,
    &SideClock::dispose_effect};
__declspec(dllexport) SideClock *support_53e480(int side) { return make_effect<&role_418600>(side); }
int ClockExtension160::support_418600() {
    float v = scale.support_402c30();
    if (auto *p = animation->lookup(effect)) {
        p->stretch.x = v;
        p->stretch.y = 1.f;
    }
    factor = v;
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));

    if (auto *p = animation->lookup(effect))
        p->world = movement.pos;

    age++;
    return 0;
}

extern "C" const ClockOps role_4194d0 = {
    static_cast<SideClock *(SideClock::*)(unsigned)>(&ClockExtension160::support_417090),
    &SideClock::support_4177d0,
    {static_cast<int (SideClock::*)()>(&ClockExtension160::support_419360),
     static_cast<int (SideClock::*)()>(&ClockExtension160::support_4194d0), &SideClock::idle, &SideClock::idle,
     &SideClock::dispose_effect},
    nullptr,
    nullptr,
    &SideClock::support_401f20,
    &SideClock::dispose_effect};
__declspec(dllexport) SideClock *support_53e850(int side) { return make_effect<&role_4194d0>(side); }
int ClockExtension160::support_4194d0() {
    float v = scale.support_402c30();
    if (auto *p = animation->lookup(effect)) {
        p->stretch.x = v;
        p->stretch.y = v;
    }
    factor = v;
    movement.set(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));

    if (auto *p = animation->lookup(effect))
        p->world = movement.pos;

    age++;
    return 0;
}

extern "C" const ClockOps role_41ba80 = {
    static_cast<SideClock *(SideClock::*)(unsigned)>(&ClockExtension160::support_417090),
    &SideClock::support_4177d0,
    {static_cast<int (SideClock::*)()>(&ClockExtension160::support_41b920),
     static_cast<int (SideClock::*)()>(&ClockExtension160::support_41ba80), &SideClock::idle, &SideClock::idle,
     &SideClock::dispose_effect},
    nullptr,
    nullptr,
    &SideClock::support_401f20,
    &SideClock::dispose_effect};
__declspec(dllexport) SideClock *support_541840(int side) { return make_effect<&role_41ba80>(side); }
int ClockExtension160::support_41ba80() {
    float v = scale.support_402c30();
    if (auto *p = animation->lookup(effect)) {
        p->stretch.x = v;
        p->stretch.y = 1.f;
    }
    factor = v;
    movement.raise_line(*reinterpret_cast<const Vec *>(binding.context->player + 0x68c));
    if (auto *p = animation->lookup(effect))
        p->world = movement.pos;

    age++;
    return 0;
}
