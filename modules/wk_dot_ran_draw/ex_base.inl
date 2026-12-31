#include "attack_pool.h"
class ExtraAttackBaseInf;
using ExNode=Hook<ExtraAttackBaseInf>;
struct FlightImage final : Object {
    ~FlightImage() {
        if(buffer) return_storage(buffer);
        buffer=nullptr;size=0;handle.v=0;position=-1;
        if(deferred)for(;;) {}
    }
};
class ExtraAttackBaseInf {
public:
    virtual ~ExtraAttackBaseInf()=default;
    virtual int begin(const ExSpawnArgs*);
    virtual int update(){return 0;}
    virtual int draw(){return 0;}
    virtual int finish(){return 0;}
    virtual int retire(){return 0;}
    ExSpawnArgs args;Clock age{};int duration=0;Motion motion;VectorLine path;Vec end,original;
    ExNode node{};Handle effect{};FlightImage image;float phase=0.f;int side=0;DropSide *owner=nullptr;
    ExtraAttackBaseInf(){motion.reset();path.support_405100();}
};
int ExtraAttackBaseInf::begin(const ExSpawnArgs* p){
    args=*p;age.assign(0);node.initialize(this);side=args.side;owner=&drop_sides[side];return 0;
}
static_assert(sizeof(ExtraAttackBaseInf)==0x77c && __builtin_offsetof(ExtraAttackBaseInf,end)==0x110 && __builtin_offsetof(ExtraAttackBaseInf,image)==0x13c && __builtin_offsetof(ExtraAttackBaseInf,side)==0x774);
