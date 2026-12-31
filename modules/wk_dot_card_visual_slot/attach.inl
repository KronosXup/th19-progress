Object *Manager::lookup(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    Object *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (Link *p = sets[g].first.head; p; p = p->edges.next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (Link *p = sets[g].second.head; p; p = p->edges.next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
            }
            return nullptr;
        }
        if (!slots[index].occupied) {
            result = nullptr;
        } else {
            result = slots[index].handle.v == h.v ? &slots[index] : nullptr;
            return result;
        }
    }
    return result;
}
__forceinline Handle *Manager::issue(Handle *out, Object *o) {
    epoch++;
    epoch &= 65535;
    if (!epoch)
        epoch = 1;
    o->handle.v = (epoch << 16) | static_cast<unsigned short>(o->slot);
    *out = o->handle;
    return out;
}
__forceinline void Group::attach(Object *o, LinkPair &p, bool back) {
    o->list = this;
    o->node.initialize(o);
    if (back)
        p.append(&o->node);
    else
        p.prepend(&o->node);
}
Handle *Group::support_4cbd70(Handle *out, Object *o) {
    attach(o, second, false);
    return animation->issue(out, o);
}
Handle *Group::support_4cbe00(Handle *out, Object *o) {
    attach(o, second, true);
    // Read the manager pointer here, after the second tail is published.
    // This access ordering is local. It provides no inter-thread synchronization.
    Manager *current = static_cast<Manager *volatile &>(animation);
    return current->issue(out, o);
}
Handle *Group::support_4cbea0(Handle *out, Object *o) {
    attach(o, first, false);
    return animation->issue(out, o);
}
Handle *Group::support_4cbf30(Handle *out, Object *o) {
    attach(o, first, true);
    return animation->issue(out, o);
}
