
#pragma once
#include <deque>
#include <memory_resource>
struct NetworkCommandQueue {
    std::pmr::deque<int> commands;
    NetworkCommandQueue() = default;
    ~NetworkCommandQueue() = default;
    __declspec(dllexport) void enqueue(int value);
    __declspec(dllexport) int dequeue(int);

};
static_assert(sizeof(NetworkCommandQueue)==0x18 && __builtin_offsetof(NetworkCommandQueue,commands)==0);
