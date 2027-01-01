#include "attack_pool.h"
extern "C" int __cdecl memcmp(const void *, const void *, unsigned);
extern "C" void *__cdecl memset(void *, int, unsigned);
template <class T> inline bool zero_bits(const T &value) {
    constexpr T zero{};
    return memcmp(&value, &zero, sizeof(T)) == 0;
}
template <class T> inline void clear_all(T *items, unsigned count) {
    memset(items, 0, count * sizeof(T));
}
template <> inline void clear_all<unsigned>(unsigned *items,unsigned count){clear_bytes(items,0,count*sizeof(*items));}
 template <class T,unsigned N> inline void fill_slots(T (&items)[N], const T &value) {
    T *dst = items;
    if (zero_bits(value)) {
        clear_all(dst, N);
        return;
    }
    for (unsigned left = N; left > 0; --left, ++dst)
        *dst = value;
}
struct AttackQueue : HookQueue<AttackSlot> {
    __declspec(dllexport) __declspec(noinline) void reset(AttackSlot *value) {
        head.initialize(value);
        tail=&head;
        depth=0;
        fill_slots(cursor,static_cast<Hook<AttackSlot> *>(nullptr));
    }
    Hook<AttackSlot> *begin_scan() {
        if(cursor[depth] && ++depth>=4)depth=3;
        auto *node=head.edges.next;
        cursor[depth]=node?node->edges.next:nullptr;return node;
    }
    Hook<AttackSlot> *next_scan(){auto *node=cursor[depth];if(node)cursor[depth]=node->edges.next;return node;}
    void end_scan(){cursor[depth]=nullptr;if(depth>0)--depth;}
    Hook<AttackSlot> *cursor[4];
    int depth;
};
struct AttackPool {
    AttackSlot slots[256];
    Clock a,b,c;
    AttackQueue active,free;
    unsigned serial, reserved, progress[30];
    RegionConfig *config;
    int unknown;
    float direction;
    unsigned phase;
    Clock elapsed;
    u8 pad[8];
    int side;
    DropSide *context;
    __declspec(dllexport) void support_54f340(int);
    __declspec(dllexport) void clear_active();
    __declspec(dllexport) AttackSlot *support_54f150();
    __declspec(dllexport) int support_54f990(int tick,int subframe,int group);
};
static_assert(__builtin_offsetof(AttackPool,active)==0x1283c && __builtin_offsetof(AttackPool,free)==0x12864 &&
    __builtin_offsetof(AttackPool,serial)==0x1288c && __builtin_offsetof(AttackPool,config)==0x1290c &&
    __builtin_offsetof(AttackPool,context)==0x1293c);
struct ShootingPlayer : BombPilot {
    u8 to_pool[0x22f8-sizeof(BombPilot)];
    AttackPool shots;
    u8 to_owner[0x14c44-0x22f8-sizeof(AttackPool)];
    DropSide *owner;
    __declspec(dllexport) void support_545e10();
    int laser_contact(const Vec*,float heading,float width,float length,int check_only);
    __declspec(dllexport) int support_549bd0(const Vec *,const Pair *,int);
    int support_549e00(const Vec *,float,int);
    __declspec(dllexport) void support_549fb0(const Vec *,unsigned);
};
static_assert(__builtin_offsetof(ShootingPlayer,shots)==0x22f8 &&
              __builtin_offsetof(ShootingPlayer,normal_box)==0x20cc &&
              __builtin_offsetof(ShootingPlayer,owner)==0x14c44);
__declspec(noinline) Motion *Motion::reset() noexcept {
    pos.x = 0.f;
    pos.y = 0.f;
    pos.z = 0.f;
    base.x = 0.f;
    base.y = 0.f;
    base.z = 0.f;
    speed = 0.f;
    heading.value = 0.f;
    radius = 0.f;
    increment = 0.f;
    axis.value = 0.f;
    ratio = 0.f;
    phase.value = 0.f;
    drag = 0.f;
    delta.x = 0.f;
    delta.y = 0.f;
    delta.z = 0.f;
    flags = 0;
    return this;
}

AttackSlot *AttackSlot::support_42f020() {
    link = {nullptr, {nullptr, nullptr}, nullptr};
    kind=0;
    life.previous=0;
    life.current=0;
    life.fraction=0.f;
    life.slot=0;
    handle=0;
    life.flags=0;
    position.x=0.f;
    position.y=0.f;
    position.z=0.f;
    velocity.x=0.f;
    velocity.y=0.f;
    velocity.z=0.f;
    offset.x=0.f;
    offset.y=0.f;
    offset.z=0.f;
    counter=0;
    motion.reset();
    auto &life_age=age;
    auto &extra=aux0;
    life_age=0;
    extra=0;
    aux1=0;
    active=0;
    mode=1;
    power=0;
    script=0;
    memset(&area,0,sizeof(area));
    status=0;
    code=0;
    memset(&timing,0,sizeof(timing));
    counter0=0;
    counter1=0;
    counter2=0;
    counter3=0;
    counter4=0;
    visible=0;
    default_flags=0x1000000;
    side=0;
    owner=nullptr;
    context=nullptr;
    return this;
}

AttackSlot *AttackPool::support_54f150() {
    AttackSlot *slot;
    auto *node=free.head.edges.next;
    unsigned value;
    if (node) {
        node->detach();
        active.prepend(node);
        value=serial;
        slot=node->object;
    } else {
        {
            debug_memory_resource memory;
            auto *raw=static_cast<AttackSlot *>(memory.allocate(sizeof(AttackSlot),alignof(AttackSlot)));
            clear_bytes(&raw->handle,0,sizeof(AttackSlot)-sizeof(raw->link));
            slot=::new (raw) AttackSlot;
            slot->support_42f020();
        }
        slot->link.initialize(slot);
        active.prepend(&slot->link);
        value=slot->default_flags|serial;
    }
    slot->handle=value;
    unsigned next=(serial+1)&0xffff;
    if (!next)next=1;
    serial=(unsigned(side)<<16)|next;
    return slot;
}
int AttackPool::support_54f990(int tick,int subframe,int group) {
    int i=0;
    int selected=group;
    if(static_cast<ShootingPlayer *>(context->player)->focused && selected<10)selected+=5;
    auto *rule=config->groups[selected];
    for(;rule->period>=0;++i,++rule) {
        if (rule->period) {
            int due;
            if(!rule->second_period)due=tick%rule->period==rule->phase;
            else due=subframe%rule->second_period==rule->second_phase;
            if(!due)continue;
        }
        const void *source;
        if(!rule->origin)source=nullptr;
        else source=reinterpret_cast<const u8 *>(context->player)+0x5d8+(rule->origin&15)*0x128;
        auto *player=static_cast<ShootingPlayer *>(context->player);
        auto *center=&player->position;
        int key=(selected<<8)|i;
        const auto &spec=player->config->groups[key>>8][key&255];
        if (spec.kind_of_shot==2 && progress[spec.channel])continue;
        if(auto *slot=support_54f150())slot->start(key,tick,center,source,side);
    }
    return 0;
}
namespace AttackAngles {
    inline float wrap(float v) {
        float const pi=3.1415927410125732f;
        float const two=2.f;
        if (v>pi) {
            int i=0;
            do {
                v-=pi*two;
                if (i++>32) break;
            } while (v>pi);
        } else if (v< -pi) {
            int i=0;
            do {
                v+=pi*two;
                if (i++>32) break;
            } while(v< -pi);
        }
        return v;
    }
}

inline void AttackSlot::attach(int n,DropSide *s,HookQueue<AttackSlot> &q) {
    auto *node=&link;
    side=n;
    context=s;
    auto *pool=&static_cast<ShootingPlayer *>(s->player)->shots;
    node->object=this;
    owner=pool;
    node->edges.prev=nullptr;
    node->edges.next=nullptr;
    node->owner=nullptr;
    q.append(node);
}
inline void set_pool_clock(Clock &t, int n) {
    if (!(t.flags & 1)) {
        t.current = 0;
        t.fraction = 0;
        t.slot = 0;
        t.flags |= 1;
    }
    t.current = n;
    t.fraction = float(n);
    t.previous = int(unsigned(n) - 1);
}
void AttackPool::support_54f340(int n) {
    side=n;
    auto *s=&drop_sides[n];
    context=s;
    config=static_cast<ShootingPlayer *>(s->player)->config;
    active.reset(nullptr);
    free.reset(nullptr);
    for (auto &slot:slots)
        slot.attach(n,s,free);
    set_pool_clock(a,-1);
    set_pool_clock(b,-1);
    set_pool_clock(c,0);
    float angle=-3.1415927410125732f/2.f;
    direction=AttackAngles::wrap(angle);
    phase=0;
    set_pool_clock(elapsed,0);
    serial=1;
}

#include <utility>
void AttackSlot::retire(){
    active=0;
    display.support_4cb3d0();
    if(context->actors){
        auto *pool=drop_sides[(actor_token&0xf0000)!=0].actors;
        if(auto *record=pool->lookup(actor_token))record->release_live();
    }
    link.detach();
    auto &id=handle;
    if(!(default_flags&id))owner->free.prepend(&link);
    const auto prior=std::exchange(id,0u);
    if(prior&default_flags){CreationLock hold(allocation_guard);release_actor_record(this);}
}
void AttackPool::clear_active(){
    for(auto *node=active.begin_scan();node;node=active.next_scan())node->object->retire();
    active.end_scan();set_pool_clock(a,-1);set_pool_clock(b,-1);set_pool_clock(c,0);fill_slots(progress,0u);
}
