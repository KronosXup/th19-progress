
#include "notices.h"
struct ActorMotion {
    Vec position,base;
    float speed,heading,radius,increment,axis,ratio,phase,drag;
    Vec delta;
    unsigned flags;
    void reset() noexcept {
        position.x=0;position.y=0;position.z=0;
        base.x=0;base.y=0;base.z=0;
        speed=0;heading=0;radius=0;increment=0;axis=0;ratio=0;phase=0;drag=0;
        delta.x=0;delta.y=0;delta.z=0;flags=0;
    }
    __declspec(noinline) void update();
    __declspec(noinline) void advance();
    inline float step(float value) const {
        float s=value*game_speed.rate;
        return s-s*drag;
    }
};
struct ActorRecord;
struct DropSide;
using ActorNode=Hook<ActorRecord>;
struct ActorRecord {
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
    ActorMotion motion;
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
    __declspec(noinline) unsigned *create_circle(unsigned *,const Vec *,float,float,int,int);
    __declspec(noinline) unsigned *create_sector(unsigned *out, const Vec *p, float radius, float angle, int mode, int frames, int damage);
    __declspec(noinline) unsigned *rectangle(unsigned *,const Vec *,float,float,float,int,int);
    __declspec(noinline) ActorRecord *lookup(unsigned token);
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
struct PlayerGuard {
    int state;
    Clock age;
    int unknown;
    Handle effect;
    int side;
    DropSide *owner;
    __declspec(dllexport) bool support_544c90();
};
struct ActorPlayer {
    float aim_from(const Vec &from) const;
    u8 prefix[0x10];
    int state;
    unsigned flags;
    PlayerGuard guard;
    float heading;
    Bank *bank;
    Bank *effects;
    int reserved;
    Object sprite;
    u8 to_position[0x68c-0x50-sizeof(Object)];
    Vec position;
    u8 to_frame[0x6b4-0x698];
    Clock frame;
}; 
static_assert(sizeof(PlayerGuard)==40 && __builtin_offsetof(ActorPlayer,position)==0x68c &&
              __builtin_offsetof(ActorPlayer,frame)==0x6b4);
static_assert(sizeof(DropSide)==60 && __builtin_offsetof(DropSide,player)==4 &&
              __builtin_offsetof(DropSide,actors)==48);
struct ActorEvent {
    u8 prefix[0x14];
    Handle animation_handle;
    int previous,frame;
    u8 to_flags[0x40-0x20];
    unsigned flags;
    u8 to_position[0x54-0x44];
    ActorMotion motion;
    int mode;
    u8 to_state[4];
    int state,once,result,timer;
    u8 token_prefix[0xd8-0xb4];
    int config_index;
    unsigned token;
    u8 to_finished[0x114-0xe0];
    bool finished;
    u8 side_prefix[0x124-0x115];
    DropSide *side;
    __declspec(dllexport) int support_54c2f0(int,int,int,int);
    __declspec(dllexport) int support_54b9a0(int);
    __declspec(dllexport) int support_54b830(int);
    __declspec(dllexport) int support_54ccf0(int);
    __declspec(dllexport) int support_54d960(int);
    __declspec(dllexport) int support_54d9e0(int);
    __declspec(dllexport) int support_54bf50(int,int,int,int);
    __declspec(dllexport) int support_54bd90(int,int,int,int);
    __declspec(dllexport) int support_54da60(int,int,int,int);
    __declspec(dllexport) int support_54fba0();
    __declspec(dllexport) int support_54c7c0(int,int,int,int);
};
static_assert(__builtin_offsetof(ActorEvent,motion)==0x54 && __builtin_offsetof(ActorEvent,timer)==0xb0 && __builtin_offsetof(ActorEvent,finished)==0x114);
static_assert(__builtin_offsetof(ActorEvent,side)==0x124);
int ActorEvent::support_54ccf0(int) {
    timer=0;
    notice.enqueue(20,int(side->player->position.x*1000.f/192.f));
    if(auto *p=drop_sides[(token&0xf0000)!=0].actors->lookup(token)) {
        p->state=1;
        p->count=0;
    }
    flags&=~1u;
    return 0;
}
int ActorEvent::support_54d960(int) {
    timer=0;
    notice.enqueue(20,int(side->player->position.x*1000.f/192.f));
    if(auto *p=drop_sides[(token&0xf0000)!=0].actors->lookup(token)) {
        p->state=4;
        p->count=0;
    }
    flags&=~1u;
    return 0;
}
int ActorEvent::support_54d9e0(int) {
    timer=0;
    notice.enqueue(20,int(side->player->position.x*1000.f/192.f));
    if(auto *p=drop_sides[(token&0xf0000)!=0].actors->lookup(token)) {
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
int ActorEvent::support_54fba0() {
    if(!finished) {
        Object *o=animation->lookup(animation_handle);
        if(!o)animation_handle.v=0;
        motion.position.z=.1f;
        o->signal(1);
        motion.speed/=8.f;
        mode=2;
        o->world=motion.position;
        drop_sides[(token&0xf0000)!=0].actors->lookup(token)->release_live();
        token=0;
    }
    return result;
}
int ActorEvent::support_54c7c0(int,int,int,int) {
    state=1;
    if(!once) {
        animation->support_4cb830(animation_handle,2);
        once=1;
    }
    if(frame!=previous)
        if(auto *p=drop_sides[(token&0xf0000)!=0].actors->lookup(token))
            return p->value;
    return 0;
}

static_assert(__builtin_offsetof(ActorEvent,motion)+__builtin_offsetof(ActorMotion,heading)==0x70);
