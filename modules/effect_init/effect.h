#pragma once
using u8 = unsigned char;
using u32 = unsigned;
#include "rng.h"
struct Vec {
    float x, y, z;
};
union Color {
    u32 value;
    struct {
        u8 b, g, r, a;
    } channel;
};
struct Position {
    Vec at;
    Color color;
};
struct Timer {
    int previous, current;
    float fraction;
    u32 slot, flags;
};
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
struct Object {
    u8 a[0x18];
    int layer;
    u8 b[0x140 - 0x1c];
    Fade alpha;
    u8 c[0x4bb - 0x170];
    u8 mode;
    u8 d[0x4cd - 0x4bc];
    u8 viewport;
    u8 e[0x570 - 0x4ce];
    void *buffer;
    u32 size;
    u8 f[0x614 - 0x578];
    Vec position;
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
        position = p->at;
        layer = level;
        viewport = 1;
    }
};
static_assert(__builtin_offsetof(Object, buffer) == 0x570 && __builtin_offsetof(Object, position) == 0x614);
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
