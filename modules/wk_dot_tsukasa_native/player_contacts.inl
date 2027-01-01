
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
