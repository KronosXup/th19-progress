extern "C" double __cdecl runtime_abs(double);

struct ShotSource {
    u8 prefix[0x78];
    struct Point {
        int x, y;
    } position;
    u8 until_angle[0xd4 - 0x80];
    float angle;
    u8 remainder[0x128 - 0xd8];
};
static_assert(sizeof(ShotSource) == 0x128);
static_assert(__builtin_offsetof(ShotSource, position) + 0x5d8 == 0x650);
static_assert(__builtin_offsetof(ShotSource, angle) + 0x5d8 == 0x6ac);
static_assert(sizeof(RegionRecipe) == 0x78 && __builtin_offsetof(RegionRecipe, launcher) == 0x48);
static_assert(__builtin_offsetof(AttackSlot, flags) == 0x40 && __builtin_offsetof(AttackSlot, bank) == 0x10c);
static_assert(__builtin_offsetof(ActorRecord, special) == 0xb8 && __builtin_offsetof(ActorRecord, shot) == 0x94);
static_assert(__builtin_offsetof(Object, orientation) == 0x4cc);

inline const ShotSource &emitter(ActorPlayer *p, unsigned index) {
    auto *sources = reinterpret_cast<const ShotSource *>(reinterpret_cast<const u8 *>(p) + 0x5d8);
    return sources[index];
}

inline void set_origin(Motion &movement, const Vec &point) {
    movement.pos = point;
}
template<class Vector> inline auto &axis_component(Vector &v, unsigned i) {
    return i ? v.y : v.x;
}
inline void set_origin(Motion &movement, ShotSource::Point xy, float scale) {
    for (unsigned axis = 0; axis < 2; ++axis)
        axis_component(movement.pos, axis) = float(axis_component(xy, axis)) / scale;
    movement.pos.z = 0.f;
}

inline void apply_offset(Motion &motion, const RegionRecipe &rule) {
    if (rule.kind_of_shot != 4 && rule.kind_of_shot != 5 && rule.kind_of_shot != 6) {
        motion.pos.x += rule.x - motion.delta.x;
        motion.pos.y += rule.y - motion.delta.y;
    } else {
        motion.pos.x += rule.x;
        motion.pos.y += rule.y;
    }
}

int AttackSlot::support_54e960(int key, int tick, const Vec *position, const void *source, int player) {
    side = player;
    context = &drop_sides[player];
    owner = &static_cast<ShootingPlayer *>(context->player)->shots;
    const auto &rule = static_cast<ShootingPlayer *>(context->player)->config->groups[key >> 8][key & 255];
    active = 1;
    code = key;
    set_pool_clock(life, 0);
    script = rule.kind;
    width = rule.width;
    height = rule.height;
    origin = source;
    visible = 0;
    flags = (flags & ~2u) | ((static_cast<ShootingPlayer *>(context->player)->focused & 1) << 1);
    initialize = shot_initializers[rule.launcher];
    update = shot_updates[rule.update];
    unknown = shot_unknown[rule.unknown];
    contact = shot_contacts[rule.contact];
    clear_bytes(&motion, 0, sizeof(motion));

    if (!(rule.origin & 15))
        set_origin(motion, *position);
    else if ((rule.origin & 15) == 6)
        set_origin(motion, shot_origin);
    else {
        set_origin(motion, emitter(context->player, rule.origin & 15).position, 128.f);
    }
    if (rule.kind_of_shot == 2)
        owner->progress[rule.channel] = 1;
    motion.speed = rule.speed;
    if (rule.angle >= 1000.f) {
        if (rule.origin & 15) {
            float base = emitter(context->player, rule.origin & 15).angle;
            motion.set_heading(base + unit_spread(rng1) * pi / 12.f);
            float dev = unit_spread(rng1);
            motion.speed = rule.speed + dev * 2.f;
        } else {
            motion.set_heading(rule.angle);
        }
    } else if (rule.angle >= 995.f && (rule.origin & 15)) {
        motion.set_heading(emitter(context->player, rule.origin & 15).angle);
    } else {
        motion.set_heading(rule.angle);
    }
    motion.advance();
    apply_offset(motion, rule);

    bank = context->player->pending_bank;
    Handle h;
    bank->support_4cb960(&h, bank->number, rule.animation, nullptr, 0.f, -1, 0, nullptr);
    display = h;
    for (auto *node = context->watch->root.edges.next; node; node = node->edges.next)
        node->object->collect(reinterpret_cast<unsigned>(this));

    auto *o = display.get();
    switch (o->orientation) {
    case 1:
        o->set_rotation(rule.angle);
        break;
    case 2: {
        Angle angle;
        angle.assign(rule.angle);
        if (angle.value >= -pi / 2.f && angle.value <= pi / 2.f) {
            o->set_rotation(angle.value);
            o->stretch.x = float(runtime_abs(double(o->stretch.x)));
        } else {
            o->set_rotation(angle.added(pi).value);
            o->stretch.x = -float(runtime_abs(double(o->stretch.x)));
        }
        o->size_dirty = 1;
        break;
    }
    case 3:
        o->set_rotation(Math::normalized(rule.angle + pi));
        break;
    case 4:
        o->set_rotation(Math::normalized(rule.angle + pi / 2.f));
        break;
    case 5:
        o->set_rotation(Math::normalized(rule.angle - pi / 2.f));
        break;
    }
    actor_token = context->actors->add_rectangle(&motion.pos, width, height, motion.heading.value, 9999999, script);
    if (auto *region = drop_sides[(actor_token & 0xf0000) != 0].actors->lookup(actor_token)) {
        region->special = 1;
        region->shot = handle;
    }
    flags |= 1;
    if (initialize && (this->*initialize)(tick)) {
        support_54f020();
        return -1;
    }
    if (rule.sound >= 0)
        notice.enqueue(rule.sound, int(motion.pos.x * 1000.f / 192.f));
    o->world = motion.pos;
    return 0;
}

static_assert(__builtin_offsetof(AttackPool,direction)==0x12914 && __builtin_offsetof(AttackPool,heading_weight)==0x12918);
int AttackSlot::support_54c430(int){
    const auto &rule=static_cast<ShootingPlayer*>(context->player)->config->groups[int(code)>>8][code&255];
    auto const &source=*static_cast<const ShotSource*>(origin);
    set_origin(motion,source.position,128.f);
    motion.heading.value=Math::wrap((owner->direction.value+rule.angle) + owner->heading_weight*rule.step);
    return 0;
}
int AttackSlot::support_54b7a0(int){
    motion.pos.y=480.f;
    motion.pos.x+=unit_spread(rng1)*32.f;
    return 0;
}

int AttackSlot::support_54c2f0(const Vec *,const float *,float,float) {
    auto &center=motion.pos;
    const RegionRecipe &entry=static_cast<BombPilot *>(context->player)->config->groups[int(code)>>8][code&0xff];
    ActorPool *pool=context->actors;
    auto *actor=pool->lookup(pool->create_circle(&center,24.f,entry.step,20,entry.kind).value);
    if(!actor)return 0;
    actor->state=4;
    animation->support_4cb830(display,1);
    motion.speed=2.f;
    active=2;
    actor->motion=motion;
    auto *old=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token);
    if(!old)return 0;
    old->release_live();
    actor_token=0;
    notice.enqueue(65,int(center.x*1000.f/192.f));
    return script;
}

int AttackSlot::support_54c2d0(int) { flags &= ~0x3cu; target_id=0u; return 0; }

int AttackSlot::support_54df00(int) { return 0; }

int AttackSlot::support_54b3e0(int) { visible=1; return 0; }

int AttackSlot::support_54ad90(int) { visible=1; return 0; }

int AttackSlot::support_54aca0(int) { visible=1; return 0; }
