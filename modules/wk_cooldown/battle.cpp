#include "vars.h"
struct Profile;
struct AlertSource;
struct ChargeVisualPlayer {
    u8 prefix[0x44];
    Bank *effects;
    u8 before_position[0x68c-0x48];
    Vec position;
    u8 before_direction[0x20f4-0x698];
    float direction_input;
    struct FixedSlot {int x,y; u8 payload[0x120];};
    __forceinline const FixedSlot &slot(int i) const {
        return *reinterpret_cast<const FixedSlot *>(reinterpret_cast<const u8 *>(this)+(i<100?0x778:-0x6098)+i*0x128);
    }
};
struct ChargeVisualContext {
    u8 prefix[4];
    ChargeVisualPlayer *player;
    u8 before_alert[0x28-8];
    AlertSource *cooldown_source;
    Profile *profile;
};

struct TwinCast {
    u8 prefix[0x18];
    Vec position;
    u8 before_context[0xd0-0x24];
    ChargeVisualContext *context;
    Handle lower,upper;
    FloatLine scale;
    u8 before_duration[0x120-0x10c];
    Timer duration;
    __declspec(dllexport) int f_41e5e0();
};
static_assert(__builtin_offsetof(TwinCast,position)==0x18 &&
    __builtin_offsetof(TwinCast,context)==0xd0 &&
    __builtin_offsetof(TwinCast,lower)==0xd4 &&
    __builtin_offsetof(TwinCast,upper)==0xd8 &&
    __builtin_offsetof(TwinCast,scale)==0xdc &&
    __builtin_offsetof(TwinCast,duration)==0x120);
int TwinCast::f_41e5e0() {
    position=context->player->position;
    Handle h;
    auto *library=context->player->effects;
    library->f_4cb960(&h,library->number,13,&position,0.f,-1,0,nullptr);
    upper=h;
    lower.dispose();
    library=context->player->effects;
    library->f_4cb960(&h,library->number,12,&position,0.f,-1,0,nullptr);
    lower=h;
    scale.frames=170;
    scale.method=4;
    scale.first=20.f;
    scale.last=420.f;
    scale.current=20.f;
    start(scale.time,0);
    start(duration,170);
    return 0;
}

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

struct AlertSource {
    u8 prefix[0x10];
    Bank *bank;
};
struct EffectSource {
    u8 prefix[0x48];
    Bank *bank;
};
struct AttackLevels {
    u8 prefix[0x38];
    int extra,boss;
};
struct AttackContext {
    u8 prefix[4];
    EffectSource *effect;
    u8 before_alert[0x18-8];
    AlertSource *alert;
    u8 before_levels[0x2c-0x1c];
    AttackLevels *levels;
};
struct AttackActivation {
    u8 prefix[0xa8];
    Handle effect,warning;
    int left_id,right_id;
    int active,kind,timer,extra_level,boss_level,side;
    AttackContext *context;
    __declspec(dllexport) int f_50db70(int attack_kind);
};
static_assert(__builtin_offsetof(AttackActivation,side)==0xcc && __builtin_offsetof(AttackActivation,context)==0xd0 &&
              __builtin_offsetof(AttackContext,alert)==0x18 && __builtin_offsetof(AttackContext,levels)==0x2c &&
              __builtin_offsetof(PauseState,attack_pause)==0x144 && __builtin_offsetof(Manager,pool)==0x710);
int AttackActivation::f_50db70(int attack_kind) {
    animation->pool=side;
    Bank *alert_bank=context->alert->bank;
    int id;
    if (side==0)id=attack_kind==3?17:19;
    else id=attack_kind==3?18:20;
    Handle result;
    alert_bank->f_4cb960(&result,alert_bank->number,id,nullptr,0.f,-1,4,nullptr);
    warning=result;
    Bank *effect_bank=context->effect->bank;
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
    extra_level=context->levels->extra=bounds::clamp(context->levels->extra,0,7);
    boss_level=context->levels->boss=bounds::clamp(context->levels->boss,0,7);
    return 0;
}
void Manager::flag_tree(Object *obj) {
    if (obj) {
        obj->state = 1;
        for (Link *child = obj->children.edges.next; child; child = child->edges.next)
            flag_tree(child->object);
    }
}
void Handle::dispose() {
    Manager *pool = animation;
    if (Object *obj = pool->lookup(*this)) {
        obj->state = 1;
        for (Link *child = obj->children.edges.next; child; child = child->edges.next)
            pool->flag_tree(child->object);
    }
    v = 0;
}

struct FixedPosition {
    int x,y;
};
struct AttackEffectSlot {
    int state;
    u8 prefix[0x70-4];
    FixedPosition position,previous,offsets[2];
    u8 before_handle[0xdc-0x90];
    Handle handle;
    u8 before_owner[0xfc-0xe0];
    unsigned owner_id;
    u8 before_age[0x114-0x100];
    int age;
    u8 tail[0x128-0x118];
};
struct EffectPlayer {
    u8 prefix[0x698];
    FixedPosition position;
    u8 before_slots[0x1290-0x6a0];
    AttackEffectSlot slots[12];
    int alternate;
};
struct EffectBankReference {
    u8 prefix[0x10];
    Bank *bank;
};
struct EffectContext {
    u8 prefix[4];
    EffectPlayer *player;
    u8 before_bank[0x20-8];
    EffectBankReference *effects;
};
struct AttackEffectRequest {
    u8 prefix[8];
    unsigned owner_id;
    u8 before_last[0x1c-0xc];
    Handle last;
    u8 before_context[0x5c-0x20];
    EffectContext *context;
    __declspec(dllexport) AttackEffectSlot *f_4dea70(int x1,int y1,int x2,int y2,int script);
};
static_assert(sizeof(AttackEffectSlot)==0x128 && __builtin_offsetof(AttackEffectSlot,handle)==0xdc &&
              __builtin_offsetof(AttackEffectSlot,owner_id)==0xfc && __builtin_offsetof(AttackEffectSlot,age)==0x114 &&
              __builtin_offsetof(EffectPlayer,slots)==0x1290 && __builtin_offsetof(EffectPlayer,alternate)==0x2070);
__forceinline AttackEffectSlot *find_available(AttackEffectSlot *slot) {
    for (unsigned i=0;i<12;++i,++slot) {
        if (!slot->state)return slot;
    }
    return nullptr;
}
AttackEffectSlot *AttackEffectRequest::f_4dea70(int x1,int y1,int x2,int y2,int script) {
    auto *slot=find_available(context->player->slots);
    if (slot) {
    slot->state=2;
    slot->handle.dispose();
    slot->owner_id=owner_id;
    slot->offsets[0]={0,int(unsigned(y1)<<7)};
    slot->offsets[1]={0,int(unsigned(y2)<<7)};
    auto *player=context->player;
    const auto &offset=slot->offsets[player->alternate!=0];
    int x=int(unsigned(offset.x)+unsigned(player->position.x));
    int y=int(unsigned(player->position.y)+unsigned(offset.y));
    slot->position.x=x;slot->position.y=y;slot->previous.x=x;slot->previous.y=y;
    Bank *bank=context->effects->bank;
    Handle result;
    bank->f_4cb960(&result,bank->number,script,nullptr,0.f,14,0,nullptr);
    last=result;
    slot->handle=result;
    Object *object=animation->lookup(slot->handle);
    if (!object)slot->handle.v=0;
    object->world.y=-999.f;
    slot->age=0;
    }
    return slot;
}

struct ChargeVisual {
    u8 prefix[0x88];
    Timer age;
    Vec position;
    u8 middle[0xcc-0xa8];
    int side;
    ChargeVisualContext *context;
    FloatLine expansion;
    u8 before_effect[4];
    Handle effect;
    u8 before_active[4];
    int active;
    __declspec(dllexport) int f_4251f0(const Vec *pos);
    __declspec(dllexport) int f_425390();
};
static_assert(__builtin_offsetof(ChargeVisual,age)==0x88 &&
    __builtin_offsetof(ChargeVisual,position)==0x9c &&
    __builtin_offsetof(ChargeVisual,side)==0xcc &&
    __builtin_offsetof(ChargeVisual,context)==0xd0 &&
    __builtin_offsetof(ChargeVisual,expansion)==0xd4 &&
    __builtin_offsetof(ChargeVisual,effect)==0x108 &&
    __builtin_offsetof(ChargeVisual,active)==0x110);
int ChargeVisual::f_4251f0(const Vec *pos) {
    if (!active && age.current<0) {
        effect.dispose();
        Handle result;
        Bank *bank=context->player->effects;
        create_at_layer(bank,&result,bank->number,{9,-1});
        effect=result;
        start(age,0);
        position=*pos;
        expansion.frames=10;
        expansion.method=4;
        expansion.first=1.f;
        expansion.last=64.f;
        expansion.current=1.f;
        start(expansion.time,0);
        notice.enqueue(44,int((side==0?-100.f:100.f)*1000.f/192.f));
    }
    return 0;
}

int ChargeVisual::f_425390() {
    if (!active) {
    active=1;
    effect.dispose();
    Handle result;
    Bank *bank=context->player->effects;
    create_at_layer(bank,&result,bank->number,{10,-1});
    effect=result;
    start(age,0);
    expansion.frames=50;
    expansion.method=0;
    expansion.first=64.f;
    expansion.last=260.f;
    expansion.current=64.f;
    start(expansion.time,0);
    notice.enqueue(45,int((side==0?-100.f:100.f)*1000.f/192.f));
    return 0;
    }
    return -1;
}

struct ChargeMotion {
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
};
struct ChargeCluster {
    const void *ops;
    Timer age;
    ChargeMotion movement;
    Handle main;
    int side;
    ChargeVisualContext *context;
    FloatLine scale;
    float radius;
    unsigned extra;
    Handle satellites[2];
    Vec centers[2];
    __declspec(dllexport) int f_426140();
    __declspec(dllexport) int f_426360();
};
static_assert(sizeof(ChargeMotion)==72 &&
    __builtin_offsetof(ChargeCluster,age)==4 &&
    __builtin_offsetof(ChargeCluster,movement)==0x18 &&
    __builtin_offsetof(ChargeCluster,main)==0x60 &&
    __builtin_offsetof(ChargeCluster,context)==0x68 &&
    __builtin_offsetof(ChargeCluster,scale)==0x6c &&
    __builtin_offsetof(ChargeCluster,radius)==0x9c &&
    __builtin_offsetof(ChargeCluster,satellites)==0xa4 &&
    __builtin_offsetof(ChargeCluster,centers)==0xac);
static __forceinline void initialize_scale(FloatLine &s,int frames,int method,float begin,float end) {
    s.frames=frames; s.method=method; s.first=begin; s.current=begin; s.last=end;
}
static __forceinline void retire_satellite(Handle &h) {
    Manager *m=animation;
    if (Object *o=m->lookup(h)) {
        o->state=1;
        for(Link *child=o->children.edges.next;child;child=child->edges.next)
            m->flag_tree(child->object);
    }
    h.v=0;
}
int ChargeCluster::f_426140() {
    main.dispose();
    Handle h;
    auto *bank=context->player->effects;
    create_at_layer(bank,&h,bank->number,{11,-1});
    main=h;
    for(auto &sat:satellites) {
        retire_satellite(sat);
        Handle replacement;
        auto *library=context->player->effects;
        create_at_layer(library,&replacement,library->number,{11,-1});
        sat=replacement;
    }
    int &power=context->profile->strength;
    int strength=power=bounds::clamp(power,0,200);
    initialize_scale(scale,10,4,1.f,float(strength)*40.f/100.f);
    start(scale.time,0);
    movement.pos=context->player->position;
    movement.speed=0.f;
    start(age,0);
    return 0;
}

static __forceinline void set_world(Manager *m,Handle h,const Vec &p) {if (Object *o=m->lookup(h))o->world=p;}
static __forceinline void set_stretch(Manager *m,Handle h,float x,float y) {if (Object *o=m->lookup(h)){o->stretch.x=x;o->stretch.y=y;}}
int ChargeCluster::f_426360() {
    radius=scale.f_402c30();
    Manager *manager=animation;
    movement.pos=context->player->position;
    set_world(manager,main,movement.pos);
    set_stretch(manager,main,radius,radius);
    for(int i=0;i<2;++i) {
        const auto &p=context->player->slot(i);
        centers[i].x=float(p.x)/128.f;
        centers[i].y=float(p.y)/128.f;
        centers[i].z=0.f;
        set_world(animation,satellites[i],centers[i]);
        set_stretch(animation,satellites[i],radius,radius);
    }
    age++;
    return 0;
}

struct DirectionalChargeCluster {
    const void *ops;
    Timer age;
    ChargeMotion movement;
    Handle main;
    int side;
    ChargeVisualContext *context;
    FloatLine scale;
    float radius;
    unsigned extra;
    Angle direction;
    Handle satellites[2];
    Vec centers[2];
    __declspec(dllexport) int f_41f470() {
        main.dispose();
        Handle h;
        auto *library=context->player->effects;
        create_at_layer(library,&h,library->number,{10,-1});
        main=h;
        satellites[0].dispose();
        library=context->player->effects;
        create_at_layer(library,&h,library->number,{10,-1});
        satellites[0]=h;
        satellites[1].dispose();
        library=context->player->effects;
        create_at_layer(library,&h,library->number,{10,-1});
        satellites[1]=h;
        {
            int &power=context->profile->strength;
            int strength=power=bounds::clamp(power,0,200);
            initialize_scale(scale,10,4,1.f,float(strength)*28.f/100.f);
            start(scale.time,0);
        }
        movement.pos=context->player->position;
        const float &x=context->player->direction_input;
        float theta;
        if (x<-.1f)
            theta=-(pi/180.f)*7.f;
        else if (x>.1f)
            theta=(pi/180.f)*7.f;
        else
            theta=0.f;
        direction.value=wrap(theta);
        movement.heading.value=wrap(direction.value);
        movement.speed=0.f;
        start(age,0);
        return 0;
        }
    __declspec(dllexport) int f_429950() {
        main.dispose();
        Handle h;
        auto *library=context->player->effects;
        create_at_layer(library,&h,library->number,{11,-1});
        main=h;
        satellites[0].dispose();
        library=context->player->effects;
        create_at_layer(library,&h,library->number,{11,-1});
        satellites[0]=h;
        satellites[1].dispose();
        library=context->player->effects;
        create_at_layer(library,&h,library->number,{11,-1});
        satellites[1]=h;
        {
            int &power=context->profile->strength;
            int strength=power=bounds::clamp(power,0,200);
            initialize_scale(scale,10,4,1.f,float(strength)*48.f/100.f);
            start(scale.time,0);
        }
        movement.pos=context->player->position;
        const float &x=context->player->direction_input;
        float theta;
        if (x<-.1f)
            theta=-(pi/180.f)*7.f;
        else if (x>.1f)
            theta=(pi/180.f)*7.f;
        else
            theta=0.f;
        direction.value=wrap(theta);
        movement.heading.value=wrap(direction.value);
        movement.speed=0.f;
        start(age,0);
        return 0;
        }
};
static_assert(__builtin_offsetof(DirectionalChargeCluster,main)==0x60 &&
    __builtin_offsetof(DirectionalChargeCluster,direction)==0xa4 &&
    __builtin_offsetof(DirectionalChargeCluster,satellites)==0xa8 &&
    __builtin_offsetof(DirectionalChargeCluster,centers)==0xb0 &&
    __builtin_offsetof(ChargeVisualPlayer,direction_input)==0x20f4);
struct LateCharge {
    u8 prefix[0x88];
    Timer age;
    u8 before_context[0xd0-0x9c];
    ChargeVisualContext *context;
    FloatLine scale;
    u8 before_position[4];
    Vec position;
    Handle effect;
    u8 before_active[4];
    int active;
    __declspec(dllexport) int f_42e6c0();
};
static_assert(__builtin_offsetof(LateCharge,age)==0x88 &&
    __builtin_offsetof(LateCharge,context)==0xd0 &&
    __builtin_offsetof(LateCharge,scale)==0xd4 &&
    __builtin_offsetof(LateCharge,position)==0x108 &&
    __builtin_offsetof(LateCharge,effect)==0x114 &&
    __builtin_offsetof(LateCharge,active)==0x11c);
int LateCharge::f_42e6c0() {
    if (!active) {
        active=1;
        start(age,0);
        Handle h;
        auto *library=context->player->effects;
        create_at_layer(library,&h,library->number,{10,-1});
        Manager *manager=animation;
        effect=h;
        if (Object *o=manager->lookup(effect))
            o->world=context->player->position;
        scale.frames=90;
        scale.method=4;
        scale.first=1.f;
        scale.last=320.f;
        scale.current=1.f;
        start(scale.time,0);
        position=context->player->position;
        return 0;
    }
    return -1;
}

struct ChargeCooldown {
    int state;
    Clock age;
    int deadline;
    Handle effect;
    int side;
    ChargeVisualContext *context;
    __declspec(dllexport) void f_544dd0();
};
static_assert(__builtin_offsetof(ChargeCooldown,age)==4 && __builtin_offsetof(ChargeCooldown,deadline)==0x18 && __builtin_offsetof(ChargeCooldown,effect)==0x1c && __builtin_offsetof(ChargeCooldown,side)==0x20 && __builtin_offsetof(ChargeCooldown,context)==0x24);
static_assert(__builtin_offsetof(ChargeVisualContext,cooldown_source)==0x28 && __builtin_offsetof(Profile,cooldown)==0xa4);
void ChargeCooldown::f_544dd0() {
    switch(state) {
    case 2:
        if (age.current>=deadline) {
            state=1;
            start(age,0);
            int &cooldown=context->profile->cooldown;
            cooldown=bounds::clamp(cooldown,0,60000);
            deadline+=cooldown;
            return;
        }
        break;
    case 1:
        if (!effect.v) {
            Handle h;
            auto *ctx=context;
            Bank *bank=ctx->cooldown_source->bank;
            bank->f_4cb960(&h,reinterpret_cast<int>(ctx),1,&ctx->player->position,0.f,-1,0,nullptr);
            effect=h;
            notice.enqueue(59,int((side==0?-100.f:100.f)*1000.f/192.f));
        }
        if (Object *o=animation->lookup(effect))
            o->world=context->player->position;
        break;
    }
    age++;
}
