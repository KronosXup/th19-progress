struct SideEffect288 : SideAttack {
    __declspec(dllexport) int support_4259e0(int which);
    __declspec(dllexport) SideAttack *support_426fc0(unsigned f);
    FloatLine scale;
    float current;
    Angle direction;
    Handle follow[2];
    Vec trail[2];
};
static_assert(sizeof(SideEffect288) == 288);
struct SideEffect308 : SideAttack {
    __declspec(dllexport) int support_53fe30(int which);
    __declspec(dllexport) SideAttack *support_41aa60(unsigned f);
    FloatLine scale, second;
    float current;
    int extra;
    Angle heading;
};
static_assert(sizeof(SideEffect308) == 308);
struct SideEffect300 : SideAttack {
    __declspec(dllexport) int support_41b5c0(int which);
    __declspec(dllexport) int support_540f00(int which);
    __declspec(dllexport) int support_53c7d0(int which);
    __declspec(dllexport) SideAttack *support_417060(unsigned f);
    FloatLine scale;
    FloatLine second;
    float current;
    __declspec(dllexport) int support_417f10(int which);
};
static_assert(sizeof(SideEffect300) == 300);
struct SideEffect252 : SideAttack {
    __declspec(dllexport) int support_53dc50(int which);
    __declspec(dllexport) SideAttack *support_417e70(unsigned f);
    FloatLine scale;
    float current;
    __declspec(dllexport) int support_418e60(int which);
    __declspec(dllexport) int support_41bf70(int which);
    __declspec(dllexport) int support_41d650(int which);
};
static_assert(sizeof(SideEffect252) == 252);
struct SideEffect296 : SideAttack {
    __declspec(dllexport) SideAttack *support_420be0(unsigned f);
    __declspec(dllexport) int support_41f3e0();
    FloatLine scale;
    float current;
    Handle follow[2];
    Vec trail[3];
    __declspec(dllexport) int support_41ed00(int which);
};
static_assert(sizeof(SideEffect296) == 296);
struct SideEffect256 : SideAttack {
    __declspec(dllexport) SideAttack *support_422880(unsigned f);
    FloatLine scale;
    float current;
    Angle direction;
    __declspec(dllexport) int support_420c80(int which);
    __declspec(dllexport) int support_4244f0(int which);
};
static_assert(sizeof(SideEffect256) == 256);
struct SideEffect312 : SideAttack {
    __declspec(dllexport) SideAttack *support_4244c0(unsigned f);
    FloatLine scale;
    FloatLine second;
    float current;
    Angle direction;
    int extra, spare_amount;
    __declspec(dllexport) int support_4228b0(int which);
    __declspec(dllexport) int support_42cf70(int which);
};
static_assert(sizeof(SideEffect312) == 312);
struct SideEffect260 : SideAttack {
    __declspec(dllexport) SideAttack *support_428d30(unsigned f);
    FloatLine scale;
    float current;
    Angle direction;
    int extra;
    __declspec(dllexport) int support_427020(int which);
    __declspec(dllexport) int support_42a910(int which);
    __declspec(dllexport) int support_42bd50(int which);
};
static_assert(sizeof(SideEffect260) == 260);
struct SideEffect292 : SideAttack {
    __declspec(dllexport) SideAttack *support_42a8e0(unsigned f);
    __declspec(dllexport) int support_4298c0();
    FloatLine scale;
    float current;
    Angle direction;
    int extra;
    Handle follow[2];
    Vec trail[2];
    __declspec(dllexport) int support_428d60(int which);
};
static_assert(sizeof(SideEffect292) == 292);

int SideEffect300::support_417f10(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 20, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {17, -1});
    main_effect = h;
    set_amount(120, 320, 0);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 224.f + 128.f;
        start_span(scale, duration(), 1.f, v);
        assign_time(scale.time, 0);
    }
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 32.f + 16.f;
        start_span(second, duration(), 1.f, v);
        assign_time(second.time, 0);
    }
    motion.set(player_position());
    return 0;
}
int SideEffect252::support_418e60(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 16, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {13, -1});
    main_effect = h;
    set_amount(120, 300, 0);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 64.f + 32.f;
        start_span(scale, duration(), 1.f, v);
        assign_time(scale.time, 0);
    }
    motion.set(player_position());
    return 0;
}
int SideEffect252::support_41bf70(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 17, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {14, -1});
    main_effect = h;
    set_amount(220, 320, 0);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 64.f + 64.f;
        start_span(scale, 20, 1.f, v);
        assign_time(scale.time, 0);
    }
    motion.set(player_position());
    const float &x = *reinterpret_cast<const float *>(side->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -pi / 2.f - (pi / 180.f) * 6.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 6.f - pi / 2.f;
    else
        theta = -pi / 2.f;
    motion.heading.value = wrap(theta);
    motion.speed = 1.f;
    return 0;
}
int SideEffect252::support_41d650(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 13, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {9, -1});
    main_effect = h;
    set_amount(200, 370, 0);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 40.f + 64.f;
        start_span(scale, 20, 1.f, v);
        assign_time(scale.time, 0);
    }
    motion.set(player_position());
    // The angle has to be visible before rotation is enabled. A final-state
    // comparison alone misses a reversed publication of these two members.
    static_cast<volatile float &>(motion.heading.value) = wrap(-pi / 2.f);
    static_cast<volatile unsigned &>(motion.flags) |= 16;
    motion.increment = (pi / 180.f) * 5.f;
    return 0;
}
int SideEffect296::support_41ed00(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 14, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {11, -1});
    main_effect = h;
    follow[0].dispose();
    create_at_layer(bank(), &h, bank()->number, {11, -1});
    follow[0] = h;
    follow[1].dispose();
    create_at_layer(bank(), &h, bank()->number, {11, -1});
    follow[1] = h;
    set_amount(180, 400, 0);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 32.f + 48.f;
        start_span(scale, duration(), 24.f, v);
        assign_time(scale.time, 0);
    }
    motion.set(player_position());
    motion.heading.value = wrap(-pi / 2.f);
    return 0;
}
int SideEffect256::support_420c80(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 17, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {14, -1});
    main_effect = h;
    set_amount(140, 280, 0);
    // Publish the starting heading before loading the owner profile.
    {
        float v = wrap(-pi / 2.f);
        static_cast<volatile float &>(direction.value) = v;
    }
    {
        Profile *p = static_cast<DropSide *const volatile &>(side)->profile;
        int count = p->level();
        float v = float(count) / 2500.f * 16.f + 160.f;
        start_span(scale, duration(), 24.f, v);
        assign_time(scale.time, 0);
    }
    motion.set(player_position());
    motion.heading.value = wrap(direction.value);
    return 0;
}
int SideEffect312::support_4228b0(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 18, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {15, -1});
    main_effect = h;
    set_amount(160, 280, 0);
    const float &x = *reinterpret_cast<const float *>(side->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 48.f + 144.f;
        start_span(scale, duration(), 24.f, v);
        assign_time(scale.time, 0);
    }
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 16.f + 48.f;
        start_span(second, duration(), 24.f, v);
        assign_time(second.time, 0);
    }
    motion.set(player_position());
    motion.heading.value = wrap(direction.value);
    return 0;
}
int SideEffect256::support_4244f0(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 19, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {16, -1});
    main_effect = h;
    set_amount(90, 220, 0);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 48.f + 400.f;
        start_span(scale, duration(), 24.f, v);
        assign_time(scale.time, 0);
    }
    motion.set(player_position());
    return 0;
}
int SideEffect260::support_427020(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 14, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {11, -1});
    main_effect = h;
    set_amount(180, 330, 0);
    const float &x = *reinterpret_cast<const float *>(side->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 48.f + 320.f;
        start_span(scale, duration(), 24.f, v);
        assign_time(scale.time, 0);
    }
    motion.set(player_position());
    motion.heading.value = wrap(direction.value);
    return 0;
}
int SideEffect292::support_428d60(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 15, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {12, -1});
    main_effect = h;
    follow[0].dispose();
    create_at_layer(bank(), &h, bank()->number, {12, -1});
    follow[0] = h;
    follow[1].dispose();
    create_at_layer(bank(), &h, bank()->number, {12, -1});
    follow[1] = h;
    set_amount(120, 340, 0);
    const float &x = *reinterpret_cast<const float *>(side->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 48.f + 128.f;
        start_span(scale, duration(), 24.f, v);
        assign_time(scale.time, 0);
    }
    motion.set(player_position());
    motion.heading.value = wrap(direction.value);
    return 0;
}
int SideEffect260::support_42a910(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 14, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {11, -1});
    main_effect = h;
    set_amount(180, 320, 0);
    const float &x = *reinterpret_cast<const float *>(side->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 48.f + 144.f;
        start_span(scale, duration(), 24.f, v);
        assign_time(scale.time, 0);
    }
    motion.set(player_position());
    motion.heading.value = wrap(direction.value);
    return 0;
}
int SideEffect260::support_42bd50(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 16, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {13, -1});
    main_effect = h;
    set_amount(260, 400, 0);
    const float &x = *reinterpret_cast<const float *>(side->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 256.f + 192.f;
        start_span(scale, duration(), 24.f, v);
        assign_time(scale.time, 0);
    }
    motion.set(player_position());
    motion.heading.value = wrap(direction.value);
    return 0;
}
int SideEffect312::support_42cf70(int which) {
    bind(which);
    notice.enqueue(49, 0);
    Handle h;
    bank()->support_4cb960(&h, bank()->number, 15, &motion.pos, 0.f, -1, 0, nullptr);
    emission = h;
    main_effect.dispose();
    create_at_layer(bank(), &h, bank()->number, {12, -1});
    main_effect = h;
    set_amount(120, 180, 0);
    const float &x = *reinterpret_cast<const float *>(side->player + 0x20f4);
    float theta;
    if (x < -.1f)
        theta = -(pi / 180.f) * 7.f;
    else if (x > .1f)
        theta = (pi / 180.f) * 7.f;
    else
        theta = 0.f;
    direction.value = wrap(theta);
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 256.f + 192.f;
        start_span(scale, duration(), 24.f, v);
        assign_time(scale.time, 0);
    }
    {
        int count = side->profile->level();
        float v = float(count) / 2500.f * 128.f + 96.f;
        start_span(second, duration(), 24.f, v);
        assign_time(second.time, 0);
    }
    motion.set(player_position());
    motion.heading.value = wrap(direction.value);
    return 0;
}

SideAttack *SideEffect300::support_417060(unsigned f) { return release_attack(this, f); }
SideAttack *SideEffect252::support_417e70(unsigned f) { return release_attack(this, f); }
SideAttack *SideEffect308::support_41aa60(unsigned f) { return release_attack(this, f); }
SideAttack *SideEffect296::support_420be0(unsigned f) { return release_attack(this, f); }
int SideEffect296::support_41f3e0() {
    animation->support_4cb830(emission, 1);
    animation->support_4cb830(main_effect, 1);
    animation->support_4cb830(follow[0], 1);
    animation->support_4cb830(follow[1], 1);
    (this->*ops->destroy)(0);
    return_storage(this);
    return 0;
}
SideAttack *SideEffect256::support_422880(unsigned f) { return release_attack(this, f); }
SideAttack *SideEffect312::support_4244c0(unsigned f) { return release_attack(this, f); }
SideAttack *SideEffect288::support_426fc0(unsigned f) { return release_attack(this, f); }
SideAttack *SideEffect260::support_428d30(unsigned f) { return release_attack(this, f); }
SideAttack *SideEffect292::support_42a8e0(unsigned f) { return release_attack(this, f); }
int SideEffect292::support_4298c0() {
    animation->support_4cb830(emission, 1);
    animation->support_4cb830(main_effect, 1);
    animation->support_4cb830(follow[0], 1);
    animation->support_4cb830(follow[1], 1);
    (this->*ops->destroy)(0);
    return_storage(this);
    return 0;
}

extern "C" __declspec(dllexport) const AttackOperations event_417f10 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect300::support_417060),
    static_cast<int (SideAttack::*)(int)>(&SideEffect300::support_417f10),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_418e60 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect252::support_417e70),
    static_cast<int (SideAttack::*)(int)>(&SideEffect252::support_418e60),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_41bf70 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect252::support_417e70),
    static_cast<int (SideAttack::*)(int)>(&SideEffect252::support_41bf70),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_41d650 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect252::support_417e70),
    static_cast<int (SideAttack::*)(int)>(&SideEffect252::support_41d650),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_41ed00 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect296::support_420be0),
    static_cast<int (SideAttack::*)(int)>(&SideEffect296::support_41ed00),
    nullptr,
    nullptr,
    static_cast<int (SideAttack::*)()>(&SideEffect296::support_41f3e0),
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_420c80 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect256::support_422880),
    static_cast<int (SideAttack::*)(int)>(&SideEffect256::support_420c80),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_4244f0 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect256::support_422880),
    static_cast<int (SideAttack::*)(int)>(&SideEffect256::support_4244f0),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_4228b0 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect312::support_4244c0),
    static_cast<int (SideAttack::*)(int)>(&SideEffect312::support_4228b0),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_42cf70 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect312::support_4244c0),
    static_cast<int (SideAttack::*)(int)>(&SideEffect312::support_42cf70),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_427020 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect260::support_428d30),
    static_cast<int (SideAttack::*)(int)>(&SideEffect260::support_427020),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_42a910 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect260::support_428d30),
    static_cast<int (SideAttack::*)(int)>(&SideEffect260::support_42a910),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_42bd50 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect260::support_428d30),
    static_cast<int (SideAttack::*)(int)>(&SideEffect260::support_42bd50),
    nullptr,
    nullptr,
    &SideAttack::retire,
    &SideAttack::stop,
    nullptr};
extern "C" __declspec(dllexport) const AttackOperations event_428d60 = {
    static_cast<SideAttack *(SideAttack::*)(unsigned)>(&SideEffect292::support_42a8e0),
    static_cast<int (SideAttack::*)(int)>(&SideEffect292::support_428d60),
    nullptr,
    nullptr,
    static_cast<int (SideAttack::*)()>(&SideEffect292::support_4298c0),
    &SideAttack::stop,
    nullptr};
