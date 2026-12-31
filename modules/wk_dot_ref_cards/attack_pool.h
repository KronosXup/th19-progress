#include "found_target.h"
#pragma once
struct Motion {
    Vec pos, base;
    float speed;
    Angle heading;
    float radius, increment;
    Angle axis;
    float ratio;
    Angle phase;
    float drag;
    Vec delta;
    unsigned flags;
    inline void turn(float adjustment) {
        adjustment += heading.value;
        heading.value = wrap(adjustment);
    }
    inline void accelerate(float adjustment) {
        adjustment += speed;
        speed = adjustment;
    }
    void set_heading(float);
    void advance();
    __declspec(dllexport) void support_4d4a00();
    inline float step(float value) const {
        float s = value * game_speed.rate;
        return s - s * drag;
    }
    __declspec(noinline) Motion *reset() noexcept;
};
struct RegionRecipe;
struct AttackPool;
struct DropSide;
struct AttackSlot {
    __declspec(dllexport) int support_54aae0();
    Hook<AttackSlot> link;
    unsigned handle;
    Handle display;
    Clock life;
    Clock lock_age;
    unsigned flags;
    using Initializer = int (AttackSlot::*)(int);
    using Updater = int (AttackSlot::*)();
    using Contact = int (AttackSlot::*)(const Vec *,const float *,float,float);
    __declspec(dllexport) int support_54bf50(const Vec *,const float *,float,float);
    __declspec(dllexport) int support_54bd90(const Vec *,const float *,float,float);
    __declspec(dllexport) int support_54da60(const Vec *,const float *,float,float);
    __declspec(dllexport) int support_54fba0();
    __declspec(dllexport) int support_54c7c0(const Vec *,const float *,float,float);
    __declspec(dllexport) int support_54cd70(const Vec *,const float *,float,float);
    __declspec(dllexport) int support_54b370(const Vec *,const float *,float,float);
    __declspec(dllexport) int support_54c5f0(const Vec *,const float *,float,float);
    __declspec(dllexport) int support_54c2f0(const Vec *,const float *,float,float);
    void track_beam(float target);
    void place_beam(const Vec &base);
    void release_beam(const RegionRecipe &recipe);
    __declspec(dllexport) int support_54d370();
    __declspec(dllexport) int support_54c080();
    __declspec(dllexport) int support_54c830();
    __declspec(dllexport) int support_54dc40();
    __declspec(dllexport) int support_54b780();
    __declspec(dllexport) int support_54b750();
    __declspec(dllexport) int support_54b380();
    __declspec(dllexport) int support_54ada0();
    __declspec(dllexport) int support_54adc0();
    __declspec(dllexport) int support_54b0c0();
    __declspec(dllexport) int support_54aa00(int);
    __declspec(dllexport) int support_54ba40(int);
    __declspec(dllexport) int support_54bb20(int);
    __declspec(dllexport) int support_54c2d0(int);
    __declspec(dllexport) int support_54df00(int);
    __declspec(dllexport) int support_54b3e0(int);
    __declspec(dllexport) int support_54ad90(int);
    __declspec(dllexport) int support_54aca0(int);
    __declspec(dllexport) int support_54c7a0();
    __declspec(dllexport) int support_54c540();
    __declspec(dllexport) int support_54a960();
    __declspec(dllexport) int support_54def0(int);
    __declspec(dllexport) int support_54bc00(int);
    __declspec(dllexport) int support_54b3f0(int);
    __declspec(dllexport) int support_54b5c0(int);
    __declspec(dllexport) int support_54b270(int);
    __declspec(dllexport) int support_54afc0(int);
    __declspec(dllexport) int support_54acb0(int);
    __declspec(dllexport) int support_54b7a0(int);
    __declspec(dllexport) int support_54c430(int);
    __declspec(dllexport) int support_54d9e0(int);
    __declspec(dllexport) int support_54b830(int);
    __declspec(dllexport) int support_54ccf0(int);
    __declspec(dllexport) int support_54b9a0(int);
    __declspec(dllexport) int support_54d960(int);
    Initializer initialize;
    Updater update;
    void *unknown;
    Contact contact;
    Motion motion;
    unsigned active; FoundTarget target_id; unsigned mode,power,script;
    float width,height;
    struct StateRange { float turn, acceleration, remaining[6]; } area;
    unsigned code,actor_token;
    StateRange timing;
    Vec locked_at;
    Bank *bank;
    const void *origin;
    u8 visible;
    unsigned default_flags,side;
    AttackPool *owner;
    DropSide *context;
    inline void attach(int,DropSide *,HookQueue<AttackSlot> &);
    __declspec(dllexport) AttackSlot *support_42f020();
    void support_54f020();
    __declspec(dllexport) int support_54df10();
    __declspec(dllexport) int support_54e960(int key,int tick,const Vec *position,const void *source,int side);
};
static_assert(sizeof(Motion)==72 && sizeof(AttackSlot)==0x128 &&
    __builtin_offsetof(AttackSlot,motion)==0x54 &&
    __builtin_offsetof(AttackSlot,area)==0xb8 &&
    __builtin_offsetof(AttackSlot,timing)==0xe0 &&
    __builtin_offsetof(AttackSlot,default_flags)==0x118);
static_assert(sizeof(AttackSlot::Initializer)==4 && sizeof(AttackSlot::Updater)==4);
template <class Handler, unsigned Size> struct ShotCatalog {
    Handler handlers[Size];
    constexpr Handler operator[](int i) const { return handlers[i]; }
};
using LaunchCatalog = ShotCatalog<AttackSlot::Initializer, 24>;
using UpdateCatalog = ShotCatalog<AttackSlot::Updater, 16>;
extern "C" {
extern const Vec shot_origin;
extern const LaunchCatalog shot_initializers;
extern const UpdateCatalog shot_updates;
extern void *shot_unknown[1];
extern AttackSlot::Contact shot_contacts[11];
}
