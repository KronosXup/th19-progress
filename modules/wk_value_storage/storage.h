#pragma once
namespace script {
union Scalar {
    unsigned char byte;
    short part;
    int word;
    long long wide;
    float real;
    double number;
};
struct Value {
    unsigned char prefix[0x10];
    Scalar local;
    void *data;
    unsigned inline_count;
    unsigned *extra_counts;
    unsigned char tag, subtag, reserved[2];
    unsigned rank;
    unsigned char kind() const;
    unsigned dimensions() const;
    unsigned *extents();
    void *address();
    void clone(const void *, void **, unsigned);
    __declspec(dllexport) void store(const void *p);
    __declspec(dllexport) void f_43a5b0(const unsigned *counts, unsigned depth);
    __declspec(dllexport) void f_43a670(const void *, unsigned char, unsigned char, unsigned,
                                        const unsigned *, unsigned char);
    __declspec(dllexport) void *f_449140();
};
struct IntTree {
    __declspec(dllexport) void *copy(void *, const void *input, const unsigned *lengths, unsigned char type,
                                     unsigned depth, unsigned level);
};
static_assert(sizeof(Scalar) == 8 && __builtin_offsetof(Value, local) == 0x10 &&
              __builtin_offsetof(Value, tag) == 0x24 && __builtin_offsetof(Value, rank) == 0x28);
} // namespace script
