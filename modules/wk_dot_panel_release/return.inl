using EndEffect = int (__cdecl *)(Object*);
extern "C" {
extern EndEffect const release_effects[7];
}
int __cdecl f_4dbe80(Object*) {return 0;}
extern "C" {
int __cdecl release_owned_displays(Object* owner) {
    Manager *manager=animation;
    Handle *items=static_cast<Handle *>(owner->buffer);
    for(int i=0;i<200;++i) {
        Handle &id=items[i];
        if (Object *child=manager->lookup(id)) {
            child->position=-1;
            child->active=0;
        } else id.v=0;
    }
    return 0;
}
int __cdecl release_line(Object*) { return 0; }
int __cdecl release_short_line(Object*) { return 0; }
int __cdecl release_pieces(Object*) { return 0; }
int __cdecl release_ribbon(Object*) { return 0; }
}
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
    if (o->release_channel) {
        unsigned channel=o->release_channel;
        if (channel>=7 || !release_effects[channel]) Script::unsupported();
        release_effects[channel](o);
    }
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
