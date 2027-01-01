inline float actor_random_offset(Rng &r,float amplitude) {
    const float value=float(r.next());
    return (value/(float(r.range)/2.f-1.f)-1.f)*amplitude;
}
int ActorEvent::support_54bf50(int,int,int,int) {
    Bank *bank=side->panel->effects();
    float amplitude=(3.1415927410125732f/180.f)*20.f;
    float direction=Math::wrap(actor_random_offset(rng4,amplitude)+motion.heading);
    Handle effect;
    bank->support_4cb960(&effect,bank->number,142,&motion.position,direction,-1,0,nullptr);
    return support_54fba0();
}

int ActorEvent::support_54da60(int,int,int,int) {
    Bank *bank=side->panel->effects();
    float amplitude=(3.1415927410125732f/180.f)*20.f;
    float direction=Math::wrap(actor_random_offset(rng1,amplitude)+motion.heading);
    direction=Math::wrap(direction+3.1415927410125732f);
    Handle effect;
    bank->support_4cb960(&effect,bank->number,142,&motion.position,direction,-1,0,nullptr);
    Object *o=animation->lookup(effect);
    o->red=127+(rng1()&127);
    o->green=64+(rng1()&63);
    o->blue=64+(rng1()&63);
    o->alpha_value=96+(rng1()&63);
    return support_54fba0();
}
void SizeLine::begin_transition(int n,int mode,const Pair *src,const Pair *dst) {
    frames=n;
    method=mode;
    first=*src;
    last=*dst;
    current=*src;
    start(time);
}
static_assert(__builtin_offsetof(Object,size_a)==0x1f8);
int ActorEvent::support_54bd90(int,int,int,int) {
    Bank *bank=side->panel->effects();
    float amplitude=(3.1415927410125732f/180.f)*20.f;
    float direction=Math::wrap(actor_random_offset(rng4,amplitude)+motion.heading);
    Handle effect;
    bank->support_4cb960(&effect,bank->number,142,&motion.position,direction,-1,0,nullptr);
    Object *o=animation->lookup(effect);
    Pair to{3.f,3.f},from{1.f,1.f};
    o->size_a.begin_transition(20,0,&from,&to);
    o->red=127+(rng4.next()&127);
    o->green=64+(rng4.next()&127);
    o->blue=64+(rng4.next()&63);
    return support_54fba0();
}
