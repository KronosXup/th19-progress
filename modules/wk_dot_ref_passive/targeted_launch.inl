// Enemy selection and identity on the same physical projectile that the launcher allocates.
ShotEnemy *FocusGate::support_40fb70(unsigned id) {
    if(!id)return nullptr;
    for(auto *n=enemies.first();n;n=enemies.advance())if(n->object->id==id){enemies.end();return n->object;}
    enemies.end();return nullptr;
}
FoundTarget FocusGate::support_508530(const Vec &at,float radius) {
    float best=radius*radius;ShotEnemy *winner=nullptr;
    for(auto *n=enemies.first();n;n=enemies.advance()){
       auto *enemy=n->object;if(!enemy->targetable())continue;
       float dy=at.y-enemy->position.y,dx=at.x-enemy->position.x,distance=dx*dx+dy*dy;
       if(distance<best){best=distance;winner=enemy;}
    }
    enemies.end();FoundTarget result; result=winner;return result;
}
ShotEnemy *FoundTarget::support_50d3e0() const {
    ShotEnemy *enemy=nullptr;
    if (drop_sides[0].focus_gate)
        enemy=drop_sides[0].focus_gate->support_40fb70(value);
    if (!enemy && drop_sides[1].focus_gate)
        enemy=drop_sides[1].focus_gate->support_40fb70(value);
    return enemy;
}
__declspec(noinline) float __vectorcall support_407490(float y,float x) {
    return float(runtime_atan2(double(y),double(x)));
}
static inline float angle_from_shot(const Vec&from,const Vec&to){ return support_407490(to.y-from.y,to.x-from.x); }
int AttackSlot::support_54bc00(int) {
    FoundTarget target_id=context->focus_gate->support_508530(motion.pos,128.f);
    const unsigned &id=target_id.value;
    if (id) {
        ShotEnemy *target=nullptr;
        if (drop_sides[0].focus_gate) target=drop_sides[0].focus_gate->support_40fb70(target_id.value);
        if (!target && drop_sides[1].focus_gate) target=drop_sides[1].focus_gate->support_40fb70(target_id.value);
        const Vec &at=target->position;
        motion.heading.value=wrap(angle_from_shot(motion.pos,at));
    } else {
        motion.heading.value=wrap(-pi/2.f);
    }
    return 0;
}
template<bool Scatter> int track_from_slot(AttackSlot &shot){
    auto *manager=shot.context->focus_gate;
    if(!manager){shot.target_id=0u;return 0;}
    unsigned candidate=shot.target_id;
    if(!candidate){const Vec at=shot.motion.pos;shot.target_id=candidate=manager->support_508530(at,640.f).value;}
    if(candidate){
       if(!manager->support_40fb70(candidate)){shot.target_id=0u;return 0;}
       const auto *target=shot.target_id.support_50d3e0();
       if(target->targetable()){
           float angle=angle_from_shot(shot.motion.pos,target->position);
           if constexpr(Scatter)angle+=unit_spread(rng1)*pi*5.f/90.f;
           shot.motion.set_heading(angle);
       }else shot.target_id=0u;
    }
    return 0;
}
int AttackSlot::support_54b5c0(int){return track_from_slot<false>(*this);}
int AttackSlot::support_54b3f0(int){return track_from_slot<true>(*this);}
static_assert(__builtin_offsetof(AttackSlot,target_id)==0xa0);

int AttackSlot::support_54b270(int) {
    visible=true;
    const float sample=unit_spread(rng1);
    motion.heading.value=Math::wrap((pi/18.f)*sample-pi/2.f);
    area.turn=0.f; area.acceleration=0.f;
    return 0;
}
int AttackSlot::support_54acb0(int) {
    float sample=unit_spread(rng1);
    motion.turn((pi/18.f)*sample);
    return 0;
}
int AttackSlot::support_54afc0(int) {
    flags &=~1u;visible=true;
    const float &horizontal=static_cast<const BombPilot*>(context->player)->horizontal;
    float next;
    if(horizontal < -.1f)next=-pi/2.f-(pi/180.f)*6.f;
    else if(horizontal > .1f)next=(pi/180.f)*6.f-pi/2.f;
    else next=-pi/2.f;
    motion.heading.value=Math::wrap(next);
    return 0;
}
