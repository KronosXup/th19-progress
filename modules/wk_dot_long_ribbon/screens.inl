extern "C" const ScreenOps common_ops = {&ScreenEffect::base_release, &ScreenEffect::enable,
                                         &ScreenEffect::disable};
extern "C" const ScreenOps screen_ops = {&ScreenEffect::support_402510, &ScreenEffect::enable,
                                         &ScreenEffect::disable};
ScreenEffect *ScreenEffect::base_release(unsigned mode) {
    ops = &common_ops;
    if (mode & 1)
        release_sized(this, 16);
    return this;
}
void ScreenEffect::enable() {
    if (update)
        update->flags |= 2;
    if (draw)
        draw->flags |= 2;
}
void ScreenEffect::disable() {
    if (update)
        update->flags &= ~2u;
    if (draw)
        draw->flags &= ~2u;
}
ScreenEffect *ScreenEffect::support_402480() {
    static_cast<volatile u32 &>(flags) = 0;
    flags |= 2;
    age.previous = 0;
    age.current = 0;
    age.fraction = 0.f;
    age.slot = 0;
    update = nullptr;
    draw = nullptr;
    ops = &screen_ops;
    type = 0;
    opaque = 0;
    alpha = 0;
    duration = 0;
    first = 0;
    second = 0;
    last = 0;
    phase = 0;
    age.flags = 0;
    side = 0;
    return this;
}
ScreenEffect *ScreenEffect::support_402510(unsigned mode) {
    support_4b9c50();
    if (mode & 1)
        release_sized(this, sizeof(*this));
    return this;
}
static __forceinline void remove_screen_task(Manager *mgr, Task *task) {
    if (task) {
        ScopedLock scope(chain_lock);
        mgr->remove(task);
    }
}
void ScreenEffect::support_4b9c50() noexcept {
    ops = &screen_ops;
    remove_screen_task(chain_manager, update);
    remove_screen_task(chain_manager, draw);
    ops = &common_ops;
}
using EffectCall = int(__cdecl *)(ScreenEffect *);
static __forceinline Task *watch_linked(EffectCall method, ScreenEffect *instance) {
    Task *t = Chain::create_entry(reinterpret_cast<Handler>(method));
    t->flags |= 2;
    t->argument = instance;
    Chain::insert_update(t, 24);
    return t;
}

static __forceinline Task *watch_update(EffectCall method, ScreenEffect *instance) {
    Task *t = Chain::create_entry(reinterpret_cast<Handler>(method));
    t->argument = instance;
    t->flags |= 2;
    Chain::insert_update(t, 24);
    return t;
}
static __forceinline Task *watch_draw(EffectCall method, ScreenEffect *instance, int priority) {
    Task *t = Chain::create_entry(reinterpret_cast<Handler>(method));
    t->argument = instance;
    t->flags |= 2;
    Chain::insert_draw(t, priority);
    return t;
}
void ScreenEffect::support_4b9d40(int kind, int limit, int a, int b, int, int priority) {
    switch (kind) {
    case 0:
        update = watch_update(support_4bab60, this);
        draw = watch_draw(support_4ba880, this, priority);
        break;
    case 1:
        update = watch_update(support_4ba250, this);
        break;
    case 2:
        update = watch_update(support_4ba7f0, this);
        draw = watch_draw(support_4ba790, this, priority);
        break;
    case 3:
        alpha = 255;
        update = watch_update(support_4bab60, this);
        draw = watch_draw(support_4ba790, this, priority);
        break;
    case 5:
        update = watch_update(support_4ba7f0, this);
        draw = watch_draw(support_4ba880, this, priority);
        break;
    case 4:
        update = watch_linked(support_4ba520, this);
        draw = watch_draw(support_4ba490, this, priority);
        break;
    case 6:
        update = watch_update(support_4ba700, this);
        draw = watch_draw(support_4ba670, this, priority);
        break;
    case 7:
        update = watch_linked(support_4ba700, this);
        draw = watch_draw(support_4ba5f0, this, priority);
        break;
    case 8:
        update = watch_update(support_4ba010, this);
        break;
    case 9:
        update = watch_update(support_4ba6d0, this);
        draw = watch_draw(support_4ba670, this, priority);
        break;
    }
    update->auxiliary = support_4b9fa0;
    Clock &timer = age;
    timer.assign(0);
    duration = limit;
    first = a;
    type = kind;
    second = b;
    last = 0;
}
__declspec(noinline) ScreenEffect *__cdecl support_4b9f00(int kind, int limit, int a, int b, int unused,
                                                    int priority, int side) {
    ScreenEffect *value;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<ScreenEffect> pool(&resource);
        value = pool.allocate(1);
        value->support_402480();
    }
    if (!value)
        return nullptr;
    value->side = side;
    value->support_4b9d40(kind, limit, a, b, unused, priority);
    return value;
}

struct ScreenRequest {
    int kind, duration, first, second, spare, priority, side;
};
extern "C" __declspec(dllexport) ScreenEffect *__cdecl request_effect(const ScreenRequest *request) {
    return support_4b9f00(request->kind, request->duration, request->first, request->second, request->spare,
                    request->priority, request->side);
}
