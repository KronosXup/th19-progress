#pragma once
#include "lock_ops.h"
class ScopedLock {
    Lock &value;

  public:
    template <class Kind> __forceinline explicit ScopedLock(Kind &lock) : value(lock) { lock.lock(); }
    __forceinline ~ScopedLock() noexcept { value.unlock(); }
    ScopedLock(const ScopedLock &) = delete;
    ScopedLock &operator=(const ScopedLock &) = delete;
};
