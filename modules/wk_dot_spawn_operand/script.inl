int Enemy::f_509030() {
    if (status_flags & 0x4000000u)
        return 0;
    const auto old = status_flags;
    status_flags |= 0x4000000u;
    if (old & 0x700000u) {
        if (!(old & 0x80000u)) {
            Motion *current = &world;
            float half = group_extent_x / 2.f;
            if (side->damage->contact(current, half)) {
                const char *name = link_records[0].active_name;
                if (name) {
                    contact_clock.set(0);
                    context->f_40f2f0();
                    context->f_40f220();
                    context->f_56bf30(name);
                    if (context->f_56b4e0(*speed_slots[contact_clock.slot]))
                        return -1;
                    status_flags |= 0x80000u;
                }
            }
        }
    } else {
        int contact;
        if (!(render_flags & 0x20u)) {
            Motion *current = &world;
            float half = group_extent_x / 2.f;
            contact = side->damage->contact(current, half);
        } else
            contact = 0;
        if (contact > 0) {
            damage_scale = .5f;
            for (int i = 0; i < 2; i++)
                controlled[i].drag = damage_scale;
        } else if (contact == -2 && !(status_flags & 0x80080u) && (status_flags & 0x700000u) &&
                   !(status_flags & 0x8000000u) && !(render_flags & 0xa1u)) {
            contact_clock.set(0);
            context->f_40f2f0();
            context->f_40f220();
            context->f_56bf30(disable_ghost);
            if (context->f_56b4e0(*speed_slots[contact_clock.slot]))
                return -1;
            status_flags |= 0x80000u;
        } else {
            damage_scale = 0.f;
            controlled[0].drag = 0.f;
            controlled[1].drag = 0.f;
        }
    }
    if (update_motion_effects())
        return -1;
    if (context->f_56b4e0(*speed_slots[contact_clock.slot]))
        return -1;
    if (callback_active)
        return callback_active(this) ? -1 : 0;
    return 0;
}
