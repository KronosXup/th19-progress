#include "shared.inl"
__forceinline Object *Handle::resolve(Anm *manager) {
    Object *p = manager->lookup(*this);
    if (!p)
        v = 0;
    return p;
}
Object *Handle::f_4d0990() { return resolve(animation); }
int Handle::f_40e220() { return resolve(animation) != nullptr; }
Object *Handle::f_4cac40() {
    Anm *m = animation;
    if (auto *p = resolve(m))
        return p;
    return reinterpret_cast<Object *>(m->a + 0xd8);
}
u8 Handle::f_4cae60() {
    if (auto *p = resolve(animation))
        return u8(p->color >> 24);
    return 0;
}
void Handle::f_4cae90(u32 color) {
    if (auto *p = resolve(animation))
        p->color = color;
}
void Object::f_4caec0(float angle) {
    heading = angle;
    changed = true;
}
extern "C" __declspec(dllexport) void apply_heading(Object *o, float value) { o->f_4caec0(value); }
Object *Handle::f_4caed0(int id, int skip) {
    Anm *m = animation;
    if (!resolve(m))
        return nullptr;
    // The second lookup sees the same manager and handle. Requires a stable, single-threaded tree.
    Object *p = m->resolve(*this);
    if (!p)
        v = 0;
    return p->child(id, skip);
}
Handle *Handle::f_4cafa0(Handle *out, int id, int mode) {
    Anm *m = animation;
    if (!resolve(m)) {
        out->v = 0;
        return out;
    }
    // The second lookup sees the same manager and handle. Requires a stable, single-threaded tree.
    Object *p = m->resolve(*this);
    if (!p)
        v = 0;
    auto *found = p->child(id, 0);
    out->v = found ? found->handle.v : 0;
    return out;
}
struct Owner {
    u8 prefix[0x1364];
    Handle rows[32];
    __declspec(dllexport) Object *f_415d90(int index) { return rows[index].resolve(animation); }
};
struct List {
    u8 prefix[0x628];
    Handle rows[32];
    __declspec(dllexport) int f_431680(int index) { return animation->lookup(rows[index]) != nullptr; }
};
struct Queue {
    u8 prefix[0x20];
    int cursor;
    Handle rows[1024];
    __declspec(dllexport) int f_40ff90() {
        for (int i = 0; i < 1024; i++) {
            int old = cursor;
            cursor = (cursor + 1) % 1024;
            if (!rows[cursor].v || rows[cursor].resolve(animation))
                return old;
        }
        return -1;
    }
};
__declspec(dllexport) int f_4da840(Object *owner) {
    Anm *m = animation;
    Handle *items = owner->attached;
    for (int i = 0; i < 200; i++) {
        if (auto *p = items[i].resolve(m)) {
            p->pc = -1;
            p->enabled = 0;
        }
    }
    return 0;
}
int Group::f_4cc840(int layer) {
    int count = 0;
    selected.initialize(reinterpret_cast<Object *>(this));
    Link *tail = &selected;
    auto *p = second.head;
    while (p) {
        auto *next = p->next;
        auto *o = p->object;
        if (!o->state) {
            int category = o->layer;
            if (category >= 29 && category <= 36)
                category += 15;
            else
                category = category == 26 ? 43 : 45;
            if (category == layer) {
                o->selected.initialize(o);
                o->selected.after(tail);
                tail = &o->selected;
                ++count;
            }
        }
        p = next;
    }
    return count;
}
int Group::f_4cc8e0(int layer) {
    int count = 0;
    selected.initialize(reinterpret_cast<Object *>(this));
    Link *tail = &selected;
    auto *p = first.head;
    while (p) {
        auto *next = p->next;
        auto *o = p->object;
        if (!o->state) {
            int category = o->layer;
            if (category >= 44 && category <= 51)
                category -= 15;
            else if (category == 43)
                category = 26;
            if (category == layer) {
                o->selected.initialize(o);
                o->selected.after(tail);
                tail = &o->selected;
                ++count;
            }
        }
        p = next;
    }
    return count;
}