#include "trajectory.h"
namespace {
constexpr unsigned field_colors[]={
    0x808080,0xff0000,0xff8080,0xff00ff,0xff80ff,0x0000ff,0x8080ff,0x0080ff,
    0x80d0ff,0x00ff00,0x80ff80,0xd0ffd0,0xffff00,0xffff80,0xffd080,0xffffff};
constexpr TrajectoryPalette make_palette(int kind) {
    TrajectoryPalette value{};
    auto set=[&](int row,int effect,int hue,bool indexed=false) {
        value.rows[row].field[3]=effect;
        value.rows[row].field[4]=indexed?unsigned(hue):field_colors[hue];
    };
    if (kind<=16 || (kind>=34 && kind<=38)) {
        for(int k=0;k<16;++k)set(k,(kind<2?164:212)+3*k,k,kind==38);
    } else if (kind==17) {
        set(0,224,4);set(1,212,0);set(2,215,1);
    } else if (kind==32 || kind>=46) {
        int hues[]={2,6,10,13};
        for(int k=0;k<4;++k)set(k,284+3*k,hues[k],kind>=46);
    } else if ((kind>=25 && kind<=28) || (kind>=39 && kind<=42)) {
        int hue=kind==25||kind==42?4:kind==26||kind==39?2:kind==27||kind==40?6:13;
        set(0,hue==4?266:hue==2?263:hue==6?269:278,hue);
    } else {
        int hues[]={0,2,4,6,8,10,13,15};
        for(int k=0;k<8;++k)set(k,260+3*k,hues[k]);
    }
    // The sixteen-colour atlases share their flare and secondary sprite strips.
    auto sprites=[&](int row,int main,int flare,int secondary) {
        auto &s=value.rows[row].field;s[0]=main;s[1]=flare;s[2]=secondary;
    };
    if (kind<=16 || (kind>=34 && kind<=38)) {
        constexpr int main16[]{0,0,16,48,64,80,96,112,128,160,176,208,224,240,256,272,288};
        constexpr int later16[]{468,144,192,304,352};
        constexpr int flares[]{0,1,1,2,2,3,3,4,4,5,5,5,6,6,6,7};
        int base=kind<=16?main16[kind]:later16[kind-34];
        for(int i=0;i<16;++i) sprites(i,base+i,kind==38?-1:323+flares[i],336+i);
    } else if(kind==17) {
        sprites(0,320,329,340);sprites(1,321,330,336);sprites(2,322,324,337);
    } else if ((kind>=25 && kind<=28) || (kind>=39 && kind<=42)) {
        for(int i=0;i<16;++i) sprites(i,-1,-1,i==0?0:-1);
    } else if(kind==32 || kind>=46) {
        int base=kind==32?432:596;
        for(int i=0;i<4;++i) sprites(i,base+i,0,0);
    } else {
        constexpr int main8[]{368,376,392,400,408,416,424};
        constexpr int later8[]{444,384,452};
        constexpr int last8[]{568,580,588};
        int base=kind<=24?main8[kind-18]:kind<=31?later8[kind-29]:kind==33?548:last8[kind-43];
        for(int i=0;i<8;++i) sprites(i,base+i,kind==33?0:323+i,0);
    }
    return value;
}
}
extern "C" const TrajectorySpec trajectory_set[48] = {
    {37, make_palette(0), 2.4f, 5, 6, 6, 114},  {38, make_palette(1), 2.4f, 5, 6, 6, 114},  {39, make_palette(2), 2.4f, 5, 6, 6, 114},  {40, make_palette(3), 2.0f, 5, 6, 6, 114},  {41, make_palette(4), 4.0f, 3, 6, 6, 0},  {42, make_palette(5), 4.0f, 3, 6, 6, 0},  {43, make_palette(6), 4.0f, 3, 6, 6, 0},  {44, make_palette(7), 4.0f, 3, 6, 6, 0},
    {45, make_palette(8), 2.4f, 4, 6, 6, 0},  {46, make_palette(9), 2.4f, 4, 6, 6, 0},  {47, make_palette(10), 2.4f, 4, 6, 6, 0},  {48, make_palette(11), 2.8f, 3, 6, 6, 0},  {49, make_palette(12), 2.4f, 4, 6, 6, 0},  {50, make_palette(13), 2.4f, 4, 6, 6, 0},  {51, make_palette(14), 2.4f, 4, 6, 6, 0},  {52, make_palette(15), 2.4f, 4, 6, 6, 0},
    {53, make_palette(16), 4.0f, 3, 6, 6, 0},  {54, make_palette(17), 4.0f, 3, 0, 6, 0},  {74, make_palette(18), 8.5f, 1, 6, 12, 0},  {75, make_palette(19), 8.5f, 1, 6, 12, 0},  {76, make_palette(20), 7.0f, 2, 6, 12, 0},  {77, make_palette(21), 6.0f, 2, 6, 12, 0},  {78, make_palette(22), 7.0f, 2, 6, 12, 0},  {79, make_palette(23), 7.0f, 1, 6, 12, 0},
    {80, make_palette(24), 7.0f, 1, 6, 12, 0},  {110, make_palette(25), 6.0f, 2, 7, 12, 0}, {111, make_palette(26), 6.0f, 2, 8, 12, 0}, {112, make_palette(27), 4.0f, 2, 9, 12, 0}, {113, make_palette(28), 4.0f, 2, 10, 12, 0}, {83, make_palette(29), 10.0f, 1, 6, 12, 0},  {81, make_palette(30), 7.0f, 1, 6, 12, 0},  {84, make_palette(31), 4.0f, 3, 6, 12, 0},
    {82, make_palette(32), 14.0f, 0, 6, 60, 0},  {318, make_palette(33), 12.0f, 2, 6, 60, 0}, {109, make_palette(34), 2.4f, 5, 6, 8, 0}, {55, make_palette(35), 3.2f, 4, 6, 8, 0},  {56, make_palette(36), 3.2f, 4, 6, 8, 0},  {57, make_palette(37), 4.0f, 3, 6, 8, 0},  {161, make_palette(38), 4.0f, 2, 6, 30, 0}, {320, make_palette(39), 4.0f, 3, 6, 12, 0},
    {321, make_palette(40), 4.0f, 3, 6, 12, 0}, {322, make_palette(41), 4.0f, 3, 6, 12, 0}, {323, make_palette(42), 4.0f, 3, 6, 12, 0}, {324, make_palette(43), 5.0f, 2, 6, 12, 0}, {327, make_palette(44), 10.0f, 1, 6, 12, 0}, {328, make_palette(45), 10.0f, 1, 6, 12, 0}, {329, make_palette(46), 28.0f, 0, 6, 60, 0}, {330, make_palette(47), 28.0f, 0, 6, 60, 0}};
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

