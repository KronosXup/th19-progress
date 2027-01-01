// Runtime calls are external. No C++ runtime or game is linked.
#include "arena.h"
#include "lock_ops.h"
extern "C" {
extern Lock stream_guard;
}

// Hold only a successful acquisition. A saturated count must be rolled
// back before reporting error 6, with no further unlock.
class StreamLock {
    Lock &lock;
    bool owned;

  public:
    explicit StreamLock(Lock &v) : lock(v), owned(_Mtx_lock(&v) == _Thrd_result::_Success) {
        if (owned && lock._Count == 0x7fffffff) {
            --lock._Count;
            std::_Throw_Cpp_error(std::_RESOURCE_UNAVAILABLE_TRY_AGAIN);
        }
    }
    bool acquired() const noexcept { return owned; }
    StreamLock(const StreamLock &) = delete;
    StreamLock &operator=(const StreamLock &) = delete;
    ~StreamLock() noexcept {
        if (owned) {
            _Mtx_unlock(&lock);
        }
    }
};

u32 Rng::next() {
    acquire(stream_guard);
    last=advance();
    const u32 value=last%range;
    _Mtx_unlock(&stream_guard);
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
