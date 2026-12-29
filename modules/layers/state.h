#pragma once
using Byte = unsigned char;
struct Object;
struct Lock {
    unsigned state[11];
    int depth;
};
extern "C" {
extern Lock creation_guard;
int __cdecl enter(Lock *) noexcept;
int __cdecl leave(Lock *) noexcept;
__declspec(noreturn) void __cdecl raise_error(int);
}
struct Link {
    void *object;
    Link *next, *prev;
    void *owner;
    __forceinline void initialize(void *p) {
        object = p;
        prev = nullptr;
        next = nullptr;
        owner = nullptr;
    }
    __forceinline void after(Link *other) {
        if (other->next) {
            next = other->next;
            other->next->prev = this;
        }
        other->next = this;
        prev = other;
    }
};
struct Object {
    Byte prefix[0x18];
    int layer;
    Byte content[0x50c - 0x1c];
    Link node, selected;
    Byte details[0x578 - 0x52c];
    int state;
};
struct Pair {
    Link *head, *tail;
};
struct Group {
    Pair first, second;
    Link check;
    template <bool secondary> __forceinline int select(int layer);
    __declspec(dllexport) int f_4cc840(int layer);
    __declspec(dllexport) int f_4cc8e0(int layer);
    __forceinline void submit_all();
};
struct Manager {
    Byte header[0xd4];
    unsigned count;
    Byte body[0x70c - 0xd8];
    int cached;
    unsigned pool;
    Group groups[2];
    __declspec(dllexport) __declspec(noinline) int route(int layer);
    void prepare(int layer, int side);
    void submit(Object *o);
};
extern "C" Manager *animation;
static_assert(sizeof(Group) == 32 && __builtin_offsetof(Manager, groups) == 0x714);
static_assert(__builtin_offsetof(Object, selected) == 0x51c && __builtin_offsetof(Object, state) == 0x578);
