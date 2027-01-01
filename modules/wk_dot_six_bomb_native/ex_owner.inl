#include "request.h"
AttackSpec *AttackSpec::reset_request() {
    position.x=0;position.y=0;position.z=0;
    u=0;v=0;amount=0;
    g=0;h=0;ia=0;ib=0;ic=0;id=0;fa=0;fb=0;fc=0;fd=0;q=0;r=0;s=0;t=0;flags=0;
    return this;
}

extern "C" {
extern const char boss_attack[]="BossAttack";
extern const char selected_boss_attack[]="BossAttack";
}
// Slots 6 and 7 both end at the actual virtual slot 17.
struct ExSpawnArgs {
    Vec source;
    Vec destination, tangent_a, tangent_b;
    int attribute, code, policy;
    int side;
    int mode, variant, mark, override_tangents, settled;
    // Every path starts empty, including the middle route's Y coordinate.
    inline void prepare_choice() {
        auto *storage = reinterpret_cast<unsigned char *>(this);
        constexpr auto length = __builtin_offsetof(ExSpawnArgs, attribute);
        constexpr auto block = 4 * sizeof(float);
        static_assert(length == 3 * block);
        memset(storage, 0, 2 * block);
        memset(storage + 2 * block, 0, block);
        attribute = 0;
        code = 0;
        policy = 0;
        constexpr auto modes = __builtin_offsetof(ExSpawnArgs, mode);
        memset(storage + modes, 0, __builtin_offsetof(ExSpawnArgs, settled) - modes);
        settled = 0;
    }
    // Zero trajectory depth, tangents and attributes together. The producer
    // fills source, destination XY and side before dispatching the request.
    inline void prepare_trajectory() {
        source.x = 0.f;
        source.y = 0.f;
        source.z = 0.f;
        auto *storage = reinterpret_cast<unsigned char *>(this);
        constexpr auto depth = __builtin_offsetof(ExSpawnArgs, destination) + __builtin_offsetof(Vec, z);
        memset(storage + depth, 0, __builtin_offsetof(ExSpawnArgs, code) - depth);
        code = 0;
        policy = 0;
    }
    // Aimed requests replace all three coordinates, including depth.
    inline void prepare_aimed_wave() {
        source.x = 0.f;
        source.y = 0.f;
        source.z = 0.f;
        auto *storage = reinterpret_cast<unsigned char *>(this);
        constexpr auto tangents = __builtin_offsetof(ExSpawnArgs, tangent_a);
        memset(storage + tangents, 0, __builtin_offsetof(ExSpawnArgs, policy) - tangents);
        policy = 0;
        settled = 0;
        constexpr auto modes = __builtin_offsetof(ExSpawnArgs, mode);
        memset(storage + modes, 0, __builtin_offsetof(ExSpawnArgs, settled) - modes);
    }
    inline void prepare_wave() {
        prepare_trajectory();
        auto *storage = reinterpret_cast<unsigned char *>(this);
        constexpr auto modes = __builtin_offsetof(ExSpawnArgs, mode);
        memset(storage + modes, 0, __builtin_offsetof(ExSpawnArgs, settled) - modes);
        settled = 0;
    }
};
struct ExChild {
    virtual ExChild *destroy(unsigned mode) = 0;
    virtual int begin(const ExSpawnArgs *) = 0;
    virtual int update() = 0;
    virtual int draw() = 0;
    virtual int finish() = 0;
    virtual int retire() = 0;
    ExSpawnArgs args;
};
using ExNode = Hook<ExChild>;
struct ExQueue : HookQueue<ExChild> {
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
static_assert(sizeof(ExChild)==0x58 && sizeof(ExQueue)==40 && __builtin_offsetof(DropSide,role_meter)==56);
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
    virtual void reserved13() = 0;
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
int EXOwner::support_50d740(int selected) {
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
