class BombReimuInf : public AreaBomb {
public:
    int draw() override { return 1; }
    __declspec(dllexport) int update() override;
    __declspec(dllexport) int begin(int seat) override;
    __declspec(dllexport) int retire() override;
    int stop() override { return stop_emission(); }
    FloatLine scale,second;
    float extent;

};
static_assert(sizeof(BombReimuInf)==300);
int BombReimuInf::begin(int which) {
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
    effect->support_4cb960(&next,effect->number,19,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();
    auto *source=side->player->bank;
    create_at_layer(source,&next,source->number,{16,-1});
    main=next;
    support_4ed3d0(120,250,0);
    int &rate=side->profile->multiplier;
    rate=bounds::clamp(rate,0,200);
    duration=duration*rate/100;
    {
        auto &line=scale;
        line.frames=duration;
        line.method=4;
        line.first=1.f;
        int level=side->profile->read_meter();
        line.last=float(level)*224.f/4000.f+128.f;
        reset_clock(line.time);
    }
    motion.position=side->player->position;
    {
        auto &line=second;
        line.frames=duration;
        line.method=4;
        line.first=1.f;
        int level=side->profile->read_meter();
        line.last=float(level)*32.f/4000.f+16.f;
        reset_clock(line.time);
    }
    reset_clock(age);
    return 0;
}
class BombSeiranInf : public AreaBomb {
public:
    __declspec(dllexport) int update() override;
    __declspec(dllexport) int begin(int seat) override;
    __declspec(dllexport) int retire() override;
    int stop() override { return stop_emission(); }
    FloatLine scale,second;
    float extent;

};
static_assert(sizeof(BombSeiranInf)==300);
int BombSeiranInf::begin(int which) {
    auto &index=side_index;
    auto &context=side;
    index=which;
    context=drop_sides+index;
    motion.position=side->player->position;
    motion.position.y-=160.f;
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
    int &rate=side->profile->multiplier;
    rate=bounds::clamp(rate,0,200);
    duration=duration*rate/100;
    {
        auto &line=scale;
        line.frames=duration;
        line.method=4;
        line.first=1.f;
        int level=side->profile->read_meter();
        line.last=float(level)*80.f/4000.f+80.f;
        reset_clock(line.time);
    }
    {
        auto &line=second;
        line.frames=duration;
        line.method=4;
        line.first=1.f;
        int level=side->profile->read_meter();
        line.last=float(level)*16.f/4000.f+16.f;
        reset_clock(line.time);
    }
    reset_clock(age);
    return 0;
}
struct NazrinBomb : AreaBomb {
    FloatLine scale,second;
    float extent;
    __declspec(dllexport) int support_540f00(int);
};
static_assert(sizeof(NazrinBomb)==300);
int NazrinBomb::support_540f00(int which) {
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
    effect->support_4cb960(&next,effect->number,14,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();
    auto *source=side->player->bank;
    create_at_layer(source,&next,source->number,{11,-1});
    main=next;
    support_4ed3d0(200,370,0);
    int &rate=side->profile->multiplier;
    rate=bounds::clamp(rate,0,200);
    duration=duration*rate/100;
    {
        auto &line=scale;
        line.frames=duration;
        line.method=4;
        line.first=1.f;
        int level=side->profile->read_meter();
        line.last=float(level)*80.f/4000.f+80.f;
        reset_clock(line.time);
    }
    motion.position=side->player->position;
    {
        auto &line=second;
        line.frames=duration;
        line.method=4;
        line.first=1.f;
        int level=side->profile->read_meter();
        line.last=float(level)*16.f/4000.f+16.f;
        reset_clock(line.time);
    }
    reset_clock(age);
    return 0;
}
struct AunBomb : AreaBomb {
    FloatLine scale,second;
    float width,height,angle;
    __declspec(dllexport) int support_53fe30(int);
};
static_assert(sizeof(AunBomb)==308);
int AunBomb::support_53fe30(int which) {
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
struct MamizouBomb : RectangleBomb {
    Handle follow[2];
    Vec trail[3];
    __declspec(dllexport) int support_41ed00(int);
};
static_assert(sizeof(MamizouBomb)==296);
int MamizouBomb::support_41ed00(int which) {
    BombBaseInf::support_4ed4a0(which);
    notice.enqueue(49,0);
    Handle next;
    auto *effect=side->player->bank;
    effect->support_4cb960(&next,effect->number,14,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();
    auto *source=side->player->bank;
    create_at_layer(source,&next,source->number,{11,-1});
    main=next;
    follow[0].support_4cb3d0();
    source=side->player->bank;
    create_at_layer(source,&next,source->number,{11,-1});
    follow[0]=next;
    follow[1].support_4cb3d0();
    source=side->player->bank;
    create_at_layer(source,&next,source->number,{11,-1});
    follow[1]=next;
    support_4ed3d0(180,400,0);
    int level=side->profile->read_meter();
    float target=float(level)/2500.f*32.f+48.f;
    set_initial_scale(scale,static_cast<const volatile int &>(duration),24.f,target);
    motion.position=side->player->position;
    motion.heading=Math::wrap(-pi/2.f);
    return 0;
}
struct SuikaBomb : RectangleBomb {
    float direction;
    Handle follow[2];
    Vec trail[2];
    __declspec(dllexport) int support_4259e0(int);
};
static_assert(sizeof(SuikaBomb)==288);
int SuikaBomb::support_4259e0(int which) {
    BombBaseInf::support_4ed4a0(which);
    notice.enqueue(49,0);
    Handle next;
    auto *effect=side->player->bank;
    effect->support_4cb960(&next,effect->number,15,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();
    auto *source=side->player->bank;
    create_at_layer(source,&next,source->number,{12,-1});
    main=next;
    for(auto &handle:follow) {
        Manager *manager=animation;
        if(auto *previous=manager->lookup(handle)) {
            previous->state=1;
            for(Link *child=previous->relations[1].edges.next;child;child=child->edges.next)
                manager->support_4cb710(child->object);
        }
        handle=Handle{};
        Handle issued;
        auto *bank=side->player->bank;
        create_at_layer(bank,&issued,bank->number,{12,-1});
        handle=issued;
    }
    support_4ed3d0(240,480,0);
    int level=side->profile->read_meter();
    float target=float(level)/2500.f*48.f+96.f;
    set_initial_scale(scale,static_cast<const volatile int &>(duration),24.f,target);
    motion.position=side->player->position;
    motion.speed=0.f;
    reset_clock(age);
    return 0;
}
