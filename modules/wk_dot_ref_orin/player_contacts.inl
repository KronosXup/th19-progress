
__declspec(noinline) float direction_atan(float y,float x) {
    return float(runtime_atan2(double(y),double(x)));
}
inline void advance_protection(Clock &t,float amount) {
    if(t.slot>=1)t.slot=0;
    float *speed=speed_slots[t.slot];
    t.previous=t.current;
    if(speed && !(*speed>.99f&&*speed<1.01f)) t.fraction+=*speed*amount;
    else t.fraction+=amount;
    t.current=int(t.fraction);
}
bool PlayerGuard::support_544c90() {
    if (state==1) {
        state=2;
        start(age,0);
        advance_protection(static_cast<BombPilot *>(owner->player)->protection,100.f);
        animation->support_4cb830(effect,1);
        effect.v=0;
        const float pan=side==0?-100.f:100.f;
        notice.enqueue(27,int(pan*1000.f/192.f));
        if (owner->profile->erase_on_guard)
            owner->view->erase_at(&owner->player->position,128.f,0,99999,0);
        return true;
    }
    return false;
}
void ShootingPlayer::support_545e10() {
    if (!(flags&8))notice.enqueue(2,0);
    auto *animations=owner->panel->effects();
    Handle handle;
    animations->support_4cb960(&handle,animations->number,22,&position,0.f,-1,0,nullptr);
    owner->status->expire();
    start(frame,0);
    state=4;
    start(protection,6);
    auto &o=sprite;
    auto &related=o.related;
    bank->support_403d90(&o,0);
    related=nullptr;
    o.parent=nullptr;
    o.advance();
    signal=8;
}

int ShootingPlayer::support_549e00(const Vec *point,float radius,int check_only) {
    const float dy=position.y-point->y;
    const float dx=position.x-point->x;
    const float d2=dx*dx+dy*dy;
    float cutoff=focused?focused_radius:normal_radius;
    cutoff=float(owner->profile->read_hit_scale())*cutoff/100.f;
    if (flags&16)cutoff*=hit_scale*3.6f;
    if (d2>=cutoff*cutoff+radius*radius) {
        const float margin=radius/2.5f;
        cutoff+=margin<40.f?40.f:margin;
        if (d2>=cutoff*cutoff+radius*radius)return 0;
        return 2;
    }
    if (scene && scene->overlay)return 0;
    if (check_only)return 2;
    if (state==2 || state==4 || state==3)return 0;
    if (protection.current<=0) {
        if (guard.state==1 && guard.support_544c90()) {
            frame.set(0);
            state=5;
            const auto &current=position;heading=direction_atan(current.y-point->y,current.x-point->x);
            return 0;
        }
        support_545e10();
    }
    return 1;
}
inline bool intersects(const Vec &left,const Vec &right,const Vec &point,const Pair &size) {
    const float x1=point.x-size.x/2.f;
    const float y1=point.y-size.y/2.f;
    const float x2=point.x+size.x/2.f;
    const float y2=point.y+size.y/2.f;
    return !(left.x>x2 || left.y>y2 || x1>right.x || y1>right.y);
}
int ShootingPlayer::support_549bd0(const Vec *point,const Pair *size,int check_only) {
    Vec left,right;
    if(focused) {
        left=position-focused_box;
        right=position+focused_box;
    } else {
        left=position-normal_box;
        right=position+normal_box;
    }
    if (intersects(left,right,*point,*size)){
        if (scene && scene->overlay)return 0;
        if (check_only)return 2;
        if (state==2 || state==4 || state==3)return 0;
        if (protection.current<=0) {
            if (guard.state==1 && guard.support_544c90()) {
                frame.set(0);
                state=5;
                const auto &current=position;heading=direction_atan(current.y-point->y,current.x-point->x);
                return 0;
            }
            support_545e10();
        }
        return 1;
    }
    const Pair near_size{48.f,48.f};
    return intersects(left,right,*point,near_size)?2:0;
}



extern "C" __declspec(dllexport) void headings(float *out, const Pair *p, int n) {
    for (int i = 0; i < n; ++i)
        out[i] = direction_atan(p[i].y, p[i].x);
}

extern "C" __declspec(dllexport) void scalar_heading(float *out, const Pair *in) {
    *out = direction_atan(in->y, in->x);
}


float __fastcall Pair::bearing_to(const Pair &other) const {
    return direction_atan(other.y-y,other.x-x);
}
extern "C" __declspec(dllexport) void point_heading(float *out,const Pair *origin,const Pair *point) {
    *out=origin->bearing_to(*point);
}

void ShootingPlayer::support_549fb0(const Vec *at, unsigned color) {
    owner->profile->add_graze();
    Credit entry;
    entry.at = *at;
    entry.color.packed = color;
    entry.color.parts.a = 255;
    static_cast<CreditQueue *>(owner->panel)->emit(rng1.next() % 8, 4, &entry, 0);
    owner->rewards->support_521c60(at);
    notice.enqueue(42, int(at->x * 1000.f / 192.f));
}

// The collision extent comes from the oriented laser segment, not the player's ordinary box.
int ShootingPlayer::laser_contact(const Vec* center,float angle,float width,float length,int check_only){
    const Pair at{center->x,center->y};
    const float base_radius=focused?focused_radius:normal_radius;
    const float hit=float(owner->profile->read_hit_scale())*base_radius/100.f;
    const float near=(focused?focused_radius:normal_radius)+30.f;
    if(!intersects_aura_circle(at.x,at.y,length,width,angle,position.x,position.y,near))return 0;
    if(!intersects_aura_circle(at.x,at.y,length,width,angle,position.x,position.y,hit))return 2;
    if(scene && scene->overlay)return 0;
    if(check_only)return 2;
    if(state==2 || state==4 || state==3 || protection.current>0)return 0;
    if(guard.state==1 && guard.support_544c90()){
        frame.set(0);
        state=5;
        heading=direction_atan(position.y-center->y,position.x-center->x);
        return 0;
    }
    support_545e10();
    return 1;
}

int AlertSource::oriented_contact(const Vec* p,float angle,float height,float width) const {
    if(enabled()) return aura->box_contact(p,angle,height,width);
    return 0;
}
struct LaserShape {Vec center;float unused[3];float length,width,other,angle,tilt,step,unused2[2];unsigned flags;};
static_assert(sizeof(LaserShape)==60);
// This is the actual infinite-laser player interaction. Other slot implementations remain separate.
class InfiniteLaserContact:public Laser {
public:
    u8 before_age[0x38-sizeof(Laser)];Clock visual_age;u8 before_origin[0x60-0x4c]; Vec origin,velocity;
    float heading,length,width;u8 to_inhibit[0x85c-0x84];int erase_resistance;
    unsigned graze_color; int streak; LaserShape *shapes;u8 to_profile[8];int visual_profile;u8 to_context[8];DropSide* context;u8 to_effect_style[0x8e0-0x884];int effect_style;
    u8 to_color[0x11c0-0x8e4];unsigned char blue,green,red,alpha;u8 tail[0x11d6-0x11c4]; u8 flashing;
    __declspec(dllexport) int contact11(const Vec*,const Vec*,float,int,int) override;
    __declspec(dllexport) int test_player(int);
    __declspec(dllexport) int refresh_shape(void*) override;
};
static_assert(__builtin_offsetof(InfiniteLaserContact,visual_age)==0x38 && __builtin_offsetof(InfiniteLaserContact,flashing)==0x11d6);
int InfiniteLaserContact::refresh_shape(void *output){
    field|=64;auto &box=*shapes;box.flags&=~8u;
    if((state!=2 && state!=4) || !(length>16.f))return 0;
    float adjusted=width<32.f?width*.5f:width-(width+16.f)/3.f;
    float extent=length*.95f; Vec middle{};ring_polar(&middle,heading,length/2.f);middle+=origin;
    box.center=middle;
    box.angle=heading;box.tilt=heading;box.flags=(box.flags&~3u)|12u;
    box.step=0.f;box.length=extent;box.width=adjusted;
    if(output)*static_cast<LaserShape*>(output)=box;
    return 1;
}
extern "C" double __cdecl runtime_sqrt(double);
// Both the nearest point and the distance have actual native users.
float closest_on_segment(const Vec &base,float extent,float angle,const Vec &point,Vec &nearest){
    Pair p=ellipse_rotate(point.x-base.x,point.y-base.y,-angle);
    float t=0.f;
    if(p.x>-extent/2.f && p.x<extent/2.f)t=p.x;
    else if(p.x>0.f)t=extent/2.f;
    else if(p.x<0.f)t=-extent/2.f;
    const float distance=float(runtime_sqrt(double(square(t-p.x)+square(0.f-p.y))));
    const auto offset=ellipse_rotate(t,0.f,angle);
    nearest={offset.x+base.x,offset.y+base.y,0.f+base.z};return distance;
}
// Oriented-segment query in the character contact candidate list (0x4F977F).
// The same projection returns distance for selection and the contact point for display.
struct ContactRecord {
    Vec center, accepted;
    float length, width, other, tilt, heading, weight;
    __declspec(dllexport) bool select_segment_near(const Vec& point);
};
bool ContactRecord::select_segment_near(const Vec& point){
    Vec nearest{};
    float distance=closest_on_segment(center,length,heading,point,nearest);
    float delta=distance*distance-(width*width)*weight;
    if(delta<=32.0f*32.0f && delta<102400.0f){accepted=nearest;return true;}
    return false;
}
int InfiniteLaserContact::test_player(int check_only){
    LaserShape* box=shapes;flashing=0;
    if(!(field&64)){if(!refresh_shape(nullptr))return 0;}
    else if(!(box->flags&8))return 0;
    auto* player=static_cast<ShootingPlayer*>(context->player);
    Vec center=box->center,at{};
    const int hit=player->laser_contact(&center,box->angle,box->width,box->length,check_only);
    if(hit==2)at=context->player->position;
    else if(hit==0){
        if(!context->alert->enabled() || !context->alert->oriented_contact(&center,box->angle,box->width,box->length)){
            streak=0;return 0;
        }
        at=context->alert->aura_center;
    }else{
        if(hit==1){Vec size{32.f,32.f,0.f};contact11(&context->player->position,&size,0.f,0,1);}
        else streak=0;
        return 0;
    }
    ++streak;
    if(visual_age.current%8==0){
        Vec near{};closest_on_segment(center,box->length,box->angle,at,near);
        static_cast<ShootingPlayer*>(context->player)->support_549fb0(&near,graze_color);
    }
    int value=(104-streak)*2;
    if(value>240)value=240;else if(value<96)value=96;
    flashing=1;red=alpha=255;green=static_cast<u8>(value);blue=128;visual_age++;
    return 0;
}

#include "laser_erase_geometry.inl"
int InfiniteLaserContact::contact11(const Vec* at,const Vec* ext,float rotation,int,int force){
    if(force && erase_resistance)return 0;
    std::array<u8,512> removed; clear_bytes(removed.data(),0,unsigned(removed.size()));
    constexpr float spacing=16.f;
    Pair half{};ellipse_polar(&half,heading,spacing/2.f,spacing/2.f);
    Vec current{origin.x+half.x,origin.y+half.y,0.f};
    const Vec step{2.f*half.x,2.f*half.y,0.f};
    int count=0,hits=0;
    for(float distance=spacing/2.f;count<int(removed.size()) && distance+spacing/2.f<=length;distance+=spacing,++count,current+=step){
        if(!boxes_intersect(at->x,at->y,ext->x,ext->y,rotation,current.x,current.y,step.x,step.y,heading))continue;
        removed[count]=1;++hits;++context->view->removed;
        int effect=-1;
        if(visual_profile<=17 || visual_profile==34 || visual_profile==38)effect=212;
        else if(visual_profile<=31)effect=260;
        else if(visual_profile<=33)effect=284;
        if(effect>=0){
            Handle result;auto* bank=context->view->items;
            bank->support_4cb960(&result,bank->number,effect+2*effect_style,&current,0.f,-1,0,nullptr);
        }
    }
    if(hits)apply_gaps(removed.data(),count);
    return hits;
}
