#pragma once
namespace tagged807 {
struct Value {
    unsigned char prefix[0x18];
    void* data;
    unsigned inline_count;
    unsigned* extra_counts;
    unsigned char tag,subtag,other[2];
    unsigned rank;
    void release_storage(void*,unsigned);
    void initialize(const void*,unsigned char,unsigned char,unsigned,const unsigned*,unsigned char);
    __declspec(dllexport) void f_43a3e0(const void*,unsigned char,unsigned char,unsigned,unsigned char);
    __declspec(dllexport) void f_43a410(const void*,unsigned char,unsigned char,unsigned,const unsigned*,unsigned char);
    __declspec(dllexport) void f_43a440(const void*,unsigned char,unsigned char,unsigned char);
    __declspec(dllexport) void f_43a640();
    __declspec(dllexport) void f_43a660(unsigned char);
};
static_assert(__builtin_offsetof(Value,tag)==0x24);
}
