// Payload construction for the cold pool path. The two short fields have unowned trailing bytes.
namespace cold {
void curve(Tween<Vec> &v) {
    v.first.x = 0;  v.first.y = 0;  v.first.z = 0;
    v.last.x = 0;   v.last.y = 0;   v.last.z = 0;
    v.a.x = 0;      v.a.y = 0;      v.a.z = 0;
    v.b.x = 0;      v.b.y = 0;      v.b.z = 0;
    v.current.x = 0; v.current.y = 0; v.current.z = 0;
    v.time.previous = 0; v.time.current = 0; v.time.fraction = 0;
    v.time.slot = 0; v.time.flags = 0; v.frames = 0; v.method = 0;
}
void curve(Tween<Channels> &v) {
    v.first.b = 0;  v.first.g = 0;  v.first.r = 0;
    v.last.b = 0;   v.last.g = 0;   v.last.r = 0;
    v.a.b = 0;      v.a.g = 0;      v.a.r = 0;
    v.b.b = 0;      v.b.g = 0;      v.b.r = 0;
    v.current.b = 0; v.current.g = 0; v.current.r = 0;
    v.time.previous = 0; v.time.current = 0; v.time.fraction = 0;
    v.time.slot = 0; v.time.flags = 0; v.frames = 0; v.method = 0;
}
void pair_curve(Tween<Pair> &v) {
    v.first.x = 0; v.first.y = 0;
    v.last.x = 0; v.last.y = 0;
    v.a.x = 0; v.a.y = 0;
    v.b.x = 0; v.b.y = 0;
    v.current.x = 0; v.current.y = 0;
    v.time.previous = 0; v.time.current = 0; v.time.fraction = 0;
    v.time.slot = 0; v.time.flags = 0; v.frames = 0; v.method = 0;
}
}
Initial::Initial() { initialize_fields(); }
Initial *Initial::initialize_fields() {
    saved.previous = 0; saved.current = 0; saved.fraction = 0;
    saved.slot = 0; saved.flags = 0;
    resume = 0; layer = 0; file = 0; other_file = 0;
    index = 0; script = 0; position = 0;
    pos.x = 0; pos.y = 0; pos.z = 0;
    angle.x = 0; angle.y = 0; angle.z = 0;
    spin.x = 0; spin.y = 0; spin.z = 0;
    stretch.x = 0; stretch.y = 0;
    secondary.x = 0; secondary.y = 0;
    grow.x = 0; grow.y = 0;
    pivot.x = 0; pivot.y = 0;
    width = 0; height = 0;
    scroll.x = 0; scroll.y = 0;
    auxiliary.x = 0; auxiliary.y = 0; auxiliary.z = 0;
    cold::curve(path);
    cold::curve(color);
    alpha.time.previous = 0;
    alpha.time.current = 0;
    alpha.time.fraction = 0;
    alpha.time.slot = 0;
    alpha.first = 0;
    alpha.last = 0;
    alpha.a = 0;
    alpha.b = 0;
    alpha.current = 0;
    alpha.time.flags = 0;
    alpha.frames = 0;
    alpha.method = 0;
    cold::curve(rotate);
    phase.first.value = 0;
    phase.last.value = 0;
    phase.a.value = 0;
    phase.b.value = 0;
    phase.current.value = 0;
    phase.time.previous = 0;
    phase.time.current = 0;
    phase.time.fraction = 0;
    phase.time.slot = 0;
    phase.time.flags = 0;
    phase.frames = 0;
    phase.method = 0;
    cold::pair_curve(size_a);
    cold::pair_curve(size_b);
    cold::pair_curve(slide);
    cold::curve(tint);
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
    x0 = 0; x1 = 0; y0 = 0; y0_copy = 0;
    x0_copy = 0; y1 = 0; x1_copy = 0; y1_copy = 0;
    u = 0; v = 0;
    clear_bytes(&base, 0, sizeof(base));
    clear_bytes(&scaled, 0, sizeof(scaled));
    interrupt = 0;
    pose_start = 0;
    script_id = 0;
    integers[0] = 0; integers[1] = 0; integers[2] = 0; integers[3] = 0;
    values[0] = 0; values[1] = 0; values[2] = 0; values[3] = 0;
    extra.x = 0; extra.y = 0; extra.z = 0;
    a0 = 0; a1 = 0;
    range_0 = 0; range_1 = 0;
    modulus = 0;
    offset.x = 0; offset.y = 0; offset.z = 0;
    blue = 0; green = 0; red = 0; alpha_value = 0;
    blue2 = 0; green2 = 0; red2 = 0; alpha2 = 0;
    static_cast<Switches &>(*this) = {};
    extra0 = 0; extra1 = 0;
    return this;
}
Object::Object() {
    handle.v = 0;
    main.previous = 0; main.current = 0; main.fraction = 0; main.slot = 0;
    slot = 0;
    main.flags = 0;
    age.previous = 0; age.current = 0; age.fraction = 0; age.slot = 0; age.flags = 0;
    list = nullptr;
    node.object = nullptr; node.edges.next = nullptr; node.edges.prev = nullptr; node.owner = nullptr;
    selected.object = nullptr; selected.edges.next = nullptr; selected.edges.prev = nullptr; selected.owner = nullptr;
    for (auto &link : relations) {
        link.object = nullptr; link.edges.next = nullptr; link.edges.prev = nullptr; link.owner = nullptr;
    }
    reset_animation_state();
    clear_bytes(&rendered, 0, sizeof(rendered));
    post = 0; update = 0;
    prepare = 0; on_draw = 0; on_delete = 0; on_signal = 0; on_hit = 0; callback = 0;
    world.x = 0; world.y = 0; world.z = 0;
    anchor.x = 0; anchor.y = 0;
    combined.x = 0; combined.y = 0; combined.z = 0;
}

void Object::reset_animation_state() {
    deferred = nullptr;
    pending_count = 0;
    parent = nullptr;
    related = nullptr;
    delay = 0;
    buffer = nullptr;
    size = 0;
    state = 0;
    options = 0;
    kind = 0;
    corners[0].x = 0;
    corners[1].x = 0;
    corners[0].y = 0;
    corners[0].z = 0;
    corners[1].y = 0; corners[1].z = 0;
    corners[2].x = 0; corners[2].y = 0; corners[2].z = 0;
    corners[3].x = 0; corners[3].y = 0;
    sibling.object = nullptr; sibling.edges.next = nullptr; sibling.edges.prev = nullptr; sibling.owner = nullptr;
    corners[3].z = 0;
}
