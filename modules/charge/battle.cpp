#include "scene.h"
Object *Anm::lookup(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    Object *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (Link *p = sets[g].head; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (Link *p = sets[g].other; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
            }
            return nullptr;
        }
        if (!slots[index].active) {
            result = nullptr;
        } else {
            result = slots[index].handle.v == h.v ? &slots[index] : nullptr;
            return result;
        }
    }
    return result;
}

void Anm::mark(Object *obj) {
    if (obj) {
        int &value = obj->state;
        value = 1;
        for (Link *child = obj->children; child; child = child->next)
            mark(child->object);
    }
}
void Handle::retire() {
    Anm *pool = animation;
    if (Object *obj = pool->lookup(*this)) {
        int &value = obj->state;
        value = 1;
        for (Link *child = obj->children; child; child = child->next)
            pool->mark(child->object);
    }
    v = 0;
}

#include "contact.inl"
#include "charge.inl"
