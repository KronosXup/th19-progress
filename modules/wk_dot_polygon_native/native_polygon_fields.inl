
class BombYachieInf:public BombBaseInf {
public:
    BombScale scale;
    float radius{};
    Angle angle{};
    
    int begin(int seat) override;
    int update() override;
    int retire() override {signal_main();destroy_object();return_bomb_storage(this);return 0;}
    int stop() override {return retire();}
};
static_assert(sizeof(BombYachieInf)==256);
int BombYachieInf::begin(int seat){
    support_4ed4a0(seat);
    notice.enqueue(49,0);
    Handle next;auto *bank=pilot()->bank;
    bank->support_4cb960(&next,bank->number,17,&motion.position,0.f,-1,0,nullptr);
    emission=next;main.support_4cb3d0();bank=pilot()->bank;
    create_at_layer(bank,&next,bank->number,{14,-1});main=next;
    support_4ed3d0(140,280,0);
    angle.value=Math::wrap(-pi/2.f);
    const int level=side->profile->read_meter();
    const float target=float(level)/2500.f*16.f+160.f;
    set_initial_scale(scale,static_cast<const volatile int&>(duration),24.f,target);
    motion.position=pilot()->position;motion.heading=Angle(angle.value).value;
    return 0;
}
int BombYachieInf::update() {
    Clock& protection=pilot()->protection;
    float& elapsed=protection.writable_fraction();
    protection.current=40;elapsed=40.f;protection.previous=39;
    motion.tick_frame();
    age++;
    auto *m=side->profile;
    m->meter=charge.support_403250();
    m->meter=bounds::clamp(m->meter,0,2500);
    if(age.current>=duration) {
        if(age.current==duration) {
            animation->support_4cb830(emission,1);animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);notice.enqueue(44,0);
        }
        if(age.current>=duration+10) {
            auto *finish=side->profile;
            finish->reserve=bounds::clamp(finish->reserve,0,2500);
            finish->meter=finish->reserve;
            finish->meter=bounds::clamp(finish->meter,0,2500);
            return 1;
        }
        return 0;
    }
    motion.position.y-=.1f;
    if(auto *o=animation->lookup(emission))o->world=pilot()->position;
    const float r=scale.support_402c30();
    const Handle frame_picture=main;
    if(auto *o=animation->lookup(frame_picture)){o->stretch.x=r;o->stretch.y=r;}
    if(auto *o=animation->lookup(main))o->world=motion.position;
    const float orientation=angle.value;
    if(auto *o=animation->lookup(main)){o->angle.z=orientation;o->rotate_dirty=1;}
    radius=r;
    side->view->erase_sector(&motion.position,r,angle.value,6,0,99999,0);
    side->lasers->support_530320(&motion.position,r,angle.value,6,0,1);
    unsigned token;
    auto created=side->actors->create_sector(&motion.position,r,angle.value,6,1,20).value;
    drop_sides[(created&0xf0000)!=0].actors->lookup(created)->flags|=0x10;
    return 0;
}
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombYachieInf>(int);


static inline void follow_pilot(Motion &movement,const Vec &position,const Angle &bearing){
    movement.position=position;
    movement.heading=Angle(bearing.value).value;
}
class BombPL14Inf:public BombBaseInf {
public:
    BombScale scale;
    float radius{};
    Angle angle{};
    float field_radius{};
    int begin(int seat) override;
    int update() override;
    int retire() override {signal_main();destroy_object();return_bomb_storage(this);return 0;}
    int stop() override {return retire();}
};
static_assert(sizeof(BombPL14Inf)==260);
int BombPL14Inf::begin(int seat){
    support_4ed4a0(seat);
    notice.enqueue(49,0);
    Handle next;auto *bank=pilot()->bank;
    bank->support_4cb960(&next,bank->number,14,&motion.position,0.f,-1,0,nullptr);
    emission=next;main.support_4cb3d0();bank=pilot()->bank;
    create_at_layer(bank,&next,bank->number,{11,-1});main=next;
    support_4ed3d0(180,330,0);
    const float x=pilot()->horizontal;angle.value=Math::wrap(x<-.1f?-(pi/180.f)*7.f:x>.1f?(pi/180.f)*7.f:0.f);
    const int level=side->profile->read_meter();
    const float target=float(level)/2500.f*48.f+320.f;
    set_initial_scale(scale,static_cast<const volatile int&>(duration),24.f,target);
    motion.position=pilot()->position;motion.heading=Angle(angle.value).value;
    return 0;
}
int BombPL14Inf::update() {
    Clock& protection=pilot()->protection;
    float& elapsed=protection.writable_fraction();
    protection.current=40;elapsed=40.f;protection.previous=39;
    motion.tick_frame();age++;
    auto *m=side->profile;m->meter=charge.support_403250();
    m->meter=bounds::clamp(m->meter,0,2500);
    if(age.current>=duration) {
        if(age.current==duration) {
            signal_main();
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);notice.enqueue(44,0);
        }
        if(age.current>=duration+10) {
            auto *finish=side->profile;finish->reserve=bounds::clamp(finish->reserve,0,2500);
            finish->meter=finish->reserve;
            finish->meter=bounds::clamp(finish->meter,0,2500);
            return 1;
        }
        return 0;
    }
    angle.add(pi/180.f);
    follow_pilot(motion,pilot()->position,angle);
    float r=scale.support_402c30();
    const Handle picture_id=main;
    auto* picture=animation->lookup(picture_id);
    auto* manager=animation;
    if(picture)picture->world=motion.position;
    if(auto *o=manager->lookup(main)){o->stretch.x=r;o->stretch.y=30.f;}
    const float orientation=angle.value;
    if(auto *o=manager->lookup(main)){o->set_rotation(orientation);}
    motion.tick_frame();
    field_radius=r;
    side->view->erase_sector(&motion.position,r,angle.value,8,0,99999,0);
    side->lasers->support_530320(&motion.position,field_radius,angle.value,8,0,1);
    auto created=side->actors->create_sector(&motion.position,field_radius,angle.value,8,1,10).value;
    drop_sides[(created&0xf0000)!=0].actors->lookup(created)->flags|=0x10;
    return 0;
}
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombPL14Inf>(int);
