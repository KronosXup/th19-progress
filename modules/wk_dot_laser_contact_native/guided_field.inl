// Two real gameplay owners share the turn and radius mechanics; their origin and hit strength differ.
struct LocalFieldPoint {
    int x,y;
    Vec rotated(float radians) const {
        float sin_angle=float(runtime_sin(double(radians)));
        float cos_angle=float(runtime_cos(double(radians)));
        const float ox=float(x),oy=float(y);
        return {cos_angle*ox-sin_angle*oy,cos_angle*oy+sin_angle*ox,0.f};
    }
};

class BombPL16Inf : public BombBaseInf {
public:
    BombScale scale;
    float extent{};
    Angle steering{};
    float field_radius{};
    int begin(int) override;
    int update() override;
    int retire() override {signal_main();destroy_object();return_bomb_storage(this);return 0;}
    int stop() override {return retire();}
};
static_assert(sizeof(BombPL16Inf)==0x104);
int BombPL16Inf::begin(int seat){
    BombBaseInf::support_4ed4a0(seat);
    notice.enqueue(49,0);
    Handle next;auto *effect=pilot()->bank;
    effect->support_4cb960(&next,effect->number,14,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();effect=pilot()->bank;
    create_at_layer(effect,&next,effect->number,{11,-1});main=next;
    support_4ed3d0(180,320,0);
    const float horizontal=pilot()->horizontal;
    steering.value=Math::wrap(horizontal<-.1f ? -(pi/180.f)*7.f : horizontal>.1f ? (pi/180.f)*7.f : 0.f);
    const int level=side->profile->read_meter();
    const float target=float(level)/2500.f*48.f+144.f;
    // Existing activation contract: publish the duration before the interpolation state.
    set_initial_scale(scale,static_cast<const volatile int&>(duration),24.f,target);
    motion.position=pilot()->position;
    motion.heading=Angle(steering.value).value;
    return 0;
}
int BombPL16Inf::update(){
    pilot()->protection.assign(40);
    motion.tick_frame();age++;
    auto *profile=side->profile;
    profile->meter=charge.support_403250();
    profile->meter=bounds::clamp(profile->meter,0,2500);
    if(age.current>=duration){
        if(age.current==duration){signal_main();make_flash(1,15,6,6,0,103,side_index);stop_channel(49);notice.enqueue(44,0);}
        if(age.current>=duration+10){
            auto *p=side->profile;p->reserve=bounds::clamp(p->reserve,0,2500);p->meter=p->reserve;p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    if(pilot()->horizontal<-.1f)steering.add((-(pi/180.f)*7.f-steering.value)*.1f);
    else if(pilot()->horizontal>.1f)steering.add(((pi/180.f)*7.f-steering.value)*.1f);
    else steering.add(-steering.value*.1f);
    const Vec offset=LocalFieldPoint{0,0}.rotated(steering.value);
    motion.position=pilot()->position;motion.position+=offset;
    motion.heading=Angle(steering.value).value;
    const float size=scale.support_402c30();
    const Handle picture_id=main;
    auto *picture=animation->lookup(picture_id);
    Manager *display=animation;
    if(picture)picture->world=motion.position;
    if(auto *vm=display->lookup(main)){vm->stretch.x=size;vm->stretch.y=30.f;}
    const float angle=steering.value;
    if(auto *vm=display->lookup(main))vm->set_rotation(angle);
    motion.tick_frame();field_radius=size;
    side->view->erase_at(&motion.position,size,0,99999,0);
    side->lasers->support_530c60(&motion.position,field_radius,0,1);
    unsigned id=side->actors->create_circle(&motion.position,field_radius,0.f,1,14).value;
    drop_sides[(id&0xf0000)!=0].actors->lookup(id)->flags|=0x10;
    return 0;
}
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombPL16Inf>(int);

class BombPL17Inf : public BombBaseInf {
public:
    BombScale scale;
    float extent{};
    Angle steering{};
    float field_radius{};
    int begin(int) override;
    int update() override;
    int retire() override {signal_main();destroy_object();return_bomb_storage(this);return 0;}
    int stop() override {return retire();}
};
static_assert(sizeof(BombPL17Inf)==0x104);
int BombPL17Inf::begin(int seat){
    BombBaseInf::support_4ed4a0(seat);
    notice.enqueue(49,0);
    Handle next;auto *effect=pilot()->bank;
    effect->support_4cb960(&next,effect->number,16,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();effect=pilot()->bank;
    create_at_layer(effect,&next,effect->number,{13,-1});main=next;
    support_4ed3d0(260,400,0);
    const float horizontal=pilot()->horizontal;
    steering.value=Math::wrap(horizontal<-.1f ? -(pi/180.f)*7.f : horizontal>.1f ? (pi/180.f)*7.f : 0.f);
    const int level=side->profile->read_meter();
    const float target=float(level)/2500.f*256.f+192.f;
    // Existing activation contract: publish the duration before the interpolation state.
    set_initial_scale(scale,static_cast<const volatile int&>(duration),24.f,target);
    motion.position=pilot()->position;
    motion.heading=Angle(steering.value).value;
    return 0;
}
int BombPL17Inf::update(){
    pilot()->protection.assign(40);
    motion.tick_frame();age++;
    auto *profile=side->profile;
    profile->meter=charge.support_403250();
    profile->meter=bounds::clamp(profile->meter,0,2500);
    if(age.current>=duration){
        if(age.current==duration){signal_main();make_flash(1,15,6,6,0,103,side_index);stop_channel(49);notice.enqueue(44,0);}
        if(age.current>=duration+10){
            auto *p=side->profile;p->reserve=bounds::clamp(p->reserve,0,2500);p->meter=p->reserve;p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    if(pilot()->horizontal<-.1f)steering.add((-(pi/180.f)*7.f-steering.value)*.1f);
    else if(pilot()->horizontal>.1f)steering.add(((pi/180.f)*7.f-steering.value)*.1f);
    else steering.add(-steering.value*.1f);
    const Vec offset=LocalFieldPoint{0,96}.rotated(steering.value);
    motion.position=pilot()->position;motion.position+=offset;
    motion.heading=Angle(steering.value).value;
    const float size=scale.support_402c30();
    const Handle picture_id=main;
    auto *picture=animation->lookup(picture_id);
    Manager *display=animation;
    if(picture)picture->world=motion.position;
    if(auto *vm=display->lookup(main)){vm->stretch.x=size;vm->stretch.y=30.f;}
    const float angle=steering.value;
    if(auto *vm=display->lookup(main))vm->set_rotation(angle);
    motion.tick_frame();field_radius=size;
    side->view->erase_at(&motion.position,size,0,99999,0);
    side->lasers->support_530c60(&motion.position,field_radius,0,1);
    unsigned id=side->actors->create_circle(&motion.position,field_radius,0.f,1,10).value;
    drop_sides[(id&0xf0000)!=0].actors->lookup(id)->flags|=0x10;
    return 0;
}
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombPL17Inf>(int);
