void FloatLine::support_402bf0(const float &v) { a = v; }
void FloatLine::support_402c00(const float &v) { last = v; }
void FloatLine::support_402c10(const float &v) { first = v; }
void FloatLine::support_402c20(int m) { method = m; }
float FloatLine::support_402c30() { return next(); }
Pair SizeLine::support_402dd0() { return next(); }
Angle RotationLine::support_403000() { return next(); }
int CountLine::support_403250() { return next(); }
Channels ColorLine::support_403410() { return next(); }
Vec VectorLine::support_4037e0() { return next(); }
Vec Vec::support_403b40(float v) const { return {x * v, y * v, z * v}; }
Angle Angle::support_403c80(float v) const { return Angle(value * v); }
Angle Angle::support_403d00(const Angle &v) const { return Angle(value + v.value); }
__declspec(noinline) float support_403b70(float a, float b) {
    if (a - b > pi)
        return a - (b + pi * 2.f);
    if (b - a > pi)
        return a - (b - pi * 2.f);
    return a - b;
}
extern "C" __declspec(dllexport) float phase_difference(float a, float b) { return support_403b70(a, b); }
extern "C" __declspec(dllexport) void scale_vec(Vec *out, Vec *in, float size) {
    *out = in->support_403b40(size);
}
void Object::support_4bc9a0() {
    if (path.frames) {
        if (!(flags & 4))
            pos = path.support_4037e0();
        else
            offset = path.support_4037e0();
    }
    if (color.frames) {
        color.support_403410();
        red = u8(color.current.r);
        green = u8(color.current.g);
        blue = u8(color.current.b);
    }
    if (alpha.frames)
        alpha_value = u8(alpha.support_403250());
    if (size_a.frames) {
        stretch = size_a.support_402dd0();
        size_dirty = 1;
    }
    if (size_b.frames) {
        secondary = size_b.support_402dd0();
        size_dirty = 1;
    }
    if (slide.frames) {
        pivot = slide.support_402dd0();
        offset_dirty = 1;
    }
    if (rotate.frames) {
        angle = rotate.support_4037e0();
        rotate_dirty = 1;
    }
    if (phase.frames) {
        set_rotation(phase.support_403000().value);
    }
    if (tint.frames) {
        tint.support_403410();
        red2 = u8(tint.current.r);
        green2 = u8(tint.current.g);
        blue2 = u8(tint.current.b);
    }
    if (opacity.frames)
        alpha2 = u8(opacity.support_403250());
    if (pan.frames)
        u = pan.support_402c30();
    if (tilt.frames)
        v = tilt.support_402c30();
}

void CountLine::support_404890(int length,int mode,const int &source,const int &target) { frames=length; method=mode; current=first=source; last=target; time.assign(0); }
