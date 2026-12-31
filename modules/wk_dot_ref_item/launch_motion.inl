Angle *Angle::assign(float v) {
    value = wrap(v);
    return this;
}
Angle Angle::added(float v) const {
    return Angle(value + v);
}
Angle *Angle::increment(float v) {
    value = wrap(value + v);
    return this;
}
void Motion::set_heading(float v) {
    auto *dst = &heading;
    dst->value = wrap(v);
}

// Current floating-point service uses the same scalar trig calls as the ring effect.
// No claim of byte equivalence to x87 sincos in the original advance routine.
void Motion::advance() {
    if (flags & 32)
        return;
    switch (flags & 15) {
    case 0: {
        float distance = speed * game_speed.rate;
        ring_polar(&delta, heading.value, distance);
        if (drag > 0) {
            Vec loss{drag * delta.x, drag * delta.y, drag * delta.z};
            delta.x -= loss.x;
            delta.y -= loss.y;
            delta.z -= loss.z;
        }
        if (flags & 16)
            heading.assign(heading.value + step(increment));
        break;
    }
    case 2:
    case 3:
        radius += step(increment);
        heading.assign(heading.value + step(speed));
        break;
    case 4:
        phase.increment(step(increment));
        ring_polar(&delta, axis.value, speed * game_speed.rate);
        delta.z = 0;
        break;
    }
}
