// An owner retains the active object at +14. The constant selection array is
// supplied by this client in the original logical order, including its empty end.
struct AttackGate : AttackControl {
    Timer clock;
    unsigned before[2];
    int which;
    DropSide *context;
    __declspec(dllexport) bool eligible();
    __declspec(dllexport) int support_4ed7d0();
};
static_assert(__builtin_offsetof(AttackGate, clock) == 0x1c &&
              __builtin_offsetof(AttackGate, which) == 0x38 &&
              __builtin_offsetof(AttackGate, context) == 0x3c);
bool AttackGate::eligible() {
    int &n = context->profile->active;
    n = bounds::clamp(n, 0, 10);
    if (n <= 0)
        return false;
    if (active == 1)
        return false;
    if (!scene || scene->screen)
        return false;
    if (!context->focus_gate)
        return false;
    if (!context->focus_gate->available)
        return false;
    return true;
}
using AttackFactory = SideAttack *(__cdecl *)(int);
extern "C" const AttackFactory attack_factories[20];
int AttackGate::support_4ed7d0() {
    if (auto *previous = object) {
        (previous->*previous->ops->destroy)(0);
        return_storage(previous);
    }
    object = nullptr;
    auto &character = context->profile->character;
    character = bounds::clamp(character, 0, 19);
    object = attack_factories[character](which);
    active = 1;
    assign_time(clock, 0);
    object->remember_initial();
    context->profile->spend();
    return 0;
}
static __forceinline void prepare_line(FloatLine &v) {
    v.time.previous = 0;
    v.time.current = 0;
    v.time.fraction = 0.f;
    v.time.slot = 0;
    v.first = 0.f;
    v.last = 0.f;
    v.a = 0.f;
    v.b = 0.f;
    v.current = 0.f;
    v.time.flags = 0;
    v.frames = 0;
    v.method = 0;
}
template <class T, const AttackOperations *Ops> static __forceinline SideAttack *make_attack(int side) {
    SideAttack *out;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<T> allocator(&resource);
        void *storage = allocator.allocate(1);
        clear_bytes(storage, 0, sizeof(T));
        T *value = ::new (storage) T;
        SideAttack *initialized = value->support_417520();
        value->ops = Ops;
        prepare_line(value->scale);
        if constexpr (requires { value->second; })
            prepare_line(value->second);
        value->current = 0.f;
        if constexpr (requires { value->direction; })
            value->direction.value = 0.f;
        if constexpr (requires { value->extra; })
            value->extra = 0;
        if constexpr (requires { value->spare_amount; })
            value->spare_amount = 0;
        if constexpr (requires { value->follow; }) {
            using Handles = Handle[2];
            ::new (value->follow) Handles{};
        }
        if constexpr (requires { value->trail; })
            for (auto &v : value->trail)
                v = Vec(0.f, 0.f, 0.f);
        if constexpr (requires { value->heading; })
            value->heading.value = 0.f;
        out = initialized;
    }
    if (out)
        (out->*out->ops->begin)(side);
    return out;
}
__declspec(dllexport) __declspec(noinline) SideAttack *support_53c280(int side) {
    return make_attack<SideEffect300, &event_53c7d0>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *support_53d7a0(int side) {
    return make_attack<SideEffect252, &event_53dc50>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *make_53e5c0(int side) {
    return make_attack<SideEffect300, &event_417f10>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *make_53e990(int side) {
    return make_attack<SideEffect252, &event_418e60>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *support_53f820(int side) {
    return make_attack<SideEffect308, &event_53fe30>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *make_540910(int side) {
    return make_attack<SideEffect300, &event_540f00>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *support_541980(int side) {
    return make_attack<SideEffect300, &event_41b5c0>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *support_542080(int side) {
    return make_attack<SideEffect252, &event_41bf70>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *make_542450(int side) {
    return make_attack<SideEffect252, &event_41d650>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *make_542860(int side) {
    return make_attack<SideEffect296, &event_41ed00>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *make_542c90(int side) {
    return make_attack<SideEffect256, &event_420c80>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *support_543050(int side) {
    return make_attack<SideEffect312, &event_4228b0>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *support_543490(int side) {
    return make_attack<SideEffect256, &event_4244f0>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *make_5437e0(int side) {
    return make_attack<SideEffect288, &event_4259e0>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *support_543b60(int side) {
    return make_attack<SideEffect260, &event_427020>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *support_543ed0(int side) {
    return make_attack<SideEffect292, &event_428d60>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *support_544230(int side) {
    return make_attack<SideEffect260, &event_42a910>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *make_544570(int side) {
    return make_attack<SideEffect260, &event_42bd50>(side);
}
__declspec(dllexport) __declspec(noinline) SideAttack *make_5449f0(int side) {
    return make_attack<SideEffect312, &event_42cf70>(side);
}
extern "C" const AttackFactory attack_factories[20] = {
    &support_53c280, &support_53d7a0,    &make_53e5c0, &make_53e990, &support_53f820,    &make_540910, &support_541980,
    &support_542080, &make_542450, &make_542860, &make_542c90, &support_543050,    &support_543490,    &make_5437e0,
    &support_543b60, &support_543ed0,    &support_544230,    &make_544570, &make_5449f0, nullptr};
