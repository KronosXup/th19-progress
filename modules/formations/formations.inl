#include <array>
extern "C" {
extern int level_index, mode_index, bonus_index;
}
struct Parameters {
    Byte prefix[0x38];
    int amount;
    Word unused;
    int ticks;
    __declspec(dllexport) __declspec(noinline) void f_4121a0(int value, int duration);
};
struct FormationTable;
extern "C" const FormationTable formation_base;
struct Formation {
    const FormationTable *ops;
    Timer age;
    Motion motion;
    Queue members;
    Timer wait;
    int first, next, last;
    Handle handle;
    int other;
    struct Counts {
        int count, serial;
    } progress;
    int before_mode[2];
    int mode;
    int after_mode[2];
    Identity binding;
    __forceinline void set_table(const FormationTable &t) { ops = &t; }
    __declspec(dllexport) __declspec(noinline) Formation *f_4172e0();
    __declspec(dllexport) __declspec(noinline) int f_417650(int side) {
        assign_time(age, 0);
        binding.attach(side);
        assign_time(wait, -1);
        mode = -1;
        return 0;
    }
    __declspec(noinline) int ready() { return wait.current >= 0; }
    __declspec(noinline) int bind_416fd0(int);
    __declspec(noinline) int bind_419a30(int);
    __declspec(dllexport) __declspec(noinline) int f_420260(int);
    __declspec(dllexport) __declspec(noinline) int f_421ee0(int);
    __declspec(noinline) int bind_423e40(int);
    __declspec(dllexport) __declspec(noinline) int f_428690(int);
    __declspec(dllexport) __declspec(noinline) int f_42b670(int);
    __declspec(noinline) int bind_42e580(int);
    __declspec(noinline) Formation *release_212(unsigned);
    __declspec(noinline) Formation *release_232(unsigned);
    __declspec(noinline) Formation *release_256(unsigned);
    __declspec(noinline) Formation *release_228(unsigned);
    __declspec(noinline) Formation *release_308(unsigned);
    __declspec(noinline) Formation *release_312(unsigned);
    __declspec(noinline) Formation *release_236(unsigned);
    __declspec(noinline) Formation *release_288(unsigned);
    __declspec(noinline) Formation *release_304(unsigned);
};
struct FormationTable {
    Formation *(Formation::*destroy)(unsigned);
    int (Formation::*bind)(int);
    int (Formation::*ready)();
};
static_assert(sizeof(Formation) == 212 && __builtin_offsetof(Formation, members) == 0x60 &&
              __builtin_offsetof(Formation, handle) == 0xa8 &&
              __builtin_offsetof(Formation, binding) == 0xcc);
static_assert(sizeof(FormationTable) == 12);
struct BasicFormation : Formation {
    int started, duration, cooldown, state;
};
struct ShortFormation : BasicFormation {
    int more;
};
struct SmallFormation : BasicFormation {
    int amount, done;
};
struct FormationCountdown : ShortFormation {
    int span, rest[5];
};
struct Trend {
    float start, last, speed, extra, current;
    Timer time;
    int frames, method;
    __forceinline void reset() {
        time.previous = 0;
        time.current = 0;
        time.fraction = 0;
        time.slot = 0;
        start = 0;
        last = 0;
        speed = 0;
        extra = 0;
        current = 0;
        time.flags = 0;
        frames = 0;
        method = 0;
    }
};
struct Delayed : Formation {
    int point[2];
    Trend trend;
    int duration, after[3], limit, spare[5];
};
struct TwoWay : Delayed {
    int extra;
};
struct Opening : Formation {
    Trend trend;
    int initial[2];
    int duration;
    int holding[2];
    int limit, done;
};
struct FinalStage : Formation {
    Trend trend;
    int initial[5];
    int duration;
    int holding[5];
};
static_assert(sizeof(ShortFormation) == 232 && sizeof(BasicFormation) == 228 &&
              sizeof(FormationCountdown) == 256 && sizeof(SmallFormation) == 236);
static_assert(sizeof(Delayed) == 308 && sizeof(TwoWay) == 312 && sizeof(Opening) == 288 &&
              sizeof(FinalStage) == 304);

extern "C" const FormationTable formation_base = {&Formation::release_212, &Formation::f_417650,
                                                  &Formation::ready};
void Parameters::f_4121a0(int value, int duration) {
    mode_index = bounds::clamp(mode_index, 0, 3);
    if (mode_index == 0) {
        bonus_index = bounds::clamp(bonus_index, 0, 999);
        value = int(unsigned(value) + 2u * unsigned(bonus_index));
    }
    amount = value;
    ticks = duration;
}
Formation *Formation::f_4172e0() {
    set_table(formation_base);
    auto &time = age;
    time.previous = 0;
    time.current = 0;
    time.fraction = 0;
    time.slot = 0;
    time.flags = 0;
    motion.reset();
    auto &list = members;
    list.head.object = nullptr;
    list.head.next = nullptr;
    list.head.previous = nullptr;
    list.head.owner = nullptr;
    list.reset(nullptr);
    wait.previous = 0;
    wait.current = 0;
    wait.fraction = 0;
    wait.slot = 0;
    wait.flags = 0;
    first = 0;
    next = 0;
    last = 0;
    handle.v = 0;
    other = 0;
    memset(&progress, 0, sizeof(progress));
    before_mode[0] = 0;
    before_mode[1] = 0;
    mode = 0;
    after_mode[0] = 0;
    after_mode[1] = 0;
    binding.index = 0;
    binding.context = nullptr;
    list.reset(nullptr);
    return this;
}
template <class T, int Default> static __forceinline void configure(T *q) {
    if constexpr (requires { q->started; }) {
        q->started = 0;
        q->duration = 10;
        q->cooldown = 0;
        q->state = 0;
        if constexpr (requires { q->more; })
            q->more = 0;
        if constexpr (requires { q->amount; }) {
            q->amount = 100;
            q->done = 0;
        }
        if constexpr (requires { q->span; }) {
            q->span = Default;
            q->rest[0] = 0;
            q->rest[1] = 0;
            q->rest[2] = 0;
            q->rest[3] = 0;
            q->rest[4] = 0;
        }
    } else {
        if constexpr (requires { q->point; }) {
            q->point[0] = 0;
            q->point[1] = 0;
            q->trend.reset();
            q->duration = 10;
            q->after[0] = 0;
            q->after[1] = 0;
            q->after[2] = 0;
            q->limit = 100;
            q->spare[0] = 0;
            q->spare[1] = 0;
            q->spare[2] = 0;
            q->spare[3] = 0;
            q->spare[4] = 0;
            if constexpr (requires { q->extra; })
                q->extra = 0;
        } else {
            q->trend.reset();
            q->initial[0] = 0;
            q->initial[1] = 0;
            if constexpr (sizeof(q->initial) == 20) {
                q->initial[2] = 0;
                q->initial[3] = 0;
                q->initial[4] = 0;
            }
            q->duration = 10;
            q->holding[0] = 0;
            q->holding[1] = 0;
            if constexpr (sizeof(q->holding) == 20) {
                q->holding[2] = 0;
                q->holding[3] = 0;
                q->holding[4] = 0;
            }
            if constexpr (requires { q->limit; }) {
                q->limit = 100;
                q->done = 0;
            }
        }
    }
}
template <class T, const FormationTable *Methods, int Default>
static __forceinline Formation *make(int side) {
    using U = T;
    Formation *instance;
    bool exists;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<U> pool(&resource);
        auto *raw = pool.allocate(1);
        exists = raw != nullptr;
        U *p = ::new (raw) U;
        p->f_4172e0();
        p->ops = Methods;
        configure<T, Default>(p);
        instance = p;
    }
    if (exists) {
        (instance->*instance->ops->bind)(side);
    }
    return instance;
}
int Formation::bind_416fd0(int side) {
    f_417650(side);
    progress.count = 0;
    progress.serial = 1;
    return 0;
}
int Formation::bind_419a30(int side) {
    f_417650(side);
    progress.count = 0;
    progress.serial = 1;
    std::array<int, 4> values = {30, 30, 30, 30};
    auto *params = static_cast<Parameters *>(binding.context->last[1]);
    level_index = bounds::clamp(level_index, 0, 99999);
    params->f_4121a0(values[level_index], 240);
    return 0;
}
int Formation::f_420260(int side) {
    f_417650(side);
    progress.count = 0;
    progress.serial = 1;
    std::array<int, 4> values = {32, 32, 32, 32};
    auto *params = static_cast<Parameters *>(binding.context->last[1]);
    level_index = bounds::clamp(level_index, 0, 99999);
    params->f_4121a0(values[level_index], 240);
    return 0;
}
int Formation::f_421ee0(int side) {
    f_417650(side);
    progress.count = 0;
    progress.serial = 1;
    std::array<int, 4> values = {10, 14, 16, 20};
    auto *params = static_cast<Parameters *>(binding.context->last[1]);
    level_index = bounds::clamp(level_index, 0, 99999);
    params->f_4121a0(values[level_index], 240);
    return 0;
}
int Formation::bind_423e40(int side) {
    f_417650(side);
    progress.count = 0;
    progress.serial = 1;
    std::array<int, 4> values = {12, 15, 17, 20};
    auto *params = static_cast<Parameters *>(binding.context->last[1]);
    level_index = bounds::clamp(level_index, 0, 99999);
    params->f_4121a0(values[level_index], 240);
    return 0;
}
int Formation::f_428690(int side) {
    f_417650(side);
    progress.count = 0;
    progress.serial = 1;
    std::array<int, 4> values = {30, 30, 30, 30};
    auto *params = static_cast<Parameters *>(binding.context->last[1]);
    level_index = bounds::clamp(level_index, 0, 99999);
    params->f_4121a0(values[level_index], 300);
    return 0;
}
int Formation::f_42b670(int side) {
    f_417650(side);
    progress.count = 0;
    progress.serial = 1;
    static_cast<SmallFormation *>(this)->cooldown = 0;
    return 0;
}
int Formation::bind_42e580(int side) {
    f_417650(side);
    progress.count = 0;
    progress.serial = 1;
    std::array<int, 4> values = {8, 10, 12, 16};
    auto *params = static_cast<Parameters *>(binding.context->last[1]);
    level_index = bounds::clamp(level_index, 0, 99999);
    params->f_4121a0(values[level_index], 300);
    return 0;
}
Formation *Formation::release_212(unsigned flags) {
    ops = &formation_base;
    handle.dispose();
    if (flags & 1)
        release_sized(this, 212);
    return this;
}
Formation *Formation::release_232(unsigned flags) {
    ops = &formation_base;
    handle.dispose();
    if (flags & 1)
        release_sized(this, 232);
    return this;
}
Formation *Formation::release_256(unsigned flags) {
    ops = &formation_base;
    handle.dispose();
    if (flags & 1)
        release_sized(this, 256);
    return this;
}
Formation *Formation::release_228(unsigned flags) {
    ops = &formation_base;
    handle.dispose();
    if (flags & 1)
        release_sized(this, 228);
    return this;
}
Formation *Formation::release_308(unsigned flags) {
    ops = &formation_base;
    handle.dispose();
    if (flags & 1)
        release_sized(this, 308);
    return this;
}
Formation *Formation::release_312(unsigned flags) {
    ops = &formation_base;
    handle.dispose();
    if (flags & 1)
        release_sized(this, 312);
    return this;
}
Formation *Formation::release_236(unsigned flags) {
    ops = &formation_base;
    handle.dispose();
    if (flags & 1)
        release_sized(this, 236);
    return this;
}
Formation *Formation::release_288(unsigned flags) {
    ops = &formation_base;
    handle.dispose();
    if (flags & 1)
        release_sized(this, 288);
    return this;
}
Formation *Formation::release_304(unsigned flags) {
    ops = &formation_base;
    handle.dispose();
    if (flags & 1)
        release_sized(this, 304);
    return this;
}
extern "C" const FormationTable role_53ded0 = {&Formation::release_232, &Formation::bind_416fd0,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_53ded0(int side) {
    return make<ShortFormation, &role_53ded0, 100>(side);
}
extern "C" const FormationTable role_53e760 = {&Formation::release_256, &Formation::bind_419a30,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_53e760(int side) {
    return make<FormationCountdown, &role_53e760, 30>(side);
}
extern "C" const FormationTable role_541280 = {&Formation::release_228, &Formation::bind_416fd0,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_541280(int side) {
    return make<BasicFormation, &role_541280, 100>(side);
}
extern "C" const FormationTable role_541db0 = {&Formation::release_256, &Formation::bind_416fd0,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_541db0(int side) {
    return make<FormationCountdown, &role_541db0, 100>(side);
}
extern "C" const FormationTable role_542190 = {&Formation::release_308, &Formation::bind_416fd0,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_542190(int side) { return make<Delayed, &role_542190, 100>(side); }
extern "C" const FormationTable role_542570 = {&Formation::release_308, &Formation::f_420260,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_542570(int side) { return make<Delayed, &role_542570, 100>(side); }
extern "C" const FormationTable role_5429c0 = {&Formation::release_312, &Formation::f_421ee0,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_5429c0(int side) { return make<TwoWay, &role_5429c0, 100>(side); }
extern "C" const FormationTable role_542dc0 = {&Formation::release_236, &Formation::bind_423e40,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_542dc0(int side) {
    return make<SmallFormation, &role_542dc0, 100>(side);
}
extern "C" const FormationTable role_543200 = {&Formation::release_288, &Formation::bind_416fd0,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_543200(int side) { return make<Opening, &role_543200, 100>(side); }
extern "C" const FormationTable role_5435b0 = {&Formation::release_236, &Formation::bind_416fd0,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_5435b0(int side) {
    return make<SmallFormation, &role_5435b0, 100>(side);
}
extern "C" const FormationTable role_543940 = {&Formation::release_236, &Formation::f_428690,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_543940(int side) {
    return make<SmallFormation, &role_543940, 100>(side);
}
extern "C" const FormationTable role_543c90 = {&Formation::release_236, &Formation::bind_416fd0,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_543c90(int side) {
    return make<SmallFormation, &role_543c90, 100>(side);
}
extern "C" const FormationTable role_544030 = {&Formation::release_236, &Formation::f_42b670,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_544030(int side) {
    return make<SmallFormation, &role_544030, 100>(side);
}
extern "C" const FormationTable role_544360 = {&Formation::release_236, &Formation::bind_416fd0,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_544360(int side) {
    return make<SmallFormation, &role_544360, 100>(side);
}
extern "C" const FormationTable role_5446b0 = {&Formation::release_304, &Formation::bind_42e580,
                                               &Formation::ready};
__declspec(dllexport) Formation *f_5446b0(int side) { return make<FinalStage, &role_5446b0, 100>(side); }