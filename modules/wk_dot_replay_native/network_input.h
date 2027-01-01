#pragma once
struct Input {
    u32 raw, prev_raw, mask_a, mask_b, pressed, released;
    u32 count_a[32], count_b[32], low_repeat[32], count_c[32], low_held[32];
    u32 more[6], mask_ac, tail[3];
    Input() noexcept {reset();}
    __declspec(dllexport) __declspec(noinline) void update();
    __declspec(dllexport) Input* reset() noexcept;
};
static_assert(sizeof(Input)==0x2c0);
