#include "handles.h"
// Lookup and the three tree walkers retain the established object offsets.
// Their bytes are rechecked as dependencies. They are not counted again.
Object *Anm::lookup(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    Object *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (Link *p = sets[g].first.head; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (Link *p = sets[g].second.head; p; p = p->next) {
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
void Object::hide_tree() {
    bool &value = visible;
    value = false;
    for (auto *n = children.next; n; n = n->next)
        n->object->hide_tree();
}
void Object::show_tree() {
    bool &value = visible;
    value = true;
    for (auto *n = children.next; n; n = n->next)
        n->object->show_tree();
}
void Anm::mark_tree(Object *obj) {
    if (obj) {
        int &value = obj->state;
        value = 1;
        for (auto *n = obj->children.next; n; n = n->next)
            mark_tree(n->object);
    }
}
ImageEntry *Object::f_403fe0() { return &animation->resources[file]->entries[item]; }
struct PoolSelector {
    u8 a[0x40];
    int value;
};
__declspec(dllexport) int f_4fa280(PoolSelector *p) {
    animation->pool = p->value;
    return 1;
}
Object *Object::f_4cb0a0(int id, int skip) {
    for (auto *n = &children; n; n = n->next) {
        auto *o = n->object;
        if (!o || o == this)
            continue;
        if (o->identifier == id || id == -1) {
            if (!skip)
                return o;
            --skip;
        }
        if (o->children.next) {
            auto *found = o->f_4cb0a0(id, skip);
            if (found)
                return found;
        }
        if (identifier == -2 && !n->next)
            return n->object;
    }
    return nullptr;
}
Handle *Object::f_4cb130(Handle *out, int id, int) {
    if (auto *found = f_4cb0a0(id, 0))
        out->v = found->handle.v;
    else
        out->v = 0;
    return out;
}
void Handle::f_4cb320(const Vec *p) {
    if (auto *obj = animation->lookup(*this))
        obj->vector = *p;
}
void Handle::f_4cb3a0(const Vec *p) {
    if (auto *obj = animation->lookup(*this))
        obj->vector = *p;
}
void Handle::f_4cb480() {
    if (auto *obj = animation->lookup(*this)) {
        bool &v = obj->visible;
        v = false;
        for (auto *l = obj->children.next; l; l = l->next)
            l->object->hide_tree();
    }
}
void Handle::f_4cb4c0() {
    if (auto *obj = animation->lookup(*this)) {
        bool &v = obj->visible;
        v = true;
        for (auto *l = obj->children.next; l; l = l->next)
            l->object->show_tree();
    }
}
__forceinline void invalidate(Pair &list, const int *file) {
    auto *p = list.head;
    while (p) {
        auto *next = p->next;
        auto *obj = p->object;
        if (obj->parent_file == *file || obj->file == *file)
            obj->state = 1;
        p = next;
    }
}
void Anm::f_4cb550(const int *file) {
    if (file)
        for (int i = 0; i < 2; ++i) {
            invalidate(sets[i].first, file);
            invalidate(sets[i].second, file);
        }
}
void Anm::f_4cb5d0(Handle h, float x, float y) {
    if (auto *obj = animation->lookup(h)) {
        obj->scale_x = x;
        obj->scale_y = y;
    }
}
void Anm::f_4cb600(Handle h, float x, float y) {
    if (auto *obj = animation->lookup(h)) {
        obj->offset_x = x;
        obj->offset_y = y;
    }
}
void Anm::f_4cb630(Handle h, const Vec *p) {
    if (auto *obj = animation->lookup(h))
        obj->vector = *p;
}
void Anm::f_4cb670(Handle h, const Vec *p) {
    if (auto *obj = animation->lookup(h))
        obj->pos = *p;
}
void Anm::f_4cb6a0(Handle h, float angle) {
    if (auto *obj = animation->lookup(h)) {
        obj->heading = angle;
        obj->changed = true;
    }
}
void Anm::f_4cb6d0(Handle h, const Vec *p) {
    if (auto *obj = animation->lookup(h))
        obj->vector = *p;
}
void Anm::f_4cb750(Handle h) {
    if (auto *obj = lookup(h)) {
        obj->state = 1;
        for (auto *p = obj->children.next; p; p = p->next)
            mark_tree(p->object);
    }
}
__forceinline Handle *Anm::issue(Handle *out, Object *o) {
    epoch++;
    epoch &= 65535;
    if (!epoch)
        epoch = 1;
    o->handle.v = (epoch << 16) | o->slot;
    *out = o->handle;
    return out;
}
__forceinline void Group::attach(Object *o, Pair &p, bool back) {
    o->list = this;
    o->node.initialize(o);
    if (back)
        p.append(&o->node);
    else
        p.prepend(&o->node);
}
Handle *Group::f_4cbd70(Handle *out, Object *o) {
    attach(o, second, false);
    return animation->issue(out, o);
}
Handle *Group::f_4cbe00(Handle *out, Object *o) {
    attach(o, second, true);
    Anm *const &manager = animation;
    return manager->issue(out, o);
}
Handle *Group::f_4cbea0(Handle *out, Object *o) {
    attach(o, first, false);
    return animation->issue(out, o);
}
Handle *Group::f_4cbf30(Handle *out, Object *o) {
    attach(o, first, true);
    return animation->issue(out, o);
}
Handle *Anm::f_4cbfd0(Handle *out, Object *o) { return issue(out, o); }
void Anm::f_4ca3c0() {
    draw_count = 0;
    write = vertex_space;
    read = vertex_space;
    batch_count = 0;
    begin = attributes;
    end = attributes;
}

extern "C" __declspec(dllexport) void reset_lists() { animation->f_4ca3c0(); }
extern "C" __declspec(dllexport) void mark_for_release(Handle h) { animation->f_4cb750(h); }
extern "C" __declspec(dllexport) Handle *renew_handle(Object *o, Handle *out) {
    return animation->f_4cbfd0(out, o);
}
