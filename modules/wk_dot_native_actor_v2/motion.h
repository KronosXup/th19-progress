#include <array>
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
    SpawnRequest();
    Vec origin;
    int parameter4, parameter5, parameter3;
    unsigned mirrored, unused;
    SpawnInheritance inherited;
    unsigned parent_id;
};
struct Motion { __declspec(dllexport) void step_motion(); __declspec(dllexport) void reset_motion(); void prepare_delta();
    Vec pos, base;
    Value script_x() const { Value v; v.f=pos.x; return v; }
    Value script_heading() const { Value v;v.f=heading;return v; }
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
struct Side;
struct SideTime {float angle_from_player(const Vec*) const; u8 before_flags[0x14]; unsigned flags;u8 before_player[0x68c-0x18]; Vec position; u8 before_factor[0x2270-0x698];float factor; };
struct ArrivalHud { u8 before[0x68]; struct Digits { int seconds,hundredths; u8 more[0x6c-8]; } side[2]; };
extern "C" ArrivalHud *scene;
struct TargetId { unsigned value; TargetId()=default; explicit TargetId(unsigned v):value(v){} };
struct LiveActors:FrameQueueT<SpawnContext> {
    FrameLinkT<SpawnContext>*cursors[4];int level;
    FrameLinkT<SpawnContext>* first_scan(); FrameLinkT<SpawnContext>* advance_scan(); void finish_scan();
};
struct ActorRef { unsigned id; SpawnContext *get(); };
struct ArrivalManager {
    u8 prefix[0x10]; int script_integers[4];float script_floats[8];int extended_values[2];int script_stage[3];std::array<ActorRef,16> tracked_actors;u8 pre_timer[8]; __declspec(dllexport) SpawnContext * tracked(unsigned index); Clock age; int frame_counts[2];u8 before_limit[0x4ab4-0xb8];
    int time_limit;Clock countdown;int script_timeout;VisualBank *banks[30]; Archive *archive;
    __declspec(dllexport) SpawnContext *create_actor(const char *,const SpawnRequest *);
    LiveActors enemies;FrameLinkT<SpawnContext>*scan;int count;
    u8 before_side[0x4c80-0x4b7c];unsigned side_index;Side *side;
    template<bool Special> TargetId * nearest(TargetId *out,const Vec&,float);
    __declspec(noinline) TargetId * nearest_target(TargetId *out,const Vec&,float);
    __declspec(noinline) TargetId * nearest_across_fields(TargetId *out,const Vec&,float);
    __declspec(dllexport) SpawnContext *lookup(unsigned);
    VisualBank *bank(unsigned slot)const;
    __declspec(dllexport) int apply_arrivals(); __declspec(dllexport) int manager_count();
};
struct ShotVisualStore { u8 prefix[0x44];int shot_mode;u8 pre_visual[0x81570c-0x48]; VisualBank *visual; };
struct TeamVisualStore {u8 prefix[0x10];VisualBank *visual;};
struct StageVisualStore {u8 prefix[0x35fc];VisualBank *visual;};
struct ScriptMeter { __declspec(dllexport) int meter_rank();__declspec(dllexport) int meter_value(); u8 a[12];int mode;u8 b[8];int level;u8 d[0x40-0x1c];int maximum, amount; };
struct Side { union {unsigned state; ShotVisualStore *shot_visual;};SideTime *time; ArrivalManager *manager; u8 before_damage[12]; Damage *damage;u8 before_team[12];TeamVisualStore *team_visual;ScriptMeter *meter;u8 tail[12]; };
static_assert(sizeof(Side)==60);
struct ScriptLink {
    int mode, parameter;
    char original_name[64], active_name[64];
};
// Track extents come from both construction and live update of each value type.
struct PositionTrack { Vec value,from,to,a,b; Clock clock; int duration, modes[4],flags; Vec *step(Vec*); };
struct ScalarTrack { float first,last,a,b,current; Clock clock; int duration,mode; float step(); };
struct XY { float x,y; };
struct PairTrack { XY first,last,a,b,current; Clock clock; int duration,mode; XY *step(XY*); };
static_assert(sizeof(PositionTrack)==0x68 && sizeof(ScalarTrack)==0x30 && sizeof(PairTrack)==0x44);
struct MovementBounds {
     XY center,size;
     float left()const {return center.x-size.x/2.f;} float right()const{return size.x/2.f+center.x;}
     float top()const {return center.y-size.y/2.f;} float bottom()const{return size.y/2.f+center.y;}
     void apply(Vec &pos) const {
       if(pos.x<left())pos.x=left(); else if(pos.x>right())pos.x=right();
       if(pos.y<top())pos.y=top(); else if(pos.y>bottom())pos.y=bottom();
     }
};

// Embedded in the actor. Dispatch 600-series ECL commands populate these
// same records that the native factory constructs before scene arrival.
struct ArrivalAttachment {
    int point_count,mode;
    Handle primary;
    Handle *segments;
    void *positions,*timing,*shape;
    __declspec(dllexport) void detach_attachment();
};
struct StageArrivalCounts {u8 prefix[0xbc];int side[2];};
extern "C" {extern StageArrivalCounts *active_arrival_counts;}
struct PatternStep {float x,y,z,w;int first,second,third,fourth,flags,kind;const char *name;};
struct PatternScript { PatternStep entries[24]; };
struct Pattern {
    int type, color; Vec position; float angle, angle_step, speed, speed_step,extra_speed;
    PatternScript script; float laser_width; int laser_state[3],laser_times[5];
    unsigned short count_a,count_b,mode,reserved;
    int parameter,parameter_a,parameter_b,command_cursor; unsigned char extra_flags,reduced_speed,tail[2];
};
static_assert(sizeof(PatternStep)==44 && sizeof(PatternScript)==1056 && sizeof(Pattern)==0x488 && __builtin_offsetof(Pattern,parameter_b)==0x47c && __builtin_offsetof(Pattern,command_cursor)==0x480);
struct Enemy {
    __declspec(dllexport) Enemy();
    Motion previous_world, world, controlled[2];
    float group_extent_x, group_extent_y;
    float render_x, render_y, animation_heading;
    Handle handles[16];
    Vec animation_offsets[16];
    int animation_parents[16];
    u8 before_finish[4];
    int finish_family, finish_subtype;
    int visual_script_base,visual_direction;
    int group;
    int group_state;u8 before_inherited[12];
    SpawnInheritance spawn_inherited;
    Clock contact_clock, motion_clock;
    float slowdown, damage_scale;
    FrameLinkT<SpawnContext> membership;
    PositionTrack position_tracks[2]; ScalarTrack scalar_tracks[4]; PairTrack pair_tracks[4];
    Pattern patterns[16];int pattern_handles[16];Vec pattern_positions[16],pattern_offsets[16]; float world_size_y,world_size_x;
    MovementBounds limits;
    int spawn_parameter4, spawn_parameter3, spawn_parameter3_max, spawn_parameter3_state;
    int hp_context[2], damage_accumulator; unsigned hp_flags;
    DropState lifecycle_drops;
    int unknown_6324, sound_at_finish, finish_anim, finish_bank;
    int effect_context[2],phase_index; float collision_radius; int effect_times[5];
    Clock start_timer, secondary_timer;
    u8 before_group_index[0x14]; float local_speed;
    int spawn_group_index;
    unsigned render_flags, status_flags;
    int link_context[2],link_time,active_link,link_status;
    ScriptLink link_records[8];
    Context *context;
    ArrivalAttachment *attachment; u8 before_name[0x18]; char active_name[64];
    unsigned id, parent_id;
    int spawn_rank, lifecycle_counter;
    unsigned side_index;
    Side *side;
    int callback_mode;
    using Callback = int(__fastcall *)(Enemy *);
    Callback callback_before, callback_active, callback_after;
    __declspec(dllexport) int f_50c1b0(int index);
    __declspec(noinline) float f_50c1d0(int index);
    __declspec(dllexport) int *f_50d050(int index);
    __declspec(dllexport) float *f_50d060(int index);
    __declspec(dllexport) int initialize_drop_region();
    int f_50d230(int slot,int operand);
    float f_50d140(int slot,float operand);
    int refresh();
    __declspec(dllexport) int f_509030();
    int update_animation_selection();
    void update_auxiliary_effects();
    __declspec(dllexport) int update_motion_effects(); __declspec(dllexport) void advance_motion_channels();
    __declspec(dllexport) void constrain_world();
};
struct SpawnContext : Context {
    SpawnContext();
    ~SpawnContext() noexcept(false) override;
    int status() override;
    int resolve_int(int id) override;
    float resolve_float(int id) override;
    int *resolve_idst(int id) override;
    float *resolve_fdst(int id) override;
    
    
    SpawnContext *tracked_or_self();
    
    
    
    Enemy enemy;
    SpawnRequest spawn_record;
    int lifecycle_state[2]; int side_index; Side *side;
    __declspec(dllexport) void bind_script(unsigned index, const char *script_name);
    __declspec(dllexport) int apply_spawn(const SpawnRequest *);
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
static_assert(sizeof(Enemy) == 0x5650 && __builtin_offsetof(SpawnContext,spawn_record)==0x6880 && __builtin_offsetof(Enemy, id) == 0x5628);
extern "C" {
extern float motion_scale;
extern float *speed_slots[1];

extern const char disable_ghost[];
}

union ArrivalSerial { unsigned value; struct { unsigned short sequence,side; } parts; };
extern "C" {extern Side arrival_sides[2];extern unsigned last_arrival;extern ArrivalSerial next_arrival;}
static_assert(__builtin_offsetof(SpawnContext,lifecycle_state)==0x68d4 && sizeof(SpawnContext)==0x68e4);

static_assert(__builtin_offsetof(ArrivalManager,enemies)==0x4b4c && sizeof(LiveActors)==40 && __builtin_offsetof(ArrivalManager,side)==0x4c84);

struct CharacterShot { u8 before_position[0x54]; Vec position; u8 before_heading[0x70-0x60]; float heading; u8 before_side[0x124-0x74];Side *side; __declspec(dllexport) int advance_tracking_shot(int); };

extern "C" {extern int script_globals[4];}
static_assert(__builtin_offsetof(ArrivalManager,age)==0x9c && __builtin_offsetof(ArrivalManager,tracked_actors)==0x54 && __builtin_offsetof(SpawnContext,enemy)+__builtin_offsetof(Enemy,spawn_inherited)==0x14cc);

struct Lock;
struct WorldOptions {u8 prefix[0x160];int mode;};
struct ScriptRng {
    unsigned reserved,seed,unused[2],range,last;
    __declspec(dllexport) unsigned next();__declspec(dllexport) float __vectorcall unit();__declspec(dllexport) float __vectorcall symmetric();
};
extern "C" {
extern ScriptRng script_rng;extern Lock script_rng_lock;
extern int script_special_flag;
extern WorldOptions *script_settings;
}
struct StageBonus {
    u8 before_spawn_group_number[400];
    int spawn_group_number;
    u8 before_script_bonus_amount[12];
    int script_bonus_amount;
    u8 before_script_bonus_max[4];
    int script_bonus_max;
    __declspec(dllexport) int bonus_value();
};
struct RoleStageState {
    u8 prefix[32]; StageBonus bonus;
    u8 before_spawn_rank_limit[2080];
    int spawn_rank_limit;
    u8 before_script_stage_age[16];
    int script_stage_age;
    int script_alternate_score;
    __declspec(dllexport) int stage_phase(); __declspec(dllexport) int stage_time(); __declspec(dllexport) int stage_activity();
};
extern "C" RoleStageState role_stage;
static_assert(__builtin_offsetof(RoleStageState,bonus)+__builtin_offsetof(StageBonus,script_bonus_amount)==448);
static_assert(__builtin_offsetof(RoleStageState,bonus)+__builtin_offsetof(StageBonus,script_bonus_max)==456);
static_assert(__builtin_offsetof(RoleStageState,bonus)+__builtin_offsetof(StageBonus,spawn_group_number)==432);
static_assert(__builtin_offsetof(RoleStageState,script_stage_age)==2560);
static_assert(__builtin_offsetof(RoleStageState,script_alternate_score)==2564);
static_assert(__builtin_offsetof(RoleStageState,spawn_rank_limit)==2540);
