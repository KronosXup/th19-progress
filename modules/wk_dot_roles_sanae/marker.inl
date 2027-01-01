unsigned *ActorPool::create_circle(unsigned *out, const Vec *p, float radius, float step,
                                   int frames, int damage) {
    *out = serial;
    auto *value = acquire_region();
    if (value) {
        int which = index;
        value->index = which;
        value->side = &drop_sides[which];
        value->flags = (value->flags & ~0x3eu) | 3u;
        clear_bytes(&value->motion,0,sizeof(ActorMotion));
        ActorMotion *movement=&value->motion;
        movement->position=*p;
        value->radius=radius;
        value->growth=step;
        Clock *t = &value->time;
        if (!(t->flags & 1)) {
            t->current = 0;
            t->fraction = 0.f;
            t->slot = 0;
            t->flags |= 1;
        }
        t->current = frames;
        t->fraction = float(frames);
        t->previous = frames-1;
        value->value = damage;
        value->extra = 0;
        value->limit = 9999999;
        value->state = 1;
        value->special = 0;
        value->damage = 0;
        value->cooldown = 0;
        value->total = 0;
        *out = value->token;
    } else {
        *out = 0;
    }
    return out;
}

struct CircleRequest {
    Vec center;
    float radius, step;
    int lifetime, kind;
};
extern "C" __declspec(dllexport) unsigned submit_circle(ActorPool *pool,const CircleRequest *request) {
    unsigned result;
    pool->create_circle(&result,&request->center,request->radius,request->step,request->lifetime,request->kind);
    return result;
}
