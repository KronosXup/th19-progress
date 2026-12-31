#include "request.h"
AttackSpec *AttackSpec::reset_request() {
    position.x=0;position.y=0;position.z=0;
    parameter4=0;parameter5=0;hit_points=0;mirrored=0;flags=0;
    integer0=0;integer1=0;integer2=0;integer3=0;
    real0=0.f;real1=0.f;real2=0.f;real3=0.f;real4=0.f;real5=0.f;real6=0.f;real7=0.f;
    parent_id=0;
    return this;
}

extern "C" {
extern const char boss_attack[]="BossAttack";
extern const char selected_boss_attack[]="BossAttack";
}
// Slots 6 and 7 both end at the actual virtual slot 17.
#include "extra_request.h"
#include "ex_base.inl"
struct ExQueue : HookQueue<ExtraAttackBaseInf> {
    ExNode *cursor[4];
    int depth;
    inline ExNode *first() {
        if (cursor[depth] && ++depth >= 4)
            depth=3;
        auto *p=head.edges.next;
        if(p)cursor[depth]=p->edges.next;
        else cursor[depth]=nullptr;
        return p;
    }
    inline ExNode *next() {
        auto *p=cursor[depth];
        if(p)cursor[depth]=p->edges.next;
        return p;
    }
};
struct RoleMeter {
    u8 before[0x18];
    struct EXOwner *spawner;
    int charge;
    int boss_points,extra_points;
    u8 to_mode[8];
    int pending_mode,status;
    int cap,count;
    int identifier;
    int pending[100];
    Vec position;
};
static_assert(__builtin_offsetof(ExtraAttackBaseInf,age)==0x58 && sizeof(ExQueue)==40 && __builtin_offsetof(DropSide,role_meter)==56);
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
    virtual int generate(ExSpawnArgs *) = 0;
    virtual void reserved11() = 0;
    virtual void reserved12() = 0;
    virtual __declspec(dllexport) int support_417280();
    virtual void reserved14() = 0;
    virtual void reserved15() = 0;
    virtual void reserved16() = 0;
    virtual int begin_attack(int) = 0;
    u8 prefix[0x18-4];
    Vec center;
    u8 to_children[0x60-0x24];
    ExQueue children;
    Clock age;
    Vec origin;
    Handle effect,warning;
    int left_id,right_id;
    int active,kind,timer,extra_level,boss_level,side;
    DropSide *context;
    __declspec(dllexport) int support_50d640();
    __declspec(dllexport) int support_50db70(int);
    __declspec(dllexport) int support_50d800();
    __declspec(dllexport) int support_50d740(int);
};
static_assert(sizeof(EXOwner)==0xd4 && __builtin_offsetof(EXOwner,side)==0xcc &&
              __builtin_offsetof(DropSide,alert)==0x18 && __builtin_offsetof(ActorPlayer,effects)==0x48);
int EXOwner::support_50db70(int attack_kind) {
    animation->pool=side;
    Bank *alert_bank=context->alert->bank;
    int id;
    if (side==0)id=attack_kind==3?17:19;
    else id=attack_kind==3?18:20;
    Handle result;
    alert_bank->support_4cb960(&result,alert_bank->number,id,nullptr,0.f,-1,4,nullptr);
    warning=result;
    Bank *effect_bank=context->player->effects;
    int effect_id=side==0?left_id:right_id;
    effect_bank->support_4cb960(&result,effect_bank->number,effect_id,nullptr,0.f,-1,4,nullptr);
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
int EXOwner::support_50d800() {
    if (!(pause_state->flags & 0x80000)) {
        AttackSpec request;
        request.reset_request();
        request.position=center;
        request.hit_points=200;
        request.parameter4=0;
        animation->pool=1-side;
        request.parameter5=0;
        request.parent_id=0;
        drop_sides[1-side].focus_gate->post(boss_attack,&request);
        begin_attack(4);
    }
    return 0;
}
int EXOwner::support_50d740(int selected) {
    if (!(pause_state->flags & 0x80000)) {
        AttackSpec request;
        request.reset_request();
        request.position=center;
        request.hit_points=200;
        request.parameter4=0;
        animation->pool=1-side;
        request.parameter5=0;
        request.parent_id=0;
        drop_sides[1-side].focus_gate->selection=selected;
        drop_sides[1-side].focus_gate->post(selected_boss_attack,&request);
        begin_attack(4);
    }
    return 0;
}

int EXOwner::support_50d640() {
    for(auto *node=children.first();node;node=children.next()) {
        if(node->object->update()) {
            if(!node->object->args.settled) {
                auto *meter=drop_sides[side].role_meter;
                int *p=meter->pending;
                int *end=p+100;
                while(p!=end) {
                    if(!*p) {*p=meter->identifier;break;}
                    ++p;
                }
            }
            node->object->retire();
        }
    }
    return 0;
}

int EXOwner::support_417280(){for(auto *cur=children.first();cur;cur=children.next())cur->object->finish();return 0;}
