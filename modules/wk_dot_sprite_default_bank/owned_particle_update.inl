// A group emits four curved particles per tick for fifty ticks; existing particles finish their two paths.
inline Vec radial_endpoint(const Vec &center,float angle,float distance) {
    return {center.x+float(runtime_cos(double(angle))*double(distance)),
            center.y+float(runtime_sin(double(angle))*double(distance)),
            center.z+0.f};
}
extern "C" double __cdecl runtime_sqrt(double);
// The archived numeric helper is used by the scale-to-speed operation.
float support_405000(float squared) { return float(runtime_sqrt(double(squared))); }
inline float squared_norm(Vec v) { return v.x*v.x+v.y*v.y+v.z*v.z; }
inline Vec normalized_by(Vec v,float length) {
    if ((length<0.f?-length:length)<.01f) return v;
    return {v.x/length,v.y/length,v.z/length};
}
inline Vec particle_unit(Vec v) { return normalized_by(v,float(runtime_sqrt(double(squared_norm(v))))); }
inline Vec particle_velocity(Vec v,float scale) {
    return normalized_by(v,support_405000(squared_norm(v)))*scale;
}
inline Vec jitter_endpoint(const Vec &base,float distance) {
    const float r=trail_outward(rng4,distance);
    const float theta=rng4.angle();
    return radial_endpoint(base,theta,r);
}
inline void begin_child_trajectory(Timed &effect,Object &owner,Object &child,int i) {
    const Vec from=jitter_endpoint(effect.far_point,150.f);
    const Vec to=jitter_endpoint(effect.near_point,50.f);
    Vec forward=particle_unit(to-from);
    Vec tangent=particle_unit(effect.center-to);
    const float outgoing=trail_outward(rng4,200.f)+200.f;
    Vec last=particle_velocity(forward+tangent,outgoing);
    const float incoming=trail_outward(rng4,100.f)+100.f;
    Vec first=particle_velocity(to-from,incoming);
    child.path.support_407ba0(owner.integers[0],8,&from,&to,&first,&last);
    effect.previous_endpoint[i]=to;
    effect.previous_velocity[i]=last;
    effect.phase[i]=1;
}
inline void spawn_effect_quartet(Timed &effect,Object &owner) {
    int first=effect.time.current*4;
    if(first<0) Script::unsupported();
    const bool right=owner.other_group!=0;
    for(int j=0;j<4;++j) {
        Bank *bank=drop_sides[right].panel->effects();
        Handle h{};
        bank->support_4cb960(&h,bank->number,j==3?144:143,nullptr,0.f,-1,right?16:0,nullptr);
        effect.children[first+j]=h;
    }
    for(int j=0;j<4;++j) {
        Handle &h=effect.children[first+j];
        Object *child=animation->lookup(h);
        if(!child) { h.v=0;continue; }
        child->blue=j==3?u8(44-owner.blue):owner.blue;
        child->green=j==3?u8(44-owner.green):owner.green;
        child->red=j==3?u8(44-owner.red):owner.red;
        child->alpha_value=owner.alpha_value;
        child->integers[0]=owner.integers[0];
    }
}
__declspec(dllexport) int __cdecl support_4d9960(Object *owner) {
    auto *effect=static_cast<Timed*>(owner->buffer);
    effect->near_point=effect->far_point=effect->center=owner->world;
    effect->far_point=radial_endpoint(effect->far_point,owner->angle.z,300.f);
    effect->near_point=radial_endpoint(effect->near_point,owner->angle.z+owner->extra.z,150.f);
    if (effect->time.previous!=effect->time.current && effect->time.current<50)
        spawn_effect_quartet(*effect,*owner);
    int active=0;
    for (int i=0;i<200;++i) {
        Handle &h=effect->children[i];
        Object *child=animation->lookup(h);
        if (!child) { h.v=0; continue; }
        child->delay=owner->ancestor_delay();
        if (effect->phase[i]==0) begin_child_trajectory(*effect,*owner,*child,i);
        else if(effect->phase[i]==1 && child->age.current>=owner->integers[0]+1) {
            const float radial=trail_outward(rng4,20.f);
            const float angle=rng4.angle();
            const Vec next=radial_endpoint(owner->world,angle,radial);
            const float speed=trail_outward(rng4,20.f);
            const float direction=rng4.angle();
            const Vec terminal={float(runtime_cos(double(direction))*double(speed)),
                                float(runtime_sin(double(direction))*double(speed)),0.f};
            child->path.support_407ba0(owner->integers[0],8,&effect->previous_endpoint[i],
                                 &next,&effect->previous_velocity[i],&terminal);
            effect->phase[i]=2;
        }
        ++active;
    }
    if(!active) return -1;
    effect->time++;
    return 0;
}
