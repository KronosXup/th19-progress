
void Object::show_recursive() {
    u8 &shown = visible;
    shown = 1;
    for (auto *p = children.edges.next; p; p = p->edges.next)
        p->object->show_recursive();
}
Object *Object::child(int id, int skip) {
    for (auto *p = &children; p; p = p->edges.next) {
        Object *node = p->object;
        if (!node || node == this)
            continue;
        if (node->script_id == id || id == -1) {
            if (!skip)
                return node;
            --skip;
        }
        if (node->children.edges.next) {
            if (auto *found = node->child(id, skip))
                return found;
        }
        if (script_id == -2 && !p->edges.next)
            return p->object;
    }
    return nullptr;
}
Object *Handle::find_child(int id, int skip) {
    Manager *pool = animation;
    if (!pool->lookup(*this)) {
        v = 0;
        return nullptr;
    }
    // A checked handle resolves again in the same stable tree, as in the earlier resolver.
    Object *o = pool->find_now(*this);
    if (!o)
        v = 0;
    return o->child(id, skip);
}
inline void show_card(Handle h) {
    if (auto *obj = animation->lookup(h)) {
        u8 &shown = obj->visible;
        shown = 1;
        for (auto *child = obj->children.edges.next; child; child = child->edges.next)
            child->object->show_recursive();
    }
}
inline void hide_card(Handle h, Manager *pool) {
    if (auto *obj = pool->lookup(h))
        obj->hide_now();
}
inline void set_face(Handle &h, const CardRecord *record) {
    if (auto *child = h.find_child(5, 0))
        child->support_4cb280(record->alternate);
    if (auto *child = h.find_child(4, 0))
        child->support_4cb280(record->alternate);
}

void AbilityInf::support_4dd130() {
    auto *entry = selected;
    if (!entry) {
        Manager *pool = animation;
        hide_card(main_icon,pool);
        for (int i=0; i<64; ++i) {
            hide_card(small_icons[i],pool);
            shown[i] = nullptr;
        }
        return;
    }
    const auto *record = entry->record;
    show_card(main_icon);
    set_face(main_icon,record);
    int i = 0;
    for (; i<64; ++i) {
        entry = previous(entry);
        if (!entry || entry == selected)
            break;
        shown[i] = entry;
        show_card(small_icons[i]);
        set_face(small_icons[i],entry->record);
    }
    for (; i<64; ++i) {
        hide_card(small_icons[i],animation);
        shown[i] = nullptr;
    }
}
int AbilityInf::support_4dd460(int option) {
    if (auto *p = support_4dd3f0(selected, option)) {
        selected = p;
        support_4dd130();
        return 1;
    }
    return 0;
}

void AbilityInf::select_first() {
    selected = nullptr;
    if (auto *entry = support_4dd3f0(nullptr, 0)) {
        selected = entry;
        support_4dd130();
    }
}

void AbilityInf::support_4dcf60(int silent) {
    Manager *pool = animation;
    for (int k=0; k<256; ++k)
        CardMenu::discard(strip[k], pool);
    if (!pause_state)
        return;
    float x = !side ? 32.f : 640.f + 16.f;
    float step = 56.f / float(list_count + 1);
    x -= 8.f;
    Vec pos = {x, 0.f, 0.f};
    int i = 0, active = 0;
    for (auto *p = root.next; p; p = p->next, ++i) {
        DropListener *item = p->receiver;
        const CardRecord *record = item->record;
        pos.x += step;
        Handle h;
        bank->support_4cb960(&h, bank->number, 6, &pos, 0.f, -1, 4, nullptr);
        Manager *current = animation;
        strip[i] = h;
        auto *obj = current->lookup(h);
        if (!obj) {
            strip[i].v = 0;
            obj = &animation->fallback;
        }
        obj->advance();
        strip[i].find_child(7, 0)->support_4cb280(record->alternate);
        item->on_icon(strip[i]);
        if (!silent)
            animation->support_4cb830(strip[i], 4);
        if (item->flags & 8) {
            active_icons[active] = strip[0];
            active_cards[active] = item;
            ++active;
        }
    }
}
