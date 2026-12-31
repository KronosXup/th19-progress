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

struct Spirit {
    u8 unused[0x5170];
    u32 flags;
};
__declspec(dllexport) int __stdcall boosted_damage(Spirit* enemy, int amount) {
    if (enemy->flags & 0x700000) {
        amount = amount * 3 / 2;
    }
    return amount;
}

struct DropListener;
struct DropQueue;
struct DropObserver {
    union { DropListener *receiver; void* sentinel; };
    DropObserver *next, *previous;
    DropQueue *owner;
};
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
    __declspec(dllexport) virtual int collect(unsigned) { return 0; }
    __declspec(dllexport) virtual int support_409920(Spirit *, int amount) { return amount; }
    virtual void op12() = 0;
    virtual void observe(const Vec *at, int *counts) = 0;
    virtual void op14() = 0;
    virtual void op15() = 0;
    virtual void op16() = 0;
    virtual void op17() = 0;
    virtual int on_icon(Handle icon) = 0;
    virtual void draw() = 0;
    virtual void op20() = 0;
    virtual void op21() = 0;
    virtual void on_dispose(int) = 0;
    int id;
    unsigned unknown;
    DropObserver link;
    u8 before_card[0x4c - 0x1c];
    const CardRecord *record;
    unsigned other, flags;
};
static_assert(__builtin_offsetof(DropListener, link)==0xc && __builtin_offsetof(DropListener, flags)==0x54);
class TaskInf {
public:
    unsigned owner_flags;
    FrameTask* tick_task,*draw_task;
    TaskInf();
    virtual ~TaskInf();
    virtual void disable();
    virtual void enable();
};
struct SceneWorker {
    void* handle; unsigned thread_id; int stopping;
    SceneWorker():handle(nullptr),thread_id(0),stopping(0){}
    ~SceneWorker();
    __declspec(noinline) void finish();
};
class AbilityInf : public TaskInf {
public:
    AbilityInf();
    ~AbilityInf() override;
    __declspec(dllexport) static AbilityInf* __fastcall support_407cd0(AbilityInf**);
    Bank* effects;
    Bank *bank;
    Bank* menu;

    __declspec(dllexport) Handle *support_4dcbd0(Handle *, const Vec *, int, const CardRecord *);
    __declspec(dllexport) Handle *support_4dcd90(Handle *, const Vec *, int, const CardRef *);
    DropObserver root;
    int list_count;
    int counts[3],special_count; int card_counters[16];
    DropListener *selected;
    Handle main_icon, small_icons[64];
    DropListener *shown[64];
    int strip_open;
    Clock strip_age;
    Handle strip[256], active_icons[256];
    DropListener *active_cards[256];
    float strip_scale; int last_scale; int resources_loaded;
    int owns_texts; SceneWorker worker;
    struct RestoreState {int cards[39],tail[3];} restore_state;
    int cached_cards[39];
    int side; DropSide *owner;
    __declspec(dllexport) static int __cdecl support_4dd680(AbilityInf*);
    __declspec(dllexport) static int __cdecl on_update(AbilityInf*);
    __declspec(dllexport) int draw_cards();
    __declspec(dllexport) int tick_cards();
    inline int update_cards();
    __declspec(dllexport) void support_4de0e0();
    __declspec(dllexport) void support_4de2f0(int,const int*);
    void restore_card(int,int);
    __declspec(dllexport) void support_4dcf60(int silent);
    inline DropListener *previous(DropListener *selected);
    __declspec(dllexport) void support_4dd130();
    __declspec(dllexport) int support_4dd460(int option);
    __declspec(dllexport) void select_first();
    inline DropObserver *last();
    __declspec(noinline) DropListener *support_4dd3f0(DropListener *selected, int);
    __declspec(dllexport) int support_4dd490(Spirit *enemy, int value);
    __declspec(dllexport) int support_4dd4d0(unsigned event);
};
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
    for (auto *it = drop_sides[player].watch->root.next; it; it = it->next)
        it->receiver->observe(where, counts + 1);
    clear();
}
