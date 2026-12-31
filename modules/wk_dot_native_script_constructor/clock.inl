extern "C" float *speed_slots[1] = {&motion_scale};
void Clock::set(int n) { assign(n); }
template <class Clock> inline void apply_step(Clock &clock, float delta, float start) {
    clock.current = static_cast<int>(start + delta);
    clock.fraction = start + delta;
}

void Clock::operator--(int) {
    if (slot >= 1) {
        slot = 0;
    }
    float *s = speed_slots[slot];
    previous = current;
    if (s && !(*s > 0.99f && *s < 1.01f)) {
        float d = *s * -1.0f;
        fraction = d + fraction;
        current = int(fraction);
    } else {
        fraction -= 1.0f;
        current = int(fraction);
    }
}
void Clock::operator++(int) {
    if (slot >= 1) {
        slot = 0;
    }
    float *s = speed_slots[slot];
    previous = current;
    if (s) {
        if (*s > 0.99f && *s < 1.01f) {
            current = int(unsigned(current) + 1u);
            fraction += 1.0f;
        } else {
            apply_step(*this, *s, fraction);
        }
        return;
    }
    current = int(unsigned(current) + 1u);
    fraction += 1.0f;
}
