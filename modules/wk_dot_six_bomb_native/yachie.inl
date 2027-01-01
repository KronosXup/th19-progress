
extern "C" const int prices_yachie[4] = {100, 90, 90, 80};
struct YachieWave : EXOwner {
    Handle effects[2];
    FloatLine width;
    int group, boost, unknown;
    unsigned generated;
    __declspec(dllexport) int support_4222d0();
};
static_assert(__builtin_offsetof(YachieWave,width)==0xdc &&
              __builtin_offsetof(YachieWave,boost)==0x110 &&
              __builtin_offsetof(YachieWave,generated)==0x118);
int YachieWave::support_4222d0() {
    while (consume_wave(context->role_meter, prices_yachie)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1,128.f);
        params.destination.y = spread_y(rng1,128.f) + 128.f;
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 40) {
                const float radius = width.support_402c30();
                context->view->erase_sector(&origin,radius,0.f,6,0,99999,0);
                context->lasers->support_530320(&origin,radius,0.f,6,0,1);
                unsigned token;
                unsigned key=*context->actors->create_sector(&token,&origin,radius,0.f,6,1,1);
                drop_sides[(key&0xf0000)!=0].actors->lookup(key)->flags|=0x10;
            }
            age++;
            if (age.current > 40) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 110) {
                const float radius = width.support_402c30();
                context->view->erase_sector(&origin,radius,0.f,6,0,99999,0);
                context->lasers->support_530320(&origin,radius,0.f,6,0,1);
                unsigned token;
                unsigned key=*context->actors->create_sector(&token,&origin,radius,0.f,6,1,1);
                drop_sides[(key&0xf0000)!=0].actors->lookup(key)->flags|=0x10;
            }
            age++;
            if (age.current > 110) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    support_50d640();
    return 0;
}
