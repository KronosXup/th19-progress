#include "attack_pool.h"
class ExtraAttackBaseInf;
using ExNode=Hook<ExtraAttackBaseInf>;
#include "flight_image.h"
struct FlightMotion : Motion { FlightMotion(){reset();} };
struct FlightPath : VectorLine { FlightPath(){support_405100();} };
struct FlightClock : Clock {
 FlightClock(){previous=0;current=0;fraction=0.f;slot=0;flags=0;}
};
struct FlightPoint : Vec { using Vec::operator=; FlightPoint(){x=0;y=0;z=0;} };
struct FlightNode : ExNode {
 FlightNode(){object=nullptr;edges.next=nullptr;edges.prev=nullptr;owner=nullptr;}
};
class ExtraAttackBaseInf {
public:
    virtual ~ExtraAttackBaseInf() noexcept {}
    virtual int begin(const ExSpawnArgs*);
    virtual int update(){return 0;}
    virtual int draw(){return 0;}
    virtual int finish(){return 0;}
    virtual int retire(){return 0;}
    FlightSettings args;FlightClock age;int duration=0;FlightMotion motion;FlightPath path;FlightPoint end,original;
    FlightNode node;Handle effect{};FlightImage image;float phase=0.f;int side=0;DropSide *owner=nullptr;
    ExtraAttackBaseInf()=default;
};
int ExtraAttackBaseInf::begin(const ExSpawnArgs* p){
    static_cast<ExSpawnArgs&>(args)=*p;age.assign(0);node.initialize(this);side=args.side;owner=&drop_sides[side];return 0;
}
static_assert(sizeof(ExtraAttackBaseInf)==0x77c && __builtin_offsetof(ExtraAttackBaseInf,end)==0x110 && __builtin_offsetof(ExtraAttackBaseInf,image)==0x13c && __builtin_offsetof(ExtraAttackBaseInf,side)==0x774);
