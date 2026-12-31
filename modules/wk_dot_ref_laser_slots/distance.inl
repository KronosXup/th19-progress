Angle Angle::distance(const Angle &other) const {
    const float left = value, right = other.value;
    float distance;
    if (left - right > pi) {
        distance = left - (right + pi * 2.f);
    } else if (right - left > pi) {
        distance = left - (right - pi * 2.f);
    } else {
        distance = left - right;
    }
    return Angle(distance);
}

Angle Angle::support_4073d0(float right) const {
    float left = value;
    float d;
    if (left - right > pi)
        d = left - (right + pi * 2.f);
    else if (right - left > pi)
        d = left - (right - pi * 2.f);
    else
        d = left - right;
    return Angle(d);
}
