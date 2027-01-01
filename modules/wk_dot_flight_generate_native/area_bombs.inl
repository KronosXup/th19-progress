#include "bounded.h"
struct SatellitePosition {int x,y;};
struct PlayerSatellite {
    int state;u8 to_point[0x70-4];
    SatellitePosition point,previous,offsets[2];
    u8 to_animation[0xdc-0x90];Handle picture,secondary_picture;
    u8 to_card[0xfc-0xe4];int card;
    int reset;unsigned flags;u8 to_motion[0x11c-0x108];
    void(PlayerSatellite::*motion)();unsigned reserved;DropSide *context;
};
static_assert(sizeof(PlayerSatellite)==0x128 && __builtin_offsetof(PlayerSatellite,reset)==0x100);
struct BombPilot : ActorPlayer {
    u8 before[0x700-sizeof(ActorPlayer)];
    PlayerSatellite foreground[10],options[12];
    __declspec(dllexport) __declspec(noinline) void reset_satellites(int);
    __declspec(dllexport) __declspec(noinline) void reset_options(int);
    int focused;
    Clock protection;
    u8 to_radius[0x20c4-0x2088];
    float normal_radius,focused_radius;
    Vec normal_box,focused_box;
    u8 to_horizontal[0x20f4-0x20e4];
    float horizontal;
    u8 to_signal[0x2234-0x20f8];
    int signal;
    struct RegionConfig *config;
    u8 to_scale[0x226c-0x223c];
    float hit_scale;
};
static_assert(__builtin_offsetof(BombPilot,foreground)==0x700 && __builtin_offsetof(BombPilot,options)==0x1290 &&
              __builtin_offsetof(BombPilot,foreground)+4*sizeof(PlayerSatellite)+__builtin_offsetof(PlayerSatellite,previous)==0xc18);
void BombPilot::reset_options(int){
    for(int i=0;i<12;++i)options[i].reset=1;
}
void BombPilot::reset_satellites(int){
    for(int i=0;i<10;++i)foreground[i].reset=1;
    for(int i=0;i<12;++i)options[i].reset=1;
}

struct AreaBomb : BombRuntime {
    Handle spare[2];
    CountLine charge;
    int mode, flags;
    int side_index;
    DropSide *side;
    inline BombPilot *pilot() const { return static_cast<BombPilot *>(side->player); }
    __declspec(dllexport) __declspec(noinline) int support_4ed4a0(int);
    __declspec(noinline) void support_4ed3d0(int,int,int);
    __declspec(dllexport) int support_4ed580();
};
struct RectangleBomb : AreaBomb {
    FloatLine scale;
    float extent;
};
static_assert(sizeof(RectangleBomb)==0xfc && __builtin_offsetof(RectangleBomb,charge)==0x88 &&
              __builtin_offsetof(RectangleBomb,motion)==0x30 && __builtin_offsetof(RectangleBomb,scale)==0xc8);
struct MarisaBomb : RectangleBomb {
    __declspec(dllexport) int support_53d9b0();
};
struct RanBomb : RectangleBomb {
    __declspec(dllexport) int support_418e60(int);
    __declspec(dllexport) int support_419000();
};
int MarisaBomb::support_53d9b0() {
    age++;
    auto *profile = side->profile;
    profile->meter = charge.support_403250();
    profile->meter = bounds::clamp(profile->meter,0,2500);
    if (age.current>=duration) {
        if (age.current==duration) {
            animation->support_4cb830(emission,1);
            animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);
            notice.enqueue(44,0);
        }
        if (age.current>=duration+10) {
            auto *p=side->profile;
            p->reserve=bounds::clamp(p->reserve,0,2500);
            p->meter=p->reserve;
            p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    pilot()->protection.assign(40);
    float value = scale.support_402c30();
    Manager *const manager=animation;
    if (auto *o=manager->lookup(main)) {
        o->stretch.x=value;
        o->stretch.y=1.f;
    }
    if (auto *o=manager->lookup(main)) o->world=motion.position;
    extent=value;
    Vec size;
    Vec origin=motion.position;
    size.z=0.f;
    origin.y=224.f;
    size.x=value*2.f;
    size.y=448.f;
    {
        side->view->erase_rect(&origin,&size,0.f,0,0);
        side->lasers->rectangle(&origin,&size,0.f,0,1);
        unsigned token;
        unsigned id = *side->actors->rectangle(&token,&origin,size.x,size.y,0.f,1,20);
        drop_sides[(id&0xf0000)!=0].actors->lookup(id)->flags|=0x10;
    }
    return 0;
}
int RanBomb::support_419000() {
    age++;
    auto *profile = side->profile;
    profile->meter = charge.support_403250();
    profile->meter = bounds::clamp(profile->meter,0,2500);
    if (age.current>=duration) {
        if (age.current==duration) {
            animation->support_4cb830(emission,1);
            animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);
            notice.enqueue(44,0);
        }
        if (age.current>=duration+10) {
            auto *p=side->profile;
            p->reserve=bounds::clamp(p->reserve,0,2500);
            p->meter=p->reserve;
            p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    auto &protected_time = pilot()->protection;
    if (!(protected_time.flags&1)) {
        protected_time.current=0;
        protected_time.fraction=0.f;
        protected_time.slot=0;
        protected_time.flags|=1;
    }
    auto *pool=animation;
    protected_time.current=40;
    protected_time.fraction=40.f;
    protected_time.previous=39;
    if (auto *o=pool->lookup(emission)) o->world=motion.position;
    float value=scale.support_402c30();
    if (auto *o=animation->lookup(main)) {
        o->stretch.x=value;
        o->stretch.y=value;
    }
    if (auto *o=animation->lookup(main)) o->world=motion.position;
    extent=value;
    Vec size(value*7.f,value,0.f);
    {
        side->view->erase_rect(&motion.position,&size,0.f,0,0);
        side->lasers->rectangle(&motion.position,&size,0.f,0,1);
        unsigned token;
        unsigned id = *side->actors->rectangle(&token,&motion.position,size.x,size.y,0.f,1,20);
        drop_sides[(id&0xf0000)!=0].actors->lookup(id)->flags|=0x10;
    }
    {
        side->view->erase_rect(&motion.position,&size,pi/2.f,0,0);
        side->lasers->rectangle(&motion.position,&size,pi/2.f,0,1);
        unsigned token;
        unsigned id = *side->actors->rectangle(&token,&motion.position,size.x,size.y,pi/2.f,1,20);
        drop_sides[(id&0xf0000)!=0].actors->lookup(id)->flags|=0x10;
    }
    return 0;
}
