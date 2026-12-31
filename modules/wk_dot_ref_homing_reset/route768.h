#pragma once
struct CardRecord;
struct Spirit {
    u8 unused[0x5170];
    u32 flags;
};
__declspec(dllexport) int __stdcall boosted_damage(Spirit* enemy, int amount) {
    if (enemy->flags & 0x700000) {
        amount = amount * 3 / 2;
    }
    return amount;
}

struct DropListener;
struct DropQueue;
struct DropObserver {
    DropListener *receiver;
    DropObserver *next, *previous;
    DropQueue *owner;
};
struct DropListener {
    virtual void op0() = 0;
    virtual void op1() = 0;
    virtual void op2() = 0;
    virtual void op3() = 0;
    virtual void op4() = 0;
    virtual void op5() = 0;
    virtual void op6() = 0;
    virtual void shot_tick(int,int) = 0;
    virtual void op8() = 0;
    virtual void op9() = 0;
    __declspec(dllexport) virtual int collect(unsigned) { return 0; }
    __declspec(dllexport) virtual int support_409920(Spirit *, int amount) { return amount; }
    virtual void op12() = 0;
    virtual void observe(const Vec *at, int *counts) = 0;
    int id;
    unsigned unknown;
    DropObserver link;
    u8 before_card[0x4c - 0x1c];
    const CardRecord *record;
    unsigned other, flags;
};
static_assert(__builtin_offsetof(DropListener, link)==0xc && __builtin_offsetof(DropListener, flags)==0x54);
struct DropWatch {
    u8 before_bank[0x10];
    Bank *bank;
    Bank *card_bank;
    u8 after_bank[4];
    DropObserver root;
    int list_count;
    inline DropObserver *last();
    __declspec(dllexport) DropListener *support_4dd3f0(DropListener *selected, int);
    __declspec(dllexport) int support_4dd490(Spirit *enemy, int value);
    __declspec(dllexport) int support_4dd4d0(unsigned event);
};
static_assert(__builtin_offsetof(DropWatch, bank) == 0x10);
static_assert(__builtin_offsetof(DropWatch, root) == 0x1c);
namespace route768 {
struct Event {
    u8 prefix[0x78];
    int x, y;
};
struct Callback {
    u8 prefix[0x5c];
    DropSide *owner;
    Event *event;
    void support_4de910(Event *source, int tick, int subframe, int group);
    __declspec(dllexport) int support_408330(int first, int second);
    __declspec(dllexport) int support_408460(int first, int second);
    __declspec(dllexport) int support_408640(int first, int second);
    __declspec(dllexport) int support_408720(int first, int second);
    __declspec(dllexport) int support_408830(int first, int second);
    __declspec(dllexport) int support_408930(int first, int second);
    __declspec(dllexport) int support_408a50(int first, int second);
    __declspec(dllexport) int support_408b70(int first, int second);
    __declspec(dllexport) int support_408c70(int first, int second);
    __declspec(dllexport) int support_408d80(int first, int second);
    __declspec(dllexport) int support_408e80(int first, int second);
    __declspec(dllexport) int support_408f80(int first, int second);
    __declspec(dllexport) int support_409100(int first, int second);
    __declspec(dllexport) int support_409220(int first, int second);
    __declspec(dllexport) int support_409330(int first, int second);
    __declspec(dllexport) int support_409440(int first, int second);
    __declspec(dllexport) int support_409560(int first, int second);
    __declspec(dllexport) int support_409670(int first, int second);
};

static_assert(__builtin_offsetof(ActorPlayer, pending_bank) == 0x4c);
static_assert(__builtin_offsetof(DropSide, watch) == 0x20);
static_assert(__builtin_offsetof(Callback, owner) == 0x5c);
static_assert(__builtin_offsetof(Callback, event) == 0x60);
static_assert(__builtin_offsetof(ShootingPlayer, shots) + __builtin_offsetof(AttackPool, progress) == 0x14b8c);
static_assert(__builtin_offsetof(ShootingPlayer, shots) + __builtin_offsetof(AttackPool, side) == 0x14c30);
}
