#pragma once
struct Timer {
    int previous, current;
    float fraction;
    unsigned slot, flags;

    __forceinline void reset(int value) {
        if (!(flags & 1)) {
            current = 0;
            fraction = 0.f;
            slot = 0;
            flags |= 1;
        }
        current = value;
        fraction = float(value);
        previous = int(unsigned(value) - 1u);
    }
    __declspec(dllexport) void f_4047c0(const Timer &source) { reset(source.current); }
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
struct Vec {
    float x, y, z;
    __declspec(dllexport) void f_4047a0(const Vec &other) { *this = other; }
};

struct RGB {
    unsigned r, g, b;
};
template <typename T> struct Transition {
    T first, last, a, b, current;
    Timer time;
    int frames, method;
    __forceinline void initialize(int length, int mode, const T *begin, const T *end) {
        frames = length;
        method = mode;
        first = *begin;
        last = *end;
        current = *begin;
        start(time);
    }
};
using u8 = unsigned char;
struct Channels {
    u8 prefix[0xe8];
    Transition<RGB> color;
    Transition<int> alpha;

    __declspec(dllexport) void f_404690(int n, int mode, const u8 *src, const u8 *dst) {
        RGB begin;
        begin.b = src[2];
        begin.g = src[1];
        begin.r = src[0];
        RGB end;
        end.g = dst[1];
        end.b = dst[2];
        end.r = dst[0];
        color.initialize(n, mode, &begin, &end);
    }
    __declspec(dllexport) void f_4048f0(int n, int mode, u8 src, u8 dst) {
        int begin = src, end = dst;
        alpha.initialize(n, mode, &begin, &end);
    }
};
static_assert(sizeof(Channels) == 0x170);
struct Scalar : Transition<int> {
    __declspec(dllexport) void f_404890(int n, int mode, const int &s, const int &d) {
        frames = n;
        method = mode;
        first = s;
        last = d;
        current = first;
        start(time);
    }
};
