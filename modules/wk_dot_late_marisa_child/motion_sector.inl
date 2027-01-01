static_assert(sizeof(ActorMotion)==0x48 && __builtin_offsetof(ActorMotion,delta)==0x38);
inline void motion_polar(Vec &v,float angle,float length) {
    v.x=float(runtime_cos(double(angle))*double(length));
    v.y=float(runtime_sin(double(angle))*double(length));
}
inline float round_down_grid(float v) {
    float scaled=v*100.f;
    int n=int(scaled);
    if(float(n)>scaled)--n;
    return float(n)/100.f;
}
void ActorMotion::update() {
    if(flags&32)return;
    switch(flags&15) {
        case 0:
            motion_polar(delta,heading,speed*game_speed.rate);
            if(drag>0.f) {
                delta.x-=delta.x*drag;
                delta.y-=delta.y*drag;
                delta.z-=delta.z*drag;
            }
            if(flags&16)heading=Math::wrap(heading+step(increment));
            break;
        case 2:case 3:
            radius+=step(increment);
            heading=Math::wrap(heading+step(speed));
            break;
        case 4:
            phase=Math::wrap(phase+step(increment));
            motion_polar(delta,axis,speed*game_speed.rate);delta.z=0.f;
            break;
    }
}
void ActorMotion::advance() {
    if(flags&32)return;
    Vec v(0.f,0.f,0.f);
    switch(flags&15) {
        case 0:position+=delta;break;
        case 2:
            motion_polar(v,heading,radius);position=delta+v;break;
        case 3: {
            motion_polar(v,Math::wrap(heading-axis),radius);
            v.x*=ratio;
            float s=float(runtime_sin(double(axis))),c=float(runtime_cos(double(axis)));
            float x=v.x*c-v.y*s,y=v.x*s+v.y*c;
            position=delta+Vec(x,y,0.f);break;
        }
        case 4: {
            Vec prev=position;
            base+=delta;
            float distance=float(runtime_sin(double(phase)))*radius*game_speed.rate;
            motion_polar(v,Math::wrap(axis+3.1415927410125732f/2.f),distance);
            position=base+v;
            Vec d=position-prev;
            heading=Math::wrap(float(runtime_atan2(double(d.y),double(d.x))));
            break;
        }
    }
    position.x=round_down_grid(position.x);
    position.y=round_down_grid(position.y);
}
struct SectorBomb : AreaBomb {
    FloatLine width;
    float radius,angle;
    float radius_pl14;
    inline Profile *meter() const { return side->profile; }
};
static_assert(__builtin_offsetof(SectorBomb,motion)==0x30 && __builtin_offsetof(SectorBomb,angle)==0xfc && __builtin_offsetof(SectorBomb,side)==0xc4);
struct YachieBomb : SectorBomb {__declspec(dllexport) int support_420ef0();};
struct PL14Bomb : SectorBomb {__declspec(dllexport) int support_4272f0();};
int YachieBomb::support_420ef0() {
    pilot()->protection.assign(40);
    motion.update();
    motion.advance();
    age++;
    auto *m=meter();
    m->meter=charge.support_403250();
    m->meter=bounds::clamp(m->meter,0,2500);
    if(age.current>=duration) {
        if(age.current==duration) {
            animation->support_4cb830(emission,1);animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);notice.enqueue(44,0);
        }
        if(age.current>=duration+10) {
            auto *finish=meter();
            finish->reserve=bounds::clamp(finish->reserve,0,2500);
            finish->meter=finish->reserve;
            finish->meter=bounds::clamp(finish->meter,0,2500);
            return 1;
        }
        return 0;
    }
    auto *support=animation;
    motion.position.y-=.1f;
    if(auto *o=support->lookup(emission))o->world=side->player->position;
    float r=width.support_402c30();
    if(auto *o=animation->lookup(main)){o->stretch.x=r;o->stretch.y=r;}
    if(auto *o=animation->lookup(main))o->world=motion.position;
    const float orientation=angle;
    if(auto *o=animation->lookup(main)){o->angle.z=orientation;o->rotate_dirty=1;}
    radius=r;
    side->view->erase_sector(&motion.position,r,angle,6,0,99999,0);
    side->lasers->support_530320(&motion.position,radius,angle,6,0,1);
    unsigned token;
    auto created=*side->actors->create_sector(&token,&motion.position,radius,angle,6,1,20);
    drop_sides[(created&0xf0000)!=0].actors->lookup(created)->flags|=0x10;
    return 0;
}
int PL14Bomb::support_4272f0() {
    pilot()->protection.assign(40);
    motion.update();motion.advance();age++;
    auto *m=meter();m->meter=charge.support_403250();
    m->meter=bounds::clamp(m->meter,0,2500);
    if(age.current>=duration) {
        if(age.current==duration) {
            animation->support_4cb830(emission,1);animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);notice.enqueue(44,0);
        }
        if(age.current>=duration+10) {
            auto *finish=meter();finish->reserve=bounds::clamp(finish->reserve,0,2500);
            finish->meter=finish->reserve;
            finish->meter=bounds::clamp(finish->meter,0,2500);
            return 1;
        }
        return 0;
    }
    angle=Math::wrap(angle+3.1415927410125732f/180.f);
    motion.position=side->player->position;
    motion.heading=Math::wrap(angle);
    float r=width.support_402c30();
    auto *manager=animation;
    if(auto *o=manager->lookup(main))o->world=motion.position;
    if(auto *o=manager->lookup(main)){o->stretch.x=r;o->stretch.y=30.f;}
    const float orientation=angle;
    if(auto *o=manager->lookup(main)){o->angle.z=orientation;o->rotate_dirty=1;}
    motion.update();motion.advance();
    radius_pl14=r;
    side->view->erase_sector(&motion.position,r,angle,8,0,99999,0);
    side->lasers->support_530320(&motion.position,radius_pl14,angle,8,0,1);
    unsigned token;
    auto created=*side->actors->create_sector(&token,&motion.position,radius_pl14,angle,8,1,10);
    drop_sides[(created&0xf0000)!=0].actors->lookup(created)->flags|=0x10;
    return 0;
}

void Motion::update() {
    if(flags&32)return;
    switch(flags&15) {
        case 0:
            motion_polar(delta,heading.value,speed*game_speed.rate);
            if(drag>0.f) {
                delta.x-=delta.x*drag;
                delta.y-=delta.y*drag;
                delta.z-=delta.z*drag;
            }
            if(flags&16)heading.value=Math::wrap(heading.value+step(increment));
            break;
        case 2:case 3:
            radius+=step(increment);
            heading.value=Math::wrap(heading.value+step(speed));
            break;
        case 4:
            phase.value=Math::wrap(phase.value+step(increment));
            motion_polar(delta,axis.value,speed*game_speed.rate);delta.z=0.f;
            break;
    }
}
void Motion::advance() {
    if(flags&32)return;
    Vec v(0.f,0.f,0.f);
    switch(flags&15) {
        case 0:pos+=delta;break;
        case 2:
            motion_polar(v,heading.value,radius);pos=delta+v;break;
        case 3: {
            motion_polar(v,Math::wrap(heading.value-axis.value),radius);
            v.x*=ratio;
            float s=float(runtime_sin(double(axis.value))),c=float(runtime_cos(double(axis.value)));
            float x=v.x*c-v.y*s,y=v.x*s+v.y*c;
            pos=delta+Vec(x,y,0.f);break;
        }
        case 4: {
            Vec prev=pos;
            base+=delta;
            float distance=float(runtime_sin(double(phase.value)))*radius*game_speed.rate;
            motion_polar(v,Math::wrap(axis.value+3.1415927410125732f/2.f),distance);
            pos=base+v;
            Vec d=pos-prev;
            heading.value=Math::wrap(d.angle_xy());
            break;
        }
    }
    pos.x=round_down_grid(pos.x);
    pos.y=round_down_grid(pos.y);
}
