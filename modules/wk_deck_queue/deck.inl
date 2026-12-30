static __forceinline Object *resolved(Handle *out, Manager *pool) {
    Object *o = pool->find_now(*out);
    if (!o)
        out->v = 0;
    return o;
}
Handle *DropWatch::f_4dcbd0(Handle *out, const Vec *where, int id, const CardRecord *item) {
    out->v = 0;
    Handle next;
    bank->f_4cb960(&next, bank->number, id, where, 0.f, -1, 6, nullptr);
    Manager *pool = animation;
    *out = next;
    Object *o = resolved(out, pool);
    Object *chosen = o ? o : &pool->fallback;
    chosen->advance();
    int index = item->normal;
    if (!out->v)
        return out;
    Manager *m = animation;
    if (auto *p = m->find_now(*out))
        m->resources[p->file]->f_4c1c20(p, index);
    return out;
}
Handle *DropWatch::f_4dcd90(Handle *out, const Vec *where, int id, const CardRef *ref) {
    const CardRecord *item = ref->data;
    out->v = 0;
    Handle next;
    bank->f_4cb960(&next, bank->number, id, where, 0.f, -1, 6, nullptr);
    Manager *pool = animation;
    *out = next;
    Object *o = resolved(out, pool);
    Object *chosen = o ? o : &pool->fallback;
    chosen->advance();
    if (!out->v)
        return out;
    Manager *m = animation;
    if (auto *p = m->find_now(*out))
        m->resources[p->file]->f_4c1c20(p, item->normal);
    return out;
}
__forceinline const CardRecord *CardMenu::by_id(int id) const {
    for (int i = 0; i < 41; ++i)
        if (catalog[i].id == id)
            return &catalog[i];
    return &catalog[39];
}
__forceinline void CardMenu::discard(Handle &h) {
    Manager *pool = animation;
    if (auto *obj = pool->lookup(h)) {
        obj->state = 1;
        for (Link *child = obj->children.edges.next; child; child = child->edges.next)
            pool->flag_tree(child->object);
    }
    h.v = 0;
}
int CardMenu::f_4e09f0(int option, const Vec *where) {
    if (selection == 19) {
        for (int i = 0; i < 39; ++i)
            discard(icons[i]);
        return 0;
    }
    if (mode == 5) {
        Vec at = *where;
        int selected = cursor;
        for (int i = 0; i < 2; ++i) {
            icons[i].dispose();
            const auto *rec = by_id(option * 2 + i + 1);
            Handle value;
            icons[i] = *drop_sides[0].watch->f_4dcbd0(&value, &at, 25, rec);
            if (i == selected)
                animation->f_4cb7a0(icons[i], 20);
            else if (i == selected - 1)
                animation->f_4cb7a0(icons[i], 19);
            else if (i == selected + 1)
                animation->f_4cb7a0(icons[i], 21);
        }
    }
    return 0;
}
int CardMenu::f_4e0b20(const Vec *where, int position) {
    Vec at = *where;
    if (mode != 6) {
        if (selection != 19)
            f_4e09f0(selection, where);
        else
            for (int i = 0; i < 39; ++i)
                icons[i].dispose();
        return 0;
    }
    for (int i = 0; i < 39; ++i) {
        discard(icons[i]);
        const auto *rec = by_id(i);
        Handle value;
        icons[i] = *drop_sides[0].watch->f_4dcbd0(&value, &at, 25, rec);
        if (i == position)
            animation->f_4cb7a0(icons[i], 20);
        else if (i == position - 1 || (position == 0 && i == 38))
            animation->f_4cb7a0(icons[i], 19);
        else if (i == position + 1 || (position >= 38 && i == 0))
            animation->f_4cb7a0(icons[i], 21);
    }
    return 0;
}
int CardMenu::f_4e0c60(const Vec *where, float width, float step, int signal) {
    Vec pos = *where;
    int n = count - 1;
    float extent = float(n) * step;
    if (width < extent) {
        step = width / float(n);
        extent = width;
    }
    pos.x = pos.x + offset.x - extent / 2.f;
    pos.y += offset.y;
    pos.z += offset.z;
    for (int i = 0; i < count; ++i) {
        discard(icons[i]);
        Handle h;
        icons[i] = *drop_sides[0].watch->f_4dcd90(&h, &pos, 13, refs[i]);
        if (signal)
            animation->f_4cb7a0(icons[i], 7);
        pos.x += step;
    }
    return 0;
}
int CardMenu::f_4e0db0() {
    current = 0;
    first = cursor / page_width - 1;
    if (first < 0)
        first = 0;
    else if (first > length / page_width - 2)
        first = length / page_width - 2;
    for (int i = 0; i < length; ++i)
        if (i / page_width < first)
            animation->f_4cb7a0(rows[i], 16);
    for (int j = 0; j < first; ++j) {
        for (int i = 0; i < length; ++i) {
            animation->f_4cb7a0(rows[i], 9);
            if (i / page_width == current)
                animation->f_4cb7a0(rows[i], 11);
            else if (i / page_width == first + 2)
                animation->f_4cb7a0(rows[i], 12);
        }
    }
    current = first;
    return 0;
}
extern "C" __declspec(dllexport) int arrange_cards(CardMenu *menu, const Vec *where, float width,
                                                   float step, int signal) {
    return menu->f_4e0c60(where, width, step, signal);
}
