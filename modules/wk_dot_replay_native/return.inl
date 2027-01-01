__declspec(dllexport) int __stdcall return_slot(Object *o) {
    Manager *m = animation;
    Group *list = o->list;
    Link *node = &o->node;
    if (list->first.tail == node)
        list->first.tail = node->edges.prev;
    if (list->first.head == node)
        list->first.head = node->edges.next;
    if (list->second.tail == node)
        list->second.tail = node->edges.prev;
    if (list->second.head == node)
        list->second.head = node->edges.next;
    if (o->on_draw)
        Script::unsupported();
    node->detach();
    o->sibling.detach();
    o->parent = nullptr;
    o->related = nullptr;
    if (o->slot >= 65536 || &m->slots[o->slot] != o)
        Script::unsupported();
    Slot &s = m->slots[o->slot];
    s.occupied = 0;
    s.available.after(&m->available);
    if (o->buffer)
        support_4d74a0(o->buffer);
    o->buffer = nullptr;
    o->size = 0;
    o->handle.v = 0;
    o->position = -1;
    if (o->deferred)
        Script::unsupported();
    return 0;
}
