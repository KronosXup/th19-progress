
extern "C" const char ran_extra_attack[]="ExAttack";
inline void dispose_extra(ExtraAttackBaseInf* object) { if(object){object->~ExtraAttackBaseInf();return_storage(object);} }
class EXRanExtraInf final : public ExtraAttackBaseInf {
    int mark;
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=magnification;out.y*=magnification;
    }
public:
    EXRanExtraInf():mark(0){}
    int finish() override {animation->show(&image);return 0;}
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override {
        ExtraAttackBaseInf::begin(p);age.assign(0);duration=50+rng1.support_401960()%40;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        Vec launch={unit_spread(rng1)*100.f,200.f,0.f};
        Vec arrive={unit_spread(rng1)*100.f,-300.f,0.f};
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        Vec origin=motion.pos;path.support_407ba0(duration,8,&origin,&end,&launch,&arrive);
        image.support_404cf0();image.actor_data=&args;
        enemies(1-side)->script_banks[3]->support_4c19c0(&image,14);
        return 0;
    }
    int update() override {
        Vec &position=motion.pos;position=path.support_4037e0();
        if(age.current>=duration) {
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points=200;packet.parameter4=0;animation->pool=1-side;packet.parameter5=0;packet.parent_id=0;
                drop_sides[1-side].focus_gate->post(ran_extra_attack,&packet);
            }
        } else {
            image.world=position;
            if (image.advance()==0) {
                const float scale=magnification;const float width=scale*.8f,height=scale*.8f;
                image.stretch.x=width;image.stretch.y=height;
                image.size_dirty=1;image.alpha_value=192;
                age++;return 0;
            }
        }
        return 1;
    }
};
class EXSanaeExtraInf final : public ExtraAttackBaseInf {

    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=magnification;out.y*=magnification;
    }
public:

    int finish() override {animation->show(&image);return 0;}
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override {
        ExtraAttackBaseInf::begin(p);age.assign(0);duration=80+rng1.support_401960()%80;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        Vec launch={unit_spread(rng1)*100.f,200.f,0.f};
        Vec arrive={unit_spread(rng1)*100.f,-300.f,0.f};
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        path.frames=duration;path.method=8;path.first=motion.pos;path.last=end;
        path.a=launch;path.b=arrive;start(path.time);
        image.support_404cf0();image.actor_data=&args;
        drop_sides[side].view->items->support_4c19c0(&image,61);
        return 0;
    }
    int update() override {
        Vec &position=motion.pos;position=path.support_4037e0();
        if(age.current>=duration) {
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points=200;packet.parameter4=0;animation->pool=1-side;packet.parameter5=0;packet.parent_id=0;
                drop_sides[1-side].focus_gate->post(ran_extra_attack,&packet);
            }
        } else {
            image.world=position;
            if (image.advance()==0) {
                const float scale=magnification;const float width=scale*.8f,height=scale*.8f;
                image.stretch.x=width;image.stretch.y=height;
                image.size_dirty=1;image.alpha_value=192;
                age++;return 0;
            }
        }
        return 1;
    }
};
static_assert(sizeof(EXRanExtraInf)==0x780 && sizeof(EXSanaeExtraInf)==0x77c);
extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_ran_extra(void*p){return ::new(p) EXRanExtraInf;}
extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_sanae_extra(void*p){return ::new(p) EXSanaeExtraInf;}

class EXSeiranExtraInf final : public ExtraAttackBaseInf {

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    int finish() override {animation->show(&image);return 0;}
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override;
    int update() override {
        Vec &position=motion.pos;position=path.support_4037e0();
        if(age.current>=duration) {
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points=200;packet.parameter4=0;animation->pool=1-side;packet.parameter5=0;packet.parent_id=0;
                notice.queue_at(62,side==1?-100.f:100.f);
                drop_sides[1-side].focus_gate->post(ran_extra_attack,&packet);
            }
        } else {
            image.world=position;
            if (image.advance()==0) {
                
                age++;return 0;
            }
        }
        return 1;
    }
};

extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_seiran_extra(void*p){return ::new(p) EXSeiranExtraInf;}

class EXNazrinExtraInf final : public ExtraAttackBaseInf {

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    int finish() override {animation->show(&image);return 0;}
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override;
    int update() override {
        Vec &position=motion.pos;position=path.support_4037e0();
        if(age.current>=duration) {
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points=200;packet.parameter4=0;animation->pool=1-side;packet.parameter5=0;packet.parent_id=0;
                notice.queue_at(62,side==1?-100.f:100.f);
                drop_sides[1-side].focus_gate->post(ran_extra_attack,&packet);
            }
        } else {
            image.world=position;
            if (image.advance()==0) {
                
                age++;return 0;
            }
        }
        return 1;
    }
};

extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_nazrin_extra(void*p){return ::new(p) EXNazrinExtraInf;}

class EXTsukasaExtraInf final : public ExtraAttackBaseInf {
    int local_state{};

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override {
        ExtraAttackBaseInf::begin(p);start(age);duration=70+rng1.support_401960()%60;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        Vec launch,arrive;launch.x=unit_spread(rng1)*100.f;launch.y=200.f;launch.z=0.f;
        arrive.x=unit_spread(rng1)*100.f;arrive.y=-300.f;arrive.z=0.f;
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        Vec origin=motion.pos;path.support_407ba0(duration,8,&origin,&end,&launch,&arrive);
        image.support_404cf0();image.actor_data=&args;
        Bank *bank=enemies(1-side)->script_banks[3];Handle h;bank->support_4cb960(&h,bank->number,16,&motion.pos,0.f,-1,0,nullptr);effect=h;
        return 0;
    }
    int update() override {
        Vec &point=motion.pos;point=path.support_4037e0();
        if(age.current>=duration){
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points= 200;packet.parameter4=0;animation->pool=1-side;packet.parameter5=0;packet.parent_id=0;
                drop_sides[1-side].focus_gate->post(ran_extra_attack,&packet);effect.support_4cb3d0();
            }
            return 1;
        }
        if(Object *sprite=animation->lookup(effect))sprite->world=point;
        age++;return 0;
    }
};

static_assert(sizeof(EXTsukasaExtraInf)==0x780);
extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_tsukasa_extra(void*p){return ::new(p) EXTsukasaExtraInf;}

class EXToutetsuExtraInf final : public ExtraAttackBaseInf {
    int local_state{};
    int mark{};

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override {
        ExtraAttackBaseInf::begin(p);start(age);duration=70+rng1.support_401960()%60;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        mark=p->mark;
        Vec launch,arrive;launch.x=unit_spread(rng1)*100.f;launch.y=200.f;launch.z=0.f;
        arrive.x=unit_spread(rng1)*100.f;arrive.y=-300.f;arrive.z=0.f;
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        Vec origin=motion.pos;path.support_407ba0(duration,8,&origin,&end,&launch,&arrive);
        image.support_404cf0();image.actor_data=&args;
        Bank *bank=enemies(1-side)->script_banks[3];Handle h;bank->support_4cb960(&h,bank->number,21,&motion.pos,0.f,-1,0,nullptr);effect=h;
        return 0;
    }
    int update() override {
        Vec &point=motion.pos;point=path.support_4037e0();
        if(age.current>=duration){
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points= 4000;packet.parameter4=0;animation->pool=1-side;packet.parameter5=0;packet.parent_id=0;
                drop_sides[1-side].focus_gate->post(ran_extra_attack,&packet);effect.support_4cb3d0();
            }
            return 1;
        }
        if(Object *sprite=animation->lookup(effect))sprite->world=point;
        age++;return 0;
    }
};

static_assert(sizeof(EXToutetsuExtraInf)==0x784);
extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_toutetsu_extra(void*p){return ::new(p) EXToutetsuExtraInf;}

int EXSeiranExtraInf::begin(const ExSpawnArgs*p) {
        ExtraAttackBaseInf::begin(p);start(age);duration=60+rng1.support_401960()%100;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        Vec launch,arrive;launch.x=unit_spread(rng1)*100.f;launch.y=-400.f;launch.z=0.f;
        arrive.x=unit_spread(rng1)*100.f;arrive.y=100.f;arrive.z=0.f;
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        set_endpoints(path,duration,motion.pos,end);
        auto &outgoing=path.a;outgoing=launch;auto &incoming=path.b;incoming=arrive;start(path.time);
        image.support_404cf0();image.actor_data=&args;
        enemies(1-side)->script_banks[3]->support_4c19c0(&image,15);
        return 0;
    }

int EXNazrinExtraInf::begin(const ExSpawnArgs*p) {
        ExtraAttackBaseInf::begin(p);start(age);duration=60+rng1.support_401960()%100;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        Vec launch,arrive;launch.x=unit_spread(rng1)*100.f;launch.y=-400.f;launch.z=0.f;
        arrive.x=unit_spread(rng1)*100.f;arrive.y=100.f;arrive.z=0.f;
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        set_endpoints(path,duration,motion.pos,end);
        auto &outgoing=path.a;outgoing=launch;auto &incoming=path.b;incoming=arrive;start(path.time);
        image.support_404cf0();image.actor_data=&args;
        enemies(1-side)->script_banks[3]->support_4c19c0(&image,11);
        return 0;
    }

template<class Child> inline Child *make_flight_child(){
        debug_memory_resource storage;
        std::pmr::polymorphic_allocator<Child> pool(&storage);
        struct Pending {
            decltype(pool)& owner;
            Child *ptr;
            ~Pending(){if(ptr) owner.deallocate(ptr,1);}
        } pending{pool,pool.allocate(1)};
        clear_bytes(pending.ptr,0,sizeof(*pending.ptr));
        Child *result=::new(pending.ptr) Child;
        pending.ptr=nullptr;
        return result;
}
template<class Child,int Height,int Floor> inline int begin_opposing_flight(EXOwner &owner,ExSpawnArgs *input) {
    if(pause_state->flags&0x80000)return 0;
    ExtraAttackBaseInf *child=make_flight_child<Child>();
    input->destination.x=unit_spread(rng1)*120.f;
    const float draw=float(rng1.next());input->destination.y=draw/(float(rng1.range)-1.f)*float(Height)+float(Floor);
    child->begin(input);
    owner.children.prepend(&child->node);
    return 0;
}

int EXSeiranInf::generate(ExSpawnArgs *input) {return begin_opposing_flight<EXSeiranExtraInf,180,120>(*this,input);}
int EXNazrinInf::generate(ExSpawnArgs *input) {return begin_opposing_flight<EXNazrinExtraInf,210,130>(*this,input);}

int EXSeiranInf::retire_children() {for(ExNode *n=children.first();n;n=children.next()) n->object->retire();return 0;}
int EXNazrinInf::retire_children() {for(ExNode *n=children.first();n;n=children.next()) n->object->retire();return 0;}

extern "C" const int prices_seiran[4]={100,90,90,80};
static inline Vec target_in_lane(float x,float y,float z){return {x,y,z};}
int EXSeiranInf::advance_wave() {
    while(consume_wave(context->role_meter,prices_seiran)){
        ExSpawnArgs request;
        request.source.x=0.f;request.source.y=0.f;request.source.z=0.f;
        auto *bytes=reinterpret_cast<unsigned char*>(&request);
        constexpr auto first=__builtin_offsetof(ExSpawnArgs,tangent_a);
        memset(bytes+first,0,__builtin_offsetof(ExSpawnArgs,policy)-first);
        request.policy=0; request.mode=0;request.mark=0;request.override_tangents=0;request.settled=0;
        request.side=side;
        request.source=context->role_meter->position;
        request.destination=target_in_lane(spread_x(rng1,160.f),spread_y(rng1,60.f),0.f);
        request.variant=1;
        context->role_meter->spawner->generate(&request);
    }
    if(age.current>=0){
        if(!phase){
            if(age.current<30)
                static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(age.current,0,pattern);
            age++;
            if(age.current>40){Clock &time=age;start_attack_clock(time,-1);phase=0;}
        } else {
            if(age.current<200)
                static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(age.current,0,pattern);
            age++;
            if(age.current>210){Clock &time=age;start_attack_clock(time,-1);phase=0;}
        }
    }
    support_50d640();
    return 0;
}

extern "C" const int prices_nazrin[4]={100,90,90,80};
static inline Object *find_search_sprite(Handle &handle) {auto *object=animation->lookup(handle);if(!object)handle={};return object;}
int EXNazrinInf::advance_wave() {
    while(consume_wave(context->role_meter,prices_nazrin)){
        ExSpawnArgs request;
        request.source.x=0.f;request.source.y=0.f;request.source.z=0.f;
        auto *bytes=reinterpret_cast<unsigned char*>(&request);
        constexpr auto first=__builtin_offsetof(ExSpawnArgs,tangent_a);
        memset(bytes+first,0,__builtin_offsetof(ExSpawnArgs,policy)-first);
        request.policy=0; request.mode=0;request.mark=0;request.override_tangents=0;request.settled=0;
        request.side=side;
        request.source=context->role_meter->position;
        request.destination=target_in_lane(spread_x(rng1,160.f),spread_y(rng1,60.f),0.f);
        request.variant=1;
        context->role_meter->spawner->generate(&request);
    }
    if(searching) {
        auto *field=context->actors->lookup(field_token);
        auto *object=find_search_sprite(search_sprite);
        if(!object){searching=0;field->release_live();}
        else field->radius=object->stretch.x;
    }
    if(age.current>=0){
        if(age.current<120)
            static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(age.current,0,pattern);
        age++;
        if(age.current>120){Clock &time=age;start_attack_clock(time,-1);}
    }
    support_50d640();
    return 0;
}

bool EXOwner::opponent_busy() const {const auto *enemy=static_cast<const EnemyManager*>(drop_sides[1-side].focus_gate);for(auto &key:enemy->keys)if(key.id)return true;return false;}
int EXNazrinInf::set_target(const Vec *p) {
 if(!searching){start_attack_clock(age);origin=*p;pattern=10;}return 0;
}
int EXOwner::extra_notice() {
 if(!(pause_state->flags&0x80000)){AttackSpec packet;packet.reset_request();packet.position=motion.pos;
 packet.hit_points=200;packet.parameter4=0;animation->pool=1-side;packet.parameter5=0;packet.parent_id=0;
 drop_sides[1-side].focus_gate->post("ExtraAttack",&packet);support_50db70(3);}
 return 0;
}
int EXOwner::display_warning(){
 if(timer<0)return 0;animation->pool=side;auto *hud=secondary_resources;hud->font=7;hud->align_x=0;hud->align_y=1;hud->tint=0xffffffff;
 bool flash=timer%4<2;hud->edge=kind==3?(flash?0xff404000:0xff808040):(flash?0xffd00000:0xff804040);
 Vec p{296.f/2.f+(side?16.f:328.f),256.f,0.f};hud->announce(p,"Warning !!",0);
 p.y=256.f+32.f;hud=secondary_resources;hud->font=12;int m=score.mode_value();bool abbreviated=m!=2 && side!=0;
 hud->announce(p,kind==3?(abbreviated?"Extra Attack !!":"Extra Attack Level %d"):(abbreviated?"Boss Attack !!":"Boss Attack Level %d"),(kind==3?extra_level:boss_level)+1);
 hud=secondary_resources;hud->font=0;hud->align_x=hud->align_y=1;hud->tint=0xffffffff;hud->edge=0xff000000;--timer;return 0;
}
template<class T> static EXOwner *create_wave_owner(int side){
 debug_memory_resource mem;std::pmr::polymorphic_allocator<T> pool(&mem);
 T *ptr=pool.allocate(1);T *p=::new(ptr) T;if(p)p->initialize(side);return p;
}
extern "C" __declspec(dllexport) EXOwner *seiran_wave_owner(int side){return create_wave_owner<EXSeiranInf>(side);}
extern "C" __declspec(dllexport) EXOwner *nazrin_wave_owner(int side){return create_wave_owner<EXNazrinInf>(side);}
static_assert(sizeof(EXSeiranInf)==0xe4 && sizeof(EXNazrinInf)==0xe4);
class EXPL16ExtraInf final : public ExtraAttackBaseInf {
    int local_state{};
    int mark{};

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override {
        ExtraAttackBaseInf::begin(p);start(age);duration=70+rng1.support_401960()%60;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        mark=p->mark;
        Vec launch,arrive;launch.x=unit_spread(rng1)*100.f;launch.y=200.f;launch.z=0.f;
        arrive.x=unit_spread(rng1)*100.f;arrive.y=-300.f;arrive.z=0.f;
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        Vec origin=motion.pos;path.support_407ba0(duration,8,&origin,&end,&launch,&arrive);
        image.support_404cf0();image.actor_data=&args;
        Bank *bank=enemies(1-side)->script_banks[3];Handle h;bank->support_4cb960(&h,bank->number,15,&motion.pos,0.f,-1,0,nullptr);effect=h;
        return 0;
    }
    int update() override {
        Vec &point=motion.pos;point=path.support_4037e0();
        if(age.current>=duration){
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points= 4000;packet.parameter4=0;animation->pool=1-side;auto &opponent=drop_sides[1-side];packet.parameter5=0;packet.parent_id=0;
                opponent.focus_gate->post(ran_extra_attack,&packet);effect.support_4cb3d0();
            }
            return 1;
        }
        if(Object *sprite=animation->lookup(effect))sprite->world=point;
        age++;return 0;
    }
};


static_assert(sizeof(EXPL16ExtraInf)==0x784);
extern "C" const char pl16_skill_attack[]="SkillAttack";
int EXPL16Inf::begin_spell(){
 if(!boost){
 boost=1;
 AttackSpec packet;packet.reset_request();packet.hit_points=4000;packet.parameter4=0;animation->pool=1-side;packet.parameter5=0;packet.parent_id=0;
 drop_sides[1-side].focus_gate->post(pl16_skill_attack,&packet);
 start_attack_clock(age);group=10;Bank *bank=context->player->bank;Handle h;bank->support_4cb960(&h,bank->number,9,&motion.pos,0.f,-1,0,nullptr);effect_handle=h;return 0;}return -1;
}
int EXPL16Inf::generate(ExSpawnArgs *input){
 if(pause_state->flags&0x80000)return 0;
 ExtraAttackBaseInf *child=make_flight_child<EXPL16ExtraInf>();
 child->begin(input);
 children.prepend(&child->node);return 0;
}
int EXPL16Inf::retire_children(){for(auto *p=children.first();p;p=children.next())p->object->retire();return 0;}
extern "C" __declspec(dllexport) EXOwner *pl16_wave_owner(int side){return create_wave_owner<EXPL16Inf>(side);}

class EXSuikaExtraInf final : public ExtraAttackBaseInf {
    int local_state{};
    int mark{};

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override {
        ExtraAttackBaseInf::begin(p);start(age);duration=70+rng1.support_401960()%60;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        mark=p->mark;
        Vec launch,arrive;launch.x=unit_spread(rng1)*100.f;launch.y=200.f;launch.z=0.f;
        arrive.x=unit_spread(rng1)*100.f;arrive.y=-300.f;arrive.z=0.f;
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        Vec origin=motion.pos;path.support_407ba0(duration,8,&origin,&end,&launch,&arrive);
        image.support_404cf0();image.actor_data=&args;
        Bank *bank=enemies(1-side)->script_banks[3];Handle h;bank->support_4cb960(&h,bank->number,12,&motion.pos,0.f,-1,0,nullptr);effect=h;
        return 0;
    }
    int update() override {
        Vec &point=motion.pos;point=path.support_4037e0();
        if(age.current>=duration){
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points= 4000;packet.parameter4=0;animation->pool=1-side;auto &opponent=drop_sides[1-side];packet.parameter5=0;packet.parent_id=0;
                opponent.focus_gate->post(ran_extra_attack,&packet);effect.support_4cb3d0();
            }
            return 1;
        }
        if(Object *sprite=animation->lookup(effect))sprite->world=point;
        age++;return 0;
    }
};


static_assert(sizeof(EXSuikaExtraInf)==0x784);

int EXSuikaInf::begin_spell(){if(!boost){boost=1;start_attack_clock(age);group=11;notice.queue_at(45,0.f);return 0;}return -1;}
int EXSuikaInf::generate(ExSpawnArgs *input){
 if(pause_state->flags&0x80000)return 0;
 ExtraAttackBaseInf *child=make_flight_child<EXSuikaExtraInf>();
 child->begin(input);
 children.prepend(&child->node);return 0;
}
int EXSuikaInf::retire_children(){for(auto *p=children.first();p;p=children.next())p->object->retire();return 0;}
extern "C" __declspec(dllexport) EXOwner *suika_wave_owner(int side){return create_wave_owner<EXSuikaInf>(side);}

class EXSakiExtraInf final : public ExtraAttackBaseInf {
    int local_state{};
    int mark{};

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override {
        ExtraAttackBaseInf::begin(p);start(age);duration=70+rng1.support_401960()%60;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        mark=p->mark;
        Vec launch,arrive;launch.x=unit_spread(rng1)*100.f;launch.y=200.f;launch.z=0.f;
        arrive.x=unit_spread(rng1)*100.f;arrive.y=-300.f;arrive.z=0.f;
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        Vec origin=motion.pos;path.support_407ba0(duration,8,&origin,&end,&launch,&arrive);
        image.support_404cf0();image.actor_data=&args;
        Bank *bank=enemies(1-side)->script_banks[3];Handle h;bank->support_4cb960(&h,bank->number,18,&motion.pos,0.f,-1,0,nullptr);effect=h;
        return 0;
    }
    int update() override {
        Vec &point=motion.pos;point=path.support_4037e0();
        if(age.current>=duration){
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points= 4000;packet.parameter4=0;animation->pool=1-side;auto &opponent=drop_sides[1-side];packet.parameter5=0;packet.parent_id=0;
                opponent.focus_gate->post(ran_extra_attack,&packet);effect.support_4cb3d0();
            }
            return 1;
        }
        if(Object *sprite=animation->lookup(effect))sprite->world=point;
        age++;return 0;
    }
};


static_assert(sizeof(EXSakiExtraInf)==0x784);

int EXSakiInf::begin_spell(){if(!boost){boost=1;start_attack_clock(age);group=11;return 0;}return -1;}
int EXSakiInf::generate(ExSpawnArgs *input){
 if(pause_state->flags&0x80000)return 0;
 ExtraAttackBaseInf *child=make_flight_child<EXSakiExtraInf>();
 child->begin(input);
 children.prepend(&child->node);return 0;
}
int EXSakiInf::retire_children(){for(auto *p=children.first();p;p=children.next())p->object->retire();return 0;}
extern "C" __declspec(dllexport) EXOwner *saki_wave_owner(int side){return create_wave_owner<EXSakiInf>(side);}

class EXPL14ExtraInf final : public ExtraAttackBaseInf {
    int local_state{};
    int mark{};

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override {
        ExtraAttackBaseInf::begin(p);start(age);duration=70+rng1.support_401960()%60;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        mark=p->mark;
        Vec launch,arrive;launch.x=unit_spread(rng1)*100.f;launch.y=200.f;launch.z=0.f;
        arrive.x=unit_spread(rng1)*100.f;arrive.y=-300.f;arrive.z=0.f;
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        Vec origin=motion.pos;path.support_407ba0(duration,8,&origin,&end,&launch,&arrive);
        image.support_404cf0();image.actor_data=&args;
        Bank *bank=enemies(1-side)->script_banks[3];Handle h;bank->support_4cb960(&h,bank->number,17,&motion.pos,0.f,-1,0,nullptr);effect=h;
        return 0;
    }
    int update() override {
        Vec &point=motion.pos;point=path.support_4037e0();
        if(age.current>=duration){
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points= 4000;packet.parameter4=0;animation->pool=1-side;auto &opponent=drop_sides[1-side];packet.parameter5=0;packet.parent_id=0;
                opponent.focus_gate->post(ran_extra_attack,&packet);effect.support_4cb3d0();
            }
            return 1;
        }
        if(Object *sprite=animation->lookup(effect))sprite->world=point;
        age++;return 0;
    }
};


static_assert(sizeof(EXPL14ExtraInf)==0x784);

int EXPL14Inf::begin_spell(){if(!boost){boost=1;start_attack_clock(age);group=11;return 0;}return -1;}
int EXPL14Inf::generate(ExSpawnArgs *input){
 if(pause_state->flags&0x80000)return 0;
 ExtraAttackBaseInf *child=make_flight_child<EXPL14ExtraInf>();
 child->begin(input);
 children.prepend(&child->node);return 0;
}
int EXPL14Inf::retire_children(){for(auto *p=children.first();p;p=children.next())p->object->retire();return 0;}
extern "C" __declspec(dllexport) EXOwner *pl14_wave_owner(int side){return create_wave_owner<EXPL14Inf>(side);}
