// Directions 0-8 use normal speed. Hold focus for directions 9-17.
MovementMask Navigator::f_4f8f60(float radius) {
    const auto *track = first.rows;
    Tracked::Triple next[18];
    MovementMask result;
    const auto &player = *side->player;
    float normal = float(player.normal) / 128.f;
    float slow = float(player.slow) / 128.f;
    float diagonal = float(player.diagonal) / 128.f;
    float precise = float(player.precise) / 128.f;
    for (int i = 0; i < 18; ++i) static_cast<Vec &>(next[i]) = pos;
    next[1].y -= normal;
    next[10].y -= slow;
    next[2].y += normal;
    next[11].y += slow;
    next[3].x -= normal;
    next[12].x -= slow;
    next[4].x += normal;
    next[13].x += slow;
    next[5].y -= diagonal;
    next[5].x -= diagonal;
    next[14].y -= precise;
    next[14].x -= precise;
    next[6].y -= diagonal;
    next[6].x += diagonal;
    next[15].y -= precise;
    next[15].x += precise;
    next[7].y += diagonal;
    next[7].x -= diagonal;
    next[16].y += precise;
    next[16].x -= precise;
    next[8].y += diagonal;
    next[8].x += diagonal;
    next[17].y += precise;
    next[17].x += precise;
    for (int i = 0; i < 18; ++i) {
        auto &p = next[i];
        if (p.x < -140.f) p.x = -140.f;
        else if (p.x > 140.f) p.x = 140.f;
        if (p.y < 32.f) p.y = 32.f;
        else if (p.y > 448.f - 16.f) p.y = 448.f - 16.f;
    }
    for (int i = 0; i < head; ++i, ++track) {
        const auto &e = *track;
        for (int j = 0; j < 18; ++j) {
            const auto &p = next[j];
            if (e.attributes & 1) {
                if (square(p.x - e.pos.x) + square(p.y - e.pos.y) < square(e.radius) + square(radius))
                    result.bits |= 1u << j;
            } else if (touch_box(e.pos.x, e.pos.y, e.extent.x, e.extent.y, e.rotation, p.x, p.y, radius)) {
                result.bits |= 1u << j;
            }
        }
    }
    return result;
}

Tracked *Navigator::f_4f9530() {
    Tracked *selected = nullptr;
    float best = pi / 2.f;
    Tracked::Triple nearest;
    auto *record = first.rows;
    for (int i = 0; i < head; ++i, ++record) {
        auto &e = *record;
        const auto *target = &pos;
        if (!(e.attributes & 4)) {
            float d = square(target->x - e.pos.x) + square(target->y - e.pos.y);
            d -= square(e.radius) * e.distance;
            if (!(d < 128.f * 128.f))
                continue;
            float a = angular_difference(e.bearing, heading_to(target->y - e.pos.y, target->x - e.pos.x));
            if (d <= 32.f * 32.f) {
                if (float(runtime_abs(a)) < pi / 2.f && d < 102400.f) {
                    selected = &e;
                    e.velocity = e.pos;
                }
            } else {
                float t0, t1;
                if (float(runtime_abs(a)) < pi / 6.f &&
                    ray_contact(&t0, &t1, &e.pos, e.bearing, target, e.radius + 16.f) &&
                    float(runtime_abs(a)) < best) {
                    best = float(runtime_abs(a));
                    e.velocity = e.pos;
                    selected = &e;
                }
            }
        } else {
            float separation = segment_distance(&e.pos, e.extent.x, e.rotation, target, &nearest);
            float d = separation * separation - square(e.extent.y) * e.distance;
            if (!(d <= 32.f * 32.f && d < 102400.f))
                continue;
            e.velocity = nearest;
            selected = &e;
        }
    }
    return selected;
}
