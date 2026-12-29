void EventRow::f_515200() {
    auto notify = [](Handle value, int code) { animation->f_4cb7a0(value, code); };
    int i = 0;
    for (i = 0; i < side->profile->active_count(); ++i) {
        notify(entries[i], 20);
        notify(entries[i], 2);
    }
    if (drop_sides[side_index].control && drop_sides[side_index].control->active == 1 && i < 7) {
        notify(entries[i], 7);
        ++i;
    }
    if (side->profile->pending_count() > 0 && i < 7) {
        notify(entries[i], 2);
        notify(entries[i], 17 + side->profile->pending_count());
        ++i;
    }
    for (; i < 7; ++i)
        notify(entries[i], 3);
}

static_assert(__builtin_offsetof(Profile, owner) == 0xc0 && __builtin_offsetof(Profile, limit) == 0x74);
inline void Profile::redraw() {
    if (scene)
        scene->rows[owner].f_515200();
}
void Profile::f_537820(int value) {
    active = value;
    if (active < 0)
        active = 0;
    if (active > active_limit())
        active = active_limit();
    redraw();
}
void Profile::f_537af0() {
    --active;
    if (active < 0)
        active = 0;
    if (active > active_limit())
        active = active_limit();
    redraw();
}
void Profile::f_537b90(int) {
    if (active >= active_limit()) {
        pending = 0;
        return;
    }
    notice.enqueue(46, 0);
    if (++pending >= 3) {
        pending = 0;
        gain(1, 1);
    }
    redraw();
}
void Profile::gain(int amount, int notify) {
    active += amount;
    if (active >= active_limit())
        pending = 0;
    if (active > active_limit())
        active = active_limit();
    else if (notify)
        notice.enqueue(46, 0);
    redraw();
}

static_assert(__builtin_offsetof(Profile, active) == 0x68 && __builtin_offsetof(Profile, pending) == 0x6c);
static_assert(__builtin_offsetof(DropSide, control) == 0x1c && __builtin_offsetof(Scene, table) == 0x314);
static_assert(__builtin_offsetof(BombPilot, fixed_x) == 0xc18 && __builtin_offsetof(Profile, power) == 0x18);
extern "C" const char skill_attack[] = "SkillAttack";
extern "C" ActorPlayer *power_request;
void ActorPlayer::refresh_power(int) { power_request = this; }

int EXOwner::f_417650(int which) {
    set_pool_clock(lifetime, 0);
    side = which;
    context = &drop_sides[which];
    set_pool_clock(age, -1);
    timer = -1;
    return 0;
}
struct MarisaEX : EXOwner {
    int state;
    __declspec(dllexport) int f_417ad0(int which) {
        f_417650(which);
        left_id = 0;
        right_id = 1;
        state = 0;
        return 0;
    }
};
struct RanEX : EXOwner {
    u8 before_duration[0xec - 0xd4];
    Clock duration;
    __declspec(dllexport) int f_419ae0();
};
int RanEX::f_419ae0() {
    if (duration.current > 0)
        return 1;
    origin = context->player->position;
    auto *p = static_cast<BombPilot *>(context->player);
    p->fixed_x = int(origin.x * 128.f);
    p->fixed_y = int(origin.y * 128.f);
    context->profile->power = 400;
    context->player->refresh_power(0);
    notice.enqueue(13, int((side == 0 ? -100.f : 100.f) * 1000.f / 192.f));
    set_pool_clock(duration, 600);
    return 0;
}
struct MamizouEX : EXOwner {
    Handle handle;
    __declspec(dllexport) int f_420380();
};
int MamizouEX::f_420380() {
    const int active = context->profile->active_count();
    if (active >= context->profile->active_limit())
        return 1;
    context->profile->f_537b90(1);
    Handle value;
    auto *player = context->player;
    auto *bank = player->bank;
    bank->f_4cb960(&value, bank->number, 9, &player->position, 0.f, -1, 0, nullptr);
    handle = value;
    context->view->erase_at(&context->player->position, 40.f, 0, 99999, 0);
    context->lasers->f_530c60(&context->player->position, 40.f, 0, 1);
    unsigned token = context->actors->circle_id(&context->player->position, 40.f, 0.f, 1, 20);
    drop_sides[(token & 0xf0000) != 0].actors->lookup(token)->flags |= 0x10;
    return 0;
}
struct SkillEX : EXOwner {
    Handle handle;
    int delay, active;
    __declspec(dllexport) int f_42b6b0();
};
int SkillEX::f_42b6b0() {
    if (!active) {
        active = 1;
        AttackSpec request;
        request.reset_request();
        request.amount = 4000;
        request.u = 0;
        animation->pool = 1 - side;
        request.v = 0;
        request.flags = 0;
        drop_sides[1 - side].focus_gate->post(skill_attack, &request);
        reset_clock(age);
        delay = 10;
        Handle h;
        auto *bank = context->player->bank;
        bank->f_4cb960(&h, bank->number, 9, &center, 0.f, -1, 0, nullptr);
        handle = h;
        return 0;
    }
    return -1;
}
