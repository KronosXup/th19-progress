extern "C" {
extern float game_speed;
extern float *speed_slots[];
double __cdecl runtime_abs(double);
}
template <class Clock> inline void apply_step(Clock &clock, float delta, float start) {
    clock.current = static_cast<int>(start + delta);
    clock.fraction = start + delta;
}

void Timer::operator++(int) {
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
