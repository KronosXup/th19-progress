inline ActorRecord *live_marker(unsigned id) {
    if(!drop_sides[0].actors)return nullptr;
    if(id&0xf0000)return drop_sides[1].actors->lookup(id);
    return drop_sides[0].actors->lookup(id);
}
int MarkerEmitter::support_51c8c0() {
    if (age.current==lifetime-10)
        animation->support_4cb830(animation_handle,1);
    else if (age.current>=lifetime)
        return 1;
    const float radius=size.support_402c30();
    if(auto *record=live_marker(token))record->radius=radius;
    FieldShot *shot=drop_sides[options].view->support_40e0d0();
    Vec target;
    target.x=0.f;
    target.y=0.f;
    target.z=0.f;
    for (;shot;shot=drop_sides[options].view->next_shot()) {
        if (shot->state!=1 || static_cast<unsigned short>(shot->kind)>3)continue;
        const float dy=position.y-shot->position.y;
        const Vec &at=shot->position;
        const float dx=position.x-at.x;
        const bool inside=(dx*dx+dy*dy<=((radius+1.f)*(radius+1.f)));
        if (!inside)continue;
        shot->retire(0);
        target.x=unit_spread(rng1)*16.f+at.x;
        target.y=unit_vertical(rng1)*32.f;
        const float scale=shot->size;
        if (mode!=2) {
            const int elapsed=marker_resources->elapsed;
            bool alternate;
            if(elapsed>=10800)alternate=rng1.next()%10>=7;
            else if(elapsed>=7200)alternate=rng1.next()%10>=8;
            else if(elapsed>=3600)alternate=rng1.next()%10>=9;
            else alternate=false;
            if (alternate)
                marker_resources->support_51c650(options,&at,&target,4,shot->theme,scale+.5f);
            else
                marker_resources->support_51c650(options,&at,&target,int(shot->kind),shot->theme,scale+.5f);
        } else {
            marker_resources->support_51c650(options,&at,&target,6,shot->theme,scale+.5f);
        }
        gauge(options).add(0);
        gauge(options).support_548bc0(30,&at);
        gauge(options).support_548d00(1,&at);
        if (gauge(options).count>=10) {
            auto *meter=drop_sides[options].role_meter;
            if(!meter->status)++meter->boss_points;
            meter=drop_sides[options].role_meter;
            if(!meter->pending_mode)++meter->extra_points;
        }
    }
    age++;
    return 0;
}

inline void release_award(void *object) {
    if (object) {
        CreationLock hold(allocation_mutex());
        release_actor_record(object);
    }
}
void MarkerEmitter::support_51c7f0() {
    link.detach();
    animation_handle.support_4cb3d0();
    if (auto *record=live_marker(token)) record->release_live();
    release_award(this);
}
void Route::support_51b3d0() {
    node.detach();
    main.support_4cb3d0();
    release_award(this);
}
