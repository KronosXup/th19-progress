#include <xmmintrin.h>
extern "C" {
double __cdecl runtime_sin(double), runtime_cos(double), runtime_abs(double);
}
struct Point {
    float x, y;
};

#include <emmintrin.h>
__forceinline float magnitude(float v) {
    auto mask = _mm_castsi128_ps(_mm_set1_epi32(0x7fffffff));
    return _mm_cvtss_f32(_mm_and_ps(_mm_set_ss(v), mask));
}
__declspec(noinline) float wave_sin(float v) { return float(runtime_sin(double(v))); }
__declspec(noinline) float wave_cos(float v) { return float(runtime_cos(double(v))); }
// Object coordinates are world-space. A positive local y axis points down.
__forceinline float square(float v) { return v * v; }
__forceinline Point rotate_xy(float dx, float dy, float angle) {
    float sine = wave_sin(angle), cosine = wave_cos(angle);
    return Point{dx * cosine - dy * sine, dx * sine + dy * cosine};
}
__declspec(noinline) bool f_4d44e0(float x, float y, float w, float h, float heading, float px, float py,
                                   float r) {
    px -= x;
    py -= y;
    Point p = rotate_xy(px, py, -heading);
    if (magnitude(p.x) <= w / 2 + r && magnitude(p.y) <= h / 2) {
        return true;
    }
    if (magnitude(p.x) <= w / 2 && magnitude(p.y) <= h / 2 + r) {
        return true;
    }
    if (square(p.x - w / 2) + square(p.y - h / 2) < square(r)) {
        return true;
    }
    if (square(p.x + w / 2) + square(p.y - h / 2) < square(r)) {
        return true;
    }
    if (square(p.x - w / 2) + square(p.y + h / 2) < square(r)) {
        return true;
    }
    return square(p.x + w / 2) + square(p.y + h / 2) < square(r);
}
struct ChargeBox {
    u8 head[0x18];
    float x, y;
    u8 middle[0x34 - 0x20];
    float angle;
    u8 body[0x9c - 0x38];
    float radius;
    __declspec(dllexport) int box_hit(const Point *, float);
};
int ChargeBox::box_hit(const Point *p, float r) {
    const float reach = r;
    const float py = p->y;
    const float px = p->x;
    const float heading = angle;
    const float width = 4.f * radius;
    return f_4d44e0(x, y, width, radius, heading, px, py, reach);
}
