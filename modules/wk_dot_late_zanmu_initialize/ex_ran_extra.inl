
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

extern "C" const char tanuki_west[]="ExAttackW",tanuki_middle[]="ExAttackO",tanuki_east[]="ExAttackE";
extern "C" const char* const mamizou_paths[3]={tanuki_west,tanuki_middle,tanuki_east};
class EXMamizouExtraInf final : public ExtraAttackBaseInf {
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
        Bank *bank=enemies(1-side)->script_banks[3];Handle h;bank->support_4cb960(&h,bank->number,13,&motion.pos,0.f,-1,0,nullptr);effect=h;
        return 0;
    }
    int update() override {
        Vec &point=motion.pos;point=path.support_4037e0();
        if(age.current>=duration){
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points= 200;packet.parameter4=0;animation->pool=1-side;packet.parameter5=0;packet.parent_id=0;
                drop_sides[1-side].focus_gate->post(mamizou_paths[mark],&packet);effect.support_4cb3d0();
            }
            return 1;
        }
        if(Object *sprite=animation->lookup(effect))sprite->world=point;
        age++;return 0;
    }
};

static_assert(sizeof(EXMamizouExtraInf)==0x784);
extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_mamizou_extra(void*p){return ::new(p) EXMamizouExtraInf;}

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

// Existing staged player-power service boundary, observable by callers.
extern "C" { ActorPlayer *volatile power_request; }
void ActorPlayer::refresh_power(int) {power_request=this;}
struct PowerDuration:Clock {inline int tick(){
    if(slot>=1)slot=0;
    float *speed=speed_slots[slot];previous=current;float result;
    if(speed && !(*speed>.99f && *speed<1.01f)){
        float step=*speed * -1.0f;
        result=step+fraction;
    }else result=fraction-1.0f;
    current=int(result);fraction=result;return current;
 }};
class EXRanInf: public EXOwner {
public:
    Handle effect_handle{};int pattern=10,phase=0,token=0,generated=0,limit=30;
    PowerDuration duration{};
    int initialize(int n) override {
        EXOwner::initialize(n);left_id=0;right_id=1;
        std::array<int,4> values={30,30,30,30};
        ExtraAttackInf *meter=context->role_meter;meter->configure_count(values[score.level_value()],240);return 0;
    }
    int set_target(const Vec* p) override{
        if(!phase){start_attack_clock(age);origin=*p;pattern=10;}return 0;
    }
    bool special()const override{return duration.current>0;}
    int begin_spell() override {
        if(duration.current>0)return 1;
        origin=context->player->position;auto *player=static_cast<BombPilot*>(context->player);
        player->fixed_x=int(origin.x*128.f);player->fixed_y=int(origin.y*128.f);
        context->profile->power=400;context->player->refresh_power(0);
        notice.enqueue(13,int((side==0?-100.f:100.f)*1000.f/192.f));start_attack_clock(duration,600);return 0;
    }
    int generate(ExSpawnArgs *input) override {
        if(pause_state->flags&0x80000)return 0;
        ExtraAttackBaseInf *child=make_flight_child<EXRanExtraInf>();child->begin(input);children.prepend(&child->node);return 0;
    }
    int retire_children() override {for(auto*p=children.first();p;p=children.next())p->object->retire();return 0;}
    __declspec(dllexport) int advance_wave() override;
};
extern "C" const int prices_ran[4]={75,65,65,55};
int EXRanInf::advance_wave(){
 while(consume_wave(context->role_meter,prices_ran)){
    ExSpawnArgs request;request.prepare_choice();request.side=side;request.source=context->role_meter->position;
    switch(generated%11){
    case 0:case 3:case 7:request.destination.x=(296.f-32.f)*unit_spread(rng1)/2.f;request.destination.y=0.f;break;
    case 4:case 8:request.destination.x=(296.f-32.f)*unit_spread(rng1)/2.f;request.destination.y=448.f;break;
    case 1:case 6:case 9:request.destination.x=-296.f/2.f;request.destination.y=(448.f-32.f)*unit_vertical(rng1)+16.f;break;
    case 2:case 5:case 10:request.destination.x=296.f/2.f;request.destination.y=(448.f-32.f)*unit_vertical(rng1)+16.f;break;
    }
    request.variant=1;context->role_meter->spawner->generate(&request);++generated;
 }
 if(duration.current>0){if(duration.tick()<=0){context->profile->power=200;context->player->refresh_power(0);}}
 if(age.current>=0){
    if(!duration.current){
      if(age.current<50) static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(age.current,0,pattern);
    age++;if(age.current>60){Clock&time=age;if(!(time.flags&1)){time.current=0;time.fraction=0.f;time.slot=0;time.flags|=1;}time.current=-1;time.fraction=-1.f;time.previous=-2;}
    }else{
      if(age.current<50) static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(age.current,0,pattern+1);
    age++;if(age.current>60){Clock&time=age;if(!(time.flags&1)){time.current=0;time.fraction=0.f;time.slot=0;time.flags|=1;}time.current=-1;time.fraction=-1.f;time.previous=-2;}
    }
 }
 support_50d640();return 0;
}
static_assert(sizeof(EXRanInf)==0x100 && __builtin_offsetof(EXRanInf,duration)==0xec);
extern "C" __declspec(dllexport) EXOwner *ran_wave_owner(int side){return create_wave_owner<EXRanInf>(side);}

class EXSanaeInf : public EXOwner {
public:
    Handle effect_handle{}; int pattern=10,phase=0,token=0,generated=0;
    int initialize(int n) override {EXOwner::initialize(n);left_id=0;right_id=1;return 0;}
    int set_target(const Vec*p) override {if(!phase){start_attack_clock(age);origin=*p;pattern=10;}return 0;}
    int begin_spell() override {
        start_attack_clock(age);pattern=11;origin=context->player->position;
        auto* p=static_cast<BombPilot*>(context->player);p->fixed_x=int(origin.x*128.f);p->fixed_y=int(origin.y*128.f);phase=1;return 0;
    }
    int retire_children() override {for(auto *p=children.first();p;p=children.next())p->object->retire();return 0;}
    int generate(ExSpawnArgs *input) override {
        if(pause_state->flags&0x80000)return 0;
        ExtraAttackBaseInf *child=make_flight_child<EXSanaeExtraInf>();child->begin(input);children.prepend(&child->node);return 0;
    }
    __declspec(dllexport)int advance_wave() override;
};
extern "C" const int prices_sanae[4]={100,90,90,80};
int EXSanaeInf::advance_wave(){
  while(consume_wave(context->role_meter,prices_sanae)){
    ExSpawnArgs request;request.prepare_choice();request.side=side;request.source=context->role_meter->position;
    float x,y;
    if(generated&1){ x=296.f/2.f-unit_vertical(rng1)*32.f-request.destination.x; y=unit_vertical(rng1)*20.f; }
    else { x=unit_vertical(rng1)*32.f-296.f/2.f+request.destination.x; y=unit_vertical(rng1)*20.f; }
    request.destination={x,y,0.f}; request.variant=1;context->role_meter->spawner->generate(&request);++generated;
  }
  if(age.current>=0){
    if(!phase){if(age.current<30)static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(age.current,0,pattern);
      age++;if(age.current>40){start_attack_clock(age,-1);phase=0;}}
    else{if(age.current<60)static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(age.current,0,pattern);
      age++;if(age.current>70){start_attack_clock(age,-1);phase=0;}}
  }
  support_50d640();return 0;
}
static_assert(sizeof(EXSanaeInf)==0xe8);
extern "C" __declspec(dllexport) EXOwner *sanae_wave_owner(int side){return create_wave_owner<EXSanaeInf>(side);}
class EXAunExtraInf final : public ExtraAttackBaseInf {

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    int draw() override {return 0;}
    int finish() override {animation->show(&image);return 0;}
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override;
    int update() override {
        Vec &position=motion.pos;position=path.support_4037e0();
        if(age.current>=duration) {
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();const int opponent=1-side;packet.position=args.destination;
                packet.hit_points=200;packet.parameter4=0;animation->pool=opponent;packet.parameter5=0;packet.parent_id=0;
                notice.queue_at(62,side==1?-100.f:100.f);
                auto& remote=drop_sides[1-side];FocusGate *receiver=remote.focus_gate;receiver->post(ran_extra_attack,&packet);
            }
        } else {
            image.world=position;
            if (image.advance()==0) {
                
                const float z=magnification;image.stretch.x=z*.8f;image.stretch.y=z*.8f;image.size_dirty=1;image.alpha_value=192;age++;return 0;
            }
        }
        return 1;
    }
};

extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_aun_extra(void*p){return ::new(p) EXAunExtraInf;}

int EXAunExtraInf::begin(const ExSpawnArgs*p) {
        ExtraAttackBaseInf::begin(p);start(age);duration=60+rng1.support_401960()%100;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        Vec launch,arrive;launch.x=unit_spread(rng1)*100.f;launch.y=-400.f;launch.z=0.f;
        arrive.x=unit_spread(rng1)*100.f;arrive.y=100.f;arrive.z=0.f;
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        set_endpoints(path,duration,motion.pos,end);
        auto &outgoing=path.a;outgoing=launch;auto &incoming=path.b;incoming=arrive;start(path.time);
        image.support_404cf0();image.actor_data=&args;
        enemies(1-side)->script_banks[3]->support_4c19c0(&image,17);
        return 0;
    }

class EXAunInf:public EXOwner {
public:
  int pattern=10,phase=0;
  int initialize(int n) override {
    EXOwner::initialize(n);left_id=0;right_id=1;std::array<int,4> counts={30,30,30,30};
    auto *meter=context->role_meter;meter->configure_count(counts[score.level_value()],240);return 0;
  }
  int set_target(const Vec *p) override {if(!phase){start_attack_clock(age);origin=*p;pattern=10;}return 0;}
  int begin_spell() override {start_attack_clock(age);pattern=11;phase=1;static_cast<BombPilot*>(context->player)->protection.assign(90);return 0;}
  int generate(ExSpawnArgs *input)override{return begin_opposing_flight<EXAunExtraInf,200,40>(*this,input);}
  int retire_children() override {for(auto*p=children.first();p;p=children.next())p->object->retire();return 0;}
  __declspec(dllexport)int advance_wave() override;
};
static_assert(sizeof(EXAunInf)==0xdc);
extern "C" const int aun_prices[4]={50,45,45,40};
extern "C" __declspec(dllexport) EXOwner *aun_wave_owner(int side){
  debug_memory_resource storage;std::pmr::polymorphic_allocator<EXAunInf> pool(&storage);
  auto *mem=pool.allocate(1);auto* base_bytes=reinterpret_cast<unsigned char*>(mem)+sizeof(void*);clear_bytes(base_bytes,0,sizeof(EXOwner)-sizeof(void*));auto*p=::new(mem) EXAunInf;if(p)p->initialize(side);return p;
}
int EXAunInf::advance_wave() {
    while(consume_wave(context->role_meter,aun_prices)){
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
            if(age.current<90)
                static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(age.current,0,pattern);
            age++;
            if(age.current>100){Clock &time=age;start_attack_clock(time,-1);phase=0;}
        }
    }
    support_50d640();
    return 0;
}

extern "C" const char main_ex_attack[]="ExtraAttack00";
class EXOnmyoInf final : public ExtraAttackBaseInf {

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    int draw() override {return 0;}
    int finish() override {animation->show(&image);return 0;}
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override;
    int update() override {
        Vec &position=motion.pos;position=path.support_4037e0();
        if(age.current>=duration) {
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();const int opponent=1-side;packet.position=args.destination;
                packet.hit_points=200;packet.parameter4=0;animation->pool=opponent;packet.parameter5=0;packet.parent_id=0;
                
                auto& remote=drop_sides[1-side];FocusGate *receiver=remote.focus_gate;receiver->post(main_ex_attack,&packet);
            }
        } else {
            image.world=position;
            if (image.advance()==0) {
                
                const float z=magnification;image.stretch.x=z*.8f;image.stretch.y=z*.8f;image.size_dirty=1;image.alpha_value=192;age++;return 0;
            }
        }
        return 1;
    }
};


extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_onmyo_extra(void*p){return ::new(p) EXOnmyoInf;}
int EXOnmyoInf::begin(const ExSpawnArgs*p) {
        ExtraAttackBaseInf::begin(p);start(age);duration=60+rng1.support_401960()%100;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        set_endpoints(path,duration,motion.pos,end);
        path.a={unit_spread(rng1)*100.f,-400.f,0.f};
        path.b={unit_spread(rng1)*100.f,100.f,0.f};
        start(path.time);
        image.support_404cf0();image.actor_data=&args;
        image.callback=5;
        drop_sides[side].view->items->support_4c19c0(&image,trajectory_set[args.mode].animation);
        const float scale=magnification; const float w=scale*.8f,h=scale*.8f; image.stretch.x=w;image.stretch.y=h;image.size_dirty=1;image.red=128;image.green=128;image.blue=255;image.alpha_value=128;
        return 0;
    }


class EXLaserInf final : public ExtraAttackBaseInf {

    static inline const float &screen_scale(){return magnification;}
    static void screen(Vec& out,const Vec& w,int side){
        const float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;
        out.x=w.x+320.f+dx;out.y=w.y+16.f;out.z=0.f;
        out.x*=screen_scale();out.y*=screen_scale();
    }
static void set_endpoints(VectorLine& l,int duration,const Vec& start,const Vec& finish){l.frames=duration;l.method=8;l.first=start;l.last=finish;}
public:

    int draw() override {return 0;}
    int finish() override {animation->show(&image);return 0;}
    int retire() override {node.detach();dispose_extra(this);return 0;}
    int begin(const ExSpawnArgs*p) override;
    int update() override {
        Vec &position=motion.pos;position=path.support_4037e0();
        if(age.current>=duration) {
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();const int opponent=1-side;packet.position=args.destination;
                packet.hit_points=200;packet.parameter4=0;animation->pool=opponent;packet.parameter5=0;packet.parent_id=0;
                
                auto& remote=drop_sides[1-side];FocusGate *receiver=remote.focus_gate;receiver->post(main_ex_attack,&packet);
            }
        } else {
            image.world=position;
            if (image.advance()==0) {
                
                const float z=magnification;image.stretch.x=z*.8f;image.stretch.y=z*.8f;image.size_dirty=1;image.alpha_value=192;age++;return 0;
            }
        }
        return 1;
    }
};


extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_laser_extra(void*p){return ::new(p) EXLaserInf;}
int EXLaserInf::begin(const ExSpawnArgs*p) {
        ExtraAttackBaseInf::begin(p);start(age);duration=60+rng1.support_401960()%100;original=p->destination;
        screen(motion.pos,p->source,p->side);screen(end,p->destination,1-p->side);
        Vec launch,arrive;launch.x=unit_spread(rng1)*100.f;launch.y=-400.f;launch.z=0.f;
        arrive.x=unit_spread(rng1)*100.f;arrive.y=100.f;arrive.z=0.f;
        if(p->override_tangents){launch=p->tangent_a;arrive=p->tangent_b;}
        set_endpoints(path,duration,motion.pos,end);
        auto &outgoing=path.a;outgoing=launch;auto &incoming=path.b;incoming=arrive;start(path.time);
        image.support_404cf0();image.actor_data=&args;
        drop_sides[side].view->items->support_4c19c0(&image,63);
        const float scale=magnification; const float w=scale*.8f,h=scale*.8f; image.stretch.x=w;image.stretch.y=h;image.size_dirty=1;image.red=128;image.green=128;image.blue=255;image.alpha_value=128;
        return 0;
    }


class EXReimuInf:public EXOwner {
public: bool special() const override {for(auto* n=children.first();n;n=children.next())if(n->object->args.mark==1)return true;return false;}
public:
    int initialize(int n)override{EXOwner::initialize(n);left_id=0;right_id=1;return 0;}
    int set_target(const Vec *p)override{start_attack_clock(age);origin=*p;return 0;}
    int retire_children()override{for(auto *n=children.first();n;n=children.next())n->object->retire();return 0;}
    int generate(ExSpawnArgs* input)override {if(pause_state->flags&0x80000)return 0; ExtraAttackBaseInf* child=make_flight_child<EXOnmyoInf>();child->begin(input);children.prepend(&child->node);return 0;}
    __declspec(dllexport)int advance_wave()override;
};
extern "C" const int reimu_prices[4]={100,90,90,80};
int EXReimuInf::advance_wave() {
    while(consume_wave(context->role_meter,reimu_prices)){
        ExSpawnArgs request;
        request.source.x=0.f;request.source.y=0.f;request.source.z=0.f;
        auto *bytes=reinterpret_cast<unsigned char*>(&request);
        constexpr auto first=__builtin_offsetof(ExSpawnArgs,tangent_a);
        memset(bytes+first,0,__builtin_offsetof(ExSpawnArgs,policy)-first);
        request.policy=0; request.mode=0;request.mark=0;request.override_tangents=0;request.settled=0;
        request.side=side;
        request.source=context->role_meter->position;
        request.destination=target_in_lane(spread_x(rng1,160.f),spread_y(rng1,60.f),0.f);
        request.mode=44;request.variant=1;
        context->role_meter->spawner->generate(&request);
    }
    if(age.current>=0){
        static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(age.current,0,10);
        age++;if(age.current>20)start_attack_clock(age,-1);
    }
    support_50d640();return 0;
}
extern "C" __declspec(dllexport) EXOwner *reimu_wave_owner(int side){debug_memory_resource storage;std::pmr::polymorphic_allocator<EXReimuInf> pool(&storage);auto *p=pool.allocate(1);clear_bytes(reinterpret_cast<unsigned char*>(p)+sizeof(void*),0,sizeof(EXOwner)-sizeof(void*));auto *o=::new(p) EXReimuInf;if(o)o->initialize(side);return o;}
class EXMarisaInf:public EXOwner {
public:
    int enhanced=0;
    int initialize(int n)override{EXOwner::initialize(n);left_id=0;right_id=1;enhanced=0;return 0;}
    int set_target(const Vec *p)override{start_attack_clock(age);origin=*p;return 0;}
    int retire_children()override{for(auto *n=children.first();n;n=children.next())n->object->retire();return 0;}
    int generate(ExSpawnArgs* input)override {if(pause_state->flags&0x80000)return 0; ExtraAttackBaseInf* child=make_flight_child<EXLaserInf>();input->destination.x=unit_spread(rng1)*120.f; input->destination.y=448.f;child->begin(input);children.prepend(&child->node);return 0;}
    __declspec(dllexport)int advance_wave()override;
};
extern "C" const int marisa_prices[4]={100,90,90,80};
int EXMarisaInf::advance_wave() {
    while(consume_wave(context->role_meter,marisa_prices)){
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
        if(age.current==0){static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(0,0,10);
              if(enhanced==1){static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(0,0,11);enhanced=0;}}
        age++;if(age.current>20)start_attack_clock(age,-1);
    }
    support_50d640();return 0;
}
extern "C" __declspec(dllexport) EXOwner *marisa_wave_owner(int side){debug_memory_resource storage;std::pmr::polymorphic_allocator<EXMarisaInf> pool(&storage);auto *p=pool.allocate(1);clear_bytes(reinterpret_cast<unsigned char*>(p)+sizeof(void*),0,sizeof(EXOwner)-sizeof(void*));auto *o=::new(p) EXMarisaInf;if(o)o->initialize(side);return o;}

class EXPL18ExtraInf final : public ExtraAttackBaseInf {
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



extern "C" const int prices_zanmu[4]={100,90,90,80};
extern "C" const char zanmu_pure[]="GhostPure2";
extern "C" const char zanmu_pure_third[]="GhostPure2b";
extern "C" const char zanmu_ordinary[]="GhostPure2G";
class EXPL18Inf : public EXOwner {
public:
    struct RadiusCurve : FloatLine { RadiusCurve(){time.previous=0;time.current=0;time.fraction=0;time.slot=0;first=last=a=b=current=0.f;time.flags=0;frames=method=0;} }; RadiusCurve scale; float radius{};Vec center{};Handle field{};
    int group=10, enchantment=0, waves=0, pattern=0, future=0, converted=0;
    int initialize(int n) override {
        EXOwner::initialize(n);left_id=0;right_id=1;
        std::array<int,4> values={8,10,12,16};
        ExtraAttackInf *meter=context->role_meter;
        meter->configure_count(values[score.level_value()],300);return 0;
    }
    bool special()const override {return enchantment>0;}
    int set_target(const Vec* p) override {
        if(!enchantment && age.current<0){start_attack_clock(age);origin=*p;group=10;}return 0;
    }
    int begin_spell() override {
        if(!enchantment){
        enchantment=1;start(age,0);
        Handle created;Bank* bank=context->player->bank;
        create_at_layer(bank,&created,bank->number,{10,-1});Manager *manager=animation;field=created;
        if(auto *o=manager->lookup(field))o->world=context->player->position;
        scale.frames=90;scale.method=4;scale.first=1.f;scale.last=320.f;scale.current=1.f;
        start(scale.time,0);center=context->player->position;return 0;}return -1;
    }
    int generate(ExSpawnArgs *p)override{
        if(pause_state->flags&0x80000)return 0;
        ExtraAttackBaseInf *child=make_flight_child<EXPL18ExtraInf>();
        child->begin(p);children.prepend(&child->node);return 0;
    }
    int retire_children()override{for(auto *n=children.first();n;n=children.next())n->object->retire();return 0;}
    __declspec(dllexport) int advance_wave()override;
};
static_assert(sizeof(EXPL18Inf)==0x130 && sizeof(EXPL18ExtraInf)==0x784
    && __builtin_offsetof(EXPL18Inf,field)==0x114 && __builtin_offsetof(EXPL18Inf,converted)==0x12c);
// A newly armed game clock starts before any valid game frame.
static inline void assign_field_clock(Clock &clock, int value) {
    if(!(clock.flags&1)){
        clock.current=0;clock.previous=-999999;clock.fraction=0.f;clock.slot=0;clock.flags|=1;
    }
    clock.current=value;clock.fraction=float(value);clock.previous=int(unsigned(value)-1);
}
int EXPL18Inf::advance_wave(){
    while(consume_wave(context->role_meter,prices_zanmu)){
        ExSpawnArgs p;p.prepare_choice();p.side=side;p.source=context->role_meter->position;
        switch(pattern%3){
        case 0:
            p.destination.x=128.f*unit_spread(rng1);
            p.destination.y=32.f*unit_vertical(rng1);
            context->role_meter->spawner->generate(&p);break;
        case 1:
            p.destination.x=16.f*unit_vertical(rng1)-159.f;
            p.destination.y=160.f*unit_vertical(rng1)+100.f;
            context->role_meter->spawner->generate(&p);break;
        case 2:
            p.destination.x=159.f-16.f*unit_vertical(rng1);
            p.destination.y=160.f*unit_vertical(rng1)+100.f;
            context->role_meter->spawner->generate(&p);break;
        }
        ++pattern;++waves;
    }
    if(age.current>=0){
        if(!enchantment){
            if(age.current<90)static_cast<ShootingPlayer*>(context->player)->shots.support_54f990(age.current,age.current,group);
            age++;if(age.current>100)start_attack_clock(age,-1);
        }else{
            float r=scale.support_402c30();Manager *images=animation;radius=r;if(auto* sprite=images->lookup(field)){sprite->stretch.x=radius;sprite->stretch.y=1.f;}
            age++;
            auto *mgr=static_cast<EnemyManager*>(context->focus_gate);
            Enemy* enemy=mgr->first_enemy();
            while(enemy){
                mgr=static_cast<EnemyManager*>(context->focus_gate);auto *node=mgr->list.next();
                auto *next=node?node->item:nullptr;
                if(enemy->flag(28) || enemy->rank_bits()){
                    if(enemy->flag(9)||enemy->flag(23)){enemy=next;continue;}
                    const float dy=center.y-enemy->position.y; const float dx=center.x-enemy->position.x;
                    if(dx*dx+dy*dy<radius*radius){
                        GhostSpawnRequest request;request.position=enemy->position;
                        request.hit_points=100;request.parameter4=0;request.parameter5=0;request.parent_id=0;
                        if(enemy->flag(28)){
                            if(converted%3)context->focus_gate->post(zanmu_pure,&request);else context->focus_gate->post(zanmu_pure_third,&request);++converted;
                        }else context->focus_gate->post(zanmu_ordinary,&request);
                        enemy->flags|=0x200;
                    }
                }
                enemy=next;
            }
            static_cast<EnemyManager*>(context->focus_gate)->list.finish();
            context->view->erase_at(&motion.pos,radius*.2f,0,99999,0);
            context->lasers->support_530c60(&motion.pos,radius*.2f,0,1);
            if(age.current>=90){assign_field_clock(age,-1);enchantment=0;field.support_4cb3d0();}
        }
    }
    support_50d640();return 0;
}
extern "C" __declspec(dllexport) EXOwner *zanmu_wave_owner(int side){return create_wave_owner<EXPL18Inf>(side);}

int EXTsukasaInf::generate(ExSpawnArgs *input){
    if(pause_state->flags&0x80000)return 0;
    ExtraAttackBaseInf *next=make_flight_child<EXTsukasaExtraInf>();next->begin(input);children.prepend(&next->node);return 0;
}
extern "C" __declspec(dllexport) EXOwner *tsukasa_wave_owner(int side){EXTsukasaInf *p;{debug_memory_resource mem;std::pmr::polymorphic_allocator<EXTsukasaInf> pool(&mem);p=pool.new_object<EXTsukasaInf>();}if(p)p->initialize(side);return p;}
static_assert(sizeof(EXTsukasaInf)==0x134);

int EXMamizouInf::generate(ExSpawnArgs *args) {
    if(pause_state->flags&0x80000)return 0;
    ExtraAttackBaseInf *child=make_flight_child<EXMamizouExtraInf>();child->begin(args);children.prepend(&child->node);return 0;
}
extern "C" __declspec(dllexport) EXOwner *mamizou_wave_owner(int side) {
   EXMamizouInf *owner;
   {debug_memory_resource storage;std::pmr::polymorphic_allocator<EXMamizouInf> pool(&storage);owner=pool.new_object<EXMamizouInf>();}
   if(owner)owner->initialize(side);return owner;
}
class EXPL15ExtraInf final : public ExtraAttackBaseInf {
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


static_assert(sizeof(EXPL15ExtraInf)==0x784);

int EXPL15Inf::begin_spell(){if(!boost){boost=1;start_attack_clock(age);group=11;return 0;}return -1;}
int EXPL15Inf::generate(ExSpawnArgs *input){
 if(pause_state->flags&0x80000)return 0;
 ExtraAttackBaseInf *child=make_flight_child<EXPL15ExtraInf>();
 child->begin(input);
 children.prepend(&child->node);return 0;
}
int EXPL15Inf::retire_children(){for(auto *p=children.first();p;p=children.next())p->object->retire();return 0;}
extern "C" __declspec(dllexport) EXOwner *pl15_wave_owner(int side){EXPL15Inf *owner;
 {debug_memory_resource storage;std::pmr::polymorphic_allocator<EXPL15Inf> pool(&storage);owner=pool.new_object<EXPL15Inf>();}
 if(owner)owner->initialize(side);return owner;}

class EXPL17ExtraInf final : public ExtraAttackBaseInf {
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


static_assert(sizeof(EXPL17ExtraInf)==0x784);

int EXPL17Inf::begin_spell(){if(!boost){boost=1;start_attack_clock(age);group=11;return 0;}return -1;}
int EXPL17Inf::generate(ExSpawnArgs *input){
 if(pause_state->flags&0x80000)return 0;
 ExtraAttackBaseInf *child=make_flight_child<EXPL17ExtraInf>();
 child->begin(input);
 children.prepend(&child->node);return 0;
}
int EXPL17Inf::retire_children(){for(auto *p=children.first();p;p=children.next())p->object->retire();return 0;}
extern "C" __declspec(dllexport) EXOwner *pl17_wave_owner(int side){EXPL17Inf *owner;
 {debug_memory_resource storage;std::pmr::polymorphic_allocator<EXPL17Inf> pool(&storage);owner=pool.new_object<EXPL17Inf>();}
 if(owner)owner->initialize(side);return owner;}


class EXOrinExtraInf final : public ExtraAttackBaseInf {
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
        Bank *bank=enemies(1-side)->script_banks[3];Handle h;bank->support_4cb960(&h,bank->number,31,&motion.pos,0.f,-1,0,nullptr);effect=h;if(auto *sprite=effect.support_4d0990())sprite->scale=6;
        return 0;
    }
    int update() override {
        Vec &point=motion.pos;point=path.support_4037e0();
        if(age.current>=duration){
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points= 200;packet.parameter4=0;animation->pool=1-side;auto &opponent=drop_sides[1-side];packet.parameter5=0;packet.parent_id=0;
                opponent.focus_gate->post(ran_extra_attack,&packet);effect.support_4cb3d0();
            }
            return 1;
        }
        if(Object *sprite=animation->lookup(effect))sprite->world=point;
        age++;return 0;
    }
};



static_assert(sizeof(EXOrinExtraInf)==0x780);

class EXYachieExtraInf final : public ExtraAttackBaseInf {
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
        Bank *bank=enemies(1-side)->script_banks[3];Handle h;bank->support_4cb960(&h,bank->number,14,&motion.pos,0.f,-1,0,nullptr);effect=h;
        return 0;
    }
    int update() override {
        Vec &point=motion.pos;point=path.support_4037e0();
        if(age.current>=duration){
            if(!(pause_state->flags&0x80000)){
                AttackSpec packet;packet.reset_request();packet.position=args.destination;
                packet.hit_points= 2400;packet.parameter4=0;animation->pool=1-side;auto &opponent=drop_sides[1-side];packet.parameter5=0;packet.parent_id=0;
                opponent.focus_gate->post(ran_extra_attack,&packet);effect.support_4cb3d0();
            }
            return 1;
        }
        if(Object *sprite=animation->lookup(effect))sprite->world=point;
        age++;return 0;
    }
};



static_assert(sizeof(EXYachieExtraInf)==0x784);

int EXOrinInf::generate(ExSpawnArgs *input){if(pause_state->flags&0x80000)return 0;ExtraAttackBaseInf *child=make_flight_child<EXOrinExtraInf>();child->begin(input);children.prepend(&child->node);return 0;}
int EXOrinInf::retire_children(){for(auto *p=children.first();p;p=children.next())p->object->retire();return 0;}
extern "C" __declspec(dllexport) EXOwner *orin_wave_owner(int side){EXOrinInf *owner;{debug_memory_resource storage;std::pmr::polymorphic_allocator<EXOrinInf> pool(&storage);owner=pool.new_object<EXOrinInf>();}if(owner)owner->initialize(side);return owner;}

int EXYachieInf::generate(ExSpawnArgs *input){if(pause_state->flags&0x80000)return 0;ExtraAttackBaseInf *child=make_flight_child<EXYachieExtraInf>();child->begin(input);children.prepend(&child->node);return 0;}
int EXYachieInf::retire_children(){for(auto *p=children.first();p;p=children.next())p->object->retire();return 0;}
extern "C" __declspec(dllexport) EXOwner *yachie_wave_owner(int side){EXYachieInf *owner;{debug_memory_resource storage;std::pmr::polymorphic_allocator<EXYachieInf> pool(&storage);owner=pool.new_object<EXYachieInf>();}if(owner)owner->initialize(side);return owner;}

int EXToutetsuInf::generate(ExSpawnArgs *input){if(pause_state->flags&0x80000)return 0;ExtraAttackBaseInf *child=make_flight_child<EXToutetsuExtraInf>();child->begin(input);children.prepend(&child->node);return 0;}
int EXToutetsuInf::retire_children(){for(auto *p=children.first();p;p=children.next())p->object->retire();return 0;}
extern "C" __declspec(dllexport) EXOwner *toutetsu_wave_owner(int side){EXToutetsuInf *owner;{debug_memory_resource storage;std::pmr::polymorphic_allocator<EXToutetsuInf> pool(&storage);owner=pool.new_object<EXToutetsuInf>();}if(owner)owner->initialize(side);return owner;}
