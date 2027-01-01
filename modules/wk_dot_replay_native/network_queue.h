
#pragma once
#include <deque>
#include <memory_resource>
struct NetworkCommandQueue {
    std::pmr::deque<int> commands;
    NetworkCommandQueue() noexcept = default;
    ~NetworkCommandQueue() noexcept = default;
    __declspec(dllexport) void enqueue(int value);
    int dequeue(int);

};
static_assert(sizeof(NetworkCommandQueue)==0x18 && __builtin_offsetof(NetworkCommandQueue,commands)==0);
