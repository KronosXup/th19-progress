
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
    int begin(const ExSpawnArgs*p) override {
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
    int begin(const ExSpawnArgs*p) override {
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
