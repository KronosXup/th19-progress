inline void Clock::add(float value) {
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
void Clock::operator-=(int count) {add(float(-count));}
float Clock::fraction_value() const {return fraction;}
inline void Bank::install(Object *o, int index) {
    support_403d90(o, index);
    auto &related = o->related;
    related = nullptr;
    o->parent = nullptr;
    o->advance();
}
void Bank::support_403f70(Object *o, int index) { install(o, index); }
inline void Object::signal(int code) {
    if (on_delete)
        actions[on_delete](this, code);
    interrupt = code;
}
void Object::support_403fa0(int code) { signal(code); }
void Manager::support_4cb830(Handle h, int code) {
    if (Object *p = lookup(h)) {
        p->signal(code);
        for (Link *child = p->relations[1].edges.next; child; child = child->edges.next)
            child->object->signal(code);
    }
}
inline void run_children(Link::Neighbors children, int code) {
    for (Link *child = children.next; child; child = child->edges.next) {
        child->object->signal(code);
        child->object->advance();
    }
}
void Manager::support_4cb7a0(Handle h, int code) {
    if (Object *p = lookup(h)) {
        p->signal(code);
        p->advance();
        run_children(p->relations[1].edges, code);
    }
}
int __cdecl support_4da890(Object *o, int code) {
    switch (code) {
    case 1:
        static_cast<Panel *>(o->buffer)->timer.add(300);
        break;
    }
    return 0;
}
int __cdecl support_4dbe90(Object *o, int code) {
    Panel *p = static_cast<Panel *>(o->buffer);
    switch (code) {
    case 1:
        for (int i = 0; i < 4; i++)
            drop_sides[0].panel->scripts()->install(&p->objects[i], i + 7);
        p->active = 1;
        p->frame = 0;
        return 0;
    case 7:
        p->layout = 0;
        o->layer = 35;
        o->viewport = 0;
        break;
    case 8:
        p->layout = 1;
        o->layer = 23;
        o->viewport = 2;
        break;
    case 9:
        p->layout = 0;
        o->layer = 43;
        o->viewport = 0;
        break;
    case 10:
        p->layout = 3;
        o->layer = 35;
        o->viewport = 0;
        break;
    default:
        return 0;
    }
    if (!(o->flags & 0x80000))
        o->scale = 1;
    Vec position(320, 240, 0);
    p->objects[0].world = position;
    p->objects[1].world = p->objects[2].world = p->objects[3].world = position;
    return 0;
}

void Object::support_4cb260(Bank *source, int index) {
    source->support_4c1c20(this, index);
    other_file = source->number;
}
void Object::support_4cb280(int index) {
    auto *bank = animation->resources[file];
    if (bank)
        bank->support_4c1c20(this, index);
}
void Handle::support_4cb500(int code) { animation->support_4cb7a0(*this, code); }
void Handle::signal(int code) { animation->support_4cb830(*this, code); }

void Object::support_40b7e0() { signal(5); }
void Object::support_40b810() { signal(3); }
void Object::support_40b840() { signal(2); }
Object *Handle::or_default() {
    auto *owner = animation;
    auto *o = owner->lookup(*this);
    if (!o) {
        v = 0;
        o = &owner->fallback;
    }
    return o;
}
int Handle::support_4cac70() { return or_default()->advance(); }
Vec *Handle::support_4caca0(Vec *out) { return or_default()->support_404230(out); }

// Entries 3, 4 and 5 each acknowledge their own animation signal.
extern "C" {
int __cdecl idle_action_3(Object *, int) { return 0; }
int __cdecl idle_action_4(Object *, int) { return 0; }
int __cdecl idle_action_5(Object *, int) { return 0; }
}
