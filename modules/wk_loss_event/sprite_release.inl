struct ActorRecord;
struct DropSide;
using ActorNode=Hook<ActorRecord>;
struct ActorRecord {
    unsigned allocation;
    ActorNode node;
    unsigned flags;
    u8 prefix[0x2c-0x18];
    int count;
    u8 middle[0x90-0x30];
    unsigned token;
    u8 to_value[4];
    int value;
    u8 other[0xa4-0x9c];
    int state;
    u8 to_side[0xc4-0xa8];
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
    u8 prefix[0x6414];
    ActorList live;
    HookQueue<ActorRecord> spare;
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
extern "C" {
extern Lock allocation_guard;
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

inline void release_sprite(void *owner) {
    if (owner) {
        CreationLock hold(allocation_guard);
        release_actor_record(owner);
    }
}
inline ActorRecord *find_actor(unsigned token) {
    if (!drop_sides[0].actors)
        return nullptr;
    if (token & 0xf0000)
        return drop_sides[1].actors->lookup(token);
    return drop_sides[0].actors->lookup(token);
}
struct AttachedSprite {
    u8 before_animation[0x3c];
    Handle icon;
    Hook<AttachedSprite> node;
    __declspec(dllexport) void f_51b3d0() {
        node.detach();
        icon.dispose();
        release_sprite(this);
    }
};
struct ActorSprite {
    u8 before_link[0x50];
    Hook<ActorSprite> node;
    Handle icon;
    unsigned token;
    __declspec(dllexport) void f_51c7f0() {
        node.detach();
        icon.dispose();
        if (auto *record = find_actor(token))
            record->release_live();
        release_sprite(this);
    }
};
static_assert(__builtin_offsetof(AttachedSprite, node)==0x40 && __builtin_offsetof(ActorSprite, token)==0x64);
