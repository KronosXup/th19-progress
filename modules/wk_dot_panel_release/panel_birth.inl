// The numeric effect table registers this panel before the six particle/reward families.
inline void Panel::install_corner(int index, Vec position) {
    Object &corner=objects[index];
    drop_sides[0].panel->scripts()->install(&corner,index+3);
    corner.world=position;
}
__declspec(dllexport) int __cdecl support_4db540(Object *owner,const Position *,int) {
    Panel *p=owner->create<Panel>();
    clear_bytes(p,0,sizeof(*p));
    owner->layer=0;
    owner->viewport=0;
    const Vec middle(320.f,240.f,0.f);
    for(int i=0;i<4;++i) p->install_corner(i,middle);
    p->layout=0;
    owner->layer=50;
    owner->viewport=0;
    if(!(owner->flags&0x80000))owner->scale=1;
    p->recenter();
    drop_sides[0].panel->scripts()->install(&p->center,11);
    return 0;
}
struct DisplayGroup {
    Object *objects;
    int count;
};
inline int count_finished(DisplayGroup group) {
    int done = 0;
    auto *point = group.objects;
    for (int i = group.count; i != 0; --i, ++point)
        if (point->advance())
            ++done;
    return done;
}

__declspec(dllexport) int __cdecl support_4db750(Object *owner) {
    auto *panel = static_cast<Panel *>(owner->buffer);
    const int done = count_finished({panel->objects, 4});
    if (done < 4) {
        panel->center.advance();
        ++panel->frame;
        if (panel->active)
            return panel->frame >= 60;
        return 0;
    }
    return 1;
}

