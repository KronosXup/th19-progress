#include "segments.inl"
// Active resource operations on the prevalidated numeric subset.
// The raw stream, selector bits, timing and branch destinations are never rewritten by the driver.
extern "C" double __cdecl runtime_cos(double);
void Object::support_4bd4b0() {
    if (spin.x != 0.f) {
        angle.x = support_404320(angle.x, game_speed.rate * spin.x);
        rotate_dirty = 1;
    }
    if (spin.y != 0.f) {
        angle.y = support_404320(angle.y, game_speed.rate * spin.y);
        rotate_dirty = 1;
    }
    if (spin.z != 0.f) {
        angle.z = support_404320(angle.z, game_speed.rate * spin.z);
        rotate_dirty = 1;
    }
    if (grow.y != 0.f) {
        stretch.y += game_speed.rate * grow.y;
        size_dirty = 1;
    }
    if (grow.x != 0.f) {
        stretch.x += game_speed.rate * grow.x;
        size_dirty = 1;
    }
    if (u != 0.f) {
        scroll.x += game_speed.rate * u;
        if (scroll.x >= 2.f)
            scroll.x -= 2.f;
        else if (scroll.x < 0.f)
            scroll.x += 2.f;
    }
    if (v != 0.f) {
        scroll.y += game_speed.rate * v;
        if (scroll.y >= 2.f)
            scroll.y -= 2.f;
        else if (scroll.y < 0.f)
            scroll.y += 2.f;
    }
}
namespace Script {
template <class TweenType, class Value>
void begin(TweenType &t, int frames, int method, const Value &first, const Value &last) {
    t.frames = frames;
    t.method = method;
    t.current = t.first = first;
    t.last = last;
    start(t.time);
}
void bits(Object &o, unsigned mask, int value) {
    if (value)
        o.flags |= mask;
    else
        o.flags &= ~mask;
}
Vec read_vec(Command &cmd, Object &o, unsigned index) {
    Vec p;
    p.x = cmd.number(o, index);
    p.y = cmd.number(o, index + 1);
    p.z = cmd.number(o, index + 2);
    return p;
}
void finish(Object &o) {
    if (o.post || o.camera || (o.flags & 0x80) || o.style == 13 || o.style == 24 || o.style == 25)
        unsupported();
    if (o.flags & 0x8000)
        o.support_4bd4b0();
    o.support_4bc9a0();
    if (o.style == 9 || o.style == 14)
        update_segments(o);
}
} // namespace Script
