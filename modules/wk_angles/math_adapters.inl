extern "C" {
double __cdecl runtime_atan(double);
double __cdecl runtime_acos(double);
double __cdecl runtime_tan(double);
}
float f_404390(float x) { return float(runtime_atan(double(x))); }
float f_4043c0(float x) { return float(runtime_acos(double(x))); }
float f_4043f0(float x) { return float(runtime_tan(double(x))); }

struct Projection { float distance, aspect; };
// Numerical inputs used by 535ac0. The original truncates half the height before conversion.
extern "C" __declspec(dllexport) void project_view(Projection *out, const Viewport::Rect *v, float fov) {
    out->distance = float(v->height / 2u) / f_4043f0(fov / 2.0f);
    out->aspect = float(v->width) / float(v->height);
}

extern "C" __declspec(dllexport) void apply_angle(float *out, const float *source, int opcode) {
    switch (opcode) {
    case 126: *out = f_4043f0(*source); break;
    case 127: *out = f_4043c0(*source); break;
    case 128: *out = f_404390(*source); break;
    }
}
