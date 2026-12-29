static constexpr float neutral_rotation() { return 0.f; }
namespace Math {
__forceinline float wrap(float v) {
    float const pi = 3.1415927410125732f;
    float const two = 2.0f;
    if (v > pi) {
        int i = 0;
        do {
            v -= pi * two;
            if (i++ > 32)
                break;
        } while (v > pi);
    } else if (v < -pi) {
        int i = 0;
        do {
            v += pi * two;
            if (i++ > 32)
                break;
        } while (v < -pi);
    }
    return v;
}

} // namespace Math
__declspec(noinline) float add_angle(float a, float b) { return Math::wrap(a + b); }
extern "C" __declspec(dllexport) float combine_angles(float a, float b) { return add_angle(a, b); }
// Numeric bounds only. These are dimensions read from the live owner or resource entry.
struct FieldSize {
    u8 unknown[0x4c];
    float width, height;
};
struct FieldRef {
    FieldSize *field;
};
struct SpriteExtent {
    u8 prefix[0x48];
    float height, width;
    u8 suffix[8];
};
struct EntryBank {
    u8 through[0x220];
    SpriteExtent *items;
};
struct MotionResources {
    u8 prefix[0x64c0780];
    EntryBank *resources[256];
};
extern "C" MotionResources *animation;
static_assert(sizeof(SpriteExtent) == 0x58 && __builtin_offsetof(SpriteExtent, width) == 0x4c);
static_assert(__builtin_offsetof(Projectile, active) + __builtin_offsetof(Node, owner) == 0x1084 &&
              __builtin_offsetof(Projectile, sprite) + __builtin_offsetof(Initial, other_file) == 0x38 &&
              __builtin_offsetof(Projectile, sprite) + __builtin_offsetof(Initial, entry) == 0x3c);
static_assert(__builtin_offsetof(Projectile, level) == 0x6bc &&
              __builtin_offsetof(Projectile, pos) == 0x650);
static_assert(__builtin_offsetof(MovementAction, state) == 0x3c &&
              __builtin_offsetof(MovementAction, extra) == 0x40);
static __forceinline SpriteExtent &area(const Projectile &obj) {
    return animation->resources[obj.sprite.initial.other_file]->items[obj.sprite.initial.entry];
}
static __forceinline unsigned long long response(const MovementAction &item) {
    unsigned long long n;
    memcpy(&n, reinterpret_cast<const u8 *>(&item) + __builtin_offsetof(MovementAction, extra), sizeof(n));
    return n;
}
int Projectile::f_4ef8e0() {
    float w = area(*this).width;
    float h = area(*this).height;
    if (pos.x + w / 2.f <= -296.f / 2.f || pos.x - w / 2.f >= 296.f / 2.f || pos.y + h / 2.f <= 0.f ||
        pos.y - h / 2.f >= 448.f) {
        if ((effects.select(6)->state & 1) && pos.y < 0.0)
            pos.y += area(*this).height + 448.f;
        else if ((effects.select(6)->state & 2) && pos.y > 448.f)
            pos.y -= area(*this).height + 448.f;
        else if ((effects.select(6)->state & 4) && pos.x < -296.f / 2.f)
            pos.x += area(*this).width + 296.f;
        else if ((effects.select(6)->state & 8) && pos.x > 296.f / 2.f)
            pos.x -= area(*this).width + 296.f;
        else
            return 0;
        ++effects.select(6)->life;
        if (level >= 0)
            notice.enqueue(level, 0);
        auto *slot = effects.select(6);
        if (effects.select(6)->life >= slot->phase) {
            motion_flags ^= 1ull << 12;
            return 1;
        }
    }
    return 0;
}
int Projectile::f_4f0350() {
    float size = static_cast<FieldRef *>(active.owner)->field->height <= 0.f
                     ? effects.select(4)->from.z
                     : static_cast<FieldRef *>(active.owner)->field->height;
    if (pos.y >= 448.f / 2.f + size / 2.f) {
        if (!(response(*effects.select(4)) & 16ull)) {
            angle = wrap(-angle);
            pos.y = size + 448.f - pos.y;
        }
        return 1;
    }
    return 0;
}
int Projectile::f_4f0480() {
    float size = static_cast<FieldRef *>(active.owner)->field->height <= 0.f
                     ? effects.select(4)->from.z
                     : static_cast<FieldRef *>(active.owner)->field->height;
    if (pos.y < 448.f / 2.f - size / 2.f) {
        if (!(response(*effects.select(4)) & 16ull)) {
            angle = wrap(-angle);
            pos.y = 448.f - size - pos.y;
        }
        return 1;
    }
    return 0;
}
int Projectile::f_4f05a0() {
    float size = static_cast<FieldRef *>(active.owner)->field->width <= 0.f
                     ? effects.select(4)->from.y
                     : static_cast<FieldRef *>(active.owner)->field->width;
    if (pos.x >= size / 2.f) {
        if (!(response(*effects.select(4)) & 16ull)) {
            angle = wrap(-angle - pi);
            auto *dest = &angle;
            *dest = wrap(add_angle(*dest, neutral_rotation()));
            pos.x = size - pos.x;
        }
        return 1;
    }
    return 0;
}
int Projectile::f_4f0720() {
    float size = static_cast<FieldRef *>(active.owner)->field->width <= 0.f
                     ? effects.select(4)->from.y
                     : static_cast<FieldRef *>(active.owner)->field->width;
    if (pos.x < -size / 2.f) {
        if (!(response(*effects.select(4)) & 16ull)) {
            angle = wrap(-angle - pi);
            auto *dest = &angle;
            *dest = wrap(add_angle(*dest, neutral_rotation()));
            pos.x = -size - pos.x;
        }
        return 1;
    }
    return 0;
}