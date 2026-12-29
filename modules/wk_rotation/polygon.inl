#include <utility>
constexpr float pi = 3.1415927410125732f;
__forceinline float wrap(float v) {
    if (v > pi) {
        int i = 0;
        do {
            v -= pi * 2.f;
            if (i++ > 32) {
                break;
            }
        } while (v > pi);
    } else if (v < -pi) {
        int i = 0;
        do {
            v += pi * 2.f;
            if (i++ > 32) {
                break;
            }
        } while (v < -pi);
    }
    return v;
}
__declspec(noinline) bool intersects(float x1, float y1, float x2, float y2, float x3, float y3, float x4,
                                     float y4) {
    float a = (x1 - x2) * (y3 - y1) + (y1 - y2) * (x1 - x3);
    float b = (x1 - x2) * (y4 - y1) + (y1 - y2) * (x1 - x4);
    if (a * b > 0.f) {
        return false;
    }
    if (a == 0 && b == 0) {
        if (x2 < x1) {
            std::swap(x2, x1);
            std::swap(y2, y1);
        }
        if (x4 < x3) {
            std::swap(x4, x3);
            std::swap(y4, y3);
        }
        return x1 <= x4 && y1 <= y4 && x3 <= x2 && y3 <= y2;
    }
    float c = (x3 - x4) * (y1 - y3) + (y3 - y4) * (x3 - x1);
    float d = (x3 - x4) * (y2 - y3) + (y3 - y4) * (x3 - x2);
    if (c * d > 0.f) {
        return false;
    }
    return true;
}
extern "C" double __cdecl runtime_sqrt(double);
__declspec(noinline) float length_root(float value) { return float(runtime_sqrt(double(value))); }

struct Vertex {
    float x, y, z;
    __forceinline Vertex() : x(0), y(0), z(0) {}
    __forceinline Vertex(float u, float v, float w) : x(u), y(v), z(w) {}
    __forceinline void rotate(const Vertex &source, float heading) {
        float s = wave_sin(heading);
        float c = wave_cos(heading);
        x = c * source.x - s * source.y;
        y = s * source.x + c * source.y;
    }
    __forceinline void translate(const Vertex &center) {
        x += center.x;
        y += center.y;
        z += center.z;
    }
};
template <bool Star, bool Inside>
__forceinline bool trace_edges(float x1, float y1, float x2, float y2, float cx, float cy, int count,
                               float r1, float r2, float angle) {
    Vertex line[2];
    Vertex center{cx, cy, 0.f};
    Vertex first{r1, 0.f, 0.f};
    Vertex second{r2, 0.f, 0.f};
    const int total = Star ? 2 * count : count;
    for (int i = 0; i < total; ++i) {
        line[0].rotate((Star && (i & 1)) ? second : first, angle);
        if constexpr (Star)
            angle = wrap(angle + pi * 2.f / float(count) / 2.f);
        else
            angle = wrap(angle + pi * 2.f / float(count));
        line[1].rotate((Star && !(i & 1)) ? second : first, angle);
        line[0].translate(center);
        line[1].translate(center);
        if (intersects(line[0].x, line[0].y, line[1].x, line[1].y, x1, y1, x2, y2))
            return !Inside;
    }
    return Inside;
}
__declspec(noinline) bool f_4d1e00(float x1, float y1, float x2, float y2, int n, float cx, float cy,
                                   float r1, float r2, float a) {
    return trace_edges<true, false>(x1, y1, x2, y2, cx, cy, n, r1, r2, a);
}
__declspec(noinline) bool f_4d2070(float x, float y, float cx, float cy, int n, float r1, float r2,
                                   float a) {
    return trace_edges<true, true>(x, y, cx, cy, cx, cy, n, r1, r2, a);
}
__declspec(noinline) bool f_4d27e0(float x1, float y1, float x2, float y2, int n, float cx, float cy,
                                   float r, float a) {
    return trace_edges<false, false>(x1, y1, x2, y2, cx, cy, n, r, r, a);
}
__declspec(noinline) bool f_4d2a10(float x, float y, float cx, float cy, int n, float r, float a) {
    return trace_edges<false, true>(x, y, cx, cy, cx, cy, n, r, r, a);
}
__forceinline float absolute_value(float v) { return v < 0.f ? -v : v; }
template <bool Star>
__forceinline bool touch(float x, float y, float radius, float cx, float cy, int n, float first,
                         float second, float angle) {
    float dx = x - cx, dy = y - cy;
    if (dx * dx + dy * dy <= radius * radius)
        return true;
    Vertex offset{cx - x, cy - y, 0.f};
    float length = length_root(offset.x * offset.x + offset.y * offset.y + offset.z * offset.z);
    if (!(absolute_value(length) < .01f)) {
        offset.x /= length;
        offset.y /= length;
    }
    Point along{offset.x * radius, offset.y * radius};
    if constexpr (Star)
        return f_4d2070(x + along.x, y + along.y, cx, cy, n, first, second, angle);
    else
        return f_4d2a10(x + along.x, y + along.y, cx, cy, n, first, angle);
}
__declspec(noinline) bool f_4d1cc0(float x, float y, float radius, float cx, int n, float cy, float r1,
                                   float r2, float a) {
    return touch<true>(x, y, radius, cx, cy, n, r1, r2, a);
}
__declspec(noinline) bool f_4d26a0(float x, float y, float radius, float cx, int n, float cy, float r,
                                   float a) {
    return touch<false>(x, y, radius, cx, cy, n, r, r, a);
}
extern "C" __declspec(dllexport) void polygon_queries(const float *v, int n, bool *out) {
    out[0] = f_4d1cc0(v[0], v[1], v[2], v[3], n, v[4], v[5], v[6], v[7]);
    out[1] = f_4d1e00(v[0], v[1], v[2], v[3], n, v[4], v[5], v[6], v[7], v[8]);
    out[2] = f_4d2070(v[0], v[1], v[2], v[3], n, v[4], v[5], v[6]);
    out[3] = f_4d26a0(v[0], v[1], v[2], v[3], n, v[4], v[5], v[6]);
    out[4] = f_4d27e0(v[0], v[1], v[2], v[3], n, v[4], v[5], v[6], v[7]);
    out[5] = f_4d2a10(v[0], v[1], v[2], v[3], n, v[4], v[5]);
}

extern "C" __declspec(dllexport) void lengths(float *out, const float *in, int count) {
    for (int j = 0; j < count; j++)
        out[j] = length_root(in[j]);
}
