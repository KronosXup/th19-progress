#include <new>
extern "C" __declspec(noreturn) void __fastfail(unsigned);
extern "C" double __cdecl runtime_abs(double);
extern "C" void __cdecl release_storage(void *, unsigned);
struct Tracked {
    struct Triple : Vec {
        Triple() { x = 0.f; y = 0.f; z = 0.f; }
    };
    Triple pos, velocity;
    Point extent;
    float radius, bearing, rotation, distance;
    int hp;
    Enemy *enemy;
    unsigned attributes;
    inline Tracked() {
        extent.x = 0;
        extent.y = 0;
        radius = 0;
        bearing = 0;
        rotation = 0;
        distance = 0;
        hp = 0;
        enemy = 0;
        attributes = 0;
    }
};
struct TrackBank {
    Tracked rows[30000];
    __declspec(noinline) TrackBank *f_40e640() noexcept { return ::new (this) TrackBank; }
};
struct MovementMask { unsigned bits; MovementMask() : bits(0) {} };
struct NavTable;
extern "C" const NavTable standard_table;
struct Navigator {
    const NavTable *ops;
    TrackBank first, second;
    int head;
    Vec pos;
    int count, margin, mode, approach;
    int duration;
    unsigned streak;
    int delay, wait;
    int direction, within, focused;
    int choice, cooldown;
    Side *side;
    __declspec(dllexport) Navigator *f_40e700() {
        ops = &standard_table;
        first.f_40e640();
        second.f_40e640();
        head = 0;
        pos.x = 0.f;
        pos.y = 0.f;
        pos.z = 0.f;
        count = 0;
        margin = 0;
        mode = 0;
        approach = 0;
        duration = 0;
        streak = 0;
        delay = 0;
        wait = 0;
        direction = 0;
        within = 0;
        focused = 0;
        choice = 0;
        cooldown = 0;
        side = nullptr;
        return this;
    }
    __declspec(dllexport) Navigator *f_40e5a0(unsigned what) {
        ops = &standard_table;
        if (what & 1)
            release_storage(this, sizeof(*this));
        return this;
    }
    __declspec(dllexport) int f_4fa3e0();
    __declspec(noinline) MovementMask f_4f8f60(float radius);
    __declspec(dllexport) Tracked *f_4f9530();
    __declspec(noinline) int f_4f8dd0(const Tracked *p, float horizontal, float high, float low) {
        if (pos.x < p->pos.x - horizontal)
            direction = 4;
        else if (pos.x > p->pos.x + horizontal)
            direction = 3;
        if (pos.y > p->pos.y + high) {
            if (direction == 4)
                direction = 6;
            else if (direction == 3)
                direction = 5;
            else
                direction = 1;
        } else if (pos.y < p->pos.y + low) {
            if (direction == 4)
                direction = 8;
            else if (direction == 3)
                direction = 7;
            else
                direction = 2;
        }
        return 0;
    }
    template <bool Narrow> __forceinline int follow(const Tracked *p) {
        if (pos.x > p->pos.x - 64.f && pos.x < p->pos.x + 64.f)
            within = 1;
        float horizontal = 12.f, high = 256.f, low = 160.f;
        auto flags = p->enemy->flags;
        if ((flags & 0x700000) && !(flags & 0x80000)) {
            ++streak;
            focused = 1;
            duration = 20;
            if (pos.y > 128.f) {
                if constexpr (Narrow) {
                    horizontal = 8.f;
                    low = 80.f;
                } else {
                    high = 40.f;
                    low = 16.f;
                }
            }
        }
        f_4f8dd0(p, horizontal, high, low);
        return 0;
    }
    __declspec(dllexport) int f_4f8c50(const Tracked *p) { return follow<true>(p); }
    __declspec(dllexport) int f_4f8d10(const Tracked *p) { return follow<false>(p); }
    __declspec(dllexport) int f_4f8ea0(const Tracked *p) { return follow<false>(p); }

    inline float distance_squared(const Tracked &other) const {
        const auto &p = other.pos;
        return (pos.x - p.x) * (pos.x - p.x) + (pos.y - p.y) * (pos.y - p.y);
    }
    __declspec(dllexport) Tracked *f_4f9810() {
        Tracked *selected = nullptr;
        float best = 998001.f;
        {
            auto *v = second.rows;
            for (int j = 0; j < count; ++j, ++v) {
                float dist = distance_squared(*v);
                if (v->enemy->pause > 0) {
                    --v->enemy->pause;
                    continue;
                }
                if (!((dist <= 48.f * 48.f && v->pos.y + 16.f <= pos.y) ||
                      (float(runtime_abs(v->pos.x)) < 100.f && pos.y - v->pos.y < 256.f &&
                       v->pos.y - 32.f <= pos.y)))
                    continue;
                if (!(best > dist))
                    continue;
                if (v->enemy->skips_primary_targeting())
                    continue;
                selected = v;
                best = dist;
            }
        }
        if (selected)
            return selected;
        float secondary = 998001.f;
        {
            auto *v = second.rows;
            for (int j = 0; j < count; ++j, ++v) {
                float dist = distance_squared(*v);
                if (!((dist <= 48.f * 48.f && v->pos.y + 16.f <= pos.y) ||
                      (float(runtime_abs(v->pos.x)) < 100.f && pos.y - v->pos.y < 256.f &&
                       v->pos.y - 32.f <= pos.y)))
                    continue;
                if (secondary > dist) {
                    secondary = dist;
                    selected = v;
                }
            }
        }
        return selected;
    }

    __declspec(dllexport) Tracked *f_4f8930() {
        Tracked *selected = nullptr;
        float best = 998001.f;
        {
            auto *v = second.rows;
            for (int j = 0; j < count; ++j, ++v) {
                float dist = distance_squared(*v);
                if ((v->enemy->flags & 0x700000) && !(v->enemy->flags & 0x80000) &&
                    float(runtime_abs(pos.x - v->pos.x)) < 64.f)
                    dist /= 3.f;
                if (v->enemy->pause > 0) {
                    --v->enemy->pause;
                    continue;
                }
                if (!((dist <= 48.f * 48.f && v->pos.y + 16.f <= pos.y) ||
                      (float(runtime_abs(v->pos.x)) < 100.f && pos.y - v->pos.y < 256.f &&
                       v->pos.y - 32.f <= pos.y)))
                    continue;
                if (!(best > dist))
                    continue;
                if (v->enemy->skips_primary_targeting())
                    continue;
                selected = v;
                best = dist;
            }
        }
        if (selected)
            return selected;
        float secondary = 998001.f;
        {
            auto *v = second.rows;
            for (int j = 0; j < count; ++j, ++v) {
                float dist = distance_squared(*v);
                if (!((dist <= 48.f * 48.f && v->pos.y + 16.f <= pos.y) ||
                      (float(runtime_abs(v->pos.x)) < 100.f && pos.y - v->pos.y < 256.f &&
                       v->pos.y - 32.f <= pos.y)))
                    continue;
                if (secondary > dist) {
                    secondary = dist;
                    selected = v;
                }
            }
        }
        return selected;
    }
};
struct NavTable {
    Tracked *(Navigator::*select)();
    int (Navigator::*adjust)();
    int (Navigator::*follow)(const Tracked *);
    Navigator *(Navigator::*dispose)(unsigned);
};
extern "C" const NavTable standard_table = {&Navigator::f_4f9810, &Navigator::f_4fa3e0, &Navigator::f_4f8ea0,
                                            &Navigator::f_40e5a0};
static_assert(sizeof(Navigator) == 0x36eecc && sizeof(Tracked) == 60 && sizeof(NavTable) == 16);
static_assert(__builtin_offsetof(Navigator, direction) == 0x36eeb4 &&
              __builtin_offsetof(Tracked, enemy) == 0x34 && __builtin_offsetof(Enemy, pause) == 0x63ac);

extern "C" const NavTable reimu_table = {&Navigator::f_4f9810, &Navigator::f_4fa3e0, &Navigator::f_4f8d10, &Navigator::f_40e5a0};
extern "C" const NavTable marisa_table = {&Navigator::f_4f8930, &Navigator::f_4fa3e0, &Navigator::f_4f8c50, &Navigator::f_40e5a0};
static_assert(__builtin_offsetof(Navigator, side) == 0x36eec8 && __builtin_offsetof(Player,collision_size)==0x20c8);
