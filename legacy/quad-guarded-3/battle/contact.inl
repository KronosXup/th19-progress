// Object coordinates are world-space. A positive local y axis points down.
__forceinline float square(float v) {
    return v * v;
}
__forceinline Point rotate_xy(float dx, float dy, float angle) {
    float sine = f_404450(angle), cosine = f_404420(angle);
    return Point{dx * cosine - dy * sine, dx * sine + dy * cosine};
}
// Use the x87 pair to retain extended precision through both products.
// clang-format off
#define WRITE_POLAR(target, phase_value, horizontal, vertical) \
    __asm mov eax, target \
    __asm fld phase_value \
    __asm fsincos \
    __asm fmul horizontal \
    __asm fstp dword ptr [eax] \
    __asm fmul vertical \
    __asm fstp dword ptr [eax+4]
// clang-format on
__forceinline void polar(Vec* dst, float radians, float xsize, float ysize) {
    WRITE_POLAR(dst, radians, xsize, ysize)
}
__forceinline void polar(Vec* dst, float radians, float magnitude) {
    WRITE_POLAR(dst, radians, magnitude, magnitude)
}
void f_4d50d0(Vec* dst, const Vec* src, float angle) {
    float sn = float(runtime_sin(angle));
    float cs = float(runtime_cos(angle));
    int count = 4;
    do {
        Point v{cs * src->x - sn * src->y, cs * src->y + sn * src->x};
        dst->x = v.x;
        dst->y = v.y;
        ++src;
        ++dst;
    } while (--count);
}
void f_4d5170(Vec* dst, const Vec* src, float angle) {
    float sn = float(runtime_sin(angle));
    float cs = float(runtime_cos(angle));
    Point q{cs * src->x, cs * src->y};
    float sy = sn * src->y;
    float sx = sn * src->x;
    q.x -= sy;
    q.y += sx;
    dst->y = q.y;
    dst->x = q.x;
}
void f_4d5200(Point* dst, const Point* src, float angle) {
    float sn = float(runtime_sin(angle));
    float cs = float(runtime_cos(angle));
    Point q{cs * src->x, cs * src->y};
    float sy = sn * src->y;
    float sx = sn * src->x;
    q.x -= sy;
    q.y += sx;
    dst->y = q.y;
    dst->x = q.x;
}
void f_4d5290(Point *dst, const Point *src, float angle, unsigned n = 4) {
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
__forceinline int f_4d3880(float* slope, float* intercept, float x, float y, float ex, float ey) {
    if (magnitude(ex - x) < 0.01f) {
        *slope = 0;
        *intercept = x;
        return 1;
    }
    *slope = (ey - y) / (ex - x);
    *intercept = y - (ey - y) * x / (ex - x);
    return 0;
}
bool f_4d3ae0(float x1, float y1, float x2, float y2, float x3, float y3, float x4, float y4) {
    float a = (x1 - x2) * (y3 - y1) + (y1 - y2) * (x1 - x3);
    float b = (x1 - x2) * (y4 - y1) + (y1 - y2) * (x1 - x4);
    if (a * b > 0.f) {
        return false;
    }
    if (a == 0 && b == 0) {
        if (x2 < x1) {
            std::swap(x2, x1);
            std::swap(y2, y1);
        }
        if (x4 < x3) {
            std::swap(x4, x3);
            std::swap(y4, y3);
        }
        return x1 <= x4 && y1 <= y4 && x3 <= x2 && y3 <= y2;
    }
    float c = (x3 - x4) * (y1 - y3) + (y3 - y4) * (x3 - x1);
    float d = (x3 - x4) * (y2 - y3) + (y3 - y4) * (x3 - x2);
    if (c * d > 0.f) {
        return false;
    }
    return true;
}
int f_4d38f0(float* ox, float* oy, float x1, float y1, float x2, float y2, float x3, float y3,
             float x4, float y4) {
    if (!f_4d3ae0(x1, y1, x2, y2, x3, y3, x4, y4)) {
        return 0;
    }
    float a, b, c, d;
    int v1 = f_4d3880(&a, &b, x1, y1, x2, y2);
    int v2 = f_4d3880(&c, &d, x3, y3, x4, y4);
    if (!v1) {
        if (!v2) {
            *ox = (d - b) / (a - c);
            *oy = (d - b) * a / (a - c) + b;
        } else {
            *ox = x3;
            *oy = a * x3 + b;
        }
    } else if (!v2) {
        *ox = x1;
        *oy = c * x1 + d;
    } else if (magnitude(x1 - x3) < 0.001f) {
        *ox = x1;
        *oy = y1;
    } else {
        return 0;
    }
    return 1;
}
__forceinline Point rotate_xy(Point offset, float angle) {
    float X = offset.x, Y = offset.y;
    float sn = f_404450(angle);
    float cs = f_404420(angle);
    return {X * cs - Y * sn, Y * cs + X * sn};
}
__forceinline bool f_4d4420(float px, float py, float x, float y, float a, float b, float angle) {
    Point p = rotate_xy({px - x, py - y}, -angle);
    return (p.y * p.y) / (b * b) + (p.x * p.x) / (a * a) <= 1;
}
bool f_4d3c50(float x, float y, float w, float h, float heading, float cx, float cy, float a,
              float b, float angle) {
    float ellipse = a > b ? a : b;
    float extent = w > h ? w : h;
    Vec sample{};
    Point center = rotate_xy(x - cx, y - cy, -angle);
    const float tilt = wrap(heading - angle);
    Point size = rotate_xy(w, h, tilt);
    if (extent > ellipse) {
        int count = int(a + b) / 4;
        if (count < 8) {
            count = 8;
        }
        for (int i = 0; i < count; i++) {
            polar(&sample, heading, a, b);
            heading += pi * 2 / count;
            if (magnitude(sample.x - center.x) < size.x / 2 &&
                magnitude(sample.y - center.y) < size.y / 2) {
                return true;
            }
        }
    } else {
        int count = int(extent / 8);
        if (count < 3) {
            count = 3;
        }
        float dy = -size.y / 2;
        for (int i = 0; i < count; i++) {
            float dx = -size.x / 2;
            for (int j = 0; j < count; j++) {
                if (f_4d4420(center.x + dx, center.y + dy, 0, 0, a, b, 0)) {
                    return true;
                }
                dx += size.x / (count - 1);
            }
            dy += size.y / (count - 1);
        }
    }
    return false;
}
bool f_4d4020(float px, float py, float r, float x, float y, float a, float b, float angle) {
    float larger = a > b ? a : b;
    float smaller = b > a ? a : b;
    if (r < smaller && f_4d4420(px, py, x, y, a - r, b - r, angle)) {
        return true;
    }
    Point p = rotate_xy(px - x, py - y, -angle);
    if (r > larger && square(p.x) + square(p.y) <= square(r - larger)) {
        return true;
    }
    if (r < 1 || larger < 1) {
        return false;
    }
    Vec sample{};
    float theta = -pi;
    if (r > larger) {
        int count = int(a + b) / 4;
        if (count < 8) {
            count = 8;
        }
        for (int i = 0; i < count; i++) {
            polar(&sample, theta, a, b);
            theta += pi * 2 / count;
            if (square(p.x - sample.x) + square(p.y - sample.y) <= r * r) {
                return true;
            }
        }
    } else {
        int count = int(r / 4);
        if (count < 8) {
            count = 8;
        }
        for (int i = 0; i < count; i++) {
            polar(&sample, theta, r);
            theta += pi * 2 / count;
            if (f_4d4420(p.x + sample.x, p.y + sample.y, 0, 0, a, b, 0)) {
                return true;
            }
        }
    }
    return false;
}
bool f_4d44e0(float x, float y, float w, float h, float heading, float px, float py, float r) {
    px -= x;
    py -= y;
    Point p = rotate_xy(px, py, -heading);
    if (magnitude(p.x) <= w / 2 + r && magnitude(p.y) <= h / 2) {
        return true;
    }
    if (magnitude(p.x) <= w / 2 && magnitude(p.y) <= h / 2 + r) {
        return true;
    }
    if (square(p.x - w / 2) + square(p.y - h / 2) < square(r)) {
        return true;
    }
    if (square(p.x + w / 2) + square(p.y - h / 2) < square(r)) {
        return true;
    }
    if (square(p.x - w / 2) + square(p.y + h / 2) < square(r)) {
        return true;
    }
    return square(p.x + w / 2) + square(p.y + h / 2) < square(r);
}
__forceinline float axis_length(float value) {
    return value < 0.f ? -value : value;
}
__forceinline Point turn_offset(const Point& delta, float angle) {
    float x = delta.x, y = delta.y;
    float sine = f_404450(angle);
    float cosine = f_404420(angle);
    return {x * cosine - y * sine, y * cosine + x * sine};
}
bool f_4d4910(float x, float y, float w, float h, float heading, float px, float py) {
    Point relative{px - x, py - y};
    if (heading != 0.0f) {
        relative = turn_offset(relative, -heading);
    }
    return axis_length(relative.x) <= w / 2 && axis_length(relative.y) <= h / 2;
}
struct Corners {
    Point points[4];
    __forceinline Corners() {
        int remaining = 4;
        auto *p = points;
        do {
            p->x = 0;
            p->y = 0;
            ++p;
        } while (--remaining);
    }
};
bool f_4d46d0(float x, float y, float w, float h, float heading, Point *points) {
    Corners values;
    Point *local = values.points;
    for (int i = 0; i < 4; ++i) {
        local[i].x = points[i].x - x;
        local[i].y = points[i].y - y;
    }
    if (heading != 0)
        f_4d5290(local, local, -heading);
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
        if (f_4d46d0(box[0], box[1], box[2], box[3], box[4], vertices + i * 4))
            return true;
    }
    return false;
}
