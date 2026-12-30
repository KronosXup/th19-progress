// An active damage area can be tested against a point with a radius or against
// the oriented rectangle of the receiving object. Only the participating fields
// of the area are needed here.
struct DamageArea {
    u8 header[0x14];
    unsigned flags;
    float radius, secondary;
    u8 gap[4];
    float heading;
    u8 to_size[4];
    Point extent, position;
    u8 to_sides[0xbc - 0x3c];
    int sides;
    __declspec(noinline) bool touches(const Point *p, const Point *box, float angle, float size) const;
};
bool DamageArea::touches(const Point *p, const Point *box, float angle, float size) const {
    const unsigned shape = flags & 14;
    if (!shape) {
        if (box)
            return f_4d2c30(position.x, position.y, extent.x, extent.y, heading,
                            p->x, p->y, box->x, box->y, angle);
        return f_4d44e0(position.x, position.y, extent.x, extent.y, heading, p->x, p->y, size);
    }
    if (shape == 2) {
        if (box)
            return f_4d44e0(p->x, p->y, box->x, box->y, angle, position.x, position.y, radius);
        return (position.x - p->x) * (position.x - p->x) +
               (position.y - p->y) * (position.y - p->y) <= (size + radius) * (size + radius);
    }
    if (shape == 4) {
        if (box)
            return f_4d3c50(p->x, p->y, box->x, box->y, angle, position.x, position.y,
                            extent.x, extent.y, heading);
        return f_4d4020(p->x, p->y, size, position.x, position.y, extent.x, extent.y, heading);
    }
    if (shape == 6) {
        if (box)
            return f_4d22d0(p->x, p->y, box->x, box->y, sides, angle, position.x, position.y, radius, heading);
        return f_4d26a0(p->x, p->y, size, position.x, sides, position.y, radius, heading);
    }
    if (shape == 8) {
        if (box)
            return f_4d18b0(p->x, p->y, box->x, box->y, sides, angle, position.x, position.y, radius, secondary, heading);
        return f_4d1cc0(p->x, p->y, size, position.x, sides, position.y, radius, secondary, heading);
    }
    return false;
}
static_assert(__builtin_offsetof(DamageArea, position) == 0x34 && __builtin_offsetof(DamageArea, sides) == 0xbc);
extern "C" __declspec(dllexport) bool damage_area_query(const DamageArea *area, const Point *receiver,
                                                       const Point *dimensions, float angle, float radius) {
    return area->touches(receiver, dimensions, angle, radius);
}
