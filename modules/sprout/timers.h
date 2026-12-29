#pragma once
using Word = unsigned;
using Byte = unsigned char;
struct Side {
    int index;
    Byte *player;
    void *other[9];
    void *charge;
    void *regions;
    void *last[2];
};
static_assert(sizeof(Side) == 60);
extern "C" Side sides[2];

struct Timer {
    __forceinline void begin() {
        current = 0;
        fraction = 0;
        slot = flags = 0;
    }
    __declspec(noinline) void operator++(int);
    int previous, current;
    float fraction;
    Word slot, flags;
};
static_assert(sizeof(Timer) == 0x14);
struct Link {
    void *item;
    Link *next;
    Link *prev;
    void *owner;
    __forceinline void init(void *object) {
        item = object;
        prev = nullptr;
        next = nullptr;
        owner = nullptr;
    }
};
struct Identity {
    int index;
    Side *context;
    __forceinline void attach(int side) {
        index = side;
        context = &sides[side];
    }
};
struct Vec3 {
    float x, y, z;
};

__forceinline void assign_time(Timer &t, int n) {
    if (!(t.flags & 1)) {
        t.current = 0;
        t.fraction = 0;
        t.slot = 0;
        t.flags |= 1;
    }
    t.current = n;
    t.fraction = float(n);
    t.previous = int(unsigned(n) - 1);
}
