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
    __declspec(noinline) Motion *reset() noexcept;
};
struct AttackPool;
struct DropSide;
struct AttackSlot {
    __declspec(dllexport) int support_54aae0();
    Hook<AttackSlot> link;
    unsigned handle; Handle display;
    Clock life;
    Vec position,velocity,offset;
    unsigned counter;
    Motion motion;
    unsigned active,age,mode,power,script,aux0,aux1;
    struct StateRange { float values[8]; } area;
    unsigned code,status;
    StateRange timing;
    unsigned counter0,counter1,counter2,counter3,counter4;
    u8 visible;
    unsigned default_flags,side;
    AttackPool *owner;
    DropSide *context;
    inline void attach(int,DropSide *,HookQueue<AttackSlot> &);
    __declspec(dllexport) AttackSlot *support_42f020();
    int start(int key,int tick,const Vec *position,const void *source,int side);
};
static_assert(sizeof(Motion)==72 && sizeof(AttackSlot)==0x128 &&
    __builtin_offsetof(AttackSlot,motion)==0x54 &&
    __builtin_offsetof(AttackSlot,area)==0xb8 &&
    __builtin_offsetof(AttackSlot,timing)==0xe0 &&
    __builtin_offsetof(AttackSlot,default_flags)==0x118);
