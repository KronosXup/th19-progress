// Numerical buffer updates for the two segment modes present in the supplied command streams.
// There is no graphics device or texture input in this path.
struct SamplePoint {
    float x, y, z, w;
    unsigned color;
    float u, v;
};
static_assert(sizeof(SamplePoint) == 28);
extern "C" double __cdecl runtime_cos(double);
__declspec(dllexport) void *__stdcall support_4d7440(unsigned n, int option);
namespace Script {
void set_segments(Object &o, int count) {
    if (count < 2 || count > 146 || o.buffer)
        unsupported();
    o.size = unsigned(count) * sizeof(SamplePoint) * 2;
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
