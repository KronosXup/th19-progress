void turn_corners(Point *dst, const Point *src, float angle, unsigned n = 4) {
    float sn = float(runtime_sin(angle));
    float cs = float(runtime_cos(angle));
    if (!n)
        return;
    do {
        float rx = cs * src->x - sn * src->y;
        float ry = cs * src->y + sn * src->x;
        dst->x = rx;
        dst->y = ry;
        ++dst;
        ++src;
    } while (--n);
}
inline float axis_length(float value) { return value < 0.f ? -value : value; }
struct Corners {
    Point points[4];
    inline Corners() {
        int remaining = 4;
        auto *p = points;
        do {
            p->x = 0;
            p->y = 0;
            ++p;
        } while (--remaining);
    }
};
bool any_corner(float x, float y, float w, float h, float heading, Point *points) {
    Corners values;
    Point *local = values.points;
    for (int i = 0; i < 4; ++i) {
        local[i].x = points[i].x - x;
        local[i].y = points[i].y - y;
    }
    if (heading != 0)
        turn_corners(local, local, -heading);
    if (axis_length(local[0].x) <= w / 2 && axis_length(local[0].y) <= h / 2)
        return true;
    if (axis_length(local[1].x) <= w / 2 && axis_length(local[1].y) <= h / 2)
        return true;
    if (axis_length(local[2].x) <= w / 2 && axis_length(local[2].y) <= h / 2)
        return true;
    if (axis_length(local[3].x) <= w / 2 && axis_length(local[3].y) <= h / 2)
        return true;
    return false;
}

// Test client of the batch interface. All inputs are already in world coordinates.
__declspec(dllexport) bool any_corner_in_box(Point *vertices, const float *box, int groups) {
    for (int i = 0; i < groups; ++i) {
        if (any_corner(box[0], box[1], box[2], box[3], box[4], vertices + i * 4))
            return true;
    }
    return false;
}
__declspec(dllexport) void corners2_once(Point *result, const Point *in, float theta) {
    turn_corners(result, in, theta);
}
__declspec(dllexport) void corners2_batch(Point *result, const Point *in, float theta, int count) {
    for (int i = 0; i < count; i++) {
        turn_corners(result + i * 4, in + i * 4, theta);
    }
}

struct EdgeIndices {
    int first, second;
};
extern "C" const EdgeIndices box_order[4];

inline void rectangle_outline(Point *p, float w, float h, float direction) {
    p[0] = {-w / 2.f, -h / 2.f};
    p[1] = {-w / 2.f, h / 2.f};
    p[2] = {w / 2.f, h / 2.f};
    p[3] = {w / 2.f, -h / 2.f};
    if (direction != 0.f)
        turn_corners(p, p, direction);
}

bool f_4d2c30(float x, float y, float w, float h, float heading, float px, float py, float pw, float ph,
              float angle) {
    Corners left, right;
    float distance = float(runtime_sqrt(double(square(x - px) + square(y - py))));
    float first = float(runtime_sqrt(double(square(w / 2.f) + square(h / 2.f))));
    float second = float(runtime_sqrt(double(square(pw / 2.f) + square(ph / 2.f))));
    if (distance >= first + second)
        return false;

    rectangle_outline(left.points, w, h, heading);
    rectangle_outline(right.points, pw, ph, angle);
    for (int i = 0; i != 4; ++i) {
        left.points[i].x += x;
        left.points[i].y += y;
        right.points[i].x += px;
        right.points[i].y += py;
    }
    if (any_corner(x, y, w, h, heading, right.points))
        return true;
    if (any_corner(px, py, pw, ph, angle, left.points))
        return true;
    for (const auto &u : box_order) {
        for (const auto &v : box_order) {
            const auto &a = left.points[u.first];
            const auto &b = left.points[u.second];
            const auto &c = right.points[v.first];
            const auto &d = right.points[v.second];
            if (intersects(a.x, a.y, b.x, b.y, c.x, c.y, d.x, d.y))
                return true;
        }
    }
    return false;
}
