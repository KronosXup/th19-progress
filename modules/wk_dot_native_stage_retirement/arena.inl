__forceinline void acquire(Lock &lock) {
    if (enter(&lock) != 0) {
        raise_error(5);
    }
    if (lock.depth == 0x7fffffff) {
        --lock.depth;
        raise_error(6);
    }
}
__forceinline void Lock::lock() { acquire(*this); }
__forceinline void Lock::unlock() noexcept { leave(this); }
__forceinline bool validate_depth(Lock &lock) noexcept {
    const int depth = lock.depth;
    const bool ok = depth != 0x7fffffff;
    if (!ok) {
        lock.depth = depth - 1;
    }
    return ok;
}
__forceinline void StorageLock::lock() {
    if (enter(this) != 0) {
        raise_error(5);
    }
    if (!validate_depth(*this)) {
        raise_error(6);
    }
}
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
    leave(&allocation_guard);
}
void *debug_memory_resource::do_allocate(unsigned bytes, unsigned) {
    ScopedLock guard(allocation_guard);
    return ::operator new(bytes);
}
void debug_memory_resource::do_deallocate(void *p, unsigned, unsigned) { return_storage(p); }
