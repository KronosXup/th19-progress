extern "C" {
extern StorageLock allocation_guard;
void *__cdecl reserve(unsigned bytes) noexcept;
void __cdecl release(void *p) noexcept;
void *__cdecl clear_bytes(void *dst, int fill, unsigned bytes);
}
__forceinline void *allocate(unsigned n) {
    StreamLock hold(allocation_guard);
    if (!hold.acquired())
        raise_error(5);
    return reserve(n);
}
__declspec(dllexport) void *__stdcall support_4d7440(unsigned n, int option) { return allocate(n); }
__declspec(dllexport) void __stdcall support_4d74a0(void *p) {
    if (p) {
        StreamLock hold(allocation_guard);
        if (!hold.acquired())
            raise_error(5);
        release(p);
    }
}
template <class T> __forceinline T *Object::create() {
    size = sizeof(T);
    T *data = static_cast<T *>(allocate(sizeof(T)));
    buffer = data;
    return data;
}
__declspec(dllexport) int support_4d9880(Object *o, const Position *p, int) {
    auto *q = o->create<Timed>();
    clear_bytes(q, 0, sizeof(*q));
    start(q->time);
    return 0;
}
__declspec(dllexport) int support_4da930(Object *o, const Position *p, int) {
    auto *q = o->create<Ramp>();
    clear_bytes(q->points+1, 0, sizeof(*q) - 8);
    q->points[0].x = 0;
    q->points[0].y = 0;
    q->angle = rng4.angle();
    start(q->time, 1);
    int j = 0;
    for (int i = 0; i < 64; i++) {
        auto &color = q->colors[i];
        color.packed = 0xff505050;
        if (i < 8)
            color.parts.b = u8(255 - 32 * i);
        else if (i >= 32) {
            color.parts.a = u8(255 - 16 * j);
            ++j;
        }
    }
    o->place(p, 19);
    o->mode = 0;
    return 0;
}
__declspec(dllexport) int support_4daaf0(Object *o, const Position *p, int side) {
    auto *q = o->create<Ramp>();
    clear_bytes(q, 0, sizeof(*q) - 4);
    q->side = side;
    q->points[0].x = p->at.x;
    q->points[0].y = p->at.y;
    q->points[0].x += side == 0 ? 296.f / 2.f + 16.f : 296.f / 2.f + 328.f;
    q->points[0].y += 16.f;
    q->angle = rng4.angle();
    start(q->time, 1);
    int j = 0;
    for (int i = 0; i < 64; i++) {

        q->colors[i].packed = 0xff0080ff;
        if (i < 8)
            q->colors[i].parts.r = u8(255 - 32 * i);
        else if (i >= 32) {
            q->colors[i].parts.a = u8(255 - 16 * j);
            ++j;
        }
    }
    o->place(p, 15);
    o->mode = 1;
    o->fade(64, 0, 255, 0);
    return 0;
}
__declspec(dllexport) int support_4dafd0(Object *o, const Position *p, int) {
    auto *q = o->create<Trail>();
    clear_bytes(q, 0, sizeof(*q));
    q->angle = rng4.angle();
    start(q->time, 1);
    for (int i = 0; i < 16; i++) {
        q->points[i].x = -3;
        q->points[i].y = 0;
        q->points[i].z = -16;
    }
    o->place(p, 15);
    return 0;
}
__declspec(dllexport) int support_4dc010(Object *o, const Position *p, int) {
    auto *q = o->create<Contact>();
    clear_bytes(q->points+1, 0, sizeof(*q) - 8);
    q->points[0].x = 0;
    q->points[0].y = 0;
    q->angle = rng4.angle();
    start(q->time, 1);
    int j = 0;
    for (int i = 0; i < 20; i++) {
        (q->colors[i]) = p->color;
        if (i >= 10) {
            (q->colors[i]).parts.a = u8(255 - 24 * j);
            ++j;
        }
    }
    o->place(p, 19);
    o->mode = 0;
    return 0;
}
__declspec(dllexport) int support_4dc510(Object *o, const Position *p, int side) {
    auto *q = o->create<Burst>();
    clear_bytes(q, 0, sizeof(*q) - 4);
    q->side = side;
    q->angle = rng4.angle();
    start(q->time, 1);
    for (int i = 0; i < 40; i++) {
        q->points[i].x = 0;
        q->points[i].y = 0;
        q->points[i].z = 4;
    }
    q->velocity = 3.1415927410125732f / 180.f * 10.f;
    q->offset = 0.f;
    o->place(p, 15);
    return 0;
}

// Script 302 with style 10 creates a fan. No initial color or closing vertex is
// written here; both are assigned by the first update, before the draw callback.
int Object::support_4ca6f0() {
    if(buffer) {
        support_4d74a0(buffer);
        buffer=nullptr;
        size=0;
    }
    auto &mesh=*create<FanMesh>();
    update=4;prepare=6;
    mesh.scroll=trail_centered(rng4,1.f/120.f);
    mesh.secondary_scroll=trail_centered(rng4,1.f/120.f);
    auto &hub=mesh.vertices[0];
    hub.at=pos+world;
    hub.rhw=1.f;
    hub.u=hub.v=.5f;
    float angle=-pi, speed=trail_centered(rng4,20.f/300.f);
    for(int i=1;i<=31;++i) {
        if(angle>=pi)angle-=pi*2.f;
        auto &v=mesh.vertices[i];v.rhw=1.f;
        double cs=runtime_cos(double(angle)),sn=runtime_sin(double(angle));
        v.u=.5f+float(cs*0.5);
        v.v=.5f+float(sn*0.5);
        v.at.z=0.f;
        mesh.radii[i]=80.f+trail_centered(rng4,8.f);
        mesh.radial_steps[i]=speed;
        speed+=trail_centered(rng4,10.f/300.f);
        if(speed < -20.f/300.f)speed=-20.f/300.f;
        else if(speed > 20.f/300.f)speed=20.f/300.f;
        v.at.x=float(cs*double(mesh.radii[i]));
        v.at.y=float(sn*double(mesh.radii[i]));
        v.at=(pos+world)+v.at;
        angle+=pi*2.f/31.f;
    }
    return 0;
}
static_assert(sizeof(FanMesh)==0x4b0);
