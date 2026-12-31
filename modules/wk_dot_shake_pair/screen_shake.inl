static inline unsigned direction() { return rng4.next() % 3; }
struct ScreenEffect {
    u8 task[0x18];
    int alpha, duration, first, second, last, phase;
    Clock age;
    int side;
};
static_assert(__builtin_offsetof(ScreenEffect, age) == 0x30 &&
              __builtin_offsetof(ScreenEffect, side) == 0x44);
__declspec(dllexport) int __cdecl f_4ba010(ScreenEffect *p) {
    if (effect_stop)
        return 7;
    if (!pause_state || ((pause_state->flags >> 2 | pause_state->flags) & 1) || (pause_state->flags & 0x72))
        return 1;
    p->age++;
    float gain;
    if (p->age.current < p->first)
        gain = p->age.fraction / float(p->first);
    else if (p->age.current < p->first + p->second)
        gain = 1.f;
    else {
        const unsigned total = unsigned(p->first) + unsigned(p->second) + unsigned(p->last);
        if (p->age.current >= int(total))
            return 7;
        gain = (float(total) - p->age.fraction) / float(unsigned(p->last));
    }
    const float amplitude = float(p->duration) * gain;
    switch (direction()) {
    default:
    case 0:
        graphics.views[3].offset[p->side].x = 0.f;
        graphics.views[1].offset[p->side].x = 0.f;
        break;
    case 1:
        graphics.views[3].offset[p->side].x = amplitude;
        graphics.views[1].offset[p->side].x = amplitude * text_scale;
        break;
    case 2:
        graphics.views[3].offset[p->side].x = -amplitude;
        graphics.views[1].offset[p->side].x = -amplitude * text_scale;
        break;
    }
    switch (direction()) {
    default:
    case 0:
        graphics.views[3].offset[p->side].y = 0.f;
        graphics.views[1].offset[p->side].y = 0.f;
        break;
    case 1:
        graphics.views[3].offset[p->side].y = amplitude;
        graphics.views[1].offset[p->side].y = amplitude * text_scale;
        break;
    case 2:
        graphics.views[3].offset[p->side].y = -amplitude;
        graphics.views[1].offset[p->side].y = -amplitude * text_scale;
        break;
    }

    return 1;
}
__declspec(dllexport) int __cdecl f_4ba250(ScreenEffect *p) {
    if (effect_stop)
        return 7;
    p->age++;
    if (p->age.current >= p->duration)
        return 7;
    const float delta=float(p->second-p->first)*p->age.fraction/float(p->duration);
    const float amplitude=float(p->first)+delta;
    // Only the shared, unscaled horizontal component changes sign in case 2.
    switch (direction()) {
    default:
    case 0:
        graphics.views[3].offset[2].x = 0.f;
        graphics.views[1].offset[p->side].x = 0.f;
        graphics.views[0].offset[p->side].x = 0.f;
        graphics.views[2].offset[p->side].x = 0.f;
        break;
    case 1:{
        graphics.views[3].offset[2].x = amplitude;
        const float scaled=amplitude*text_scale;
        graphics.views[1].offset[p->side].x=scaled;
        graphics.views[0].offset[p->side].x=scaled;
        graphics.views[2].offset[p->side].x=scaled;
        break;
    }
    case 2:{
        graphics.views[3].offset[2].x = -amplitude;
        const float scaled=amplitude*text_scale;
        graphics.views[1].offset[p->side].x=scaled;
        graphics.views[0].offset[p->side].x=scaled;
        graphics.views[2].offset[p->side].x=scaled;
        break;
    }
    }
    switch (direction()) {
    default:
    case 0:
        graphics.views[1].offset[p->side].y = 0.f;
        graphics.views[3].offset[2].y = 0.f;
        graphics.views[0].offset[p->side].y = 0.f;
        graphics.views[2].offset[p->side].y = 0.f;
        break;
    case 1:{
        graphics.views[3].offset[2].y = amplitude;
        const float scaled=amplitude*text_scale;
        graphics.views[1].offset[p->side].y=scaled;
        graphics.views[0].offset[p->side].y=scaled;
        graphics.views[2].offset[p->side].y=scaled;
        break;
    }
    case 2:{
        graphics.views[3].offset[2].y = -amplitude;
        const float scaled=-amplitude*text_scale;
        graphics.views[1].offset[p->side].y=scaled;
        graphics.views[0].offset[p->side].y=scaled;
        graphics.views[2].offset[p->side].y=scaled;
        break;
    }
    }

    return 1;
}
