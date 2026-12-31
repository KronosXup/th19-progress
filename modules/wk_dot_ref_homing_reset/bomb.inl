// The controller and its active Bomb are separate objects with separate clocks.
// Only methods whose slots were observed are used through this interface.
struct BombRuntime {
    virtual BombRuntime *destroy(unsigned mode) = 0;
    virtual int begin(int side) = 0;
    virtual int update() = 0;
    virtual int draw() = 0;
    virtual int retire() = 0;

    int duration;
    Clock age;
    Clock before_center;
    Vec center;
    Vec base;
    float speed,heading,radius,increment,axis,ratio,phase,drag;
    Vec delta;
    unsigned movement_flags;
    Handle main, emission;

    __declspec(dllexport) int support_40d030();
    inline int stop_emission();
    inline void signal_main();
};
struct BombController {
    u8 header[0x14];
    BombRuntime *object;
    int active;
    Clock age;
    int extra[2];
    int side;
    DropSide *context;
};
static_assert(__builtin_offsetof(BombRuntime, main) == 0x78 &&
              __builtin_offsetof(BombRuntime, emission) == 0x7c);
static_assert(__builtin_offsetof(BombController, age) == 0x1c &&
              __builtin_offsetof(BombController, side) == 0x38 &&
              __builtin_offsetof(Manager, pool) == 0x710);
__declspec(dllexport) int __cdecl support_4eda90(void *receiver) {
    auto *controller = static_cast<BombController *>(receiver);
    if (controller->object) controller->object->draw();
    return 1;
}
__declspec(dllexport) int __cdecl support_4edab0(void *receiver) {
    auto *controller = static_cast<BombController *>(receiver);
    animation->pool = controller->side;
    if (controller->object && controller->object->update())
        controller->object->retire();
    controller->age++;
    return 1;
}
inline void return_bomb_storage(BombRuntime *bomb) {
    acquire(allocation_guard);
    release_actor_record(bomb);
    leave(&allocation_guard);
}
int BombRuntime::support_40d030() {
    main.support_4cb3d0();
    emission.support_4cb3d0();
    if (this) {
        destroy(0);
        return_bomb_storage(this);
    }
    return 0;
}
inline int BombRuntime::stop_emission() {
    emission.support_4cb3d0();
    main.support_4cb3d0();
    if (this) {
        destroy(0);
        return_bomb_storage(this);
    }
    return 0;
}
inline void BombRuntime::signal_main() {
    animation->support_4cb830(emission, 1);
    animation->support_4cb830(main, 1);
}
// Common type names here describe the observed virtual tables, not original source names.
struct BombSharedStop : BombRuntime { __declspec(dllexport) int support_41ab30(); };
struct BombReimuStop : BombRuntime { __declspec(dllexport) int support_53c410(); };
struct BombMarisaStop : BombRuntime { __declspec(dllexport) int support_53d8b0(); };
struct BombAunStop : BombRuntime { __declspec(dllexport) int support_53f9c0(); };
int BombSharedStop::support_41ab30() { return stop_emission(); }
int BombReimuStop::support_53c410() { return stop_emission(); }
int BombMarisaStop::support_53d8b0() { return stop_emission(); }
int BombAunStop::support_53f9c0() { return stop_emission(); }

struct BombMamizouStop : BombRuntime {
    u8 detail[0xfc - sizeof(BombRuntime)];
    Handle follow[2];
    __declspec(dllexport) int support_41f3e0();
};
struct BombSuikaStop : BombRuntime {
    u8 detail[0x100 - sizeof(BombRuntime)];
    Handle follow[2];
    __declspec(dllexport) int support_4260b0();
};
struct BombSlot15Stop : BombRuntime {
    u8 detail[0x104 - sizeof(BombRuntime)];
    Handle follow[2];
    __declspec(dllexport) int support_4298c0();
};
int BombMamizouStop::support_41f3e0() {
    signal_main();
    animation->support_4cb830(follow[0], 1);
    animation->support_4cb830(follow[1], 1);
    destroy(0);
    return_bomb_storage(this);
    return 0;
}
int BombSuikaStop::support_4260b0() {
    signal_main();
    animation->support_4cb830(follow[0], 1);
    animation->support_4cb830(follow[1], 1);
    destroy(0);
    return_bomb_storage(this);
    return 0;
}
int BombSlot15Stop::support_4298c0() {
    signal_main();
    animation->support_4cb830(follow[0], 1);
    animation->support_4cb830(follow[1], 1);
    destroy(0);
    return_bomb_storage(this);
    return 0;
}
