#pragma once
#include "vars.h"
#include "bounded.h"
struct Profile {
    int other[3];
    int character;
    u8 to_power[0x18-0x10];int power,power_extra,power_step;
    __declspec(dllexport) int power_units(){
        const int numerator=power=bounds::clamp(power,0,400);
        const int denominator=power_step=bounds::clamp(power_step,100,400);
        return numerator/denominator;
    }
    int meter, reserve;
    u8 before_levels[0x38-0x2c];
    int extra,boss;
    int life_limit,extra_lives;
    u8 after_lives[4];int extra_uses,boss_uses;u8 to_count[0x68-0x54];int active,pending,other_count,limit;u8 to_graze[0x80-0x78];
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
    u8 before_owner[0xc0-0xbb];int owner;
    inline int active_count() { return active=bounds::clamp(active,0,10); }
    inline int pending_count() { return pending=bounds::clamp(pending,0,10); }
    inline int active_limit() { return limit=bounds::clamp(limit,0,7); }
    void redraw(); void gain(int,int); void support_537b90(int);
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
    __declspec(dllexport) __declspec(noinline) void support_515200();
};
static_assert(sizeof(EventRow) == 0x6c);
struct Scene {
    u8 header[0x10];
    EventRow rows[2];
    u8 extra[0x310 - 0x10 - 2 * 0x6c];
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
struct LaserController;
struct AlertSource {
    u8 prefix[0x10];
    Bank *bank;
    Clock phases[4];
    u8 to_aura_center[0x70-0x64];Vec aura_center;u8 to_collider[0x8c-0x7c];
    class AuraInf *aura;
    int unused,threshold_high,threshold_buffer[3],threshold_low;
    int gauge_values[4];Handle indicator;unsigned gauge_state[3];
    int side;struct DropSide *context;
    static __declspec(dllexport) int __cdecl draw_role_field(AlertSource *owner);
    bool enabled() const; int oriented_contact(const Vec*,float,float,float) const;
    __declspec(noinline) int point_contact(const Vec *,float) const;
};
struct FocusGate;
struct DropWatch;
struct ActiveAttack { u8 prefix[0x18];int active; };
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
    struct SideState *meter;
    class ExtraAttackInf *role_meter;
};
static_assert(sizeof(DropSide)==60 && __builtin_offsetof(DropSide,panel)==40 &&
              __builtin_offsetof(DropSide,profile)==44);
extern "C" DropSide drop_sides[2];
