int DropMeter::normalize() { return count = bounds::clamp(count, 0, 99999); }
__forceinline void RewardNode::unlink_edges() {
    if (next)
        next->previous = previous;
    if (previous)
        previous->next = next;
    next = nullptr;
    previous = nullptr;
    owner = nullptr;
}
__forceinline void RewardList::erase(RewardNode *n) {
    if (last == n)
        last = n->previous;
    n->unlink_edges();
}
void RewardNode::detach() {
    if (owner)
        owner->erase(this);
    else
        unlink_edges();
}
struct DropListener {
    virtual void op0() = 0;
    virtual void op1() = 0;
    virtual void op2() = 0;
    virtual void op3() = 0;
    virtual void op4() = 0;
    virtual void op5() = 0;
    virtual void op6() = 0;
    virtual void op7() = 0;
    virtual void op8() = 0;
    virtual void op9() = 0;
    virtual void op10() = 0;
    virtual void op11() = 0;
    virtual void op12() = 0;
    virtual void observe(const Vec *at, int *counts) = 0;
    virtual void op14() = 0;
    virtual void op15() = 0;
    virtual void op16() = 0;
    virtual void op17() = 0;
    virtual int on_icon(Handle icon) = 0;
    virtual void draw() = 0;
};
struct DropObserver {
    DropListener *receiver;
    DropObserver *next;
};
struct DropWatch {
    u8 other[32];
    DropObserver *first;
    __declspec(dllexport) static int __cdecl f_4dd680(DropWatch *watch);
};
int DropWatch::f_4dd680(DropWatch *watch) {
    for (auto *node=watch->first; node; node=node->next)
        node->receiver->draw();
    return 1;
}
extern "C" int __cdecl memcmp(const void *, const void *, unsigned);
__forceinline void reset_timer(Clock &t, int n) {
    if (!(t.flags & 1)) {
        t.current = 0;
        t.fraction = 0;
        t.slot = 0;
        t.flags |= 1;
    }
    t.current = n;
    t.fraction = float(n);
    t.previous = int(unsigned(n) - 1u);
}
template <class T> __forceinline bool is_zero(const T &given) {
    constexpr T zero{};
    return memcmp(&given, &zero, sizeof(T)) == 0;
}
template <unsigned N, class T> __forceinline void fill_counts(T *p, const T &value) {
    if (is_zero(value)) {
        clear_bytes(p, 0, N * sizeof(T));
        return;
    }
    for (unsigned n = 0; n < N; ++n)
        p[n] = value;
}
struct Drop {
    int player;
    int counts[42];
    unsigned gap;
    int duration;
    Clock age;
    float radius_x, radius_y;
    __declspec(dllexport) void support_40f840(int n) { counts[2] = int(unsigned(n) * 7); }
    __declspec(dllexport) void support_40f860(int n) { counts[1] = n; }
    __declspec(dllexport) void support_40f870(int n) { counts[0] = n; }
    __declspec(dllexport) void support_40f880(const Vec *where);
    __declspec(noinline) void support_40f900(float x, float y) {
        radius_x = x;
        radius_y = y;
    }
    __declspec(dllexport) void support_40f920(int n) {
        duration = n;
        reset_timer(age, 0);
    }
    __declspec(dllexport) void support_40f990(unsigned which, int n) { counts[which + 21] = n; }
    __declspec(dllexport) void support_40f9b0(unsigned which, int n) { counts[which] = n; }
    __forceinline void clear() { fill_counts<21>(counts + 1, 0); }
    __declspec(dllexport) void support_40f9d0() {
        clear();
        duration = 0;
        reset_timer(age, 0);
    }
    __declspec(dllexport) __declspec(noinline) void support_50c6d0(const Vec *where);
};
static_assert(__builtin_offsetof(Drop, duration) == 0xb0 && __builtin_offsetof(Drop, radius_x) == 0xc8);
extern "C" __declspec(dllexport) void set_drop_area(Drop *d, float x, float y) { d->support_40f900(x, y); }
void Drop::support_40f880(const Vec *where) {
    if (counts[0])
        drop_sides[player].rewards->issue(counts[0], where, -1, -pi / 2.f, 2.2f, 0, 0, -1);
    support_50c6d0(where);
    counts[0] = 0;
}
void Drop::support_50c6d0(const Vec *where) {
    Vec pos{0.f, 0.f, 0.f};
    float angle = rng1.angle();
    for (int i = 0; i < 20; ++i) {
        int kind = i + 1;
        int n = counts[kind];
        if (duration && age.current < duration && counts[kind + 21] > 0) {
            int bonus = counts[kind + 21];
            n += bonus - (bonus * age.current) / duration;
        }
        if (n > 0)
            do {
                pos.x = float(runtime_cos(angle) * radius_x);
                pos.y = float(runtime_sin(angle) * radius_y);
                float factor = (float(rng1.next()) / (float(rng1.range) - 1.f)) * 0.5f + 0.5f;
                pos.x = pos.x * factor + where->x;
                pos.y = pos.y * factor + where->y;
                pos.z = where->z + 0.0f;
                drop_sides[player].rewards->issue(kind, &pos, -1, -pi / 2.f, 2.2f, 0, 0, -1);
                float base = pi / 2.f + angle;
                float drift = rng1.angle() / 4.f;
                angle = wrap(drift + base);
            } while (--n);
    }
    for (auto *it = drop_sides[player].watch->first; it; it = it->next)
        it->receiver->observe(where, counts + 1);
    clear();
}
