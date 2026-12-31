#include "route768.h"
namespace route768 {

void Callback::support_4de910(Event *source, int tick, int subframe, int group) {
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

int Callback::support_408330(int first, int second) {
    support_4de910(event, first, second, 20);
    return 0;
}
int Callback::support_408460(int first, int second) {
    support_4de910(event, first, second, 21);
    return 0;
}
int Callback::support_408640(int first, int second) {
    support_4de910(event, first, second, 22);
    return 0;
}
int Callback::support_408720(int first, int second) {
    owner->player->pending_bank = owner->player->bank;
    support_4de910(event, first, second, 23);
    return 0;
}
int Callback::support_408830(int first, int second) {
    support_4de910(event, first, second, 24);
    return 0;
}
int Callback::support_408930(int first, int second) {
    support_4de910(event, first, second, 25);
    return 0;
}
int Callback::support_408a50(int first, int second) {
    support_4de910(event, first, second, 26);
    return 0;
}
int Callback::support_408b70(int first, int second) {
    support_4de910(event, first, second, 27);
    return 0;
}
int Callback::support_408c70(int first, int second) {
    support_4de910(event, first, second, 28);
    return 0;
}
int Callback::support_408d80(int first, int second) {
    support_4de910(event, first, second, 29);
    return 0;
}
int Callback::support_408e80(int first, int second) {
    support_4de910(event, first, second, 30);
    return 0;
}
int Callback::support_408f80(int first, int second) {
    support_4de910(event, first, second, 31);
    return 0;
}
int Callback::support_409100(int first, int second) {
    support_4de910(event, first, second, 32);
    return 0;
}
int Callback::support_409220(int first, int second) {
    support_4de910(event, first, second, 33);
    return 0;
}
int Callback::support_409330(int first, int second) {
    support_4de910(event, first, second, 34);
    return 0;
}
int Callback::support_409440(int first, int second) {
    support_4de910(event, first, second, 35);
    return 0;
}
int Callback::support_409560(int first, int second) {
    support_4de910(event, first, second, 36);
    return 0;
}
int Callback::support_409670(int first, int second) {
    support_4de910(event, first, second, 37);
    return 0;
}
}
