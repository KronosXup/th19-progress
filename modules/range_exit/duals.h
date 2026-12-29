#pragma once
using u8 = unsigned char;
using u32 = unsigned;
#include "bounded.h"
struct Enemy;
struct EnemyManager;
struct MatchMode {
    int id;
    unsigned bits;
};
struct Match {
    u8 before_mode[8];
    MatchMode *mode;
    u8 reserved[0x140 - 12];
    unsigned flags;
};
struct Statistics {
    u8 a[8];
    int charge;
    u8 b[0x24 - 0xc];
    int strength;
    u8 c[0x50 - 0x28];
    int signals;
    u8 d[0xa4 - 0x54];
    int elapsed;
    __forceinline int elapsed_value() { return elapsed = bounds::clamp(elapsed, 0, 60000); }
    __declspec(dllexport) int f_40b3e0(int amount);
};
struct ViewportState;
struct PlayerState;
struct TeamState;
struct Side {
    ViewportState *view;
    PlayerState *player;
    EnemyManager *manager;
    u8 b[0x28 - 12];
    TeamState *team;
    Statistics *info;
    Statistics *another;
    Statistics *meter;
    u8 reserve[4];
};
static_assert(sizeof(Side) == 60 && __builtin_offsetof(Side, meter) == 0x34);
extern "C" {
extern Side sides[2];
extern Match *world;
extern const char range_message[];
__declspec(noreturn) void __cdecl range_failure(const char *);
}
struct SideState {
    u8 a[0x34];
    Statistics *meter;
    u8 b[8];
    int side;
    __declspec(dllexport) void f_40b500(int amount);
};
struct Moment {
    int previous, current;
    float fraction;
    unsigned slot, flags;
    __forceinline void reset() {
        if (!(flags & 1)) {
            current = 0;
            fraction = 0;
            slot = 0;
            flags |= 1;
        }
        current = 0;
        fraction = 0;
        previous = -1;
    }
};
struct Transition {
    int state;
    Moment timer;
    unsigned credit;
    u8 reserved[8];
    Side *side;
    __declspec(dllexport) void f_40b420();
};
struct Ref {
    unsigned id;
    __forceinline Enemy *get();
    __declspec(dllexport) Enemy *f_50d3e0();
};
struct Table {
    u8 padding[0x54];
    Ref keys[16];
    __declspec(dllexport) Enemy *f_40b4b0(unsigned index);
};
struct Receiver {
    virtual void slot0() = 0;
    virtual void slot1() = 0;
    virtual void slot2() = 0;
    virtual void slot3() = 0;
    virtual void slot4() = 0;
    virtual void slot5() = 0;
    virtual void slot6() = 0;
    virtual void message(int id) = 0;
    u8 reserved[0xcc - 4];
    int side;

    __declspec(dllexport) int f_50d6f0(int id);
};
struct Source {
    u8 prefix[0x18];
    Receiver *receiver;
    u8 data[0x1f8 - 0x1c];
    Side *current;
    __declspec(dllexport) int f_50e740(int id);
};
static_assert(__builtin_offsetof(Receiver, side) == 0xcc && __builtin_offsetof(Transition, side) == 0x24);

#include "enemy_ops.h"
