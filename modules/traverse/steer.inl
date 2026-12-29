struct Tracked {
    Point pos;
    u8 other[0x34 - 8];
    const Enemy *enemy;
};
struct Navigator {
    u8 pre[0x36ee88];
    Point pos;
    u8 field[0x14];
    int duration;
    unsigned streak;
    u8 between[8];
    int direction, within, focused;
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
};
static_assert(__builtin_offsetof(Navigator, direction) == 0x36eeb4 &&
              __builtin_offsetof(Tracked, enemy) == 0x34);
