struct Node {
    void *object;
    Node *next, *previous;
    void *owner;
};
// Intrusive link owners and the shared twenty-byte timer follow the live projectile layout.
struct LaserProgram {int cursor,count; unsigned active_low,active_high; bool busy() const{return (active_low|active_high)!=0;}};
struct LaserCommand {
    unsigned leading[2];int value;unsigned arguments[3],flags;int independent;unsigned trailing[3];
    unsigned long long type() const {
        return flags & 0x40000000u ? static_cast<unsigned long long>(flags & ~0x40000000u)<<32 : flags;
    }
};
static_assert(sizeof(LaserCommand)==44 && sizeof(LaserProgram)==16);
class LaserDataInf { public:
    virtual void place(const Vec& p) { location=p; }
    virtual void offset_position(float,Vec*) {}
    virtual void update() {}
    virtual void persistent(unsigned) {}
    virtual int reserved4(void*) {return 0;}
    virtual int initialize(void*) {return 0;}
    virtual int reserved6(){return 0;}
    virtual int reserved7(){return 0;}
    virtual int reserved8(){return 0;}
    virtual int detach();
    virtual int reserved10(int,int,int,int,int,int){return 0;}
    virtual int contact11(const Vec*,const Vec*,float,int,int){return 0;}
    virtual int contact(const Vec*,float,int,int){return 0;}
    virtual int contact13(const Vec*,float,float,int,int,int){return 0;}
    virtual int reserved14(int,int){return 0;}
    virtual int contact15(const Vec*,float,float,float,int,int){return 0;}
    virtual int contact16(const Vec*,float,float,float,int,int,int){return 0;}
    virtual int cancel(int,int){return 0;}
    virtual int reserved18(int,int,int,int){return 0;}
    virtual int reserved19(int,int){return 0;}
    virtual int reserved20(void*){return 0;}
    virtual int reserved21(){return 0;}
    virtual int reserved22(){return 0;}
    virtual int reserved23(){return 0;}
    virtual int reserved24(){return 0;}
    virtual int reserved25(){return 0;}
    virtual int reserved26(){return 0;}
    virtual int reserved27(){return 0;}
    virtual int reserved28(){return 0;}
    virtual int reserved29(){return 0;}
    virtual int reserved30(){return 0;}
    virtual int reserved31(){return 0;}
    virtual int reserved32(){return 0;}
    virtual int reserved33(){return 0;}
    virtual ~LaserDataInf();
    unsigned category;
    Hook<LaserDataInf> link;
    int field, state;
    int kind;u8 before_location[0x60-0x24];Vec location;Vec velocity;float angle,length,width,rate,offset;u8 to_resource[0x94-0x8c];int resource;u8 to_program[0x818-0x98];LaserProgram program;u8 to_inhibit[0x85c-0x828];int inhibit;u8 to_storage[0x868-0x860]; void *storage; u8 before_profile[0x878-0x86c];int profile,side_index;DropSide* side;unsigned tail_word;
    void assign_side(int n){side_index=n;side=&drop_sides[n];}
};
static_assert(sizeof(LaserDataInf)==0x888);
#include <mutex>
// std::mutex::lock uses std::_Throw_Cpp_error in the stock headers.
// As in the rest of the harness, OS exception transport is an observation boundary.
inline void acquire_laser_storage(Lock &m) {
    if(enter(&m))std::_Throw_Cpp_error(5);
    if(m.depth==0x7fffffff){--m.depth;std::_Throw_Cpp_error(6);}
}
LaserDataInf::~LaserDataInf(){
    if(void *p=storage){acquire_laser_storage(allocation_guard);::operator delete(p);leave(&allocation_guard);storage=nullptr;}
}
struct Chain {
    Node root;
    Node *last;
    Node *next[4];
    int depth;
    inline Node *begin() {
        if (next[depth] && ++depth >= 4)
            depth = 3;
        int index = depth;
        Node *first = root.next;
        if (first)
            next[index] = first->next;
        else
            next[index] = nullptr;
        return first;
    }
    inline Node *advance() {
        int index = depth;
        Node *p = next[index];
        if (p)
            next[index] = p->next;
        return p;
    }
    inline void finish() {
        next[depth] = nullptr;
        if (depth > 0)
            --depth;
    }
};
struct LaserController {
    u8 prefix[16];
    Chain active;
    int count, serial;
    Vec position, dimensions;
    __declspec(dllexport) void reset_round();
    __declspec(noinline) int support_530c60(const Vec *pt, float radius, int mode, int arg) {
        Node *p = active.begin();

        int total = 0;
        position = *pt;
        while (p) {
            auto *l = static_cast<LaserDataInf *>(p->object);
            if (l->state != 1)
                total += l->contact(pt, radius, mode, arg);
            p = active.advance();
        }
        active.finish();
        return total;
    }

    __declspec(noinline) int rectangle(const Vec *point, const Vec *size, float angle, int mode, int arg) {
        Node *node = active.begin();
        int total = 0;
        position = *point;
        dimensions = *size;
        while (node) {
            auto *laser = static_cast<LaserDataInf *>(node->object);
            if (laser->state != 1 && (laser->field & 1))
                total += laser->contact11(point, size, angle, mode, arg);
            node = active.advance();
        }
        active.finish();
        return total;
    }
};
extern "C" __declspec(dllexport) int laser_rectangle(LaserController *list, const Vec *p, const Vec *size, float angle) {
    return list->rectangle(p, size, angle, 0, 1);
}

extern "C" __declspec(dllexport) int laser_contact(LaserController *controller, const Vec *point,
                                                   float radius, int arg) {
    return controller->support_530c60(point, radius, 0, arg);
}

int LaserDataInf::detach(){
    link.detach();return 0;
}
void LaserController::reset_round(){
    for(Node* node=active.begin();node;node=active.advance()){
        auto* laser=static_cast<LaserDataInf*>(node->object);
        laser->LaserDataInf::detach();
        if(auto *object=static_cast<LaserDataInf*>(node->object)){
            object->~LaserDataInf();
            acquire_laser_storage(allocation_guard);release_actor_record(object);leave(&allocation_guard);
        }
    }
    active.finish();count=0;
}

extern "C" __declspec(dllexport) void laser_base_shutdown(LaserDataInf* laser){laser->LaserDataInf::~LaserDataInf();}

class LaserVisual : public Object {
public:
    void set_mode(bool value){mode=value;}
    __declspec(dllexport) void reset();
    ~LaserVisual(){reset();}
};
static_assert(sizeof(LaserVisual)==0x634);
void LaserVisual::reset(){
    if(void* p=buffer){acquire_laser_storage(allocation_guard);release(p);leave(&allocation_guard);}
    buffer=nullptr;size=0;handle.v=0;position=-1;
    if(deferred)for(;;){}
}
class LaserLineInf : public LaserDataInf {
    unsigned char previsual[0xcec-0x888];LaserVisual head,middle,tail;
public: ~LaserLineInf() override = default;
};
class LaserInfiniteInf : public LaserDataInf {
    Vec origin;unsigned char pre_commands[0x8f0-0x894];LaserCommand commands[24];LaserVisual near_end,far_end;
public: void place(const Vec& p) override{LaserDataInf::place(p);origin=location;}
    void update() override{
        while(program.cursor<24){
            auto kind=commands[program.cursor].type();
            if(!kind)break;
            if(!commands[program.cursor].independent && program.busy())break;
            if(kind==0x80)inhibit=commands[program.cursor].value;
            else if(kind==0x400)state=3;
            else if(kind==0x100000)near_end.set_mode(commands[program.cursor].value!=0);
            ++program.cursor;
        }
    }
    ~LaserInfiniteInf() override = default;
};
struct LaserBeamParameters {
    Vec origin,velocity;float angle,extra,length,other;int resource,profile;
    u8 remaining[0x45c-0x30];int side;
};
static_assert(sizeof(LaserBeamParameters)==0x460);
class LaserBeamInf : public LaserDataInf {
    LaserBeamParameters parameters;LaserVisual axis;float phase;float trail[512];unsigned char remaining[0x2320-0x1b20];
public:
    ~LaserBeamInf() override = default;
    int initialize(void* raw) override{
        parameters=*static_cast<const LaserBeamParameters*>(raw);
        state=3;kind=3; location=parameters.origin;assign_side(parameters.side);
        length=parameters.length;angle=parameters.angle;profile=parameters.profile;resource=parameters.resource;
        for(float& x:trail)x=length;
        width=1.f;phase=0.f;axis.support_404cf0();axis.enable_mode();return 0;
    }
    int cancel(int, int flags) override{
        if(!flags)field=(field&~6)|2;
        return 0;
    }
};
static_assert(sizeof(LaserBeamInf)==0x2320 && sizeof(LaserInfiniteInf)==0x1978 && sizeof(LaserLineInf)==0x1f88);

#include "curve_pool.h"
class LaserCurveInf : public LaserDataInf {
    unsigned char previsual[0xcf4-0x888];LaserVisual first,last;
    unsigned char before_buffers[0x1968-0x195c];void *positions,*indices;CurveSample* samples;
    unsigned char curve_state[0x19b0-0x1974];
public:
    ~LaserCurveInf() override{
        for(auto *p=samples;p;){auto *next=p->next;curve_allocator->return_sample(p);p=next;}
        samples=nullptr;
        if(void *p=indices){acquire_laser_storage(allocation_guard);release(p);leave(&allocation_guard);indices=nullptr;}
        if(void *p=positions){acquire_laser_storage(allocation_guard);release(p);leave(&allocation_guard);positions=nullptr;}
    }
};
static_assert(sizeof(LaserCurveInf)==0x19b0);
// Actual complete member teardown is exercised independently of the render/update slots.
extern "C" __declspec(dllexport) void retire_line_visuals(LaserLineInf* p){p->LaserLineInf::~LaserLineInf();}
extern "C" __declspec(dllexport) void retire_infinite_visuals(LaserInfiniteInf* p){p->LaserInfiniteInf::~LaserInfiniteInf();}
extern "C" __declspec(dllexport) void retire_beam_visuals(LaserBeamInf* p){p->LaserBeamInf::~LaserBeamInf();}

#include <new>
extern "C" __declspec(dllexport) LaserDataInf* start_laser_representation(void *storage,int mode){
    switch(mode){
        case 0:return ::new(storage) LaserDataInf;
        case 1:return ::new(storage) LaserLineInf;
        case 2:return ::new(storage) LaserInfiniteInf;
        case 3:return ::new(storage) LaserBeamInf;
        case 4:return ::new(storage) LaserCurveInf;
        default:return nullptr;
    }
}
