namespace Math {
inline void normalize_angle(float &v) {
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
}
float normalized(float v) { normalize_angle(v); return v; }
} // namespace Math
extern "C" {
extern const float anchor_x[3][4], anchor_y[3][4];
extern int view_offsets[4];
}
float wave_sin(float v) { return float(runtime_sin(double(v))); }
float wave_cos(float v) { return float(runtime_cos(double(v))); }
inline void scale_position(Vec &p, float ratio) {
    p.x *= ratio;
    p.y *= ratio;
    p.z *= ratio;
}
inline void rotate_position(Vec &p, float direction) {
    struct Rotation { float sine, cosine; };
    const Rotation basis{wave_sin(direction), wave_cos(direction)};
    const float x = basis.cosine * p.x - basis.sine * p.y;
    const float y = basis.cosine * p.y + basis.sine * p.x;
    p.x = x;
    p.y = y;
}
inline void add_view(Vec &p, const int *origin) {
    p.x += float(origin[0]);
    p.y += float(origin[1]);
}
inline Vec *DrawItem::f_404230(Vec *out) {
    *out = world + pos + offset;
    f_404050(out);
    return out;
}
Vec *DrawItem::f_404050(Vec *p) {
    if (scale == 1 || scale == 3)
        scale_position(*p, text_scale);
    else if (scale == 2 || scale == 4)
        scale_position(*p, text_scale * .5f);
    if (parent && !(flags & 0x100)) {
        if (flags & 2)
            rotate_position(*p, parent->angle.z);
        if (flags & 0x40000) {
            p->x *= parent->stretch.x;
            p->y *= parent->stretch.y;
        }
        Vec v;
        v.x = 0.f;
        v.y = 0.f;
        v.z = 0.f;
        parent->f_404230(&v);
        *p += v;
    } else if (viewport) {
        if (viewport == 1)
            add_view(*p, view_offsets);
        else
            add_view(*p, view_offsets + 2);
    }
    return p;
}

inline Vec *DrawItem::f_404ae0() {
    angles = angle;
    if (parent && !(flags & 0x100)) {
        angles += *parent->f_404ae0();
        angle.x = Math::normalized(angle.x);
        angle.y = Math::normalized(angle.y);
        angle.z = Math::normalized(angle.z);
    }
    return &angles;
}
