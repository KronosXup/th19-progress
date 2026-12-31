struct MovementPad {
    u8 other[0x29c];
    unsigned down;
};
struct PlayerRoutes {
    u8 other[0x2e30];
    int which[2];
};
extern "C" {
extern MovementPad *pad_inputs[4];
extern PlayerRoutes *input_map;
extern const GridPoint directions[9];
}
__forceinline unsigned pressing(int pad, unsigned bits) {
    return (pad >= 0 && pad_inputs[pad]) ? pad_inputs[pad]->down & bits : 0;
}
void AvatarMotion::reset_rear(int) {
    for (int i = 0; i < 12; ++i)
        b[i].reset = 1;
}
void AvatarMotion::support_546ed0() {
    int pad = input_map->which[side_number];
    GridPoint next;
    int &x = next.x;
    int &y = next.y;
    bool ordinary = true;
    if (flags & 0xc0) {
        if (!crossing.current)
            support_412b30();
        crossing++;
        if ((flags & 0xc0) == 0x40) {
            if (crossing.current == 1)
                notice.enqueue(81, 0);
            x = -256;
            if (crossing.current == 8)
                x = 37888;
        } else {
            if (crossing.current == 1)
                notice.enqueue(80, 0);
            x = 256;
            if (crossing.current == 8)
                x = -37888;
        }
        y = 0;
        if (crossing.current == 8) {
            support_42fef0(0);
            reset_rear(0);
        }
        if (crossing.current >= 16) {
            support_42fe80();
            crossing.assign(0);
            flags &= ~0xc0u;
        } else
            ordinary = false;
    }
    if (ordinary) {
        if (pressing(pad, 0x50) == 0x50)
            remember = 5;
        else if (pressing(pad, 0x60) == 0x60)
            remember = 7;
        else if (pressing(pad, 0x90) == 0x90)
            remember = 6;
        else if (pressing(pad, 0xa0) == 0xa0)
            remember = 8;
        else if (pressing(pad, 0x20))
            remember = 2;
        else if (pressing(pad, 0x10))
            remember = 1;
        else if (pressing(pad, 0x40))
            remember = 3;
        else if (pressing(pad, 0x80))
            remember = 4;
        else
            remember = 0;
        if (!side_data->focus_gate || !side_data->focus_gate->available || focus_delay < 4) {
            approach = 30;
            focused = 0;
        } else
            focused = pressing(pad, 8) != 0;
        const auto step = directions[remember];
        int *rate;
        if (focused) {
            if (!focus_effect.v) {
                Handle h;
                side_data->panel->effects->support_4cb960(&h, focused, 19, nullptr, 0.f, -1, 0, nullptr);
                focus_effect = h;
            }
            if (Object *effect = animation->find_now(focus_effect)) {
                if (flags & 16) {
                    effect->secondary.x = (focus_scale - 1.f) * 2.f + 1.f;
                    effect->secondary.y = (focus_scale - 1.f) * 2.f + 1.f;
                } else {
                    effect->secondary.x = 1.f;
                    effect->secondary.y = 1.f;
                }
                effect->size_dirty = 1;
            } else
                focus_effect.v = 0;
            rate = remember < 5 ? &slow : &slow_diagonal;
        } else {
            if (focus_effect.v) {
                if (animation->find_now(focus_effect))
                    animation->support_4cb830(focus_effect, 1);
                focus_effect.v = 0;
            }
            rate = remember < 5 ? &normal : &normal_diagonal;
        }
        x = int(float(*rate * step.x + int(drift.x * 128.f)) * speed_factor);
        y = int(float(*rate * step.y + int(drift.y * 128.f)) * speed_factor);
    }
    if (x < 0 && input_x >= 0)
        visuals->install(&display, turn_left);
    else if (!x && input_x < 0)
        visuals->install(&display, leave_left);
    else if (x > 0 && input_x <= 0)
        visuals->install(&display, turn_right);
    else if (!x && input_x > 0)
        visuals->install(&display, leave_right);
    input_x = x;
    input_y = y;
    support_42fce0(x, y);
    if (!animation->lookup(focus_effect))
        focus_effect.v = 0;
    else if (auto *o = animation->lookup(focus_effect))
        o->world = center;
    if (x || y) {
        for (int i = 32; i > 0; --i) {
            trail[i].x = trail[i - 1].x;
            trail[i].y = trail[i - 1].y;
        }
        trail[0] = GridPoint{grid_x, grid_y};
    }
    if (flags & 2)
        ++age;
    for (auto &s : a)
        support_546d10(&s);
    for (auto &s : b)
        support_546d10(&s);
    if (age >= 30)
        spare = 0;
}
