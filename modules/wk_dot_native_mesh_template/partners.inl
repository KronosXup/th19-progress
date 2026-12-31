__forceinline void Object::hide_now() {
    u8 &show = visible;
    show = 0;
    for (Link *child = children.edges.next; child; child = child->edges.next)
        child->object->hide_recursive();
}
void Object::hide_recursive() { hide_now(); }
void AvatarMotion::support_412ba0() {
    display.hide_now();
    mode = 6;
    support_412b30();
}
int AvatarMotion::support_546d10(Satellite *s) {
    if (!s->enabled)
        return 0;
    if (!(flags & 2)) {
        if (!(s->control & 2)) {
            s->goal = GridPoint{grid_x, grid_y} + s->offset[focused != 0];
        }
        if (s->step)
            s->step(s);
    } else {
        s->goal = GridPoint{grid_x, grid_y};
        if (age >= 30) {
            s->enabled = 0;
            animation->support_4cb830(s->first, 1);
            animation->support_4cb830(s->second, 1);
            return 0;
        }
    }
    if (!s->reset) {
        if (approach < 30)
            goto done;
        int dx = int((unsigned(s->goal.x) - unsigned(s->current.x)) * unsigned(approach)) / 100;
        int dy = int((unsigned(s->goal.y) - unsigned(s->current.y)) * unsigned(approach)) / 100;
        if (dx || dy) {
            s->current.x = int(unsigned(s->current.x) + unsigned(dx));
            s->current.y = int(unsigned(s->current.y) + unsigned(dy));
            goto done;
        }
    } else {
        s->reset = int(unsigned(s->reset) - 1u);
    }
    {
        s->current = s->goal;
    }
done:
    Vec world{float(s->current.x) / 128.f, float(s->current.y) / 128.f, 0.f};
    Manager *pool = animation;
    if (auto *o = pool->lookup(s->first))
        o->world = world;
    if (auto *o = pool->lookup(s->second))
        o->world = world;
    return 0;
}
