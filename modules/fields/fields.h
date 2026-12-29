#pragma once

// Structural views only. The evidence identifies word offsets, not the names of all owners.
struct InputMask {
    unsigned other[2], first, second, common;
    __declspec(dllexport) int f_401a60(unsigned mask) const;
    __declspec(dllexport) int f_40a470(unsigned mask) const;
};

struct Selection {
    int position, other, count;
    int saved_position[16], saved_count[16], depth;
    int excluded[16], wrap, excluded_count;
    __declspec(dllexport) int f_40a670(int target);
    __declspec(dllexport) int f_4d4fa0(int step);
    __declspec(dllexport) void f_4d5040();
    __declspec(dllexport) void f_4d5090();
};
static_assert(sizeof(Selection) == 0xd8);
static_assert(__builtin_offsetof(Selection, depth) == 0x8c);
static_assert(__builtin_offsetof(Selection, excluded) == 0x90);
