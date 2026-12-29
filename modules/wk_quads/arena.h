#pragma once
#include <memory_resource>
using u8 = unsigned char;
struct Lock {
    unsigned state[11];
    int depth;
    __forceinline void lock();
    __forceinline void unlock() noexcept;
};
struct StorageLock : Lock {
    __forceinline void lock();
};
class debug_memory_resource final : public std::pmr::memory_resource {
  public:
    ~debug_memory_resource() override {}
    void *do_allocate(unsigned, unsigned) override;
    void do_deallocate(void *, unsigned, unsigned) override;
    bool do_is_equal(const std::pmr::memory_resource &) const noexcept override { return true; }
};
extern "C" {

extern Lock chain_lock;
extern StorageLock allocation_guard;
extern u8 lock_depth, synchronize;
int __cdecl enter(Lock *) noexcept;
int __cdecl leave(Lock *) noexcept;
}

__declspec(noreturn) void __cdecl raise_error(int);
