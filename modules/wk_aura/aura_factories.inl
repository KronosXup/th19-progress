extern "C" {
using AuraFactory = void *(__cdecl *)(int);
void *__cdecl aura_construct(int role, int side);
void *__cdecl aura_factory_00(int side) { return aura_construct(0, side); }
void *__cdecl aura_factory_01(int side) { return aura_construct(1, side); }
void *__cdecl aura_factory_02(int side) { return aura_construct(2, side); }
void *__cdecl aura_factory_03(int side) { return aura_construct(3, side); }
void *__cdecl aura_factory_04(int side) { return aura_construct(4, side); }
void *__cdecl aura_factory_05(int side) { return aura_construct(5, side); }
void *__cdecl aura_factory_06(int side) { return aura_construct(6, side); }
void *__cdecl aura_factory_07(int side) { return aura_construct(7, side); }
void *__cdecl aura_factory_08(int side) { return aura_construct(8, side); }
void *__cdecl aura_factory_09(int side) { return aura_construct(9, side); }
void *__cdecl aura_factory_10(int side) { return aura_construct(10, side); }
void *__cdecl aura_factory_11(int side) { return aura_construct(11, side); }
void *__cdecl aura_factory_12(int side) { return aura_construct(12, side); }
void *__cdecl aura_factory_13(int side) { return aura_construct(13, side); }
void *__cdecl aura_factory_14(int side) { return aura_construct(14, side); }
void *__cdecl aura_factory_15(int side) { return aura_construct(15, side); }
void *__cdecl aura_factory_16(int side) { return aura_construct(16, side); }
void *__cdecl aura_factory_17(int side) { return aura_construct(17, side); }
void *__cdecl aura_factory_18(int side) { return aura_construct(18, side); }
extern AuraFactory const aura_factories[20] = {
    aura_factory_00, aura_factory_01, aura_factory_02, aura_factory_03, aura_factory_04,
    aura_factory_05, aura_factory_06, aura_factory_07, aura_factory_08, aura_factory_09,
    aura_factory_10, aura_factory_11, aura_factory_12, aura_factory_13, aura_factory_14,
    aura_factory_15, aura_factory_16, aura_factory_17, aura_factory_18, nullptr};
}
