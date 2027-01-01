#pragma once
#include "vars.h"
#include "bounded.h"
struct Profile {
    int other[3];
    int character;
    u8 before_lives[0x54-0x10];
    int lives, maximum, life_flag;
    u8 before_active[8];
    int active, pending, threshold, limit;
    inline int active_limit() { return limit = bounds::clamp(limit, 0, 7); }
    __declspec(dllexport) void support_537820(int value);
    __declspec(dllexport) void support_537af0();
    u8 before_counter[0x80-0x78];
    int value;
    inline void add() {
        ++value;
        value = bounds::clamp(value, 0, 99999999);
    }
    u8 before_stock[0xbc-0x84];
    int stock;
    inline int stock_count() { return stock = bounds::clamp(stock, 0, 9); }
    int side;

    inline int current_lives() { return lives = bounds::clamp(lives, -1, 7); }
    inline int limit_lives() { return maximum = bounds::clamp(maximum, 0, 7); }
    inline int used_slots() { return active = bounds::clamp(active, 0, 10); }
    inline int pending_slots() { return pending = bounds::clamp(pending, 0, 10); }
    __declspec(noinline) int support_537750(int);
};
struct Table {
    struct Item {
        u8 weight, id, other, kind;
        unsigned data;
    };
    int count;
    u8 extra[0x54];
    Item items[256];
};
struct TriggerRow {
    Handle lives[7], entries[16];
    u8 after_icons[0x64-0x5c];
    __declspec(dllexport) void f_5142f0();
    int index;
    DropSide *owner;
    __declspec(dllexport) void f_5141c0();
    __declspec(dllexport) void f_515200();
};
static_assert(sizeof(TriggerRow) == 0x6c);
struct Scene {
    u8 before_rows[0x10];
    TriggerRow trigger[2];
    u8 extra[0x314 - 0x10 - 2 * sizeof(TriggerRow)];
    Table *table;
    u8 before_effects[0x41c - 0x318];
    Bank *effects;
};
struct RewardPoint {
    float x, y;
};
struct RewardPool {
    __declspec(noinline) int submit(int upper);
    __declspec(noinline) RewardEntry *f_521b70(const RewardPoint *at, float radius);
    u8 records[0xff858];
    RewardList live, normal, special;
    u8 to_requests[8];
    int requests, remainder, pressure, group, rate, progress;
    u8 tail[0xff900 - 0xff8f0];
    int player;
    DropSide *side;
    void *issue(int kind, const Vec *at, int item_arg, float angle, float speed, int flags, int extra,
                int side);
    void f_521c60(const Vec *at);
};
static_assert(__builtin_offsetof(RewardPool, progress) == 0xff8ec);
extern "C" {
extern Scene *scene;
}

static_assert(__builtin_offsetof(RewardPool, live) == 0xff858 &&
              __builtin_offsetof(RewardPool, normal) == 0xff880 &&
              __builtin_offsetof(RewardPool, special) == 0xff8a8 &&
              __builtin_offsetof(RewardPool, player) == 0xff900);