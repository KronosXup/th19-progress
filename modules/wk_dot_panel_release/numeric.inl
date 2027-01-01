namespace Math {
inline float wrap(float v) {
    float const pi = 3.1415927410125732f;
    float const two = 2.0f;
    if (v > pi) {
        int i = 0;
        do {
            v -= pi * two;
            if (i++ > 32)
                break;
        } while (v > pi);
    } else if (v < -pi) {
        int i = 0;
        do {
            v += pi * two;
            if (i++ > 32)
                break;
        } while (v < -pi);
    }
    return v;
}
__declspec(noinline) float normalized(float v) { return wrap(v); }
} // namespace Math
__declspec(noinline) float support_404320(float a, float b) { return Math::wrap(a + b); }
float Object::support_404990() { return angle.z; }
Bank *Manager::support_4049a0(int n) { return resources[n]; }
Bank *Object::support_4049c0() { return animation->resources[file]; }
Vec *Object::support_404ae0() {
    combined = angle;
    if (parent && !(flags & 0x100)) {
        combined += *parent->support_404ae0();
        angle.x = Math::normalized(angle.x);
        angle.y = Math::normalized(angle.y);
        angle.z = Math::normalized(angle.z);
    }
    return &combined;
}
void Object::support_4d0b30(int id) {
    layer = id;
    if (id >= 3 && id <= 19)
        viewport = 1;
    else if (id >= 20 && id <= 23)
        viewport = 2;
    else
        viewport = 0;
    if (((id >= 20 && id <= 36) || (id >= 43 && id <= 51)) && !(flags & 0x80000))
        scale = 1;
}
int Bank::support_4c1c20(Object *o, int n) {
    if (!count)
        return -1;
    o->index = n;
    const Entry &entry = entries[n];
    o->x0 = o->x0_copy = entry.x0;
    o->x1 = o->x1_copy = entry.x1;
    o->y0 = o->y0_copy = entry.y0;
    o->y1 = o->y1_copy = entry.y1;
    o->width = entry.w;
    o->height = entry.h;
    o->base = identity;
    o->scaled = identity;
    o->base.m[0][0] = o->width / 256.f;
    o->base.m[1][1] = o->height / 256.f;
    o->scaled.m[0][0] = o->width / entry.width * entry.scale_u;
    o->scaled.m[1][1] = o->height / entry.height * entry.scale_v;
    o->rendered = o->base;
    return 0;
}
extern "C" __declspec(dllexport) float lookup_float(Object *o, float value) { return o->support_4c1760(value); }
extern "C" __declspec(dllexport) float current_angle(Object *o) { return o->support_404990(); }
extern "C" __declspec(dllexport) float combine_angles(float a, float b) { return support_404320(a, b); }

Bank *SecondaryResources::support_404980() const { return defaultBank; }
