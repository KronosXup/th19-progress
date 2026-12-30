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
union CreditArgument { const Credit* input; Handle output; };
static_assert(sizeof(CreditArgument)==4);
struct CreditQueue {
    u8 opaque[0x10];
    Bank *banks[3];
    int pending_slot;
    int cursor;
    Handle live[1024];
    u8 extra[0x14];
    CreditRow pending[1024];
    int side;
    int reserve_index();
    __declspec(dllexport) unsigned f_40fee0(int kind,CreditArgument value,int);
    __declspec(dllexport) unsigned f_410000(Handle value);
    __declspec(dllexport) unsigned register_effect(Bank *bank, int command, int script,
                                                   const Vec *world, float offset_x, float offset_y,
                                                   float angle);
    Handle *instantiate(Handle *result, int kind, const Credit *value,
                                             Object *existing);
    __declspec(dllexport) int f_505da0();
    inline void emit(int n, unsigned state, const Credit *item, Object *existing) {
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
struct ChargeState {
    u8 prefix[0x38];
    int remaining;
};
struct Context {
    u8 a[12];
    RewardPool *pool;
    u8 b[24];
    CreditQueue *queue;
    Profile *counter;
    u8 next[4];
    ChargeState *charge;
};
struct Player {
    u8 before_position[0x68c];
    Vec position;
    u8 before_owner[0x14c44 - 0x68c - sizeof(Vec)];
    __declspec(dllexport) Vec *position_ref();
    __declspec(dllexport) void apply_life_loss();
    Context *owner;
    __declspec(dllexport) void f_549fb0(const Vec *at, unsigned color);
};
void Player::f_549fb0(const Vec *at, unsigned color) {
    owner->counter->add();
    Credit entry;
    entry.at = *at;
    entry.color.packed = color;
    entry.color.parts.a = 255;
    owner->queue->emit(rng1.next() % 8, 4, &entry, 0);
    owner->pool->f_521c60(at);
    notice.enqueue(42, int(at->x * 1000.f / 192.f));
}
