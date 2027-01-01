// Screen-space and local-space numerical strip vertices.
// There is no graphics device or texture input in this path.
struct SamplePoint {
    float x, y, z, w;
    unsigned color;
    float u, v;
};
struct StripPoint { float x,y,z; unsigned color; float u,v; };
static_assert(sizeof(SamplePoint)==28 && sizeof(StripPoint)==24);
extern "C" double __cdecl runtime_cos(double);
__declspec(dllexport) void *__stdcall support_4d7440(unsigned n, int option);
namespace Script {
void set_segments(Object &o, int count) {
    if (count < 2 || count > 146 || o.buffer)
        unsupported();
    o.size = unsigned(count) * 2 * (o.style==24 || o.style==25 ? sizeof(StripPoint) : sizeof(SamplePoint));
    o.buffer = support_4d7440(o.size, 0);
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

} // namespace Script
