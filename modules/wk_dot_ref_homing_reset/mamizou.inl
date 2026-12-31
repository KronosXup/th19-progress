
extern "C" const int prices_mamizou[4] = {80, 70, 70, 60};
struct MamizouWave : ExtraAttackCharaBaseInf {
    u8 to_group[0x10c - 0xd4];
    int group;
    u8 to_counter[8];
    unsigned generated;
    __declspec(dllexport) int support_4204f0();
};
static_assert(__builtin_offsetof(MamizouWave, generated) == 0x118);
int MamizouWave::support_4204f0() {
    while (consume_wave(context->role_meter, prices_mamizou)) {
        ExSpawnArgs params;
        params.prepare_choice();
        params.side = side;
        params.source = context->role_meter->position;
        switch (rng1.choose<3>()) {
        case 0:
            params.destination.x = (rng1.choose<2>() == 0 ? -296.f : 296.f) / 2.f;
            params.destination.y = drop_sides[1 - side].player->position.y - unit_vertical(rng1) * 128.f;
            params.mark = 0;
            break;
        case 1:
            params.destination.x = (rng1.choose<2>() == 0 ? -296.f : 296.f) / 2.f;
            params.destination.y = unit_vertical(rng1) * 128.f + 128.f;
            params.mark = 1;
            break;
        case 2:
            params.destination.x = (296.f / 2.f) * unit_vertical(rng1);
            params.destination.y = 0.f;
            params.mark = 2;
            break;
        }
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (age.current < 50)
            static_cast<ShootingPlayer *>(context->player)->shots.support_54f990(age.current, 0, group);
        age++;
        if (age.current > 60) {
            Clock &timer = age;
            timer.assign(-1);
        }
    }
    ExtraAttackCharaBaseInf::support_50d640();
    return 0;
}
