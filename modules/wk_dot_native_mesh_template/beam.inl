// Convert an in-memory region descriptor to normalized bounds and scale factors.
// Width and height use the same order as the existing numeric object consumer.
void Bank::support_4cd7b0(int n, const Entry *value) {
    entries[n] = *value;
    entries[n].x0 = entries[n].left / entries[n].width;
    entries[n].x1 = entries[n].right / entries[n].width;
    entries[n].y0 = entries[n].top / entries[n].height;
    entries[n].y1 = entries[n].bottom / entries[n].height;
    entries[n].w = (entries[n].right - entries[n].left) / value->scale_u;
    entries[n].h = (entries[n].bottom - entries[n].top) / value->scale_v;
}

struct LaserState {
    virtual void slot_0() = 0;
    virtual void slot_1() = 0;
    virtual void slot_2() = 0;
    virtual void slot_3() = 0;
    virtual void slot_4() = 0;
    virtual void slot_5() = 0;
    virtual int status() = 0;
    virtual int support_527e40() = 0;
    virtual void slot_8() = 0;
    virtual void slot_9() = 0;
    virtual void slot_10() = 0;
    virtual void slot_11() = 0;
    virtual void slot_12() = 0;
    virtual void slot_13() = 0;
    virtual void slot_14() = 0;
    virtual void slot_15() = 0;
    virtual void slot_16() = 0;
    virtual void slot_17() = 0;
    virtual void slot_18() = 0;
    virtual void slot_19() = 0;
    virtual void configure(int) = 0;
    u8 head[0x18 - 4];
    unsigned flags;
    int state;
    u8 pre_clock[0x4c - 0x20];
    Clock timer;
    Vec origin;
    u8 pad[0x78 - 0x6c];
    float angle, length, width;
    float extra, offset;
    struct EntryKey {
        int group, index;
    };
    __forceinline void size(Object &o, EntryKey key) {
        auto *manager = animation;
        int idx = key.index;
        float x = width / manager->resources[key.group]->entries[idx].w;
        o.stretch.x = x;
        o.size_dirty = 1;
        o.stretch.y = length / manager->resources[key.group]->entries[idx].h;
    }
    __declspec(dllexport) int support_529070(const Vec *p, float r) {
        const struct { float x, y; } delta{p->x - origin.x, p->y - origin.y};
        const float turn = -angle;
        const float sn = wave_sin(turn);
        const float cs = wave_cos(turn);
        float dx = delta.x * cs - delta.y * sn;
        float dy = delta.y * cs + delta.x * sn;
        float left = dx - r;
        float top = dy - r;
        float right = dx + r;
        float bottom = dy + r;
        if (left > length || top > width / 2.f || right < 0.f || bottom < -width / 2.f)
            return 0;
        return 2;
    }
};
struct BeamAction {
    unsigned leading[2];
    int value;
    unsigned unknown[3];
    unsigned tag;
    int override_active;
    unsigned extra[3];
    __forceinline unsigned long long type() const {
        if (tag & 0x40000000u)
            return static_cast<unsigned long long>(tag & ~0x40000000u) << 32;
        return tag;
    }
};
struct ShortBeam : LaserState {
    u8 lead[0x818 - 0x8c];
    int cursor;
    int count;
    unsigned long long active;
    u8 base[0x85c - 0x828];
    int inhibit;
    u8 info[0x8f0 - 0x860];
    BeamAction commands[24];
    Object main, secondary;
    __declspec(dllexport) void support_528f90() {
        while (cursor < 24) {

            auto op = commands[cursor].type();
            if (!op)
                return;
            if (!commands[cursor].override_active && active)
                return;
            if (op == 0x80)
                inhibit = commands[cursor].value;
            else if (op == 0x400)
                state = 3;
            else if (op == 0x100000)
                main.mode = commands[cursor].value != 0;
            ++cursor;
        }
    }
    __declspec(dllexport) int support_52b490() {
        if (status())
            return 1;
        configure(0);
        size(main, {main.other_file, main.index});
        main.advance();
        if (offset == 0)
            secondary.advance();
        flags &= ~0x20u;
        return 0;
    }
};
struct LongBeam : LaserState {
    u8 pre[0xcec - 0x8c];
    Object main, secondary, last;
    __declspec(dllexport) int support_52dff0() {
        if (status())
            return 1;
        configure(0);
        size(main, {main.other_file, main.index});
        main.advance();
        if (offset == 0)
            secondary.advance();
        last.advance();
        timer++;
        flags &= ~0x20u;
        return 0;
    }
};
static_assert(sizeof(LaserState) == 0x8c && sizeof(BeamAction) == 44);
static_assert(__builtin_offsetof(ShortBeam, main) == 0xd10 && __builtin_offsetof(LongBeam, main) == 0xcec);
static_assert(__builtin_offsetof(Object, other_file) == 32 && __builtin_offsetof(Object, mode) == 0x4bb);
extern "C" __declspec(dllexport) void direction_cos(float *out, const float *angle) {
    *out = wave_cos(*angle);
}
extern "C" __declspec(dllexport) void direction_sin(float *out, const float *angle) {
    *out = wave_sin(*angle);
}

struct CurveBeam : LaserState {
    struct Travel { float speed, rate; };
    Travel travel;
    u8 before_main[0xcf4 - 0x94];
    Object main, secondary;

    inline void step_clock(Travel factors) {
        advance_fraction(timer, factors.rate * factors.speed);
    }
    __declspec(dllexport) int support_527e40() override {
        if (status())
            return -1;
        configure(0);
        main.advance();
        secondary.advance();
        step_clock(travel);
        flags &= ~0x20u;
        return 0;
    }
};
static_assert(__builtin_offsetof(CurveBeam, main) == 0xcf4 &&
              __builtin_offsetof(CurveBeam, secondary) == 0x1328);
