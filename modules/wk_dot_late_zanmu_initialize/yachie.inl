
extern "C" const int prices_yachie[4] = {100, 90, 90, 80};
class EXYachieInf : public EXOwner {
public:
    EXYachieInf() {}
    Handle primary{},other{};FieldWidth width;int group=10,boost=0,state=0;unsigned generated=0;int limit=100;FlightClock remaining;Handle secondary{};
    int initialize(int n)override {EXOwner::initialize(n);left_id=0;right_id=1;std::array<int,4> points={10,14,16,20};auto *meter=context->role_meter;meter->configure_count(points[score.level_value()],240);return 0;}
    int set_target(const Vec *p)override;int begin_spell()override;bool special()const override{return remaining.current>0;}
    int generate(ExSpawnArgs *input)override;int retire_children()override;
    __declspec(dllexport) int advance_wave()override;
};
static_assert(sizeof(EXYachieInf)==0x138 && __builtin_offsetof(EXYachieInf,generated)==0x118);
int EXYachieInf::advance_wave(){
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
int EXYachieInf::set_target(const Vec *) {
    if (!boost) {
        origin=context->player->position;
        start_attack_clock(age);
        Handle h;
        Bank *bank=context->player->bank;
        bank->support_4cb960(&h,bank->number,8,&origin,0.f,-1,0,nullptr);
        secondary=h;
        auto *gauge=context->profile;
        float power=float(gauge->read_bonus());
        width.frames=10;width.method=4;width.first=width.current=1.f;width.last=power*48.f/100.f;
        start(width.time);
        float pan=side!=0?100.f:-100.f;
        notice.enqueue(41,int(pan*1000.f/192.f));
    }
    return 0;
}
int EXYachieInf::begin_spell() {
    boost=1;
    origin=context->player->position;
    start_attack_clock(age);
    Handle h;
    Bank *bank=context->player->bank;
    bank->support_4cb960(&h,bank->number,10,&origin,0.f,-1,0,nullptr);
    primary=h;
    width.frames=60;
    width.method=4;
    width.first=1.f;
    width.last=128.f;
    width.current=1.f;
    start(width.time);
    float pan=side!=0?100.f:-100.f;
    notice.enqueue(41,int(pan*1000.f/192.f));
    return 0;
}
