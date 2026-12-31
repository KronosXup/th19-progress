#include "draw.h"
extern "C" {
Scene *scene;
DropSide drop_sides[2];
DropMeter drop_meter;
double __cdecl runtime_sin(double);
double __cdecl runtime_cos(double);
}

// The two pools share an active list. A special request uses its own allocation and phase.
void *RewardPool::issue(int kind, const Vec *at, int color, float angle, float speed, int option, int extra,
                        int final_id) {
    if (kind > 20)
        return nullptr;
    ++requests;
    if (kind < 9 || kind > 14) {
        if (kind == 20) {
            remainder += 1 + drop_meter.normalize();
            if (remainder < 10)
                return nullptr;
            remainder = 0;
            kind = 2;
        }
        auto *slot = static_cast<RewardEntry *>(normal.head.next);
        if (!slot)
            return nullptr;
        slot->detach();
        live.push(slot);
        slot->state = 1;
        slot->pos = {at->x, at->y, 0.f};
        if (slot->pos.x <= -192.f)
            slot->pos.x = -192.f;
        else if (slot->pos.x >= 192.f)
            slot->pos.x = 192.f;
        if (kind == 15)
            kind = 6;
        slot->velocity = {float(runtime_cos(angle) * speed), float(runtime_sin(angle) * speed), 0.f};
        slot->lifetime.set(0);
        slot->notice_index = final_id;
        slot->speed = 0.f;
        slot->unknown = 0;
        slot->flags = option;
        slot->kind = kind;
        slot->player = player;
        slot->side = &drop_sides[player];
        if (!option)
            slot->support_520960();
        slot->original = 0;
        if (unsigned(kind) - 16u < 4u) {
            slot->first_vm.position = -1;
            slot->first_vm.active = 0;
            slot->second_vm.position = -1;
            slot->second_vm.active = 0;
        } else {
            if (unsigned(kind) >= 16)
                __fastfail(8);
            side->view->items->support_403f70(&slot->first_vm, item_patterns[kind][0]);
            side->view->items->support_403f70(&slot->second_vm, item_patterns[kind][1]);
            auto &o = slot->first_vm;
            o.blue = u8(color);
            o.green = u8(unsigned(color) >> 8);
            o.red = u8(unsigned(color) >> 16);
            o.alpha_value = u8(unsigned(color) >> 24);
            slot->effect.v = 0;
        }
        slot->extra = extra;
        return slot;
    }

    auto *slot = static_cast<RewardEntry *>(special.head.next);
    if (!slot)
        return nullptr;
    slot->group = group;
    slot->detach();
    live.attach(slot);
    slot->flags = pressure < 256    ? requests % 4
                  : pressure < 512  ? 4 + requests % 8
                  : pressure < 1024 ? 8 + requests % 16
                                    : 16 + requests % 32;
    slot->state = 5;
    slot->kind = kind;
    slot->original = kind;
    slot->pos = {at->x, at->y, 0.f};
    slot->velocity = {float(runtime_cos(angle) * speed), float(runtime_sin(angle) * speed), 0.f};
    slot->lifetime.assign(0);
    slot->angle = angle;
    slot->speed = speed;
    slot->extra = extra;
    slot->notice_index = final_id;
    slot->player = player;
    slot->side = &drop_sides[player];
    return slot;
}
