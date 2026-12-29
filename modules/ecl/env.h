#pragma once
using Byte = unsigned char;
union Value {
    int i;
    float f;
};
struct Tagged {
    char type;
    Byte unused[3];
    Value value;
};
struct Instruction {
    int time;
    unsigned short id, size, mask;
    Byte detail[6];
    __forceinline Value *args() { return reinterpret_cast<Value *>(this + 1); }
    __forceinline bool resolves(int n) { return (mask & (1u << n)) != 0; }
};
struct Section {
    Byte prefix[16];
};
struct Entry {
    const char *name;
    Section *section;
};
struct Context;
struct Archive {
    int format, files, count;
    void *objects[128];
    Entry *items;
    __forceinline int find(const char *name);
    __declspec(dllexport) int f_56bab0(const char *name);
    __declspec(dllexport) int f_56beb0(Context *o, const char *name);
};
struct Stack {
    Value storage[1024];
    int top, base;
    __forceinline Byte *at(int bytes) { return reinterpret_cast<Byte *>(storage) + bytes; }
    __forceinline Value *local(int offset) { return reinterpret_cast<Value *>(at(base + offset)); }
    __forceinline Tagged *cell(int offset) { return reinterpret_cast<Tagged *>(at(top + offset)); }
    __declspec(dllexport) int f_56bc00(int bytes);
    __forceinline int copy(int off, Value *out, char type);
    __declspec(dllexport) int f_56bc50(int offset, Value *out, char type);
};
struct Frame {
    int time, section, position;
    Stack stack;
    int unknown;
    Context *owner;
    __forceinline Instruction *instruction();
    __declspec(dllexport) Instruction *f_56bef0();
    __declspec(dllexport) int f_56b650(int index);
    __declspec(noinline) int *f_56b700(int index);
    __declspec(noinline) float f_56b770(int index);
    __declspec(dllexport) float *f_56b870(int index);
    __declspec(dllexport) int f_56b900(int index, int value);
};
struct Context {
    virtual void first() = 0;
    virtual void second() = 0;
    virtual int resolve_int(int) = 0;
    virtual int *resolve_idst(int) = 0;
    virtual float resolve_float(int) = 0;
    virtual float *resolve_fdst(int) = 0;
    unsigned prefix[2];
    Frame *active;
    Byte other[0x1218 - 16];
    Archive *archive;
    __declspec(noinline) void f_436a40(const char *name);
    __declspec(dllexport) int f_56bf30(const char *name);
};
struct Enemy {
    Byte fields[0x55c8];
    Context *context;
    __declspec(dllexport) int f_50c1b0(int index);
    __declspec(noinline) float f_50c1d0(int index);
    __declspec(dllexport) int *f_50d050(int index);
    __declspec(dllexport) float *f_50d060(int index);
};
static_assert(sizeof(Instruction) == 16 && sizeof(Tagged) == 8);
static_assert(__builtin_offsetof(Context, archive) == 0x1218 &&
              __builtin_offsetof(Archive, items) == 0x20c);
static_assert(__builtin_offsetof(Frame, owner) == 0x1018 && __builtin_offsetof(Frame, stack) == 12);
