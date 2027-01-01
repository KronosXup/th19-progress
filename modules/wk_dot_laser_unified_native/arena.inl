inline void acquire(Lock &lock) {
    if (enter(&lock) != 0) {
        raise_error(5);
    }
    if (lock.depth == 0x7fffffff) {
        --lock.depth;
        raise_error(6);
    }
}
inline void Lock::lock() { acquire(*this); }
inline void Lock::unlock() noexcept { leave(this); }
inline bool validate_depth(Lock &lock) noexcept {
    const int depth = lock.depth;
    const bool ok = depth != 0x7fffffff;
    if (!ok) {
        lock.depth = depth - 1;
    }
    return ok;
}
inline void StorageLock::lock() {
    if (enter(this) != 0) {
        raise_error(5);
    }
    if (!validate_depth(*this)) {
        raise_error(6);
    }
}
inline void return_storage(void *p) {
    acquire(allocation_mutex());
    ::operator delete(p);
    leave(&allocation_mutex());
}
void *debug_memory_resource::do_allocate(unsigned bytes, unsigned) {
    ScopedLock guard(allocation_mutex());
    return ::operator new(bytes);
}
void debug_memory_resource::do_deallocate(void *p, unsigned, unsigned) { return_storage(p); }
