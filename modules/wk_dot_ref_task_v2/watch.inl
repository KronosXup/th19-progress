
inline DropObserver *AbilityInf::last() {
    DropObserver *p = &root;
    while (p->next)
        p = p->next;
    return p;
}
inline DropListener *AbilityInf::previous(DropListener *selected) {
    auto *p = !selected ? last() : selected->link.previous;
    for (int left = list_count; left; --left) {
        if (!p || p == &root)
            p = last();
        auto *entry = p->receiver;
        if (entry->flags & 8) {
            if (selected != entry)
                return entry;
            break;
        }
        p = p->previous;
    }
    return nullptr;
}

DropListener *AbilityInf::support_4dd3f0(DropListener *from, int) {
    return previous(from);
}
int AbilityInf::support_4dd490(Spirit *enemy, int value) {
    for (auto *p = root.next; p; p = p->next) {
        value = p->receiver->support_409920(enemy, value);
        if (value < 0)
            value = 0;
    }
    return value;
}
int AbilityInf::support_4dd4d0(unsigned event) {
    int result = 0;
    for (auto *p = root.next; p; p = p->next)
        result |= p->receiver->collect(event);
    return result;
}
