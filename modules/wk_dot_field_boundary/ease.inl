extern "C" double __cdecl runtime_sin(double);
__forceinline float square(float a) { return a * a; }
__forceinline float cube(float a) { return a * a * a; }
__forceinline float fourth(float a) { return a * a * a * a; }
__forceinline float overshoot(float x, float p) {
    return (square(x - p) / square(1.f - p) - square(p) / square(1.f - p)) /
           (1.f - square(p) / square(1.f - p));
}
__declspec(noinline) float support_4d5e10(int mode, float elapsed, float duration) {
    if (duration == 0.f)
        return 1.f;
    float t = elapsed / duration;
    switch (mode) {
    case 1:
        return square(t);
    case 2:
        return cube(t);
    case 3:
        return fourth(t);
    case 4:
        return 1.f - square(1.f - t);
    case 5:
        return 1.f - cube(1.f - t);
    case 6:
        return 1.f - fourth(1.f - t);
    case 9:
        t *= 2.f;
        return t < 1.f ? square(t) / 2.f : (2.f - square(2.f - t)) / 2.f;
    case 10:
        t *= 2.f;
        return t < 1.f ? cube(t) / 2.f : (2.f - cube(2.f - t)) / 2.f;
    case 11:
        t *= 2.f;
        return t < 1.f ? fourth(t) / 2.f : (2.f - fourth(2.f - t)) / 2.f;
    case 12:
        t *= 2.f;
        return t < 1.f ? .5f - square(1.f - t) / 2.f : .5f + square(t - 1.f) / 2.f;
    case 13:
        t *= 2.f;
        return t < 1.f ? .5f - cube(1.f - t) / 2.f : .5f + cube(t - 1.f) / 2.f;
    case 14:
        t *= 2.f;
        return t < 1.f ? .5f - fourth(1.f - t) / 2.f : .5f + fourth(t - 1.f) / 2.f;
    case 15:
        return 0.f;
    case 16:
        return 1.f;
    case 18:
        return float(runtime_sin(t * pi / 2.f));
    case 19:
        return 1.f - float(runtime_sin(t * pi / 2.f + pi / 2.f));
    case 20:
        t *= 2.f;
        return t < 1.f ? float(runtime_sin(t * pi / 2.f)) / 2.f
                       : .5f + (1.f - float(runtime_sin(t * pi / 2.f))) / 2.f;
    case 21:
        t *= 2.f;
        return t < 1.f ? (1.f - float(runtime_sin(t * pi / 2.f + pi / 2.f))) / 2.f
                       : .5f + float(runtime_sin((t - 1.f) * pi / 2.f)) / 2.f;
    case 22:
        return overshoot(t, .25f);
    case 23:
        return overshoot(t, .3f);
    case 24:
        return overshoot(t, .35f);
    case 25:
        return overshoot(t, .38f);
    case 26:
        return overshoot(t, .4f);
    case 27:
        return 1.f - overshoot(1.f - t, .25f);
    case 28:
        return 1.f - overshoot(1.f - t, .3f);
    case 29:
        return 1.f - overshoot(1.f - t, .35f);
    case 30:
        return 1.f - overshoot(1.f - t, .38f);
    case 31:
        return 1.f - overshoot(1.f - t, .4f);
    case 0:
    case 7:
    case 8:
    case 17:
    default:
        return t;
    }
}
extern "C" __declspec(dllexport) float evaluate_curve(int mode, float elapsed, float duration) {
    return support_4d5e10(mode, elapsed, duration);
}
