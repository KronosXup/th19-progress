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
    int character;
    u8 b[0x24 - 0x10];
    int strength;
    u8 before_extra[0x38-0x28];
    int extra;
    u8 before_counters[0x4c-0x3c];
    int extras, signals;
    u8 before_cpu_limit[0x98 - 0x54];
    int story_limit;
    inline void set_stage_limit(int rank) {
        switch (rank) {
        case 0:
            story_limit = 10;
            break;
        case 1:
            story_limit = 15;
            break;
        case 2:
            story_limit = 50;
            break;
        case 3:
            story_limit = 100;
            break;
        }
    }

    u8 d[0xa4 - 0x9c];
    int elapsed;
    inline int elapsed_value() { return elapsed = bounds::clamp(elapsed, 0, 60000); }
    __declspec(dllexport) int f_40b3e0(int amount);
    __declspec(dllexport) int add_extra(int amount);
    inline int increase_extra(int amount) {
        extra = int(unsigned(extra) + unsigned(amount));
        return extra = bounds::clamp(extra, 0, 7);
    }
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
    struct CPUController *cpu;
    struct Source *source;
};
static_assert(sizeof(Side) == 60 && __builtin_offsetof(Side, cpu) == 0x34);
extern "C" {
extern Side sides[2];
extern Match *world;
__declspec(noreturn) void __cdecl out_of_range();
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
    inline void reset() {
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
    inline Enemy *get();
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
    virtual int post_extra() = 0;
    virtual int post_boss() = 0;
    virtual int message(int id) = 0;
    virtual void slot8() = 0;
    virtual bool busy() = 0;
    u8 reserved[0xcc - 4];
    int side;
    __declspec(dllexport) int f_50d6f0(int id);
};
struct Source {
    u8 prefix[0x18];
    Receiver *receiver;
    u8 data[0x1f8 - 0x1c];
    Side *current;
    __declspec(dllexport) int f_50e6e0(int id);
    __declspec(dllexport) int f_50e740(int id);
    __declspec(dllexport) int f_50e7d0();
    __declspec(dllexport) int f_50e820();
};
static_assert(__builtin_offsetof(Receiver, side) == 0xcc && __builtin_offsetof(Transition, side) == 0x24);
static_assert(__builtin_offsetof(Statistics, extras) == 0x4c &&
              __builtin_offsetof(Statistics, signals) == 0x50 &&
              __builtin_offsetof(Source, current) == 0x1f8 &&
              __builtin_offsetof(Source, receiver) == 0x18);

#include "enemy_ops.h"
