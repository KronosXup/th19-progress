RegionId ActorPool::create_circle(const Vec *p, float radius, float step,
                                   int frames, int damage) {
    RegionId id{serial};
    auto *value = acquire_region();
    if (value) {
        int which = index;
        value->index = which;
        value->side = &drop_sides[which];
        value->flags = (value->flags & ~0x3eu) | 3u;
        clear_bytes(&value->motion,0,sizeof(Motion));
        Motion *movement=&value->motion;
        movement->pos=*p;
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
        id.value = value->token;
    } else {
        id.value = 0;
    }
    return id;
}

struct CircleRequest {
    Vec center;
    float radius, step;
    int lifetime, kind;
};
extern "C" __declspec(dllexport) unsigned submit_circle(ActorPool *pool,const CircleRequest *request) {
    return pool->create_circle(&request->center,request->radius,request->step,request->lifetime,request->kind).value;
}
