struct AttackMode {
    u8 a[0x14];
    int phase, value;
};
struct AttackStatus : StageComponent {
    void suspend_tasks() override;
    Handle source,icons[3],marker;
    Clock time;
    u8 before_flags[0x7c-0x38];
    unsigned flags;
    int progress,base_value,deadline,record_index,active_ticks;
    u8 before_position[0xac-0x94]; Vec position;
    int reserved,side; DropSide *owner;
    __declspec(dllexport) int tick();
    __declspec(dllexport) int attach(int seat);
    ~AttackStatus() override;
    inline void expire() {
        if (flags & 1) {
            if (time.current >= 60) {
                progress = 0;
                flags &= ~0x22u;
            } else if (owner->attack_mode->value == 1)
                flags |= 0x20;
        }
    }
};

static_assert(sizeof(AreaBomb)==0xc8 && __builtin_offsetof(AreaBomb,side)==0xc4);
static_assert(__builtin_offsetof(FocusGate,enemy_count)==0x4c && __builtin_offsetof(Profile,multiplier)==0x90);
class BombToutetsuInf : public BombBaseInf {
public:
    BombScale scale;
    float extent{},field_radius{};
    DropSide& world() const {return *side;}
    void follow_pilot(){motion.position=world().player->position;}
    int begin(int) override;
    int update() override;
    int retire() override;
    int stop() override { return retire(); }
};
static_assert(sizeof(BombToutetsuInf)==256);
int AreaBomb::support_4ed4a0(int which) {
    side_index=which;
    side=&drop_sides[which];
    reset_clock(age);
    flags=0;
    side->status->expire();
    ++side->focus_gate->enemy_count;
    motion.position=side->player->position;
    return 0;
}
void AreaBomb::support_4ed3d0(int minimum,int factor,int) {
    int v=side->profile->read_meter();
    float rate=float(v)/2500.f;
    duration=int(rate*float(factor));
    if(duration<=minimum)duration=minimum;
    auto &multiplier=side->profile->multiplier;
    multiplier=bounds::clamp(multiplier,0,200);
    duration=duration*multiplier/100;
}
int AreaBomb::support_4ed580() {
    auto &line = charge;
    line.frames=duration;
    line.method=0;
    line.first=side->profile->read_meter();
    line.last=0;
    reset_clock(line.time);
    return 0;
}
inline void FloatLine::start_growing(int duration,float from,float target) {
    begin_range(duration,from,target);
    reset_clock(time);
}
inline void set_initial_scale(FloatLine &s,int frames,float first,float last) {
    s.start_growing(frames,first,last);
}
int RanBomb::support_418e60(int which) {
    BombBaseInf::support_4ed4a0(which);
    notice.enqueue(49,0);
    Handle next;
    auto *effect=side->player->bank;
    effect->support_4cb960(&next,effect->number,16,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();
    auto *source=side->player->bank;
    create_at_layer(source,&next,source->number,{13,-1});
    main=next;
    support_4ed3d0(120,300,0);
    int meter=side->profile->read_meter();
    float target=float(meter)/2500.f*64.f+32.f;
    set_initial_scale(scale,static_cast<const volatile int &>(duration),1.f,target);
    motion.position=side->player->position;
    return 0;
}
int BombToutetsuInf::begin(int which) {
    BombBaseInf::support_4ed4a0(which);
    notice.enqueue(49,0);
    Handle next;
    auto *effect=side->player->bank;
    effect->support_4cb960(&next,effect->number,19,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();
    auto *source=side->player->bank;
    create_at_layer(source,&next,source->number,{16,-1});
    main=next;
    support_4ed3d0(90,220,0);
    int meter=side->profile->read_meter();
    float target=float(meter)/2500.f*48.f+400.f;
    set_initial_scale(scale,static_cast<const volatile int &>(duration),24.f,target);
    motion.position=side->player->position;
    return 0;
}
class BombTsukasaInf : public BombBaseInf {
public:
    BombScale scale;
    float extent{};
    int begin(int) override;
    int update() override;
    int retire() override;
    int stop() override {return retire();}
};
static_assert(sizeof(BombTsukasaInf)==252);
inline void Motion::face(float direction){heading=Math::wrap(direction);}
int BombTsukasaInf::begin(int which) {
    BombBaseInf::support_4ed4a0(which);
    notice.enqueue(49,0);
    Handle next;
    auto *effect=side->player->bank;
    effect->support_4cb960(&next,effect->number,13,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();
    auto *source=side->player->bank;
    create_at_layer(source,&next,source->number,{9,-1});
    main=next;
    support_4ed3d0(200,370,0);
    int meter=side->profile->read_meter();
    float target=float(meter)/2500.f*40.f+64.f;
    set_initial_scale(scale,20,1.f,target);
    motion.position=side->player->position;
    motion.face(-pi/2.f);
    motion.rotate_each_frame(pi/180.f*5.f);
    return 0;
}
class BombOrinInf : public BombBaseInf {
public:
    BombScale scale;
    float extent{};
    int begin(int) override;
    int update() override;
    int retire() override;
    int stop() override {return retire();}
};
static_assert(sizeof(BombOrinInf)==252);
int BombOrinInf::begin(int which) {
    BombBaseInf::support_4ed4a0(which);
    notice.enqueue(49,0);
    Handle next;
    auto *effect=side->player->bank;
    effect->support_4cb960(&next,effect->number,17,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();
    auto *source=side->player->bank;
    create_at_layer(source,&next,source->number,{14,-1});
    main=next;
    support_4ed3d0(220,320,0);
    int meter=side->profile->read_meter();
    float target=float(meter)/2500.f*64.f+64.f;
    set_initial_scale(scale,20,1.f,target);
    motion.position=side->player->position;
    const float &x=pilot()->horizontal;
    float theta;
    if(x<-.1f)theta=-pi/2.f-pi/180.f*6.f;
    else if(x>.1f)theta=pi/180.f*6.f-pi/2.f;
    else theta=-pi/2.f;
    motion.heading=Math::wrap(theta);
    motion.speed=1.f;
    return 0;
}
class BombSanaeInf : public AreaBomb {
public:
    __declspec(dllexport) int update() override;
    __declspec(dllexport) int begin(int seat) override;
    __declspec(dllexport) int retire() override;
    int stop() override { return retire(); }
    BombScale scale,second;
    float extent{};

};
static_assert(sizeof(BombSanaeInf)==300);
int BombSanaeInf::begin(int which) {
    BombBaseInf::support_4ed4a0(which);
    notice.enqueue(49,0);
    Handle next;
    auto *effect=side->player->bank;
    effect->support_4cb960(&next,effect->number,20,&motion.position,0.f,-1,0,nullptr);
    emission=next;
    main.support_4cb3d0();
    auto *source=side->player->bank;
    create_at_layer(source,&next,source->number,{17,-1});
    main=next;
    support_4ed3d0(120,320,0);
    int meter=side->profile->read_meter();
    float target=float(meter)/2500.f*224.f+128.f;
    set_initial_scale(scale,static_cast<const volatile int &>(duration),1.f,target);
    meter=side->profile->read_meter();
    target=float(meter)/2500.f*32.f+16.f;
    set_initial_scale(second,static_cast<const volatile int &>(duration),1.f,target);
    motion.position=side->player->position;
    return 0;
}
