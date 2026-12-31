
inline DropObserver *DropWatch::last() {
    DropObserver *p = &root;
    while (p->edges.next)
        p = p->edges.next;
    return p;
}
DropListener *DropWatch::support_4dd3f0(DropListener *selected, int) {
    auto *p = !selected ? last() : selected->link.edges.prev;
    for (int left = list_count; left; --left) {
        if (!p || p == &root)
            p = last();
        auto *entry = p->object;
        if (entry->flags & 8) {
            if (selected == entry)
                return nullptr;
            return entry;
        }
        p = p->edges.prev;
    }
    return nullptr;
}

int DropWatch::support_4dd490(Spirit *enemy, int value) {
    for (auto *p = root.edges.next; p; p = p->edges.next) {
        value = p->object->adjust_received_damage(enemy, value);
        if (value < 0)
            value = 0;
    }
    return value;
}
int DropWatch::support_4dd4d0(unsigned event) {
    int result = 0;
    for (auto *p = root.edges.next; p; p = p->edges.next)
        result |= p->object->collect(event);
    return result;
}
