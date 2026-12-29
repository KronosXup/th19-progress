#include <new>

namespace initialize {
__forceinline void vector(Vec &v) {
    v.x = 0;
    v.y = 0;
    v.z = 0;
}
__forceinline void pair(Pair &v) {
    v.x = 0;
    v.y = 0;
}
__forceinline void clock(Timer &t) {
    t.previous = 0;
    t.current = 0;
    t.fraction = 0;
    t.slot = 0;
    t.flags = 0;
}
} // namespace initialize
Tween2 *Tween2::f_4069a0() {
    using namespace initialize;
    pair(first);
    pair(last);
    pair(a);
    pair(b);
    pair(current);
    clock(time);
    frames = 0;
    method = 0;
    return this;
}
Initial *Initial::f_406a30() {
    using namespace initialize;
    ::new (&saved) FreshTimer(MakeInitial{});
    resume = 0;
    layer = 0;
    file = 0;
    other_file = 0;
    entry = 0;
    script = 0;
    position = 0;
    pos.x = 0;
    pos.y = 0;
    pos.z = 0;
    angle3.x = 0;
    angle3.y = 0;
    angle3.z = 0;
    spin.x = 0;
    spin.y = 0;
    spin.z = 0;
    x = 0;
    y = 0;
    x2 = 0;
    y2 = 0;
    growth.x = 0;
    growth.y = 0;
    base_x = 0;
    base_y = 0;
    extra_x = 0;
    extra_y = 0;
    scroll.x = 0;
    scroll.y = 0;
    aux.x = 0;
    aux.y = 0;
    aux.z = 0;
    path.f_405100();
    color.f_405100();
    ::new (&alpha) Alpha(MakeInitial{});
    alpha.time.flags = 0;
    alpha.frames = 0;
    alpha.method = 0;
    rotation.f_405100();
    ::new (&phase) Rotation(MakeInitial{});
    phase.time.flags = 0;
    phase.frames = 0;
    phase.method = 0;
    size_a.f_4069a0();
    size_b.f_4069a0();
    slide.f_4069a0();
    tint.f_405100();
    opacity.first = 0;
    opacity.last = 0;
    opacity.a = 0;
    opacity.b = 0;
    opacity.current = 0;
    opacity.time.previous = 0;
    opacity.time.current = 0;
    opacity.time.fraction = 0;
    opacity.time.slot = 0;
    opacity.time.flags = 0;
    opacity.frames = 0;
    opacity.method = 0;
    pan.time.previous = 0;
    pan.time.current = 0;
    pan.time.fraction = 0;
    pan.time.slot = 0;
    pan.first = 0;
    pan.last = 0;
    pan.a = 0;
    pan.b = 0;
    pan.current = 0;
    pan.time.flags = 0;
    pan.frames = 0;
    pan.method = 0;
    tilt.time.previous = 0;
    tilt.time.current = 0;
    tilt.time.fraction = 0;
    tilt.time.slot = 0;
    tilt.first = 0;
    tilt.last = 0;
    tilt.a = 0;
    tilt.b = 0;
    tilt.current = 0;
    tilt.time.flags = 0;
    tilt.frames = 0;
    tilt.method = 0;
    ::new (&top_edge) UvTop(MakeInitial{});
    ::new (&bottom_left) UvPoint(MakeInitial{});
    ::new (&bottom_right) UvPoint(MakeInitial{});
    ::new (&texture_offset) UvPoint(MakeInitial{});
    clear_bytes(&transform, 0, sizeof(transform));
    clear_bytes(&scaled, 0, sizeof(scaled));
    interrupt = 0;
    pose_start = 0;
    script_id = 0;
    i0 = 0;
    i1 = 0;
    i2 = 0;
    i3 = 0;
    f0 = 0;
    f1 = 0;
    f2 = 0;
    f3 = 0;
    scratch.x = 0;
    scratch.y = 0;
    scratch.z = 0;
    a0 = 0;
    a1 = 0;
    scale = 0;
    angle = 0;
    fixed = 0;
    offset.x = 0;
    offset.y = 0;
    offset.z = 0;
    index = 0;
    reserved = 0;
    flags = {};
    extra0 = 0;
    extra1 = 0;
    return this;
}
__forceinline Record::Record() : initial(MakeInitial{}), handle(0), slot(0), owner(nullptr) {
    using namespace initialize;
    deferred = nullptr;
    pending = 0;
    parent = nullptr;
    related = nullptr;
    delay = 0;
    storage = nullptr;
    bytes = 0;
    state = 0;
    options = 0;
    kind = 0;
    dimensions.x = 0;
    layer = 0;
    dimensions.y = 0;
    dimensions.z = 0;
    vector(center);
    vector(offset);
    span.x = 0;
    span.y = 0;
    clear_bytes(&rendered, 0, sizeof(rendered));
    actions.a = 0;
    actions.b = 0;
    actions.c = 0;
    actions.d = 0;
    actions.e = 0;
    actions.f = 0;
    actions.g = 0;
    actions.h = 0;
    vector(world);
    pair(anchor);
    vector(related_position);
}
// Raw storage must hold a full Record. The padding after each short keeps its previous value.
Record *Record::f_406f30() noexcept { return ::new (this) Record; }
