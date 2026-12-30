struct OrinAura : Field {
    int remaining;
    FloatLine scale;
    Handle satellite;
    float remote_radius;
    Site remote;
    __declspec(dllexport) int f_41c9c0();
    __declspec(dllexport) int f_41ca40(const Point *, float);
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
    return f_4d44e0(center.x, center.y, width, radius, 0.f, px, py, r);
}

struct ChargeVisualPlayer {
    u8 prefix[0x68c];
    Site position;
    struct FixedSlot {
        int x, y;
        u8 payload[0x120];
    };
    u8 before_slots[0x778 - 0x698];
    FixedSlot primary[10];
    FixedSlot extra[10];
    // Player slots 0..9 and 100..109 live in two adjacent banks.
    inline const FixedSlot &slot(int i) const {
        return i >= 100 ? extra[i - 100] : primary[i];
    }
};
struct ChargeVisualContext {
    int side;
    ChargeVisualPlayer *player;
};
struct ChargeMotion {
    Site pos, base;
    float speed;
    float heading;
    float radius, increment;
    float axis;
    float ratio;
    float phase;
    float drag;
    Site delta;
    unsigned flags;
};
struct ChargeCluster {
    const void *ops;
    Clock age;
    ChargeMotion movement;
    Handle main;
    int side;
    ChargeVisualContext *context;
    FloatLine scale;
    float radius;
    unsigned extra;
    Handle satellites[2];
    Site centers[2];
    __declspec(dllexport) int f_426360();
};
static_assert(sizeof(ChargeMotion) == 72 && __builtin_offsetof(ChargeCluster, age) == 4 &&
              __builtin_offsetof(ChargeCluster, movement) == 0x18 &&
              __builtin_offsetof(ChargeCluster, main) == 0x60 &&
              __builtin_offsetof(ChargeCluster, context) == 0x68 &&
              __builtin_offsetof(ChargeCluster, scale) == 0x6c &&
              __builtin_offsetof(ChargeCluster, radius) == 0x9c &&
              __builtin_offsetof(ChargeCluster, satellites) == 0xa4 &&
              __builtin_offsetof(ChargeCluster, centers) == 0xac);
static inline void set_world(Anm *m, Handle h, const Site &p) {
    if (Object *o = m->lookup(h))
        o->world = p;
}
static inline void set_stretch(Anm *m, Handle h, float x, float y) {
    if (Object *o = m->lookup(h)) {
        o->stretch.x = x;
        o->stretch.y = y;
    }
}
int ChargeCluster::f_426360() {
    radius = scale.advance();
    Anm *manager = animation;
    Site &center = movement.pos;
    center = context->player->position;
    set_world(manager, main, center);
    set_stretch(manager, main, radius, radius);
    for (int i = 0; i < 2; ++i) {
        const auto &p = context->player->slot(i);
        centers[i].x = float(p.x) / 128.f;
        centers[i].y = float(p.y) / 128.f;
        centers[i].z = 0.f;
        set_world(animation, satellites[i], centers[i]);
        const float extent = radius;
        set_stretch(animation, satellites[i], radius, extent);
    }
    age++;
    return 0;
}
static_assert(__builtin_offsetof(Object, world) == 0x614 && __builtin_offsetof(Object, stretch) == 0x54);
int OrinAura::f_41c9c0() {
    if (remaining > 0) {
        float size = scale.advance();
        set_stretch(animation, satellite, size, size);
        Anm *manager = animation;
        float &extent = remote_radius;
        extent = size;
        set_world(manager, satellite, remote);
        --remaining;
    }
    return 0;
}
