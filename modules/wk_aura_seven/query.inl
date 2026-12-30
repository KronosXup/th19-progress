// The rotation copies x and y only. Source and destination may refer to the same four vertices.
void rotate_four_points(Vertex *out, const Vertex *source, float angle, int points) {
    float sn = float(runtime_sin(angle));
    float cs = float(runtime_cos(angle));
    int count = points;
    do {
        Point v{cs * source->x - sn * source->y, cs * source->y + sn * source->x};
        out->x = v.x;
        out->y = v.y;
        ++source;
        ++out;
    } while (--count);
}

bool f_4d22d0(float x, float y, float width, float height, int n, float heading, float cx,
              float cy, float radius, float direction) {
    if (width / 2.f > absolute_value(cx - x) && height / 2.f > absolute_value(cy - y))
        return true;
    if (f_4d2a10(x, y, cx, cy, n, radius, direction))
        return true;

    Vertex corners[4];
    corners[0].x = -width / 2.f;
    corners[0].y = -height / 2.f;
    corners[1].x = -width / 2.f;
    corners[1].y = height / 2.f;
    corners[2].x = width / 2.f;
    corners[2].y = height / 2.f;
    corners[3].x = width / 2.f;
    corners[3].y = -height / 2.f;
    if (heading != 0.f)
        rotate_four_points(corners, corners, heading, 4);
    Vertex center{x, y, 0.f};
    corners[0].translate(center);
    corners[1].translate(center);
    corners[2].translate(center);
    corners[3].translate(center);
    if (f_4d27e0(corners[0].x, corners[0].y, corners[1].x, corners[1].y, n, cx, cy, radius, direction))
        return true;
    if (f_4d27e0(corners[1].x, corners[1].y, corners[2].x, corners[2].y, n, cx, cy, radius, direction))
        return true;
    if (f_4d27e0(corners[2].x, corners[2].y, corners[3].x, corners[3].y, n, cx, cy, radius, direction))
        return true;
    if (f_4d27e0(corners[3].x, corners[3].y, corners[0].x, corners[0].y, n, cx, cy, radius, direction))
        return true;
    return false;
}

// Only the numeric fields used by the rectangle queries are described here.
struct AuraOrigin {
    u8 prefix[0x18];
    Point origin;
    u8 local_motion[0x34 - 0x20];
    float heading;
    u8 to_radius[0x9c - 0x38];
    float radius;
};
struct AuraFootprint : AuraOrigin {
    float secondary;
    float bearing;
};
struct PL14Footprint : AuraFootprint {
    float sector;
    __declspec(dllexport) int f_428160(const Point *, float, float, float);
};
struct YachieFootprint : AuraFootprint {
    __declspec(dllexport) int f_4219b0(const Point *, float, float, float);
};
static_assert(__builtin_offsetof(AuraFootprint, bearing) == 0xa4 && sizeof(AuraFootprint) == 0xa8);

int PL14Footprint::f_428160(const Point *point, float heading, float height, float width) {
    float direction = pi / 2.f / 4.f;
    direction += sector;
    direction = wrap(direction);
    float outer = 128.f + radius / 2.f;
    float outer_y = origin.y;
    float outer_x = origin.x;
    float outer_px = point->x;
    float outer_py = point->y;
    if (f_4d22d0(outer_px, outer_py, width, height, 8, heading, outer_x, outer_y, outer, direction)) {
        direction = wrap(pi / 2.f / 4.f + sector);
        float inner = 128.f - radius / 2.f;
        float inner_y = origin.y;
        float inner_x = origin.x;
        float inner_px = point->x;
        float inner_py = point->y;
        if (f_4d22d0(inner_px, inner_py, width, height, 8, heading, inner_x, inner_y, inner, direction))
            return 0;
        return 1;
    }
    return 0;
}

int YachieFootprint::f_4219b0(const Point *point, float heading, float height, float width) {
    float direction = -pi / 2.f;
    direction += bearing;
    direction = wrap(direction);
    float r = radius, cy = origin.y, cx = origin.x;
    float px = point->x, py = point->y;
    return f_4d22d0(px, py, width, height, 6, heading, cx, cy, r, direction);
}

// The same rotation supports separate arrays as well as rotation in place.
__declspec(dllexport) void corners3_once(Vertex *out, const Vertex *source, float angle) {
    rotate_four_points(out, source, angle, 4);
}
