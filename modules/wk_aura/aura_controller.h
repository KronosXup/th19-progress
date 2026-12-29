#pragma once
#include "vars.h"
struct DropSide;
struct AuraTask;
struct AuraTaskLinkOwner;
using AuraHandler = int(__cdecl *)(void *);
struct AuraTaskLink {
    AuraTask *task;
    AuraTaskLink *next, *prev;
    AuraTaskLinkOwner *owner;
};
struct AuraTask {
    int priority;
    unsigned flags;
    AuraHandler update, on_add;
    void(__cdecl *auxiliary)(void *);
    AuraTaskLink link;
    void *argument;
};
struct AuraController {
    const void *methods;
    u8 unknown_4[4];
    AuraTask *tasks[2];
    Bank *bank;
    Clock time[4];
    u8 to_role[0x8c - 0x64];
    void *role;
    int unused;
    int threshold_high;
    u8 to_threshold_low[0xa4 - 0x98];
    int threshold_low;
    int values[4];
    Handle indicator;
    u8 to_side[0xc8 - 0xbc];
    int side_index;
    DropSide *side;
    __declspec(noinline) void refresh();
    __declspec(dllexport) void f_4e9740();
    __declspec(dllexport) void f_4e95c0(int, int, int *);
};
static_assert(__builtin_offsetof(AuraController, time) == 0x14 &&
              __builtin_offsetof(AuraController, role) == 0x8c &&
              __builtin_offsetof(AuraController, threshold_high) == 0x94 &&
              __builtin_offsetof(AuraController, threshold_low) == 0xa4 &&
              __builtin_offsetof(AuraController, indicator) == 0xb8 &&
              __builtin_offsetof(AuraController, side) == 0xcc);

static_assert(sizeof(AuraController) == 0xd0 && sizeof(AuraTask) == 0x28);
