struct Point { float x, y; };
struct Tracked {
    struct Triple {
        float x, y, z;
        inline Triple() : x(0), y(0), z(0) {}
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
    __declspec(noinline) TrackBank() noexcept {}
};
// The registration code selects the concrete hit role but does not run it.
struct Navigator {
    virtual Tracked *choose() = 0;
    virtual int decide() = 0;
    virtual int follow(const Tracked *) = 0;
    virtual Navigator *finish(unsigned) = 0;
    TrackBank first, second;
    int head;
    Point pos;
    int extra, count, margin, mode, approach;
    int duration;
    unsigned streak;
    int delay, wait;
    int direction, within, focused;
    int choice, side;
    Side *owner;
    __declspec(noinline) Navigator() noexcept;
};
static_assert(sizeof(Navigator)==0x36eecc &&
              __builtin_offsetof(Navigator, mode)==0x36ee9c &&
              __builtin_offsetof(Navigator, wait)==0x36eeb0 &&
              __builtin_offsetof(Navigator, side)==0x36eec4);
struct ReimuHit : Navigator {
    Tracked *choose() override { __fastfail(7); return 0; }
    int decide() override { __fastfail(7); return 0; }
    int follow(const Tracked *) override { __fastfail(7); return 0; }
    Navigator *finish(unsigned) override { __fastfail(7); return 0; }
};
struct MarisaHit : Navigator {
    Tracked *choose() override { __fastfail(7); return 0; }
    int decide() override { __fastfail(7); return 0; }
    int follow(const Tracked *) override { __fastfail(7); return 0; }
    Navigator *finish(unsigned) override { __fastfail(7); return 0; }
};
Navigator::Navigator() noexcept {
        head = 0;
        pos.x = 0.f;
        pos.y = 0.f;
        extra = 0;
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
        side = 0;
        owner = nullptr;
}
