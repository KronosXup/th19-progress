constexpr float pi = 3.1415927410125732f;
__forceinline float wrap(float v) {
    if (v > pi) {
        int i = 0;
        do {
            v -= pi * 2.f;
            if (i++ > 32) {
                break;
            }
        } while (v > pi);
    } else if (v < -pi) {
        int i = 0;
        do {
            v += pi * 2.f;
            if (i++ > 32) {
                break;
            }
        } while (v < -pi);
    }
    return v;
}
float normalize(float v) {
    return wrap(v);
}
float f_404420(float v) {
    return float(runtime_cos(double(v)));
}
float f_404450(float v) {
    return float(runtime_sin(double(v)));
}
float f_405000(float v) {
    return float(runtime_sqrt(double(v)));
}
float f_407490(float y, float x) {
    return float(runtime_atan2(double(y), double(x)));
}
struct Angle {
    float value;
    Angle() = default;
    explicit Angle(float v) : value(wrap(v)) {}
    Angle f_403bc0(const Angle& other) const;
    Angle* f_404530(float v);
    Angle f_4074f0(float v) const;
    Angle* f_407570(float v);
};
Angle Angle::f_403bc0(const Angle& other) const {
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
Angle* Angle::f_404530(float v) {
    value = wrap(v);
    return this;
}
Angle Angle::f_4074f0(float v) const {
    return Angle(value + v);
}
Angle* Angle::f_407570(float v) {
    value = wrap(value + v);
    return this;
}
struct Direction {
    u8 reserved[0x1c];
    Angle direction;
    void f_40fdf0(float angle);
};
void Direction::f_40fdf0(float v) {
    auto* dst = &direction;
    dst->value = wrap(v);
}
