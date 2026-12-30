#include "duals.h"
#include "lookup.inl"
int Statistics::f_40b3e0(int amount) {
    strength = int(unsigned(strength) - unsigned(amount));
    return strength = bounds::clamp(strength, 0, 2500);
}
void Transition::f_40b420() {
    if (state != 2)
        return;
    state = 1;
    timer.reset();
    credit += side->info->elapsed_value();
}
Enemy *Ref::get() {
    Enemy *found = nullptr;
    if (sides[0].manager)
        found = sides[0].manager->lookup(id);
    if (!found && sides[1].manager)
        found = sides[1].manager->lookup(id);
    return found;
}
Enemy *Ref::f_50d3e0() { return get(); }
Enemy *Table::f_40b4b0(unsigned index) {
    if (index >= 16)
        out_of_range();
    return keys[index].get();
}
void SideState::f_40b500(int amount) {
    if (meter && !sides[1 - side].manager->keys[0].get()) {
        int &n = meter->charge;
        n = int(unsigned(n) + unsigned(amount));
        n = bounds::clamp(n, 0, 10000);
    }
}

int Receiver::f_50d6f0(int id) {
    if (world->flags & 0x80000)
        return 0;
    sides[1 - side].manager->signal = 1;
    message(id);
    return 0;
}
inline void record_attack(int &amount) {
    amount = int(unsigned(amount) + 1u);
    amount = bounds::clamp(amount, 0, 999);
}

int Source::f_50e6e0(int id) {
    record_attack(current->info->signals);
    return receiver->message(id);
}

int Source::f_50e740(int id) {
    record_attack(current->info->signals);
    if (!(world->flags & 0x80000)) {
        auto *r = receiver;
        sides[1 - r->side].manager->signal = 1;
        r->message(id);
    }
    return 0;
}

int Source::f_50e7d0() {
    record_attack(current->info->signals);
    return receiver->post_boss();
}

int Source::f_50e820() {
    record_attack(current->info->extras);
    return receiver->post_extra();
}

#include "enemy_ops.inl"

#include "story.inl"
#include "controller.inl"
