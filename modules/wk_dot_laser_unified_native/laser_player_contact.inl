
namespace laser_geometry {
inline Pair rotate(const Pair &p,float angle) {
    const float sn=float(runtime_sin(double(angle))),cs=float(runtime_cos(double(angle)));
    return {p.x*cs-p.y*sn,p.x*sn+p.y*cs};
}
inline float square(float x){return x*x;}
bool circle_rect(const Vec &origin, float width,float height,float heading,const Vec &point,float radius) {
    const Pair p=rotate({point.x-origin.x,point.y-origin.y},-heading);
    const float x=p.x<0.f?-p.x:p.x, y=p.y<0.f?-p.y:p.y, hw=width/2,hh=height/2;
    if (x<=hw+radius && y<=hh) return true;
    if (x<=hw && y<=hh+radius) return true;
    return square(p.x-hw)+square(p.y-hh)<square(radius)
        || square(p.x+hw)+square(p.y-hh)<square(radius)
        || square(p.x-hw)+square(p.y+hh)<square(radius)
        || square(p.x+hw)+square(p.y+hh)<square(radius);
}
Vec closest_point(const Vec &origin,float extent,float theta,const Vec &target){
    const Pair p=rotate({target.x-origin.x,target.y-origin.y},-theta);
    const float h=extent/2.f;
    float along=0.f;
    if(p.x > -h && p.x < h)along=p.x;
    else if(p.x>0.f)along=h;
    else if(p.x<0.f)along=-h;
    const Pair q=rotate({along,0.f},theta);
    return Vec(q.x+origin.x,q.y+origin.y,origin.z+0.f);
}
}
int ShootingPlayer::touched_by_beam(const Vec *c,float length,float width,float angle,int check_only) {
    Vec ctr=*c;
    const float radius=focused?focused_radius:normal_radius;
    const float hit=float(owner->profile->read_hit_scale())*radius/100.f;
    const float outer=(focused?focused_radius:normal_radius)+30.f;
    if(!laser_geometry::circle_rect(ctr,length,width,angle,position,outer))return 0;
    if(!laser_geometry::circle_rect(ctr,length,width,angle,position,hit))return 2;
    if(scene && scene->overlay)return 0;
    if(check_only)return 2;
    if(state==2 || state==4 || state==3 || protection.current>0)return 0;
    if(guard.state==1 && guard.support_544c90()){
        frame.set(0);state=5;
        heading=direction_atan(position.y-c->y,position.x-c->x);
        return 0;
    }
    support_545e10();return 1;
}
int AlertSource::overlaps_beam(const Vec *c,float heading,float width,float length) const{
    return enabled()?aura->box_contact(c,heading,width,length):0;
}
// Infinite beams give a direct player contact or graze priority over aura geometry.
int LaserInfiniteInf::suspend(int check_only){
    auto *box=static_cast<LaserHitbox*>(storage);
    near_end.contact_flag=0;
    if(!(field&0x40)){if(!refresh_contact(nullptr))return 0;}
    else if(!(box->flags&8u))return 0;
    Vec center=box->center,target{};
    auto *player=static_cast<ShootingPlayer *>(arena->player);
    int hit=player->touched_by_beam(&center,box->reach,box->width,box->heading,check_only);
    if(hit==2)target=arena->player->position;
    else if(hit==0 && arena->alert->enabled() && arena->alert->overlaps_beam(&center,box->heading,box->width,box->reach))
        target=arena->alert->field_center;
    else if(hit==1){
        Vec size(32.f,32.f,0.f);contact11(&arena->player->position,&size,0.f,0,1);return 0;
    }else{contact_option=0;return 0;}
    ++contact_option;
    if(spawn_clock.current%8==0) {
        Vec nearest=laser_geometry::closest_point(center,box->reach,box->heading,target);
        static_cast<ShootingPlayer*>(arena->player)->support_549fb0(&nearest,field_tint);
    }
    near_end.set_graze(int(contact_option));spawn_clock++;
    return 0;
}
// Straight beams also shrink their speed to .75 on an overlapping aura before testing the player.
int LaserLineInf::suspend(int check_only){
    auto *box=static_cast<LaserHitbox*>(storage);head.contact_flag=0;
    if(!(field&0x40)){if(!refresh_contact(nullptr))return 0;}
    else if(!(box->flags&8u))return 0;
    field_scale=1.f;
    Vec center=box->center,target{};int aura_hit=0;
    if(arena->alert->enabled()){
        aura_hit=arena->alert->overlaps_beam(&center,box->heading,box->width,box->reach);
        if(aura_hit){speed_scale=.75f;target=arena->alert->field_center;}
    }
    auto *player=static_cast<ShootingPlayer*>(arena->player);
    int hit=player->touched_by_beam(&center,box->reach,box->width,box->heading,check_only);
    if(hit==2)target=arena->player->position;
    else if(hit==1){
        Vec size(32.f,32.f,0.f);contact11(&arena->player->position,&size,0.f,0,1);return 0;
    }else if(hit!=0 || !aura_hit){contact_option=0;return 0;}
    ++contact_option;
    if(spawn_clock.current%8==0){
        auto nearest=laser_geometry::closest_point(center,box->reach,box->heading,target);
        static_cast<ShootingPlayer*>(arena->player)->support_549fb0(&nearest,field_tint);
    }
    head.set_graze(int(contact_option));spawn_clock++;
    return 0;
}

namespace laser_geometry {
float project_to_centerline(const Vec &origin,const Vec &target,float extent,float angle,Vec *result) {
    Vec difference(target.x-origin.x,target.y-origin.y,0.f);
    const float opposite=-angle;
    float sn=wave_sin(opposite),cs=wave_cos(opposite);
    Vec local(difference.x*cs-difference.y*sn,difference.y*cs+difference.x*sn,0.f);
    Vec nearest(0.f,0.f,0.f);
    if(local.x>-extent/2.f && local.x<extent/2.f)nearest.x=local.x;
    else if(local.x>0.f)nearest.x=extent/2.f;
    else if(local.x<0.f)nearest.x=-extent/2.f;
    Vec delta=nearest-local;
    float distance=float(runtime_sqrt(double(delta.x*delta.x+delta.y*delta.y)));
    sn=wave_sin(angle);cs=wave_cos(angle);
    *result=Vec(nearest.x*cs-nearest.y*sn+origin.x,nearest.y*cs+nearest.x*sn+origin.y,origin.z+nearest.z);
    return distance;
}
}
// Examine active samples and select the first graze contact.
int LaserCurveInf::suspend(int check_only) {
    auto *sample=static_cast<LaserHitbox*>(storage);
    auto *selected=sample;
    if(!(field&0x40))refresh_contact(nullptr);
    if(storage_phase) {
        Vec center(0.f,0.f,0.f),target(0.f,0.f,0.f);
        int grazed=0;
        for(int i=0;i<storage_phase;++i,++sample) {
            center=sample->center;
            const int hit=static_cast<ShootingPlayer*>(arena->player)->touched_by_beam(&center,sample->reach,sample->width,sample->heading,check_only);
            const Vec *where;
            if(hit==2)where=&arena->player->position;
            else if(hit==0 && arena->alert->enabled() && arena->alert->enabled() && arena->alert->aura->box_contact(&center,sample->heading,sample->width,sample->reach))where=&arena->alert->field_center;
            else if(hit==1) {
                Vec size(32.f,32.f,0.f);
                contact11(&arena->player->position,&size,0.f,0,1);
                continue;
            } else {contact_option=0;continue;}
            if(!grazed) {grazed=1;selected=sample;target=*where;}
            else contact_option=0;
        }
        if(grazed && spawn_clock.current%8==0) {
            Vec nearest(0.f,0.f,0.f);
            laser_geometry::project_to_centerline(selected->center,target,selected->reach,selected->heading,&nearest);
            static_cast<ShootingPlayer*>(arena->player)->support_549fb0(&nearest,field_tint);
            ++contact_option;
        }
        spawn_clock++;
    }
    return 0;
}

int LaserCurveInf::refresh_contact(LaserHitbox *out) {
    field|=0x40;
    field_scale=1.f;
    auto *sample=positions;
    auto *box=static_cast<LaserHitbox*>(storage);
    int generated=0;
    float distance=0.f;
    for(int i=0;i<packet.position_count-1;++i,++sample) {
        Vec middle(0.f,0.f,0.f);
        motion_polar(middle,sample->heading,sample->length*.5f);
        middle+=sample->position;
        distance+=sample->length;
        if(distance>=16.f) {
            Vec offset(0.f,0.f,0.f);
            motion_polar(offset,heading,sample->length/2.f);
            const float width=beam_width*.5f;
            box->center=offset+middle;
            box->reach=sample->length*1.1f;
            box->width=width*contact_scale;
            box->heading=sample->heading;
            box->previous_heading=sample->heading;
            box->flags=(box->flags&~3u)|4u;
            box->pace=sample->length;
            ++box;++generated;
        }
    }
    storage_phase=generated;
    if(out) {
        auto *origin=static_cast<const LaserHitbox*>(storage);
        for(int i=0;i<generated;++i)out[i]=origin[i];
    }
    return generated;
}
