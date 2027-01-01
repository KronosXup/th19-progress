
void TriggerRow::f_5141c0() {
    int i = 0;
    for (; i < owner->profile->current_lives(); ++i)
        lives[i].f_4cb500(2);
    for (; i < owner->profile->limit_lives(); ++i)
        lives[i].f_4cb500(3);
    if (owner->profile->current_lives() == 1)
        lives[0].f_4cb500(7);
}
int Profile::support_537750(int) {
    if (lives >= limit_lives())
        life_flag = 0;
    lives = int(unsigned(lives)-1);
    if (lives > limit_lives()) {
        lives = limit_lives();
        life_flag = 0;
    }
    if (scene)
        scene->trigger[side].f_5141c0();
    return 1;
}
void TriggerRow::f_515200() {
    int i = 0;
    for (; i < owner->profile->used_slots(); ++i) {
        entries[i].f_4cb500(20);
        entries[i].f_4cb500(2);
    }
    if (drop_sides[index].control && drop_sides[index].control->active == 1 && i < 7) {
        entries[i].f_4cb500(7);
        ++i;
    }
    if (owner->profile->pending_slots() > 0 && i < 7) {
        entries[i].f_4cb500(2);
        entries[i].f_4cb500(17 + owner->profile->pending_slots());
        ++i;
    }
    for (; i < 7; ++i)
        entries[i].f_4cb500(3);
}
static_assert(__builtin_offsetof(DropSide,profile)==0x2c && __builtin_offsetof(TriggerRow,owner)==0x68);
static_assert(__builtin_offsetof(Profile,lives)==0x54 && __builtin_offsetof(Profile,side)==0xc0);

void TriggerRow::f_5142f0() {
    for (int i=0; i < owner->profile->limit_lives(); ++i)
        animation->f_4cb7a0(lives[i], 4);
    for (int i=0; i<7; ++i)
        animation->f_4cb7a0(entries[i], 4);

    if (!entries[10].v) {
        float x = 296.f / 2.f;
        if (!index)
            x += 16.f;
        else
            x += 328.f;
        Vec origin{x, 16.f, 0.f};
        for (int i=0; i<2; ++i) {
            auto *bank = secondary_resources->defaultBank;
            Handle h;
            bank->support_4cb960(&h, bank->number, 2+i, nullptr, 0.f, -1, 0, nullptr);
            Manager *pool = animation;
            entries[10+i] = h;
            auto *obj = pool->lookup(h);
            if (!obj)
                entries[10+i].v = 0;
            auto &shown = obj->visible;
            auto &head = obj->children;
            shown = 0;
            for (auto *p = head.edges.next; p; p = p->edges.next)
                p->object->hide_recursive();
            obj->viewport = 0;
            obj->world = origin;
        }
    }
    f_5141c0();
    f_515200();

    for (int i=0; i < drop_sides[index].profile->stock_count(); ++i) {
        float x;
        if (!index)
            x = 320.f - 304.f + float(i*16);
        else
            x = 320.f + 304.f - float(i*16);
        Vec where{x*2.f, 8.f*2.f, 0.f*2.f};
        Handle h;
        auto *bank = scene->effects;
        bank->support_4cb960(&h, bank->number, 18, &where, 0.f, -1, 0, nullptr);
        entries[7+i] = h;
    }
    entries[13].v = 0;
}

// Portion of the loss action up to the life debit. The same queue and profile
// also receive the adjacent numeric event notifications.
void Player::apply_life_loss() {
    if (owner->charge)
        owner->charge->remaining -= 20;
    auto *queue = owner->queue;
    const int i = queue->reserve_index();
    if (i != -1 && i < 1024) {
        auto *bank = queue->banks[0];
        Handle h;
        bank->support_4cb960(&h, bank->number, 21, &position, 0.f, -1, 0, nullptr);
        queue->live[i] = h;
    }
    owner->counter->support_537750(0);
}
void Profile::support_537820(int value) {
    active = value;
    if (active < 0)
        active = 0;
    if (active > active_limit())
        active = active_limit();
    if (scene)
        scene->trigger[side].f_515200();
}
void Profile::support_537af0() {
    active = int(unsigned(active)-1);
    if (active < 0)
        active = 0;
    if (active > active_limit())
        active = active_limit();
    if (scene)
        scene->trigger[side].f_515200();
}

void DropMeter::f_537aa0(int value, int times) {
    int index = record_count;
    for (int i=0; i<times; ++i) {
        records[index++] = value;
        if (index >= 256) break;
    }
    record_count = index;
}
static_assert(__builtin_offsetof(DropMeter, records)==0x1b4 && __builtin_offsetof(DropMeter, record_count)==0x9b4);
