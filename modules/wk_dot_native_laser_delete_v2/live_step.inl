extern "C" double __cdecl motion_floor(double);
void Motion::support_4d4a00() {
    if(flags&0x20)return;
    Vec v{};
    switch(flags&15){
    case 0: pos+=delta;break;
    case 2: ring_polar(&v,heading.value,radius);v+=delta;pos=v;break;
    case 3:{float a=(heading-axis).value;ring_polar(&v,wrap(a),radius);v.x*=ratio;
        float s=wave_sin(axis.value), c=wave_cos(axis.value);
        pos={c*v.x-v.y*s+delta.x,v.y*c+s*v.x+delta.y,delta.z+0.f};break;}
    case 4:{auto prior=pos;base+=delta;
        float a=wrap(axis.added(pi/2.f).value),r=wave_sin(phase.value)*radius*game_speed.rate;
        ring_polar(&v,a,r);v+=base;pos=v;
        heading.assign(float(runtime_atan2(double(pos.y-prior.y),double(pos.x-prior.x))));break;}
    }
    pos.x=float(motion_floor(double(pos.x*100.f)))/100.f;
    pos.y=float(motion_floor(double(pos.y*100.f)))/100.f;
}
void ActorRecord::support_42ffe0(float a){rotation=wrap(a);}
inline bool on_playfield(const Vec &at){
    return float(view_offsets[0])-296.f/2.f<at.x && at.x<float(view_offsets[0])+296.f/2.f &&
           float(view_offsets[1])<at.y && at.y<float(view_offsets[1])+448.f;
}
int AttackSlot::support_54df10(){
    const RegionRecipe &rule=beam_recipe(*this);
    if(rule.retirement_frame>0 && life.current>=rule.retirement_frame){
        animation->support_4cb830(display,1);life.assign(-999);
    }
    if(update&&(this->*update)()){support_54f020();return -1;}
    if(active!=2){
        motion.heading.value=wrap(rule.spin+motion.heading.value);
        motion.speed=rule.acceleration+motion.speed;
    }
    motion.advance();motion.support_4d4a00();
    auto *o=animation->lookup(display);
    if(!o){support_54f020();return -1;}
    if(rule.kind_of_shot!=2&&rule.kind_of_shot!=8){
        Vec corners[4];for(Vec &p:corners){p.x=0.0f;p.y=0.0f;p.z=0.0f;}o->support_4ca2e0(corners);
        if(life.current>=15) {
            const float left=float(view_offsets[0])-296.f/2.f,right=float(view_offsets[0])+296.f/2.f;
            const float top=float(view_offsets[1]),bottom=float(view_offsets[1])+448.f;
            auto outside=[=](const Vec &v){return left>=v.x||v.x>=right||top>=v.y||v.y>=bottom;};
            if(outside(corners[0])&&outside(corners[1])&&outside(corners[2])&&outside(corners[3])){support_54f020();return -1;}
        }
    }
    if(actor_token && (flags&1)){
        if(auto *r=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token)){
            r->motion.pos=motion.pos;r->support_42ffe0(motion.heading.value);
            r->width=width;r->height=height;r->value=script;
        }
    }
    o->world=motion.pos;
    const float a=motion.heading.value;
    switch(o->orientation){
    case 1:o->set_rotation(a);break;
    case 2:{Angle h=motion.heading;
        if(h.value>=-pi/2.f&&h.value<=pi/2.f){o->set_rotation(h.value);o->stretch.x=float(runtime_abs(double(o->stretch.x)));}
        else{o->set_rotation(h.added(pi).value);o->stretch.x=-float(runtime_abs(double(o->stretch.x)));}
        o->size_dirty=1;break;}
    case 3:o->set_rotation(Math::normalized(motion.heading.added(pi).value));break;
    case 4:o->set_rotation(Math::normalized(motion.heading.added(pi/2.f).value));break;
    case 5:o->set_rotation(Math::normalized(motion.heading.support_4073d0(pi/2.f).value));break;
    }
    life++;return 0;
}
