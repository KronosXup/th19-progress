#include "locking.h"
#include "guard.inl"
extern "C" void __cdecl release(void *) noexcept;
extern "C" void __cdecl release_record(void *) noexcept;
void Record::f_4068d0() {
    void *block = storage;
    if (block) {
        CreationLock lock(allocation_guard);
        release(block);
    }
    storage = nullptr;
    bytes = 0;
    handle = 0;
    initial.position = -1;
    // The tested ownership domain is quiescent. The original never returns with a pending list.
    if (deferred)
        for (;;) {
        }
}
void PoolSlot::f_4050b0() noexcept { value.shutdown(); }
void ItemSlot::f_414700() noexcept {
    secondary.shutdown();
    main.shutdown();
}
__declspec(dllexport) void __stdcall f_4051a0(Record *v) {
    if (v) {
        v->shutdown();
        CreationLock lock(allocation_guard);
        release_record(v);
    }
}
