#pragma once
#include "arena.h"
__forceinline void acquire(Lock &lock) {
    if (_Mtx_lock(&lock) != _Thrd_result::_Success) {
        std::_Throw_Cpp_error(std::_RESOURCE_DEADLOCK_WOULD_OCCUR);
    }
    if (lock._Count == 0x7fffffff) {
        --lock._Count;
        std::_Throw_Cpp_error(std::_RESOURCE_UNAVAILABLE_TRY_AGAIN);
    }
}
__forceinline void Lock::lock() { acquire(*this); }
__forceinline void Lock::unlock() noexcept { _Mtx_unlock(this); }
__forceinline bool validate_depth(Lock &lock) noexcept {
    const int depth = lock._Count;
    const bool ok = depth != 0x7fffffff;
    if (!ok) {
        lock._Count = depth - 1;
    }
    return ok;
}
__forceinline void StorageLock::lock() {
    if (_Mtx_lock(this) != _Thrd_result::_Success) {
        std::_Throw_Cpp_error(std::_RESOURCE_DEADLOCK_WOULD_OCCUR);
    }
    if (!validate_depth(*this)) {
        std::_Throw_Cpp_error(std::_RESOURCE_UNAVAILABLE_TRY_AGAIN);
    }
}
