// Queue nodes carry their owning sentinel so removal also repairs the tail.
template <class T> struct Queue;
template <class T> struct Link {
    T* item;
    Link* next;
    Link* prev;
    Queue<T>* owner;
    __forceinline void reset() {
        if (next) {
            next->prev = prev;
        }
        if (prev) {
            prev->next = next;
        }
        next = nullptr;
        prev = nullptr;
        owner = nullptr;
    }
    __forceinline void detach() {
        if (owner) {
            owner->erase(this);
        } else {
            reset();
        }
    }
    __forceinline void after(Link* pos) {
        if (pos->next) {
            next = pos->next;
            pos->next->prev = this;
        }
        pos->next = this;
        prev = pos;
    }
};
template <class T> struct Queue {
    Link<T> head;
    Link<T>* tail;
    __forceinline void erase(Link<T>* node) {
        if (tail == node) {
            tail = node->prev;
        }
        node->reset();
    }
    __forceinline void append(Link<T>* node) {
        node->after(tail);
        node->owner = this;
        tail = node;
    }
    __forceinline void prepend(Link<T>* node) {
        auto* first = head.next;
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
template <class T> struct List : Queue<T> {
    Link<T>* nexts[4];
    int level;
    __forceinline Link<T>* first() {
        if (nexts[level]) {
            ++level;
            if (level >= 4) {
                level = 3;
            }
        }
        auto* p = this->head.next;
        if (p) {
            nexts[level] = p->next;
        } else {
            nexts[level] = nullptr;
        }
        return p;
    }
    __forceinline Link<T>* next() {
        auto* p = nexts[level];
        if (p) {
            nexts[level] = p->next;
        }
        return p;
    }
    __forceinline void finish() {
        nexts[level] = nullptr;
        if (level > 0) {
            --level;
        }
    }
};
struct ShotEntry {
    u8 pad[0x10];
    u32 id;
};
struct ShotList {
    u8 pad[0x14b34];
    List<ShotEntry> shots;
    __forceinline ShotEntry* by_id(u32 key) {
        if (key) {
            for (auto* node = shots.first(); node; node = shots.next()) {
                if (node->item->id == key) {
                    shots.finish();
                    return node->item;
                }
            }
            shots.finish();
        }
        return nullptr;
    }
};
struct Region : DefaultRegion {
    Region() {
        initialize();
    }

    u32 heap_bit;
    Link<Region> link;
    u32 flags;
    float radius, inner, growth;
    Angle heading;
    float spin, w, h;
    Motion motion;
    TimeState lifetime;
    u32 id, shot;
    int power, extra, limit, interval, frameDamage, cooldown, total, reserved, special, segments;
    int index;
    Side* side;
    ShotEntry* f_51e9f0();
    void f_520320();
    __forceinline void f_51fc00();
    __forceinline void begin(const Vec* start, u32 shape) {
        flags = (flags & ~0x3eu) | shape | 1u;
        memset(&motion, 0, sizeof(Motion));
        Motion* p = &motion;
        p->pos = *start;
    }
    __forceinline u32 f_51ec60(const Vec*, float, float, float, int, int);
    __forceinline u32 f_51edd0(const Vec*, float, float, float, int, int);
    __forceinline u32 f_51ef40(const Vec*, float, float, float, int, int, int);
    __forceinline u32 f_51f0b0(const Vec*, float, float, int, int, int);
    __forceinline u32 f_51f220(const Vec*, float, float, int, int);
};
static_assert(sizeof(Region) == 0xc8 && __builtin_offsetof(Region, id) == 0x90);
__declspec(noinline) void DefaultRegion::initialize() noexcept {
    Region* r = static_cast<Region*>(this);
    r->link.item = nullptr;
    r->link.next = nullptr;
    r->link.prev = nullptr;
    r->link.owner = nullptr;
    r->heap_bit = 1u << 24;
    r->flags = 0;
    r->radius = 0.f;
    r->inner = 0.f;
    r->growth = 0.f;
    r->heading.value = 0.f;
    r->spin = 0.f;
    r->w = 0.f;
    r->h = 0.f;
    r->motion.reset();
    r->lifetime.previous = 0;
    r->lifetime.current = 0;
    r->lifetime.fraction = 0.f;
    r->lifetime.slot = 0;
    r->lifetime.flags = 0;
    r->id = 0;
    r->shot = 0;
    r->power = 0;
    r->extra = 0;
    r->limit = 0;
    r->interval = 0;
    r->frameDamage = 0;
    r->cooldown = 0;
    r->total = 0;
    r->reserved = 0;
    r->special = 0;
    r->segments = 0;
    r->index = 0;
    r->side = nullptr;
}

struct RegionId {
    u32 value;
    RegionId(u32 i) : value(i) {}
};
struct CircleList {
    u8 pad[0x6410];
    u32 serial;
    List<Region> active, available;
    int count;
    TimeState age;
    int index;
    Side* side;
    Region* f_51eac0();
    __forceinline void advance() {
        unsigned n = (serial + 1) & 65535;
        if (!n) {
            n = 1;
        }
        serial = (u32(index) << 16) | n;
    }
    Region* f_520240(u32 key);
    int f_51fa30();
    RegionId* f_51f320(RegionId* output, const Vec*, float, float, float, int, int);
    RegionId* f_51f4e0(RegionId* output, const Vec*, float, float, float, int, int);
    RegionId* f_51f6a0(RegionId* output, const Vec*, float, float, float, int, int, int);
    RegionId* f_51f860(RegionId* output, const Vec*, float, float, int, int, int);
    RegionId* f_5200f0(RegionId* output, const Vec*, float, float, int, int);
};
static_assert(__builtin_offsetof(CircleList, index) == 0x647c);
ShotEntry* Region::f_51e9f0() {
    return static_cast<ShotList*>(side->player)->by_id(shot);
}
Region* CircleList::f_520240(u32 key) {
    if (key) {
        for (auto* node = active.first(); node; node = active.next()) {
            if (node->item->id == key) {
                active.finish();
                return node->item;
            }
        }
        active.finish();
    }
    return nullptr;
}
Region* CircleList::f_51eac0() {
    auto* node = available.head.next;
    if (node) {
        node->detach();
        active.append(node);
        auto r = node->item;
        r->id = serial;
        advance();
        return r;
    }
    Region* r;
    {
        debug_memory_resource mem;
        std::pmr::polymorphic_allocator<Region> allocator(&mem);
        r = allocator.new_object<Region>();
    }
    auto* n = &r->link;
    n->item = r;
    n->prev = nullptr;
    n->next = nullptr;
    n->owner = nullptr;
    active.append(&r->link);
    const volatile auto& current = serial;
    r->id = current | r->heap_bit;
    advance();
    return r;
}
void Region::f_520320() {
    u32 old = id;
    if (!id) {
        return;
    }
    auto* owner = side->regions;
    link.detach();
    if (!(heap_bit & id)) {
        owner->available.prepend(&link);
    }
    flags &= ~1u;
    id = 0;
    if (old & heap_bit) {
        if (enter(&memory_lock) != 0) {
            raise_error(5);
        }
        if (memory_lock.depth == 0x7fffffff) {
            --memory_lock.depth;
            raise_error(6);
        }
        ::operator delete(this);
        leave(&memory_lock);
    }
}
__forceinline void Region::f_51fc00() {
    motion.f_4d4dc0();
    motion.f_4d4a00();
    float inc = growth;
    radius = inc + radius;
    auto* a = &heading;
    a->value = wrap(a->value + spin);
    frameDamage = 0;
    auto& t = lifetime;
    if (t.slot >= 1) {
        t.slot = 0;
    }
    float* s = speed_slots[t.slot];
    t.previous = t.current;
    if (s && !(*s > 0.99f && *s < 1.01f)) {
        float d = *s * -1.f;
        t.fraction = d + t.fraction;
    } else {
        t.fraction -= 1;
    }
    t.current = int(t.fraction);
    cooldown--;
    if (t.current <= 0) {
        f_520320();
    }
}
int CircleList::f_51fa30() {
    int n = 0;
    for (auto* p = active.first(); p; p = active.next(), ++n) {
        p->item->f_51fc00();
    }
    active.finish();
    count = n;
    age.step(0);
    return 1;
}
__declspec(dllexport) int f_51fa20(CircleList* mgr) {
    return mgr->f_51fa30();
}
#include "forms.inl"
