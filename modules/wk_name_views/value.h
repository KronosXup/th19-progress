#pragma once
namespace script {
struct Value {
    unsigned char prefix[0x10];
    unsigned char inline_value[8];
    void *data;
    unsigned inline_count;
    unsigned *extra_counts;
    unsigned char tag, subtag, other[2];
    unsigned rank;

    __declspec(dllexport) unsigned char f_439e00() const;
    __declspec(dllexport) void *f_439e10();
    __declspec(dllexport) void *f_439e30();
    __declspec(dllexport) unsigned f_439e50() const;
    __declspec(dllexport) unsigned *f_439e60();
    __declspec(dllexport) unsigned char f_439e70() const;
    __declspec(dllexport) void *f_449040();
    __declspec(dllexport) void *f_449070();
    __declspec(dllexport) void *f_4490a0();
    __declspec(dllexport) void *f_4490d0();
    __declspec(dllexport) int read_integer();
    __declspec(dllexport) unsigned char read_octet();
};
static_assert(__builtin_offsetof(Value, data) == 0x18 &&
              __builtin_offsetof(Value, inline_count) == 0x1c);
static_assert(__builtin_offsetof(Value, extra_counts) == 0x20 &&
              __builtin_offsetof(Value, tag) == 0x24);
static_assert(__builtin_offsetof(Value, rank) == 0x28);
} // namespace script
