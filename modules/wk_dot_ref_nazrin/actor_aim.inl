extern "C" double __cdecl runtime_atan2(double y,double x);
int ActorEvent::support_54b830(int) {
    const float pi=3.1415927410125732f;
    float y=motion.position.y-side->player->position.y;
    float x=motion.position.x-side->player->position.x;
    float angle;
    if(y==0.f && x==0.f) angle=pi/2.f;
    else angle=float(runtime_atan2(double(y),double(x)));
    float value=float(rng1.next());
    float sym=value/(float(rng1.range)/2.f-1.f)-1.f;
    motion.heading=Math::wrap((pi/180.f)*sym*2.f+angle);
    motion.speed=16.f;
    return 0;
}
int ActorEvent::support_54b9a0(int) {
    float value=float(rng1.next());
    Manager *m=animation;
    auto &position=motion.position;
    position.x+=(value/(float(rng1.range)/2.f-1.f)-1.f)*32.f;
    if(Object *o=m->lookup(animation_handle)) {
        o->stretch.x=2.f;
        o->stretch.y=2.f;
    }
    return 0;
}
