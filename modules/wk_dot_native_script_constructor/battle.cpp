#include "env.h"
extern "C" int __cdecl strcmp(const char *, const char *);
int Archive::find(const char *name) {
    int low = 0, high = count - 1;
    while (low <= high) {
        int mid = low + (high - low) / 2;
        int c = strcmp(name, items[mid].name);
        if (!c)
            return mid;
        if (c < 0)
            high = mid - 1;
        else
            low = mid + 1;
    }
    return -1;
}
int Archive::f_56bab0(const char *name) { return find(name); }
void Context::f_436a40(const char *name) { active->section = archive->find(name); }
int Archive::f_56beb0(Context *o, const char *name) {
    o->archive = this;
    o->f_436a40(name);
    o->active->position = 0;
    o->active->time = 0;
    return 0;
}
int Context::f_56bf30(const char *name) {
    f_436a40(name);
    active->position = 0;
    active->time = 0;
    return 0;
}
Instruction *Frame::instruction() {
    if (position == -1 || section == -1)
        return nullptr;
    return reinterpret_cast<Instruction *>(
        reinterpret_cast<Byte *>(owner->archive->items[section].section + 1) + position);
}
Instruction *Frame::f_56bef0() { return instruction(); }
int Stack::f_56bc00(int bytes) {
    int old = top;
    if (top + bytes >= 4096)
        return -1;
    top += bytes;
    storage[top / 4].i = base;
    top += 4;
    base = old;
    return 0;
}
inline int Stack::copy(int offset, Value *out, char type) {
    offset += 4;
    out->i = *reinterpret_cast<int *>(at(top + offset));
    char old = *reinterpret_cast<char *>(at(top + offset - 4));
    switch (old) {
    case 'f':
        if (type == 'i')
            out->i = int(out->f);
        break;
    case 'i':
        if (type == 'f')
            out->f = float(out->i);
        break;
    }
    return 0;
}
int Stack::f_56bc50(int off, Value *out, char type) { return copy(off, out, type); }
int Frame::f_56b650(int n) {
    auto *p = instruction();
    if (p->resolves(n)) {
        int value = p->args()[n].i;
        if (value >= 0)
            return stack.local(value)->i;
        if (value >= -100) {
            Value out;
            stack.copy(value * 8, &out, 'i');
            return out.i;
        }
        return owner->resolve_int(value);
    }
    return p->args()[n].i;
}
int Frame::f_56b900(int n, int value) {
    if (instruction()->resolves(n)) {
        if (value >= 0)
            return stack.local(value)->i;
        if (value >= -100) {
            Value out;
            stack.copy(value * 8, &out, 'i');
            return out.i;
        }
        return owner->resolve_int(value);
    }
    return value;
}
float Frame::f_56b770(int n) {
    auto *p = instruction();
    float value = p->args()[n].f;
    if (p->resolves(n)) {
        if (value >= 0.f)
            return stack.local(int(value))->f;
        if (value <= -1.f && value >= -100.f) {
            Value out;
            stack.copy(int(value * 8.f), &out, 'f');
            return out.f;
        }
        return owner->resolve_float(int(value));
    }
    return value;
}
int *Frame::f_56b700(int n) {
    auto *p = instruction();
    if (p->resolves(n)) {
        int v = p->args()[n].i;
        if (v >= 0)
            return &stack.local(v)->i;
        return owner->resolve_idst(v);
    }
    return nullptr;
}
float *Frame::f_56b870(int n) {
    auto *p = instruction();
    if (p->resolves(n)) {
        float v = p->args()[n].f;
        if (v >= 0.f)
            return &stack.local(static_cast<int>(p->args()[n].f))->f;
        return owner->resolve_fdst(int(v));
    }
    return nullptr;
}
int Enemy::f_50c1b0(int n) { return context->active->f_56b650(n); }
float Enemy::f_50c1d0(int n) { return context->active->f_56b770(n); }
int *Enemy::f_50d050(int n) { return context->active->f_56b700(0); }
float *Enemy::f_50d060(int n) { return context->active->f_56b870(n); }
extern "C" __declspec(dllexport) float read_enemy_float(Enemy *enemy, int n) { return enemy->f_50c1d0(n); }
#include "ecl_steps.inl"

#include "runtime_context.inl"

#include "arguments.inl"

#include "shared.inl"
inline Object *Handle::resolve(Anm *manager) {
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
#include "clock.inl"
#include "motion.h"
#include "outer.inl"
#include "request.inl"
#include "script.inl"

#include "animation_services.inl"

#include "arena.inl"
#include "bind.inl"
#include "frame_init.inl"

#include "spawn_bounds.inl"

#include "target_search.inl"

#include "prefabs.inl"

#include "operand_targets.inl"

#include "read_operands.inl"

#include "factory.inl"
