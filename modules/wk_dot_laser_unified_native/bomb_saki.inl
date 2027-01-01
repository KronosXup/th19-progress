class BombSakiInf : public BombBaseInf {
public:
    BombScale scale, second;
    float extent;
    Angle angle;
    float width, height;
    BombSakiInf(){extent=0;angle.value=0;width=0;height=0;}
    int begin(int seat) override;
    __declspec(dllexport) int update() override;
    int retire() override {signal_main();destroy_object();return_bomb_storage(this);return 0;}
    int stop() override {return retire();}
};
static_assert(sizeof(BombSakiInf)==312);
int BombSakiInf::begin(int seat){
    support_4ed4a0(seat);
    notice.enqueue(49,0);
    Handle id;
    auto* bank=side->player->bank;
    bank->support_4cb960(&id,bank->number,18,&motion.position,0.f,-1,0,nullptr);
    emission=id;
    main.support_4cb3d0();bank=side->player->bank;
    create_at_layer(bank,&id,bank->number,{15,-1});main=id;
    support_4ed3d0(160,280,0);
    float facing;
    if (pilot()->horizontal<-.1f) facing=-(pi/180.f)*7.f;
    else if(pilot()->horizontal>.1f) facing=(pi/180.f)*7.f;
    else facing=0.f;
    angle.value=Math::wrap(facing);
    {
        const int level=side->profile->read_meter();
        const float target=float(level)/2500.f*48.f+144.f;
        scale.start_growing(duration,24.f,target);
    }
    {
        const int level=side->profile->read_meter();
        const float target=float(level)/2500.f*16.f+48.f;
        second.start_growing(duration,24.f,target);
    }
    const Vec& origin=pilot()->position;
    motion.position=origin;
    const Angle initial_heading(angle.value);
    motion.heading=initial_heading.value;
    return 0;
}
int BombSakiInf::update(){
    pilot()->protection.assign(40);
    motion.update();motion.advance();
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



    if(-.1f>pilot()->horizontal)angle.add((-(pi/180.f)*7.f-angle.value)*.1f);
    else if(pilot()->horizontal>.1f)angle.add(((pi/180.f)*7.f-angle.value)*.1f);
    else angle.add(-angle.value*.1f);
    const float theta=angle.value;
    const float sn=float(runtime_sin(double(theta))),cs=float(runtime_cos(double(theta)));
    const Vec offset(0.f*cs-(-64.f*sn),0.f*sn-(64.f*cs),0.f);
    motion.position=pilot()->position;
    motion.position+=offset;
    motion.heading=Math::wrap(angle.value);
    const float horizontal=scale.support_402c30(),vertical=second.support_402c30();
    auto* object=animation->lookup(main);
    auto* mgr=animation;
    if(object)object->world=motion.position;
    if(auto* o=mgr->lookup(main)){o->stretch.x=horizontal;o->stretch.y=30.f;}
    if(auto* o=mgr->lookup(main)){o->secondary.x=vertical;o->secondary.y=30.f;}
    const float facing=angle.value;
    if(auto* o=mgr->lookup(main))o->set_rotation(facing);
    motion.update();motion.advance();
    width=horizontal;height=vertical;
    side->view->erase_ellipse(&motion.position,vertical,horizontal,angle.value,0,99999,0);
    side->lasers->support_530180(&motion.position,height,width,angle.value,0,1);

    const float direction=angle.value;
    const float x_extent=width, y_extent=height;
    unsigned id=side->actors->create_ellipse(&motion.position,y_extent,x_extent,direction,1,10).value;
    drop_sides[(id&0xf0000)!=0].actors->lookup(id)->flags|=0x10;
    return 0;
}
