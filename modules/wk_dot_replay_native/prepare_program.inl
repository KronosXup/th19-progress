void Object::support_404cf0() {
    stretch = {1.f, 1.f};
    secondary = {1.f, 1.f};
    pivot = {1.f, 1.f};
    base = identity;
    blue = green = red = alpha_value = 255;
    range_0 = 1.f;
    range_1 = 3.1415927410125732f;
    modulus = 65536;
    parent = nullptr;
    related = nullptr;
    static_cast<Switches &>(*this) = {};
    post = 0;
    update = 0;
    active = 1;
    visible = 1;
    stop_when_paused = 1;
    main.current = 0;
    main.previous = -999999;
    main.fraction = 0;
    age.current = 0;
    age.previous = -999999;
    age.fraction = 0;
    prepare = 0;
    on_draw = 0;
    on_delete = 0;
    on_signal = 0;
    on_hit = 0;
    callback = 0;
    state = 0;
    node.initialize(this);
    selected.initialize(this);
    other_node().initialize(this);
    children().initialize(this);
    sibling.initialize(this);
}
int Bank::support_4c1b10(Object *o, int id) {
    if (!scripts[id]) {
        clear_bytes(o, 0, sizeof(*o));
        return -1;
    }
    o->support_404cf0();
    o->script_id = short(id);
    o->file = number;
    o->other_file = number;
    o->flips = 0;
    o->stop_when_paused = 2;
    o->script = id;
    o->position = 0;
    start(o->age);
    start(o->main);
    o->active = 0;
    return 0;
}

inline void Bank::prepare_template_slot(int id) {
    Object &o=originals[id];
    if(!scripts[id]) clear_bytes(&o,0,sizeof(o)); else {
    o.support_404cf0();
    o.script_id = short(id);
    o.file = number;
    o.other_file = number;
    o.flips = 0;
    o.stop_when_paused = 2;
    o.script = id;
    o.position = 0;
    start(o.age);
    start(o.main);
    o.active = 0;
    }
}
