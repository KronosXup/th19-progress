#include "draw.h"
#include "notices.h"
struct Credit {
    Vec at;
    union Color {
        unsigned packed;
        struct {
            u8 b, g, r, a;
        } parts;
    } color;
};
static_assert(sizeof(Credit) == 16);
struct CreditRow {
    int state;
    // Copied as observed. The pending queue consumes the value copy, never dereference this after enqueue.
    const Credit *source;
    unsigned age, variant;
    Credit copy;
};
struct CreditQueue {
    u8 opaque[0x1038];
    CreditRow pending[1024];
    __forceinline void emit(int n, unsigned state, const Credit *item, unsigned age) {
        const Credit &credit = *item;
        for (int i = 0; i < 1024; i++) {
            auto &row = pending[i];
            if (row.state < 0) {
                row.variant = n;
                row.state = state;
                row.source = &credit;
                row.age = age;
                row.copy = credit;
                break;
            }
        }
    }
};
struct Counter {
    u8 prefix[128];
    int value;
    __forceinline void add() {
        ++value;
        value = bounds::clamp(value, 0, 99999999);
    }
};
struct Context {
    u8 a[12];
    RewardPool *pool;
    u8 b[24];
    CreditQueue *queue;
    Counter *counter;
};
struct Player {
    u8 opaque[0x14c44];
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
