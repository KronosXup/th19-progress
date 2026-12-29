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
    Motion* reset() noexcept;
    void f_4d49e0();
    void f_4d4a00();
    void f_4d4dc0();
    __forceinline float step(float value) const {
        float s = value * speed_rate;
        return s - s * drag;
    }
};
static_assert(sizeof(Motion) == 72 && __builtin_offsetof(Motion, delta) == 0x38);
void Motion::f_4d49e0() {
    if ((flags & 15) == 4) {
        base = pos;
    }
    f_4d4a00();
}
__forceinline Vec add(Vec a, Vec b) {
    return {a.x + b.x, a.y + b.y, a.z + b.z};
}
void Motion::f_4d4a00() {
    if (flags & 32) {
        return;
    }
    Vec v{};
    switch (flags & 15) {
    case 0:
        v = delta;
        pos.x += v.x;
        pos.y += v.y;
        pos.z += v.z;
        break;
    case 2:
        polar(&v, heading.value, radius);
        pos = add(delta, v);
        break;
    case 3: {
        float angle = normalize(heading.f_403bc0(axis).value);
        polar(&v, angle, radius);
        v.x *= ratio;
        Point p = rotate_xy(v.x, v.y, axis.value);
        v.x = p.x;
        v.y = p.y;
        pos = add(delta, v);
        break;
    }
    case 4: {
        Vec last = pos;
        Vec wave{};
        base = add(base, delta);
        float angle = normalize(axis.f_4074f0(pi / 2).value);
        float distance = float(runtime_sin(double(phase.value))) * radius * speed_rate;
        polar(&wave, angle, distance);
        pos = add(base, wave);
        Vec diff = {pos.x - last.x, pos.y - last.y, pos.z - last.z};
        heading.f_404530(f_407490(diff.y, diff.x));
        break;
    }
    }
    pos.x = float(runtime_floor(double(pos.x * 100))) / 100;
    pos.y = float(runtime_floor(double(pos.y * 100))) / 100;
}
void Motion::f_4d4dc0() {
    if (flags & 32) {
        return;
    }
    switch (flags & 15) {
    case 0: {
        float distance = speed * speed_rate;
        polar(&delta, heading.value, distance);
        if (drag > 0) {
            auto* v = &delta;
            float coef = drag;
            Vec loss = {coef * v->x, coef * v->y, coef * v->z};
            v->x -= loss.x;
            v->y -= loss.y;
            v->z -= loss.z;
        }
        if (flags & 16) {
            heading.f_404530(heading.value + step(increment));
        }
        break;
    }
    case 2:
    case 3:
        radius += step(increment);
        heading.f_404530(heading.value + step(speed));
        break;
    case 4: {
        phase.f_407570(step(increment));
        float distance = speed * speed_rate;
        polar(&delta, axis.value, distance);
        delta.z = 0;
        break;
    }
    }
}

// Reset all 72 bytes, including both vectors, before a region is linked into the live list.
__declspec(noinline) Motion* Motion::reset() noexcept {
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
