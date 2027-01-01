#pragma once
using Word = unsigned;
using Byte = unsigned char;
using Side = DropSide;
struct BindingLink {
    void *item;
    BindingLink *next;
    BindingLink *prev;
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
        context = &drop_sides[side];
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
