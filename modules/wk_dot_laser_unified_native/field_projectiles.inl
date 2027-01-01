
FieldShot *DropView::support_40e0d0() {
    auto *node=shots.first();
    return node?node->object:nullptr;
}
void Manager::support_40a6e0(int side) {
    animation->pool=side;
}
inline void Object::support_40cdb0(int code) {
    signal(code);
    advance();
}
void Handle::support_40a460() {animation->support_4cb830(*this,1);}
void Clock::support_40e260(float value) {
    if(!(flags&1)) {
        current=0;
        fraction=0.f;
        slot=0;
        flags|=1;
    }
    current=int(value);
    fraction=value;
    previous=int(unsigned(int(value))-1u);
}
extern "C" __declspec(dllexport) void initialize_time(Clock *t,float value) {t->support_40e260(value);}
Pair FieldShot::flight_direction() const {
        const float direction=heading.support_404000();
        return {wave_cos(direction),wave_sin(direction)};
    }
static_assert(__builtin_offsetof(FieldShot,position)==0x650 &&
              __builtin_offsetof(FieldShot,size)==0x66c &&
              __builtin_offsetof(FieldShot,state)==0x1044 &&
              __builtin_offsetof(FieldShot,kind)==0x1078 &&
              __builtin_offsetof(FieldShot,side)==0x1080 &&
              __builtin_offsetof(DropView,shots)==0x8156d4 &&
              __builtin_offsetof(DropView,items)==0x81570c);
int FieldShot::retire(int drop) {
    const int original=side;
    animation->support_40a6e0(side);
    image.support_40cdb0(1);
    trail.support_40a460();
    if (!(flags&0x200)) {
        if (effect>=0) {
            DropView *field=owner->view;
            auto *bank=field->support_40e210();
            const Handle spawned=bank->support_40a490("bullet",effect,&position,0.f,-1,nullptr);
            field->support_40dd20(generation,spawned.v);
            if (mode==1) {
                Handle h;
                owner->view->support_40dd00(&h,generation)->support_4080e0();
            }
            if (mode==2) {
                const Vec field_position{position.x,position.y,0.f};
                static_cast<CreditQueue *>(owner->panel)->create_field_impact(field_position,style);
            }
        }
        notice.support_4bb8a0(71,position.x);
        support_4ee9b0(&position,drop);
    }
    const Vec d=velocity.support_403b40(game_speed.support_404000());
    position.support_404a20(d.support_407350(2.f));
    state=4;
    born.support_40e260(1.f);
    active.support_40e260(1.f);
    end.set(0);
    animation->support_40a6e0(original);
    return 0;
}
static_assert(__builtin_offsetof(DropView,cleared)==0x815700);

float ScalarValue::support_404000() const { return rate; }
int Vec::beyond_sprite(float width,float height) const {
    if (x+width/2.f<=-296.f/2.f || x-width/2.f>=296.f/2.f) return 1;
    if (y+height/2.f<=0.f || y-height/2.f>=448.f) return 1;
    return 0;
}
int Vec::beyond_spawn(float width,float height) const {
    if (x+width/2.f<=-296.f/2.f || x-width/2.f>=296.f/2.f) return 1;
    if (y+height/2.f<=-64.f || y-height/2.f>=448.f) return 1;
    return 0;
}
int Vec::beyond_field(const Vec &point,float margin_x,float margin_y,float width,float height) {
    if (point.x+margin_x<=-width/2.f || point.x-margin_x>=width/2.f) return 1;
    if (point.y+margin_y<=224.f-height/2.f || point.y-margin_y>=224.f+height/2.f) return 1;
    return 0;
}
int Vec::support_4edf20(float horizontal,float vertical) const {
    if (x+horizontal<=-296.f/2.f || x-horizontal>=296.f/2.f)return 1;
    if (y+vertical<=0.f || y-vertical>=448.f)return 1;
    return 0;
}
extern "C" const float reward_launch_speed;
void FieldShot::support_4ee9b0(const Vec *point, int reward) {
    if (!reward || point->support_4edf20(32.f,32.f))
        return;
    ++owner->view->cleared;
    if (reward==1) {
        owner->rewards->support_521c60(point);
    } else if (reward==4) {
        const int phase=owner->view->cleared%5;
        if (phase==0 || (phase==2 && rng1.next()%2==0) || (phase==4 && rng1.next()%3==0))
            owner->rewards->issue(2,point,-1,-pi/2.f,reward_launch_speed,0,0,-1);
        else
            owner->rewards->support_521c60(point);
    }
}

Bank *DropView::support_40e210() const { return items; }
Handle *DropView::support_40dd00(Handle *out,int slot) const {
    *out=generations[slot];
    return out;
}
void DropView::support_40dd20(int slot,unsigned value) {
    generations[slot].v=value;
}
void Handle::support_4080e0() { animation->support_4cb830(*this,3); }
Handle Bank::support_40a490(const char *resource,int id,const Vec *at,float angle,int layer,Object **direct) {
    Handle result;
    support_4cb960(&result,reinterpret_cast<int>(resource),id,at,angle,layer,0,direct);
    return result;
}
Vec Vec::support_407350(float divisor) const {
    return {x/divisor,y/divisor,z/divisor};
}
Vec Vec::support_404a20(const Vec &v) {
    x+=v.x;
    y+=v.y;
    z+=v.z;
    return *this;
}
static_assert(__builtin_offsetof(DropView,generations)==0x813768 &&
              __builtin_offsetof(FieldShot,generation)==0x67c &&
              __builtin_offsetof(FieldShot,mode)==0x698);

void DropView::support_40e070() {
    shots.cursor[shots.depth]=nullptr;
    if (shots.depth>0)--shots.depth;
}
FieldShot *DropView::support_40e0a0() {
    return next_shot();
}
float Vec::support_4073b0() const { return x*x+y*y; }
static_assert(__builtin_offsetof(DropView,removed)==0x815708 &&
              __builtin_offsetof(DropView,owner)==0x815720);
FieldShot *DropView::erase_at(const Vec *point,float radius,int reward,int limit,int mode) {
    for(auto *shot=owner->view->support_40e0d0();shot;shot=owner->view->support_40e0a0()) {
        if (shot->state!=1 && shot->state!=2)continue;
        if (shot->cooldown)continue;
        const float reach=radius+shot->hit_size.x/2.f;
        if (!((shot->position-*point).support_4073b0()<=reach*reach))continue;
        shot->mode=mode;
        shot->retire(reward);
        --limit;
        ++removed;
        if (limit<=0) {
            owner->view->support_40e070();
            return shot;
        }
    }
    owner->view->support_40e070();
    return nullptr;
}

// Rectangle bombs use the same disk/rotated-box contact as the character auras.
bool intersects_aura_circle(float,float,float,float,float,float,float,float);
int DropView::erase_rect(const Vec *center,const Vec *dimensions,float heading,int reward,int behavior) {
    // The retail object has 2001 records; the last is reserved, never scanned here.
    for (unsigned i=0;i<storage.size()-1;++i) {
        auto &shot=storage[i];
        if ((shot.state!=2 && shot.state!=1) || shot.cooldown) continue;
        const float radius=shot.hit_size.x*shot.hit_scale;
        if (!intersects_aura_circle(center->x,center->y,dimensions->x,dimensions->y,
                                    heading,shot.position.x,shot.position.y,radius)) continue;
        if (!intersects_aura_circle(0.f,224.f,296.f,448.f,0.f,shot.position.x,shot.position.y,radius)) continue;
        ++removed;
        shot.mode=behavior;
        shot.retire(reward);
    }
    return 0;
}

float __fastcall Vec::squared_range(const Vec &p) const {float dx=x-p.x,dy=y-p.y;return dx*dx+dy*dy;}
