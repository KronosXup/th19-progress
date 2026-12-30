// The first timer and the role-specific persistence test are both part of contact dispatch.
struct OrinAura : AuraOrigin {
    int remaining;
    u8 scale[0x30];
    Handle satellite;
    float remote_radius;
    Site remote;
    __declspec(dllexport) int f_41ca40(const Point *, float);
    __declspec(dllexport) int f_41cb00(const Point *, float, float, float);
};
static_assert(__builtin_offsetof(OrinAura, remaining) == 0xa0 &&
              __builtin_offsetof(OrinAura, remote_radius) == 0xd8 &&
              __builtin_offsetof(OrinAura, remote) == 0xdc);
int OrinAura::f_41ca40(const Point *p, float r) {
    if (remaining) {
        const bool near = inside(*p, remote, remote_radius, r);
        if (near)
            return -2;
    }
    float py = p->y;
    float px = p->x;
    float width = radius * 2.f;
    return f_4d44e0(origin.x, origin.y, width, radius, 0.f, px, py, r);
}
int OrinAura::f_41cb00(const Point *p, float angle, float height, float width) {
    float h = radius;
    float w = h * 2.f;
    float y = origin.y, x = origin.x;
    float py = p->y, px = p->x;
    return f_4d2c30(px, py, width, height, angle, x, y, w, h, 0.f);
}

// Only box_contact and persists are invoked through this interface.
struct AuraRole {
    virtual void release() = 0;
    virtual void start() = 0;
    virtual void advance() = 0;
    virtual void draw() = 0;
    virtual void slot_4() = 0;
    virtual void slot_5() = 0;
    virtual void stop() = 0;
    virtual int point_contact(const Point *, float) = 0;
    virtual int box_contact(const Point *, float, float, float) = 0;
    virtual bool persists() = 0;
};
struct AuraTime {
    int previous, current;
    float fraction;
    unsigned slot, flags;
};
struct AuraController {
    u8 prefix[0x14];
    AuraTime time[4];
    u8 before_center[0x70-0x64];
    Site center;
    u8 before_role[0x8c-0x7c];
    AuraRole *role;
    inline bool active() const { return time[0].current > 0 || (role && role->persists()); }
    __declspec(noinline) int f_4e7870(const Point *p, float angle, float height, float width) {
        if (active())
            return role->box_contact(p, angle, height, width);
        return 0;
    }
};
static_assert(__builtin_offsetof(AuraController, time) == 0x14 &&
              __builtin_offsetof(AuraController, role) == 0x8c);
struct LaserArea {
    Point position;
    u8 to_width[0x18-8];
    float width, height;
    float unused;
    float heading;
};
static_assert(__builtin_offsetof(LaserArea, width) == 0x18 && __builtin_offsetof(LaserArea, heading) == 0x24);
// The infinite beam checks the duration before asking the controller to test
// the segment. If time has run out this can query persistence twice.
extern "C" __declspec(dllexport) int infinite_laser_aura(AuraController *aura, const LaserArea *area) {
    if (!aura->active()) return 0;
    return aura->f_4e7870(&area->position, area->heading, area->height, area->width);
}

bool f_4d18b0(float x, float y, float width, float height, int n, float heading, float cx,
              float cy, float radius, float inner, float direction) {
    if (width / 2.f > absolute_value(cx - x) && height / 2.f > absolute_value(cy - y))
        return true;
    if (f_4d2070(x, y, cx, cy, n, radius, inner, direction))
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
    if (f_4d1e00(corners[0].x, corners[0].y, corners[1].x, corners[1].y, n, cx, cy, radius, inner, direction))
        return true;
    if (f_4d1e00(corners[1].x, corners[1].y, corners[2].x, corners[2].y, n, cx, cy, radius, inner, direction))
        return true;
    if (f_4d1e00(corners[2].x, corners[2].y, corners[3].x, corners[3].y, n, cx, cy, radius, inner, direction))
        return true;
    if (f_4d1e00(corners[3].x, corners[3].y, corners[0].x, corners[0].y, n, cx, cy, radius, inner, direction))
        return true;
    return false;
}


struct PL18Aura {
    u8 prefix[0x18];
    Point origin;
    u8 motion[0xcc - 0x20];
    float first, second;
    float extra, bearing;
    __declspec(dllexport) int f_42e500(const Point *, float, float, float);
};
static_assert(__builtin_offsetof(PL18Aura, first) == 0xcc && __builtin_offsetof(PL18Aura, bearing) == 0xd8);
int PL18Aura::f_42e500(const Point *p, float angle, float height, float width) {
    float direction = bearing;
    float r2 = second, r1 = first;
    float y = origin.y, x = origin.x;
    float py = p->y, px = p->x;
    return f_4d18b0(px, py, width, height, 5, angle, x, y, r1, r2, direction);
}

// Laser segment queries also accept point counts supplied by the caller.
extern "C" __declspec(dllexport) bool laser_star_contact(const LaserArea *beam, const Point *center,
                                                        float first, float second, float turn, int points) {
    return f_4d18b0(beam->position.x, beam->position.y, beam->width, beam->height, points, beam->heading,
                    center->x, center->y, first, second, turn);
}
