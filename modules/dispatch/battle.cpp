#include "dispatch.h"
__forceinline void Timer::add(float value) {
    if (slot >= 1)
        slot = 0;
    float *step = speed_slots[slot];
    previous = current;
    if (step && !(*step > 0.99f && *step < 1.01f)) {
        fraction += *step * value;
        current = int(fraction);
    } else {
        fraction += value;
        current = int(fraction);
    }
}
void Scripts::copy(Object *instance, int index) {
    instance->reset_links();
    instance->initial = originals[index].initial;
    start(instance->second);
    start(instance->first);
}
float Object::inherited_delay() {
    if (parent && !(initial.flags & 0x100))
        return parent->inherited_delay();
    return delay;
}
// Verified subset only. Stop on a real update callback or an enabled script.
int Object::advance() {
    float saved = speed_rate;
    if (initial.flags & 0x10)
        speed_rate = 1;
    if (inherited_delay() > 0) {
        speed_rate = saved - inherited_delay() * saved;
        if (speed_rate < 0)
            speed_rate = 0;
    }
    if (callbacks.update || (initial.cursor >= 0 && !(initial.flags & 0x200000)))
        unsupported_script();
    speed_rate = saved;
    return 0;
}
__forceinline void Scripts::install(Object *o, int index) {
    copy(o, index);
    auto &related = o->related;
    related = nullptr;
    o->parent = nullptr;
    o->advance();
}
void Scripts::f_403f70(Object *o, int index) { install(o, index); }
__forceinline void Object::signal(int code) {
    if (callbacks.action)
        actions[callbacks.action](this, code);
    initial.interrupt = code;
}
void Object::f_403fa0(int code) { signal(code); }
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
void Anm::f_4cb830(Handle h, int code) {
    if (Object *p = animation->lookup(h)) {
        p->signal(code);
        for (Link *child = p->links[3].next; child; child = child->next)
            child->object->signal(code);
    }
}
void Anm::f_4cb7a0(Handle h, int code) {
    if (Object *p = animation->lookup(h)) {
        p->signal(code);
        p->advance();
        for (Link *child = p->links[3].next; child; child = child->next) {
            child->object->signal(code);
            child->object->advance();
        }
    }
}
int __cdecl f_4da890(Object *o, int code) {
    switch (code) {
    case 1:
        o->panel->timer.add(300);
        break;
    }
    return 0;
}
int __cdecl f_4dbe90(Object *o, int code) {
    Panel *p = o->panel;
    switch (code) {
    case 1:
        for (int i = 0; i < 4; i++)
            panel_owner->scripts->install(&p->objects[i], i + 7);
        p->active = 1;
        p->frame = 0;
        return 0;
    case 7:
        p->layout = 0;
        o->initial.layer = 35;
        o->initial.viewport = 0;
        break;
    case 8:
        p->layout = 1;
        o->initial.layer = 23;
        o->initial.viewport = 2;
        break;
    case 9:
        p->layout = 0;
        o->initial.layer = 43;
        o->initial.viewport = 0;
        break;
    case 10:
        p->layout = 3;
        o->initial.layer = 35;
        o->initial.viewport = 0;
        break;
    default:
        return 0;
    }
    if (!(o->initial.flags & 0x80000))
        o->initial.scale_class = 1;
    Vec position(320, 240, 0);
    p->objects[0].vector = position;
    p->objects[1].vector = p->objects[2].vector = p->objects[3].vector = position;
    return 0;
}

__declspec(dllexport) Object *resolve(Anm *owner, Handle h) { return owner->lookup(h); }
