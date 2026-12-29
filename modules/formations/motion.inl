using Vec = Vec3;
struct Angle {
    float value;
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
    __forceinline void baseline(const Vec &p) {
        pos = p;
        pos.y = 0.f;
    }
    __forceinline void raise_line(const Vec &p) {
        pos = p;
        pos.y -= 160.f;
    }
    Motion *reset() noexcept;
    __forceinline void set(const Vec &p) { pos = p; }
};
static_assert(sizeof(Motion) == 72);
__declspec(noinline) Motion *Motion::reset() noexcept {
    pos.x = 0.f;
    pos.y = 0.f;
    pos.z = 0.f;
    base.x = 0.f;
    base.y = 0.f;
    base.z = 0.f;
    speed = 0.f;
    heading.value = 0.f;
    radius = 0.f;
    increment = 0.f;
    axis.value = 0.f;
    ratio = 0.f;
    phase.value = 0.f;
    drag = 0.f;
    delta.x = 0.f;
    delta.y = 0.f;
    delta.z = 0.f;
    flags = 0;
    return this;
}
