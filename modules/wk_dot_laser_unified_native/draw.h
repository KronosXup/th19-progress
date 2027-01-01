#pragma once
#include "vars.h"
#include "bounded.h"
struct Profile {
    int other[3];
    int character;
    u8 to_meter[0x24-0x10];
    int meter, reserve;
    u8 before_levels[0x38-0x2c];
    int extra,boss;
    int life_limit,extra_lives;
    u8 to_stock[0x68-0x48];
    int stock,pending_stock;
    int used_slots() { return stock=bounds::clamp(stock,0,10); }
    int pending_slots() { return pending_stock=bounds::clamp(pending_stock,0,10); }
    u8 to_graze[0x80-0x70];
    int graze;
    inline void add_graze() {
        ++graze;
        graze=bounds::clamp(graze,0,99999999);
    }
    int hit_scale;
    int unknown;
    inline int read_hit_scale(){return hit_scale=bounds::clamp(hit_scale,0,100);}
    int bonus;
    int multiplier;
    u8 to_slow_shots[0xb8 - 0x94];
    u8 slow_shots;
    u8 to_erase[1];
    u8 erase_on_guard;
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
struct TriggerRow {
    Handle lives[7],entries[16];
    u8 after_icons[0x64-0x5c];
    int index; struct DropSide *owner;
    __declspec(dllexport) void support_515200();
};
static_assert(sizeof(TriggerRow)==0x6c);
struct Scene {
    u8 before_rows[0x10]; TriggerRow rows[2];
    u8 extra[0x310-0x10-2*sizeof(TriggerRow)];
    struct OverlayPanel *overlay;
    Table *table;
};
struct RewardPool {
    u8 a[0xff884];
    void *next_regular;
    u8 gap[0xff8ac - 0xff888];
    void *next_special;
    u8 b[0xff8d8 - 0xff8b0];
    int requests;
    u8 c[0xff8e8 - 0xff8dc];
    int rate, progress;
    void *issue(int kind, const Vec *at, int item_arg, float angle, float speed, int flags, int extra,
                int side);
    void support_521c60(const Vec *at);
};
static_assert(__builtin_offsetof(RewardPool, next_regular) == 0xff884 &&
              __builtin_offsetof(RewardPool, next_special) == 0xff8ac &&
              __builtin_offsetof(RewardPool, progress) == 0xff8ec);
extern "C" {
extern Scene *scene;

}

struct ActorPlayer;
struct ActorPool;
struct DropView;
class LaserInf;
struct AlertSource {
    u8 prefix[0x10];
    Bank *bank;
    int reserved,active;
    u8 to_center[0x70 - 0x1c]; Vec field_center; u8 to_collider[0x8c-0x7c];
    struct RemoteAura *aura;
    bool enabled() const;
    int overlaps_beam(const Vec*,float,float,float) const;
    __declspec(noinline) int point_contact(const Vec *,float) const;
};
struct FocusGate;
struct DropWatch;
struct DropSide {
    DropView *view;
    ActorPlayer *player;
    FocusGate *focus_gate;
    RewardPool *rewards;
    struct AttackStatus *status;
    LaserInf *lasers;
    AlertSource *alert;
    struct AttackMode *attack_mode;
    DropWatch *watch;
    u8 c[4];
    PanelOwner *panel;
    Profile *profile;
    ActorPool *actors;
    struct SideState *meter;
    struct RoleMeter *role_meter;
};
static_assert(sizeof(DropSide)==60 && __builtin_offsetof(DropSide,panel)==40 &&
              __builtin_offsetof(DropSide,profile)==44);
extern "C" DropSide drop_sides[2];
