#include "draw.h"
#include "notices.h"
struct CreditRow {
    int state;
    // Copied as observed. The pending queue consumes the value copy, never dereference this after enqueue.
    const Credit *source;
    Object *existing;
    int delay;
    Credit copy;
};
struct CreditQueue : PanelOwner {
    u8 pre[8];
    Handle live[1024];
    u8 extra[0x14];
    CreditRow pending[1024];
    int side;
    __declspec(noinline) Handle *instantiate(Handle *result, int kind, const Credit *value,
                                             Object *existing);
    void create_field_impact(const Vec &where,unsigned tint) {
        const Credit credit{where,{tint}};
        Handle result;
        instantiate(&result,4,&credit,nullptr);
    }
    __declspec(dllexport) int support_505da0();
    __forceinline void emit(int n, unsigned state, const Credit *item, Object *existing) {
        const Credit &credit = *item;
        CreditRow *next = pending;
        for (int i = 0; i < 1024; i++, next++) {
            auto &row = *next;
            if (row.state < 0) {
                row.delay = n;
                row.state = state;
                row.source = &credit;
                row.existing = existing;
                row.copy = credit;
                break;
            }
        }
    }
};
