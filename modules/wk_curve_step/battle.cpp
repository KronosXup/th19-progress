#include "interpolate.h"
Vec Vec::f_403b40(float v) const { return {x * v, y * v, z * v}; }
Angle Angle::f_403c80(float v) const { return Angle(value * v); }
Angle Angle::f_403d00(const Angle &v) const { return Angle(value + v.value); }
__declspec(noinline) float f_403b70(float a, float b) {
    if (a - b > pi)
        return a - (b + pi * 2.f);
    if (b - a > pi)
        return a - (b - pi * 2.f);
    return a - b;
}
extern "C" __declspec(dllexport) float phase_difference(float a, float b) { return f_403b70(a, b); }
extern "C" __declspec(dllexport) void scale_vec(Vec *out, Vec *in, float size) {
    *out = in->f_403b40(size);
}
struct Animation {
    u8 prefix[0x30];
    Vec position, rotation;
    u8 next[12];
    Pair size, secondary;
    u8 pad[8];
    Pair offset;
    u8 end[0x90 - 0x74];
    VectorLine path;
    ColorLine color;
    CountLine alpha;
    VectorLine rotate;
    RotationLine angle;
    SizeLine size_a, size_b, slide;
    ColorLine tint;
    CountLine opacity;
    FloatLine pan, tilt;
    u8 gap[0x20];
    float u, v;
    u8 tail[0x4a0 - 0x3d4];
    Vec adjustment;
    u8 blue, green, red, a, blue2, green2, red2, a2;
    u8 flags0[4];
    u8 rotate_dirty, size_dirty, offset_dirty, mode;
    unsigned flags;
    __declspec(dllexport) void f_4bc9a0() {
        if (path.frames) {
            if (flags & 4)
                adjustment = path.f_4037e0();
            else
                position = path.f_4037e0();
        }
        if (color.frames) {
            color.f_403410();
            red = u8(color.current.r);
            green = u8(color.current.g);
            blue = u8(color.current.b);
        }
        if (alpha.frames)
            a = u8(alpha.f_403250());
        if (size_a.frames) {
            size = size_a.f_402dd0();
            size_dirty = 1;
        }
        if (size_b.frames) {
            secondary = size_b.f_402dd0();
            size_dirty = 1;
        }
        if (slide.frames) {
            offset = slide.f_402dd0();
            offset_dirty = 1;
        }
        if (rotate.frames) {
            rotation = rotate.f_4037e0();
            rotate_dirty = 1;
        }
        if (angle.frames) {
            rotation.z = angle.f_403000().value;
            rotate_dirty = 1;
        }
        if (tint.frames) {
            tint.f_403410();
            red2 = u8(tint.current.r);
            green2 = u8(tint.current.g);
            blue2 = u8(tint.current.b);
        }
        if (opacity.frames)
            a2 = u8(opacity.f_403250());
        if (pan.frames)
            u = pan.f_402c30();
        if (tilt.frames)
            v = tilt.f_402c30();
    }
};
static_assert(__builtin_offsetof(Animation, flags) == 0x4bc &&
              __builtin_offsetof(Animation, position) == 0x30);
