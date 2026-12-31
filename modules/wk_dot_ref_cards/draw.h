#pragma once
#include "vars.h"
#include "bounded.h"
struct Profile {
    int other[3];
    int character;
    u8 before_power[8];int power,reserved_power,power_step; __declspec(dllexport) int support_42fc70();
    int meter, reserve;
    u8 before_levels[0x38-0x2c];
    int extra,boss;
    u8 to_bonus[0x8c-0x40];
    int bonus;
    int multiplier;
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
struct OverlayPanel;
struct Scene {
    u8 extra[0x310];
    OverlayPanel *overlay;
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
    void support_521c60(const Vec *at);
};
static_assert(__builtin_offsetof(RewardPool, progress) == 0xff8ec);
extern "C" {
extern Scene *scene;

}

struct ActorPlayer;
struct ActorPool;
struct DropView;
struct LaserController;
struct RemoteAura;
struct AlertSource { u8 prefix[0x10]; Bank *bank; u8 before_latch[4];int shot_latch;u8 to_aura[0x8c-0x1c]; RemoteAura *aura; u8 before_pending[4]; int pending; };
struct FocusGate;
struct DropWatch;
struct DropSide {
    DropView *view;
    ActorPlayer *player;
    FocusGate *focus_gate;
    RewardPool *rewards;
    struct AttackStatus *status;
    LaserController *lasers;
    AlertSource *alert;
    u8 to_watch[4];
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
