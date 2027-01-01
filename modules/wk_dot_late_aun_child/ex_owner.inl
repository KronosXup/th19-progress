#include "request.h"
AttackSpec *AttackSpec::reset_request() {
    position.x=0;position.y=0;position.z=0;
    parameter4=0;parameter5=0;hit_points=0;mirrored=0;flags=0;
    integer0=0;integer1=0;integer2=0;integer3=0;
    real0=0.f;real1=0.f;real2=0.f;real3=0.f;real4=0.f;real5=0.f;real6=0.f;real7=0.f;
    parent_id=0;
    return this;
}

extern "C" {
extern const char boss_attack[]="BossAttack";
extern const char selected_boss_attack[]="BossAttack";
}
// Slots 6 and 7 both end at the actual virtual slot 17.
#include "extra_request.h"
#include "ex_base.inl"
struct ExQueue : HookQueue<ExtraAttackBaseInf> {
    mutable ExNode *cursor[4];
    mutable int depth;
    inline ExNode *first() const {
        if (cursor[depth] && ++depth >= 4)
            depth=3;
        auto *p=head.edges.next;
        if(p)cursor[depth]=p->edges.next;
        else cursor[depth]=nullptr;
        return p;
    }
    inline ExNode *next() const {
        auto *p=cursor[depth];
        if(p)cursor[depth]=p->edges.next;
        return p;
    }
};
class ExtraAttackCharaBaseInf;
using EXOwner=ExtraAttackCharaBaseInf;
namespace role_tasks {struct Task;}
extern "C" void *__cdecl clear_bytes(void *,int,unsigned);
class TaskInf {
public:
    virtual ~TaskInf(){}
    virtual void flag_tasks();
    virtual void unflag_tasks();
    unsigned task_flags=2;
    role_tasks::Task *logic_task{}, *field_task{};
};
class ExtraAttackInf : public TaskInf {
public:
    ExtraAttackInf() {}
    ~ExtraAttackInf() override;
    void flag_tasks() override;
    static __declspec(dllexport) int __cdecl support_50dd30(ExtraAttackInf *meter);

    __declspec(dllexport) int support_50e5a0(int player);
    void configure_count(int value,int duration);
    __declspec(dllexport) inline void support_50dd00(int amount,const Vec *at) {charge=int(unsigned(charge)+unsigned(amount));position=*at;}
    role_tasks::Task *unused_task{},*overlay_task{};
    EXOwner *spawner{};
    int charge{};
    int boss_points{},extra_points{};
    int reserve_delay{},next_delay{};
    int pending_mode{},status{};
    int cap=20,count{};
    int identifier=240;
    struct PendingTimers {
        int slots[100];
        PendingTimers() {clear_bytes(slots,0,sizeof slots);}
    } pending;
    Vec position{};
    Clock elapsed{};int side{};DropSide *context{};
    __declspec(dllexport) int support_50df40(); __declspec(dllexport) int support_50e7d0(); __declspec(dllexport) int support_50e820();
};
static_assert(__builtin_offsetof(ExtraAttackInf,side)==0x1f4);
static_assert(__builtin_offsetof(ExtraAttackBaseInf,age)==0x58 && sizeof(ExQueue)==40 && __builtin_offsetof(DropSide,role_meter)==56);
inline void start_attack_clock(Clock &timer,int n=0){ if(!(timer.flags&1)){timer.current=0;timer.fraction=0;timer.slot=0;timer.flags|=1;}timer.current=n;timer.fraction=float(n);timer.previous=int(unsigned(n)-1);}

class ExtraAttackCharaBaseInf {
public:
    ExtraAttackCharaBaseInf();
    virtual ~ExtraAttackCharaBaseInf() noexcept {effect.support_4cb3d0();}
    virtual int initialize(int n){start_attack_clock(startup,0);side=n;context=drop_sides+n;start_attack_clock(age,-1);timer=-1;return 0;}
    virtual bool charging() const{return age.current>=0;}
    virtual int set_target(const Vec *) {return 0;}
    virtual int begin_spell(){return 0;}
    virtual int extra_notice();
    virtual __declspec(dllexport) int support_50d800();
    virtual __declspec(dllexport) int support_50d740(int);
    virtual bool special() const{return false;}
    virtual bool opponent_busy() const;
    virtual int generate(ExSpawnArgs *){return 0;}
    virtual int advance_wave(){return support_50d640();}
    __declspec(dllexport) int support_50d640();
    virtual int draw_children(){for(auto *n=children.first();n;n=children.next())n->object->draw();return 0;}
    virtual __declspec(dllexport) int support_417280();
    virtual int on_cancel(){return 0;}
    virtual int on_contact(int,int){return 0;}
    virtual int retire_children(){return 0;}
    virtual __declspec(dllexport) int support_50db70(int);
    virtual int display_warning();
    Clock startup{};FlightMotion motion;
    ExQueue children;
    Clock age;
    Vec origin;
    Handle effect,warning;
    int left_id,right_id;
    int active,kind,timer,extra_level,boss_level,side;
    DropSide *context;
};
EXOwner::ExtraAttackCharaBaseInf() {
 children.head.initialize(nullptr);children.tail=&children.head;for(auto &p:children.cursor)p=nullptr;children.depth=0;
 age={};origin={};effect={};warning={};left_id=right_id=active=kind=timer=extra_level=boss_level=side=0;context=nullptr;
}
static_assert(sizeof(EXOwner)==0xd4 && __builtin_offsetof(EXOwner,side)==0xcc &&
              __builtin_offsetof(DropSide,alert)==0x18 && __builtin_offsetof(ActorPlayer,effects)==0x48);
int EXOwner::support_50db70(int attack_kind) {
    animation->pool=side;
    Bank *alert_bank=context->alert->bank;
    int id;
    if (side==0)id=attack_kind==3?17:19;
    else id=attack_kind==3?18:20;
    Handle result;
    alert_bank->support_4cb960(&result,alert_bank->number,id,nullptr,0.f,-1,4,nullptr);
    warning=result;
    Bank *effect_bank=context->player->effects;
    int effect_id=side==0?left_id:right_id;
    effect_bank->support_4cb960(&result,effect_bank->number,effect_id,nullptr,0.f,-1,4,nullptr);
    effect=result;
    animation->pool=side;
    pause_state->flags|=0x40000;
    pause_state->attack_pause=40;
    notice.enqueue(77,0);
    kind=attack_kind;
    active=1;
    timer=60;
    extra_level=context->profile->extra=bounds::clamp(context->profile->extra,0,7);
    boss_level=context->profile->boss=bounds::clamp(context->profile->boss,0,7);
    return 0;
}
int EXOwner::support_50d800() {
    if (!(pause_state->flags & 0x80000)) {
        AttackSpec request;
        request.reset_request();
        request.position=motion.pos;
        request.hit_points=200;
        request.parameter4=0;
        animation->pool=1-side;
        request.parameter5=0;
        request.parent_id=0;
        drop_sides[1-side].focus_gate->post(boss_attack,&request);
        support_50db70(4);
    }
    return 0;
}
int EXOwner::support_50d740(int selected) {
    if (!(pause_state->flags & 0x80000)) {
        AttackSpec request;
        request.reset_request();
        request.position=motion.pos;
        request.hit_points=200;
        request.parameter4=0;
        animation->pool=1-side;
        request.parameter5=0;
        request.parent_id=0;
        drop_sides[1-side].focus_gate->selection=selected;
        drop_sides[1-side].focus_gate->post(selected_boss_attack,&request);
        support_50db70(4);
    }
    return 0;
}

int EXOwner::support_50d640() {
    for(auto *node=children.first();node;node=children.next()) {
        if(node->object->update()) {
            if(!node->object->args.settled) {
                auto *meter=drop_sides[side].role_meter;
                int *p=meter->pending.slots;
                int *end=p+100;
                while(p!=end) {
                    if(!*p) {*p=meter->identifier;break;}
                    ++p;
                }
            }
            node->object->retire();
        }
    }
    return 0;
}

int EXOwner::support_417280(){for(auto *cur=children.first();cur;cur=children.next())cur->object->finish();return 0;}
class EXSeiranInf : public EXOwner {
public:
    int initialize(int n) override {EXOwner::initialize(n);left_id=0;right_id=1;return 0;}
    __declspec(dllexport) int advance_wave() override;
    int state0=0, pattern=10, phase=0, token=0;
    __declspec(dllexport) int retire_children() override; __declspec(dllexport) int generate(ExSpawnArgs *) override;
    __declspec(dllexport) int set_target(const Vec *where) override {
        if(!phase){
            start_attack_clock(age);
            origin=*where;
            pattern=10;
        }
        return 0;
    }
    __declspec(dllexport) int begin_spell() override {
        start_attack_clock(age);
        pattern = 11;
        phase = 1;
        notice.queue_at(49,side == 0 ? -100.f : 100.f);
        return 0;
    }
};
static_assert(__builtin_offsetof(EXSeiranInf,pattern)==0xd8 && __builtin_offsetof(EXSeiranInf,phase)==0xdc);

class EXNazrinInf : public EXOwner {
public:
    int initialize(int n) override {EXOwner::initialize(n);left_id=0;right_id=1;return 0;}
    int set_target(const Vec *) override;
    int begin_spell() override;
    Handle search_sprite{}; int pattern=10, searching=0; unsigned field_token=0;
    __declspec(dllexport) int advance_wave() override;
    __declspec(dllexport) int retire_children() override; __declspec(dllexport) int generate(ExSpawnArgs *) override; };
