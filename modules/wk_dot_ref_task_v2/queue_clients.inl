#include <new>
int CreditQueue::reserve_index() {
    for (int i=0;i<1024;++i) {
        int old=cursor;
        cursor=(cursor+1)%1024;
        auto &h=live[cursor];
        if (!h.v) return old;
        if (animation->lookup(h)) return old;
        h.v=0;
    }
    return -1;
}
unsigned CreditQueue::support_40fee0(int kind,CreditArgument value,int) {
    const int i=reserve_index();
    if(i==-1 || i>=1024) return 0;
    const Credit* input=value.input;
    Handle* out=::new (static_cast<void*>(&value.output)) Handle;
    live[i]=*instantiate(out,kind,input,nullptr);
    return unsigned(i)|0x80000000u;
}
unsigned CreditQueue::support_410000(Handle value) {
    const int i=reserve_index();
    if(i==-1 || i>=1024) return 0;
    live[i]=value;
    return unsigned(i)|0x80000000u;
}
Handle Bank::support_40ff30(int resource, int script, int layer, Object **) {
    Handle result;
    support_4cb960(&result, resource, script, nullptr, 0.f, layer, 2, nullptr);
    return result;
}
Handle Bank::support_40ff60(int resource, int script, const Vec *at, float angle, int, Object **) {
    Handle result;
    support_4cb960(&result, resource, script, at, angle, -1, 2, nullptr);
    return result;
}
Handle Bank::support_40a490(int resource, int script, const Vec *at, float angle, int layer, Object **direct) {
    Handle result;
    support_4cb960(&result, resource, script, at, angle, layer, 0, direct);
    return result;
}

inline Vec emitter_point(const Vec &origin, Pair offset) {
    Vec point{offset.x, offset.y, 0.f};
    point += origin;
    return point;
}
// The effect-registration paths of enemy commands after argument evaluation.
unsigned CreditQueue::register_effect(Bank *bank, int command, int script, const Vec *world,
                                      float offset_x, float offset_y, float angle) {
    switch (command) {
        case 307:
            return support_410000(bank->support_40ff60(0, script, world, 0.f, -1, nullptr));
        case 308:
            return support_410000(bank->support_40ff30(0, script, -1, nullptr));
        case 314:
            return support_410000(bank->support_40a490(0, script, world, 0.f, -1, nullptr));
        case 338: {
            Vec pos = emitter_point(*world, {offset_x, offset_y});
            return support_410000(bank->support_40ff60(0, script, &pos, angle, -1, nullptr));
        }
        default:
            return 0;
    }
}
