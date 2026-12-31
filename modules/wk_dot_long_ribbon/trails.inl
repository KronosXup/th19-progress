template <int N>
struct TrailData {
    Point2 points[N];
    u32 colors[N];
    u8 state[8];
    int count;
};
using LongTrail = TrailData<64>;
using ShortTrail = TrailData<20>;
static_assert(__builtin_offsetof(LongTrail, colors) == 0x200 && __builtin_offsetof(LongTrail, count) == 0x308);
static_assert(__builtin_offsetof(ShortTrail, colors) == 0xa0 && __builtin_offsetof(ShortTrail, count) == 0xf8);
template <int N> inline int draw_trail(DrawItem *item) {
    auto *trail = reinterpret_cast<TrailData<N> *>(item->vertices);
    animation->support_4c9dc0(item);
    Vec point;
    item->support_404230(&point);
    support_4c3f40(trail->count, &point, trail->points, trail->colors);
    return 0;
}
__declspec(dllexport) int __cdecl support_4daf00(DrawItem *item) { return draw_trail<64>(item); }
__declspec(dllexport) int __cdecl support_4dc440(DrawItem *item) { return draw_trail<20>(item); }
extern "C" {
__declspec(dllexport) int __cdecl release_trail_3(DrawItem *) { return 0; }
__declspec(dllexport) int __cdecl release_trail_4(DrawItem *) { return 0; }
__declspec(dllexport) int __cdecl idle_action_3(DrawItem *, int) { return 0; }
__declspec(dllexport) int __cdecl idle_action_4(DrawItem *, int) { return 0; }
}

struct TrailHandlers {
    int (__cdecl *draw)(DrawItem *);
    int (__cdecl *release)(DrawItem *);
    int (__cdecl *signal)(DrawItem *, int);
};
extern "C" __declspec(dllexport) const TrailHandlers long_trail_handlers = {
    support_4daf00, release_trail_3, idle_action_3
};
extern "C" __declspec(dllexport) const TrailHandlers short_trail_handlers = {
    support_4dc440, release_trail_4, idle_action_4
};
