#pragma once
using u8 = unsigned char;
using u32 = unsigned;
struct Vec {
    float x, y, z;
    __forceinline Vec &operator+=(const Vec &p) {
        x += p.x;
        y += p.y;
        z += p.z;
        return *this;
    }
};
struct View {
    Vec origin;
    u8 a[24];
    Vec direction;
    u8 b[12];
    Vec offset;
};
static_assert(__builtin_offsetof(View, direction) == 36 && __builtin_offsetof(View, offset) == 60);
struct Matrix {
    float m[4][4];
};
struct Entry {
    u8 a[28];
    float height, width;
    u8 b[20];
    float x0, y0, x1, y1, h, w, scale_u, scale_v;
};
static_assert(sizeof(Entry) == 0x58);
struct Bank;
struct Manager {
    u8 a[0x64c0780];
    Bank *resources[256];
    __declspec(dllexport) Bank *f_4049a0(int n);
};
struct Object {
    u8 a[0x18];
    int layer, file, other_file, index, script, position;
    Vec pos, angle;
    u8 b[0x74 - 0x48];
    float width, height;
    u8 c[0x3ac - 0x7c];
    float x0, y0, x1, y0_copy;
    float x0_copy, y1, x1_copy, y1_copy;
    u8 d[8];
    Matrix base, scaled;
    u8 e[12];
    int integers[4];
    float values[4];
    Vec extra;
    int a0, a1;
    float range_0, range_1;
    int modulus;
    u8 f[0x4bc - 0x4a0];
    u32 flags;
    u8 g[0x4cd - 0x4c0];
    u8 viewport, scale;
    u8 h[0x564 - 0x4cf];
    Object *parent;
    u8 i[0x5b4 - 0x568];
    Matrix rendered;
    u8 j[0x628 - 0x5f4];
    Vec combined;
    __declspec(noinline) float f_404990();
    __declspec(dllexport) Bank *f_4049c0();
    __declspec(noinline) Vec *f_404ae0();
    __declspec(noinline) int *f_4c1400(int *value, unsigned short mask, unsigned index);
    __declspec(dllexport) float *f_4c14c0(float *value, unsigned short mask, unsigned index);
    __declspec(dllexport) int f_4c1600(int code);
    __declspec(noinline) float f_4c1760(float value);
    __declspec(dllexport) void f_4d0b30(int id);
};
static_assert(sizeof(Object) == 0x634);
static_assert(__builtin_offsetof(Object, integers) == 0x460 && __builtin_offsetof(Object, parent) == 0x564);
static_assert(__builtin_offsetof(Object, modulus) == 0x49c &&
              __builtin_offsetof(Object, rendered) == 0x5b4);
struct Bank {
    u8 prefix[0x20c];
    int count;
    u8 mid[16];
    const Entry *entries;
    __declspec(dllexport) int f_4c1c20(Object *o, int n);
};
extern "C" {
extern const Matrix identity;
extern Manager *animation;
extern View view;
}
