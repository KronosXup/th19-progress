inline float spread_x(Rng &r, float width) {
    float value = float(r.next());
    return (value / (float(r.range) / 2.f - 1.f) - 1.f) * width;
}
inline float spread_y(Rng &r, float height) {
    float value = float(r.next());
    return value / (float(r.range) - 1.f) * height;
}
static_assert(sizeof(RegionRecipe) == 0x78 && __builtin_offsetof(RoleMeter, position) == 0x1d4);
struct EXWave : EXOwner {
    unsigned unknown;
    int group, boost, generated;
    __declspec(dllexport) int f_424000();
    __declspec(dllexport) int f_426ba0();
    __declspec(dllexport) int f_42cb50();
};
static_assert(__builtin_offsetof(EXWave, generated) == 0xe0 && __builtin_offsetof(EXOwner, age) == 0x88);
extern "C" {
int level_index;
}
inline int wave_difficulty() {
    return level_index = bounds::clamp(level_index, 0, 99999);
}
inline int wave_price(const int *table) {
    return table[wave_difficulty()];
}
inline bool consume_wave(RoleMeter *meter, const int *table) {
    if (meter->charge < wave_price(table))
        return false;
    // A full wave still consumes the price. Read the bounded difficulty again.
    meter->charge -= wave_price(table);
    if (meter->count >= meter->cap)
        return false;
    ++meter->count;
    return true;
}

extern "C" const int prices_saki[4] = {100, 90, 90, 80};
int EXWave::f_424000() {
    while (consume_wave(context->role_meter, prices_saki)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1, 128.f);
        params.destination.y = spread_y(rng1, 32.f);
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
            if (age.current < 60)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.f_54f990(age.current, age.current, group);
            age++;
            if (age.current > 70) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    f_50d640();
    return 0;
}
extern "C" const int prices_suika[4] = {100, 90, 90, 80};
int EXWave::f_426ba0() {
    while (consume_wave(context->role_meter, prices_suika)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1, 128.f);
        params.destination.y = spread_y(rng1, 32.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 80)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.f_54f990(age.current, age.current, group);
            age++;
            if (age.current > 90) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 180)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.f_54f990(age.current, age.current, group);
            age++;
            if (age.current > 190) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    f_50d640();
    return 0;
}
extern "C" const int prices_pl17[4] = {100, 90, 90, 80};
int EXWave::f_42cb50() {
    while (consume_wave(context->role_meter, prices_pl17)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1, 140.f);
        params.destination.y = spread_y(rng1, 224.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 100)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.f_54f990(age.current, age.current, group);
            age++;
            if (age.current > 110) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 200)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.f_54f990(age.current, age.current, group);
            age++;
            if (age.current > 210) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    f_50d640();
    return 0;
}
