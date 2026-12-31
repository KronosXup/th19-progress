#pragma once
struct DropSide;
#include <array>
#include <cstring>
struct FieldDirective {
    float values[4];
    int arguments[4];
    unsigned kind;
    int timing;
    int reserved;
};
static_assert(sizeof(FieldDirective)==0x2c && __builtin_offsetof(FieldDirective,kind)==0x20);
struct MotionPhase {
    Clock elapsed;
    float acceleration, turn_rate;
    Vec anchor;  // captured target, or stage bounds for reflection
    union {Vec vector; struct {float vx,vy;int progress;};};
    int limit;
    int repetitions,completed;
    unsigned __int64 turn_mode;
    __int64 turn_option;
};
static_assert(sizeof(MotionPhase)==0x50);
struct FieldShot {
    Hook<FieldShot> link;
    unsigned flags,cooldown;
    Object image;
    Handle trail;
    Vec position,velocity;
    float flight_speed;
    float size;
    ScalarValue heading;
    // Direction extracted by 4EEDA0. Its later collision and x87 paths remain outside this observer.
    __declspec(dllexport) Pair flight_direction() const;
    Pair hit_size;
    int generation;
    int marker;
    u8 to_lifetime[8];
    int lifetime;
    int effect;
    unsigned style;  // packed B,G,R,A used by impact and graze callbacks
    int mode;
    int command_index;
    int command_repeats;
    int reserved_script;
    unsigned __int64 motion_bits;
    unsigned spawn_flags,spawn_reserved;
    FieldShot *next;
    int field_tag,layer;
    std::array<FieldDirective,24> directives;
    u8 to_phase[4];
    MotionPhase motion[14];
    u8 to_position_path[0xf4c - (0xae8 + 14*sizeof(MotionPhase))];
    VectorLine position_path;
    FloatLine scale_interpolation;
    float hit_scale;
    Clock phase[3];
    int graze_interval,bonus;
    Clock born,active;
    int state;
    Clock end;
    Clock duration;
    int count;
    const struct TrajectorySpec *specification;
    __declspec(dllexport) void support_4f4ee0();
    int test_contact(int);
    bool apply_impulse(int slot,unsigned bit);
    __declspec(dllexport) int step_turn();
    __declspec(dllexport) void f_4f11a0(int type,int color);
    void start_directives();
    __declspec(dllexport) int reflect_at_bounds();
    __declspec(dllexport) inline int hit_top();
    __declspec(dllexport) inline int hit_bottom();
    __declspec(dllexport) inline int hit_right();
    __declspec(dllexport) inline int hit_left();
    __declspec(dllexport) int follow_player();
    __declspec(dllexport) int advance_position_path();
    __declspec(dllexport) int advance_reentry();
    __declspec(dllexport) int step_motion();
    inline int f_4f55c0();
    short kind,theme;
    int spare,side;
    DropSide *owner;
    __declspec(dllexport) void support_4ee9b0(const Vec *,int reward);
    __declspec(dllexport) int retire(int drop);
};

static_assert(sizeof(FloatLine)==0x30 && __builtin_offsetof(FieldShot,scale_interpolation)==0xfa4 && __builtin_offsetof(FieldShot,hit_scale)==0xfd4);

static_assert(__builtin_offsetof(FieldShot,position_path)==0xf4c && sizeof(VectorLine)==0x58);
