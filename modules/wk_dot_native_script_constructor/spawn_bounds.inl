#include <emmintrin.h>
extern "C" { extern const float ecl_motion_two,ecl_motion_pi,ecl_motion_grid; double runtime_sin(double); double runtime_cos(double); double runtime_atan2(double,double); double ecl_floor(double); void ecl_polar(float,float,Vec*); }
float vector_bearing(float y,float x);
struct SpawnAngle {
    static inline float wrap(float v){
        const float pi=3.1415927410125732f;
        if(v>pi){
            int n=0;
            do{v-=pi*2.f;if(n++>32)break;}while(v>pi);
        }else if(v<-pi){
            int n=0;
            do{v+=pi*2.f;if(n++>32)break;}while(v<-pi);
        }
        return v;
    }
};
inline void store_motion_position(Vec &p,float x,float y,float z){
    __m128 pair=_mm_unpacklo_ps(_mm_set_ss(x),_mm_set_ss(y));
    _mm_storel_epi64(reinterpret_cast<__m128i*>(&p),_mm_castps_si128(pair));
    p.z=z;
}
void Motion::step_motion(){
    if(flags&0x20)return;
    Vec result={0,0,0};
    switch(flags&15){
    case 0: {
        Vec d=delta;
        pos.x=d.x+pos.x;pos.y=d.y+pos.y;pos.z=d.z+pos.z;
        break;
    }
    case 2:{
        ecl_polar(heading,radius,&result);
        store_motion_position(pos,result.x+delta.x,result.y+delta.y,delta.z+result.z);
        break;
    }
    case 3:{
        float a=SpawnAngle::wrap(heading-axis);
        ecl_polar(a,radius,&result);
        result.x*=ratio;
        float s=runtime_sin(axis),c=runtime_cos(axis);
        float x=c*result.x-result.y*s,y=result.y*c+s*result.x;
        store_motion_position(pos,x+delta.x,y+delta.y,delta.z+0.f);
        break;
    }
    case 4:{
        Vec previous=pos;
        base.x=delta.x+base.x;base.y=delta.y+base.y;base.z=delta.z+base.z;
        float a=SpawnAngle::wrap(axis+ecl_motion_pi/ecl_motion_two);
        float r=float(runtime_sin(double(phase)))*radius*motion_scale;
        ecl_polar(a,r,&result);
        store_motion_position(pos,result.x+base.x,result.y+base.y,base.z+result.z);
        Vec diff={pos.x-previous.x,pos.y-previous.y,pos.z-previous.z};
        heading=vector_bearing(diff.y,diff.x);
        break;
    }
    }
    pos.x=float(ecl_floor(double(pos.x*ecl_motion_grid)))/ecl_motion_grid;
    pos.y=float(ecl_floor(double(pos.y*ecl_motion_grid)))/ecl_motion_grid;
}
void Enemy::constrain_world(){
    float x=controlled[1].pos.x,y=controlled[0].pos.y,z=controlled[1].pos.z;
    x+=controlled[0].pos.x;y+=controlled[1].pos.y;z+=controlled[0].pos.z;
    x-=world.pos.x;y-=world.pos.y;z-=world.pos.z;
    world.delta.x=x;world.delta.y=y;world.delta.z=z;
    world.step_motion();
    if(!(status_flags&2))return;
    if(world.pos.x<limits.left())world.pos.x=limits.left();
    else if(world.pos.x>limits.right())world.pos.x=limits.right();
    if(world.pos.y<limits.top())world.pos.y=limits.top();
    else if(world.pos.y>limits.bottom())world.pos.y=limits.bottom();
    x=world.pos.x-controlled[1].pos.x;y=world.pos.y-controlled[1].pos.y;z=world.pos.z-controlled[1].pos.z;
    controlled[0].pos.x=x;controlled[0].pos.y=y;controlled[0].pos.z=z;
}
namespace interpolation_math {
constexpr float pi=3.1415927410125732f;
inline float square(float a) { return a * a; }
inline float cube(float a) { return a * a * a; }
inline float fourth(float a) { return a * a * a * a; }
inline float overshoot(float x, float p) {
    return (square(x - p) / square(1.f - p) - square(p) / square(1.f - p)) /
           (1.f - square(p) / square(1.f - p));
}
float ease(int mode, float elapsed, float duration) {
    if (duration == 0.f)
        return 1.f;
    float t = elapsed / duration;
    switch (mode) {
    case 1:
        return square(t);
    case 2:
        return cube(t);
    case 3:
        return fourth(t);
    case 4:
        return 1.f - square(1.f - t);
    case 5:
        return 1.f - cube(1.f - t);
    case 6:
        return 1.f - fourth(1.f - t);
    case 9:
        t *= 2.f;
        return t < 1.f ? square(t) / 2.f : (2.f - square(2.f - t)) / 2.f;
    case 10:
        t *= 2.f;
        return t < 1.f ? cube(t) / 2.f : (2.f - cube(2.f - t)) / 2.f;
    case 11:
        t *= 2.f;
        return t < 1.f ? fourth(t) / 2.f : (2.f - fourth(2.f - t)) / 2.f;
    case 12:
        t *= 2.f;
        return t < 1.f ? .5f - square(1.f - t) / 2.f : .5f + square(t - 1.f) / 2.f;
    case 13:
        t *= 2.f;
        return t < 1.f ? .5f - cube(1.f - t) / 2.f : .5f + cube(t - 1.f) / 2.f;
    case 14:
        t *= 2.f;
        return t < 1.f ? .5f - fourth(1.f - t) / 2.f : .5f + fourth(t - 1.f) / 2.f;
    case 15:
        return 0.f;
    case 16:
        return 1.f;
    case 18:
        return float(runtime_sin(t * pi / 2.f));
    case 19:
        return 1.f - float(runtime_sin(t * pi / 2.f + pi / 2.f));
    case 20:
        t *= 2.f;
        return t < 1.f ? float(runtime_sin(t * pi / 2.f)) / 2.f
                       : .5f + (1.f - float(runtime_sin(t * pi / 2.f))) / 2.f;
    case 21:
        t *= 2.f;
        return t < 1.f ? (1.f - float(runtime_sin(t * pi / 2.f + pi / 2.f))) / 2.f
                       : .5f + float(runtime_sin((t - 1.f) * pi / 2.f)) / 2.f;
    case 22:
        return overshoot(t, .25f);
    case 23:
        return overshoot(t, .3f);
    case 24:
        return overshoot(t, .35f);
    case 25:
        return overshoot(t, .38f);
    case 26:
        return overshoot(t, .4f);
    case 27:
        return 1.f - overshoot(1.f - t, .25f);
    case 28:
        return 1.f - overshoot(1.f - t, .3f);
    case 29:
        return 1.f - overshoot(1.f - t, .35f);
    case 30:
        return 1.f - overshoot(1.f - t, .38f);
    case 31:
        return 1.f - overshoot(1.f - t, .4f);
    case 0:
    case 7:
    case 8:
    case 17:
    default:
        return t;
    }
}
}


float ScalarTrack::step(){
    if(duration>0){
        clock++;
        if(clock.current>=duration){
            clock.assign(duration);duration=0;
            return mode==7||mode==17?first:last;
        }
    }else if(duration==0){
        return mode==7||mode==17?first:last;
    }
    if(mode==7){first=last+first;current=first;return current;}
    if(mode==17){first=first+b;b=last+b;current=first;return current;}
    float t=clock.fraction;
    if(mode==8){
        t/=float(duration);
        float u=1.f-t;float a0=(t-1.f)*(t-1.f)*(2.f*t+1.f)*first;
        float a1=u*u*t*a;
        float b0=(3.f-2.f*t)*(t*t)*last;
        float b1=(t-1.f)*t*t*b;
        current=((b0+a0)+a1)+b1;
    }else{
        float u=interpolation_math::ease(mode,t,float(duration));
        current=(last-first)*u+first;
    }
    return current;
}

namespace {
inline float hermite_track(float x,float y,float a,float b,float t){
    float u=1.f-t;
    float first=(t-1.f)*(t-1.f)*(2.f*t+1.f)*x;
    float last=(3.f-2.f*t)*(t*t)*y;
    return ((last+first)+u*u*t*a)+(t-1.f)*t*t*b;
}
inline float tween_track(float x,float y,float a,float b,int mode,float elapsed,int duration){
    if(mode==8)return hermite_track(x,y,a,b,elapsed/float(duration));
    return (y-x)*interpolation_math::ease(mode,elapsed,float(duration))+x;
}
}
XY *PairTrack::step(XY *out){
    if(duration>0){
        clock++;
        if(clock.current>=duration){clock.assign(duration);duration=0;}
    }
    if(!duration){*out=mode==7||mode==17?first:last;return out;}
    XY next;
    if(mode==7){
        next={first.x+last.x,first.y+last.y};first=next;
    }else if(mode==17){
        next={first.x+b.x,first.y+b.y};first=next;
        b.x=b.x+last.x;b.y=last.y+b.y;
    }else{
        if(mode==8){
            float t=clock.fraction/float(duration);
            next={hermite_track(first.x,last.x,a.x,b.x,t),hermite_track(first.y,last.y,a.y,b.y,t)};
        }else{
            float t=interpolation_math::ease(mode,clock.fraction,float(duration));
            next={(last.x-first.x)*t+first.x,(last.y-first.y)*t+first.y};
        }
    }
    current=next;*out=current;return out;
}
Vec *PositionTrack::step(Vec *out){
    if(duration>0){
        clock++;
        if(clock.current>=duration){clock.assign(duration);duration=0;}
    }
    const int mode=modes[3];
    if(!duration){*out=mode==7||mode==17?from:to;return out;}
    if(flags&1){
        float *now=&value.x,*start=&from.x,*end=&to.x,*a=&this->a.x,*b=&this->b.x;
        for(int i=0;i<3;++i){
            switch(modes[i]){
            case 7:start[i]=end[i]+start[i];now[i]=start[i];break;
            case 17:start[i]=b[i]+start[i];b[i]=end[i]+b[i];now[i]=start[i];break;
            default:now[i]=tween_track(start[i],end[i],a[i],b[i],modes[i],clock.fraction,duration);break;
            }
        }
    }else if(mode==7){
        from=from+to;value=from;
    }else if(mode==17){
        from=from+b;value=from;b=b+to;
    }else if(mode==8){
        float t=clock.fraction/float(duration);
        value={hermite_track(from.x,to.x,a.x,b.x,t),hermite_track(from.y,to.y,a.y,b.y,t),hermite_track(from.z,to.z,a.z,b.z,t)};
    }else{
        float t=interpolation_math::ease(mode,clock.fraction,float(duration));
        value={(to.x-from.x)*t+from.x,(to.y-from.y)*t+from.y,(to.z-from.z)*t+from.z};
    }
    *out=value;return out;
}
void Motion::prepare_delta(){
    if(flags&0x20)return;
    switch(flags&15){
    case 0:{
        float r=speed*motion_scale;
        delta.x=float(runtime_cos(double(heading))*double(r));
        delta.y=float(runtime_sin(double(heading))*double(r));
        if(drag>0.f){
            delta.x=delta.x-drag*delta.x;delta.y=delta.y-drag*delta.y;delta.z=delta.z-drag*delta.z;
        }
        if(flags&0x10){
            float a=increment*motion_scale;
            heading=SpawnAngle::wrap((a-a*drag)+heading);
        }
        break;
    }
    case 2:case 3:{
        float change=increment*motion_scale;
        radius=(change-change*drag)+radius;
        float shift=speed*motion_scale;
        heading=SpawnAngle::wrap((shift-shift*drag)+heading);
        break;
    }
    case 4:{
        float shift=increment*motion_scale;
        phase=SpawnAngle::wrap(phase+(shift-shift*drag));
        float r=speed*motion_scale;
        delta.x=float(runtime_cos(double(axis))*double(r));
        delta.y=float(runtime_sin(double(axis))*double(r));
        delta.z=0;
        break;
    }
    }
}

extern "C" { Vec ecl_motion_relative_offset={}; }
void Enemy::advance_motion_channels(){
    previous_world=world;
    if(scalar_tracks[0].duration && (controlled[0].flags&15)!=2 && (controlled[0].flags&15)!=3)
        controlled[0].heading=SpawnAngle::wrap(SpawnAngle::wrap(scalar_tracks[0].step()));
    if(scalar_tracks[1].duration)controlled[0].speed=scalar_tracks[1].step();
    if(scalar_tracks[2].duration && (controlled[1].flags&15)!=2 && (controlled[1].flags&15)!=3)
        controlled[1].heading=SpawnAngle::wrap(SpawnAngle::wrap(scalar_tracks[2].step()));
    if(scalar_tracks[3].duration)controlled[1].speed=scalar_tracks[3].step();
    if(pair_tracks[0].duration){XY v;pair_tracks[0].step(&v);controlled[0].radius=v.x;controlled[0].increment=v.y;}
    if(pair_tracks[1].duration){XY v;pair_tracks[1].step(&v);controlled[1].radius=v.x;controlled[1].increment=v.y;}
    if(position_tracks[0].duration){
        Vec pos;position_tracks[0].step(&pos);
        controlled[0].delta={pos.x-controlled[0].pos.x,pos.y-controlled[0].pos.y,pos.z-controlled[0].pos.z};
    }else controlled[0].prepare_delta();
    if(position_tracks[1].duration){
        Vec pos;position_tracks[1].step(&pos);
        controlled[1].delta={pos.x-controlled[1].pos.x,pos.y-controlled[1].pos.y,pos.z-controlled[1].pos.z};
    }else controlled[1].prepare_delta();
    controlled[0].step_motion();
    if(status_flags&0x400u){
        controlled[1].pos.x+=ecl_motion_relative_offset.x;
        controlled[1].pos.y+=ecl_motion_relative_offset.y;
        controlled[1].pos.z+=ecl_motion_relative_offset.z;
    }
    controlled[1].step_motion();
    constrain_world();

}

void Motion::reset_motion(){ if((flags&15)==4)base=pos; step_motion(); }

extern "C" {StageVisualStore *global_stage_visual;}
VisualBank *ArrivalManager::bank(unsigned slot)const{
 if(slot==29)return global_stage_visual->visual;
 if(!slot)return side->shot_visual->visual;
 if(slot==1)return side->team_visual->visual;
 if(slot>=30)__fastfail(8);
 return banks[slot];
}
extern "C" double __cdecl runtime_fabs(double);
inline float motion_magnitude(float v){return float(runtime_fabs(double(v)));}
float Object::world_scale_y()const{float s=1.f;if(visual_parent && !(visual_flags&0x100))s=visual_parent->world_scale_y();return s*offset_y;}
float Object::world_scale_x()const{float s=1.f;if(visual_parent && !(visual_flags&0x100))s=visual_parent->world_scale_x();return s*offset_x;}
void Object::retire_tree(){state=1;for(Link *n=children.next;n;n=n->next)if(n->object)n->object->retire_tree();}
int Enemy::update_motion_effects(){
 advance_motion_channels();
 if(status_flags&16){
   int direction=world.delta.x<-.03f?-1:(world.delta.x>.03f?1:0);
   if(visual_direction!=direction){
     int offset=0;
     switch(visual_direction){
       case -1:offset=direction==0?3:2;break;
       case 0:offset=direction==-1?1:2;break;
       case 1:offset=direction==0?4:1;break;
     }
     Handle &h=handles[0];Object *vm=h.resolve(animation);
     Vec pos={};VisualBank *b=side->manager->bank(finish_family);
     if(vm){pos=vm->pos;Object *p=animation->lookup(h);if(p)p->retire_tree();h.v=0;}
     Handle next;b->create(&next,0,visual_script_base+offset,&pos,0.f,group_state+7,8,nullptr);h=next;visual_direction=direction;
   }
 }
 Object *vm=handles[0].resolve(animation);
 if(vm){
   float y=1.f;if(vm->visual_parent&&!(vm->visual_flags&0x100))y=vm->visual_parent->world_scale_y();
   world_size_y=motion_magnitude((y*vm->offset_y)*vm->extra_y);
   float x=1.f;if(vm->visual_parent&&!(vm->visual_flags&0x100))x=vm->visual_parent->world_scale_x();
   world_size_x=motion_magnitude((x*vm->offset_x)*vm->extra_x);
 }
 if(world.pos.x+world_size_y/2.f< -296.f/2.f || world.pos.x-world_size_y/2.f>296.f/2.f){
   if(status_flags&1)return render_flags&4?0:-1;return 0;
 }
 if(world.pos.y+world_size_x/2.f<0.f||world.pos.y-world_size_x/2.f>448.f){
   if((status_flags&1)&&!(render_flags&8))return -1;return 0;
 }
 status_flags|=1;return 0;
}
static_assert(__builtin_offsetof(Enemy,visual_script_base)==0x280 && __builtin_offsetof(Enemy,visual_direction)==0x284 && __builtin_offsetof(Enemy,group_state)==0x28c);
static_assert(__builtin_offsetof(Object,offset_x)==0x54 && __builtin_offsetof(Object,extra_y)==0x78);
