inline void configure_reigeki_radius(FloatLine &line, const int &duration, float first,float last) {
    Clock &time=line.time;
    reset_clock(time);
    int frames=duration/2;
    line.method=1;
    line.frames=frames;
    line.first=first;
    line.last=last;
}

class Reigeki : public ExtraAttackBaseInf {
public:
    Handle handles[3];
    FloatLine radius;
    __declspec(noinline) int prepare(const ExSpawnArgs *);
    __declspec(dllexport) int support_53b920(const ExSpawnArgs *);
    __declspec(dllexport) int support_53b3a0();
    __declspec(dllexport) int support_53b280();
    int begin(const ExSpawnArgs *in) override {return support_53b920(in);}
    int update() override {return support_53b3a0();}
    int retire() override {return support_53b280();}
};
static_assert(sizeof(ExSpawnArgs)==0x54 && __builtin_offsetof(Reigeki,age)==0x58 && __builtin_offsetof(Reigeki,phase)==0x770 && __builtin_offsetof(Reigeki,radius)==0x788);
int Reigeki::prepare(const ExSpawnArgs *input) {
    static_cast<ExSpawnArgs&>(args)=*input;
    reset_clock(age);
    node.initialize(this);
    side=args.side;
    owner=&drop_sides[side];
    return 0;
}
int Reigeki::support_53b920(const ExSpawnArgs *input) {
    prepare(input);
    reset_clock(age);
    duration=45;
    motion.pos=input->source;
    Handle *h=handles;
    int count=3;
    do {
        Handle created;
        auto *bank=owner->player->bank;
        bank->support_4cb960(&created,bank->number,20,&motion.pos,0.f,-1,0,nullptr);
        *h++=created;
    }while(--count);
    configure_reigeki_radius(radius,duration,0.f,64.f);
    const float pi=3.1415927410125732f;
    float raw=float(rng1.next());
    phase=Math::wrap(raw/(float(rng1.range)/(pi*2.f)-pi)-pi);
    notice.enqueue(49,0);
    static_cast<BombPilot *>(owner->player)->protection.assign(40);
    return 0;
}

inline void ring_polar(Vec* dst,float radians,float magnitude) {
    dst->x=float(runtime_cos(double(radians))*double(magnitude));
    dst->y=float(runtime_sin(double(radians))*double(magnitude));
}

int Reigeki::support_53b3a0() {
    if((pause_state->flags&0x80000)||age.current>=duration+60)return -1;
    if(age.current==duration) {
        for(auto &h:handles)animation->support_4cb830(h,1);
        stop_channel(49);
        notice.enqueue(44,int((side==0?-100.f:100.f)*1000.f/192.f));
    }
    if(age.current==duration/2) {
        configure_reigeki_radius(radius,duration,64.f,0.f);
    }
    Vec points[3]={{0,0,0},{0,0,0},{0,0,0}};
    Vec offsets[3]={{0,0,0},{0,0,0},{0,0,0}};
    const float r=radius.support_402c30(),pi=3.1415927410125732f;
    ring_polar(&offsets[0],Math::wrap(pi*2.f*0.f/3.f+phase),r);
    ring_polar(&offsets[1],Math::wrap(pi*2.f/3.f+phase),r);
    ring_polar(&offsets[2],Math::wrap(pi*2.f*2.f/3.f+phase),r);
    for(int i=0;i<3;++i) {
        points[i].x=motion.pos.x+offsets[i].x;
        points[i].y=motion.pos.y+offsets[i].y;
        points[i].z=motion.pos.z+offsets[i].z;
        if(auto *o=animation->lookup(handles[i]))o->world=points[i];
    }
    phase=Math::wrap(phase+pi/180.f*10.f);
    auto *field=owner->view;
    auto *targets=owner->lasers;
    if(age.current<duration) {
        for(auto &p:points) {
            field->erase_at(&p,64.f,0,99999,0);
            targets->support_530c60(&p,64.f,0,1);
            if(age.current%5==0) {
                unsigned token;
                owner->actors->create_circle(&token,&p,64.f,0.f,1,4);
            }
        }
    } else {
        float expanded=128.f+float((age.current-duration)*64/60);
        field->erase_at(&points[0],expanded,0,99999,0);
        targets->support_530c60(&points[0],expanded,0,1);
        unsigned token;
        owner->actors->create_circle(&token,&points[0],64.f,1.f,24,1);
    }
    age++;
    return 0;
}

int Reigeki::support_53b280() {
    Handle *handle=handles;
    Manager *manager=animation;
    int count=3;
    do {
        if(auto *sprite=manager->lookup(*handle)) {
            sprite->state=1;
            for(Link *child=sprite->relations[1].edges.next;child;child=child->edges.next)
                manager->support_4cb710(child->object);
        }
        handle->v=0;
        ++handle;
    }while(--count);
    node.detach();
    if(this) {
        this->~Reigeki();
        acquire(allocation_guard);
        release_actor_record(this);
        leave(&allocation_guard);
    }
    return 0;
}

extern "C" __declspec(dllexport) ExtraAttackBaseInf* place_reigeki_extra(void *space){return ::new(space) Reigeki;}
