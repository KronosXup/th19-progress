// Numerical buffer updates for the two segment modes present in the supplied command streams.
// There is no graphics device or texture input in this path.
struct SamplePoint {
    float x, y, z, w;
    unsigned color;
    float u, v;
};
static_assert(sizeof(SamplePoint) == 28);
extern "C" double __cdecl runtime_cos(double);

inline SamplePoint *allocate_points(Object &object, int count, const char *site) {
    object.size = sizeof(SamplePoint) * 2 * unsigned(count);
    object.buffer = storage->reserve_bytes(object.size, site);
    return static_cast<SamplePoint *>(object.buffer);
}
namespace Script {
void set_segments(Object &o, int count) {
    if (count < 2 || count > 146 || o.buffer)
        unsupported();
    allocate_points(o, count, __FILE__);
}
void write_segment(SamplePoint &d, Vec center, float r, float t, unsigned rgba, float u, float v) {
    d.w = 1.f;
    d.color = rgba;
    d.u = u;
    d.v = v;
    d.x = center.x + float(runtime_cos(t) * double(r));
    d.y = center.y + float(runtime_sin(t) * double(r));
    d.z = center.z + 0.f;
}
__declspec(noinline) void update_segments(Object &o) {
    int n = o.integers[0];
    if (!o.buffer || n < 2 || n > 146 || o.size != n * sizeof(SamplePoint) * 2)
        unsupported();
    auto *values = static_cast<SamplePoint *>(o.buffer);
    bool closed = o.style == 9;
    float step = (closed ? pi * 2.f : o.angle.x) / float(n - 1);
    float dv = float(o.integers[1]) / float(n - 1);
    float theta = closed ? o.angle.z : Math::normalized(o.angle.z);
    Vec center{};
    o.support_404230(&center);
    o.flags &= ~0x20000u;
    unsigned main_color = unsigned(o.blue) | (unsigned(o.green) << 8) | (unsigned(o.red) << 16) |
                          (unsigned(o.alpha_value) << 24);
    unsigned other = unsigned(o.blue2) | (unsigned(o.green2) << 8) | (unsigned(o.red2) << 16) |
                     (unsigned(o.alpha2) << 24);
    unsigned shade = o.g[0] ? other : main_color;
    float outer = o.stretch.x * .5f + o.stretch.y;
    float inner = o.stretch.y - o.stretch.x * .5f;
    if (o.related && !(o.flags & 0x100)) {
        outer *= o.related->stretch.x;
        inner *= o.related->stretch.y;
    }
    if (o.scale == 1) {
        outer *= magnification;
        inner *= magnification;
    } else if (o.scale == 2) {
        outer *= magnification * .5f;
        inner *= magnification * .5f;
    }
    float v = 0.f;
    int end = closed ? n - 1 : n;
    for (int i = 0; i < end; i++) {
        write_segment(values[2 * i], center, outer, theta, closed ? main_color : shade, o.scroll.x + o.x0,
                      v + o.scroll.y);
        write_segment(values[2 * i + 1], center, inner, theta, shade, o.scroll.x + o.x1, v + o.scroll.y);
        theta = Math::wrap(theta + step);
        v += dv;
    }
    if (closed) {
        values[2 * end] = values[0];
        values[2 * end + 1] = values[1];
        values[2 * end].v = values[2 * end + 1].v = v + o.scroll.y;
    }
}
} // namespace Script
