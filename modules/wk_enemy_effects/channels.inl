void FloatLine::f_402bf0(const float &v) { a = v; }
void FloatLine::f_402c00(const float &v) { last = v; }
void FloatLine::f_402c10(const float &v) { first = v; }
void FloatLine::f_402c20(int m) { method = m; }
float FloatLine::f_402c30() { return next(); }
Pair SizeLine::f_402dd0() { return next(); }
Angle RotationLine::f_403000() { return next(); }
int CountLine::f_403250() { return next(); }
Channels ColorLine::f_403410() { return next(); }
Vec VectorLine::f_4037e0() { return next(); }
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
void Object::f_4bc9a0() {
    if (path.frames) {
        if (!(flags & 4))
            pos = path.f_4037e0();
        else
            offset = path.f_4037e0();
    }
    if (color.frames) {
        color.f_403410();
        red = u8(color.current.r);
        green = u8(color.current.g);
        blue = u8(color.current.b);
    }
    if (alpha.frames)
        alpha_value = u8(alpha.f_403250());
    if (size_a.frames) {
        stretch = size_a.f_402dd0();
        size_dirty = 1;
    }
    if (size_b.frames) {
        secondary = size_b.f_402dd0();
        size_dirty = 1;
    }
    if (slide.frames) {
        pivot = slide.f_402dd0();
        offset_dirty = 1;
    }
    if (rotate.frames) {
        angle = rotate.f_4037e0();
        rotate_dirty = 1;
    }
    if (phase.frames) {
        angle.z = phase.f_403000().value;
        rotate_dirty = 1;
    }
    if (tint.frames) {
        tint.f_403410();
        red2 = u8(tint.current.r);
        green2 = u8(tint.current.g);
        blue2 = u8(tint.current.b);
    }
    if (opacity.frames)
        alpha2 = u8(opacity.f_403250());
    if (pan.frames)
        u = pan.f_402c30();
    if (tilt.frames)
        v = tilt.f_402c30();
}
