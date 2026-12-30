#include <xmmintrin.h>
extern "C" {
double __cdecl runtime_sin(double), runtime_cos(double), runtime_abs(double);
}


#include <emmintrin.h>
inline float magnitude(float v) {
    auto mask = _mm_castsi128_ps(_mm_set1_epi32(0x7fffffff));
    return _mm_cvtss_f32(_mm_and_ps(_mm_set_ss(v), mask));
}
__declspec(noinline) float wave_sin(float v) { return float(runtime_sin(double(v))); }
__declspec(noinline) float wave_cos(float v) { return float(runtime_cos(double(v))); }
// Object coordinates are world-space. A positive local y axis points down.
inline float square(float v) { return v * v; }
inline Point rotate_xy(float dx, float dy, float angle) {
    float sine = wave_sin(angle), cosine = wave_cos(angle);
    return Point{dx * cosine - dy * sine, dx * sine + dy * cosine};
}
inline bool touch_box(float x, float y, float w, float h, float heading, float px, float py,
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

constexpr float pi = 3.1415927410125732f;
inline float wrap(float v) {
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

using Vertex=Vec;
extern "C" double __cdecl runtime_sqrt(double), runtime_atan2(double,double);
__declspec(noinline) float heading_to(float y,float x){ return float(runtime_atan2(double(y),double(x))); }
struct DecisionAngle {
    float value;
    explicit DecisionAngle(float a): value(wrap(a)) {}
    __declspec(noinline) DecisionAngle *add(float a) { value = wrap(value + a); return this; }
    __declspec(noinline) DecisionAngle *subtract(float a) { value = wrap(value - a); return this; }
};
inline float angular_difference(float lhs,float rhs) {
    if (lhs-rhs>pi) return lhs-(rhs+pi*2.f);
    if (rhs-lhs>pi) return lhs-(rhs-pi*2.f);
    return lhs-rhs;
}
inline Point turn(const Point &q, float a) {
    float u = q.x, v = q.y;
    float s = wave_sin(a), c = wave_cos(a);
    return {c * u - s * v, s * u + c * v};
}
inline Point subtract(const Point &p, const Point &q) { return {p.x - q.x, p.y - q.y}; }
// Projection on a finite segment. Both endpoints participate in the strict interval.
__declspec(noinline) float segment_distance(const Vertex *base, float extent, float theta, const Vertex *target,
                                    Vertex *nearest) {
    float chosen = 0.f;
    Point p = turn(Point{target->x - base->x, target->y - base->y}, -theta);
    if (p.x > -extent / 2.f && p.x < extent / 2.f)
        chosen = p.x;
    else if (p.x > 0.f)
        chosen = extent / 2.f;
    else if (p.x < 0.f)
        chosen = -extent / 2.f;
    float distance = float(runtime_sqrt(square(chosen - p.x) + square(0.f - p.y)));
    Point q = rotate_xy(chosen, 0.f, theta);
    *nearest = Vertex{q.x + base->x, q.y + base->y, base->z + 0.f};
    return distance;
}
__declspec(noinline) int ray_contact(float *nearby, float *far, const Vec *origin, float theta,
                                  const Vec *center, float radius) {
    Point relative = {center->x - origin->x, center->y - origin->y};
    Point p = turn(relative, -theta);
    if (magnitude(p.y) > radius || p.x < -radius ||
        (p.x < 0.f && square(p.x) + square(p.y) > square(radius))) {
        *nearby = 0;
        *far = 0;
        return 0;
    }
    float span = float(runtime_sqrt(1.f - square(p.y / radius))) * radius;
    *nearby = p.x - span;
    *far = p.x + span;
    return 1;
}
