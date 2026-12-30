extern "C" {
double __cdecl runtime_sin(double), runtime_cos(double), runtime_abs(double);
}
struct Point {
    float x, y;
};

inline float absolute_value(float v) { return v < 0.f ? -v : v; }
__declspec(noinline) float wave_sin(float v) { return float(runtime_sin(double(v))); }
__declspec(noinline) float wave_cos(float v) { return float(runtime_cos(double(v))); }
// Object coordinates are world-space. A positive local y axis points down.
inline float square(float v) { return v * v; }
__declspec(noinline) bool f_4d44e0(float x, float y, float w, float h, float heading, float px, float py,
                                   float r) {
    px -= x;
    py -= y;
    heading = -heading;
    const float sine = wave_sin(heading), cosine = wave_cos(heading);
    const float y0 = py, x0 = px;
    const float vertical = x0 * sine + y0 * cosine;
    const float horizontal = x0 * cosine - y0 * sine;
    Point p{horizontal, vertical};
    if (absolute_value(p.x) <= w / 2 + r && absolute_value(p.y) <= h / 2) {
        return true;
    }
    if (absolute_value(p.x) <= w / 2 && absolute_value(p.y) <= h / 2 + r) {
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
