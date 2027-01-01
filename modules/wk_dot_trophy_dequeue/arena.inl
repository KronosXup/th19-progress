#include "lock_ops.h"
// The guards share one release operation. Both lock kinds use the same
// underlying runtime. Only the validation expression differs.
class ScopedLock {
    Lock &value;

  public:
    template <class Kind> __forceinline explicit ScopedLock(Kind &lock) : value(lock) { lock.lock(); }
    __forceinline ~ScopedLock() noexcept { value.unlock(); }
    ScopedLock(const ScopedLock &) = delete;
    ScopedLock &operator=(const ScopedLock &) = delete;
};
__forceinline void return_storage(void *p) {
    acquire(allocation_guard);
    ::operator delete(p);
    _Mtx_unlock(&allocation_guard);
}
void *debug_memory_resource::do_allocate(unsigned bytes, unsigned) {
    ScopedLock guard(allocation_guard);
    return ::operator new(bytes);
}
void debug_memory_resource::do_deallocate(void *p, unsigned, unsigned) { return_storage(p); }
