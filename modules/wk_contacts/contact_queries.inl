struct MamizouAura : AuraFootprint {
    __declspec(dllexport) int f_41e180(const Point *, float, float, float);
};
int MamizouAura::f_41e180(const Point *p, float heading, float height, float width) {
    float a = this->heading, h = radius;
    float w = h * 4.f;
    float cy = origin.y, cx = origin.x;
    float px = p->x, py = p->y;
    return f_4d2c30(px, py, width, height, heading, cx, cy, w, h, a);
}
struct MarisaAura : AuraFootprint {
    __declspec(dllexport) int f_417a60(const Point *, float, float, float);
};
int MarisaAura::f_417a60(const Point *p, float heading, float height, float width) {
    float w = radius * 2.f;
    float cx = origin.x;
    float ph = height, py = p->y, px = p->x, dir = heading, pw = width;
    return f_4d2c30(px, py, pw, ph, dir, cx, 224.f, w, 448.f, 0.f);
}
struct RanAura : AuraFootprint {
    __declspec(dllexport) int f_419620(const Point *, float, float, float);
};
int RanAura::f_419620(const Point *p, float heading, float height, float width) {
    float dir1 = heading;
    float h1 = radius * 7.f, w1 = radius;
    float y1 = origin.y, x1 = origin.x;
    float py1 = p->y, px1 = p->x;
    if (!f_4d2c30(px1, py1, width, height, dir1, x1, y1, w1, h1, 0.f)) {
        float h = radius;
        float w = radius * 7.f;
        float y = origin.y;
        float x = origin.x;
        if (!f_4d2c30(p->x, p->y, width, height, heading, x, y, w, h, 0.f))
            return 0;
        return 1;
    }
    return 1;
}

struct EllipsePosition {
    u8 prefix[0x18];
    Point origin;
    u8 axis_motion[0xcc - 0x20];
    float axis_h, axis_w;
};
struct AunContact : EllipsePosition {
    __declspec(dllexport) int f_41a830(const Point *, float);
    __declspec(dllexport) int f_41a8a0(const Point *, float, float, float);
};
struct SakiAura : EllipsePosition {
    float other;
    float bearing;
    __declspec(dllexport) int f_423970(const Point *, float, float, float);
};
static_assert(sizeof(EllipsePosition) == 0xd4 && sizeof(SakiAura) == 0xdc);
int AunContact::f_41a830(const Point *p, float r) {
    float ang = -epi / 2.f;
    float b = axis_h;
    float a = axis_w;
    float y = origin.y;
    return f_4d4020(p->x, p->y, r, origin.x, y, a, b, ang);
}
int AunContact::f_41a8a0(const Point *p, float heading, float height, float width) {
    float ang = -epi / 2.f, b = axis_h, a = axis_w;
    float y = origin.y, x = origin.x;
    float px = p->x, py = p->y;
    return f_4d3c50(px, py, width, height, heading, x, y, a, b, ang);
}
int SakiAura::f_423970(const Point *p, float heading, float height, float width) {
    float ang = bearing, b = axis_h, a = axis_w;
    float y = origin.y, x = origin.x;
    float py = p->y, px = p->x;
    return f_4d3c50(px, py, width, height, heading, x, y, a, b, ang);
}
