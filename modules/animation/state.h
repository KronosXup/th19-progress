#pragma once
using u8 = unsigned char;
using u32 = unsigned;
struct Matrix {
    float cell[4][4];
};
extern "C" const Matrix identity;
struct Vec {
    float x, y, z;
    Vec() = default;
    __forceinline Vec(float u, float v, float w) : x(u), y(v), z(w) {}
    __declspec(dllexport) Vec f_403b00(const Vec &b) const;
    __declspec(dllexport) Vec f_404010(const Vec &b) const;
    __declspec(dllexport) Vec f_404a20(const Vec &b);
};
struct Pair {
    float x, y;
};
struct Timer {
    int previous, current;
    float fraction;
    unsigned slot, flags;
};
__forceinline void start(Timer &t, int value = 0) {
    if (!(t.flags & 1)) {
        t.current = 0;
        t.fraction = 0.0f;
        t.slot = 0;
        t.flags |= 1;
    }
    t.current = value;
    t.fraction = float(value);
    t.previous = int(unsigned(value) - 1u);
}
struct Record;
struct Node {
    Record *object;
    Node *next, *previous;
    void *owner;
    __forceinline void reset(Record *p) {
        object = p;
        previous = nullptr;
        next = nullptr;
        owner = nullptr;
    }
};
struct Flags {
    bool active, visible;
    u8 a[6];
    unsigned inheritance;
    bool enabled;
    u8 b[15];
};
struct Initial {
    u8 a[0x54];
    float x, y, x2, y2;
    u8 b[8];
    float base_x, base_y, extra_x, extra_y;
    u8 c[0x3d4 - 0x7c];
    Matrix transform;
    u8 d[0x494 - 0x414];
    float scale, angle;
    int fixed;
    u8 e[0x4ac - 0x4a0];
    int index;
    int reserved;
    Flags flags;
    u8 f[8];
};
static_assert(sizeof(Initial) == 0x4d8 && sizeof(Flags) == 28);
struct Record {
    Initial initial;
    unsigned handle, slot;
    Timer first, second;
    void *owner;
    Node links[5];
    u8 extra[8];
    Record *parent, *related;
    u8 gap[12];
    int state;
    u8 rest[0x5f4 - 0x57c];
    struct Callbacks {
        unsigned a, b, c, d, e, f, g, h;
    } actions;
    u8 tail[0x20];
    __forceinline void reset_links() {
        actions.a = 0;
        actions.b = 0;
        actions.c = 0;
        actions.d = 0;
        actions.e = 0;
        actions.f = 0;
        actions.g = 0;
        actions.h = 0;
        state = 0;
        links[0].reset(this);
        links[1].reset(this);
        links[2].reset(this);
        links[3].reset(this);
        links[4].reset(this);
    }
    __declspec(dllexport) void f_404cf0();
    __declspec(noinline) float f_404f10() const;
    __declspec(noinline) float f_404f40() const;
    __declspec(noinline) float f_404fa0() const;
    float f_404f70() const;
    float f_404fd0() const;
};
static_assert(sizeof(Record) == 0x634 && __builtin_offsetof(Record, links) == 0x50c);
static_assert(__builtin_offsetof(Record, parent) == 0x564 && __builtin_offsetof(Record, actions) == 0x5f4);
struct Scripts {
    u8 other[0x210];
    const Record *originals;
    __declspec(dllexport) void f_403d90(Record *instance, int id);
};
