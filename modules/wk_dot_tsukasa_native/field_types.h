#pragma once
struct DropSide;
#include <array>
#include <cstring>
struct FieldDirective {
    float values[4];
    int arguments[4];
    unsigned kind;
    int timing;
    const char *script;
};
static_assert(sizeof(FieldDirective)==0x2c && __builtin_offsetof(FieldDirective,kind)==0x20);
#include "motion_phase.h"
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
    MotionSlots motion;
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
    template<int Slot,unsigned Mask> int accelerate();
    __declspec(dllexport) int step_turn();
    __declspec(dllexport) int boost_at_start();
    __declspec(dllexport) int curve_in_flight();
    __declspec(dllexport) void set_appearance(int type,int color);
    void start_directives();
    __declspec(dllexport) int reflect_at_bounds();
    __declspec(dllexport) int wrap_at_bounds();
    __declspec(dllexport) int apply_vector_drift();
    __declspec(dllexport) inline int hit_top();
    __declspec(dllexport) inline int hit_bottom();
    __declspec(dllexport) inline int hit_right();
    __declspec(dllexport) inline int hit_left();
    __declspec(dllexport) int follow_player();
    __declspec(dllexport) int advance_position_path();
    __declspec(dllexport) int advance_reentry();
    __declspec(dllexport) int step_motion();
    inline int support_4f55c0();
    short kind,theme;
    int spare,side;
    DropSide *owner;
    __declspec(dllexport) void support_4ee9b0(const Vec *,int reward);
    __declspec(dllexport) int retire(int drop);
};

static_assert(sizeof(FloatLine)==0x30 && __builtin_offsetof(FieldShot,scale_interpolation)==0xfa4 && __builtin_offsetof(FieldShot,hit_scale)==0xfd4);

static_assert(__builtin_offsetof(FieldShot,position_path)==0xf4c && sizeof(VectorLine)==0x58);
