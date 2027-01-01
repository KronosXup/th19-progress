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
