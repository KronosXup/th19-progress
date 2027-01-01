#pragma once
#include <memory_resource>
#include <mutex>
using u8 = unsigned char;
struct Lock : _Mtx_internal_imp_t {
    constexpr Lock() noexcept {
        _Type = _Mtx_try | _Mtx_recursive;
        _Thread_id = -1;
    }
    __forceinline void lock();
    __forceinline void unlock() noexcept;
};
static_assert(sizeof(Lock)==48 && offsetof(Lock,_Count)==44);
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
}
