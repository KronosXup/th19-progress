#include "guard.h"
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
