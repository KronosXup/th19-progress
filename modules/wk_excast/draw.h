#pragma once
#include "vars.h"
#include "bounded.h"
struct Profile {
    int other[3];
    int character;
    u8 to_power[8];
    int power;
    u8 to_meter[8];
    int meter, reserve;
    u8 before_levels[0x38-0x2c];
    int extra,boss;
    u8 to_count[0x68-0x40];
    int active,pending;
    int other_value,limit;
    u8 to_bonus[0x8c-0x78];
    int bonus;
    int multiplier;
    u8 before_owner[0xc0-0x94];
    int owner;
    inline int active_count() { return active=bounds::clamp(active,0,10); }
    inline int pending_count() { return pending=bounds::clamp(pending,0,10); }
    inline int active_limit() { return limit=bounds::clamp(limit,0,7); }
    inline void redraw();
    __declspec(dllexport) void f_537820(int value);
    __declspec(dllexport) void f_537af0();

    __declspec(noinline) void f_537b90(int);
    __declspec(dllexport) __declspec(noinline) void gain(int,int);
    inline int read_bonus(){return bonus=bounds::clamp(bonus,0,200);}
    inline int read_meter() { return meter=bounds::clamp(meter,0,2500); }
};
struct Table {
    struct Item {
        u8 weight, id, other, kind;
        unsigned data;
    };
    int count;
    u8 extra[0x54];
    Item items[256];
};
struct DropSide;
struct EventRow {
    u8 before[0x1c];
    Handle entries[10];
    u8 after[0x64 - 0x44];
    int side_index;
    DropSide *side;
    __declspec(dllexport) __declspec(noinline) void f_515200();
};
static_assert(sizeof(EventRow) == 0x6c);
struct Scene {
    u8 header[0x10];
    EventRow rows[2];
    u8 extra[0x310 - 0x10 - 2 * 0x6c];
    void *screen;
    Table *table;
};

struct RewardPool {
    u8 a[0xff8ac];
    void *next_special;
    u8 b[0xff8d8 - 0xff8b0];
    int requests;
    u8 c[0xff8e8 - 0xff8dc];
    int rate, progress;
    void *issue(int kind, const Vec *at, int item_arg, float angle, float speed, int flags, int extra,
                int side);
    void f_521c60(const Vec *at);
};
static_assert(__builtin_offsetof(RewardPool, progress) == 0xff8ec);
extern "C" {
extern Scene *scene;

}

struct ActorPlayer;
struct ActorPool;
struct DropView;
struct LaserController;
struct AlertSource { u8 prefix[0x10]; Bank *bank; };
struct FocusGate;
struct DropWatch;
struct ActiveAttack { u8 before[0x18]; int active; };
struct DropSide {
    DropView *view;
    ActorPlayer *player;
    FocusGate *focus_gate;
    RewardPool *rewards;
    struct AttackStatus *status;
    LaserController *lasers;
    AlertSource *alert;
    ActiveAttack *control;
    DropWatch *watch;
    u8 c[4];
    PanelOwner *panel;
    Profile *profile;
    ActorPool *actors;
    u8 d[4];
    struct RoleMeter *role_meter;
};
static_assert(sizeof(DropSide)==60 && __builtin_offsetof(DropSide,panel)==40 &&
              __builtin_offsetof(DropSide,profile)==44);
extern "C" DropSide drop_sides[2];

