inline void reset_reigeki_time(Clock &time) {
    if(!(time.flags&1)) {
        time.current=0;
        time.fraction=0.f;
        time.slot=0;
        time.flags|=1;
    }
    time.current=0;
    time.fraction=0.f;
    time.previous=-1;
}
inline void configure_reigeki_radius(FloatLine &line, const int &duration, float first,float last) {
    Clock &time=line.time;
    reset_reigeki_time(time);
    int frames=duration/2;
    line.method=1;
    line.frames=frames;
    line.first=first;
    line.last=last;
}

struct Reigeki : ExChild {
    Clock age;
    int duration;
    Vec center;
    u8 to_node[0x128-0x7c];
    ExNode node;
    u8 to_phase[0x770-0x138];
    float phase;
    int side_index;
    DropSide *side;
    Handle handles[3];
    FloatLine radius;
    __declspec(noinline) int prepare(const ExSpawnArgs *);
    __declspec(dllexport) int f_53b920(const ExSpawnArgs *);
    __declspec(dllexport) int f_53b3a0();
    __declspec(dllexport) int f_53b280();
};
static_assert(sizeof(ExSpawnArgs)==0x54 && __builtin_offsetof(Reigeki,age)==0x58 && __builtin_offsetof(Reigeki,phase)==0x770 && __builtin_offsetof(Reigeki,radius)==0x788);
int Reigeki::prepare(const ExSpawnArgs *input) {
    args=*input;
    reset_reigeki_time(age);
    node.initialize(this);
    side_index=args.side;
    side=&drop_sides[side_index];
    return 0;
}
int Reigeki::f_53b920(const ExSpawnArgs *input) {
    prepare(input);
    reset_reigeki_time(age);
    duration=45;
    center=input->source;
    Handle *h=handles;
    int count=3;
    do {
        Handle created;
        auto *bank=side->player->bank;
        bank->f_4cb960(&created,bank->number,20,&center,0.f,-1,0,nullptr);
        *h++=created;
    }while(--count);
    configure_reigeki_radius(radius,duration,0.f,64.f);
    const float pi=3.1415927410125732f;
    float raw=float(rng1.next());
    phase=Math::wrap(raw/(float(rng1.range)/(pi*2.f)-pi)-pi);
    notice.enqueue(49,0);
    static_cast<BombPilot *>(side->player)->protection.assign(40);
    return 0;
}

inline void ring_polar(Vec* dst,float radians,float magnitude) {
    dst->x=float(runtime_cos(double(radians))*double(magnitude));
    dst->y=float(runtime_sin(double(radians))*double(magnitude));
}

int Reigeki::f_53b3a0() {
    if((pause_state->flags&0x80000)||age.current>=duration+60)return -1;
    if(age.current==duration) {
        for(auto &h:handles)animation->f_4cb830(h,1);
        stop_channel(49);
        notice.enqueue(44,int((side_index==0?-100.f:100.f)*1000.f/192.f));
    }
    if(age.current==duration/2) {
        configure_reigeki_radius(radius,duration,64.f,0.f);
    }
    Vec points[3]={{0,0,0},{0,0,0},{0,0,0}};
    Vec offsets[3]={{0,0,0},{0,0,0},{0,0,0}};
    const float r=radius.f_402c30(),pi=3.1415927410125732f;
    ring_polar(&offsets[0],Math::wrap(pi*2.f*0.f/3.f+phase),r);
    ring_polar(&offsets[1],Math::wrap(pi*2.f/3.f+phase),r);
    ring_polar(&offsets[2],Math::wrap(pi*2.f*2.f/3.f+phase),r);
    for(int i=0;i<3;++i) {
        points[i].x=center.x+offsets[i].x;
        points[i].y=center.y+offsets[i].y;
        points[i].z=center.z+offsets[i].z;
        if(auto *o=animation->lookup(handles[i]))o->world=points[i];
    }
    phase=Math::wrap(phase+pi/180.f*10.f);
    auto *field=side->view;
    auto *targets=side->lasers;
    if(age.current<duration) {
        for(auto &p:points) {
            field->erase_at(&p,64.f,0,99999,0);
            targets->f_530c60(&p,64.f,0,1);
            if(age.current%5==0) {
                unsigned token;
                side->actors->create_circle(&token,&p,64.f,0.f,1,4);
            }
        }
    } else {
        float expanded=128.f+float((age.current-duration)*64/60);
        field->erase_at(&points[0],expanded,0,99999,0);
        targets->f_530c60(&points[0],expanded,0,1);
        unsigned token;
        side->actors->create_circle(&token,&points[0],64.f,1.f,24,1);
    }
    age++;
    return 0;
}

int Reigeki::f_53b280() {
    Handle *handle=handles;
    Manager *manager=animation;
    int count=3;
    do {
        if(auto *sprite=manager->lookup(*handle)) {
            sprite->state=1;
            for(Link *child=sprite->relations[1].edges.next;child;child=child->edges.next)
                manager->f_4cb710(child->object);
        }
        handle->v=0;
        ++handle;
    }while(--count);
    node.detach();
    if(this) {
        destroy(0);
        acquire(allocation_guard);
        release_actor_record(this);
        leave(&allocation_guard);
    }
    return 0;
}
