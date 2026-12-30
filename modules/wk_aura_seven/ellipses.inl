#include <bit>
constexpr float epi = 3.1415927410125732f;
// A finite sample grid. Trigonometric products are evaluated in double
// precision here, whereas the original perimeter path uses x87.
inline float ellipse_abs(float v) {
    return std::bit_cast<float>(std::bit_cast<unsigned>(v) & 0x7fffffffu);
}
inline Point ellipse_rotate(float x, float y, float angle) {
    float sn = wave_sin(angle), cs = wave_cos(angle);
    return {x * cs - y * sn, y * cs + x * sn};
}
inline void ellipse_polar(Vertex *dst, float angle, float a, float b) {
    dst->x = float(runtime_cos(double(angle)) * double(a));
    dst->y = float(runtime_sin(double(angle)) * double(b));
}
inline bool ellipse_contains(float x, float y, float cx, float cy, float a, float b, float angle) {
    Point p = ellipse_rotate(x - cx, y - cy, -angle);
    return p.y * p.y / (b * b) + p.x * p.x / (a * a) <= 1.f;
}
__declspec(noinline) bool f_4d3c50(float x, float y, float width, float height, float heading, float cx,
                                   float cy, float a, float b, float angle) {
    float ellipse_extent = a > b ? a : b, rect_extent = width > height ? width : height;
    Vertex sample{};
    Point center = ellipse_rotate(x - cx, y - cy, -angle);
    float tilt = wrap(heading - angle);
    Point size = ellipse_rotate(width, height, tilt);
    if (rect_extent > ellipse_extent) {
        int count = int(a + b) / 4;
        if (count < 8)
            count = 8;
        for (int i = 0; i < count; i++) {
            ellipse_polar(&sample, heading, a, b);
            heading += epi * 2.f / float(count);
            if (size.x / 2.f > ellipse_abs(sample.x - center.x) &&
                size.y / 2.f > ellipse_abs(sample.y - center.y))
                return true;
        }
    } else {
        int count = int(rect_extent / 8.f);
        if (count < 3)
            count = 3;
        float dy = -size.y / 2.f;
        for (int i = 0; i < count; i++) {
            float dx = -size.x / 2.f;
            for (int j = 0; j < count; j++) {
                if (ellipse_contains(center.x + dx, center.y + dy, 0.f, 0.f, a, b, 0.f))
                    return true;
                dx += size.x / float(count - 1);
            }
            dy += size.y / float(count - 1);
        }
    }
    return false;
}
__declspec(noinline) bool f_4d4020(float px, float py, float r, float x, float y, float a, float b,
                                   float angle) {
    float larger = a > b ? a : b, smaller = b > a ? a : b;
    if (r < smaller && ellipse_contains(px, py, x, y, a - r, b - r, angle))
        return true;
    Point p = ellipse_rotate(px - x, py - y, -angle);
    const float dx = p.x, dy = p.y;
    if (r > larger && (r - larger) * (r - larger) >= dx * dx + dy * dy)
        return true;
    if (r < 1.f || larger < 1.f)
        return false;
    Vertex sample{};
    float theta = -epi;
    if (r > larger) {
        int count = int(a + b) / 4;
        if (count < 8)
            count = 8;
        for (int i = 0; i < count; i++) {
            ellipse_polar(&sample, theta, a, b);
            theta += epi * 2.f / float(count);
            float xx = dx - sample.x, yy = dy - sample.y;
            if (r * r >= xx * xx + yy * yy)
                return true;
        }
    } else {
        int count = int(r / 4.f);
        if (count < 8)
            count = 8;
        for (int i = 0; i < count; i++) {
            ellipse_polar(&sample, theta, r, r);
            theta += epi * 2.f / float(count);
            if (ellipse_contains(dx + sample.x, dy + sample.y, 0.f, 0.f, a, b, 0.f))
                return true;
        }
    }
    return false;
}
