static_assert(__builtin_offsetof(Notice,channels)+20*sizeof(Notice::Channel)==0x1c64);
inline void AttackSlot::track_beam(float target) {
    const Angle current=motion.heading, desired(target);
    if (float(runtime_abs((current-desired).value))<.001f) {
        const Angle change((desired-current).value*.1f);
        motion.heading=Angle((change+current).value);
    } else motion.heading=Angle(desired.value);
}
inline void AttackSlot::place_beam(const Vec &start) {
    notice.channels[20].device->set_pan(int(context->player->position.x*1000.f/192.f));
    if(width<512.f){
        width+=18.f;
        if(auto *field=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token)) field->width=width;
    }
    Vec half{};
    ring_polar(&half,motion.heading.value,width/2.f);
    const Vec center(start.x+half.x,start.y+half.y,0);
    if(auto *o=animation->lookup(display)) {
        o->width=width;o->size_dirty=1;
        o->pivot.x=width/512.f;o->offset_dirty=1;
    }
    if(auto *field=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token)) field->motion.pos=center;
    if(!mode && active==1 && power==1) {animation->support_4cb830(display,3);power=0;}
}
inline void AttackSlot::release_beam(const RegionRecipe &recipe) {
    if(auto *field=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token))field->release_live();
        active=2;animation->support_4cb830(display,1);owner->progress[recipe.channel]=0;stop_channel(20);
}
inline const RegionRecipe &beam_recipe(const AttackSlot &shot) {
    return static_cast<ShootingPlayer *>(shot.context->player)->config->groups[int(shot.code)>>8][shot.code&255];
}
int AttackSlot::support_54c830() {
    Vec start=motion.pos;
    const RegionRecipe &recipe=beam_recipe(*this);
    track_beam(recipe.angle);
    if (active==2) return 0;
    place_beam(start);
    if (active==1 && (life.current>=120 || (scene && scene->overlay) || !context->focus_gate))
        release_beam(recipe);
    mode=0;
    return 0;
}
int AttackSlot::support_54d370() {
    const RegionRecipe &recipe=beam_recipe(*this);
    Vec start;
    if (origin) {
        auto &where = static_cast<const ShotSource *>(origin)->position;
        start=Vec(float(where.x)/128.f,float(where.y)/128.f,0.f);
    } else start=context->player->position;
    motion.pos=start;
    motion.pos.x+=recipe.x; motion.pos.y+=recipe.y; motion.pos.z+=0.f;
    track_beam(recipe.angle);
    if (active==2) return 0;
    place_beam(start);
    if (active==1) {
        const int period=recipe.duration;
        if ((!period && owner->a.current<0) || context->player->state==2 || context->player->state==4 ||
            (owner->unknown&1) || (scene && scene->overlay) || !context->focus_gate ||
            (period>0 && life.current>=period) || (!period && context->alert->pending>0))
            release_beam(recipe);
    }
    mode=0;
    return 0;
}
static_assert(__builtin_offsetof(ActorPlayer,state)==0x10 && __builtin_offsetof(AlertSource,pending)==0x94 &&
    __builtin_offsetof(RegionRecipe,duration)==0x3c && __builtin_offsetof(AttackPool,unknown)==0x12910);

// Slots 3 and 9 have independent physical entries in the retail image; both implement this event.
int AttackSlot::support_54c5f0(const Vec *,const float *,float,float) {
    auto &center=motion.pos;
    ActorPool *pool=context->actors;
    const RegionRecipe &entry=static_cast<BombPilot *>(context->player)->config->groups[int(code)>>8][code&0xff];
    auto *actor=pool->lookup(pool->create_circle(&center,24.f,1.f,16,entry.kind).value);
    if (!actor) return 0;
    actor->state=2;
    actor->motion.speed=.3f;
    actor->motion.heading.value=wrap(-pi/2.f);
    animation->support_4cb830(display,1);
    active=2;
    auto *old=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token);
    if (!old) return 0;
    old->release_live();
    motion.speed=.3f;
    actor_token=0;
    old->motion=motion;
    notice.enqueue(65,int(center.x*1000.f/192.f));
    return script;
}
