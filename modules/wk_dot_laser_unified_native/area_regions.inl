// This is the same region owner as the record pool used by actor_event.
// A region can come from its spare list or from the shared upstream allocator.
static_assert(sizeof(ActorRecord)==0xc8 && __builtin_offsetof(ActorRecord,motion)==0x34 &&
              __builtin_offsetof(ActorRecord,time)==0x7c && __builtin_offsetof(ActorRecord,index)==0xc0);
static_assert(__builtin_offsetof(ActorPool,serial)==0x6410 && __builtin_offsetof(ActorPool,index)==0x647c);
ActorRecord *ActorPool::acquire_region() {
    auto *node = spare.head.edges.next;
    if (node) {
        node->detach();
        live.append(node);
        auto *v = node->object;
        v->token = serial;
        advance_serial();
        return v;
    }
    ActorRecord *v;
    {
        debug_memory_resource mem;
        std::pmr::polymorphic_allocator<ActorRecord> pool(&mem);
        v = pool.new_object<ActorRecord>();
    }
    v->node.initialize(v);
    live.append(&v->node);
    v->token = serial | v->allocation;
    advance_serial();
    return v;
}
RegionHandle ActorPool::rectangle(const Vec *p, float width, float height,
                                float angle, int frames, int damage) {
    RegionHandle result(serial);
    auto *value = acquire_region();
    if (value) {
        int which = index;
        value->index = which;
        value->side = &drop_sides[which];
        value->flags = (value->flags & ~0x3eu) | 1u;
        clear_bytes(&value->motion,0,sizeof(Motion));
        Motion *movement=&value->motion;
        movement->position=*p;
        value->width = width;
        value->height = height;
        value->rotation = Math::wrap(angle);
        value->spin = 0.f;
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
        result.value = value->token;
    } else {
        result.value = 0;
    }
    return result;
}
struct RectangleRequest {
    Vec point;
    float width, height, angle;
    int frames, damage;
};
extern "C" __declspec(dllexport) unsigned submit_area(ActorPool *owner, const RectangleRequest *request) {
    return owner->rectangle(&request->point,request->width,request->height,request->angle,
                            request->frames,request->damage).value;
}

RegionHandle ActorPool::create_sector( const Vec *p, float radius, float angle, int mode, int frames, int damage) {
    RegionHandle result(serial);
    auto *value = acquire_region();
    if (value) {
        int which = index;
        value->index = which;
        value->side = &drop_sides[which];
        value->flags = (value->flags & ~0x38u) | 7u;
        clear_bytes(&value->motion,0,sizeof(Motion));
        Motion *movement=&value->motion;
        movement->position=*p;
        value->radius = radius;
        value->growth = 0.f;
        value->rotation = Math::wrap(angle);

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
        value->segments = mode;
        result.value = value->token;
    } else {
        result.value = 0;
    }
    return result;
}

RegionHandle ActorPool::create_ellipse(const Vec *p, float width, float height,
                                float angle, int frames, int damage) {
    RegionHandle result(serial);
    auto *value = acquire_region();
    if (value) {
        int which = index;
        value->index = which;
        value->side = &drop_sides[which];
        value->flags = (value->flags & ~0x3au) | 5u;
        clear_bytes(&value->motion,0,sizeof(Motion));
        Motion *movement=&value->motion;
        movement->position=*p;
        value->width = width;
        value->height = height;
        value->rotation = Math::wrap(angle);
        value->spin = 0.f;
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
        result.value = value->token;
    } else {
        result.value = 0;
    }
    return result;
}
