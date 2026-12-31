void AvatarMotion::support_42fce0(int dx, int dy) {
    delta.x = float(dx) * game_speed.rate;
    delta.y = float(dy) * game_speed.rate;
    if (remember)
        previous_delta = delta;
    change_x = int(delta.x);
    change_y = int(delta.y);
    grid_x += change_x;
    grid_y += change_y;
    auto &xbound = grid_x;
    auto &ybound = grid_y;
    if (!(flags & 0xc0)) {
        if (xbound < -17920)
            xbound = -17920;
        else if (xbound > 17920)
            xbound = 17920;
        if (ybound < 4096)
            ybound = 4096;
        else if (ybound > int((448.f - 16.f) * 128.f))
            ybound = int((448.f - 16.f) * 128.f);
    }
    center.x = float(xbound) / 128.f;
    center.y = float(ybound) / 128.f;
}
void AvatarMotion::support_42fe80() {
    flags &= ~2u;
    for (int i = 0; i < 10; ++i) {
        animation->support_4cb830(a[i].first, 2);
        animation->support_4cb830(a[i].second, 2);
    }
    for (int i = 0; i < 12; ++i) {
        animation->support_4cb830(b[i].first, 2);
        animation->support_4cb830(b[i].second, 2);
    }
    age = 0;
}
void AvatarMotion::support_42fef0(int) {
    for (int i = 0; i < 10; ++i)
        a[i].reset = 1;
    for (int i = 0; i < 12; ++i)
        b[i].reset = 1;
}
void AvatarMotion::support_42ff80(float x, float y) {
    grid_x = int(x * 128.f);
    grid_y = int(y * 128.f);
    center.x = float(grid_x) / 128.f;
    center.y = float(grid_y) / 128.f;
    support_42fef0(0);
}
void TurnState::support_42ffe0(float t) {
    auto &dst = heading.value;
    float value = t;
    if (value > pi) {
        int i = 0;
        do {
            value -= pi * 2.f;
            if (i++ > 32)
                break;
        } while (value > pi);
    } else if (value < -pi) {
        int i = 0;
        do {
            value += pi * 2.f;
            if (i++ > 32)
                break;
        } while (value < -pi);
    }
    dst = value;
}
Angle Angle::support_4073d0(float right) const {
    float left = value;
    float d;
    if (left - right > pi)
        d = left - (right + pi * 2.f);
    else if (right - left > pi)
        d = left - (right - pi * 2.f);
    else
        d = left - right;
    return Angle(d);
}
extern "C" __declspec(dllexport) void reset_avatar(AvatarMotion *p, const Vec *pos) {
    p->support_42ff80(pos->x, pos->y);
}
extern "C" __declspec(dllexport) void measure_turn(TurnState *p, const Angle *current, float target,
                                                   Angle *out) {
    p->support_42ffe0(current->value);
    *out = current->support_4073d0(target);
}

void AvatarMotion::support_412b30() {
    flags |= 2u;
    for (int i = 0; i < 10; ++i) {
        animation->support_4cb830(a[i].first, 3);
        animation->support_4cb830(a[i].second, 3);
    }
    for (int i = 0; i < 12; ++i) {
        animation->support_4cb830(b[i].first, 3);
        animation->support_4cb830(b[i].second, 3);
    }
    age = 0;
}
