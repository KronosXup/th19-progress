#pragma once
extern "C" __declspec(noreturn) void __fastfail(unsigned);
struct Lock {
    unsigned state[11];
    int depth;
    inline void lock();
    inline void unlock() noexcept;
};
extern "C" {
extern Lock pair_lock, task_lock;
int __cdecl enter(Lock *) noexcept;
int __cdecl leave(Lock *) noexcept;
}
__declspec(noreturn) void __cdecl raise_error(int);
