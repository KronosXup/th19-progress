class CreationLock {
    Lock &guard;

  public:
    __forceinline explicit CreationLock(Lock &m) : guard(m) {
        if (_Mtx_lock(&guard) != _Thrd_result::_Success)
            std::_Throw_Cpp_error(std::_RESOURCE_DEADLOCK_WOULD_OCCUR);
        if (guard._Count == 0x7fffffff) {
            --guard._Count;
            std::_Throw_Cpp_error(std::_RESOURCE_UNAVAILABLE_TRY_AGAIN);
        }
    }
    __forceinline ~CreationLock() noexcept { _Mtx_unlock(&guard); }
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
Object *Manager::take() {
    // This branch covers the normal pool. A heap fallback needs a separate lifetime implementation.
    if (!available.edges.next)
        Script::unsupported();
    auto *s = static_cast<Slot *>(available.edges.next->object);
    Link &l = s->available;
    l.detach();
    s->slot = s->original_index;
    s->occupied = 1;
    s->parent = nullptr;
    s->related = nullptr;
    s->node.initialize(reinterpret_cast<Object *>(this));
    s->other_node().initialize(reinterpret_cast<Object *>(this));
    s->children().initialize(reinterpret_cast<Object *>(this));
    return s;
}
__declspec(noinline) float wave_sin(float);
__declspec(noinline) float wave_cos(float);
inline void addView(Vec &p,const int *origin) { p.x+=float(origin[0]); p.y+=float(origin[1]); }
Vec *Object::screen(Vec *p) {
    auto scalePosition=[p](float ratio) {
        p->x*=ratio;
        p->y*=ratio;
        p->z*=ratio;
    };
    if(scale==1 || scale==3)scalePosition(magnification);
    else if(scale==2 || scale==4)scalePosition(magnification*.5f);
    if (parent && !(flags & 0x100)) {
        if (flags & 2) {
            const float angle=parent->angle.z;
            const float sine=wave_sin(angle);
            const float cosine=wave_cos(angle);
            const float x=cosine*p->x-sine*p->y;
            const float y=cosine*p->y+sine*p->x;
            p->x=x;
            p->y=y;
        }
        if (flags & 0x40000) {
            p->x *= parent->stretch.x;
            p->y *= parent->stretch.y;
        }
        Vec v;v.x=0.f;v.y=0.f;v.z=0.f;
        parent->support_404230(&v);
        p->x += v.x;
        p->y += v.y;
        p->z += v.z;
    } else if(viewport) {
        if(viewport==1) {
            addView(*p,view_offsets);
        } else {
            addView(*p,view_offsets+2);
        }
    }
    return p;
}
Vec *Object::support_404230(Vec *out) {
    *out=world + pos + offset;
    screen(out);
    return out;
}
Handle *Bank::support_4cb960(Handle *out, int resource, int id, const Vec *at, float heading, int layer,
                       unsigned opts, Object **direct) {
    CreationLock lock(creation_guard);
    ++issued;
    Object *o = animation->take();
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
__forceinline void create_at_layer(Bank *bank, Handle *out, int file, Placement at) {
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