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
    if (o.post || (o.flags & 0x80)) unsupported();
    if (o.flags & 0x8000) o.support_4bd4b0();
    if(o.camera) o.world+=camera_motion;
    o.support_4bc9a0();
    o.support_4bcbc0();
}
} // namespace Script

void Object::support_4bcbc0() {
    using Script::write_segment; using Script::unsupported;
    Object &o=*this;
    const bool local=o.style==24 || o.style==25;
    if(!local && o.style!=9 && o.style!=13 && o.style!=14) return;
    int n = o.integers[0];
    if (!o.buffer || n < 2 || n > 146 || o.size != n*2*(local ? sizeof(StripPoint) : sizeof(SamplePoint)))
        unsupported();
    unsigned main_color = unsigned(o.blue) | (unsigned(o.green) << 8) | (unsigned(o.red) << 16) |
                          (unsigned(o.alpha_value) << 24);
    unsigned other = unsigned(o.blue2) | (unsigned(o.green2) << 8) | (unsigned(o.red2) << 16) |
                     (unsigned(o.alpha2) << 24);
    unsigned shade = o.secondary_color_mode ? other : main_color;
    if(local) {
        auto *dest=static_cast<StripPoint *>(o.buffer);
        o.flags &= ~0x20000u;
        float angle=Math::normalized(o.values[3]-o.values[0]*.5f);
        const float da=o.values[0]/float(n-1), dv=float(o.integers[1])/float(n-1);
        const bool flat=o.style==25;
        const float half_width=o.values[1]*.5f;
        const float height=flat ? 0.f : half_width;
        const float r0=flat ? o.values[2]-half_width : o.values[2];
        const float r1=flat ? o.values[2]+half_width : o.values[2];
        float v=0.f;
        for(int j=0;j<n;++j) {
            double cosine=runtime_cos(double(angle)),sine=runtime_sin(double(angle));
            *dest++={float(cosine*r0),height,float(sine*r0),shade,o.scroll.x+o.x0,v+o.scroll.y};
            *dest++={float(cosine*r1),-height,float(sine*r1),shade,o.scroll.x+o.x1,v+o.scroll.y};
            angle=Math::wrap(angle+da);
            v+=dv;
        }
        return;
    }
    auto *values = static_cast<SamplePoint *>(o.buffer);
    bool closed = o.style == 9;
    float step = (closed ? pi * 2.f : o.angle.x) / float(n - 1);
    float dv = float(o.integers[1]) / float(n - 1);
    float theta = closed ? o.angle.z : Math::normalized(o.style==13 ? o.angle.z-o.angle.x*.5f : o.angle.z);
    Vec center{};
    o.support_404230(&center);
    o.flags &= ~0x20000u;
    float outer = o.stretch.x * .5f + o.stretch.y;
    float inner = o.stretch.y - o.stretch.x * .5f;
    if (o.related && !(o.flags & 0x100)) {
        outer *= o.related->stretch.x;
        inner *= o.related->stretch.y;
    }
    if (o.scale == 1) {
        outer *= magnification;
        inner *= magnification;
    } else if (o.scale == 2) {
        outer *= magnification * .5f;
        inner *= magnification * .5f;
    }
    float v = 0.f;
    int end = closed ? n - 1 : n;
    for (int i = 0; i < end; i++) {
        write_segment(values[2 * i], center, outer, theta, closed ? main_color : shade, o.scroll.x + o.x0,
                      v + o.scroll.y);
        write_segment(values[2 * i + 1], center, inner, theta, shade, o.scroll.x + o.x1, v + o.scroll.y);
        theta = Math::wrap(theta + step);
        v += dv;
    }
    if (closed) {
        values[2 * end] = values[0];
        values[2 * end + 1] = values[1];
        values[2 * end].v = values[2 * end + 1].v = v + o.scroll.y;
    }
}
