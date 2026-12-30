#pragma once
using u8 = unsigned char;
using u32 = unsigned;
struct Object;
struct Handle {
    u32 v;
    __declspec(dllexport) void retire();
    __forceinline void hide() const;
};
struct Link {
    Object *object;
    Link *next;
};
struct Object {
    u8 prefix[0x54];
    struct Scale { float x, y; } stretch;
    u8 to_signal[0x454 - 0x5c];
    int interrupt;
    u8 middle[0x4b5 - 0x458];
    bool visible;
    u8 pre_id[0x4d8 - 0x4b6];
    Handle handle;
    u8 after_id[0x540 - 0x4dc];
    Link *children;
    u8 after_children[0x578 - 0x544];
    int state;
    u8 more[0x604 - 0x57c];
    unsigned action;
    u8 to_world[0x614 - 0x608];
    struct Position { float x, y, z; } world;
    u8 footer[0x644 - 0x620];
    unsigned char active;
    u8 tail[7];
    __declspec(noinline) void f_4cb420();
    __declspec(noinline) void f_4cb450();
    __forceinline void hide();
};
struct Lists {
    Link *head;
    u32 spare;
    Link *other;
    u8 rest[20];
};
struct Anm {
    u8 first[0x714];
    Lists sets[2];
    // Same handle-index domain as the historical lookup model.
    Object slots[65535];
    __declspec(noinline) Object *lookup(Handle h);
    __declspec(noinline) void mark(Object *object);
};
static_assert(sizeof(Object) == 0x64c && sizeof(Lists) == 32);
static_assert(__builtin_offsetof(Object, handle) == 0x4d8 && __builtin_offsetof(Object, children) == 0x540);
static_assert(__builtin_offsetof(Anm, slots) == 0x754);
extern "C" Anm *animation;
