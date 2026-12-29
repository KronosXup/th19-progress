#include "state.h"
#include "creation.inl"
// These are numeric selectors. The two terminal device calls are boundary observations only.
template <bool secondary> __forceinline int Group::select(int layer) {
    int count = 0;
    check.initialize(this);
    Link *cursor = &check;
    for (Link *p = secondary ? second.head : first.head; p;) {
        Link *next = p->next;
        Object *o = static_cast<Object *>(p->object);
        if (!o->state) {
            int k = o->layer;
            if (secondary) {
                if (k >= 29 && k <= 36)
                    k += 15;
                else
                    k = (k == 26) ? 43 : 45;
            } else {
                if (k >= 44 && k <= 51)
                    k -= 15;
                else if (k == 43)
                    k = 26;
            }
            if (k == layer) {
                o->selected.initialize(o);
                o->selected.after(cursor);
                cursor = &o->selected;
                ++count;
            }
        }
        p = next;
    }
    return count;
}
int Group::f_4cc840(int layer) { return select<true>(layer); }
int Group::f_4cc8e0(int layer) { return select<false>(layer); }
__forceinline void Group::submit_all() {
    for (Link *p = check.next; p;) {
        Link *next = p->next;
        animation->submit(static_cast<Object *>(p->object));
        ++animation->count;
        p = next;
    }
}
int Manager::route(int layer) {
    CreationLock hold(creation_guard);
    for (int side = 0; side < 2; side++) {
        Group &g = groups[side];
        if (g.select<false>(layer)) {
            prepare(layer, side);
            g.submit_all();
        }
        if (g.select<true>(layer)) {
            prepare(layer, side);
            g.submit_all();
        }
    }
    return 1;
}
#include "callbacks.inl"
