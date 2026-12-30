#include "trajectory.h"
extern "C" const TrajectorySpec trajectory_set[48] = {
    {37, {}, 2.4f, {}},  {38, {}, 2.4f, {}},  {39, {}, 2.4f, {}},  {40, {}, 2.0f, {}},  {41, {}, 4.0f, {}},  {42, {}, 4.0f, {}},  {43, {}, 4.0f, {}},  {44, {}, 4.0f, {}},
    {45, {}, 2.4f, {}},  {46, {}, 2.4f, {}},  {47, {}, 2.4f, {}},  {48, {}, 2.8f, {}},  {49, {}, 2.4f, {}},  {50, {}, 2.4f, {}},  {51, {}, 2.4f, {}},  {52, {}, 2.4f, {}},
    {53, {}, 4.0f, {}},  {54, {}, 4.0f, {}},  {74, {}, 8.5f, {}},  {75, {}, 8.5f, {}},  {76, {}, 7.0f, {}},  {77, {}, 6.0f, {}},  {78, {}, 7.0f, {}},  {79, {}, 7.0f, {}},
    {80, {}, 7.0f, {}},  {110, {}, 6.0f, {}}, {111, {}, 6.0f, {}}, {112, {}, 4.0f, {}}, {113, {}, 4.0f, {}}, {83, {}, 10.0f, {}},  {81, {}, 7.0f, {}},  {84, {}, 4.0f, {}},
    {82, {}, 14.0f, {}},  {318, {}, 12.0f, {}}, {109, {}, 2.4f, {}}, {55, {}, 3.2f, {}},  {56, {}, 3.2f, {}},  {57, {}, 4.0f, {}},  {161, {}, 4.0f, {}}, {320, {}, 4.0f, {}},
    {321, {}, 4.0f, {}}, {322, {}, 4.0f, {}}, {323, {}, 4.0f, {}}, {324, {}, 5.0f, {}}, {327, {}, 10.0f, {}}, {328, {}, 10.0f, {}}, {329, {}, 28.0f, {}}, {330, {}, 28.0f, {}}};
void Bank::support_4c19c0(Object *o, int id) {
    if (!scripts[id] || blocked) {
        clear_bytes(o, 0, sizeof(*o));
        return;
    }
    o->script_id = short(id);
    o->file = number;
    o->other_file = number;
    o->flips = 0;
    o->stop_when_paused = 2;
    o->script = id;
    o->position = 0;
    start(o->age);
    start(o->main);
    o->active = 0;
    o->advance();
    ++animation->installs;
    if (o->stop_when_paused == 2)
        o->stop_when_paused = 1;
}

static inline void start_curve(VectorLine &path, int frames, const Vec &from, const Vec &to) {
    path.frames = frames;
    path.method = 8;
    path.first = from;
    path.last = to;
}

struct InitializeTransfer {};
struct FreshTimer : Clock {
    FreshTimer() = default;
    inline explicit FreshTimer(InitializeTransfer) {
        previous = 0;
        current = 0;
        fraction = 0.f;
        slot = 0;
        flags = 0;
    }
};
struct TransferCoordinates {
    FreshTimer age;
    int duration;
    Vec start_pos, end_pos, original;
    TransferCoordinates() {
        ::new (&age) FreshTimer(InitializeTransfer{});
        duration = 0;
        start_pos.x = 0.f;
        start_pos.y = 0.f;
        start_pos.z = 0.f;
        end_pos.x = 0.f;
        end_pos.y = 0.f;
        end_pos.z = 0.f;
        original.x = 0.f;
        original.y = 0.f;
        original.z = 0.f;
    }
};
struct ShortTransfer : TransferCoordinates {
    struct Path : VectorLine {
        Path() { support_405100(); }
    } path;
    struct Link : AwardNode<ShortTransfer> {
        Link() {
            item = nullptr;
            next = nullptr;
            prev = nullptr;
            owner = nullptr;
        }
    } node;
    unsigned selection, color;
    float size;
    Object overlay;
    int index;
    DropSide *owner;
    ShortTransfer() : selection(0), color(0), size(0.f) {}
    static inline void convert(Vec &dst, const Vec &src, int side) {
        float offset = side == 0 ? -296.f / 2.f - 8.f : 296.f / 2.f + 8.f;
        dst.x = src.x + 320.f + offset;
        dst.y = src.y + 16.f;
        dst.z = 0.f;
        dst.x *= magnification;
        dst.y *= magnification;
    }
    __declspec(dllexport) int support_51c250(int side, const Vec *from, const Vec *to, int type, int theme,
                                       float radius) {
        if (pause_state->flags & 0x80000)
            return 0;
        age.assign(0);
        duration = 60 + rng1.support_401960() % 100;
        original = *to;
        convert(start_pos, *from, side);
        convert(end_pos, *to, 1 - side);
        start_curve(path, duration, start_pos, end_pos);
        path.a = {unit_spread(rng1) * 100.f, -400.f, 0.f};
        path.b = {unit_spread(rng1) * 100.f, 100.f, 0.f};
        start(path.time);
        selection = type;
        color = theme;
        size = radius;
        if (size > 6.f)
            size = 6.f;
        overlay.support_404cf0();
        overlay.callback = 4;
        overlay.actor_data = this;
        drop_sides[side].view->items->support_4c19c0(&overlay, trajectory_set[type].animation);
        const float scale = magnification;
        const float width = scale * .8f;
        const float height = scale * .8f;
        overlay.stretch.x = width;
        overlay.stretch.y = height;
        overlay.size_dirty = 1;
        overlay.red = 128;
        overlay.green = 128;
        overlay.blue = 255;
        overlay.alpha_value = 128;
        return 0;
    }
};

static_assert(sizeof(ShortTransfer) == 0x6ec && __builtin_offsetof(ShortTransfer, node) == 0x94 &&
              __builtin_offsetof(ShortTransfer, overlay) == 0xb0 &&
              __builtin_offsetof(ShortTransfer, index) == 0x6e4);
// Short transfers join the list before initialization, even while paused.
int MarkerResource::support_51c650(int side, const Vec *from, const Vec *to, int type, int theme,
                             float radius) {
    ShortTransfer *transfer;
    {
        debug_memory_resource storage;
        std::pmr::polymorphic_allocator<ShortTransfer> pool(&storage);
        transfer = pool.new_object<ShortTransfer>();
    }
    transfer->index = side;
    transfer->owner = &drop_sides[side];
    transfer->node.initialize(transfer);
    transfers.prepend(&transfer->node);
    transfer->support_51c250(side, from, to, type, theme, radius);
    return 0;
}

