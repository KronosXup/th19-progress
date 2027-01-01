// The execution harness uses the ordinary fixed-size slots. The original also accepts heap-backed
// objects and external cleanup callbacks. A missing lifetime path must stop, never report success.
__declspec(noinline) float wave_sin(float v) { return float(runtime_sin(double(v))); }
__declspec(noinline) float wave_cos(float v) { return float(runtime_cos(double(v))); }
Vec *Object::support_405560(Vec *value) {
    Vec total{world.x + pos.x + offset.x, world.y + pos.y + offset.y, world.z + pos.z + offset.z};
    *value = total;
    if (parent && !(flags & 0x100)) {
        if (flags & 2) {
            float sine = wave_sin(parent->angle.z);
            float cosine = wave_cos(parent->angle.z);
            float x = value->x;
            value->x = cosine * x - sine * value->y;
            value->y = cosine * value->y + sine * x;
        }
        Vec v{};
        parent->support_405560(&v);
        *value += v;
    }
    return value;
}
Handle *Bank::support_4d0770(Handle *out, int id, Object *origin, unsigned opts) {
    CreationLock lock(creation_guard);
    ++issued;
    Object *o = animation->support_4cacd0();
    Group *target = origin->list;
    o->layer = origin->layer;
    if (origin->other_group || animation->pool)
        o->other_group = 1;
    o->world = Vec{};
    o->list = target;
    o->flags |= 0x20;
    if (opts & 4)
        o->flags |= 0x4000;
    else
        o->flags &= ~0x4000u;
    support_403d90(o, id);
    o->flags = (o->flags & ~0x100000u) | (origin->flags & 0x100000);
    o->other_group = origin->other_group;
    o->related = origin;
    auto *root = origin->parent ? origin->parent : origin;
    o->list = root->list;
    o->parent = root;
    o->advance();
    if (o->other_group)
        o->other_group = 1;
    o->options = opts;
    out->v = 0;
    if (target) {
        Handle h;
        if ((opts & 6) == 6) {
            *out = *target->support_4cbd70(&h, o);
            o->stop_when_paused = 0;
        } else if (opts & 4) {
            *out = *target->support_4cbe00(&h, o);
            o->stop_when_paused = 0;
        } else if (opts & 2)
            *out = *target->support_4cbea0(&h, o);
        else
            *out = *target->support_4cbf30(&h, o);
    }
    o->relations[0].after(&origin->relations[1]);
    return out;
}
Handle *Bank::support_4d09b0(Handle *out, int id, Object *origin, unsigned) {
    CreationLock lock(creation_guard);
    ++issued;
    Object *o = animation->support_4cacd0();
    Group *target = origin->list;
    int second = 0;
    if (origin->other_group || animation->pool)
        second = 1;
    support_403d90(o, id);
    o->list = target;
    o->layer = origin->layer;
    o->flags |= 0x20;
    o->flags = (o->flags & ~0x100000u) | (origin->flags & 0x100000);
    if (second)
        o->other_group = 1;
    o->flags &= ~0x4000u;
    origin->support_405560(&o->world);
    o->angle.x = origin->angle.x;
    o->angle.y = origin->angle.y;
    o->angle.z = origin->angle.z;
    o->offset = origin->pos;
    o->advance();
    o->options = 0;
    out->v = 0;
    if (target) {
        Handle h;
        *out = *target->support_4cbf30(&h, o);
    }
    return out;
}
