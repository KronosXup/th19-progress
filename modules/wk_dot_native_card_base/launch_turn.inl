// The existing heading and pulse callbacks belong to the same projectile.
// Their own direct tests still see the original member offsets.
static_assert(__builtin_offsetof(AttackSlot, life) + __builtin_offsetof(Clock, current) == 0x1c);
static_assert(__builtin_offsetof(AttackSlot, motion) + __builtin_offsetof(Motion, speed) == 0x6c);
static_assert(__builtin_offsetof(AttackSlot, motion) + __builtin_offsetof(Motion, heading) == 0x70);

namespace HeadingJitter {
enum class Spread { Quarter, Fifth, Half };
template <Spread S> inline float sample() {
    constexpr float amplitude = S == Spread::Quarter ? .25f : S == Spread::Fifth ? .2f : .5f;
    float drawn = float(rng1.next());
    float maximum = float(rng1.range);
    return Math::wrap((drawn / (maximum / (pi * 2.f) - pi) - pi) * amplitude - pi / 2.f);
}
}
int AttackSlot::support_54aa00(int) {
    motion.heading.value = HeadingJitter::sample<HeadingJitter::Spread::Quarter>();
    return 0;
}
int AttackSlot::support_54ba40(int) {
    motion.heading.value = HeadingJitter::sample<HeadingJitter::Spread::Fifth>();
    return 0;
}
int AttackSlot::support_54bb20(int) {
    motion.heading.value = HeadingJitter::sample<HeadingJitter::Spread::Half>();
    return 0;
}
int AttackSlot::support_54b0c0() {
    if (life.current % 30 == 0) {
        area.turn = (pi / 180.f) * unit_spread(rng1);
        area.acceleration = unit_spread(rng1) * .2f;
    }
    motion.turn(area.turn);
    if (motion.speed >= 2.f || area.acceleration >= 0.f)
        motion.accelerate(area.acceleration);
    return 0;
}

int AttackSlot::support_54b750() {
    if (active == 1) motion.speed -= .22f;
    return life.current < 20 ? 0 : -1;
}
int AttackSlot::support_54b780() {
    if (active == 1) motion.speed += .1f;
    return 0;
}
int AttackSlot::support_54ada0() {
    if (active == 1) motion.speed += .1f;
    return 0;
}
int AttackSlot::support_54b380() {
    if (active == 1) {
        if (life.current < 120) {
            if (motion.speed > 0.f) {
                motion.speed -= .95f;
                if (motion.speed <= .2f) motion.speed = .2f;
            }
        } else motion.speed += .2f;
    }
    return 0;
}

int AttackSlot::support_54c7a0() { if(active==1) motion.speed+=.3f; return 0; }

int AttackSlot::support_54c540() { if(active==1 && (motion.pos.x < -192.f || motion.pos.x > 192.f)) motion.heading.value=wrap((-pi/2.f)*2.f-motion.heading.value); return 0; }

int AttackSlot::support_54a960() { if(active==1){motion.speed+=.1f;motion.heading.value=wrap(motion.heading.value+(-pi/2.f-motion.heading.value)*.05f);} return 0; }
