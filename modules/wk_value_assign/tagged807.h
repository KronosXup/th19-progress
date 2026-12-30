#pragma once
namespace tagged807 {
struct Value {
    unsigned char prefix[0x10];
    unsigned char inline_value[8];
    void *data;
    unsigned inline_count;
    unsigned *extra_counts;
    unsigned char tag, subtag, other[2];
    unsigned rank;
    unsigned char kind() const;
    unsigned dimensions() const;
    unsigned *extents();
    void *address();
    __declspec(dllexport) Value *assign_integer(const Value *);
    template <unsigned char Tag> inline Value *assign_if(const Value *);
    __declspec(dllexport) int f_449100();
    __declspec(dllexport) unsigned char f_449270();
    __declspec(dllexport) Value *f_438e40(const Value *);
    __declspec(dllexport) Value *f_435a90(const Value *);
    __declspec(dllexport) Value *f_43da90(const Value *);
    __declspec(dllexport) Value *f_447d70(const Value *);
    __declspec(dllexport) Value *f_448300(const Value *);
    __declspec(dllexport) Value *f_448330(const Value *);
    void release_storage(void *, unsigned);
    void initialize(const void *, unsigned char, unsigned char, unsigned, const unsigned *,
                    unsigned char);
    __declspec(dllexport) void f_43a3e0(const void *, unsigned char, unsigned char, unsigned,
                                        unsigned char);
    __declspec(dllexport) void f_43a410(const void *, unsigned char, unsigned char, unsigned,
                                        const unsigned *, unsigned char);
    __declspec(dllexport) void f_43a440(const void *, unsigned char, unsigned char, unsigned char);
    __declspec(dllexport) void f_43a640();
    __declspec(dllexport) void f_43a660(unsigned char);
};
static_assert(__builtin_offsetof(Value, tag) == 0x24);
} // namespace tagged807
