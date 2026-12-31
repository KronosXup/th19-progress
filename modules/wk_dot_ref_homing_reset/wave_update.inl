#include <algorithm>
inline float spread_x(Rng &r, float width) {
    float value = float(r.next());
    return (value / (float(r.range) / 2.f - 1.f) - 1.f) * width;
}
inline float spread_y(Rng &r, float height) {
    float value = float(r.next());
    return value / (float(r.range) - 1.f) * height;
}
static_assert(sizeof(RegionRecipe) == 0x78 && __builtin_offsetof(RoleMeter, position) == 0x1d4);
struct EXWave : ExtraAttackCharaBaseInf {
    Handle effect_handle;
    int group, boost, generated;
    __declspec(dllexport) int support_42b7d0();
    __declspec(dllexport) int support_424000();
    __declspec(dllexport) int support_426ba0();
    __declspec(dllexport) int support_42cb50();
    __declspec(dllexport) int support_42a3b0();
};
static_assert(__builtin_offsetof(EXWave, generated) == 0xe0 && __builtin_offsetof(ExtraAttackCharaBaseInf, age) == 0x88);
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
int EXWave::support_424000() {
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
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 60) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 60)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 70) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    ExtraAttackCharaBaseInf::support_50d640();
    return 0;
}
extern "C" const int prices_suika[4] = {100, 90, 90, 80};
int EXWave::support_426ba0() {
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
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 90) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 180)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 190) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    ExtraAttackCharaBaseInf::support_50d640();
    return 0;
}
extern "C" const int prices_pl17[4] = {100, 90, 90, 80};
int EXWave::support_42cb50() {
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
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 110) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 200)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 210) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    ExtraAttackCharaBaseInf::support_50d640();
    return 0;
}

inline float unit_spread(Rng &r) {
    float value = float(r.next());
    return value / (float(r.range) / 2.f - 1.f) - 1.f;
}
extern "C" const int prices_orin[4] = {100, 90, 90, 80};
struct OrinWave : ExtraAttackCharaBaseInf {
    unsigned unknown;
    int group;
    u8 phase_fields[8];
    int generated;
    u8 timer_prefix[4];
    Clock alternate;
    __declspec(dllexport) int support_41d020();
    __declspec(dllexport) int support_41d1b0();
};
static_assert(__builtin_offsetof(OrinWave, group) == 0xd8 &&
              __builtin_offsetof(OrinWave, generated) == 0xe4 &&
              __builtin_offsetof(OrinWave, alternate) == 0xec);
int OrinWave::support_41d1b0() {
    while (consume_wave(context->role_meter, prices_orin)) {
        ExSpawnArgs params;
        params.prepare_trajectory();
        params.mode = 0;
        params.mark = 0;
        params.override_tangents = 0;
        params.settled = 0;
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = (296.f - 32.f) * unit_spread(rng1) / 2.f;
        params.destination.y = spread_y(rng1, 160.f);
        params.variant = 1;
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!alternate.current) {
            if (age.current < 10)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, 0, group);
            age++;
            if (age.current > 10) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 10)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, 0, group + 1);
            age++;
            if (age.current > 10) {
                Clock &timer = age;
                timer.assign(-1);
                Clock &phase = alternate;
                phase.assign(0);
            }
        }
    }
    ExtraAttackCharaBaseInf::support_50d640();
    return 0;
}

inline float unit_vertical(Rng &r) {
    const float draw = float(r.next());
    return draw / (float(r.range) - 1.f);
}
extern "C" const int prices_pl15[4] = {100, 90, 90, 80};
int EXWave::support_42a3b0() {
    while (consume_wave(context->role_meter, prices_pl15)) {
        ExSpawnArgs params;
        params.prepare_aimed_wave();
        params.side = side;
        params.source = context->role_meter->position;
        const ActorPlayer *other = drop_sides[1 - side].player;
        const float ox = spread_x(rng1, 128.f);
        const float oy = -unit_vertical(rng1) * 128.f;
        params.destination = Vec{ox, oy, 0.f} + other->position;
        params.destination.x = std::clamp(params.destination.x, -150.f, 150.f);
        params.destination.y = std::clamp(params.destination.y, 0.f, 448.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 10)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 15) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 60)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 70) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    ExtraAttackCharaBaseInf::support_50d640();
    return 0;
}
