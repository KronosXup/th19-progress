#pragma once
using u8 = unsigned char;
using u32 = unsigned;
struct Object;
struct Anm;
struct Handle {
    u32 v;
    __declspec(dllexport) void f_4cb3d0();
    __forceinline void hide() const;
    __forceinline void show() const;
    __forceinline void size_for_menu() const;
    __forceinline void discard(Anm *pool);
};
struct Link {
    Object *object;
    Link *next;
};
struct Object {
    u8 pos[0x54];
    float scale_x, scale_y;
    u8 prefix[0x454 - 0x5c];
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
    u8 footer[0x644 - 0x608];
    unsigned char active;
    u8 tail[7];
    __declspec(noinline) void f_4cb420();
    __declspec(noinline) void f_4cb450();
    __forceinline void hide();
    __forceinline void show();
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
    __declspec(noinline) void f_4cb710(Object *object);
};
static_assert(sizeof(Object) == 0x64c && sizeof(Lists) == 32);
static_assert(__builtin_offsetof(Object, handle) == 0x4d8 && __builtin_offsetof(Object, children) == 0x540);
static_assert(__builtin_offsetof(Anm, slots) == 0x754);
struct Panel {
    u8 a[0x40];
    Handle left[4], right[4], center;
    Handle first[4], second[4], extra, bottom, top;
    __declspec(dllexport) void f_50fc90();
    __declspec(dllexport) void f_50fac0();
};
struct Scene {
    __declspec(noinline) void f_416c20();
    u8 a[0x5c];
    Handle left;
    u8 b[0xc8 - 0x60];
    Handle right;
};
struct Device {
    virtual void __stdcall reserved0() = 0;
    virtual void __stdcall reserved1() = 0;
    virtual void __stdcall reserved2() = 0;
    virtual void __stdcall reserved3() = 0;
    virtual void __stdcall reserved4() = 0;
    virtual void __stdcall reserved5() = 0;
    virtual void __stdcall reserved6() = 0;
    virtual void __stdcall reserved7() = 0;
    virtual void __stdcall reserved8() = 0;
    virtual int __stdcall status(unsigned *) = 0;
    virtual void __stdcall reserved10() = 0;
    virtual void __stdcall reserved11() = 0;
    virtual void __stdcall reserved12() = 0;
    virtual void __stdcall reserved13() = 0;
    virtual void __stdcall reserved14() = 0;
    virtual void __stdcall reserved15() = 0;
    virtual void __stdcall reserved16() = 0;
    virtual void __stdcall reserved17() = 0;
    virtual int __stdcall stop() = 0;
};
struct NoticeDescriptor {
    short before[5], lifetime, after[4];
    constexpr NoticeDescriptor(short ticks) : before{}, lifetime(ticks), after{} {}
};
struct Request {
    int id;
    unsigned count;
    int values[128];
};
struct Notice {
    struct Channel {
        Device *device;
        int lifetime;
        int remaining[3];
        unsigned was_playing;
    };
    u8 prefix[28];
    Request requests[12];
    u8 middle[0x208];
    Channel channels[90];
    __declspec(dllexport) void f_4bb8d0(int, int);
};
static_assert(sizeof(Notice) == 0x22f4 && __builtin_offsetof(Notice, channels) == 0x1a84);
static_assert(sizeof(NoticeDescriptor) == 20 && __builtin_offsetof(NoticeDescriptor, lifetime) == 10);
extern "C" {
extern Anm *animation;
extern Scene *scene;
extern Notice notice;
extern const NoticeDescriptor notice_descriptors[90];
__declspec(noreturn) void __cdecl reject_index();
}
