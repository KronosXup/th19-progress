struct EclAngle {
    static inline float wrap(float v) {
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
namespace scalar_math {
struct Bits {
    unsigned lo, hi;
};
inline Bits bits(double a) { return __builtin_bit_cast(Bits, a); }
inline double value(Bits b) { return __builtin_bit_cast(double, b); }
constexpr double pi = 3.1415926535897932384626433832795;
constexpr double halfPi = pi / 2;
constexpr double quarterPi = pi / 4;

static double arc_unit(double ratio) {
    const bool rotate = ratio > 0.4142135623730950488;
    const double t = rotate ? (ratio - 1.) / (ratio + 1.) : ratio;
    const double z = -t * t;
    double series = 1. / 49.;
    for (int i = 47; i > 0; i -= 2)
        series = 1. / i + series * z;
    return (rotate ? quarterPi : 0.) + t * series;
}
static double arc(double y, double x) {
    const bool sy = (bits(y).hi >> 31) != 0, sx = (bits(x).hi >> 31) != 0;
    const double ax = sx ? -x : x, ay = sy ? -y : y;
    if (x != x || y != y)
        return x + y;
    double angle;
    if (ay == 0.)
        angle = 0.;
    else if (ax == ay)
        angle = quarterPi;
    else if (ay > ax)
        angle = halfPi - arc_unit(ax / ay);
    else
        angle = arc_unit(ay / ax);
    if (sx)
        angle = pi - angle;
    return sy ? -angle : angle;
}

} // namespace scalar_math
extern "C" __declspec(noinline) double __cdecl runtime_atan2(double y, double x) {
    return scalar_math::arc(y, x);
}
extern "C" __declspec(noinline) double __cdecl runtime_fabs(double v) {
    auto bits = __builtin_bit_cast(unsigned long long, v);
    bits &= 0x7fffffffffffffffull;
    return __builtin_bit_cast(double, bits);
}
static float motion_direction(float y, float x) { return float(runtime_atan2(double(y), double(x))); }
int Enemy::refresh() {
    if (status_flags & 4)
        return 0;
    status_flags |= 4;
    if (f_509030())
        return -1;
    if (update_animation_selection())
        return -1;
    update_auxiliary_effects();
    if (status_flags & 0x400) {
        for (int i = 0; i < 14; ++i) {
            if (auto *vm = animation->lookup(handles[i])) {
                vm->vector = world.pos;
            }
        }
    } else {
        for (int i = 0; i < 14; ++i) {
            auto &handle = handles[i];
            auto *vm = animation->lookup(handle);
            if (!vm) {
                handle.v = 0;
                continue;
            }
            Vec loc{animation_offsets[i].x + world.pos.x, world.pos.y + animation_offsets[i].y,
                    world.pos.z + animation_offsets[i].z};
            int parent = animation_parents[i];
            if (parent >= 0) {
                if (auto *other = animation->lookup(handles[parent])) {
                    loc.z += other->pos.z;
                    loc.y += other->pos.y;
                    loc.x += other->pos.x;
                } else
                    handles[parent].v = 0;
            }
            vm->vector = {loc.x, loc.y, loc.z};
            const float pi = 3.1415927410125732f;
            switch (vm->attachment_mode) {
            case 1:
                vm->heading = motion_direction(world.delta.y, world.delta.x);
                vm->changed = 1;
                animation_heading = vm->heading;
                break;
            case 2: {
                float a = EclAngle::wrap(motion_direction(world.delta.y, world.delta.x));
                vm->changed = 1;
                if (a >= -pi / 2.f && a <= pi / 2.f) {
                    vm->heading = a;
                    vm->offset_x = float(runtime_fabs(double(vm->offset_x)));
                } else {
                    a = EclAngle::wrap(a + pi);
                    vm->heading = a;
                    vm->offset_x = -float(runtime_fabs(double(vm->offset_x)));
                }
                vm->scale_dirty = 1;
                animation_heading = vm->heading;
                break;
            }
            case 3:
                vm->heading = EclAngle::wrap(motion_direction(world.delta.y, world.delta.x) + pi);
                vm->changed = 1;
                animation_heading = vm->heading;
                break;
            case 4:
                vm->heading = EclAngle::wrap(pi / 2.f + motion_direction(world.delta.y, world.delta.x));
                vm->changed = 1;
                animation_heading = vm->heading;
                break;
            case 5:
                vm->heading = EclAngle::wrap(motion_direction(world.delta.y, world.delta.x) - pi / 2.f);
                vm->changed = 1;
                animation_heading = vm->heading;
                break;
            }
        }
    }
    lifecycle_drops.age++;
    if (start_timer.current > 0)
        start_timer--;
    if (secondary_timer.current > 0)
        secondary_timer--;
    motion_clock++;
    contact_clock++;
    status_flags &= ~0x4000000u;
    return 0;
}
