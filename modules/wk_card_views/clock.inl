void Global::set(float n) { rate = n; }
void Clock::set(int n) { assign(n); }
void Clock::restore(const Clock &s) { assign(s.current); }
float Object::ancestor_delay() {
    if (parent && !(flags & 256))
        return parent->ancestor_delay();
    return delay;
}
template <class Clock> inline void apply_step(Clock &clock, float delta, float start) {
    clock.current = static_cast<int>(start + delta);
    clock.fraction = start + delta;
}

void Clock::shift(float n) {
    previous = current;
    fraction += n;
    current = static_cast<int>(fraction);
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
template <class Timer> inline void advance_fraction(Timer &timer, float d) {
    if (timer.slot >= 1) {
        timer.slot = 0;
    }
    float *s = speed_slots[timer.slot];
    timer.previous = timer.current;
    if (s && !(*s > 0.99f && *s < 1.01f)) {
        d *= *s;
    }
    timer.fraction += d;
    timer.current = int(timer.fraction);
}
void Clock::move(float d) { advance_fraction(*this, d); }
void Clock::tick() {
    if (slot >= 1) {
        slot = 0;
    }
    float *s = speed_slots[slot];
    previous = current;
    if (s && !(*s > 0.99f && *s < 1.01f)) {
        apply_step(*this, *s, fraction);
    } else {
        current = int(unsigned(current) + 1u);
        fraction += 1.0f;
    }
}
extern "C" __declspec(dllexport) void scale_step(Clock *t, float d) { t->move(d); }

extern "C" __declspec(dllexport) void update_speed(float value) { game_speed.set(value); }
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
