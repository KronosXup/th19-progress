struct MarkerResource {
    u8 prefix[0xc8];
    Bank *bank;
};
extern "C" { MarkerResource *marker_resources; }
struct MarkerEmitter {
    Clock age;
    Vec position;
    FloatLine size;
    u8 to_handle[0x60-0x50];
    Handle animation_handle;
    unsigned token;
    int lifetime,mode,options;
    DropSide *side;
    __declspec(noinline) int support_51cc70(const Vec *,float,int,int);
};
static_assert(__builtin_offsetof(MarkerEmitter,position)==0x14 && __builtin_offsetof(MarkerEmitter,size)==0x20 && __builtin_offsetof(MarkerEmitter,side)==0x74);
int MarkerEmitter::support_51cc70(const Vec *p,float scale,int ticks,int kind) {
    position=*p;
    age.assign(0);
    lifetime=ticks;
    if(mode!=2) {
        Handle h;
        Bank *bank=marker_resources->bank;
        bank->support_4cb960(&h,bank->number,16,p,0.f,-1,options==1?16:0,nullptr);
        animation_handle=h;
        Object *o=animation->lookup(animation_handle);
        if(!o)animation_handle.v=0;
        else {
            Pair dest{scale,scale};
            o->size_a.begin_transition(lifetime,5,&o->stretch,&dest);
        }
    }
    token=side->actors->create_circle(p,1.f,0.f,lifetime,kind).value;
    if(auto *actor=side->actors->lookup(token))actor->flags|=0x20;
    size.frames=lifetime;
    size.method=5;
    size.first=1.f;
    size.last=scale;
    Clock &time=size.time;
    if(!(time.flags&1)) {
        time.current=0;
        time.fraction=0.f;
        time.slot=0;
        time.flags|=1;
    }
    time.current=0;
    time.fraction=0.f;
    time.previous=-1;
    return 0;
}

struct RegionRecipe {
    signed char period,phase;
    short kind;
    float x,y,width,height,angle;
    float spin;
    float speed;
    float acceleration;u8 to_origin[4];
    signed char origin,kind_of_shot;
    short animation,sound;
    short impact_script;u8 to_second[0x32-0x30];
    signed char second_period,second_phase;
    int retirement_frame;
    int channel;
    int duration;
    int burst_frame;u8 to_callbacks[0x48-0x44];
    int launcher,update,unknown,contact;
    u8 to_step[0x68-0x58];
    float step;
    u8 rest[0x78-0x6c];
};
struct RegionConfig {
    u8 before_movement[0x10];float movement[4];u8 to_scripts[0x3c-0x20];int primary_script,full_power_script;u8 to_offsets[0x50-0x44];Pair loose[10],focused[10];
    RegionRecipe *groups[38];
};

extern "C" __declspec(dllexport) int emit_marker(MarkerEmitter *emitter,const Vec *p,float radius,int ticks,int kind) {
    return emitter->support_51cc70(p,radius,ticks,kind);
}
struct NazrinEX : EXOwner {
    Handle handle;
    u8 gap[4];
    int active;
    unsigned token;
    __declspec(dllexport) int support_41b420();
};
static_assert(__builtin_offsetof(NazrinEX,motion)==0x18 && __builtin_offsetof(NazrinEX,token)==0xe0);
int NazrinEX::support_41b420() {
    Vec &center=motion.pos;center=context->player->position;
    notice.enqueue(29,int(center.x*1000.f/192.f));
    Handle h;
    auto *bank=context->player->bank;
    bank->support_4cb960(&h,bank->number,9,&center,0.f,-1,0,nullptr);
    handle=h;
    static_cast<BombPilot *>(context->player)->protection.assign(40);
    token=context->actors->create_circle(&center,100.f,0.f,999,1).value;
    auto *actor=context->actors->lookup(token);
    actor->flags=(actor->flags&~0x100)|0x2c0;
    active=1;
    return 0;
}

static_assert(__builtin_offsetof(BombPilot,config)==0x2238 && __builtin_offsetof(AttackSlot,code)==0xd8);
