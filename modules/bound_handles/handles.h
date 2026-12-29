#pragma once
using u8 = unsigned char;
using u32 = unsigned;
struct Object;
struct Anm;
struct Group;
struct Vec {
    float x, y, z;
};
struct Handle {
    u32 v;
    __declspec(dllexport) void f_4cb320(const Vec *p);
    __declspec(dllexport) void f_4cb3a0(const Vec *p);
    __declspec(dllexport) void f_4cb480();
    __declspec(dllexport) void f_4cb4c0();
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
struct ImageEntry {
    u8 data[0x58];
};
struct Resource {
    u8 data[0x220];
    ImageEntry *entries;
};
struct Object {
    u8 a[0x1c];
    int parent_file, file, item;
    u8 b[8];
    Vec pos;
    u8 c[8];
    float heading;
    u8 d[0xc];
    float offset_x, offset_y, scale_x, scale_y;
    u8 e[0x45c - 0x64];
    short identifier;
    u8 f[0x4b5 - 0x45e];
    bool visible;
    u8 g[2];
    bool changed;
    u8 h[0x4d8 - 0x4b9];
    Handle handle;
    unsigned short slot;
    u8 i[0x508 - 0x4de];
    Group *list;
    Link node;
    u8 j[0x53c - 0x51c];
    Link children;
    u8 k[0x578 - 0x54c];
    int state;
    u8 l[0x614 - 0x57c];
    Vec vector;
    u8 m[0x644 - 0x620];
    unsigned char active;
    u8 tail[7];
    __declspec(noinline) void hide_tree();
    __declspec(noinline) void show_tree();
    __declspec(dllexport) ImageEntry *f_403fe0();
    __declspec(dllexport) Object *f_4cb0a0(int id, int skip);
    __declspec(dllexport) Handle *f_4cb130(Handle *value, int id, int mode);
};
static_assert(sizeof(Object) == 0x64c && __builtin_offsetof(Object, slot) == 0x4dc);
static_assert(__builtin_offsetof(Object, heading) == 0x44 && __builtin_offsetof(Object, children) == 0x53c);
struct Group {
    Pair first, second;
    u8 more[0x10];
    __forceinline void attach(Object *o, Pair &p, bool back);
    __declspec(dllexport) Handle *f_4cbd70(Handle *out, Object *o);
    __declspec(dllexport) Handle *f_4cbe00(Handle *out, Object *o);
    __declspec(dllexport) Handle *f_4cbea0(Handle *out, Object *o);
    __declspec(dllexport) Handle *f_4cbf30(Handle *out, Object *o);
};
struct Anm {
    u8 a[0x710];
    int pool;
    Group sets[2];
    Object slots[65536];
    u8 b[0x2c];
    Resource *resources[256];
    u8 c[0x64c0f64 - 0x64c0b80];
    int draw_count;
    u8 vertex_space[0x80c0f68 - 0x64c0f68];
    u8 *write, *read;
    int batch_count;
    u8 attributes[0x8200f74 - 0x80c0f74];
    u8 *begin, *end;
    u32 epoch;
    __declspec(noinline) void f_4ca3c0();
    __declspec(noinline) Object *lookup(Handle h);
    __declspec(noinline) void mark_tree(Object *obj);
    __forceinline Handle *issue(Handle *out, Object *o);
    __declspec(dllexport) void f_4cb550(const int *file);
    void f_4cb5d0(Handle h, float x, float y);
    void f_4cb600(Handle h, float x, float y);
    __declspec(dllexport) void f_4cb630(Handle h, const Vec *p);
    __declspec(dllexport) void f_4cb670(Handle h, const Vec *p);
    void f_4cb6a0(Handle h, float angle);
    __declspec(dllexport) void f_4cb6d0(Handle h, const Vec *p);
    __declspec(noinline) void f_4cb750(Handle h);
    __declspec(noinline) Handle *f_4cbfd0(Handle *out, Object *o);
};
static_assert(__builtin_offsetof(Anm, resources) == 0x64c0780);
static_assert(__builtin_offsetof(Anm, epoch) == 0x8200f7c);
extern "C" Anm *animation;
