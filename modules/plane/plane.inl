struct Plane {
    float low, high;
    float color[4];
    union RGBA {
        unsigned word;
        u8 channels[4];
    } packed;
    Plane() = default;
    __forceinline Plane(float x, float y, float b, float g, float r, float a) : packed{} {
        low = x;
        high = y;
        color[0] = b;
        color[1] = g;
        color[2] = r;
        color[3] = a;
        for (int i = 0; i < 4; i++)
            packed.channels[i] = u8(int(color[i]));
    }
    __declspec(noinline) Plane f_40cb10(float factor) const {
        return Plane(factor * low, factor * high, factor * color[0], factor * color[1], factor * color[2],
                     factor * color[3]);
    }
    __declspec(dllexport) Plane f_40cb90(const Plane &rhs) const {
        return Plane(rhs.low + low, rhs.high + high, rhs.color[0] + color[0], rhs.color[1] + color[1],
                     rhs.color[2] + color[2], rhs.color[3] + color[3]);
    }
    __declspec(noinline) Plane *f_40cd50(float x, float y, float b, float g, float r, float a) {
        packed.word = 0;
        low = x;
        high = y;
        color[0] = b;
        color[1] = g;
        color[2] = r;
        color[3] = a;
        for (int i = 0; i < 4; i++)
            packed.channels[i] = u8(int(color[i]));
        return this;
    }
};
struct Angle {
    float value;
    __declspec(noinline) Angle *f_40cc20(float rhs) {
        value = wrap(value - rhs);
        return this;
    }
};
struct FadePlane : Transition<Plane> {
    __forceinline void set(int n, int code, const Plane *begin, const Plane *end) {
        frames = n;
        method = code;
        first = *begin;
        last = *end;
        start(time);
    }
};
struct StageView {
    u8 prefix[0x14c];
    FadePlane range;
    u8 middle[0x394 - 0x1f4];
    Plane actual;
    __declspec(dllexport) __declspec(noinline) void f_40cc90(int duration, int mode, const Plane &end) {
        range.set(duration, mode, &actual, &end);
    }
};
struct Scene {
    unsigned prior[4];
    StageView view;
};
extern "C" {
Scene *stage_view;
}
__declspec(dllexport) void __stdcall f_40f470(int duration, int mode, const Plane &end) {
    stage_view->view.f_40cc90(duration, mode, end);
}
static_assert(sizeof(Plane) == 28 && __builtin_offsetof(StageView, actual) == 0x394);
extern "C" __declspec(dllexport) Plane *compose(Plane *out, float x, float y, float b, float g, float r,
                                                float a) {
    return out->f_40cd50(x, y, b, g, r, a);
}
extern "C" __declspec(dllexport) Angle *subtract(Angle *a, float value) { return a->f_40cc20(value); }
extern "C" __declspec(dllexport) void interpolate_value(Plane *out, const Plane &a, const Plane &b,
                                                        float t) {
    *out = a.f_40cb10(1.f - t).f_40cb90(b.f_40cb10(t));
}
