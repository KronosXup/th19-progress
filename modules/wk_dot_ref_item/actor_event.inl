
#include "notices.h"
struct ActorRecord;
struct DropSide;
using ActorNode=Hook<ActorRecord>;
struct ActorRecord {
    __declspec(dllexport) void support_42ffe0(float);
    ActorRecord() {
        clear_bytes(this,0,sizeof(*this));
        allocation = 1u << 24;
    }
    unsigned allocation;
    ActorNode node;
    unsigned flags;
    float radius, inner, growth, rotation, spin;
    union { int count; float width; };
    float height;
    Motion motion;
    Clock time;
    unsigned token, shot;
    int value, extra, limit, state, damage, cooldown, total, reserved, special, segments;
    int index;
    DropSide *side;
    __declspec(dllexport) void release_live();
};
static_assert(__builtin_offsetof(ActorRecord,token)==0x90 && __builtin_offsetof(ActorRecord,side)==0xc4);
struct ActorList : HookQueue<ActorRecord> {
    ActorNode *scan[4];
    int depth;
    inline ActorNode *first() {
        if(scan[depth]) {
            ++depth;
            if(depth>=4)depth=3;
        }
        ActorNode *node=head.edges.next;
        if(node)scan[depth]=node->edges.next; else scan[depth]=nullptr;
        return node;
    }
    inline ActorNode *next() {
        ActorNode *node=scan[depth];
        if(node)scan[depth]=node->edges.next;
        return node;
    }
    inline void end() {
        scan[depth]=nullptr;
        if(depth>0)--depth;
    }
};
struct RegionId { unsigned value; };
struct ActorPool {
    u8 prefix[0x6410];
    unsigned serial;
    ActorList live;
    HookQueue<ActorRecord> spare;
    u8 reserve_state[0x647c-0x6450];
    int index;
    inline void advance_serial() {
        unsigned next=(serial+1u)&65535u;
        if (!next) next=1;
        serial=(unsigned(index)<<16)|next;
    }
    __declspec(noinline) ActorRecord *acquire_region();
    __declspec(noinline) RegionId create_circle(const Vec *,float,float,int,int);
    __declspec(noinline) unsigned *rectangle(unsigned *,const Vec *,float,float,float,int,int);
    inline unsigned add_rectangle(const Vec *at, float x, float y, float angle, int frames, int power) {
        unsigned key;
        return *rectangle(&key, at, x, y, angle, frames, power);
    }
    __declspec(dllexport) ActorRecord *lookup(unsigned token);
};
static_assert(sizeof(ActorList)==40 && __builtin_offsetof(ActorPool,live)==0x6414);
ActorRecord *ActorPool::lookup(unsigned token) {
    if(!token)return nullptr;
    for(auto *node=live.first();node;node=live.next()) {
        if(node->object->token==token) {
            live.end();
            return node->object;
        }
    }
    live.end();
    return nullptr;
}
struct ActorPlayer {
    u8 prefix[0x10]; int state;unsigned action_flags;u8 before_bank[0x44-0x18];
    Bank *bank;
    Bank *effects;
    Bank *pending_bank;
    Object display; Handle current_icon,previous_icon;
    Vec position;
};
static_assert(sizeof(DropSide)==60 && __builtin_offsetof(DropSide,player)==4 &&
              __builtin_offsetof(DropSide,actors)==48);
static_assert(__builtin_offsetof(AttackSlot,motion)==0x54 && __builtin_offsetof(AttackSlot,width)==0xb0 && __builtin_offsetof(AttackSlot,visible)==0x114);
static_assert(__builtin_offsetof(AttackSlot,context)==0x124);
int AttackSlot::support_54ccf0(int) {
    width=0.f;
    notice.enqueue(20,int(context->player->position.x*1000.f/192.f));
    if(auto *p=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token)) {
        p->state=1;
        p->count=0;
    }
    flags&=~1u;
    return 0;
}
int AttackSlot::support_54d960(int) {
    width=0.f;
    notice.enqueue(20,int(context->player->position.x*1000.f/192.f));
    if(auto *p=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token)) {
        p->state=4;
        p->count=0;
    }
    flags&=~1u;
    return 0;
}
int AttackSlot::support_54d9e0(int) {
    width=0.f;
    notice.enqueue(20,int(context->player->position.x*1000.f/192.f));
    if(auto *p=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token)) {
        p->state=1;
        p->count=0;
    }
    flags&=~1u;
    return 0;
}

extern "C" {
extern StorageLock allocation_guard;
void __cdecl release_actor_record(void*) noexcept;
}
void ActorRecord::release_live() {
    unsigned old_token=token;
    if(!old_token)return;
    ActorPool *pool=side->actors;
    node.detach();
    if(!(allocation&token))pool->spare.prepend(&node);
    flags&=~1u;
    token=0;
    if(allocation&old_token) {
        if(enter(&allocation_guard))raise_error(5);
        if(allocation_guard.depth==0x7fffffff) {
            --allocation_guard.depth;
            raise_error(6);
        }
        release_actor_record(this);
        leave(&allocation_guard);
    }
}
int AttackSlot::support_54fba0() {
    if(!visible) {
        Object *o=animation->lookup(display);
        if(!o)display.v=0;
        motion.pos.z=.1f;
        o->signal(1);
        motion.speed/=8.f;
        active=2;
        o->world=motion.pos;
        drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token)->release_live();
        actor_token=0;
    }
    return static_cast<int>(script);
}
int AttackSlot::support_54c7c0(const Vec *,const float *,float,float) {
    mode=1;
    if(!power) {
        animation->support_4cb830(display,2);
        power=1;
    }
    if(life.current!=life.previous)
        if(auto *p=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token))
            return p->value;
    return 0;
}

static_assert(__builtin_offsetof(AttackSlot,motion)+__builtin_offsetof(Motion,heading)==0x70);

int AttackSlot::support_54b370(const Vec *,const float *,float,float) {
    return support_54fba0();
}
