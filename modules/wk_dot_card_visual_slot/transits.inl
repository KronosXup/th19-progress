struct Routes {
    u8 prefix[0xc8];
    Bank *bank;
};
extern "C" Routes *route_animations;

void Bank::instantiate_overlay(Object *o, int id) {
    if (!scripts[id] || blocked) {
        clear_bytes(o, 0, sizeof(*o));
        return;
    }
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
    o->advance();
    ++animation->installs;
    if (o->stop_when_paused == 2)
        o->stop_when_paused = 1;
}

struct RouteSpec {
    int side;
    Vec source, target;
    unsigned remaining;
    unsigned type;
};
struct Route {
    RouteSpec settings;
    Clock age;
    int duration;
    Handle main;
    BindingLink node;
    Motion position;
    Identity binding;
    __forceinline Vec point(const Vec &v, int side) {
        return Vec(296.f / 2.f + (side ? 328.f : 16.f) + v.x, v.y + 16.f, 0.f);
    }
    __forceinline void open(int script) {
        Handle h;
        main = *route_animations->bank->support_405530(&h, 120, script, -1, 120);
    }
    __forceinline void keep_x() {
        if (settings.target.x < -140.f)
            settings.target.x = -140.f;
        else if (settings.target.x > 140.f)
            settings.target.x = 140.f;
    }
    __declspec(dllexport) int support_51b6c0(const RouteSpec *request) {
        settings = *request;
        node.init(this);
        binding.attach(settings.side);
        clear_bytes(&position, 0, sizeof(position));
        Vec from = point(settings.source, binding.index);
        position.pos = from;
        start(age);
        duration = rng1.support_401960() % 120 + 60;
        switch (settings.type) {
        case 1:
            open(19);
            break;
        case 2:
            open(22);
            settings.target.x = rng1.unit() * 48.f + *reinterpret_cast<const float *>(
                                                         drop_sides[1 - binding.index].player + 0x68c);
            keep_x();
            break;
        case 3:
            open(25);
            settings.target.y = rng1.unit() * 128.f + 144.f;
            settings.target.x = rng1.unit() * 64.f - 148.f;
            if (!(rng1.next() & 1))
                settings.target.x *= -1.f;
            keep_x();
            break;
        case 4:
            open(28);
            break;
        }
        auto *o = animation->lookup(main);
        if (!o)
            main.v = 0;
        Vec to = point(settings.target, 1 - binding.index);
        Vec end(rng1.delta(100.f), 120.f, 0.f);
        Vec begin(rng1.delta(100.f), -400.f, 0.f);
        o->path.support_407ba0(duration, 8, &from, &to, &begin, &end);
        return 0;
    }
};
static_assert(sizeof(RouteSpec) == 0x24 && __builtin_offsetof(Route, binding) == 0x98);
