
struct OverlayPanel {
    u8 before_icons[0x40];
    Handle left[4], right[4], center;
    Handle first[4], second[4], extra, bottom, top;
    u8 before_layout[0x1a4 - 0x90];
    unsigned layout;
    u8 before_mode[0x1b4 - 0x1a8];
    int side;
    u8 before_position[0x1c8 - 0x1b8];
    Vec position;
    u8 before_value[0x1ec - 0x1d4];
    float value;
    int variant;
    __declspec(dllexport) void support_50fe60(Object *target);
    // Paired actions after the display style and scalar are available.
    // Both calls to f_50f780 pop a word which the callee does not inspect.
    __declspec(dllexport) void update_decoration(int side, bool right) {
        if (side < 3) {
            int style = (layout >> 2) & 15;
            if (right)
                style += 8;
            const int index = side + 3*style;
            support_50f8a0(position.x, position.y, value, index);
            f_50f780(value, index);
        }
    }

    __declspec(noinline) void f_50f780(float offset, int);
    __declspec(noinline) void support_50f8a0(float x, float y, float value, int variant);
};
static_assert(__builtin_offsetof(OverlayPanel,bottom)==0x88 && __builtin_offsetof(OverlayPanel,variant)==0x1f0);
inline Object *resolve_panel(Manager *pool, Handle &icon) {
    auto *o = pool->find_now(icon);
    if (!o)
        icon.v = 0;
    return o;
}

void OverlayPanel::f_50f780(float offset, int) {
    int i=0;
    Manager *pool = animation;
    for (;;) {
        Object *child;
        if (pool->lookup(bottom))
            child = resolve_panel(pool, bottom)->child(-1, i);
        else {
            bottom.v = 0;
            child = nullptr;
        }
        if (!child)
            return;
        child->values[0] = offset + 16.f;
        ++i;
    }
}

void OverlayPanel::support_50f8a0(float x, float y, float value, int variant) {
    auto &icon = bottom;
    icon.dispose();
    icon = {};
    Vec where{x, y, 0.f};
    Handle result;
    auto *bank = scene->effects;
    bank->support_4cb960(&result, bank->number, 226 + variant, &where, 0.f, -1, 0, nullptr);
    Manager *pool = animation;
    bottom = result;
    int i=0;
    Handle current = bottom;
    for (;;) {
        Object *child;
        if (pool->find_now(current))
            child = resolve_panel(pool, icon)->child(-1, i);
        else {
            bottom.v = 0;
            child = nullptr;
        }
        if (!child)
            break;
        child->values[0] = value;
        ++i;
        current = bottom;
    }
    this->variant = variant;
}


void OverlayPanel::support_50fe60(Object *target) {
    if (auto *o = bottom.find_child(122 + variant, 0)) {
        Vec where;
        o->project(&where);
        where.x *= 2.f / magnification;
        where.y *= 2.f / magnification;
        if (side == 1)
            where.x += (o->stretch.x < 1.f ? (o->stretch.x + .125f)*32.f : 32.f) - 8.f;
        else if (side == 0)
            where.x -= 36.f;
        else if (side == 2)
            where.x += (o->stretch.x + .125f)*16.f - 8.f;
        target->world = where;
    } else {
        target->world = position;
    }
}
