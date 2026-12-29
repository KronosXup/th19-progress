__forceinline void detach(Link *n) {
    auto *owner = static_cast<ListOwner *>(n->owner);
    if (owner && owner->tail == n)
        owner->tail = n->prev;
    if (n->next)
        n->next->prev = n->prev;
    if (n->prev)
        n->prev->next = n->next;
    n->next = nullptr;
    n->prev = nullptr;
    n->owner = nullptr;
}
void Manager::f_4ccaf0(Object *o, Link *retired) {
    for (Link *p = o->children.next; p;) {
        Link *next = p->next;
        f_4ccaf0(p->object, retired);
        p = next;
    }
    if (o->state != 2) {
        o->sibling.initialize(o);
        o->sibling.after(retired);
    }
    o->state = 2;
    o->parent = nullptr;
    o->related = nullptr;
    o->pending_count = 0;
    o->deferred = nullptr;
    detach(&o->other_node);
}
#include "return.inl"
__forceinline void update_list(LinkPair &pair) {
    Link pending;
    pending.initialize(nullptr);
    for (Link *p = pair.head; p;) {
        Link *next = p->next;
        Object *o = p->object;
        o->pending_count = 0;
        o->deferred = nullptr;
        if (o->state == 1 || (!o->state && o->advance()))
            animation->f_4ccaf0(o, &pending);
        p = next;
    }
    for (Link *p = pending.next; p;) {
        Link *next = p->next;
        return_slot(p->object);
        p = next;
    }
}
void Group::f_4cccc0() { update_list(second); }
void Group::f_4cce00() { update_list(first); }
