#include "state.h"
void Scripts::f_403d90(Record *instance, int index) {
    instance->reset_links();
    instance->initial = originals[index].initial;
    start(instance->second);
    start(instance->first);
}
void Record::f_404cf0() {
    initial.x = 1;
    initial.y = 1;
    initial.x2 = 1;
    initial.y2 = 1;
    initial.base_x = 1;
    initial.base_y = 1;
    initial.transform = identity;
    initial.index = -1;
    initial.scale = 1;
    initial.angle = 3.1415927410125732f;
    initial.fixed = 65536;
    parent = nullptr;
    related = nullptr;
    initial.flags = {};
    actions.a = 0;
    actions.b = 0;
    initial.flags.active = true;
    initial.flags.visible = true;
    initial.flags.enabled = true;
    first.current = 0;
    first.previous = -999999;
    first.fraction = 0;
    second.current = 0;
    second.previous = -999999;
    second.fraction = 0;
    actions.c = 0;
    actions.d = 0;
    actions.e = 0;
    actions.f = 0;
    actions.g = 0;
    actions.h = 0;
    state = 0;
    links[0].reset(this);
    links[1].reset(this);
    links[2].reset(this);
    links[3].reset(this);
    links[4].reset(this);
}
extern "C" void *__cdecl clear_bytes(void *, int, unsigned);
int Scripts::f_4c1b10(Record *o, int n) {
    if (!programs[n]) {
        clear_bytes(o, 0, sizeof(*o));
        return -1;
    }
    o->f_404cf0();
    o->initial.id = short(n);
    o->initial.bank = number;
    o->initial.file = number;
    o->initial.flags.flips = 0;
    o->initial.flags.enabled = 2;
    o->initial.script = n;
    o->initial.pc = 0;
    start(o->second);
    start(o->first);
    o->initial.flags.active = false;
    return 0;
}
