// The action table is a full 24 * 44 byte array. The short form puts its first tag at +0x908.
struct Action {
    unsigned first, second, third, fourth;
    int argument;
    unsigned aux1, aux2, aux3, tag;
    int override_active;
    unsigned extra;
    __forceinline Action() {
        first = 0;
        second = 0;
        third = 0;
        fourth = 0;
        argument = 0;
        aux1 = 0;
        aux2 = 0;
        aux3 = 0;
        tag = 0;
        override_active = 0;
        extra = 0;
    }
};
struct ActionList {
    Action entries[24];
    __declspec(noinline) ActionList *f_40df60() noexcept { return ::new (this) ActionList; }
};
struct ShortSetup {
    Vec pos, velocity;
    float angle, length, width, delta, offset, step;
    Vec origin, aux;
    int state, mode, resource, script, flags, group;
    ActionList program;
    int tail;
    __declspec(dllexport) ShortSetup *f_40de10() {
        using namespace initialize;
        vector(pos);
        vector(velocity);
        angle = 0;
        length = 0;
        width = 0;
        delta = 0;
        offset = 0;
        step = 8.f;
        vector(origin);
        vector(aux);
        state = 0;
        mode = 0;
        resource = 0;
        script = 0;
        flags = 0;
        group = 0;
        program.f_40df60();
        tail = 0;
        return this;
    }
};
struct LongSetup {
    Vec pos, velocity;
    float angle, length, width, delta;
    int begin, period, repeat;
    unsigned flags;
    ActionList program;
    int group, resource, script;
    __declspec(dllexport) LongSetup *f_40ded0() {
        using namespace initialize;
        vector(pos);
        vector(velocity);
        angle = 0;
        length = 0;
        width = 0;
        delta = 0;
        begin = 0;
        period = 0;
        repeat = 0;
        flags = 0;
        program.f_40df60();
        group = 0;
        resource = 0;
        script = 0;
        return this;
    }
};
struct SegmentedSetup {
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
    float angle, length, width, delta;
    int flags;
    ActionList program;
    int group, resource, script, style;
    float x, y, z, offset;
    __declspec(dllexport) SegmentedSetup *f_40f620() {
        using namespace initialize;
        ::new (&pos) Location(MakeInitial{});
        vector(velocity);
        angle = 0;
        length = 0;
        width = 0;
        delta = 0;
        flags = 0;
        program.f_40df60();
        group = 0;
        resource = 0;
        script = 0;
        style = 0;
        x = 0;
        y = 0;
        z = 0;
        offset = 0;
        return this;
    }
};
struct RingSetup {
    Vec pos, velocity;
    float angle, length, width, delta, radius;
    int group, resource, script, flags;
    ActionList program;
    int tail;
    __declspec(dllexport) RingSetup *f_40f6d0() {
        using namespace initialize;
        vector(pos);
        vector(velocity);
        angle = 0;
        length = 0;
        width = 0;
        delta = 0;
        radius = 0;
        group = 0;
        resource = 0;
        script = 0;
        flags = 0;
        program.f_40df60();
        tail = 0;
        return this;
    }
};
struct PoolSlot {
    __declspec(dllexport) void f_4050b0() noexcept;
    Record value;
    Node free_link;
    u8 occupied;
    unsigned index;
    __declspec(dllexport) PoolSlot *f_405060() {
        value.f_406f30();
        free_link.object = nullptr;
        free_link.next = nullptr;
        free_link.previous = nullptr;
        free_link.owner = nullptr;
        occupied = 0;
        index = 0;
        return this;
    }
};
struct ItemSlot {
    __declspec(dllexport) void f_414700() noexcept;
    Timer clock;
    Record main, secondary;
    int kind;
    Vec pos, velocity;
    float speed, angle;
    Timer age;
    Vec target;
    int owner, layer, active;
    int flags;
    Node hook;
    int status, charge, priority, delay;
    __declspec(dllexport) ItemSlot *f_414400() {
        initialize::clock(clock);
        main.f_406f30();
        secondary.f_406f30();
        kind = 0;
        initialize::vector(pos);
        initialize::vector(velocity);
        age.previous = 0;
        age.current = 0;
        age.fraction = 0;
        age.slot = 0;
        speed = 0;
        angle = 0;
        age.flags = 0;
        initialize::vector(target);
        owner = 0;
        layer = 0;
        active = 0;
        flags = 0;
        hook.object = nullptr;
        hook.next = nullptr;
        hook.previous = nullptr;
        hook.owner = nullptr;
        status = 0;
        charge = 0;
        priority = 0;
        delay = 0;
        return this;
    }
};
struct SegmentNode {
    SegmentNode *next, *prev;
    float begin, end;
    unsigned state;
    Vec start, finish;
    float a, b, c, d;
    __declspec(dllexport) SegmentNode *f_415d20() {
        initialize::vector(start);
        initialize::vector(finish);
        next = nullptr;
        prev = nullptr;
        begin = 0;
        end = 0;
        state = 0;
        a = 0;
        b = 0;
        c = 0;
        d = 0;
        return this;
    }
};
static_assert(sizeof(ActionList) == 0x420 && __builtin_offsetof(Action, tag) == 32);
static_assert(sizeof(ShortSetup) == 0x484 && sizeof(LongSetup) == 0x464);
static_assert(sizeof(SegmentedSetup) == 0x46c && sizeof(RingSetup) == 0x460);
static_assert(sizeof(PoolSlot) == 0x64c && sizeof(ItemSlot) == 0xcf0 && sizeof(SegmentNode) == 60);
