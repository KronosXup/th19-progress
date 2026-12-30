__forceinline float absolute(float a) { return a < 0 ? -a : a; }
extern "C" {
double __cdecl runtime_atan2(double, double);
double __cdecl runtime_sqrt(double);
}
__declspec(noinline) float length_root(float x) { return float(runtime_sqrt(double(x))); }
__declspec(noinline) float direction_atan(float y, float x) {
    return float(runtime_atan2(double(y), double(x)));
}
Generation *ProjectileOwner::f_40dd00(Generation *out, int i) {
    out->word = generations.slots[i].value;
    return out;
}
void ProjectileOwner::f_40dd20(int i, unsigned value) { generations.slots[i].value = value; }
float __fastcall Pair::f_40dd40(const Pair &p) const {
    float dy = y;
    float dx = x;
    return dx * p.x + dy * p.y;
}
float __fastcall Pair::f_40dd60(const Pair &p) const { return x * p.y - y * p.x; }
float __fastcall Pair::f_40ddf0() const { return length_root(x * x + y * y); }
float __fastcall Pair::f_40e010(const Pair &p) const { return direction_atan(p.y - y, p.x - x); }
void __fastcall Pair::f_40dd80(const Pair &p) {
    float length = length_root(p.x * p.x + p.y * p.y);
    float magnitude = absolute(length);
    if (magnitude < .01f) {
        *this = p;
        return;
    }
    x = p.x / length;
    y = p.y / length;
}
Vec *Vec::zero() {
    x = 0;
    y = 0;
    z = 0;
    return this;
}
float Vec::f_4073b0() const { return x * x + y * y; }
__declspec(dllexport) int f_4ee950(const Vec *left, const Vec *right, float r) {
    Vec v;
    v.zero();
    v = left->f_403b00(*right);
    return v.f_4073b0() <= r * r;
}
// The owner queries use the same Pair methods as the direct numeric tests.
extern "C" __declspec(dllexport) void directions(const Pair *origin, const Pair *other, Pair *unit,
                                                 float *values) {
    unit->f_40dd80(*other);
    values[0] = origin->f_40dd40(*other);
    values[1] = origin->f_40dd60(*other);
    values[2] = origin->f_40ddf0();
    values[3] = origin->f_40e010(*other);
}
extern "C" __declspec(dllexport) void scalar_root(float *out, const float *in) { *out = length_root(*in); }
extern "C" __declspec(dllexport) void scalar_heading(float *out, const Pair *in) {
    *out = direction_atan(in->y, in->x);
}

extern "C" __declspec(dllexport) void length_batch(float *out, const float *sq, int n) {
    for (int i = 0; i < n; ++i)
        out[i] = length_root(sq[i]);
}

extern "C" __declspec(dllexport) void headings(float *out, const Pair *p, int n) {
    for (int i = 0; i < n; ++i)
        out[i] = direction_atan(p[i].y, p[i].x);
}
