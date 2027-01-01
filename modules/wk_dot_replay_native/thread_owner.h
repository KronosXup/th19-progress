#pragma once
#include <thread>
struct ThreadOwner {
    std::thread worker;
    unsigned stopping;
    ThreadOwner() noexcept : worker(),stopping(0) {}
    __declspec(dllexport) void detachIfJoinable();
    __declspec(dllexport) void stopDetached();
    __declspec(dllexport) void stopAndJoin();
};
static_assert(sizeof(std::thread)==8 && sizeof(ThreadOwner)==12 &&
              __builtin_offsetof(ThreadOwner,stopping)==8);
