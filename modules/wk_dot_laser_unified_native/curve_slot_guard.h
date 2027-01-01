#pragma once
#include "arena.h"
struct CurveSlotGuard {
    Lock *held;
    __declspec(noinline) CurveSlotGuard *acquire(Lock *value);
    __declspec(noinline) void finish();
};
