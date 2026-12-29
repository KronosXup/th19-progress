#pragma once
using u8 = unsigned char;
struct Object;
struct Group;
struct Handle {
    unsigned v;
};
struct PauseState {
    u8 prefix[0x140];
    unsigned flags;
};
struct Global {
    float rate;
};
extern "C" {
extern PauseState *pause_state;
extern Global game_speed;
__declspec(noreturn) void __fastfail(unsigned);
}
namespace Script {
__declspec(noreturn) inline void unsupported() { __fastfail(8); }
} // namespace Script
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

struct LinkPair {
    Link *head, *tail;
};
struct ListOwner {
    u8 prefix[16];
    Link *tail;
};
struct Group {
    LinkPair first, second;
    Link selected;
    __declspec(dllexport) void f_4cccc0();
    __declspec(dllexport) void f_4cce00();
};
struct Object {
    u8 prefix[0x2c];
    int position;
    u8 bases[0x4bc - 0x30];
    unsigned flags;
    u8 b[0x4d8 - 0x4c0];
    Handle handle;
    unsigned slot;
    u8 clocks[40];
    Group *list;
    Link node, selected, other_node, children, sibling;
    void *deferred;
    unsigned pending_count;
    Object *parent, *related;
    float delay;
    void *buffer;
    unsigned size, state;
    u8 rest[0x5f8 - 0x57c];
    unsigned update, prepare, on_draw;
    u8 tail[0x634 - 0x604];
    __declspec(noinline) float ancestor_delay();
    __declspec(dllexport) __declspec(noinline) int advance();
};
struct Slot : Object {
    Link available;
    u8 occupied;
    u8 gap[3];
    unsigned original;
};
struct Manager {
    u8 head[0xd4];
    unsigned submitted;
    u8 prefix[0x714 - 0xd8];
    Group sets[2];
    Slot slots[65536];
    u8 extra[24];
    Link available;
    __declspec(dllexport) int f_4ccc10();
    __declspec(dllexport) int f_4ccd60();
    __declspec(dllexport) void f_4ccaf0(Object *o, Link *retired);
};
extern "C" Manager *animation;
static_assert(sizeof(Object) == 0x634 && sizeof(Slot) == 0x64c && sizeof(Group) == 32);
static_assert(__builtin_offsetof(Object, node) == 0x50c && __builtin_offsetof(Object, deferred) == 0x55c);
static_assert(__builtin_offsetof(Manager, available) == 0x64c076c);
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
