// The controller and its active Bomb are separate objects with separate clocks.
// Only methods whose slots were observed are used through this interface.
struct BombPilot;
class BombBaseInf {
public:
    BombBaseInf();
    virtual ~BombBaseInf();
    void destroy_object() { this->~BombBaseInf(); }
    virtual int begin(int side) { return support_4ed4a0(side); }
    __declspec(dllexport) int support_4ed4a0(int);
    virtual int update() {return 0;}
    virtual int draw() {return 0;}
    virtual int retire() {return 0;}
    virtual int stop() { return support_40d030(); }
    __declspec(dllexport) int support_40d030();
    virtual int interact(int,int) {return 0;}

    int duration;
    Clock age;
    Clock before_center;
    ActorMotion motion;
    Handle main, emission, spare[2];
    CountLine charge;
    int mode, flags;
    int side_index;
    DropSide *side;

    __declspec(dllexport) BombBaseInf *release_storage(unsigned flags);
    inline BombPilot *pilot() const;
    __declspec(noinline) void support_4ed3d0(int,int,int);
    __declspec(dllexport) int support_4ed580();
    inline int stop_emission();
    inline void signal_main();
};
BombBaseInf::BombBaseInf() : duration(0), age{}, before_center{} {
    motion.reset();
    main.v=0;emission.v=0;
    charge.time.previous=0;charge.time.current=0;charge.time.fraction=0;charge.time.slot=0;
    charge.first=0;charge.last=0;charge.a=0;charge.b=0;charge.current=0;
    spare[0].v=0;spare[1].v=0;charge.time.flags=0;charge.frames=0;charge.method=0;
    mode=0;flags=0;side_index=0;side=nullptr;
}
using BombRuntime = BombBaseInf;
using AreaBomb = BombBaseInf;
struct BombController {
    u8 header[0x14];
    BombRuntime *object;
    __declspec(dllexport) int support_4ed750(int first,int second);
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
        destroy_object();
        return_bomb_storage(this);
    }
    return 0;
}
inline int BombRuntime::stop_emission() {
    emission.support_4cb3d0();
    main.support_4cb3d0();
    if (this) {
        destroy_object();
        return_bomb_storage(this);
    }
    return 0;
}
inline void BombRuntime::signal_main() {
    animation->support_4cb830(emission, 1);
    animation->support_4cb830(main, 1);
}
// Common type names here describe the observed virtual tables, not original source names.
struct BombMarisaStop : BombRuntime { __declspec(dllexport) int support_53d8b0(); };
struct BombAunStop : BombRuntime { __declspec(dllexport) int support_53f9c0(); };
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
    destroy_object();
    return_bomb_storage(this);
    return 0;
}
int BombSuikaStop::support_4260b0() {
    signal_main();
    animation->support_4cb830(follow[0], 1);
    animation->support_4cb830(follow[1], 1);
    destroy_object();
    return_bomb_storage(this);
    return 0;
}
int BombSlot15Stop::support_4298c0() {
    signal_main();
    animation->support_4cb830(follow[0], 1);
    animation->support_4cb830(follow[1], 1);
    destroy_object();
    return_bomb_storage(this);
    return 0;
}

int BombController::support_4ed750(int first,int second) {
    if(object) object->interact(first,second);
    return 0;
}
