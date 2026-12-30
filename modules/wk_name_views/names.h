#pragma once
extern "C" int __cdecl compare_names(const char *, const char *);
namespace script_names {
struct Record {
    const char *name;
    unsigned unknown;
    void *value;
    unsigned extra;
};
struct Table {
    Record *entries;
    int count;
    inline Record *lookup(const char *key);
    __declspec(dllexport) Record *f_55e390(const char *key);
    __declspec(dllexport) void *f_55e690(const char *key);
};
static_assert(sizeof(Record) == 16 && __builtin_offsetof(Record, value) == 8);
} // namespace script_names
