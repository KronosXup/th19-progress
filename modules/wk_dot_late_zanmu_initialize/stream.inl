#include "arena.h"
extern "C" Lock stream_guard;
// Hold only a successful acquisition. A saturated count must be rolled
// back before reporting error 6, with no further unlock.
class StreamLock {
    Lock &lock;
    bool owned;

  public:
    explicit StreamLock(Lock &v) : lock(v), owned(enter(&v) == 0) {
        if (owned && lock.depth == 0x7fffffff) {
            --lock.depth;
            raise_error(6);
        }
    }
    bool acquired() const noexcept { return owned; }
    void require() const {
        if (!acquired())
            raise_error(5);
    }
    StreamLock(const StreamLock &) = delete;
    StreamLock &operator=(const StreamLock &) = delete;
    ~StreamLock() noexcept {
        if (owned) {
            leave(&lock);
        }
    }
};

inline u32 Rng::draw() noexcept {
    last = advance();
    return last % range;
}
u32 Rng::next() {
    StreamLock hold(stream_guard);
    hold.require();
    return draw();
}
unsigned short Rng::support_401960() {
    const ScopedLock lock(stream_guard);
    last = advance();
    return static_cast<unsigned short>(last);
}
float Rng::unit() {
    const float value = float(next());
    const float denominator = float(range) / 2.f - 1.f;
    return value / denominator - 1.f;
}

template <u32 count> inline u32 Rng::choose() {
    static_assert(count > 0);
    auto sample = [this]() {
        StreamLock hold(stream_guard);
        hold.require();
        return draw();
    };
    return sample() % count;
}
u32 Rng::bounded(u32 n) {
    return n ? next() % n : 0;
}
float Rng::symmetric(float r) {
    const float v = float(next());
    float half = float(range) / 2.0f;
    float denom = half - 1.0f;
    return (v / denom - 1.0f) * r;
}
float Rng::scaled(float r) {
    const float v = float(next());
    return v / (float(range) - 1.0f) * r;
}
