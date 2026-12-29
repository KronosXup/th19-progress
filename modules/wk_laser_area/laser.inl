// Intrusive link owners and the shared twenty-byte timer follow the live projectile layout.
struct Laser {
    virtual void reserved0() = 0;
    virtual void reserved1() = 0;
    virtual void reserved2() = 0;
    virtual void reserved3() = 0;
    virtual void reserved4() = 0;
    virtual int initialize(void *params) = 0;
    virtual void reserved6() = 0;
    virtual void reserved7() = 0;
    virtual void reserved8() = 0;
    virtual void reserved9() = 0;
    virtual void reserved10() = 0;
    virtual int contact11(const Vec *, const Vec *, float, int, int) = 0;
    virtual int contact(const Vec *pt, float radius, int mode, int arg) = 0;
    virtual int contact13(const Vec *, float, float, int, int, int) = 0;
    virtual void reserved14() = 0;
    virtual int contact15(const Vec *, float, float, float, int, int) = 0;
    virtual int contact16(const Vec *, float, float, float, int, int, int) = 0;
    virtual void cancel(int mode, int option) = 0;
    unsigned category;
    Node link;
    int field, state;
    u8 to_serial[0x94 - 0x20];
    int serial;
    u8 to_reset[0x834 - 0x98];
    Timer lifetime;
    u8 to_control[0x85c - 0x848];
    int control;
    u8 to_style[0x874 - 0x860];
    int style, variant;
    int side;
    LaserSide *context;
    u8 to_options[0x8c0 - 0x884];
    unsigned persistent : 1;
    unsigned other : 31;
    __declspec(dllexport) void f_415980(unsigned enabled) { persistent = enabled; }
    __declspec(dllexport) void f_415dc0(int n) {
        side = n;
        context = &laser_sides[n];
    }
};
struct LaserTimeline : Timer {
    __declspec(dllexport) void f_415bf0(int n) {
        float dt = float(-n);
        if (slot >= 1)
            slot = 0;
        float *scale = speed_slots[slot];
        previous = current;
        if (scale && !(*scale > 0.99f && *scale < 1.01f))
            dt *= *scale;
        fraction = dt + fraction;
        current = int(fraction);
    }
};
struct Chain {
    Node root;
    Node *last;
    Node *next[4];
    int depth;
    inline Node *begin() {
        if (next[depth] && ++depth >= 4)
            depth = 3;
        int index = depth;
        Node *first = root.next;
        if (first)
            next[index] = first->next;
        else
            next[index] = nullptr;
        return first;
    }
    inline Node *advance() {
        int index = depth;
        Node *p = next[index];
        if (p)
            next[index] = p->next;
        return p;
    }
    inline void finish() {
        next[depth] = nullptr;
        if (depth > 0)
            --depth;
    }
    __forceinline void attach(Node *p) {
        if (root.next) {
            p->next = root.next;
            root.next->previous = p;
        }
        root.next = p;
        p->previous = &root;
        root.owner = &root;
        if (last == &root)
            last = p;
    }
};
struct LaserController {
    u8 prefix[16];
    Chain active;
    int count, serial;
    Vec position, dimensions;
#include "area.inl"
    __declspec(dllexport) __declspec(noinline) void f_415df0(Laser *p) {
        auto &node = p->link;
        node.object = p;
        node.previous = nullptr;
        node.next = nullptr;
        node.owner = nullptr;
        active.attach(&node);
        ++count;
    }
    __declspec(dllexport) int f_530bd0(int mode, int option) {
        Node *p = active.begin();
        while (p) {

            auto *l = static_cast<Laser *>(p->object);
            if (l->state != 1)
                l->cancel(mode, 0);
            p = active.advance();
        }
        active.finish();
        return 1;
    }
    __declspec(noinline) int f_530c60(const Vec *pt, float radius, int mode, int arg) {
        Node *p = active.begin();

        int total = 0;
        position = *pt;
        while (p) {
            auto *l = static_cast<Laser *>(p->object);
            if (l->state != 1)
                total += l->contact(pt, radius, mode, arg);
            p = active.advance();
        }
        active.finish();
        return total;
    }
    __declspec(dllexport) int f_530d20() {
        Node *p = active.begin();
        while (p) {

            auto *l = static_cast<Laser *>(p->object);
            start(l->lifetime);
            l->control = 0;
            l->cancel(1, 0);
            p = active.advance();
        }
        active.finish();
        return 0;
    }
    __declspec(dllexport) int f_530df0(unsigned kind, void *params) {
        if (count >= 512)
            return 0;
        if (++serial < 65536)
            serial = 65536;
        Laser *object;
        switch (kind) {
        case 0:
            object = new_line(this);
            break;
        case 1:
            object = laser_pool->infinite(desc_infinite);
            break;
        case 3:
            object = laser_pool->beam(desc_beam);
            break;
        case 2:
            object = laser_pool->curve(desc_curve);
            break;
        default:
            goto done;
        }
        if (!object)
            return 0;
        object->serial = serial;
        if (object->initialize(params) < 0)
            return 0;
        f_415df0(object);
    done:
        return serial;
    }
};
extern "C" __declspec(dllexport) int laser_contact(LaserController *controller, const Vec *point,
                                                   float radius, int arg) {
    return controller->f_530c60(point, radius, 0, arg);
}
__declspec(dllexport) void __fastcall f_530ba0(int player) {
    if (laser_sides[player].lasers)
        laser_pool->f_40d340(laser_sides[player].lasers);
    laser_sides[player].lasers = nullptr;
}
struct LaserReference {
    u8 fields[0x620];
    Laser *target;
};
__declspec(dllexport) int __cdecl f_530eb0(const LaserReference *instance, int field) {
    auto *target = instance->target;
    int style = target->style;
    if (laser_styles[style].variant[0][0] >= 0)
        return laser_styles[style].variant[target->variant][field];
    return field;
}
static_assert(__builtin_offsetof(Laser, link) == 8 && __builtin_offsetof(Laser, state) == 0x1c &&
              __builtin_offsetof(Laser, lifetime) == 0x834);
static_assert(__builtin_offsetof(Laser, style) == 0x874 && __builtin_offsetof(Laser, side) == 0x87c &&
              sizeof(Laser) == 0x8c4);
static_assert(__builtin_offsetof(LaserController, count) == 0x38 &&
              __builtin_offsetof(LaserController, position) == 0x40);

#include "area_calls.inl"
