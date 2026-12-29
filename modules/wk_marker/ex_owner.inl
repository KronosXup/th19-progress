#include "request.h"
AttackSpec *AttackSpec::reset_request() {
    position.x=0;position.y=0;position.z=0;
    u=0;v=0;amount=0;
    g=0;h=0;i=0;j=0;k=0;l=0;m=0;n=0;o=0;p=0;q=0;r=0;s=0;t=0;flags=0;
    return this;
}

extern "C" {
extern const char boss_attack[]="BossAttack";
extern const char selected_boss_attack[]="BossAttack";
}
// Slots 6 and 7 both end at the actual virtual slot 17.
struct EXOwner {
    virtual void reserved0() = 0;
    virtual void reserved1() = 0;
    virtual void reserved2() = 0;
    virtual void reserved3() = 0;
    virtual void reserved4() = 0;
    virtual void reserved5() = 0;
    virtual void reserved6() = 0;
    virtual void reserved7() = 0;
    virtual void reserved8() = 0;
    virtual void reserved9() = 0;
    virtual void reserved10() = 0;
    virtual void reserved11() = 0;
    virtual void reserved12() = 0;
    virtual void reserved13() = 0;
    virtual void reserved14() = 0;
    virtual void reserved15() = 0;
    virtual void reserved16() = 0;
    virtual int begin_attack(int) = 0;
    u8 prefix[0x18-4];
    Vec center;
    u8 to_effect[0xa8-0x24];
    Handle effect,warning;
    int left_id,right_id;
    int active,kind,timer,extra_level,boss_level,side;
    DropSide *context;
    __declspec(dllexport) int f_50db70(int);
    __declspec(dllexport) int f_50d800();
    __declspec(dllexport) int f_50d740(int);
};
static_assert(sizeof(EXOwner)==0xd4 && __builtin_offsetof(EXOwner,side)==0xcc &&
              __builtin_offsetof(DropSide,alert)==0x18 && __builtin_offsetof(ActorPlayer,effects)==0x48);
int EXOwner::f_50db70(int attack_kind) {
    animation->pool=side;
    Bank *alert_bank=context->alert->bank;
    int id;
    if (side==0)id=attack_kind==3?17:19;
    else id=attack_kind==3?18:20;
    Handle result;
    alert_bank->f_4cb960(&result,alert_bank->number,id,nullptr,0.f,-1,4,nullptr);
    warning=result;
    Bank *effect_bank=context->player->effects;
    int effect_id=side==0?left_id:right_id;
    effect_bank->f_4cb960(&result,effect_bank->number,effect_id,nullptr,0.f,-1,4,nullptr);
    effect=result;
    animation->pool=side;
    pause_state->flags|=0x40000;
    pause_state->attack_pause=40;
    notice.enqueue(77,0);
    kind=attack_kind;
    active=1;
    timer=60;
    extra_level=context->profile->extra=bounds::clamp(context->profile->extra,0,7);
    boss_level=context->profile->boss=bounds::clamp(context->profile->boss,0,7);
    return 0;
}
int EXOwner::f_50d800() {
    if (!(pause_state->flags & 0x80000)) {
        AttackSpec request;
        request.reset_request();
        request.position=center;
        request.amount=200;
        request.u=0;
        animation->pool=1-side;
        request.v=0;
        request.flags=0;
        drop_sides[1-side].focus_gate->post(boss_attack,&request);
        begin_attack(4);
    }
    return 0;
}
int EXOwner::f_50d740(int selected) {
    if (!(pause_state->flags & 0x80000)) {
        AttackSpec request;
        request.reset_request();
        request.position=center;
        request.amount=200;
        request.u=0;
        animation->pool=1-side;
        request.v=0;
        request.flags=0;
        drop_sides[1-side].focus_gate->selection=selected;
        drop_sides[1-side].focus_gate->post(selected_boss_attack,&request);
        begin_attack(4);
    }
    return 0;
}
