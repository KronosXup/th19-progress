#include "bounded.h"
#pragma once
#include "vars.h"
struct Profile {
    int other[3];
    int character;
    u8 to_meter[0x24 - 0x10];
    int meter;

    u8 before_active[0x68 - 0x28];
    int active, pending;
    int other_value, limit;
    u8 to_power[0x8c - 0x78];
    int strength, multiplier;
    __forceinline int active_count();
    __forceinline int pending_count();

    __forceinline int level();
    u8 before_owner[0xc0 - 0x94];
    int owner;
    __forceinline int active_limit() { return limit = bounds::clamp(limit, 0, 7); }
    __forceinline void redraw();
    __forceinline void restrict_uses() {
        if (active < 0)
            active = 0;
        if (active > active_limit())
            active = active_limit();
        redraw();
    }
    __forceinline void spend() {
        --active;
        restrict_uses();
    }
    __declspec(dllexport) void support_537820(int value);
    __declspec(dllexport) void support_537af0();
    __declspec(dllexport) void support_537b90(int);
    __declspec(dllexport) __declspec(noinline) void gain(int amount, int notify);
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
struct DropSide;
struct EventRow {
    u8 before[0x1c];
    Handle entries[10];
    Handle trigger_left,trigger_right;
    u8 after[0x64 - 0x4c];
    int side_index;
    DropSide *side;
    __forceinline int lit() { return side->profile->active_count(); }
    __forceinline int remain() { return side->profile->pending_count(); }
    __forceinline void trigger(int i, int code) { animation->support_4cb7a0(entries[i], code); }
    __declspec(dllexport) __declspec(noinline) void support_515200();
};
static_assert(sizeof(EventRow) == 0x6c);
struct Scene {
    u8 header[0x10];
    EventRow rows[2];
    u8 extra[0x310 - 0x10 - 2 * 0x6c];
    void *screen;
    Table *table;
};
struct RewardPoint {
    float x, y;
};
struct RewardPool {
    __declspec(noinline) int submit(int upper);
    __declspec(noinline) RewardEntry *support_521b70(const RewardPoint *at, float radius);
    u8 records[0xff858];
    RewardList live, normal, special;
    u8 to_requests[8];
    int requests, remainder, pressure, group, rate, progress;
    u8 tail[0xff900 - 0xff8f0];
    int player;
    DropSide *side;
    void *issue(int kind, const Vec *at, int item_arg, float angle, float speed, int flags, int extra,
                int side);
    void support_521c60(const Vec *at);
};
static_assert(__builtin_offsetof(RewardPool, progress) == 0xff8ec);
extern "C" {
extern Scene *scene;
}

static_assert(__builtin_offsetof(RewardPool, live) == 0xff858 &&
              __builtin_offsetof(RewardPool, normal) == 0xff880 &&
              __builtin_offsetof(RewardPool, special) == 0xff8a8 &&
              __builtin_offsetof(RewardPool, player) == 0xff900);