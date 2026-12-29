#pragma once
#include "vars.h"
struct Profile {
    int other[3];
    int character;
    u8 before_strength[0x8c-0x10];
    int strength;
    u8 before_cooldown[0xa4-0x90];
    int cooldown;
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
struct Scene {
    u8 extra[0x314];
    Table *table;
};
struct RewardPool {
    u8 a[0xff8ac];
    void *next_special;
    u8 b[0xff8d8 - 0xff8b0];
    int requests;
    u8 c[0xff8e8 - 0xff8dc];
    int rate, progress;
    void *issue(int kind, const Vec *at, int item_arg, float angle, float speed, int flags, int extra,
                int side);
    void f_521c60(const Vec *at);
};
static_assert(__builtin_offsetof(RewardPool, progress) == 0xff8ec);
extern "C" {
extern Scene *scene;
extern Profile *profile;
}
