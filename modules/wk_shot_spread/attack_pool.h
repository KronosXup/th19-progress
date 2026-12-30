#pragma once
struct Motion {
    Vec pos, base;
    float speed;
    Angle heading;
    float radius, increment;
    Angle axis;
    float ratio;
    Angle phase;
    float drag;
    Vec delta;
    unsigned flags;
    inline void turn(float adjustment) {
        adjustment += heading.value;
        heading.value = wrap(adjustment);
    }
    inline void accelerate(float adjustment) {
        adjustment += speed;
        speed = adjustment;
    }
    void set_heading(float);
    void advance();
    inline float step(float value) const {
        float s = value * game_speed.rate;
        return s - s * drag;
    }
    __declspec(noinline) Motion *reset() noexcept;
};
struct AttackPool;
struct DropSide;
struct AttackSlot {
    Hook<AttackSlot> link;
    unsigned handle;
    Handle display;
    Clock life;
    Vec position;
    Pair velocity;
    unsigned flags;
    using Initializer = int (AttackSlot::*)(int);
    using Updater = int (AttackSlot::*)();
    using Contact = int (__thiscall *)(AttackSlot *, int, int, int, int);
    __declspec(dllexport) int f_54b0c0();
    __declspec(dllexport) int f_54aa00(int);
    __declspec(dllexport) int f_54ba40(int);
    __declspec(dllexport) int f_54bb20(int);
    __declspec(dllexport) int f_54d9e0(int);
    __declspec(dllexport) int f_54b830(int);
    __declspec(dllexport) int f_54ccf0(int);
    __declspec(dllexport) int f_54b9a0(int);
    __declspec(dllexport) int f_54d960(int);
    Initializer initialize;
    Updater update;
    void *unknown;
    Contact contact;
    Motion motion;
    unsigned active,age,mode,power,script;
    float width,height;
    struct StateRange { float turn, acceleration, remaining[6]; } area;
    unsigned code,actor_token;
    StateRange timing;
    unsigned counter0,counter1,counter2;
    Bank *bank;
    const void *origin;
    u8 visible;
    unsigned default_flags,side;
    AttackPool *owner;
    DropSide *context;
    inline void attach(int,DropSide *,HookQueue<AttackSlot> &);
    __declspec(dllexport) AttackSlot *f_42f020();
    void f_54f020();
    __declspec(dllexport) int f_54e960(int key,int tick,const Vec *position,const void *source,int side);
};
static_assert(sizeof(Motion)==72 && sizeof(AttackSlot)==0x128 &&
    __builtin_offsetof(AttackSlot,motion)==0x54 &&
    __builtin_offsetof(AttackSlot,area)==0xb8 &&
    __builtin_offsetof(AttackSlot,timing)==0xe0 &&
    __builtin_offsetof(AttackSlot,default_flags)==0x118);
static_assert(sizeof(AttackSlot::Initializer)==4 && sizeof(AttackSlot::Updater)==4);
template <class Handler, unsigned Size> struct ShotCatalog {
    Handler handlers[Size];
    constexpr Handler operator[](int i) const { return handlers[i]; }
};
using LaunchCatalog = ShotCatalog<AttackSlot::Initializer, 24>;
using UpdateCatalog = ShotCatalog<AttackSlot::Updater, 16>;
extern "C" {
extern const Vec shot_origin;
extern const LaunchCatalog shot_initializers;
extern const UpdateCatalog shot_updates;
extern void *shot_unknown[1];
extern AttackSlot::Contact shot_contacts[11];
}
