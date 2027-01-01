// The numeric coefficient and the score use the same global block.
// Reading a bounded value also writes it back.
float MatchScore::f_42fb80() {
    if (level_value() == 0)
        return .5f;
    if (level_value() == 1)
        return 1.f;
    if (level_value() == 2)
        return 1.2f;
    return 1.5f;
}
struct TargetCounter {
    u8 before[0x1c];
    int value;
    u8 to_point[0x1d4 - 0x20];
    Vec point;
    __declspec(dllexport) inline void f_50dd00(int amount, const Vec *at) {
        value = int(unsigned(value) + unsigned(amount));
        point = *at;
    }
};
struct AwardGauge {
    u8 before[0x50];
    int big, small;
    Vec point;
    int side;
    Side *owner;
    __forceinline void notify(int bonus) {
        if (score.mode_value() == 0 && !side)
            sides[1].meter->f_40b500(bonus);
    }
    __declspec(dllexport) void f_548bc0(int n, const Vec *at);
    __declspec(dllexport) void f_548c60(int n, const Vec *at);
    __declspec(dllexport) void f_548d00(int n, const Vec *at);
};
struct Power {
    u8 other[0x18];
    int value, extra, step;
    __declspec(dllexport) int f_42fc70() {
        const int numerator = value = bounds::clamp(value, 0, 400);
        const int denominator = step = bounds::clamp(step, 100, 400);
        return numerator / denominator;
    }
};
static_assert(__builtin_offsetof(MatchScore, level) == 0x190 &&
              __builtin_offsetof(MatchScore, maximum) == 0x1a8 &&
              __builtin_offsetof(Side, target) == 0x38 && __builtin_offsetof(AwardGauge, owner) == 0x68);

extern "C" __declspec(dllexport) void scale_points(MatchScore *m, int *out, int value) {
    *out = int(m->f_42fb80() * float(value));
}

void AwardGauge::f_548bc0(int n, const Vec *at) {
    big = int(unsigned(big) + unsigned(int(score.f_42fb80() * float(n))));
    if (big > 1400)
        big = 1400;
    point = *at;
    notify(1);
}
void AwardGauge::f_548c60(int n, const Vec *at) {
    small = int(unsigned(small) + unsigned(int(score.f_42fb80() * float(n))));
    if (small > 700)
        small = 700;
    point = *at;
    notify(5);
}
void AwardGauge::f_548d00(int n, const Vec *at) {
    int rate = score.bonus_value();
    int value = int(unsigned(int(score.f_42fb80() * float(n))) +
                    2u * unsigned((int(unsigned(rate) * unsigned(n)) / 100)));
    auto *account = owner->target;
    account->f_50dd00(value, at);
    notify(10);
}