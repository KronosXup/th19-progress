struct FreshLink {};
template <class T> struct AwardChain;
template <class T> struct AwardNode {
    T *item;
    AwardNode *next;
    AwardNode *prev;
    AwardChain<T> *owner;
    inline void reset() {
        if (next)next->prev=prev;
        if (prev)prev->next=next;
        next=nullptr;
        prev=nullptr;
        owner=nullptr;
    }
    inline void detach() {
        if (owner)owner->erase(this);
        else reset();
    }
    inline void initialize(T *value) {
        item=value;
        prev=nullptr;
        next=nullptr;
        owner=nullptr;
    }
};
template <class T> struct AwardChain {
    AwardNode<T> head;
    AwardNode<T> *tail;
    inline void erase(AwardNode<T> *node) {
        if (tail==node)tail=node->prev;
        node->reset();
    }
    inline void prepend(AwardNode<T> *node) {
        auto *first = head.next;
        if (first) {
            node->next = first;
            head.next->prev = node;
        }
        head.next = node;
        node->prev = &head;
        head.owner = this;
        if (tail == &head) {
            tail = node;
        }
    }
};
struct RouteSpec {
    int side;
    Vec source, target;
    int hint,type;
    RouteSpec *support_413df0() {
        side=0;
        source.x=0.f;
        source.y=0.f;
        source.z=0.f;
        target.x=0.f;
        target.y=0.f;
        target.z=0.f;
        hint=0;
        type=0;
        return this;
    }
};
struct Route;
struct ShortTransfer;
struct MarkerEmitter;
struct MarkerResource {
    int begin_award(int side, const Vec *point, float radius, int ticks, int kind, int mode, int hint);
    u8 prefix[0x28];
    int elapsed;
    u8 to_queue[0x38-0x2c];
    AwardChain<MarkerEmitter> live;
    u8 to_transfers[0x60 - 0x38 - sizeof(AwardChain<MarkerEmitter>)];
    AwardChain<ShortTransfer> transfers;
    u8 to_routes[0x88 - 0x60 - sizeof(AwardChain<ShortTransfer>)];
    __declspec(noinline) int support_51c650(int,const Vec *,const Vec *,int,int,float);
    AwardChain<Route> routes;
    u8 to_counts[0xbc - 0x88 - sizeof(AwardChain<Route>)];
    int population[2],capacity;
    int support_51bb00(const RouteSpec *);
    Bank *bank;
};
extern "C" { MarkerResource *marker_resources; }
struct MarkerEmitter {
    Clock age;
    Vec position;
    FloatLine size;
    AwardNode<MarkerEmitter> link;
    Handle animation_handle;
    unsigned token;
    int lifetime,mode,options;
    DropSide *side;
    MarkerEmitter() {
        age.previous=0;
        age.current=0;
        age.fraction=0.f;
        age.slot=0;
        age.flags=0;
        size.time.previous=0;
        size.time.current=0;
        size.time.fraction=0.f;
        size.time.slot=0;
        size.first=0.f;
        size.last=0.f;
        size.a=0.f;
        size.b=0.f;
        size.current=0.f;
        position.x=0.f;
        position.y=0.f;
        position.z=0.f;
        size.time.flags=0;
        size.frames=0;
        size.method=0;
        link.item=nullptr;
        link.next=nullptr;
        link.prev=nullptr;
        link.owner=nullptr;
        animation_handle.v=0;
        token=0;
        lifetime=0;
        mode=0;
        options=0;
        side=nullptr;
    }
    __declspec(dllexport) void support_51c7f0();
    __declspec(dllexport) int support_51c8c0();
    __declspec(dllexport) int support_51cc70(const Vec *,float,int,int);
};
static_assert(__builtin_offsetof(MarkerEmitter,position)==0x14 && __builtin_offsetof(MarkerEmitter,size)==0x20 && __builtin_offsetof(MarkerEmitter,side)==0x74);
int MarkerEmitter::support_51cc70(const Vec *p,float scale,int ticks,int kind) {
    position=*p;
    age.assign(0);
    lifetime=ticks;
    if(mode!=2) {
        Handle h;
        Bank *bank=marker_resources->bank;
        bank->support_4cb960(&h,bank->number,16,p,0.f,-1,options==1?16:0,nullptr);
        animation_handle=h;
        Object *o=animation->lookup(animation_handle);
        if(!o)animation_handle.v=0;
        else {
            Pair dest{scale,scale};
            o->size_a.begin_transition(lifetime,5,&o->stretch,&dest);
        }
    }
    unsigned local;
    token=*side->actors->create_circle(&local,p,1.f,0.f,lifetime,kind);
    if(auto *actor=side->actors->lookup(token))actor->flags|=0x20;
    size.frames=lifetime;
    size.method=5;
    size.first=1.f;
    size.last=scale;
    Clock &time=size.time;
    if(!(time.flags&1)) {
        time.current=0;
        time.fraction=0.f;
        time.slot=0;
        time.flags|=1;
    }
    time.current=0;
    time.fraction=0.f;
    time.previous=-1;
    return 0;
}

struct RegionRecipe {
    signed char period,phase;
    short kind;
    u8 to_origin[0x28-4];
    signed char origin,kind_of_shot;
    u8 to_second[0x32-0x2a];
    signed char second_period,second_phase;
    u8 to_channel[4];
    int channel;
    int duration,burst_frame;u8 to_step[0x68-0x44];
    float step;
    u8 rest[0x78-0x6c];
};
struct RegionConfig {
    u8 prefix[0xf0];
    RegionRecipe *groups[16];
};

int ActorEvent::support_54c2f0(int,int,int,int) {
    const RegionRecipe &entry=static_cast<BombPilot *>(side->player)->config->groups[config_index>>8][config_index&0xff];
    unsigned created;
    ActorPool *pool=side->actors;
    auto *actor=pool->lookup(*pool->create_circle(&created,&motion.position,24.f,entry.step,20,entry.kind));
    if(!actor)return 0;
    actor->state=4;
    animation->support_4cb830(animation_handle,1);
    motion.speed=2.f;
    mode=2;
    actor->motion=motion;
    auto *old=drop_sides[(token&0xf0000)!=0].actors->lookup(token);
    if(!old)return 0;
    old->release_live();
    token=0;
    notice.enqueue(65,int(motion.position.x*1000.f/192.f));
    return result;
}
struct NazrinEX : EXOwner {
    Handle handle;
    u8 gap[4];
    int active;
    unsigned token;
    __declspec(dllexport) int support_41b420();
};
static_assert(__builtin_offsetof(NazrinEX,center)==0x18 && __builtin_offsetof(NazrinEX,token)==0xe0);
int NazrinEX::support_41b420() {
    center=context->player->position;
    notice.enqueue(29,int(center.x*1000.f/192.f));
    Handle h;
    auto *bank=context->player->bank;
    bank->support_4cb960(&h,bank->number,9,&center,0.f,-1,0,nullptr);
    handle=h;
    static_cast<BombPilot *>(context->player)->protection.assign(40);
    token=*context->actors->create_circle(&h.v,&center,100.f,0.f,999,1);
    auto *actor=context->actors->lookup(token);
    actor->flags=(actor->flags&~0x100)|0x2c0;
    active=1;
    return 0;
}

static_assert(__builtin_offsetof(BombPilot,config)==0x2238 && __builtin_offsetof(ActorEvent,config_index)==0xd8);
