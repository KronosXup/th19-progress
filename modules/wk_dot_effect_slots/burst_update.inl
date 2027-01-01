
// The timed pattern uses a local flight vector before opening a rotating cancel field.
inline Vec shot_displacement(const Vec &local,float heading) {
    const float sn=float(runtime_sin(double(heading))),cs=float(runtime_cos(double(heading)));
    return {cs*local.x-sn*local.y,cs*local.y+sn*local.x,local.z};
}
int AttackSlot::support_54aae0() {
    const RegionRecipe &rule=static_cast<BombPilot *>(context->player)->config->groups[int(code)>>8][code&255];
    if(life.current==rule.burst_frame) {
        motion.flags|=0x20;
        motion.speed=0.f;
        animation->support_4cb830(display,2);
        const float x=side==0?-100.f:100.f;
        notice.enqueue(27,int(x*1000.f/192.f));
    } else if(life.current>rule.burst_frame && life.current<=rule.burst_frame+10) {
        const Vec local={4.f,0.f,0.f};
        motion.pos+=shot_displacement(local,motion.heading.value);
    }
    if(life.current>=rule.burst_frame+10 && life.current<rule.burst_frame+20) {
        const Vec box={24.f,56.f,0.f};
        context->view->erase_rect(&motion.pos,&box,motion.heading.value,0,0);
        context->lasers->rectangle(&motion.pos,&box,motion.heading.value,0,1);
    }
    return 0;
}
static_assert(__builtin_offsetof(RegionRecipe,burst_frame)==0x40);
