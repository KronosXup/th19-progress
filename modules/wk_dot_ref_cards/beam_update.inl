
static_assert(__builtin_offsetof(Object,stretch)==0x54 && __builtin_offsetof(Object,size_dirty)==0x4b9);
static_assert(__builtin_offsetof(Object,relations)+sizeof(Link)==0x53c);
Object *Object::find_child(int id,int skip) {
    for (Link *n=&relations[1];n;n=n->edges.next) {
        auto *o=n->object;
        if (!o || o==this) continue;
        if (o->script_id==id || id==-1) {
            if (!skip) return o;
            --skip;
        }
        if (o->relations[1].edges.next)
            if (auto *found=o->find_child(id,skip)) return found;
        if (script_id==-2 && !n->edges.next) return o;
    }
    return nullptr;
}
Object *Handle::support_4caed0(int id,int skip) {
    if (!get()) return nullptr;
    Object *o=animation->find_now(*this);
    if (!o) v=0;
    return o->find_child(id,skip);
}
extern "C" double __cdecl runtime_sqrt(double);
__declspec(dllexport) float __vectorcall support_405000(float value) {
    return float(runtime_sqrt(double(value)));
}
int AttackSlot::support_54adc0() {
    motion.speed+=.1f;
    float length=16.f;
    if (auto *child=display.support_4caed0(9,0)) {
        length=child->stretch.x+motion.speed;
        child->size_dirty=1;
        child->stretch.x=length;
    }
    if (auto *record=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token)) {
        float back=-length/2.f;
        const Vec &movement=motion.delta;
        float size=support_405000(movement.x*movement.x + movement.y*movement.y + movement.z*movement.z);
        Vec direction=movement;
        if (!(size < .01f)) {
            direction.x/=size;direction.y/=size;direction.z/=size;
        }
        Vec shift=direction*back;
        record->motion.pos=motion.pos+shift;
        record->rotation=Math::wrap(motion.heading.value);
        record->width=length;
        record->height=28.f;
        record->value=script;
    }
    return life.current>=130;
}
