class CreationLock {
    Lock &guard;

  public:
    inline explicit CreationLock(Lock &m) : guard(m) {
        if (enter(&guard))
            raise_error(5);
        if (guard.depth == 0x7fffffff) {
            --guard.depth;
            raise_error(6);
        }
    }
    inline ~CreationLock() noexcept { leave(&guard); }
    CreationLock(const CreationLock &) = delete;
    CreationLock &operator=(const CreationLock &) = delete;
};
extern "C" Lock creation_guard;
void Bank::support_403d90(Object *o, int id) {
    o->reset_links();
    static_cast<Initial &>(*o) = originals[id];
    start(o->age);
    start(o->main);
}
inline Object *make_animation_object() {
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<Object> pool(&resource);
    Object *p = pool.allocate(1);
    std::construct_at(p);
    return p;
}
Object *Manager::support_4cacd0() {
    if (available.edges.next) {
        auto *s = static_cast<Slot *>(available.edges.next->object);
        Link &l = s->available;
        l.detach();
        s->slot = s->original_index;
        s->occupied = 1;
        s->parent = nullptr;
        s->related = nullptr;
        s->node.initialize(reinterpret_cast<Object *>(this));
        s->relations[0].initialize(reinterpret_cast<Object *>(this));
        s->relations[1].initialize(reinterpret_cast<Object *>(this));
        return s;
    }
    Object *o = make_animation_object();
    o->support_404cf0();
    o->slot = 0xffff;
    return o;
}
__declspec(noinline) float wave_sin(float v) { return float(runtime_sin(double(v))); }
__declspec(noinline) float wave_cos(float v) { return float(runtime_cos(double(v))); }
Vec *Vec::clear() {x=0.f;y=0.f;z=0.f;return this;}
__declspec(noinline) void rotate_xy(Vec *out,const Vec *p,float angle) {
    float sine=wave_sin(angle);
    float cosine=wave_cos(angle);
    const float along=cosine*p->x, across=sine*p->y;
    cosine*=p->y;sine*=p->x;
    out->x=along-across;out->y=cosine+sine;
}
inline void scale_position(Vec &p, float ratio) {
    p.x *= ratio;
    p.y *= ratio;
    p.z *= ratio;
}
inline void rotate_position(Vec &p, float direction) {
    struct Rotation { float sine, cosine; };
    const Rotation basis{wave_sin(direction), wave_cos(direction)};
    const float x = basis.cosine * p.x - basis.sine * p.y;
    const float y = basis.cosine * p.y + basis.sine * p.x;
    p.x = x;
    p.y = y;
}
inline void add_view(Vec &p, const int *origin) {
    p.x += float(origin[0]);
    p.y += float(origin[1]);
}
Vec *Object::support_404230(Vec *out) {
    *out = world + pos + offset;
    support_404050(out);
    return out;
}
Vec *Object::support_404050(Vec *p) {
    if (scale == 1 || scale == 3)
        scale_position(*p, magnification);
    else if (scale == 2 || scale == 4)
        scale_position(*p, magnification * .5f);
    if (parent && !(flags & 0x100)) {
        if (flags & 2)
            rotate_position(*p, parent->angle.z);
        if (flags & 0x40000) {
            p->x *= parent->stretch.x;
            p->y *= parent->stretch.y;
        }
        Vec v;
        v.x = 0.f;
        v.y = 0.f;
        v.z = 0.f;
        parent->support_404230(&v);
        *p += v;
    } else if (viewport) {
        if (viewport == 1)
            add_view(*p, view_offsets);
        else
            add_view(*p, view_offsets + 2);
    }
    return p;
}

Handle *Bank::support_4cb960(Handle *out, int resource, int id, const Vec *at, float heading, int layer,
                       unsigned opts, Object **direct) {
    CreationLock lock(creation_guard);
    ++issued;
    Object *o = animation->support_4cacd0();
    if (direct)
        *direct = o;
    Group *group = &animation->sets[0];
    if (!(opts & 16) && !animation->pool) {
        support_403d90(o, id);
    } else {
        group = &animation->sets[1];
        support_403d90(o, id);
        o->other_group = 1;
    }
    o->list = group;
    o->flags |= 0x20;
    if (layer >= 0) {
        o->layer = layer;
        if (layer < 24)
            o->viewport = 1;
    }
    if (!at && !(opts & 8))
        o->world = Vec{};
    else if (at) {
        if (opts & 1) {
            o->world.x = (opts & 16 ? 296.f / 2.f + 328.f : 296.f / 2.f + 16.f) + at->x;
            o->world.y = at->y + 16.f;
            o->world.z = at->z;
        } else
            o->world = *at;
    }
    o->angle.z = heading;
    if (opts & 4)
        o->flags |= 0x4000;
    else
        o->flags &= ~0x4000u;
    o->advance();
    Vec point{};
    o->support_404230(&point);
    out->v = 0;
    o->options = opts;
    Handle h;
    if ((opts & 6) == 6) {
        h = *group->support_4cbd70(&h, o);
        o->stop_when_paused = 0;
    } else if (opts & 4) {
        h = *group->support_4cbe00(&h, o);
        o->stop_when_paused = 0;
    } else if (opts & 2)
        h = *group->support_4cbea0(&h, o);
    else
        h = *group->support_4cbf30(&h, o);
    *out = h;
    return out;
}
struct Placement {
    int script, layer;
};
inline void create_at_layer(Bank *bank, Handle *out, int file, Placement at) {
    bank->support_4cb960(out, file, at.script, nullptr, 0.f, at.layer, 0, nullptr);
}
Handle *Bank::support_405530(Handle *out, int resource, int id, int layer, int unused) {
    create_at_layer(this, out, resource, {id, layer});
    return out;
}
void Handle::support_4cb1e0(int n) {
    Manager *m = animation;
    if (auto *old = m->lookup(*this)) {
        Bank *r = m->resources[old->file];
        old->position = -1;
        old->active = 0;
        Handle replacement;
        create_at_layer(r, &replacement, old->file, {n, -1});
        *this = replacement;
        old->file = r->number;
        old->other_file = r->number;
    }
}
extern "C" __declspec(dllexport) Handle *create_instance(Bank *b, Handle *out, int bank, int n, Vec *where,
                                                         float angle, int layer, unsigned opts,
                                                         Object **direct) {
    return b->support_4cb960(out, bank, n, where, angle, layer, opts, direct);
}