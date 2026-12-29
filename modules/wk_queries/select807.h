#pragma once
namespace catalog807 {
struct OpaqueRecord { int id; void *opaque; unsigned other[2]; };
struct Choice { int index; unsigned pad0; int marker; unsigned pad1; int counter; };
extern "C" { extern OpaqueRecord cfg_catalog[17]; extern OpaqueRecord *cfg_selected; extern Choice cfg_global; }
struct Local {
    unsigned char prefix[0x9c8];
    Choice current;
    __declspec(dllexport) void f_412d90(int index);
};
static_assert(sizeof(OpaqueRecord)==16 && __builtin_offsetof(Choice,marker)==8 && __builtin_offsetof(Choice,counter)==16);
}
