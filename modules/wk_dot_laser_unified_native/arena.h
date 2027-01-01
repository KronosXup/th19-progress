#pragma once
#include <memory_resource>
using u8 = unsigned char;
struct Lock {
    unsigned state[11];
    int depth;
    inline void lock();
    inline void unlock() noexcept;
};
struct StorageLock : Lock {
    inline void lock();
};
class debug_memory_resource final : public std::pmr::memory_resource {
  public:
    ~debug_memory_resource() override {}
    void *do_allocate(unsigned, unsigned) override;
    void do_deallocate(void *, unsigned, unsigned) override;
    bool do_is_equal(const std::pmr::memory_resource &) const noexcept override { return true; }
};
struct CurveMutexSet {StorageLock entries[2]; __declspec(noinline) Lock *select(unsigned index);};
extern "C" CurveMutexSet curve_slot_mutexes;
inline StorageLock& allocation_mutex(){return curve_slot_mutexes.entries[1];}
inline Lock& chain_mutex(){return curve_slot_mutexes.entries[0];}
extern "C" {



extern u8 lock_depth, synchronize;
int __cdecl enter(Lock *) noexcept;
int __cdecl leave(Lock *) noexcept;
}

extern "C" __declspec(noreturn) void __cdecl raise_error(int);

// The guards share one release operation. Both lock kinds use the same
// underlying runtime. Only the validation expression differs.
class ScopedLock {
    Lock &value;

  public:
    template <class Kind> inline explicit ScopedLock(Kind &lock) : value(lock) { lock.lock(); }
    inline ~ScopedLock() noexcept { value.unlock(); }
    ScopedLock(const ScopedLock &) = delete;
    ScopedLock &operator=(const ScopedLock &) = delete;
};
