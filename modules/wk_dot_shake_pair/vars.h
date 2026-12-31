#pragma once
using u8 = unsigned char;
using u32 = unsigned;
struct Vec {
    float x, y, z;
    Vec() = default;
    __forceinline Vec(float a, float b, float c) : x(a), y(b), z(c) {}
    __forceinline Vec &operator+=(const Vec &p) {
        x += p.x;
        y += p.y;
        z += p.z;
        return *this;
    }
};
struct Credit {
    Vec at;
    union Color {
        unsigned packed;
        struct {
            u8 b, g, r, a;
        } parts;
    } color;
};
static_assert(sizeof(Credit) == 16);
struct Bank;
struct Object;
struct Handle {
    unsigned v;
};
