void Manager::support_4ccaf0(Object *o, Link *retired) {
    for (Link *p = o->relations[1].edges.next; p;) {
        Link *next = p->edges.next;
        support_4ccaf0(p->object, retired);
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
    o->relations[0].detach();
}
#include "return.inl"
__forceinline void update_list(LinkPair pair) {
    Link pending;
    pending.initialize(nullptr);
    for (Link *p = pair.head; p;) {
        Link *next = p->edges.next;
        Object *o = p->object;
        o->pending_count = 0;
        o->deferred = nullptr;
        if (o->state == 1 || (!o->state && o->advance()))
            animation->support_4ccaf0(o, &pending);
        p = next;
    }
    for (Link *p = pending.edges.next; p;) {
        Link *next = p->edges.next;
        return_slot(p->object);
        p = next;
    }
}
void Group::support_4cccc0() { update_list(second); }
void Group::support_4cce00() { update_list(first); }
