#include "state.h"

Vec Vec::f_403b00(const Vec &b) const { return {x - b.x, y - b.y, z - b.z}; }
Vec Vec::f_404010(const Vec &b) const { return {x + b.x, y + b.y, z + b.z}; }
Vec Vec::f_404a20(const Vec &b) {
    x += b.x;
    y += b.y;
    z += b.z;
    return *this;
}
void Scripts::f_403d90(Record *instance, int index) {
    instance->reset_links();
    instance->initial = originals[index].initial;
    start(instance->second);
    start(instance->first);
}
void Record::f_404cf0() {
    initial.x = 1;
    initial.y = 1;
    initial.x2 = 1;
    initial.y2 = 1;
    initial.base_x = 1;
    initial.base_y = 1;
    initial.transform = identity;
    initial.index = -1;
    initial.scale = 1;
    initial.angle = 3.1415927410125732f;
    initial.fixed = 65536;
    parent = nullptr;
    related = nullptr;
    initial.flags = {};
    actions.a = 0;
    actions.b = 0;
    initial.flags.active = true;
    initial.flags.visible = true;
    initial.flags.enabled = true;
    first.current = 0;
    first.previous = -999999;
    first.fraction = 0;
    second.current = 0;
    second.previous = -999999;
    second.fraction = 0;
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
float Record::f_404f10() const {
    float value = 1.f;
    if (parent && !(initial.flags.inheritance & 0x100))
        value = parent->f_404f10();
    return value * initial.x2;
}
float Record::f_404f40() const {
    float value = 1.f;
    if (parent && !(initial.flags.inheritance & 0x100))
        value = parent->f_404f40();
    return value * initial.y;
}
float Record::f_404fa0() const {
    float value = 1.f;
    if (parent && !(initial.flags.inheritance & 0x100))
        value = parent->f_404fa0();
    return value * initial.x;
}
float Record::f_404f70() const {
    float v = 1;
    if (parent && !(initial.flags.inheritance & 0x100))
        v = parent->f_404f40();
    return v * initial.y * initial.extra_y;
}
float Record::f_404fd0() const {
    float v = 1;
    if (parent && !(initial.flags.inheritance & 0x100))
        v = parent->f_404fa0();
    return v * initial.x * initial.extra_x;
}
__declspec(dllexport) void world_size(const Record *item, Vec *out) {
    out->x = item->f_404fd0();
    out->y = item->f_404f70();
    out->z = item->f_404f10();
}
struct RGB {
    int r, g, b;
};
template <class T> struct Transition {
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
struct Tween2 : Transition<Pair> {
    __declspec(dllexport) void f_4044b0(int n, int mode, const Pair *src, const Pair *dst) {
        initialize(n, mode, src, dst);
    }
};
struct Coordinates {
    u8 unused[0x90];
    Transition<Vec> tween;
    __declspec(dllexport) void f_40e160(int n, int mode, const Vec *src, const Vec *dst) {
        tween.initialize(n, mode, src, dst);
    }
};
struct Palette {
    u8 unused[0x2c4];
    Transition<RGB> tween;
    u8 other[0x4c6 - 0x31c];
    u8 active;
    __declspec(dllexport) void f_4045a0(int n, int mode, const u8 *src, const u8 *dst) {
        RGB end;
        end.g = dst[1];
        end.r = dst[0];
        end.b = dst[2];
        RGB begin;
        begin.g = src[1];
        begin.r = src[0];
        begin.b = src[2];
        tween.initialize(n, mode, &begin, &end);
        if (!active)
            active = 1;
    }
};
struct Curve : Transition<Vec> {
    __declspec(dllexport) void f_407ba0(int n, int, const Vec *p0, const Vec *p1, const Vec *p2,
                                        const Vec *p3) {
        frames = n;
        method = 8;
        first = *p0;
        last = *p1;
        a = *p2;
        b = *p3;
        current = *p0;
        start(time);
    }
    __declspec(dllexport) Curve *f_405100() {
        first.x = 0;
        first.y = 0;
        first.z = 0;
        last.x = 0;
        last.y = 0;
        last.z = 0;
        a.x = 0;
        a.y = 0;
        a.z = 0;
        b.x = 0;
        b.y = 0;
        b.z = 0;
        current.x = 0;
        current.y = 0;
        current.z = 0;
        time.previous = 0;
        time.current = 0;
        time.fraction = 0;
        time.slot = 0;
        time.flags = 0;
        frames = 0;
        method = 0;
        return this;
    }
};
static_assert(sizeof(Curve) == 88);
struct Counters {
    int a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p, q, r, s, t, u;
    __declspec(dllexport) Counters *f_40b300() {
        a = 0;
        b = 0;
        c = 0;
        d = 0;
        e = 0;
        f = 0;
        g = 0;
        h = 0;
        i = 0;
        j = 0;
        k = 0;
        l = 0;
        m = 0;
        n = 0;
        o = 0;
        p = 0;
        q = 0;
        r = 0;
        s = 0;
        t = 0;
        u = 0;
        return this;
    }
};
struct Switch {
    u8 x[0x298];
    Timer timer;
    u8 y[0x17d0 - 0x2ac];
    int mode, last;
    __declspec(dllexport) void f_409a50(int next) {
        last = mode;
        mode = next;
        start(timer);
    }
};
struct Phase {
    u8 x[0x18c];
    Timer timer;
    u8 y[0x1d4 - 0x1a0];
    int source, target;
    __declspec(dllexport) void f_4147d0(int next) {
        source = next;
        target = 0;
        start(timer);
    }
};
struct Selection {
    int position, other, count;
    int saved_position[16], saved_count[16], depth;
    int excluded[16], wrap, excluded_count;
    __declspec(dllexport) void f_416b50(int skip) {
        for (int i = 0; i < excluded_count; i++)
            if (excluded[i] == skip)
                return;
        excluded[excluded_count++] = skip;
    check_selection:
        for (int i = 0; i < excluded_count; i++) {
            if (excluded[i] == position) {
                if (++position >= count)
                    position = 0;
                goto check_selection;
            }
        }
    }
};
// Compare a pointer value with a value-initialized pointer before bulk clearing.
// A generic nonzero value takes the counted assignment loop.
extern "C" int __cdecl memcmp(const void *, const void *, unsigned);
extern "C" void *__cdecl memset(void *, int, unsigned);
template <class T> __forceinline bool zero_bits(const T &value) {
    constexpr T zero{};
    return memcmp(&value, &zero, sizeof(T)) == 0;
}
template <class T> __forceinline void clear_all(T *items, unsigned count) {
    memset(items, 0, count * sizeof(T));
}
template <class T, unsigned N> __forceinline void fill_slots(T (&items)[N], const T &value) {
    T *dst = items;
    if (zero_bits(value)) {
        clear_all(dst, N);
        return;
    }
    for (unsigned left = N; left > 0; --left, ++dst)
        *dst = value;
}
struct Queue {
    Node head;
    Node *tail;
    Node *nexts[4];
    int level;
    __declspec(dllexport) void f_40e330(Record *value) {
        head.reset(value);
        tail = &head;
        level = 0;
        fill_slots(nexts, static_cast<Node *>(nullptr));
    }
};
