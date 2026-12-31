
extern "C" const char ran_extra_attack[]="ExAttack";
class EXRanExtraInf final : public ExtraAttackBaseInf {
    int mark;
    static Vec screen(const Vec& w,int side){float dx=side==0?-296.f/2.f-8.f:296.f/2.f+8.f;return {(w.x+320.f+dx)*magnification,(w.y+16.f)*magnification,0.f};}
public:
    EXRanExtraInf():mark(0){}
    int finish() override {animation->show(&image);return 0;}
    int retire() override {node.detach();this->~EXRanExtraInf();return_storage(this);return 0;}
    int begin(const ExSpawnArgs*p) override {
        ExtraAttackBaseInf::begin(p);age.assign(0);duration=50+rng1.support_401960()%40;original=p->destination;
        motion.pos=screen(p->source,p->side);end=screen(p->destination,1-p->side);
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
                packet.amount=200;packet.u=0;animation->pool=1-side;packet.v=0;packet.flags=0;
                drop_sides[1-side].focus_gate->post(ran_extra_attack,&packet);
            }
            return 1;
        }
        image.world=position;
        if(image.advance())return 1;
        image.stretch.x=magnification*.8f;image.stretch.y=magnification*.8f;
        image.size_dirty=1;image.alpha_value=192;age++;return 0;
    }
};
static_assert(sizeof(EXRanExtraInf)==0x780 && __builtin_offsetof(EnemyManager,script_banks)+3*sizeof(Bank*)==0x4adc);
extern "C" __declspec(dllexport) ExtraAttackBaseInf *place_ran_extra(void*p){return ::new(p) EXRanExtraInf();}
