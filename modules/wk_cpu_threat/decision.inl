// A direction is one of nine values. The second bank describes slow movement.
extern "C" const int alternatives[18][18];
extern "C" Rng cpu_stream;

inline int read_charge(int &v) {
    return v = bounds::clamp(v, 0, 2500);
}

int Navigator::f_4fa3e0() {
    float size = side->player->collision_size;
    float radii[3] = {size * 10.f, size * 5.f, size};
    direction = within = focused = choice = 0;
    unsigned blocked;
    for (int i = 0; i < 3; ++i) {
        blocked = f_4f8f60(radii[i]).bits;
        if (blocked != 0x3ffff)
            break;
    }
    delay = int(blocked);
    if (blocked == 0x3ffff)
        return 4;

    if ((wait == 2 && side->stats->value() >= side->stats->skill_value() &&
         side->stats->skill_value() > side->charge->current) ||
        (wait == 3 && side->stats->value() >= side->stats->extra_value() &&
         side->stats->extra_value() > side->charge->current) ||
        (side->stats->value() >= side->stats->boss_value() &&
         side->stats->boss_value() > side->charge->current)) {
        focused = 1;
        wait = int(cpu_stream.next() % 3) + 2;
    }
    if (side->settings->enabled && side->stats->skill_value() < side->charge->current &&
        cpu_stream.next() % 40 == 0)
        focused = 0;

    auto *selected = (this->*ops->select)();
    if (approach > 0) {
        --approach;
        direction = mode % 9;
        within = mode / 9;
        if (selected && (selected->enemy->flags & 0x700000) &&
            !(selected->enemy->flags & 0x80000) && int(streak) < 50) {
            focused = 1;
            duration = 15;
            ++streak;
        }
    } else {
        if (duration > 0) {
            focused = 1;
            --duration;
        }
        if (selected) {
            (this->*ops->follow)(selected);
        } else {
            float closest = 120.f * 120.f;
            Item *item = nullptr;
            auto *list = &side->items->nodes;
            for (auto *link = list->first(); link; link = list->next()) {
                Item *p = link->item;
                if (!p->active)
                    continue;
                float dx = p->at.x - pos.x;
                float dy = p->at.y - pos.y;
                float d2 = dx * dx + dy * dy;
                if (d2 < closest) {
                    closest = d2;
                    item = p;
                }
            }
            list->finish();
            if (item) {
                if (pos.x < item->at.x)
                    direction = 4;
                else if (pos.x > item->at.x)
                    direction = 3;
                if (pos.y > item->at.y)
                    direction = direction == 4 ? 6 : direction == 3 ? 5 : 1;
                else if (pos.y < item->at.y)
                    direction = direction == 4 ? 8 : direction == 3 ? 7 : 2;
            } else {
                if (pos.y < 320.f)
                    direction = 2;
                else if (pos.y > 416.f)
                    direction = 1;
                if (pos.x < -80.f)
                    direction = direction == 2 ? 8 : direction == 1 ? 6 : 4;
                else if (pos.x > 80.f)
                    direction = direction == 2 ? 7 : direction == 1 ? 5 : 3;
            }
        }
        choice = direction;

        if (auto *t = f_4f9530()) {
            float dx = pos.x - t->velocity.x;
            float dy = pos.y - t->velocity.y;
            float distance2 = dx * dx + dy * dy;
            DecisionAngle relative{heading_to(pos.y - t->pos.y, pos.x - t->pos.x)};
            if (distance2 >= t->radius * t->radius + 32.f * 32.f) {
                float diff = wrap(angular_difference(t->bearing, relative.value));
                if (float(runtime_abs(diff)) >= pi / 180.f * 20.f) {
                    direction = 0;
                    goto select_free;
                }
                if (diff > 0.f)
                    relative.subtract(pi / 2.f);
                else
                    relative.add(pi / 2.f);
            }
            if (pos.x < -128.f) {
                if (relative.value <= -pi * 7.f / 8.f)
                    relative.add(pi / 2.f);
                else if (relative.value >= pi * 7.f / 8.f)
                    relative.subtract(pi / 2.f);
            } else if (pos.x > 128.f) {
                if (relative.value >= -pi / 8.f && relative.value <= 0.f / 8.f)
                    relative.subtract(pi / 2.f);
                else if (relative.value >= 0.f / 8.f && relative.value <= pi / 8.f)
                    relative.add(pi / 2.f);
            }
            if (pos.y < 128.f) {
                if (relative.value >= -pi * 5.f / 8.f && relative.value <= -pi * 4.f / 8.f)
                    relative.subtract(pi / 2.f);
                else if (relative.value >= -pi * 4.f / 8.f && relative.value <= -pi * 3.f / 8.f)
                    relative.add(pi / 2.f);
            } else if (pos.y > 448.f - 32.f) {
                if (relative.value >= pi * 3.f / 8.f && relative.value <= pi * 4.f / 8.f)
                    relative.subtract(pi / 2.f);
                else if (relative.value >= pi * 4.f / 8.f && relative.value <= pi * 5.f / 8.f)
                    relative.add(pi / 2.f);
            }
            float a = relative.value;
            if (a <= -pi * 7.f / 8.f || a >= pi * 7.f / 8.f)
                direction = 3;
            else if (a <= -pi * 5.f / 8.f)
                direction = 5;
            else if (a <= -pi * 3.f / 8.f)
                direction = 1;
            else if (a <= -pi / 8.f)
                direction = 6;
            else if (a <= pi / 8.f)
                direction = 4;
            else if (a <= pi * 3.f / 8.f)
                direction = 8;
            else if (a <= pi * 5.f / 8.f)
                direction = 2;
            else
                direction = 7;
        }
        if (pos.x < -136.f) {
            direction = 4;
            approach = 4;
        } else if (pos.x > 136.f) {
            direction = 3;
            approach = 4;
        }
        if (pos.y > 400.f) {
            if (direction == 0 || direction == 2) direction = 1;
            else if (direction == 3) direction = 5;
            else if (direction == 7) direction = 3;
            else if (direction == 4) direction = 6;
            else if (direction == 8) direction = 4;
            approach = 4;
        }
    }

select_free:
    margin = direction + within * 9;
    if (blocked & (1u << margin)) {
        int chance = side->settings->ignore;
        if (chance <= 0 || int(cpu_stream.next() % 100) >= chance) {
            auto *order = alternatives[direction + within * 9];
            for (int j = 0; j < 16; ++j) {
                int candidate = order[j];
                int slow = candidate / 9 != 0;
                if (!(blocked & (1u << (candidate % 9 + slow * 9)))) {
                    within = slow;
                    direction = candidate % 9;
                    approach = 8;
                    break;
                }
            }
        }
    }
    if (direction != choice && selected) {
        switch (direction) {
        case 3:
        case 5:
        case 7:
            if (choice == 4 || choice == 8 || choice == 6)
                selected->enemy->pause = 10;
            break;
        case 4:
        case 6:
        case 8:
            if (choice == 3 || choice == 7 || choice == 5)
                selected->enemy->pause = 10;
            break;
        }
    }
    mode = direction + within * 9;
    int mask = count != 0;
    if (within) mask |= 8;
    if (focused) mask |= 2;
    switch (direction) {
    case 1: mask |= 0x10; break;
    case 2: mask |= 0x20; break;
    case 3: mask |= 0x40; break;
    case 4: mask |= 0x80; break;
    case 5: mask |= 0x50; break;
    case 6: mask |= 0x90; break;
    case 7: mask |= 0x60; break;
    case 8: mask |= 0xa0; break;
    }
    return mask;
}
