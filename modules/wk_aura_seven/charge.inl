// The three operations are consecutive slots in the supplied dispatch tables.
// Keep point and box queries distinct; the strict test uses a sum of squared radii.
struct Site {
    float x, y, z;
};
inline bool inside(const Site &l, const Point &h, float radius, float r) {
    const float rad = radius;
    const float y = l.y;
    const float x = l.x;
    float dy = y - h.y;
    float dx = x - h.x;
    float range = rad + r;
    return dx * dx + dy * dy <= range * range;
}
inline bool inside(const Point &l, const Site &h, float radius, float r) {
    const float y = l.y;
    const float x = l.x;
    const float rad = radius;
    float dy = y - h.y;
    float dx = x - h.x;
    float range = rad + r;
    return dx * dx + dy * dy <= range * range;
}
struct Field {
    u8 prefix[0x18];
    Site center;
    u8 offset[0x60 - 0x24];
    Handle main;
    u8 body[0x9c - 0x64];
    float radius;
    __declspec(dllexport) int f_416f10(const Point *p, float r) {
        float dy = p->y - center.y;
        float dx = p->x - center.x;
        return dx * dx + dy * dy < radius * radius + r * r;
    }
    __declspec(dllexport) int f_417a10(const Point *p, float r) {
        return float(runtime_abs(double(p->x - center.x))) < radius;
    }
    __declspec(dllexport) int f_418690(const Point *p, float r) { return inside(center, *p, radius, r); }
    // Ran tests the vertical lobe first. Only a miss needs the horizontal query.
    __declspec(dllexport) int f_419550(const Point *p, float r) {
        float reach1 = r;
        float py1 = p->y;
        float px1 = p->x;
        if (!f_4d44e0(center.x, center.y, radius, radius * 7.f, 0.f, px1, py1, reach1)) {
            float reach2 = r;
            float py2 = p->y;
            float px2 = p->x;
            float width2 = radius * 7.f;
            if (!f_4d44e0(center.x, center.y, width2, radius, 0.f, px2, py2, reach2))
                return 0;
            return 1;
        }
        return 1;
    }
    __declspec(dllexport) int rect(const Point *p, float heading, float height, float width) {
        return f_4d44e0(p->x, p->y, width, height, heading, center.x, center.y, radius);
    }
};
template <int N> struct Cluster : Field {
    unsigned extra[N];
    Handle left, right;
    Site first, second;
    __forceinline int finish() {
        main.retire();
        left.retire();
        right.retire();
        return 0;
    }
    __forceinline int intersects(const Point *p, float r) {
        return inside(center, *p, radius, r) || inside(first, *p, radius, r) ||
               inside(second, *p, radius, r);
    }
    __forceinline int boxes(const Point *p, float heading, float height, float width) {
        {
            float reach = radius, py = center.y, px = center.x;
            if (f_4d44e0(p->x, p->y, width, height, heading, px, py, reach))
                goto contact;
        }
        {
            float y = p->y;
            float cx = first.x;
            float cy = first.y;
            float reach = radius;
            if (f_4d44e0(p->x, y, width, height, heading, cx, cy, reach))
                goto contact;
        }
        {
            float y = p->y;
            float cx = second.x;
            float cy = second.y;
            float reach = radius;
            if (f_4d44e0(p->x, y, width, height, heading, cx, cy, reach))
                goto contact;
        }
        return 0;
    contact:
        return 1;
    }
};
struct Central : Cluster<1> {
    __declspec(dllexport) int f_4266d0() { return finish(); }
    __declspec(dllexport) int f_4264d0(const Point *p, float r) { return intersects(p, r); }
    __declspec(dllexport) int f_4265b0(const Point *p, float heading, float h, float w) {
        return boxes(p, heading, h, w);
    }
};
struct Offset : Cluster<2> {
    __declspec(dllexport) int f_41fdc0() { return finish(); }
    __declspec(dllexport) int f_42a1b0(const Point *p, float r) { return intersects(p, r); }
    __declspec(dllexport) int f_42a290(const Point *p, float heading, float h, float w) {
        return boxes(p, heading, h, w);
    }
};
struct Outer : Offset {
    Site third;
    __declspec(dllexport) int f_41fce0(const Point *p, float r) {
        return inside(*p, first, radius, r) || inside(*p, second, radius, r) ||
               inside(*p, third, radius, r);
    }
};
static_assert(sizeof(Field) == 0xa0 && __builtin_offsetof(Central, first) == 0xac &&
              __builtin_offsetof(Offset, first) == 0xb0);

__declspec(dllexport) void cos_once(float *result, const float *in) { result[0] = wave_cos(in[0]); }
__declspec(dllexport) void sin_once(float *result, const float *in) { result[0] = wave_sin(in[0]); }
