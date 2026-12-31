#include "route768.h"


void AbilityCardInf::support_4de910(CardSlot *source, int tick, int subframe, int group) {
    if (!source)
        return;
    auto *player = static_cast<ShootingPlayer *>(owner->player);
    const int base = group << 8;
    const int selected = base >> 8;
    auto *const &slot = player->config->groups[selected];
    Vec position;
    position.z = 0.f;
    auto *rule = slot;
    player->pending_bank = owner->watch->bank;
    position.x = float(source->x) / 128.f;
    position.y = float(source->y) / 128.f;
    for (int i = 0; rule->period >= 0; ++i, ++rule) {
        int due;
        if (!rule->second_period)
            due = tick % rule->period == rule->phase;
        else
            due = subframe % rule->second_period == rule->second_phase;
        if (!due)
            continue;
        auto *pilot = static_cast<ShootingPlayer *>(owner->player);
        pilot->shots.issue_shot((group << 8) | i, tick, &position, source);
    }
    owner->player->pending_bank = owner->player->bank;
}
