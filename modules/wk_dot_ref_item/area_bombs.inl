#include "bounded.h"
struct CardPoint { int x,y; };
struct CardSlot {
    int state;u8 until_point[0x70-4];
    CardPoint point;
    union {struct {int x,y;};CardPoint displayed;}; // previous display position; used as the shot launch position
    CardPoint offsets[2];u8 before_orbit[0xd4-0x90]; Angle orbit_angle; u8 before_animation[4];
    Handle picture,secondary_picture;u8 before_result[0xf8-0xe4];int alert_active,card;
    int horizontal_rate;unsigned flags,unknown108;int vertical_rate,unknown110,phase,unknown118;void(CardSlot::*motion)();unsigned reserved120;DropSide *context; void track_focus();void track_trail();void follow_enemy(); __declspec(dllexport) void orbit_owner();
};
static_assert(sizeof(CardSlot)==0x128);
struct BombPilot : ActorPlayer {
    CardPoint fixed_position,focus_origin;u8 before_round_clocks[0x6b4-0x6a8];Clock round_clocks[2];u8 to_equipped[0x6fc-0x6b4-2*sizeof(Clock)];int equipped_power;CardSlot foreground[10];CardSlot options[12];
    int focused;
    Clock protection;
    u8 to_collect_ranges[0x20b0 - 0x2074 - sizeof(Clock)];float collection_ranges[4];float pickup_limit,attract_speed,release_speed;float response[2][3];int movement_fixed[4];
    float horizontal;
    u8 before_settle[0x2114-0x20f8];int option_easing,retire_age;float round_scale;u8 to_history[12];CardPoint history[33];int history_depth;
    struct RegionConfig *config;__declspec(dllexport) int support_546d10(CardSlot *slot);
};
static_assert(__builtin_offsetof(CardSlot,motion)==0x11c && __builtin_offsetof(CardSlot,context)==0x124);
static_assert(__builtin_offsetof(BombPilot,focus_origin)==0x6a0 && __builtin_offsetof(BombPilot,history)+24*sizeof(CardPoint)==0x21ec);
static_assert(__builtin_offsetof(AlertSource,pending)==0x94);
void CardSlot::track_focus(){
    const int focused=static_cast<BombPilot*>(context->player)->focused;
    flags|=2;
    if(!focused){auto *player=static_cast<BombPilot*>(context->player);player->focus_origin=player->fixed_position;}
    const auto *owner=static_cast<BombPilot*>(context->player);
    const auto &offset=offsets[focused!=0];
    const auto x1=offset.x+owner->focus_origin.x,y1=offset.y+owner->focus_origin.y;
    point.x=x1;point.y=y1;
}
void CardSlot::track_trail(){
    auto *player=static_cast<BombPilot*>(context->player);
    if(card==5)point=player->history[24];else{
        const auto *samples=reinterpret_cast<const u8*>(player);
        point=*reinterpret_cast<const CardPoint*>(samples+(__builtin_offsetof(BombPilot,history)+16*sizeof(CardPoint))+card*0x80);
    }
    const bool active=context->alert->pending>0;
    float scale=1.f;
    if(active)scale=1.5f;else{
        offsets[0]={int(unsigned(point.x)-unsigned(player->fixed_position.x)),int(unsigned(point.y)-unsigned(player->fixed_position.y))};
    }
    const auto delta=offsets[0];
    point={int(unsigned(player->fixed_position.x)+unsigned(int(float(delta.x)*scale))),int(unsigned(player->fixed_position.y)+unsigned(int(float(delta.y)*scale)))};
    alert_active=active;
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
              __builtin_offsetof(RectangleBomb,center)==0x30 && __builtin_offsetof(RectangleBomb,scale)==0xc8);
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
    if (auto *o=manager->lookup(main)) o->world=center;
    extent=value;
    Vec size;
    Vec origin=center;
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
    if (auto *o=pool->lookup(emission)) o->world=center;
    float value=scale.support_402c30();
    if (auto *o=animation->lookup(main)) {
        o->stretch.x=value;
        o->stretch.y=value;
    }
    if (auto *o=animation->lookup(main)) o->world=center;
    extent=value;
    Vec size(value*7.f,value,0.f);
    {
        side->view->erase_rect(&center,&size,0.f,0,0);
        side->lasers->rectangle(&center,&size,0.f,0,1);
        unsigned token;
        unsigned id = *side->actors->rectangle(&token,&center,size.x,size.y,0.f,1,20);
        drop_sides[(id&0xf0000)!=0].actors->lookup(id)->flags|=0x10;
    }
    {
        side->view->erase_rect(&center,&size,pi/2.f,0,0);
        side->lasers->rectangle(&center,&size,pi/2.f,0,1);
        unsigned token;
        unsigned id = *side->actors->rectangle(&token,&center,size.x,size.y,pi/2.f,1,20);
        drop_sides[(id&0xf0000)!=0].actors->lookup(id)->flags|=0x10;
    }
    return 0;
}
