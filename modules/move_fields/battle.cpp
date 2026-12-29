#include "state.h"
struct Angle {
    float value;
    Angle() = default;
    explicit Angle(float raw) : value(wrap(raw)) {}
    static __forceinline float wrap(float v) {
        const float pi = 3.1415927410125732f;
        if (v > pi) {
            int n = 0;
            do {
                v -= pi * 2.f;
                if (n++ > 32)
                    break;
            } while (v > pi);
        } else if (v < -pi) {
            int n = 0;
            do {
                v += pi * 2.f;
                if (n++ > 32)
                    break;
            } while (v < -pi);
        }
        return v;
    }
};
struct Motion {
    Vec pos, base;
    float speed;
    Angle heading;
    float radius, increment;
    Angle axis;
    float ratio;
    Angle phase;
    float drag;
    Vec delta;
    unsigned flags;
    __declspec(noinline) float f_40fc50() const { return axis.value; }
    __declspec(noinline) float f_40fc60() const { return ratio; }
    __declspec(dllexport) void f_40fc70() { flags = (flags & ~15u) | 3; }
    __declspec(noinline) void f_40fc80(float value) { ratio = value; }
    __declspec(noinline) void f_40fc90(float value) { axis.value = Angle::wrap(Angle::wrap(value)); }
    __declspec(noinline) void f_40fd50(float value) { delta.y = value; }
    __declspec(noinline) void f_40fd60(float value) { delta.x = value; }
    __declspec(noinline) float f_40fd70() const { return radius; }
    __declspec(noinline) float f_40fd80() const { return increment; }
    __declspec(dllexport) void f_40fd90() { flags = (flags & ~15u) | 2; }
    __declspec(noinline) void f_40fda0(float value) { increment = value; }
    __declspec(noinline) void f_40fdb0(float value) { radius = value; }
    __declspec(dllexport) int f_40fdc0() const { return (flags & 15) == 2; }
    __declspec(noinline) float f_40fdd0() const { return speed; }
    __declspec(dllexport) Angle *f_40fde0() { return &heading; }
    __declspec(noinline) float f_40fe60() const { return pos.y; }
    __declspec(noinline) void f_40fe80(float value) { pos.y = value; }
    __declspec(noinline) void f_40fe90(float value) { pos.x = value; }
    __declspec(dllexport) void f_40fea0() { flags &= ~15u; }
    __declspec(dllexport) void f_40feb0(const Vec &step) { delta = step; }
    __declspec(noinline) void f_40fed0(float value) { speed = value; }
};
static_assert(sizeof(Motion) == 72 && __builtin_offsetof(Motion, flags) == 68);
struct Actor {
    unsigned char prefix[0x48];
    Motion world, absolute, relative;
    unsigned char more[0x5008 - 0x120];
    unsigned char state[0x5170 - 0x5008];
    unsigned flags;
    unsigned rest[3];
    int id;
    __declspec(dllexport) unsigned char *f_40fb10() { return state; }
    __declspec(dllexport) bool f_40fe70() const { return (flags & 8) != 0; }
};
static_assert(__builtin_offsetof(Actor, state) == 0x5008);
struct Binding {
    unsigned reserved, value;
    __declspec(dllexport) unsigned f_40fb20() const { return value; }
};
// Typed public integration calls. Their bytes and addresses are not measured.
extern "C" {
__declspec(dllexport) void edit_orbit(Motion *m, float radius, float increment, float ratio, float angle) {
    m->f_40fdb0(radius);
    m->f_40fda0(increment);
    m->f_40fc80(ratio);
    m->f_40fc90(angle);
}
__declspec(dllexport) void edit_linear(Motion *m, const Vec *p, const Vec *delta, float speed) {
    m->f_40fe90(p->x);
    m->f_40fe80(p->y);
    m->f_40fd60(delta->x);
    m->f_40fd50(delta->y);
    m->f_40fed0(speed);
}
__declspec(dllexport) void read_orbit(const Motion *m, float *out) {
    out[0] = m->f_40fc50();
    out[1] = m->f_40fc60();
    out[2] = m->f_40fd70();
    out[3] = m->f_40fd80();
    out[4] = m->f_40fdd0();
    out[5] = m->f_40fe60();
}
__declspec(dllexport) void submit_track(Actor *a, int slot, float v, unsigned type) {
    scene->f_40fb30(a->id, slot, v, type);
}
}

void Scene::f_40fb30(int side, int slot, float value, unsigned code) {
    this->sides[side].data[slot].value = value;
    this->sides[side].data[slot].code = code;
}
