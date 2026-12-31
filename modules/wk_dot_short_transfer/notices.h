#pragma once
#include "vars.h"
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
    __declspec(dllexport) void enqueue(int, int);
    inline void queue_at(int id,float x) { enqueue(id,int(x*1000.f/192.f)); }
    __declspec(noinline) void support_4bb8a0(int id, float horizontal);
};
static_assert(sizeof(Notice) == 0x22f4 && __builtin_offsetof(Notice, channels) == 0x1a84);
static_assert(sizeof(NoticeDescriptor) == 20 && __builtin_offsetof(NoticeDescriptor, lifetime) == 10);
extern "C" {
extern Notice notice;
extern const NoticeDescriptor notice_descriptors[90];
__declspec(noreturn) void __cdecl reject_index();
}
