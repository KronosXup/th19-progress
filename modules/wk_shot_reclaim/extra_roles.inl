
extern "C" const int prices_toutetsu[4] = {100, 90, 90, 80};
struct ToutetsuWave : EXOwner {
    FloatLine radius;
    u8 to_handle[4];
    Handle effect_handle;
    u8 to_boost[4];
    int boost;
    unsigned generated;
    __declspec(dllexport) int f_425520();
};
static_assert(__builtin_offsetof(ToutetsuWave, radius) == 0xd4 &&
              __builtin_offsetof(ToutetsuWave, effect_handle) == 0x108 &&
              __builtin_offsetof(ToutetsuWave, generated) == 0x114);
int ToutetsuWave::f_425520() {
    while (consume_wave(context->role_meter, prices_toutetsu)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1, 128.f);
        params.destination.y = spread_y(rng1, 32.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    Manager *pool = animation;
    Vec &center = origin;
    center = context->player->position;
    if (Object *sprite = pool->lookup(effect_handle))
        sprite->world = center;
    if (age.current >= 0) {
        if (age.current < (boost + 1) * 20) {
            const float distance = radius.f_402c30();
            context->view->erase_at(&center, distance, 0, 99999, 0);
            context->lasers->f_530c60(&center, distance, 0, 1);
            unsigned id;
            unsigned key = *context->actors->create_circle(&id, &center, distance, 0.f, 1, 25);
            drop_sides[(key & 0xf0000) != 0].actors->lookup(key)->flags |= 0x10;
        }
        age++;
        if (age.current > (boost + 1) * 20) {
            Clock &timer = age;
            timer.assign(-1);
            boost = 0;
        }
    }
    f_50d640();
    return 0;
}

// The remote aura position and timer are read by both of Orin's contact tests.
struct RemoteAura {
    u8 prefix[0x68];
    DropSide *context;
    u8 to_duration[0xa0 - 0x6c];
    int remaining;
    FloatLine radius;
    Handle satellite;
    float current_radius;
    Vec center;
};
struct OrinAlert : AlertSource {
    u8 to_aura[0x8c - sizeof(AlertSource)];
    RemoteAura *aura;
};
static_assert(__builtin_offsetof(OrinAlert, aura) == 0x8c &&
              __builtin_offsetof(RemoteAura, satellite) == 0xd4 &&
              __builtin_offsetof(RemoteAura, center) == 0xdc);
int OrinWave::f_41d020() {
    notice.enqueue(30, int((side == 0 ? -100.f : 100.f) * 1000.f / 192.f));
    RemoteAura *aura = static_cast<OrinAlert *>(context->alert)->aura;
    Bank *bank = aura->context->player->bank;
    Handle next;
    create_at_layer(bank, &next, bank->number, {12, -1});
    aura->satellite = next;
    FloatLine &line = aura->radius;
    line.frames = 60;
    line.method = 4;
    line.first = 1.f;
    line.last = 500.f;
    line.current = 1.f;
    reset_clock(line.time);
    aura->center = aura->context->player->position;
    aura->remaining = 60;
    Clock &phase = alternate;
    phase.assign(1);
    return 0;
}

extern "C" const int prices_pl16[4] = {100, 90, 90, 80};
inline const float &field_scale() { return magnification; }
inline void project_point(Vec &dest, const Vec &source, int index) {
    float shift = index == 0 ? -296.f / 2.f - 8.f : 296.f / 2.f + 8.f;
    dest.x = source.x + 320.f + shift;
    dest.y = source.y + 16.f;
    dest.z = 0.f;
    dest.x *= field_scale();
    dest.y *= field_scale();
}
inline Vec between(const Vec &first, const Vec &second, float t) {
    Vec result = first;
    result += (second - first) * t;
    return result;
}
int EXWave::f_42b7d0() {
    while (consume_wave(context->role_meter, prices_pl16)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1, 150.f);
        params.destination.y = 448.f - spread_y(rng1, 260.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 50)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.f_54f990(age.current, age.current, group);
            age++;
            if (age.current > 60) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            const float t = float(age.current) / 60.f;
            Vec first, second;
            project_point(first, context->player->position, side);
            project_point(second, drop_sides[1 - side].player->position, 1 - side);
            Vec position;
            position = between(first, second, t);
            if (Object *sprite = animation->lookup(effect_handle))
                sprite->world = position;
            if (age.current < 50)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.f_54f990(age.current, age.current, group);
            age++;
            if (age.current > 60) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    f_50d640();
    return 0;
}
