struct Spirit {
    u8 unused[0x5170];
    u32 flags;
};
__declspec(dllexport) int __stdcall f_408230(Spirit* enemy, int amount) {
    if (enemy->flags & 0x700000) {
        amount = amount * 3 / 2;
    }
    return amount;
}
struct Enemy {
    u8 reserved[0x6858];
    u32 id;
};
struct EnemyManager {
    u8 reserved[0x4b4c];
    List<Enemy> list;
    Enemy* f_40fb70(u32 key);
};
Enemy* EnemyManager::f_40fb70(u32 key) {
    if (key) {
        for (auto* node = list.first(); node; node = list.next()) {
            if (node->item->id == key) {
                list.finish();
                return node->item;
            }
        }
        list.finish();
    }
    return nullptr;
}
struct ChargeBox {
    u8 head[0x18];
    float x, y;
    u8 middle[0x34 - 0x20];
    float angle;
    u8 body[0x9c - 0x38];
    float radius;
    __declspec(dllexport) int f_41e110(const Point*, float);
};
int ChargeBox::f_41e110(const Point* p, float r) {
    const float reach = r;
    const float py = p->y;
    const float px = p->x;
    const float heading = angle;
    const float width = 4.f * radius;
    return f_4d44e0(x, y, width, radius, heading, px, py, reach);
}
struct ChargeOval {
    u8 head[0x18];
    float x, y;
    u8 data[0xcc - 0x20];
    float b, a;
    int unused;
    float angle;
    __declspec(dllexport) int f_423910(const Point*, float);
};
int ChargeOval::f_423910(const Point* p, float r) {
    const float heading = angle;
    const float minor = b;
    const float major = a;
    const float center_y = y;
    return f_4d4020(p->x, p->y, r, x, center_y, major, minor, heading);
}
struct Barrier {
    int state;
    TimeState time;
    int amount;
    int reserved;
    int index;
    Side* side;
    void f_544be0(int id);
};
void Barrier::f_544be0(int id) {
    side = &sides[id];
    index = id;
    auto& n = side->charge->amount;
    n = std::clamp(n, 0, 60000);
    amount = n;
    if (amount) {
        state = 1;
    } else {
        state = 3;
    }
    if (!(time.flags & 1)) {
        time.current = 0;
        time.fraction = 0;
        time.slot = 0;
        time.flags |= 1u;
    }
    time.current = 0;
    time.fraction = float(0);
    time.previous = 0 - 1;
}
struct Streak {
    TimeState time;
    u8 unused[0x3c - 0x14];
    int value, spare, count, peak;
    void f_549780(int delta);
};
void Streak::f_549780(int delta) {
    float elapsed = float(delta);
    if (time.slot >= 1) {
        time.slot = 0;
    }
    float* rate = speed_slots[time.slot];
    time.previous = time.current;
    if (rate) {
        // Preserve the two speed reads used by the lower and upper comparisons.
        float* const& rate_ref = rate;
        float lower_test = *rate, upper_test = *rate_ref;
        if (!(lower_test > 0.99f && upper_test < 1.01f)) {
            elapsed *= *rate;
        }
    }
    time.fraction += elapsed;
    time.current = int(time.fraction);
    if (time.current > 60) {
        if (!(time.flags & 1u)) {
            time.current = 0;
            time.fraction = 0;
            time.slot = 0;
            time.flags |= 1u;
        }
        time.current = 60;
        // Keep the reset and final fractional value as distinct stores.
        static_cast<volatile float&>(time.fraction) = 60.f;
        time.previous = 59;
    }
    ++count;
    value = count;
    if (peak < value) {
        peak = value;
    }
}
struct Option {
    Offset pos;
    u8 gap[0x38];
    Offset alternate;
    u8 rest[0x38];
};
static_assert(sizeof(Option) == 0x80 && __builtin_offsetof(Option, alternate) == 0x40);
struct Avatar {
    u8 first[0x68c];
    Point world;
    float z;
    Offset origin, aim;
    u8 extra[0x2070 - 0x6a8];
    int focused;
    u8 align[0x21ac - 0x2074];
    Option options[5];
    float f_54a0c0(Point* p);
};
float Avatar::f_54a0c0(Point* p) {
    float y = world.y - p->y;
    float x = world.x - p->x;
    if (y == 0 && x == 0) {
        return pi / 2;
    }
    return f_407490(y, x);
}
struct ShotMode {
    u8 skip[0x94];
    int power;
};
struct ShotSource {
    int reserved;
    Avatar* player;
    u8 pad[0x18 - 8];
    ShotMode* mode;
};
struct Shot {
    u8 unused[0x70];
    Offset pos;
    u8 pad[8];
    Offset offsets[2];
    u8 extra[0xf8 - 0x90];
    int scaled, index, unknown;
    u32 flags;
    u8 more[0x124 - 0x108];
    ShotSource* source;
    void f_54a120();
    void f_54a190();
};
void Shot::f_54a120() {
    int focus = source->player->focused;
    flags |= 2;
    if (!focus) {
        source->player->aim = source->player->origin;
    }
    auto* p = source->player;
    auto& aim = p->aim;
    const auto& d = offsets[focus ? 1 : 0];
    pos = Offset{aim.x + d.x, aim.y + d.y};
}
void Shot::f_54a190() {
    auto* s = source;
    if (index != 5) {
        pos = source->player->options[index].pos;
    } else {
        pos = source->player->options[0].alternate;
    }
    int boost = s->mode->power > 0;
    float scale = 1;
    if (!boost) {
        offsets[0] = {pos.x - s->player->origin.x, pos.y - s->player->origin.y};
    } else {
        scale = 1.5f;
    }
    auto& base = s->player->origin;
    auto dy = int(offsets[0].y * scale);
    auto dx = int(offsets[0].x * scale);
    int x = base.x + dx, y = base.y + dy;
    pos = {x, y};
    scaled = boost;
}