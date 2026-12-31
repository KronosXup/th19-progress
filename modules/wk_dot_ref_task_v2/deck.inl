static inline Object *resolved(Handle *out, Manager *pool) {
    Object *o = pool->find_now(*out);
    if (!o)
        out->v = 0;
    return o;
}
Handle *AbilityInf::support_4dcbd0(Handle *out, const Vec *where, int id, const CardRecord *item) {
    out->v = 0;
    Handle next;
    bank->support_4cb960(&next, bank->number, id, where, 0.f, -1, 6, nullptr);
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
        m->resources[p->file]->support_4c1c20(p, index);
    return out;
}
Handle *AbilityInf::support_4dcd90(Handle *out, const Vec *where, int id, const CardRef *ref) {
    const CardRecord *item = ref->data;
    out->v = 0;
    Handle next;
    bank->support_4cb960(&next, bank->number, id, where, 0.f, -1, 6, nullptr);
    Manager *pool = animation;
    *out = next;
    Object *o = resolved(out, pool);
    Object *chosen = o ? o : &pool->fallback;
    chosen->advance();
    if (!out->v)
        return out;
    Manager *m = animation;
    if (auto *p = m->find_now(*out))
        m->resources[p->file]->support_4c1c20(p, item->normal);
    return out;
}
inline const CardRecord *CardMenu::by_id(int id) const {
    for (int i = 0; i < 41; ++i)
        if (catalog[i].id == id)
            return &catalog[i];
    return &catalog[39];
}
inline void CardMenu::discard(Handle &h, Manager *pool) {
    if (auto *obj = pool->lookup(h)) {
        obj->state = 1;
        for (Link *child = obj->children.edges.next; child; child = child->edges.next)
            pool->flag_tree(child->object);
    }
    h.v = 0;
}
int CardMenu::support_4e09f0(int option, const Vec *where) {
    if (selection == 19) {
        Manager *pool = animation;
        for (int i = 0; i < 39; ++i)
            discard(icons[i], pool);
        return 0;
    }
    if (mode == 5) {
        Vec at = *where;
        int selected = cursor;
        for (int i = 0; i < 2; ++i) {
            icons[i].dispose();
            const auto *rec = by_id(option * 2 + i + 1);
            Handle value;
            icons[i] = *drop_sides[0].watch->support_4dcbd0(&value, &at, 25, rec);
            if (i == selected)
                icons[i].support_4cb500(20);
            else if (i == selected - 1)
                icons[i].support_4cb500(19);
            else if (i == selected + 1)
                icons[i].support_4cb500(21);
        }
    }
    return 0;
}
int CardMenu::support_4e0b20(const Vec *where, int position) {
    Vec at = *where;
    if (mode == 6) {
        for (int i = 0; i < 39; ++i) {
            discard(icons[i], animation);
            const auto *rec = by_id(i);
            Handle value;
            icons[i] = *drop_sides[0].watch->support_4dcbd0(&value, &at, 25, rec);
            if (i == position)
                icons[i].support_4cb500(20);
            else if (i == position - 1 || (position == 0 && i == 38))
                icons[i].support_4cb500(19);
            else if (i == position + 1 || (position >= 38 && i == 0))
                icons[i].support_4cb500(21);
        }
    } else if (selection == 19) {
        for (int i = 0; i < 39; ++i)
            icons[i].dispose();
    } else {
        support_4e09f0(selection, where);
    }
    return 0;
}
int CardMenu::support_4e0c60(const Vec *where, float width, float step, int signal) {
    Vec pos = *where;
    pos.x += offset.x;
    int n = count - 1;
    float extent = float(n) * step;
    pos.y += offset.y;
    pos.z += offset.z;
    if (width < extent) {
        step = width / float(n);
        extent = width;
    }
    pos.x -= extent / 2.f;
    for (int i = 0; i < count; ++i) {
        discard(icons[i], animation);
        Handle h;
        icons[i] = *drop_sides[0].watch->support_4dcd90(&h, &pos, 13, refs[i]);
        if (signal)
            icons[i].support_4cb500(7);
        pos.x += step;
    }
    return 0;
}
int CardMenu::support_4e0db0() {
    const int &choice = cursor;
    current = 0;
    first = choice / page_width - 1;
    if (first < 0)
        first = 0;
    else if (first > length / page_width - 2)
        first = length / page_width - 2;
    for (int i = 0; i < length; ++i)
        if (i / page_width < first)
            rows[i].support_4cb500(16);
    for (int j = 0; j < first; ++j) {
        for (int i = 0; i < length; ++i) {
            rows[i].support_4cb500(9);
            if (i / page_width == current)
                rows[i].support_4cb500(11);
            else if (i / page_width == first + 2)
                rows[i].support_4cb500(12);
        }
    }
    current = first;
    return 0;
}
extern "C" __declspec(dllexport) int arrange_cards(CardMenu *menu, const Vec *where, float width,
                                                   float step, int signal) {
    return menu->support_4e0c60(where, width, step, signal);
}
