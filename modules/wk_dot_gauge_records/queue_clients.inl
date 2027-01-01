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
unsigned CreditQueue::f_40fee0(int kind,CreditArgument value,int) {
    const int i=reserve_index();
    if(i==-1 || i>=1024) return 0;
    const Credit* input=value.input;
    Handle* out=::new (static_cast<void*>(&value.output)) Handle;
    live[i]=*instantiate(out,kind,input,nullptr);
    return unsigned(i)|0x80000000u;
}
unsigned CreditQueue::f_410000(Handle value) {
    const int i=reserve_index();
    if(i==-1 || i>=1024) return 0;
    live[i]=value;
    return unsigned(i)|0x80000000u;
}
Handle Bank::f_40ff30(int resource, int script, int layer, Object **) {
    Handle result;
    support_4cb960(&result, resource, script, nullptr, 0.f, layer, 2, nullptr);
    return result;
}
Handle Bank::f_40ff60(int resource, int script, const Vec *at, float angle, int, Object **) {
    Handle result;
    support_4cb960(&result, resource, script, at, angle, -1, 2, nullptr);
    return result;
}
Handle Bank::f_40a490(int resource, int script, const Vec *at, float angle, int layer, Object **direct) {
    Handle result;
    support_4cb960(&result, resource, script, at, angle, layer, 0, direct);
    return result;
}

inline Vec emitter_point(const Vec &origin, Pair offset) {
    Vec point{offset.x, offset.y, 0.f};
    point += origin;
    return point;
}
