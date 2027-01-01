
static_assert(sizeof(MarkerEmitter) == 0x78 && __builtin_offsetof(MarkerEmitter, link) == 0x50 &&
              __builtin_offsetof(MarkerResource, live) == 0x38 &&
              __builtin_offsetof(MarkerResource, bank) == 0xc8);
extern "C" {
int award_multiplier;
}
struct AwardValue {
    int points, units;
};
struct Statistics {
    u8 header[8];
    int charge;
};
struct SideState {
    u8 prefix[0x34];
    Statistics *meter;
    u8 before_side[8];
    int side;
    __declspec(dllexport) void support_40b500(int amount);
};
struct Enemy;
template <class T> struct EnemyList : AwardChain<T> {
    AwardNode<T> *nexts[4];
    int level;
    inline AwardNode<T> *first() {
        if (nexts[level]) {
            ++level;
            if (level >= 4) {
                level = 3;
            }
        }
        auto *p = this->head.next;
        if (p) {
            nexts[level] = p->next;
        } else {
            nexts[level] = nullptr;
        }
        return p;
    }
    inline AwardNode<T> *next() {
        auto *p = nexts[level];
        if (p) {
            nexts[level] = p->next;
        }
        return p;
    }
    inline void finish() {
        nexts[level] = nullptr;
        if (level > 0) {
            --level;
        }
    }
};
struct CombatAssets {
    u8 before_shared[0x35fc];
    Bank *shared;
};
extern "C" { CombatAssets *combat; }
struct EnemyManager : FocusGate {
    int reserved;
    struct Reference {
        unsigned id;
        inline Enemy *get() const;
        __declspec(dllexport) Enemy *support_50d3e0() const { return get(); }
    } keys[16];
    u8 before_banks[0x4ad0 - 0x94];
    Bank *script_banks[30];
    u8 before_list[0x4b4c - 0x4b48];
    EnemyList<Enemy> list;
    u8 before_side[0x4c84-0x4b4c-sizeof(EnemyList<Enemy>)];
    DropSide *side;
    __declspec(dllexport) Bank *script_bank(unsigned i) const {
        if(i==29)return combat->shared;
        if(i==0)return side->view->items;
        if(i==1)return side->panel->effects();
        if(i>=30)reject_index();
        return script_banks[i];
    }
    __declspec(noinline) Reference *find_nearest(Reference*,const Vec&,float);
    Enemy *first_enemy();
    __declspec(noinline) Enemy *lookup(u32 key);
    __declspec(dllexport) Enemy *support_40b4b0(unsigned index) {
        if (index >= 16)
            reject_index();
        return keys[index].get();
    }
};
static_assert(__builtin_offsetof(EnemyManager,script_banks)==0x4ad0 &&
              __builtin_offsetof(EnemyManager,side)==0x4c84 &&
              __builtin_offsetof(EnemyManager, keys) == 0x54 &&
              __builtin_offsetof(EnemyManager, list) == 0x4b4c);
inline EnemyManager *enemies(int side) {
    return static_cast<EnemyManager *>(drop_sides[side].focus_gate);
}
inline Enemy *EnemyManager::Reference::get() const {
    Enemy *found = nullptr;
    if (enemies(0))
        found = enemies(0)->lookup(id);
    if (!found && enemies(1))
        found = enemies(1)->lookup(id);
    return found;
}
void SideState::support_40b500(int amount) {
    if (meter && !enemies(1 - side)->keys[0].get()) {
        int &n = meter->charge;
        n = int(unsigned(n) + unsigned(amount));
        n = bounds::clamp(n, 0, 10000);
    }
}
// The numeric coefficient and the score use the same global block.
// Reading a bounded value also writes it back.
float MatchScore::support_42fb80() {
    if (level_value() == 0)
        return .5f;
    if (level_value() == 1)
        return 1.f;
    if (level_value() == 2)
        return 1.2f;
    return 1.5f;
}
struct RouteCooldown : Clock {
    inline void reset_if_idle() {
        if (flags & 1)
            return;
        current = 0;
        previous = -999999;
        fraction = 0.f;
        slot = 0;
        flags |= 1;
    }
};
struct Streak {
    Clock time;
    Clock warning;
    RouteCooldown cooldown;
    int value, spare, count, peak;
    __declspec(noinline) void add(int delta);
};
void Streak::add(int delta) {
    float elapsed = float(delta);
    if (time.slot >= 1) {
        time.slot = 0;
    }
    float *rate = speed_slots[time.slot];
    time.previous = time.current;
    if (rate) {
        // Preserve the two speed reads used by the lower and upper comparisons.
        float *const &rate_ref = rate;
        float lower_test = *rate, upper_test = *rate_ref;
        if (!(lower_test > 0.99f && upper_test < 1.01f)) {
            elapsed *= *rate;
        }
    }
    time.fraction += elapsed;
    time.current = int(time.fraction);
    if (time.current > 60) {
        if (!(time.flags & 1u)) {
            time.current = 0;
            time.fraction = 0;
            time.slot = 0;
            time.flags |= 1u;
        }
        time.current = 60;
        // Keep the reset and final fractional value as distinct stores.
        static_cast<volatile float &>(time.fraction) = 60.f;
        time.previous = 59;
    }
    ++count;
    value = count;
    if (peak < value) {
        peak = value;
    }
}

struct AwardGauge : Streak {
    unsigned requests;
    int big, small;
    Vec point;
    int side;
    DropSide *owner;
    inline void notify(int bonus) {
        if (score.mode_value() == 0 && !side)
            drop_sides[1].meter->support_40b500(bonus);
    }
    __declspec(dllexport) void support_548bc0(int n, const Vec *at);
    __declspec(dllexport) void support_5450e0();
    __declspec(dllexport) void support_548c60(int n, const Vec *at);
    __declspec(dllexport) void support_548d00(int n, const Vec *at);
};
extern "C" __declspec(dllexport) void scale_points(MatchScore *m, int *out, int value) {
    *out = int(m->support_42fb80() * float(value));
}

void AwardGauge::support_548bc0(int n, const Vec *at) {
    big = int(unsigned(big) + unsigned(int(score.support_42fb80() * float(n))));
    if (big > 1400)
        big = 1400;
    point = *at;
    notify(1);
}
void AwardGauge::support_548c60(int n, const Vec *at) {
    small = int(unsigned(small) + unsigned(int(score.support_42fb80() * float(n))));
    if (small > 700)
        small = 700;
    point = *at;
    notify(5);
}
void AwardGauge::support_548d00(int n, const Vec *at) {
    int rate = score.bonus_value();
    int value = int(unsigned(int(score.support_42fb80() * float(n))) +
                    2u * unsigned((int(unsigned(rate) * unsigned(n)) / 100)));
    auto *account = owner->role_meter;
    account->charge = int(unsigned(account->charge) + unsigned(value));
    account->position = *at;
    notify(10);
}
static_assert(__builtin_offsetof(AwardGauge, owner) == 0x68 &&
              __builtin_offsetof(DropSide, meter) == 0x34);
struct AwardPlayer : ActorPlayer {
    u8 to_gauge[0x2278 - sizeof(ActorPlayer)];
    AwardGauge gauge;
};
static_assert(__builtin_offsetof(AwardPlayer, gauge) + __builtin_offsetof(AwardGauge, count) == 0x22bc);
inline AwardGauge &gauge(int side) {
    return static_cast<AwardPlayer *>(drop_sides[side].player)->gauge;
}

void Vec::support_413d10(float width, float height) {
    x = unit_spread(rng1) * width / 2.f;
    y = unit_vertical(rng1) * height;
    z = 0.f;
}
struct RouteNode : AwardNode<Route> {
    RouteNode() = default;
    inline explicit RouteNode(FreshLink) {
        item = nullptr;
        next = nullptr;
        prev = nullptr;
        owner = nullptr;
    }
};
struct Route {
    __declspec(dllexport) void support_51b3d0();
    RouteSpec settings;
    Clock age;
    int duration;
    Handle main;
    RouteNode node;
    Motion position;
    int side;
    DropSide *context;
    Route() {
        settings.side = 0;
        settings.hint = 0;
        settings.type = 0;
        age.previous = 0;
        age.current = 0;
        age.fraction = 0.f;
        age.slot = 0;
        settings.source.x = 0.f;
        settings.source.y = 0.f;
        settings.source.z = 0.f;
        settings.target.x = 0.f;
        settings.target.y = 0.f;
        settings.target.z = 0.f;
        age.flags = 0;
        duration = 0;
        main.v = 0;
        ::new (&node) RouteNode(FreshLink{});
        position.reset();
        side = 0;
        context = nullptr;
    }
    static inline Vec to_screen(const Vec &v, int side) {
        return {296.f / 2.f + (side ? 328.f : 16.f) + v.x, v.y + 16.f, 0.f};
    }
    inline void open(int script) {
        Handle handle;
        main = *marker_resources->bank->support_405530(&handle, 120, script, -1, 120);
    }
    inline void clamp_target_x() {
        if (settings.target.x < -140.f)
            settings.target.x = -140.f;
        else if (settings.target.x > 140.f)
            settings.target.x = 140.f;
    }
    // Start on this side and finish on the opposite playfield.
    int support_51b6c0(const RouteSpec *request) {
        settings = *request;
        node.initialize(this);
        side = settings.side;
        context = &drop_sides[side];
        clear_bytes(&position, 0, sizeof(position));
        Vec from = to_screen(settings.source, side);
        position.pos = from;
        start(age);
        duration = rng1.support_401960() % 120 + 60;
        switch (settings.type) {
            case 1:
                open(19);
                break;
            case 2:
                open(22);
                settings.target.x = rng1.unit() * 48.f + drop_sides[1 - side].player->position.x;
                clamp_target_x();
                break;
            case 3:
                open(25);
                settings.target.y = rng1.unit() * 128.f + 144.f;
                settings.target.x = rng1.unit() * 64.f - 148.f;
                if (!(rng1.next() & 1))
                    settings.target.x *= -1.f;
                clamp_target_x();
                break;
            case 4:
                open(28);
                break;
        }
        auto *sprite = animation->lookup(main);
        if (!sprite)
            main.v = 0;
        Vec to = to_screen(settings.target, 1 - side);
        // Velocity samples are drawn in end-then-start order.
        Vec end_velocity(unit_spread(rng1) * 100.f, 120.f, 0.f);
        Vec start_velocity(unit_spread(rng1) * 100.f, -400.f, 0.f);
        sprite->path.support_407ba0(duration, 8, &from, &to, &start_velocity, &end_velocity);
        return 0;
    }
};
static_assert(sizeof(RouteSpec) == 0x24 && sizeof(Route) == 0xa0 &&
              __builtin_offsetof(Route, side) == 0x98 && __builtin_offsetof(Route, node) == 0x40);
// Allocate a route or award points when the destination pool is full.
int MarkerResource::support_51bb00(const RouteSpec *request) {
    if (pause_state->flags & 0x80000)
        return 0;
    const int side = request->side;
    if (population[side] >= capacity) {
        gauge(side).support_548bc0(100, &request->source);
        return 0;
    }
    Route *route;
    {
        debug_memory_resource storage;
        std::pmr::polymorphic_allocator<Route> pool(&storage);
        route = pool.new_object<Route>();
    }
    route->support_51b6c0(request);
    routes.prepend(&route->node);
    return 0;
}
int MarkerResource::begin_award(int side, const Vec *point, float radius, int ticks, int kind, int mode,
                                int hint) {
    auto *resources = this;
    MarkerEmitter *emitter;
    {
        debug_memory_resource memory;
        std::pmr::polymorphic_allocator<MarkerEmitter> pool(&memory);
        emitter = pool.new_object<MarkerEmitter>();
    }
    const int elapsed = resources->elapsed;
    AwardValue bonus;
    if (score.mode_value() == 2) {
        if (elapsed >= 10800)
            bonus = {200, 100};
        else if (elapsed >= 7200)
            bonus = {110, 40};
        else if (elapsed >= 3600)
            bonus = {30, 20};
        else
            bonus = {0, 0};
    } else {
        if (elapsed >= 10800)
            bonus = {50, 5};
        else if (elapsed >= 7200)
            bonus = {20, 3};
        else if (elapsed >= 3600)
            bonus = {10, 2};
        else
            bonus = {5, 1};
        bonus.points *= (award_multiplier = bounds::clamp(award_multiplier, 0, 999));
        bonus.units *= (award_multiplier = bounds::clamp(award_multiplier, 0, 999));
    }
    emitter->options = side;
    emitter->link.initialize(emitter);
    emitter->side = &drop_sides[side];
    resources->live.prepend(&emitter->link);
    emitter->mode = mode;
    emitter->support_51cc70(point, radius, ticks, kind);
    switch (mode) {
        case 0:
            gauge(side).support_548bc0(std::min(gauge(side).count * 3, 60) + 40 + bonus.points, point);
            if (gauge(side).count >= 10)
                gauge(side).support_548c60(30, point);
            break;
        case 4:
            gauge(side).support_548d00((hint + 1) * 10 + bonus.units, point);
            gauge(side).support_548c60(5 + bonus.units, point);
            gauge(side).support_548bc0(std::min(gauge(side).count * 3, 60) + 20 + bonus.points, point);
            break;
        case 1:
            gauge(side).support_548d00((hint + 1) * 10 + bonus.units, point);
            gauge(side).support_548c60(5 + bonus.units, point);
            gauge(side).support_548bc0(std::min(gauge(side).count * 3, 60) + 20 + bonus.points, point);
            if (gauge(side).count >= 5) {
                auto *meter = drop_sides[side].role_meter;
                if (!meter->status)
                    meter->boss_points += 15;
                meter = drop_sides[side].role_meter;
                if (!meter->pending_mode)
                    meter->extra_points += 15;
            }
            {
                RouteSpec follow;
                follow.support_413df0();
                follow.target = Vec{0.f, 0.f, 0.f};
                follow.side = side;
                follow.source = *point;
                follow.hint = hint;
                auto distance2 = [&]() {
                    const Vec &position = drop_sides[side].player->position;
                    const float dx = position.x - follow.source.x;
                    const float dy = position.y - follow.source.y;
                    return dx * dx + dy * dy;
                };
                if (distance2() <= 68.f * 68.f)
                    follow.type = 2;
                else if (distance2() <= 128.f * 128.f)
                    follow.type = 3;
                else
                    follow.type = 4;
                follow.target.support_413d10(296.f, 64.f);
                marker_resources->support_51bb00(&follow);
            }
            break;
        case 3:
            gauge(side).support_548d00(50, point);
            gauge(side).support_548c60(50, point);
            if (gauge(side).count >= 5) {
                auto *meter = drop_sides[side].role_meter;
                if (!meter->status)
                    meter->boss_points += 15;
                meter = drop_sides[side].role_meter;
                if (!meter->pending_mode)
                    meter->extra_points += 15;
            }
            break;
    }
    return 0;
}
// The second producer in 50C1F0, limited to award selection and the following
// combo update. Enemy drops and script retirement remain separate.
struct Enemy {
    u8 to_position[0x1278];
    Vec position;
    u8 to_hint[0x14d4 - 0x1284];
    int hint;
    u8 to_amount[0x6340 - 0x14d8];
    float amount;
    int category, unused, points, bonus;
    u8 to_render[0x639c - 0x6354];unsigned render_flags;
    unsigned flags;
    bool flag(unsigned shift) const {return ((flags>>shift)&1)!=0;}
    unsigned rank_bits() const {return flags&0x700000u;}
    u8 to_id[0x6858 - 0x63a4];
    unsigned id;
    u8 to_owner[0x68dc - 0x685c];
    int owner;
    DropSide *side;
    __declspec(dllexport) void issue() const {
        if (flags & 0x20000000u)
            return;
        const auto kind = flags & 0x700000u;
        auto send = [&](int mode, int source) {
            marker_resources->begin_award(owner, &position, amount, points, category, mode, source);
        };
        if (!kind)
            send(0, 0);
        else if (kind >= 0x100000 && kind <= 0x400000)
            send(1, hint);
        else if (kind == 0x500000)
            send(3, 0);
        else if (kind == 0x600000)
            send(4, 0);
        static_cast<AwardPlayer *>(side->player)->gauge.add(bonus);
    }
};
static_assert(__builtin_offsetof(Enemy, amount) == 0x6340 &&
              __builtin_offsetof(Enemy, flags) == 0x63a0 && __builtin_offsetof(Enemy, owner) == 0x68dc);

extern "C" const int prices_tsukasa[4] = {100, 90, 90, 80};
class EXTsukasaInf : public EXOwner {
public:
    Handle primary{},secondary{};
    struct FieldWidth : FloatLine { FieldWidth(){time.previous=0;time.current=0;time.fraction=0;time.slot=0;first=last=a=b=current=0.f;time.flags=0;frames=method=0;} }; FieldWidth width;
    int group=10, boost=0, unknown=0;unsigned generated=0;int state=100;
    Clock remaining{};
    int initialize(int n)override {EXOwner::initialize(n);left_id=0;right_id=1;return 0;}
    bool special()const override{return remaining.current>0;}
    int set_target(const Vec *p) override {if(!boost){start_attack_clock(age,0);origin=*p;group=10;}return 0;}
    int begin_spell()override{
        motion.pos=context->player->position;Handle created;Bank*bank=context->player->bank;
        bank->support_4cb960(&created,bank->number,13,&motion.pos,0.f,-1,0,nullptr);secondary=created;
        primary.support_4cb3d0();bank=context->player->bank;
        bank->support_4cb960(&created,bank->number,12,&motion.pos,0.f,-1,0,nullptr);primary=created;
        width.frames=170;width.method=4;width.first=20.f;width.last=420.f;width.current=20.f;
        start_attack_clock(width.time);start_attack_clock(remaining,170);return 0;
    }
    int generate(ExSpawnArgs *)override;
    int retire_children()override{for(auto *n=children.first();n;n=children.next())n->object->retire();return 0;}
    __declspec(dllexport) int advance_wave()override;
};
static_assert(__builtin_offsetof(EXTsukasaInf, remaining) == 0x120 &&
              __builtin_offsetof(EXTsukasaInf, generated) == 0x118);
inline void decrement_timer(Clock &time) {
    if (time.slot >= 1)
        time.slot = 0;
    float *speed = speed_slots[time.slot];
    time.previous = time.current;
    if (speed && !(*speed > .99f && *speed < 1.01f)) {
        float delta = *speed * -1.f;
        time.fraction = delta + time.fraction;
    } else
        time.fraction -= 1.f;
    time.current = int(time.fraction);
}
int EXTsukasaInf::advance_wave() {
    while (consume_wave(context->role_meter, prices_tsukasa)) {
        ExSpawnArgs params;
        params.prepare_choice();
        params.side = side;
        params.source = context->role_meter->position;
        float horizontal;
        if (!(generated & 1))
            horizontal = unit_spread(rng1) * 16.f - 296.f / 2.f;
        else
            horizontal = unit_spread(rng1) * 16.f + 296.f / 2.f;
        params.destination.x = horizontal;
        params.destination.y = spread_y(rng1, 200.f) + 160.f;
        params.variant = 1;
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (remaining.current > 0) {
        const float radius = width.support_402c30();
        marker_resources->begin_award(side, &motion.pos, radius, 1, 0, 2, 1);
        if (auto *sprite = animation->lookup(primary)) {
            sprite->stretch.x = radius;
            sprite->stretch.y = radius;
        }
        decrement_timer(remaining);
        if (remaining.current <= 0) {
            primary.support_4cb3d0();
            secondary.support_4cb3d0();
        }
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

extern "C" __declspec(dllexport) float symm(Rng *p) {
    return p->unit();
}

static_assert(__builtin_offsetof(Enemy, id) == 0x6858);
Enemy *EnemyManager::first_enemy(){auto *n=list.first();return n?n->item:nullptr;}
Enemy *EnemyManager::lookup(u32 key) {
    if (key) {
        for (auto *node = list.first(); node; node = list.next()) {
            if (node->item->id == key) {
                list.finish();
                return node->item;
            }
        }
        list.finish();
    }
    return nullptr;
}

static_assert(__builtin_offsetof(AwardGauge, cooldown) == 0x28 &&
              __builtin_offsetof(AwardGauge, requests) == 0x4c &&
              __builtin_offsetof(AwardGauge, point) == 0x58);
// Spend the two counters independently. A single update can issue both kinds of request.
void AwardGauge::support_5450e0() {
    const float boost = float(score.bonus_value()) / 200.f;
    if (warning.current > 0) {
        warning--;
        if (warning.current <= 0)
            spare = 0;
    }
    Vec from{};
    if (!cooldown.current) {
        while (big >= 150 - int(100.f * boost)) {
            ++requests;
            big -= 150 + int(-100.f * boost);
            if (!(cooldown.flags & 1)) {
                cooldown.slot = 0;
                cooldown.flags |= 1;
            }
            cooldown.current = 4;
            cooldown.fraction = 4.f;
            cooldown.previous = 3;
            const float radius = unit_vertical(rng1) * 24.f;
            const float pi = 3.1415927410125732f;
            const float sample = float(rng1.next());
            const float heading = sample / (float(rng1.range) / (pi * 2.f) - pi) - pi;
            motion_polar(from, heading, radius);
            from += point;
            Vec target;
            target.x = unit_spread(rng1) * 296.f / 2.f;
            target.y = unit_vertical(rng1) * 16.f;
            target.z = 0.f;
            const int elapsed = marker_resources->elapsed;
            bool alternate;
            if (elapsed >= 10800)
                alternate = rng1.choose<6>() >= 3;
            else if (elapsed >= 7200)
                alternate = rng1.choose<5>() >= 3;
            else if (elapsed >= 3600)
                alternate = rng1.next() % 5 >= 4;
            else
                alternate = false;
            // Select the color before reducing the draw modulo the stream range.
            const int theme = rng1.support_401960() & 15;
            marker_resources->support_51c650(side, &from, &target, alternate ? 4 : 1, theme, 1.f);
        }
        while (small >= 120 - int(40.f * boost)) {
            small -= 120 + int(-40.f * boost);
            cooldown.reset_if_idle();
            cooldown.assign(10);
            if (5.f + boost * 7.f > float(marker_resources->population[side])) {
                RouteSpec route;
                route.side = side;
                route.source = point;
                route.hint = 0;
                route.type = 1;
                route.target.x = unit_spread(rng1) * 296.f / 2.f;
                route.target.y = unit_vertical(rng1) * 64.f;
                route.target.z = 0.f;
                marker_resources->support_51bb00(&route);
            }
        }
    } else {
        cooldown--;
    }
    if (time.current <= 0) {
        if (big < 100)
            requests = 0;
        return;
    }
    decrement_timer(time);
    if (time.current <= 0) {
        if (count >= 20) {
            auto *profile = owner->profile;
            auto &level = profile->extra_lives;
            level = int(unsigned(level) + 1);
            level = bounds::clamp(level, 0, int(profile->life_limit));
        }
        count = 0;
        time.assign(0);
    }
}

EnemyManager::Reference* EnemyManager::find_nearest(Reference *out,const Vec& at,float radius){
    float closest=radius*radius;Enemy *found=nullptr;
    for(auto *node=list.first();node;node=list.next()){
        auto *enemy=node->item;
        if(enemy->render_flags&0x21)continue;
        if(!(enemy->flags&0x700000) || enemy->flags&0x80c00)continue;
        const float dx=at.x-enemy->position.x,dy=at.y-enemy->position.y;
        const float dist=dx*dx+dy*dy;
        if(dist<closest){closest=dist;found=enemy;}
    }
    list.finish();out->id=0;if(found)out->id=found->id;return out;
}
extern "C" double __cdecl runtime_sqrt(double);
__declspec(dllexport) float __vectorcall square_root(float);
int AuraNazrinInf::update(){
    const float size=scale.support_402c30();
    if(auto *sprite=animation->lookup(main_picture)){sprite->stretch.x=size;sprite->stretch.y=1.f;}
    DropSide *side=context;Vec &pos=movement.pos;base_radius=size;
    if(age.current<2)pos=side->player->position;
    else{
        EnemyManager::Reference id;auto *pool=static_cast<EnemyManager*>(side->focus_gate);
        pool->find_nearest(&id,movement.pos,320.f);
        Vec goal;if(id.id)goal=id.get()->position;else goal=context->player->position;
        const Vec current=movement.pos;goal=goal-current;
        if(goal.x*goal.x+goal.y*goal.y>2.f*2.f){
            const float x=goal.x,y=goal.y,z=goal.z;const float magnitude=square_root(x*x+y*y+z*z);Vec unit=(absolute_value(magnitude)<.01f ? Vec(x,y,z) : Vec(x/magnitude,y/magnitude,z/magnitude));goal=unit*4.f;
        }
        movement.pos+=goal;
    }
    if(auto *sprite=animation->lookup(main_picture))sprite->world=movement.pos;
    age++;return 0;
}
extern "C" __declspec(dllexport) AuraInf *place_nazrin_aura(void*slot,int side) {
    auto *role=::new(slot) AuraNazrinInf();role->bind(side);return role;
}
extern "C" __declspec(dllexport) EnemyManager::Reference *query_nazrin_target(EnemyManager*pool,EnemyManager::Reference *out,const Vec *point,float limit){return pool->find_nearest(out,*point,limit);}
