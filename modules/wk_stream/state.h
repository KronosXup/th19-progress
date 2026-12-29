#pragma once
#include "bounded.h"
using u8 = unsigned char;
using u32 = unsigned;
struct Pair {
    int a, b;
};
struct Vec {
    float x, y, z;
};
struct Scene {
    u8 a[0x2e8];
    int selected;
};
struct World {
    __declspec(noinline) void f_40f1f0();
    u8 a[0x3c];
    int mirror;
    u8 b[0x140 - 0x40];
    unsigned flags;
};
struct CounterTable {
    __declspec(noinline) void f_40f0e0(unsigned i);
    u8 a[0xbc];
    unsigned counts[8];
};
extern "C" {
extern const Pair zero_pair;
extern World *world;
extern Scene *scene;
extern int round_number;
extern CounterTable *counter_table;
__declspec(noreturn) void __cdecl out_of_range();
}
