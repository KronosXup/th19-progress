#pragma once
extern "C" __declspec(noreturn) void __fastfail(unsigned);
struct Lock {
    unsigned state[11];
    int depth;
};
extern "C" {
extern Lock allocation_guard;
int __cdecl enter(Lock *) noexcept;
int __cdecl leave(Lock *) noexcept;
}
__declspec(noreturn) void __cdecl raise_error(int);
