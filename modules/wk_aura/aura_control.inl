#include "aura_controller.h"
void AuraController::f_4e95c0(int id, int value, int *state) {
    Object *first = indicator.f_4caed0(id, 0);
    Object *second = indicator.f_4caed0(id + 1, 0);
    constexpr float width = 224.f;
    first->world.x = float(value) * width / 2500.f - width / 2.f;
    second->world.x = float(value) * width / 2500.f - width / 2.f;
    if (threshold_high >= value) {
        if (*state != 3) {
            *state = 3;
            first->signal(2);
            second->signal(2);
        }
    } else if (threshold_low >= value) {
        if (*state != 2) {
            *state = 2;
            first->signal(3);
            second->signal(3);
        }
    } else if (*state != 1) {
        *state = 1;
        first->f_40b7e0();
        second->f_40b7e0();
    }
}

extern "C" {
using AuraFactory = void *(__cdecl *)(int);
extern AuraFactory const aura_factories[20];
extern unsigned aura_log_state;
extern const char aura_init_failed[];
void __cdecl aura_log_error(void *, const char *);
}
void AuraController::f_4e9740() {
    animation->pool = side_index;
    tasks[0]->flags |= 2;
    tasks[1]->flags |= 2;
    values[0] = 0;
    values[1] = 0;
    values[2] = 0;
    values[3] = 0;
    start(time[0]);
    start(time[1]);
    start(time[2]);
    start(time[3]);
    auto *selection = side->profile;
    selection->character = bounds::clamp(selection->character, 0, 19);
    role = aura_factories[selection->character](side_index);
    if (!role)
        aura_log_error(&aura_log_state, aura_init_failed);
    float x = 296.f / 2.f;
    if (side_index == 0)
        x += 16.f;
    else
        x += 328.f;
    Vec position(x, 456.f, 0.f);
    Handle out;
    bank->f_4cb960(&out, 0, 0, &position, 0.f, -1, 0, nullptr);
    indicator = out;
    refresh();
    animation->f_4cb7a0(indicator, 4);
}
