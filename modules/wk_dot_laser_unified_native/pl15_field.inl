// Three field pictures turn about the pilot, and each center clears and marks its own circle.
class BombPL15Inf : public BombBaseInf {
public:
    BombScale scale;
    float extent{};
    Angle steering{};
    float field_radius{};
    Handle companions[2]{};
    Vec centers[2]{};
    int begin(int) override;
    int update() override;
    int retire() override;
    int stop() override { return retire(); }
private:
    void add_picture(Handle &picture) {
        picture.support_4cb3d0();
        auto* effect=pilot()->bank;Handle next;
        create_at_layer(effect,&next,effect->number,{12,-1});picture=next;
    }
    static Vec rotate(float x,float y,float angle) {
        const float sine=float(runtime_sin(double(angle)));
        const float cosine=float(runtime_cos(double(angle)));
        return {x*cosine-y*sine,x*sine-(-y*cosine),0.f};
    }
    void update_picture(const Handle& picture,const Vec& point,float radius) {
        if(auto *vm=animation->lookup(picture))vm->world=point;
        if(auto *vm=animation->lookup(picture)){vm->stretch.x=radius;vm->stretch.y=30.f;}
    }
    void clear_projectiles(const Vec& point) {
        side->view->erase_at(&point,field_radius,0,99999,0);
        side->lasers->support_530c60(&point,field_radius,0,1);
    }
    void mark_contact(const Vec& point) {
        unsigned key=create_region(side->actors,point,field_radius);
        drop_sides[(key&0xf0000)!=0].actors->lookup(key)->flags|=0x10;
    }
};
static_assert(sizeof(BombPL15Inf)==0x124);
int BombPL15Inf::begin(int seat){
    BombBaseInf::support_4ed4a0(seat);
    notice.enqueue(49,0);
    Handle next;auto *effect=pilot()->bank;
    effect->support_4cb960(&next,effect->number,15,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    add_picture(main);add_picture(companions[0]);add_picture(companions[1]);
    support_4ed3d0(120,340,0);
    const float horizontal=pilot()->horizontal;
    steering.value=Math::wrap(horizontal<-.1f ? -(pi/180.f)*7.f : horizontal>.1f ? (pi/180.f)*7.f : 0.f);
    const int level=side->profile->read_meter();
    const float target=float(level)/2500.f*48.f+128.f;
    // Existing activation contract: publish the duration before the interpolation state.
    set_initial_scale(scale,static_cast<const volatile int&>(duration),24.f,target);
    motion.position=pilot()->position;
    motion.heading=Angle(steering.value).value;
    return 0;
}
int BombPL15Inf::update(){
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
    const Vec nose=rotate(0.f,-128.f,steering.value);
    motion.position=pilot()->position;motion.position+=nose;
    motion.heading=Angle(steering.value).value;
    centers[0]=rotate(96.f,-40.f,steering.value)+pilot()->position;
    centers[1]=rotate(-96.f,-40.f,steering.value)+pilot()->position;
    const float size=scale.support_402c30();
    update_picture(main,motion.position,size);
    update_picture(companions[0],centers[0],size);update_picture(companions[1],centers[1],size);
    field_radius=size;
    clear_projectiles(motion.position);mark_contact(motion.position);
    clear_projectiles(centers[0]);mark_contact(centers[0]);
    clear_projectiles(centers[1]);mark_contact(centers[1]);
    return 0;
}
int BombPL15Inf::retire(){
    signal_main();animation->support_4cb830(companions[0],1);animation->support_4cb830(companions[1],1);
    destroy_object();return_bomb_storage(this);return 0;
}
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombPL15Inf>(int);
