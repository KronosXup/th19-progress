void EventRow::support_515200() {
    auto notify = [](Handle value, int code) { animation->support_4cb7a0(value, code); };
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
        scene->rows[owner].support_515200();
}
void Profile::support_537b90(int) {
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



extern "C" const int prices_mamizou[4] = {80, 70, 70, 60};
class EXMamizouInf : public EXOwner {
public:
    EXMamizouInf() {}
    Handle primary{},secondary{};
    FieldWidth width;
    int group=10, boost=0, mode=0;
    unsigned generated=0;int state=100;
    FlightClock remaining;
    int initialize(int n)override{
       EXOwner::initialize(n);left_id=0;right_id=1;
       std::array<int,4> values={32,32,32,32};
       ExtraAttackInf *meter=context->role_meter;meter->configure_count(values[score.level_value()],240);return 0;
    }
    int set_target(const Vec *p)override {start_attack_clock(age);origin=*p;group=10;return 0;}
    int begin_spell()override;
    bool special() const override{return remaining.current>0;}
    int generate(ExSpawnArgs *)override;
    int retire_children()override{for(auto *n=children.first();n;n=children.next())n->object->retire();return 0;}
    __declspec(dllexport) int advance_wave()override;
};
static_assert(sizeof(EXMamizouInf)==0x134 && __builtin_offsetof(EXMamizouInf,generated)==0x118);
int EXMamizouInf::advance_wave() {
    while (consume_wave(context->role_meter, prices_mamizou)) {
        ExSpawnArgs params;
        params.prepare_choice();
        params.side = side;
        params.source = context->role_meter->position;
        switch (rng1.choose<3>()) {
        case 0:
            params.destination.x = (rng1.choose<2>() == 0 ? -296.f : 296.f) / 2.f;
            params.destination.y = drop_sides[1 - side].player->position.y - unit_vertical(rng1) * 128.f;
            params.mark = 0;
            break;
        case 1:
            params.destination.x = (rng1.choose<2>() == 0 ? -296.f : 296.f) / 2.f;
            params.destination.y = unit_vertical(rng1) * 128.f + 128.f;
            params.mark = 1;
            break;
        case 2:
            params.destination.x = (296.f / 2.f) * unit_vertical(rng1);
            params.destination.y = 0.f;
            params.mark = 2;
            break;
        }
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (age.current < 50)
            static_cast<ShootingPlayer *>(context->player)->shots.support_54f990(age.current, 0, group);
        age++;
        if (age.current > 60) {
            Clock &timer = age;
            timer.assign(-1);
        }
    }
    support_50d640();
    return 0;
}

int EXMamizouInf::begin_spell() {
    const int active = context->profile->active_count();
    if (active >= context->profile->active_limit())
        return 1;
    context->profile->support_537b90(1);
    Handle value;
    auto *player = context->player;
    auto *bank = player->bank;
    bank->support_4cb960(&value, bank->number, 9, &player->position, 0.f, -1, 0, nullptr);
    primary = value;
    context->view->erase_at(&context->player->position, 40.f, 0, 99999, 0);
    context->lasers->support_530c60(&context->player->position, 40.f, 0, 1);
    unsigned token = context->actors->circle_id(&context->player->position, 40.f, 0.f, 1, 20);
    drop_sides[(token & 0xf0000) != 0].actors->lookup(token)->flags |= 0x10;
    return 0;
}
