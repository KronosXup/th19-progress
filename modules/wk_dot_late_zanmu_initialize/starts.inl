struct AttackMode {
    u8 a[0x18];
    int value;
};
struct AttackStatusChain {
    u8 a[0x1c];
    AttackMode *mode;
};
struct AttackStatus {
    u8 a[0x28];
    int frames;
    u8 b[0x7c - 0x2c];
    unsigned flags;
    int progress;
    u8 c[0xc0 - 0x84];
    AttackStatusChain *owner;
    inline void expire() {
        if (flags & 1) {
            if (frames >= 60) {
                progress = 0;
                flags &= ~0x22u;
            } else if (owner->mode->value == 1)
                flags |= 0x20;
        }
    }
};

static_assert(sizeof(AreaBomb)==0xc8 && __builtin_offsetof(AreaBomb,side)==0xc4);
static_assert(__builtin_offsetof(FocusGate,enemy_count)==0x4c && __builtin_offsetof(Profile,multiplier)==0x90);
struct ToutetsuBomb : RectangleBomb {
    float direction;
    __declspec(dllexport) int support_4244f0(int);
};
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
inline void set_initial_scale(FloatLine &s,int frames,float first,float last) {
    s.frames=frames;
    s.method=4;
    s.first=first;
    s.current=first;
    s.last=last;
    reset_clock(s.time);
}
int RanBomb::support_418e60(int which) {
    support_4ed4a0(which);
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
int ToutetsuBomb::support_4244f0(int which) {
    support_4ed4a0(which);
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
struct TsukasaBomb : RectangleBomb {
    __declspec(dllexport) int support_41d650(int);
};
static_assert(sizeof(TsukasaBomb)==252);
int TsukasaBomb::support_41d650(int which) {
    support_4ed4a0(which);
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
    static_cast<volatile float &>(motion.heading)=Math::wrap(-pi/2.f);
    static_cast<volatile unsigned &>(motion.flags)|=16;
    motion.increment=pi/180.f*5.f;
    return 0;
}
struct OrinBomb : RectangleBomb {
    __declspec(dllexport) int support_41bf70(int);
};
static_assert(sizeof(OrinBomb)==252);
int OrinBomb::support_41bf70(int which) {
    support_4ed4a0(which);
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
struct SanaeBomb : AreaBomb {
    FloatLine scale,second;
    float extent;
    __declspec(dllexport) int support_417f10(int);
};
static_assert(sizeof(SanaeBomb)==300);
int SanaeBomb::support_417f10(int which) {
    support_4ed4a0(which);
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
