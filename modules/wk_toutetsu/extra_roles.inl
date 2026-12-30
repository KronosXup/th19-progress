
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
