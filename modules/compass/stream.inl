// Runtime calls are external. No C++ runtime or game is linked.
#include "arena.h"
extern "C" {
extern Lock stream_guard;
int __cdecl enter(Lock *) noexcept;
int __cdecl leave(Lock *) noexcept;
__declspec(noreturn) void __cdecl raise_error(int);
}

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
    StreamLock(const StreamLock &) = delete;
    StreamLock &operator=(const StreamLock &) = delete;
    ~StreamLock() noexcept {
        if (owned) {
            leave(&lock);
        }
    }
};

u32 Rng::next() {
    StreamLock hold(stream_guard);
    if (!hold.acquired()) {
        raise_error(5);
    }
    last = advance();
    const u32 value = last % range;
    return value;
}
u32 Rng::bounded(u32 n) { return n ? next() % n : 0; }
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

float Rng::unit() {
    const float v = float(next());
    const float denom = float(range) / 2.f - 1.f;
    return v / denom - 1.f;
}
