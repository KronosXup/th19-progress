int SideEffect300::support_53c7d0(int which) {
    side_index = which;
    side = &drop_sides[which];
    motion.set(player_position());
    notice.enqueue(49, 0);
    side->status->expire();
    ++side->focus_gate->enemy_count;
    Handle id;
    bank()->support_4cb960(&id, bank()->number, 19, &motion.pos, 0.f, -1, 0, nullptr);
    emission = id;
    main_effect.dispose();
    create_at_layer(bank(), &id, bank()->number, {16, -1});
    main_effect = id;
    set_amount(120, 250, 0);
    int &rate = side->profile->multiplier;
    rate = bounds::clamp(rate, 0, 200);
    amount = amount * rate / 100;
    {
        auto &line = scale;
        line.frames = amount;
        line.method = 4;
        line.first = 1.f;
        int level = side->profile->level();
        line.last = float(level) * 224.f / 4000.f + 128.f;
        assign_time(line.time, 0);
    }
    motion.set(player_position());
    {
        auto &line = second;
        line.frames = amount;
        line.method = 4;
        line.first = 1.f;
        int level = side->profile->level();
        line.last = float(level) * 32.f / 4000.f + 16.f;
        assign_time(line.time, 0);
    }
    assign_time(age, 0);
    return 0;
}
int SideEffect252::support_53dc50(int which) {
    side_index = which;
    side = &drop_sides[which];
    motion.set(player_position());
    motion.pos.y = 0.f;
    notice.enqueue(49, 0);
    side->status->expire();
    ++side->focus_gate->enemy_count;
    Handle id;
    bank()->support_4cb960(&id, bank()->number, 23, &motion.pos, 0.f, -1, 0, nullptr);
    emission = id;
    main_effect.dispose();
    create_at_layer(bank(), &id, bank()->number, {18, -1});
    main_effect = id;
    set_amount(180, 350, 0);
    int &rate = side->profile->multiplier;
    rate = bounds::clamp(rate, 0, 200);
    amount = amount * rate / 100;
    {
        auto &line = scale;
        line.frames = amount;
        line.method = 4;
        line.first = 1.f;
        int level = side->profile->level();
        line.last = float(level) * 64.f / 4000.f + 16.f;
        assign_time(line.time, 0);
    }
    assign_time(age, 0);
    return 0;
}
int SideEffect308::support_53fe30(int which) {
    side_index = which;
    side = &drop_sides[which];
    motion.set(player_position());
    notice.enqueue(49, 0);
    side->status->expire();
    ++side->focus_gate->enemy_count;
    Handle id;
    bank()->support_4cb960(&id, bank()->number, 15, &motion.pos, 0.f, -1, 0, nullptr);
    emission = id;
    main_effect.dispose();
    create_at_layer(bank(), &id, bank()->number, {12, -1});
    main_effect = id;
    set_amount(120, 300, 0);
    heading.value = -pi / 2.f;
    int &rate = side->profile->multiplier;
    rate = bounds::clamp(rate, 0, 200);
    amount = amount * rate / 100;
    {
        auto &line = scale;
        line.frames = amount;
        line.method = 1;
        line.first = 1.f;
        int level = side->profile->level();
        int bonus = ::strength(side->profile);
        line.last = float(bonus) * (float(level) * 100.f / 4000.f + 128.f) / 100.f;
        assign_time(line.time, 0);
    }
    {
        auto &line = second;
        line.frames = amount;
        line.method = 1;
        line.first = 1.f;
        int level = side->profile->level();
        int bonus = ::strength(side->profile);
        line.last = float(bonus) * (float(level) * 400.f / 4000.f + 128.f) / 100.f;
        assign_time(line.time, 0);
    }
    // The frame and fractional component precede the previous-frame marker.
    if (!(age.flags & 1)) {
        age.current = 0;
        age.fraction = 0.f;
        age.slot = 0;
        age.flags |= 1;
    }
    static_cast<volatile int &>(age.current) = 0;
    static_cast<volatile float &>(age.fraction) = 0.f;
    static_cast<volatile int &>(age.previous) = -1;
    return 0;
}
int SideEffect300::support_540f00(int which) {
    side_index = which;
    side = &drop_sides[which];
    motion.set(player_position());
    notice.enqueue(49, 0);
    side->status->expire();
    ++side->focus_gate->enemy_count;
    Handle id;
    bank()->support_4cb960(&id, bank()->number, 14, &motion.pos, 0.f, -1, 0, nullptr);
    emission = id;
    main_effect.dispose();
    create_at_layer(bank(), &id, bank()->number, {11, -1});
    main_effect = id;
    set_amount(200, 370, 0);
    int &rate = side->profile->multiplier;
    rate = bounds::clamp(rate, 0, 200);
    amount = amount * rate / 100;
    {
        auto &line = scale;
        line.frames = amount;
        line.method = 4;
        line.first = 1.f;
        int level = side->profile->level();
        line.last = float(level) * 80.f / 4000.f + 80.f;
        assign_time(line.time, 0);
    }
    motion.set(player_position());
    {
        auto &line = second;
        line.frames = amount;
        line.method = 4;
        line.first = 1.f;
        int level = side->profile->level();
        line.last = float(level) * 16.f / 4000.f + 16.f;
        assign_time(line.time, 0);
    }
    assign_time(age, 0);
    return 0;
}
int SideEffect300::support_41b5c0(int which) {
    side_index = which;
    side = &drop_sides[which];
    motion.set(player_position());
    motion.pos.y -= 160.f;
    notice.enqueue(49, 0);
    side->status->expire();
    ++side->focus_gate->enemy_count;
    Handle id;
    bank()->support_4cb960(&id, bank()->number, 15, &motion.pos, 0.f, -1, 0, nullptr);
    emission = id;
    main_effect.dispose();
    create_at_layer(bank(), &id, bank()->number, {12, -1});
    main_effect = id;
    set_amount(120, 300, 0);
    int &rate = side->profile->multiplier;
    rate = bounds::clamp(rate, 0, 200);
    amount = amount * rate / 100;
    {
        auto &line = scale;
        line.frames = amount;
        line.method = 4;
        line.first = 1.f;
        int level = side->profile->level();
        line.last = float(level) * 80.f / 4000.f + 80.f;
        assign_time(line.time, 0);
    }
    {
        auto &line = second;
        line.frames = amount;
        line.method = 4;
        line.first = 1.f;
        int level = side->profile->level();
        line.last = float(level) * 16.f / 4000.f + 16.f;
        assign_time(line.time, 0);
    }
    assign_time(age, 0);
    return 0;
}
int SideEffect288::support_4259e0(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle id;
    bank()->support_4cb960(&id, bank()->number, 15, &motion.pos, 0.f, -1, 0, nullptr);
    emission = id;
    main_effect.dispose();
    create_at_layer(bank(), &id, bank()->number, {12, -1});
    main_effect = id;
    for (Handle &handle : follow) {
        if (auto *previous = animation->lookup(handle)) {
            previous->state = 1;
            for (Link *child = previous->children().edges.next; child; child = child->edges.next)
                animation->flag_tree(child->object);
        }
        handle = Handle{};
        Handle next;
        create_at_layer(bank(), &next, bank()->number, {12, -1});
        handle = next;
    }
    set_amount(240, 480, 0);
    int count = side->profile->level();
    float limit = float(count) / 2500.f * 48.f + 96.f;
    start_span(scale, duration(), 24.f, limit);
    assign_time(scale.time, 0);
    motion.set(player_position());
    motion.speed = 0.f;
    assign_time(age, 0);
    return 0;
}
extern "C" __declspec(dllexport) const AttackOperations event_53c7d0 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect300::support_417060),
    static_cast<int (SideAttack::*)(int)>(&SideEffect300::support_53c7d0),
    nullptr,
    nullptr,
    nullptr,
    nullptr,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_53dc50 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect252::support_417e70),
    static_cast<int (SideAttack::*)(int)>(&SideEffect252::support_53dc50),
    nullptr,
    nullptr,
    nullptr,
    nullptr,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_53fe30 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect308::support_41aa60),
    static_cast<int (SideAttack::*)(int)>(&SideEffect308::support_53fe30),
    nullptr,
    nullptr,
    nullptr,
    nullptr,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_540f00 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect300::support_417060),
    static_cast<int (SideAttack::*)(int)>(&SideEffect300::support_540f00),
    nullptr,
    nullptr,
    nullptr,
    nullptr,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_41b5c0 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect300::support_417060),
    static_cast<int (SideAttack::*)(int)>(&SideEffect300::support_41b5c0),
    nullptr,
    nullptr,
    nullptr,
    nullptr,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_4259e0 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect288::support_426fc0),
    static_cast<int (SideAttack::*)(int)>(&SideEffect288::support_4259e0),
    nullptr,
    nullptr,
    nullptr,
    nullptr,
    nullptr};
