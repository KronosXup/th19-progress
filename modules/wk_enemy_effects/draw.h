#pragma once
#include "vars.h"
struct Profile {
    int other[3];
    int character;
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
    u8 prefix[0x54];
    Handle left, right;
    u8 tail[0x6c - 0x5c];
};
static_assert(sizeof(TriggerRow) == 0x6c);
struct Scene {
    TriggerRow trigger[2];
    u8 extra[0x314 - 2 * sizeof(TriggerRow)];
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