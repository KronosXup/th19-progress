#pragma once
#include "wrap.inl"
using u8 = unsigned char;
struct Timer {
    int previous, current;
    float fraction;
    unsigned slot, flags;
    __declspec(noinline) void operator++(int);
};
__forceinline void assign(Timer &d, int n) {
    if (!(d.flags & 1)) {
        d.current = 0;
        d.fraction = 0;
        d.slot = 0;
        d.flags |= 1;
    }
    d.current = n;
    d.fraction = float(n);
    d.previous = int(unsigned(n) - 1);
}

struct Vec {
    float x, y, z;
    Vec() = default;
    __forceinline Vec(float a, float b, float c) : x(a), y(b), z(c) {}
    __declspec(noinline) Vec f_403b40(float size) const;
    __forceinline Vec operator+(const Vec &b) const { return {x + b.x, y + b.y, z + b.z}; }
    __forceinline Vec operator-(const Vec &b) const { return {x - b.x, y - b.y, z - b.z}; }
    __forceinline Vec operator*(float a) const { return {x * a, y * a, z * a}; }
};
struct Pair {
    float x, y;
    __forceinline Pair operator+(const Pair &b) const { return {x + b.x, y + b.y}; }
    __forceinline Pair operator-(const Pair &b) const { return {x - b.x, y - b.y}; }
    __forceinline Pair operator*(float a) const { return {x * a, y * a}; }
};
struct Channels {
    int b, g, r;
    __forceinline Channels operator+(const Channels &v) const { return {b + v.b, g + v.g, r + v.r}; }
    __forceinline Channels operator-(const Channels &v) const { return {b - v.b, g - v.g, r - v.r}; }
    __forceinline Channels operator*(float a) const { return {int(b * a), int(g * a), int(r * a)}; }
};
struct Angle {
    float value;
    Angle() = default;
    explicit Angle(float v) : value(wrap(v)) {}
    __declspec(noinline) Angle distance(const Angle &other) const;
    __declspec(noinline) Angle f_403c80(float v) const;
    __declspec(dllexport) Angle f_403d00(const Angle &v) const;
    __forceinline Angle operator+(const Angle &v) const { return f_403d00(v); }
    __forceinline Angle operator-(const Angle &v) const { return distance(v); }
    __forceinline Angle operator*(float v) const { return f_403c80(v); }
};
#include "clock.inl"
#include "distance.inl"
#include "ease.inl"
template <typename T> struct Tween {
    T first, last, a, b, current;
    Timer time;
    int frames, method;
    __forceinline T next() {
        if (frames > 0) {
            time++;
            if (time.current >= frames) {
                assign(time, frames);
                frames = 0;
            }
        }
        if (!frames) {
            if (method == 7 || method == 17)
                return first;
            return last;
        }
        if (method == 7) {
            first = first + last;
            current = first;
        } else if (method == 17) {
            first = first + b;
            b = b + last;
            current = first;
        } else if (method == 8) {
            float t = time.fraction / float(frames);
            current = first * ((t - 1.f) * (t - 1.f) * (2.f * t + 1.f)) +
                      last * ((3.f - t * 2.f) * (t * t)) + a * ((1.f - t) * (1.f - t) * t) +
                      b * ((t - 1.f) * t * t);
        } else {
            float u = f_4d5e10(method, time.fraction, float(frames));
            current = (last - first) * u + first;
        }
        return current;
    }
};
struct FloatLine : Tween<float> {
    __declspec(dllexport) void f_402bf0(const float &v) { a = v; }
    __declspec(dllexport) void f_402c00(const float &v) { last = v; }
    __declspec(dllexport) void f_402c10(const float &v) { first = v; }
    __declspec(dllexport) void f_402c20(int m) { method = m; }
    __declspec(noinline) float f_402c30() { return next(); }
};
struct SizeLine : Tween<Pair> {
    __declspec(dllexport) Pair f_402dd0() { return next(); }
};
struct RotationLine : Tween<Angle> {
    __declspec(dllexport) Angle f_403000() { return next(); }
};
struct CountLine : Tween<int> {
    __declspec(dllexport) int f_403250() { return next(); }
};
struct ColorLine : Tween<Channels> {
    __declspec(dllexport) Channels f_403410() { return next(); }
};
struct VectorLine : Tween<Vec> {
    __declspec(dllexport) Vec f_4037e0() { return next(); }
};
static_assert(sizeof(FloatLine) == 48 && sizeof(SizeLine) == 68 && sizeof(VectorLine) == 88);
