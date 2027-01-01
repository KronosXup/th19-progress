class BombMarisaInf : public BombBaseInf {
public:
    BombMarisaInf() { extent=0;}
    BombScale scale;
    float extent;
    int begin(int side) override;
    __declspec(dllexport) int update() override;
    int draw() override { return 1; }
    int retire() override {
        signal_main();
        destroy_object();
        return_bomb_storage(this);
        return 0;
    }
    int stop() override { return stop_emission(); }
};
static_assert(sizeof(BombMarisaInf)==252);
int BombMarisaInf::begin(int which) {
    side_index = which;
    side = &drop_sides[which];
    motion.position=side->player->position;
    motion.position.y = 0.f;
    notice.enqueue(49, 0);
    side->status->expire();
    ++side->focus_gate->enemy_count;
    Handle id;
    side->player->bank->support_4cb960(&id, side->player->bank->number, 23, &motion.position, 0.f, -1, 0, nullptr);
    emission = id;
    main.support_4cb3d0();
    create_at_layer(side->player->bank, &id, side->player->bank->number, {18, -1});
    main = id;
    support_4ed3d0(180, 350, 0);
    int &rate = side->profile->multiplier;
    rate = bounds::clamp(rate, 0, 200);
    duration = duration * rate / 100;
    {
        auto &line = scale;
        line.frames = duration;
        line.method = 4;
        line.first = 1.f;
        int level = side->profile->read_meter();
        line.last = float(level) * 64.f / 4000.f + 16.f;
        reset_clock(line.time);
    }
    reset_clock(age);
    return 0;
}

int BombMarisaInf::update() {
    age++;
    auto *profile = side->profile;
    profile->meter = charge.support_403250();
    profile->meter = bounds::clamp(profile->meter,0,2500);
    if (age.current>=duration) {
        if (age.current==duration) {
            animation->support_4cb830(emission,1);
            animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);
            notice.enqueue(44,0);
        }
        if (age.current>=duration+10) {
            auto *p=side->profile;
            p->reserve=bounds::clamp(p->reserve,0,2500);
            p->meter=p->reserve;
            p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    pilot()->protection.assign(40);
    float value = scale.support_402c30();
    Manager *const manager=animation;
    if (auto *o=manager->lookup(main)) {
        o->stretch.x=value;
        o->stretch.y=1.f;
    }
    if (auto *o=manager->lookup(main)) o->world=motion.position;
    extent=value;
    Vec size;
    Vec origin=motion.position;
    size.z=0.f;
    origin.y=224.f;
    size.x=value*2.f;
    size.y=448.f;
    {
        side->view->erase_rect(&origin,&size,0.f,0,0);
        side->lasers->rectangle(&origin,&size,0.f,0,1);
        unsigned token;
        unsigned id = *side->actors->rectangle(&token,&origin,size.x,size.y,0.f,1,20);
        drop_sides[(id&0xf0000)!=0].actors->lookup(id)->flags|=0x10;
    }
    return 0;
}
