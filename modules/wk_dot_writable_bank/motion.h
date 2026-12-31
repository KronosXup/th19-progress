#pragma once
#include "handles.h"

struct Clock {
    int previous, current;
    float fraction;
    unsigned slot, flags;
    void initialize_rate() {
        if (!(flags & 1)) { current = 0; fraction = 0.f; slot = 0; flags |= 1; }
    }
    void start_at_zero() { initialize_rate(); current = 0; fraction = 0.f; previous = -1; }
    inline void assign(int n) {
        if (!(flags & 1)) {
            current = 0;
            fraction = 0;
            slot = 0;
            flags |= 1;
        }
        current = n;
        fraction = float(n);
        previous = int(unsigned(n) - 1u);
    }
    __declspec(dllexport) void set(int);
    void operator++(int);
    void operator--(int);
};
struct DropState {
    __declspec(dllexport) void f_411d70();
    int player, counts[42];
    unsigned reserved;
    int duration;
    Clock age;
    float radius_x, radius_y;
};
struct SpawnInheritance {
    int integers[4];float floats[8];
};
struct SpawnRequest {
    Vec origin;
    int parameter4, parameter5, parameter3;
    unsigned mirrored, unused;
    SpawnInheritance inherited;
    unsigned parent_id;
};
struct Motion {
    Vec pos, base;
    float speed, heading, radius, increment, axis, ratio, phase, drag;
    Vec delta;
    unsigned flags;
};
struct ContactProvider {
    virtual void unknown0() = 0;
    virtual void unknown1() = 0;
    virtual void unknown2() = 0;
    virtual void unknown3() = 0;
    virtual void unknown4() = 0;
    virtual void unknown5() = 0;
    virtual void unknown6() = 0;
    virtual int apply(Motion *, float) = 0;
    virtual void unknown8() = 0;
    virtual bool enabled() = 0;
};
struct Damage {
    u8 prefix[0x18];
    int mode;
    u8 before_provider[0x8c - 0x1c];
    ContactProvider *provider;
    int contact(Motion *position, float amount) {
        if (mode <= 0 && (!provider || !provider->enabled()))
            return 0;
        return provider->apply(position, amount);
    }
};
struct SpawnContext;
struct Side;
struct SideTime { u8 before_flags[0x14]; unsigned flags;u8 before_factor[0x2270-0x18];float factor; };
struct LiveActors:FrameQueueT<SpawnContext> {
    FrameLinkT<SpawnContext>*cursors[4];int level;
    FrameLinkT<SpawnContext>* first_scan(); FrameLinkT<SpawnContext>* advance_scan(); void finish_scan();
};
struct ActorRef { unsigned id; SpawnContext *get(); };
struct ArrivalManager {
    u8 prefix[0x10]; int script_integers[4];float script_floats[8];u8 pre_special[8];int script_stage[3]; ActorRef tracked_actors[16];
    u8 before_enemy_list[0x4b4c-0x94]; LiveActors enemies;
    __declspec(dllexport) SpawnContext *tracked(unsigned index);
    __declspec(dllexport) SpawnContext *lookup(unsigned id);
};
struct Side {unsigned state; SideTime *time; ArrivalManager *manager; u8 before_damage[12]; Damage *damage;u8 tail[32];};
static_assert(sizeof(Side)==60 && __builtin_offsetof(ArrivalManager,tracked_actors)==0x54 && __builtin_offsetof(ArrivalManager,enemies)==0x4b4c && sizeof(LiveActors)==40);
extern "C" {extern Side arrival_sides[2];extern int script_globals[4];}
struct ScriptLink {
    int mode, parameter;
    char original_name[64], active_name[64];
};
struct Enemy {
    Motion previous_world, world, controlled[2];
    float group_extent_x, group_extent_y;
    float render_x, render_y, animation_heading;
    Handle handles[16];
    Vec animation_offsets[14];
    u8 before_animation_parents[0x1464 - 0x144c];
    int animation_parents[14];
    u8 before_finish[0x14a8 - 0x149c];
    int finish_family, finish_subtype;
    u8 before_group[8];
    int group;
    u8 before_inherited[0x14cc - 0x14bc];
    SpawnInheritance spawn_inherited;
    Clock contact_clock, motion_clock;
    float slowdown, damage_scale;
    u8 before_parameters[0x6234 - 0x152c];
    int spawn_parameter4, spawn_parameter3, spawn_parameter3_max, spawn_parameter3_state;
    u8 before_drops[0x6254 - 0x6244];
    DropState lifecycle_drops;
    int unknown_6324, sound_at_finish, finish_anim, finish_bank;
    u8 before_start[0x6358 - 0x6334];
    Clock start_timer, secondary_timer;
    u8 before_group_index[0x6398 - 0x6380];
    int spawn_group_index;
    unsigned render_flags, status_flags;
    u8 before_links[0x5188 - 0x5174];
    ScriptLink link_records[8];
    Context *context;
    u8 before_id[0x6858 - 0x67fc];
    unsigned id, parent_id;
    int spawn_rank, lifecycle_counter;
    unsigned side_index;
    Side *side;
    int callback_mode;
    using Callback = int(__fastcall *)(Enemy *);
    Callback callback_before, callback_active, callback_after;
    SpawnRequest spawn_record;
    __declspec(dllexport) int f_50c1b0(int index);
    __declspec(noinline) float f_50c1d0(int index);
    __declspec(dllexport) int *f_50d050(int index);
    __declspec(dllexport) float *f_50d060(int index);
    int f_50d230(int slot,int operand);
    float f_50d140(int slot,float operand);
    int refresh();
    __declspec(dllexport) int f_509030();
    int update_animation_selection();
    void update_auxiliary_effects();
    int update_motion_effects();
};
struct SpawnContext {
    u8 prefix[0x1030];
    u8 spawn_group_mask;
    u8 before_flags[0x122c - 0x1031];
    unsigned script_flags;
    Enemy enemy;
    int lifecycle_state[2]; unsigned side_index; Side *side;
    __declspec(dllexport) float *f_4fc290(int id);
    __declspec(dllexport) int *f_4fd4d0(int id);
    __declspec(dllexport) int apply_request(const SpawnRequest *);
    __declspec(dllexport) int f_508f20();
    __declspec(dllexport) int f_50d2e0();
};
static_assert(sizeof(Motion) == 0x48 && sizeof(SpawnRequest) == 0x54);
static_assert(__builtin_offsetof(SpawnContext, enemy) == 0x1230);
static_assert(__builtin_offsetof(Enemy, handles) == 0x134 &&
              __builtin_offsetof(Enemy, contact_clock) == 0x2cc);
static_assert(__builtin_offsetof(Enemy, slowdown) == 0x2f4 &&
              __builtin_offsetof(Enemy, status_flags) == 0x5170);
static_assert(__builtin_offsetof(Enemy, context) == 0x55c8 &&
              __builtin_offsetof(Enemy, callback_active) == 0x5648);
static_assert(__builtin_offsetof(Enemy, spawn_record) == 0x5650 && __builtin_offsetof(Enemy, id) == 0x5628);
extern "C" {
extern float motion_scale;
extern float *speed_slots[1];
extern int spawn_group_number, spawn_rank_limit;
extern const char disable_ghost[];
}

static_assert(__builtin_offsetof(SpawnContext,side)==0x68e0 && sizeof(SpawnContext)==0x68e4 && __builtin_offsetof(SpawnContext,enemy)+__builtin_offsetof(Enemy,spawn_inherited)==0x14cc);
