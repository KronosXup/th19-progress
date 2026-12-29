#include "vars.h"
#include "rng.h"
#include "clock.inl"
#include "stream.inl"
#include "numeric.inl"
#include "operands.inl"
#include "reward.inl"
#include "notices.inl"
#include "distance.inl"
#include "ease.inl"
#include "channels.inl"
#include "bytecode.inl"
#include "effect.inl"
#include "attach.inl"
#include "spawn.inl"
#include "credits.inl"
#include "pending.inl"
#include "prepare_program.inl"
#include "tree.inl"
#include "life.inl"
#include "phase_steps.inl"

#include "object_signals.inl"

#include "beam.inl"

#include "drop.inl"

#include "pickup.inl"

#include "avatar.h"
#include "avatar.inl"

#include "partners.inl"

#include "drive.inl"
#include "broadcasts.inl"

#include "route768.inl"

#include "bounded.h"
#include "notices.h"
struct EffectAvatar {
    u8 header[0x44];
    Bank *bank;
    u8 middle[0x68c-0x48];
    Vec position;
};
struct EffectGauge { u8 prefix[0x8c]; int value; };
struct EffectEnv {
    u8 start[4];
    EffectAvatar *player;
    u8 middle[0x2c-8];
    EffectGauge *gauge;
};
static __forceinline void initialize_scale(FloatLine &s,int frames,int method,float begin,float end) {
    s.frames=frames; s.method=method; s.first=begin; s.current=begin; s.last=end;
}
struct ActionEffect {
    u8 header[0x88];
    Timer begin;
    Vec position;
    u8 filler[0xcc-0xa8];
    int side;
    EffectEnv *owner;
    Handle animation;
    u8 spare[4];
    FloatLine size;
    u8 unknown[4];
    unsigned active;
    u8 tail[0x134-0x114];
    Handle secondary;
    __declspec(dllexport) int f_421f80(int);
    __declspec(dllexport) int f_422150();
};
static_assert(__builtin_offsetof(ActionEffect,begin)==0x88 &&
              __builtin_offsetof(ActionEffect,position)==0x9c &&
              __builtin_offsetof(ActionEffect,owner)==0xd0 &&
              __builtin_offsetof(ActionEffect,active)==0x110 &&
              __builtin_offsetof(ActionEffect,secondary)==0x134);
int ActionEffect::f_421f80(int) {
    if (!active) {
        position=owner->player->position;
        start(begin);
        Handle h;
        Bank *bank=owner->player->bank;
        bank->f_4cb960(&h,bank->number,8,&position,0.f,-1,0,nullptr);
        secondary=h;
        auto *gauge=owner->gauge;
        float power=float(gauge->value=bounds::clamp(gauge->value,0,200));
        initialize_scale(size,10,4,1.f,power*48.f/100.f);
        start(size.time);
        float pan=side!=0?100.f:-100.f;
        notice.enqueue(41,int(pan*1000.f/192.f));
    }
    return 0;
}
int ActionEffect::f_422150() {
    active=1;
    position=owner->player->position;
    start(begin);
    Handle h;
    Bank *bank=owner->player->bank;
    bank->f_4cb960(&h,bank->number,10,&position,0.f,-1,0,nullptr);
    animation=h;
    size.frames=60;
    size.method=4;
    size.first=1.f;
    size.last=128.f;
    size.current=1.f;
    start(size.time);
    float pan=side!=0?100.f:-100.f;
    notice.enqueue(41,int(pan*1000.f/192.f));
    return 0;
}
