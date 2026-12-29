#include "draw.h"
extern "C" {
Scene *scene;
DropSide drop_sides[2];
DropMeter drop_meter;
double __cdecl runtime_sin(double);
double __cdecl runtime_cos(double);
}
// The normal list's nonempty path is a separate contract. Refuse it until its consumers are present.
void *RewardPool::issue(int kind, const Vec *at, int, float angle, float speed, int, int extra,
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
        }
        if (normal.head.next)
            __fastfail(8);
        return nullptr;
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
