#pragma once
#include "clock.h"
using u8 = unsigned char;
using u32 = unsigned;
struct Vec {
    float x, y, z;
    Vec() = default;
    __forceinline Vec(float a, float b, float c) : x(a), y(b), z(c) {}
    __forceinline Vec &operator+=(const Vec &p) {
        x += p.x;
        y += p.y;
        z += p.z;
        return *this;
    }
};
struct View {
    Vec origin;
    u8 a[24];
    Vec direction;
    u8 b[12];
    Vec offset;
};
static_assert(__builtin_offsetof(View, direction) == 36 && __builtin_offsetof(View, offset) == 60);
struct Matrix {
    float m[4][4];
};
struct Entry {
    u8 a[28];
    float height, width;
    u8 b[20];
    float x0, y0, x1, y1, h, w, scale_u, scale_v;
};
static_assert(sizeof(Entry) == 0x58);
struct Credit {
    Vec at;
    union Color {
        unsigned packed;
        struct {
            u8 b, g, r, a;
        } parts;
    } color;
};
static_assert(sizeof(Credit) == 16);
using Position = Credit;
using Color = Credit::Color;
using Timer = Clock;
__forceinline void start(Timer &t, int value = 0) {
    if (!(t.flags & 1)) {
        t.current = 0;
        t.fraction = 0;
        t.slot = 0;
        t.flags |= 1;
    }
    t.current = value;
    t.fraction = float(value);
    t.previous = int(unsigned(value) - 1);
}
struct Fade {
    int first, last, a, b, current;
    Timer time;
    int frames, method;
};
struct Timed {
    u8 data[0x1928];
    Timer time;
};
struct Ramp {
    float x, y;
    u8 data[0x200 - 8];
    Color colors[64];
    float angle;
    Timer time;
    int side;
};
struct Contact {
    float x, y;
    u8 data[0xa0 - 8];
    Color colors[20];
    float angle;
    Timer time;
};
struct Trail {
    u8 data[0x300];
    Vec points[16];
    u8 next[0x400 - 0x3c0];
    float angle;
    Timer time;
};
struct Burst {
    u8 data[0x780];
    Vec points[40];
    float velocity, offset;
    u8 next[0xa08 - 0x968];
    float angle;
    Timer time;
    int side;
};
static_assert(sizeof(Timed) == 0x193c && sizeof(Ramp) == 0x31c && sizeof(Contact) == 0x108);
static_assert(sizeof(Trail) == 0x418 && sizeof(Burst) == 0xa24);

struct Bank;
struct Manager;
struct Object;
struct Group;
struct Handle {
    unsigned v;
    __declspec(dllexport) void f_4cb1e0(int n);
};
struct Link {
    Object *object;
    Link *next, *prev;
    void *owner;
    __forceinline void initialize(Object *target) {
        object = target;
        prev = nullptr;
        next = nullptr;
        owner = nullptr;
    }
    __forceinline void after(Link *pos) {
        if (pos->next) {
            next = pos->next;
            pos->next->prev = this;
        }
        pos->next = this;
        prev = pos;
    }
    __forceinline void before(Link *pos) {
        next = pos;
        pos->prev = this;
    }
};
struct Pair {
    Link *head;
    Link *tail;
    __forceinline void prepend(Link *n) {
        auto *first = head;
        if (!first)
            tail = n;
        else {
            n->next = first;
            first->prev = n;
        }
        head = n;
    }
    __forceinline void append(Link *n) {
        if (!head)
            head = n;
        else
            n->after(tail);
        // Keep the tail write in the original publication order. This is not a thread synchronization
        // primitive.
        static_cast<Link *volatile &>(tail) = n;
    }
};
struct Initial {
    Clock saved;
    int resume;
    int layer, file, other_file, index, script, position;
    Vec pos, angle;
    u8 before_scale[12];
    float sx, sy;
    u8 b[0x74 - 0x5c];
    float width, height;
    u8 c[0x140 - 0x7c];
    Fade alpha;
    u8 ca[0x3ac - 0x170];
    float x0, y0, x1, y0_copy;
    float x0_copy, y1, x1_copy, y1_copy;
    u8 d[8];
    Matrix base, scaled;
    int interrupt;
    u8 e[8];
    int integers[4];
    float values[4];
    Vec extra;
    int a0, a1;
    float range_0, range_1;
    int modulus;
    Vec offset;
    u8 f[8];
    u8 active, visible, extra_flags, style;
    u8 extra_status[3];
    u8 mode;
    u32 flags;
    u8 stop_when_paused;
    u8 g0[3];
    u8 halted, camera;
    u8 g[0x4cd - 0x4c6];
    u8 viewport, scale;
    u8 other_group;
    u8 h0[0x4d8 - 0x4d0];
};
static_assert(sizeof(Initial) == 0x4d8);
struct Object : Initial {
    Handle handle;
    unsigned slot;

    Clock main, age;
    Group *list;
    Link node, selected, other_node, children, sibling;
    u8 h[8];
    Object *parent;
    Object *related;
    float delay;
    void *buffer;
    u32 size;
    unsigned state, options;
    u8 i[0x5b4 - 0x580];
    Matrix rendered;
    unsigned post, update;
    unsigned prepare, on_draw, on_delete, on_signal, on_hit, callback;
    Vec world;
    u8 j2[8];
    Vec combined;
    __forceinline void reset_links() {
        post = 0;
        update = 0;
        prepare = 0;
        on_draw = 0;
        on_delete = 0;
        on_signal = 0;
        on_hit = 0;
        callback = 0;
        state = 0;
        node.initialize(this);
        selected.initialize(this);
        other_node.initialize(this);
        children.initialize(this);
        sibling.initialize(this);
    }
    __declspec(noinline) Vec *screen(Vec *p);
    __declspec(dllexport) Vec *f_404230(Vec *out);

    __declspec(dllexport) __declspec(noinline) void fade(int n, int method, u8 first, u8 last) {
        alpha.frames = n;
        alpha.method = method;
        alpha.first = first;
        alpha.last = last;
        alpha.current = first;
        start(alpha.time);
    }
    template <class T> __forceinline T *create();
    __forceinline void place(const Position *p, int level) {
        world = p->at;
        layer = level;
        viewport = 1;
    }

    __declspec(noinline) float ancestor_delay();
    __declspec(dllexport) int advance();
    int execute();
    __declspec(noinline) float f_404990();
    __declspec(dllexport) Bank *f_4049c0();
    __declspec(noinline) Vec *f_404ae0();
    __declspec(noinline) int *f_4c1400(int *value, unsigned short mask, unsigned index);
    __declspec(dllexport) float *f_4c14c0(float *value, unsigned short mask, unsigned index);
    __declspec(dllexport) int f_4c1600(int code);
    __declspec(noinline) float f_4c1760(float value);
    __declspec(dllexport) void f_4d0b30(int id);
};
static_assert(sizeof(Object) == 0x634);
static_assert(__builtin_offsetof(Object, integers) == 0x460 && __builtin_offsetof(Object, parent) == 0x564);
static_assert(__builtin_offsetof(Object, modulus) == 0x49c &&
              __builtin_offsetof(Object, rendered) == 0x5b4);
struct Bank {
    int number;
    u8 prefix[0x20c - 4];
    int count;
    const Object *originals;
    u8 mid[12];
    const Entry *entries;
    u8 **scripts;
    u8 rest[16];
    unsigned issued;
    __declspec(dllexport) void f_403d90(Object *o, int id);
    __declspec(noinline) Handle *f_4cb960(Handle *out, int resource, int id, const Vec *at, float angle,
                                          int layer, unsigned flags, Object **direct);
    __declspec(dllexport) Handle *f_405530(Handle *out, int resource, int id, int layer, int unused);

    __declspec(dllexport) int f_4c1c20(Object *o, int n);
};

struct Slot : Object {
    Link available;
    unsigned char occupied;
    u8 spare[3];
    unsigned original_index;
};
static_assert(sizeof(Slot) == 0x64c && __builtin_offsetof(Slot, available) == 0x634);
struct ListOwner {
    u8 storage[16];
    Link *tail;
};
struct Group {
    Pair first, second;
    u8 more[0x10];
    __forceinline void attach(Object *o, Pair &p, bool back);
    __declspec(dllexport) Handle *f_4cbd70(Handle *out, Object *o);
    __declspec(dllexport) Handle *f_4cbe00(Handle *out, Object *o);
    __declspec(dllexport) Handle *f_4cbea0(Handle *out, Object *o);
    __declspec(dllexport) Handle *f_4cbf30(Handle *out, Object *o);
};
struct Manager {
    u8 prefix[0x710];
    int pool;
    Group sets[2];
    Slot slots[65536];
    u8 gap[0x1c];
    Link *free_head;
    u8 pad[12];
    Bank *resources[256];
    u8 tail[0x8200f7c - 0x64c0b80];
    unsigned epoch;
    __declspec(dllexport) Bank *f_4049a0(int n);
    __declspec(noinline) Object *lookup(Handle h);
    __forceinline Object *find_now(Handle h);
    __forceinline Handle *issue(Handle *out, Object *o);
    __declspec(noinline) Object *take();
};
extern "C" {
extern float magnification;
extern int view_offsets[4];
}
static_assert(__builtin_offsetof(Manager, resources) == 0x64c0780 &&
              __builtin_offsetof(Manager, free_head) == 0x64c0770);
static_assert(__builtin_offsetof(Manager, epoch) == 0x8200f7c && __builtin_offsetof(Bank, issued) == 0x238);
static_assert(__builtin_offsetof(Object, node) == 0x50c && __builtin_offsetof(Object, children) == 0x53c);

extern "C" {
extern const Matrix identity;
extern Manager *animation;
extern View view;
}

static_assert(__builtin_offsetof(Object, saved) == 0 && __builtin_offsetof(Object, position) == 0x2c);
static_assert(__builtin_offsetof(Object, interrupt) == 0x454 &&
              __builtin_offsetof(Object, active) == 0x4b4);
static_assert(__builtin_offsetof(Object, flags) == 0x4bc && __builtin_offsetof(Object, halted) == 0x4c4);
static_assert(__builtin_offsetof(Object, main) == 0x4e0 && __builtin_offsetof(Object, age) == 0x4f4);
static_assert(__builtin_offsetof(Object, delay) == 0x56c && __builtin_offsetof(Object, update) == 0x5f8);
static_assert(__builtin_offsetof(Bank, scripts) == 0x224);

static_assert(__builtin_offsetof(Object, buffer) == 0x570 && __builtin_offsetof(Object, world) == 0x614 &&
              __builtin_offsetof(Object, alpha) == 0x140);
