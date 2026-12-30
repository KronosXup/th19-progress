extern "C" __declspec(noreturn) void __fastfail(unsigned);
#include "arena.h"
struct Disposable { virtual void finish(int) = 0; };
#include "arena.inl"
#include "chain.inl"
#include "release.inl"
#include "cpu_types.h"
#include "hit_start.inl"

struct TaskOwner {
    unsigned flags;
    Task *update, *draw;
    Moment age;
    inline TaskOwner() {
        static_cast<volatile unsigned &>(flags) = 0;
        flags |= 2;
        age.previous = 0;
        age.current = 0;
        age.fraction = 0;
        age.slot = 0;
        update = nullptr;
        draw = nullptr;
    }
};
struct CPUController : TaskOwner, Disposable {
    Vec position;
    Navigator *navigator;
    StoryState *story;
    int bias, frames, side;
    Side *context;

    inline CPUController() {
        age.flags = 0;
        position.x = 0.f;
        position.y = 0.f;
        position.z = 0.f;
        navigator = nullptr;
        story = nullptr;
        bias = 0;
        frames = 0;
        side = 0;
        context = nullptr;
    }
    void finish(int mode) override;
    virtual void pause() {
        update->flags |= 2;
        draw->flags |= 2;
    }
    virtual void resume() {
        if (update) update->flags &= ~2u;
        if (draw) draw->flags &= ~2u;
    }
    __declspec(dllexport) int f_4fb6f0(int player);
};
static_assert(sizeof(CPUController)==0x48 && __builtin_offsetof(CPUController,story)==0x34 &&
              __builtin_offsetof(CPUController,side)==0x40);

void CPUController::finish(int mode) {
    // Cleanup is not a normal registration operation.
    if (update) {
        ScopedLock scope(chain_lock);
        chain_manager->remove(update);
    }
    if (draw) {
        ScopedLock scope(chain_lock);
        chain_manager->remove(draw);
    }
    if (navigator || story) __fastfail(7);
    if (mode & 1) ::operator delete(this, sizeof(*this));
}
extern "C" __declspec(dllexport) int __cdecl cpu_draw(void *receiver) {
    auto *owner=static_cast<CPUController *>(receiver);
    animation->pool=owner->side;
    return 1;
}

template<typename T> inline T *create_role() {
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<T> allocator(&resource);
    return allocator.new_object<T>();
}
template<typename T> inline T *create_hit() {
    debug_memory_resource resource;
    auto *storage=resource.allocate(sizeof(T),alignof(T));
    clear_bytes(storage,0,sizeof(T));
    return ::new (storage) T;
}
__declspec(dllexport) CPUController *__fastcall f_4fb430(int side) {
    auto *cpu=create_role<CPUController>();
    if (!cpu) return nullptr;
    if (cpu->f_4fb6f0(side)) {
        release_cpu(cpu);
        return nullptr;
    }
    return cpu;
}

int CPUController::f_4fb6f0(int player) {
    side=player;
    auto *owner=&sides[player];
    context=owner;
    Navigator *policy;
    auto &character=owner->info->character;
    switch (character=bounds::clamp(character,0,19)) {
    case 1:
        policy=create_hit<MarisaHit>();
        break;
    case 0:
    default:
        policy=create_hit<ReimuHit>();
        break;
    }
    navigator=policy;
    policy->side=player;
    policy->owner=owner;
    sides[side].cpu=this;
    Task *tick=Chain::create_entry(cpu_run);
    tick->flags&=~2u;
    tick->argument=this;
    Chain::insert_update(tick,20);
    update=tick;
    Task *paint=Chain::create_entry(cpu_draw);
    paint->flags&=~2u;
    paint->argument=this;
    Chain::insert_draw(paint,29);
    draw=paint;
    control_slots[player].enabled=1;
    sides[side].cpu=this;
    age.reset();
    auto *settings=navigator;
    settings->head=0;
    settings->mode=0;
    settings->approach=0;
    settings->wait=2;
    if ((score.mode=bounds::clamp(score.mode,0,3))==0) {
        switch (score.stage=bounds::clamp(score.stage,0,999)) {
        case 1: story=create_role<StoryStorage>()->f_4f8660(); break;
        case 2: story=create_role<StoryStorage>()->f_4f8320(); break;
        case 3: story=create_role<StoryStorage>()->f_4f80a0(); break;
        case 4: story=create_role<StoryStorage>()->f_4f7dc0(); break;
        case 5: story=create_role<StoryStorage>()->f_4f7ad0(); break;
        case 6: story=create_role<StoryStorage>()->f_4f76e0(); break;
        }
    }
    bias=0;
    if ((score.mode=bounds::clamp(score.mode,0,3))==2) {
        const int starting_bias[4]={40,10,0,0};
        bias=starting_bias[score.rank=bounds::clamp(score.rank,0,99999)];
    }
    return 0;
}
