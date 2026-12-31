#include "trajectory.h"
static __forceinline void start_curve(VectorLine &l, int n, const Vec &f, const Vec &v) {
    l.frames = n;
    l.method = 8;
    l.first = f;
    l.last = v;
}
static __forceinline void place_curve(VectorLine &path, int duration, const Vec &p0, const Vec &p1) {
    path.frames = duration;
    path.method = 8;
    path.first = p0;
    path.last = p1;
}
struct Embedded : Arc {
    __declspec(dllexport) int support_53bd80(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 60 + rng1.support_401960() % 100;
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        start_curve(path, duration, start_pos.pos, end_pos);
        path.a = {rng1.delta(100.f), -400.f, 0.f};
        path.b = {rng1.delta(100.f), 100.f, 0.f};
        start(path.time);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        overlay.callback = 5;
        drop_sides[binding.index].view->items->instantiate_overlay(&overlay,
                                                        trajectory_set[parameters.mode_flags].animation);
        float m = magnification;
        float w = m * .8f;
        float height = m * .8f;
        overlay.stretch.x = w;
        overlay.stretch.y = height;
        overlay.size_dirty = 1;
        overlay.red = 128;
        overlay.green = 128;
        overlay.blue = 255;
        overlay.alpha_value = 128;
        return 0;
    }
    __declspec(dllexport) int support_53d280(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 60 + rng1.support_401960() % 100;
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = -400.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = 100.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        place_curve(path, duration, start_pos.pos, end_pos);
        auto &outgoing = path.a;
        outgoing = begin;
        auto &incoming = path.b;
        incoming = end;
        start(path.time);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        drop_sides[binding.index].view->items->instantiate_overlay(&overlay, 63);
        float m = magnification;
        float w = m * .8f;
        float height = m * .8f;
        overlay.stretch.x = w;
        overlay.stretch.y = height;
        overlay.size_dirty = 1;
        overlay.red = 128;
        overlay.green = 128;
        overlay.blue = 255;
        overlay.alpha_value = 128;
        return 0;
    }
    __declspec(dllexport) int support_4186e0(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 80 + rng1.support_401960() % 80;
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = 200.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = -300.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        place_curve(path, duration, start_pos.pos, end_pos);
        auto &outgoing = path.a;
        outgoing = begin;
        auto &incoming = path.b;
        incoming = end;
        start(path.time);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        drop_sides[binding.index].view->items->instantiate_overlay(&overlay, 61);
        return 0;
    }
    __declspec(dllexport) int support_53f2c0(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 60 + rng1.support_401960() % 100;
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = -400.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = 100.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        place_curve(path, duration, start_pos.pos, end_pos);
        auto &outgoing = path.a;
        outgoing = begin;
        auto &incoming = path.b;
        incoming = end;
        start(path.time);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        drop_sides[1 - binding.index].focus_gate->effects->instantiate_overlay(&overlay, 17);
        return 0;
    }
    __declspec(dllexport) int support_41af40(const Settings *input) {
        support_417710(input);
        assign_time(age, 0);
        duration = 60 + rng1.support_401960() % 100;
        original = input->to;
        convert(start_pos.pos, input->from, input->side);
        convert(end_pos, input->to, 1 - input->side);
        Vec begin, end;
        begin.x = rng1.delta(100.f);
        begin.y = -400.f;
        begin.z = 0.f;
        end.x = rng1.delta(100.f);
        end.y = 100.f;
        end.z = 0.f;
        if (input->override_tangents) {
            begin = input->tangent_a;
            end = input->tangent_b;
        }
        place_curve(path, duration, start_pos.pos, end_pos);
        auto &outgoing = path.a;
        outgoing = begin;
        auto &incoming = path.b;
        incoming = end;
        start(path.time);
        overlay.support_404cf0();
        overlay.actor_data = &parameters;
        drop_sides[1 - binding.index].focus_gate->effects->instantiate_overlay(&overlay, 11);
        return 0;
    }
};

struct ShortTransfer {
    Timer age;
    int duration;
    Vec start_pos, end_pos, original;
    VectorLine path;
    BindingLink node;
    unsigned selection, color;
    float size;
    Object overlay;
    __declspec(dllexport) int support_51c250(int side, const Vec *from, const Vec *to, int type, int theme,
                                       float radius) {
        if (pause_state->flags & 0x80000)
            return 0;
        assign_time(age, 0);
        duration = 60 + rng1.support_401960() % 100;
        original = *to;
        Arc::convert(start_pos, *from, side);
        Arc::convert(end_pos, *to, 1 - side);
        start_curve(path, duration, start_pos, end_pos);
        path.a = {rng1.delta(100.f), -400.f, 0.f};
        path.b = {rng1.delta(100.f), 100.f, 0.f};
        start(path.time);
        selection = type;
        color = theme;
        size = radius;
        if (size > 6.f)
            size = 6.f;
        overlay.support_404cf0();
        overlay.callback = 4;
        overlay.actor_data = this;
        drop_sides[side].view->items->instantiate_overlay(&overlay, trajectory_set[type].animation);
        float m = magnification;
        float w = m * .8f;
        float y = m * .8f;
        overlay.stretch.x = w;
        overlay.stretch.y = y;
        overlay.size_dirty = 1;
        overlay.red = 128;
        overlay.green = 128;
        overlay.blue = 255;
        overlay.alpha_value = 128;
        return 0;
    }
};
static_assert(__builtin_offsetof(ShortTransfer, selection) == 0xa4 &&
              __builtin_offsetof(ShortTransfer, overlay) == 0xb0);
static_assert(__builtin_offsetof(Object, blue) == 0x4ac && __builtin_offsetof(Object, callback) == 0x610);