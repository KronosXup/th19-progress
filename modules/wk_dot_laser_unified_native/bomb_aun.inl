class BombAunInf : public BombBaseInf {
public:
    BombAunInf() {
          width=0; height=0; angle=0;
    }
    BombScale scale, second;
    float width, height, angle;
    int begin(int who) override;
    __declspec(dllexport) int update() override;
    int draw() override {return 1;}
    int retire() override {
        signal_main(); destroy_object(); return_bomb_storage(this); return 0;
    }
    int stop() override {return stop_emission();}
};
static_assert(sizeof(BombAunInf)==308);
int BombAunInf::begin(int which) {
    auto &index=side_index;
    auto &context=side;
    index=which;
    context=drop_sides+index;
    motion.position=side->player->position;
    notice.enqueue(49,0);
    side->status->expire();
    ++side->focus_gate->enemy_count;
    Handle next;
    auto *effect=side->player->bank;
    effect->support_4cb960(&next,effect->number,15,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();
    auto *source=side->player->bank;
    create_at_layer(source,&next,source->number,{12,-1});
    main=next;
    support_4ed3d0(120,300,0);
    const float rotation=-pi/2.f;
    int &rate=side->profile->multiplier;
    rate=bounds::clamp(rate,0,200);
    angle=rotation;
    duration=duration*rate/100;
    {
        auto &line=scale;
        line.frames=duration;
        line.method=1;
        line.first=1.f;
        int level=side->profile->read_meter();
        int bonus=side->profile->read_bonus();
        line.last=float(bonus)*(float(level)*100.f/4000.f+128.f)/100.f;
        reset_clock(line.time);
    }
    {
        auto &line=second;
        line.frames=duration;
        line.method=1;
        line.first=1.f;
        int level=side->profile->read_meter();
        int bonus=side->profile->read_bonus();
        line.last=float(bonus)*(float(level)*400.f/4000.f+128.f)/100.f;
        reset_clock(line.time);
    }
    reset_clock(age);
    return 0;
}
int BombAunInf::update() {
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

    auto& protection=pilot()->protection;
    if (!(protection.flags&1)) {
        protection.current=0;
        protection.fraction=0.f;
        protection.flags|=1;
        protection.slot=0;
    }
    auto* effects=animation;
    protection.current=40;
    protection.fraction=40.f;
    protection.previous=39;
    if(auto* o=effects->lookup(emission)) o->world=side->player->position;
    float horizontal=scale.support_402c30();
    float vertical=second.support_402c30();
    auto* manager=animation;
    if(auto* o=manager->lookup(main)) {o->stretch.x=horizontal; o->stretch.y=30.f;}
    if(auto* o=manager->lookup(main)) {o->secondary.x=vertical; o->secondary.y=30.f;}
    motion.position=side->player->position;
    if(auto* o=manager->lookup(main)) o->world=motion.position;
    const float upright=-pi/2.f;
    if(auto* o=manager->lookup(main))o->set_rotation(upright);
    width=horizontal; height=vertical;
    side->view->erase_ellipse(&motion.position,vertical,horizontal,angle,0,99999,0);
    side->lasers->support_530180(&motion.position,height,width,angle,0,1);
    unsigned id=side->actors->create_ellipse(&motion.position,height,width,angle,1,10).value;
    drop_sides[(id&0xf0000)!=0].actors->lookup(id)->flags|=0x10;
    return 0;
}
