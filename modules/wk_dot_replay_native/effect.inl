extern "C" {
extern StorageLock allocation_guard;
void *__cdecl reserve(unsigned bytes) noexcept;
void __cdecl release(void *p) noexcept;
void *__cdecl clear_bytes(void *dst, int fill, unsigned bytes);
}
__forceinline void *allocate(unsigned n) {
    StreamLock hold(allocation_guard);
    if (!hold.acquired())
        std::_Throw_Cpp_error(std::_RESOURCE_DEADLOCK_WOULD_OCCUR);
    return reserve(n);
}
__declspec(dllexport) void *__stdcall support_4d7440(unsigned n, int option) { return allocate(n); }
__declspec(dllexport) void __stdcall support_4d74a0(void *p) {
    if (p) {
        StreamLock hold(allocation_guard);
        if (!hold.acquired())
            std::_Throw_Cpp_error(std::_RESOURCE_DEADLOCK_WOULD_OCCUR);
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
    clear_bytes(&q->data, 0, sizeof(*q) - 8);
    q->x = 0;
    q->y = 0;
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
    q->x = p->at.x;
    q->y = p->at.y;
    q->x += side == 0 ? 296.f / 2.f + 16.f : 296.f / 2.f + 328.f;
    q->y += 16.f;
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
    clear_bytes(&q->data, 0, sizeof(*q) - 8);
    q->x = 0;
    q->y = 0;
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
