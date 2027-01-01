#include <array>
#include <algorithm>
inline float spread_x(Rng &r, float width) {
    float value = float(r.next());
    return (value / (float(r.range) / 2.f - 1.f) - 1.f) * width;
}
inline float spread_y(Rng &r, float height) {
    float value = float(r.next());
    return value / (float(r.range) - 1.f) * height;
}
static_assert(sizeof(RegionRecipe) == 0x78 && __builtin_offsetof(ExtraAttackInf, position) == 0x1d4);
class EXPL15Inf : public EXOwner {
public:
    EXPL15Inf() {}
    Handle effect_handle{};
    int group=10, boost=0, generated=0;
    int limit=100, secondary=0;
    int begin_spell() override;
    int generate(ExSpawnArgs *input) override;
    int retire_children() override;
    int initialize(int n) override { EXOwner::initialize(n);left_id=0;right_id=1;return 0;}
    bool special() const override {return boost>0;}
    int set_target(const Vec *where) override {if(!boost && age.current<0){start_attack_clock(age);origin=*where;group=10;}return 0;}
    __declspec(dllexport) int advance_wave() override;
};
static_assert(sizeof(EXPL15Inf)==0xec);
class EXPL17Inf : public EXOwner {
public:
    EXPL17Inf() {}
    Handle effect_handle{};
    int group=10, boost=0, generated=0;
    int limit=100, secondary=0;
    int begin_spell() override;
    int generate(ExSpawnArgs *input) override;
    int retire_children() override;
    int initialize(int n) override { EXOwner::initialize(n);left_id=0;right_id=1;return 0;}
    bool special() const override {return boost>0;}
    int set_target(const Vec *where) override {if(!boost && age.current<0){start_attack_clock(age);origin=*where;group=10;}return 0;}
    __declspec(dllexport) int advance_wave() override;
};
static_assert(sizeof(EXPL17Inf)==0xec);
class EXPL16Inf : public EXOwner {
public:
    Handle effect_handle{};
    int group=10, boost=0, generated=0;
    int limit=100, secondary=0;
    int begin_spell() override;
    int generate(ExSpawnArgs *input) override;
    int retire_children() override;
    int initialize(int n) override { EXOwner::initialize(n);left_id=0;right_id=1;boost=0;return 0;}
    bool special() const override {return boost>0;}
    int set_target(const Vec *where) override {if(!boost && age.current<0){start_attack_clock(age);origin=*where;group=10;}return 0;}
    __declspec(dllexport) int advance_wave() override;
};
static_assert(sizeof(EXPL16Inf)==0xec);
class EXSakiInf : public EXOwner {
public:
    Handle effect_handle{};
    int group=10, boost=0, generated=0;
    int limit=100, secondary=0;
    int begin_spell() override;
    int generate(ExSpawnArgs *input) override;
    int retire_children() override;
    int initialize(int n) override;
    bool special() const override {return boost>0;}
    int set_target(const Vec *where) override {if(!boost && age.current<0){start_attack_clock(age);origin=*where;group=10;}return 0;}
    __declspec(dllexport) int advance_wave() override;
};
static_assert(sizeof(EXSakiInf)==0xec);
class EXPL14Inf : public EXOwner {
public:
    Handle effect_handle{};
    int group=10, boost=0, generated=0;
    int limit=100, secondary=0;
    int begin_spell() override;
    int generate(ExSpawnArgs *input) override;
    int retire_children() override;
    int initialize(int n) override;
    bool special() const override {return boost>0;}
    int set_target(const Vec *where) override {if(!boost && age.current<0){start_attack_clock(age);origin=*where;group=10;}return 0;}
    __declspec(dllexport) int advance_wave() override;
};
static_assert(sizeof(EXPL14Inf)==0xec);
class EXSuikaInf : public EXOwner {
public:
    Handle effect_handle{};
    int group=10, boost=0, generated=0;
    int limit=100, secondary=0;
    int begin_spell() override;
    int generate(ExSpawnArgs *input) override;
    int retire_children() override;
    int initialize(int n) override { EXOwner::initialize(n);left_id=0;right_id=1;return 0;}
    bool special() const override {return boost>0;}
    int set_target(const Vec *where) override {if(!boost && age.current<0){start_attack_clock(age);origin=*where;group=10;notice.queue_at(45,0.f);}return 0;}
    __declspec(dllexport) int advance_wave() override;
};
static_assert(sizeof(EXSuikaInf)==0xec);
static_assert(__builtin_offsetof(EXPL15Inf, generated) == 0xe0 && __builtin_offsetof(EXOwner, age) == 0x88);
struct MatchScore {
    static inline const int &interval(const int &v, const int &l, const int &h) {
        const int &q = v < l ? l : v;
        return h < v ? h : q;
    }
    unsigned __int64 points;
    u8 other[0x190 - 8];
    int level, mode;
    int misc[2], bonus, other_rate, maximum;
    inline int level_value() { return level = bounds::clamp(level, 0, 99999); }
    inline int mode_value() { return mode = bounds::clamp(mode, 0, 3); }
    inline int bonus_value() { return bonus = interval(bonus, 0, int(maximum)); }
    __declspec(noinline) float support_42fb80();
};

extern "C" { MatchScore score; }
inline int wave_difficulty() {
    return score.level_value();
}
inline int wave_price(const int *table) {
    return table[wave_difficulty()];
}
inline bool consume_wave(ExtraAttackInf *meter, const int *table) {
    if (meter->charge < wave_price(table))
        return false;
    // A full wave still consumes the price. Read the bounded difficulty again.
    meter->charge -= wave_price(table);
    if (meter->count >= meter->cap)
        return false;
    ++meter->count;
    return true;
}

extern "C" int award_multiplier;
void ExtraAttackInf::configure_count(int value,int duration){
    if(score.mode_value()==0){award_multiplier=bounds::clamp(award_multiplier,0,999);value=int(unsigned(value)+2u*unsigned(award_multiplier));}
    cap=value;identifier=duration;
}
int EXSakiInf::initialize(int n){
    EXOwner::initialize(n);left_id=0;right_id=1;
    std::array<int,4> values={12,15,17,20};
    ExtraAttackInf *meter=context->role_meter;
    meter->configure_count(values[score.level_value()],240);return 0;
}
int EXPL14Inf::initialize(int n){
    EXOwner::initialize(n);left_id=0;right_id=1;
    std::array<int,4> values={30,30,30,30};
    ExtraAttackInf *meter=context->role_meter;
    meter->configure_count(values[score.level_value()],300);return 0;
}
extern "C" const int prices_saki[4] = {100, 90, 90, 80};
int EXSakiInf::advance_wave() {
    while (consume_wave(context->role_meter, prices_saki)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1, 128.f);
        params.destination.y = spread_y(rng1, 32.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 50)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 60) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 60)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 70) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    support_50d640();
    return 0;
}
extern "C" const int prices_pl14[4] = {80, 70, 70, 60};
int EXPL14Inf::advance_wave() {
    while (consume_wave(context->role_meter, prices_pl14)) {
        ExSpawnArgs params;
        params.prepare_aimed_wave();
        params.side=side;params.source=context->role_meter->position;
        const float sample=float(rng1.next())/(float(rng1.range)/2.f-1.f)-1.f;const float angle=(pi/6.f)*sample-pi/2.f;
        const float sn=float(runtime_sin(angle)), cs=float(runtime_cos(angle));
        const Vec &enemy=drop_sides[1-side].player->position;
        Vec target{(cs*128.f-sn*0.f)+enemy.x,(cs*0.f+sn*128.f)+enemy.y,enemy.z+0.f};
        target.x=std::clamp(target.x,-152.f,152.f);
        target.y-=spread_y(rng1,48.f);params.destination=target;
        context->role_meter->spawner->generate(&params);
        const float pan=side==0?-100.f:100.f;
        notice.enqueue(44,int(pan*1000.f/192.f));
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 50)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 60) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 80)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 90) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    support_50d640();
    return 0;
}
extern "C" const int prices_suika[4] = {100, 90, 90, 80};
int EXSuikaInf::advance_wave() {
    while (consume_wave(context->role_meter, prices_suika)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1, 128.f);
        params.destination.y = spread_y(rng1, 32.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 80)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 90) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 180)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 190) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    support_50d640();
    return 0;
}
extern "C" const int prices_pl17[4] = {100, 90, 90, 80};
int EXPL17Inf::advance_wave() {
    while (consume_wave(context->role_meter, prices_pl17)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1, 140.f);
        params.destination.y = spread_y(rng1, 224.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 100)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 110) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 200)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 210) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    support_50d640();
    return 0;
}

inline float unit_spread(Rng &r) {
    float value = float(r.next());
    return value / (float(r.range) / 2.f - 1.f) - 1.f;
}
extern "C" const int prices_orin[4] = {100, 90, 90, 80};
class EXOrinInf : public EXOwner {
public:
    EXOrinInf() {}
    Handle primary{};int group=10,phase=0,secondary=0,generated=0,limit=100;FlightClock alternate;
    int initialize(int n) override { EXOwner::initialize(n);left_id=0;right_id=1;return 0;}
    int set_target(const Vec *p)override {if(!phase){start_attack_clock(age);origin=*p;group=10;}return 0;}
    bool special()const override {return alternate.current>0;}
    int generate(ExSpawnArgs *input)override; int begin_spell()override;
    int retire_children()override;
    __declspec(dllexport) int advance_wave()override;
};
static_assert(sizeof(EXOrinInf)==0x100 && __builtin_offsetof(EXOrinInf,generated)==0xe4);
struct FieldWidth : FloatLine { FieldWidth(){time.previous=0;time.current=0;time.fraction=0;time.slot=0;first=0.f;last=0.f;a=0.f;b=0.f;current=0.f;time.flags=0;frames=0;method=0;} };
int EXOrinInf::advance_wave() {
    while (consume_wave(context->role_meter, prices_orin)) {
        ExSpawnArgs params;
        params.prepare_trajectory();
        params.mode = 0;
        params.mark = 0;
        params.override_tangents = 0;
        params.settled = 0;
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = (296.f - 32.f) * unit_spread(rng1) / 2.f;
        params.destination.y = spread_y(rng1, 160.f);
        params.variant = 1;
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!alternate.current) {
            if (age.current < 10)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, 0, group);
            age++;
            if (age.current > 10) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 10)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, 0, group + 1);
            age++;
            if (age.current > 10) {
                Clock &timer = age;
                timer.assign(-1);
                Clock &phase = alternate;
                phase.assign(0);
            }
        }
    }
    support_50d640();
    return 0;
}

inline float unit_vertical(Rng &r) {
    const float draw = float(r.next());
    return draw / (float(r.range) - 1.f);
}
extern "C" const int prices_pl15[4] = {100, 90, 90, 80};
int EXPL15Inf::advance_wave() {
    while (consume_wave(context->role_meter, prices_pl15)) {
        ExSpawnArgs params;
        params.prepare_aimed_wave();
        params.side = side;
        params.source = context->role_meter->position;
        const ActorPlayer *other = drop_sides[1 - side].player;
        const float ox = spread_x(rng1, 128.f);
        const float oy = -unit_vertical(rng1) * 128.f;
        params.destination = Vec{ox, oy, 0.f} + other->position;
        params.destination.x = std::clamp(params.destination.x, -150.f, 150.f);
        params.destination.y = std::clamp(params.destination.y, 0.f, 448.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 10)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 15) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            if (age.current < 60)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 70) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    support_50d640();
    return 0;
}
