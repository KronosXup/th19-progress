extern "C" void *__cdecl memcpy(void *, const void *, unsigned);
struct MotionFlags {
    unsigned low, high;
    __forceinline void operator^=(unsigned long long value) {
        unsigned long long v;
        memcpy(&v, this, sizeof(v));
        v ^= value;
        memcpy(this, &v, sizeof(v));
    }
    __forceinline void operator&=(unsigned long long value) {
        unsigned long long v;
        memcpy(&v, this, sizeof(v));
        v &= value;
        memcpy(this, &v, sizeof(v));
    }
};
int Timer::f_40e130(int period) { return current != previous && current % period == 0; }
void Timer::f_40e260(float value) {
    if (!(flags & 1)) {
        current = 0;
        fraction = 0;
        slot = 0;
        flags |= 1;
    }
    current = int(value);
    fraction = value;
    previous = int(unsigned(int(value)) - 1u);
}
Pair *Pair::f_40e250(float u, float v) {
    x = u;
    y = v;
    return this;
}
struct PointOwner {
    u8 prefix[0x4c];
    Pair point;
    __declspec(noinline) void f_40e2f0(float x, float y) {
        point.x = x;
        point.y = y;
    }
};
extern "C" __declspec(dllexport) void initialize_time(Timer *t, float value) { t->f_40e260(value); }
extern "C" __declspec(dllexport) Pair *initialize_coordinates(Pair *p, PointOwner *owner, float x,
                                                              float y) {
    owner->f_40e2f0(x, y);
    return p->f_40e250(x, y);
}
void Queue::f_40e300(Node *p) {
    if (head.next) {
        p->next = head.next;
        head.next->previous = p;
    }
    head.next = p;
    p->previous = &head;
    head.owner = this;
    if (tail == &head)
        tail = p;
}
struct Projectile {
    struct Attachment : Node {
        Attachment() = default;
        __forceinline Attachment(MakeInitial) {
            object = nullptr;
            next = nullptr;
            previous = nullptr;
            owner = nullptr;
        }
    };
    Attachment link;
    unsigned index, category;
    Record sprite;
    unsigned flags;
    struct Location : Vec {
        Location() = default;
        __forceinline Location(MakeInitial) {
            x = 0;
            y = 0;
            z = 0;
        }
    };
    Location pos;
    Vec velocity;
    Pair direction;
    float angle, radius, pace;
    int kind, style, color, attribute;
    unsigned resource, script, owner, extra, seed, signal, opaque;
    MotionFlags motion_flags;
    int remaining, mode, special, level, team;
    ActionList actions;
    unsigned reserved;
    Effects effects;
    __declspec(dllexport) int f_4f0c80();
    __declspec(dllexport) int f_4f0eb0();
    u8 enabled;
    Curve travel;
    Alpha fade;
    unsigned phase;
    Timer timer;
    Vec origin, offset;
    float rotation;
    int side, code, mask;
    int slot, count;
    Timer elapsed;
    int id, rank, kind2, scale, bonus;
    int state;
    Timer timeout;
    int status, order, hit, callback, signal2;
    unsigned tag, resource2;
    Node active;
    __declspec(dllexport) int f_4f0350();
    __declspec(dllexport) int f_4f0480();
    __declspec(dllexport) int f_4f05a0();
    __declspec(dllexport) int f_4f0720();
    __declspec(dllexport) int f_4ef8e0();
    __forceinline void prepare_effects() noexcept { ::new (&effects) Effects; }
    __declspec(dllexport) __declspec(noinline) Projectile *f_40d5a0() {
        ::new (&link) Attachment(MakeInitial{});
        index = 0;
        category = 0;
        sprite.f_406f30();
        flags = 0;
        ::new (&pos) Location(MakeInitial{});
        initialize::vector(velocity);
        initialize::pair(direction);
        angle = 0;
        radius = 0;
        pace = 0;
        kind = 0;
        style = 0;
        color = 0;
        attribute = 0;
        resource = 0;
        script = 0;
        owner = 0;
        extra = 0;
        seed = 0;
        signal = 0;
        motion_flags.low = 0;
        motion_flags.high = 0;
        remaining = 0;
        mode = 0;
        special = 0;
        level = 0;
        team = 0;
        actions.f_40df60();
        prepare_effects();
        enabled = 0;
        travel.f_405100();
        ::new (&fade) Alpha(MakeInitial{});
        fade.time.flags = 0;
        fade.frames = 0;
        fade.method = 0;
        timer.previous = 0;
        timer.current = 0;
        timer.fraction = 0;
        timer.slot = 0;
        phase = 0;
        timer.flags = 0;
        initialize::vector(origin);
        initialize::vector(offset);
        rotation = 0;
        side = 0;
        code = 0;
        mask = 0;
        elapsed.previous = 0;
        elapsed.current = 0;
        elapsed.fraction = 0;
        elapsed.slot = 0;
        slot = 0;
        count = 0;
        elapsed.flags = 0;
        id = 0;
        rank = 0;
        kind2 = 0;
        scale = 0;
        bonus = 0;
        timeout.previous = 0;
        timeout.current = 0;
        timeout.fraction = 0;
        timeout.slot = 0;
        state = 0;
        timeout.flags = 0;
        status = 0;
        order = 0;
        hit = 0;
        callback = 0;
        signal2 = 0;
        active.object = nullptr;
        active.next = nullptr;
        active.previous = nullptr;
        active.owner = nullptr;
        tag = 0;
        resource2 = 0;
        return this;
    }
    __declspec(dllexport) __declspec(noinline) void f_40e2a0() noexcept { sprite.shutdown(); }
};
static_assert(sizeof(MovementAction) == 0x50 && sizeof(Projectile) == 0x1088);
static_assert(__builtin_offsetof(Projectile, actions) == 0x6c4 &&
              __builtin_offsetof(Projectile, travel) == 0xf4c &&
              __builtin_offsetof(Projectile, state) == 0x1044);
using CreateProjectile = Projectile *(Projectile::*)();
using RetireProjectile = void (Projectile::*)() noexcept;
extern "C" __declspec(dllexport) __declspec(noinline) void __stdcall
construct_all(Projectile *first, unsigned step, unsigned count, CreateProjectile make,
              RetireProjectile release_slot) {
    if (step != sizeof(Projectile) || !make || !release_slot)
        __fastfail(7);
    struct Pending {
        Projectile *first;
        RetireProjectile stop;
        unsigned made;
        __forceinline ~Pending() noexcept {
            while (made)
                (first[--made].*stop)();
        }
    } pending{first, release_slot, 0};
    for (; pending.made < count; ++pending.made)
        (first[pending.made].*make)();
    pending.made = 0;
}
struct OwnerOperations;
extern "C" const OwnerOperations projectile_ops;
struct Generation {
    unsigned word;
};
struct ProjectileOwner {
    const OwnerOperations *table;
    unsigned flags;
    struct Task {
        void *p;
        unsigned flags;
    } *first, *second;
    unsigned status, mode;
    struct Block {
        unsigned a, b, c, d;
    } on_tick;
    unsigned tick_a, tick_b;
    Block on_draw;
    unsigned draw_a, draw_b;
    int a, b, c, d, e;
    unsigned gap;
    Projectile slots[2001];
    struct Entry {
        unsigned value;
        __forceinline Entry() : value(0) {}
    };
    struct Table {
        Entry slots[2001];
    };
    Table generations;
    Queue inactive, active;
    int count, phase, level, cleared, marks, direct, team, extra, index;
    void *side;
    __declspec(dllexport) Generation *f_40dd00(Generation *out, int i);
    __declspec(dllexport) void f_40dd20(int i, unsigned value);
    __declspec(noinline) void dispose() { __fastfail(7); }
    __declspec(noinline) void hide() {
        if (first)
            first->flags |= 2;
        if (second)
            second->flags |= 2;
    }
    __declspec(noinline) void show() {
        if (first)
            first->flags &= ~2u;
        if (second)
            second->flags &= ~2u;
    }
    __forceinline void initialize_ranges() noexcept {
        construct_all(slots, sizeof(Projectile), 2001, &Projectile::f_40d5a0, &Projectile::f_40e2a0);
        ::new (&generations) Table;
        inactive.head.reset(nullptr);
        inactive.f_40e330(nullptr);
        active.head.reset(nullptr);
        active.f_40e330(nullptr);
    }
    __declspec(dllexport) ProjectileOwner *f_40da20() noexcept {
        flags = 0;
        flags |= 2;
        first = nullptr;
        second = nullptr;
        table = &projectile_ops;
        status = 0;
        mode = 0;
        on_tick = {};
        tick_a = 0;
        tick_b = 0;
        on_draw = {};
        draw_a = 0;
        draw_b = 0;
        a = 0;
        b = 0;
        c = 0;
        d = 0;
        e = 0;
        initialize_ranges();
        count = 0;
        phase = 0;
        level = 0;
        cleared = 0;
        marks = 0;
        direct = 0;
        team = 0;
        extra = 0;
        index = 0;
        side = nullptr;
        return this;
    }
    __declspec(dllexport) void f_40e070() {
        active.nexts[active.level] = nullptr;
        if (active.level > 0)
            --active.level;
    }
    __declspec(dllexport) Projectile *f_40e0a0() {
        auto *p = active.read_next();
        return p ? static_cast<Projectile *>(p->object) : nullptr;
    }
    __declspec(dllexport) Projectile *f_40e0d0() {
        if (active.nexts[active.level]) {
            ++active.level;
            if (active.level >= 4)
                active.level = 3;
        }
        Node *p = active.head.next;
        if (p)
            active.nexts[active.level] = p->next;
        else
            active.nexts[active.level] = nullptr;
        return p ? static_cast<Projectile *>(p->object) : nullptr;
    }
};
struct OwnerOperations {
    void (ProjectileOwner::*dispose)();
    void (ProjectileOwner::*hide)();
    void (ProjectileOwner::*show)();
};
extern "C" const OwnerOperations projectile_ops = {&ProjectileOwner::dispose, &ProjectileOwner::hide,
                                                   &ProjectileOwner::show};
static_assert(__builtin_offsetof(ProjectileOwner, slots) == 0x60 &&
              __builtin_offsetof(ProjectileOwner, active) == 0x8156d4);
static_assert(sizeof(ProjectileOwner) == 0x815724 && sizeof(OwnerOperations) == 12);
