extern "C" {
Input device_input[8];
Input *input_view[4];
}
__declspec(noinline) void __cdecl use_backup(int player) {
    for (int i = 0; i < 4; i++) {
        input_view[i] = &device_input[4 + i];
    }
    if (paired_state) {
        input_view[0] = &paired_state->players[0];
        input_view[2] = player ? &paired_state->players[1] : input_view[0];
        input_view[1] = &paired_state->players[1];
    }
}
Status *Condition::current() {
    unavailable();
    return nullptr;
}
int PairLink::advance_state() { return unavailable(); }

int PairLink::support_560cb0() {
    CreationLock lock(pair_lock);
    Joined *q = &progress;
    q->flags = (q->flags & ~0x10u) ^ ((side & 1) << 4);
    q->flags = (q->flags & ~9u) | 6;
    q->frame = wait + 5;
    unsigned one = rng1.last;
    saved[0] = one;
    unsigned two = rng4.last;
    q->left = one;
    q->right = two;
    saved[1] = two;
    progress.left = one;
    progress.right = two;
    record_event(sizeof(*q), q);
    return 0;
}
int PairLink::support_561130(unsigned) {
    CreationLock lock(pair_lock);
    if (side) {
        if ((flags & 0x800) && timeout > 0) {
            --timeout;
            return 1;
        }
        if (flags & 4) {
            auto *item = &owned;
            auto *prior = &alternate;
            if (!(flags & 0x800))
                *prior = *item;
            item->flags = (item->flags & ~0x10u) ^ ((side & 1) << 4);
            item->flags = (item->flags & 0xffffffd2) | 2;
            item->flags ^= ((unsigned(local) << 11) ^ item->flags) & 0x7800;
            item->frame = remote;
            if (!(flags & 0x800) && wait > 10)
                item->keys = history.f_432400(remote);
            if (wait < 10)
                *prior = *item;
            if (flags & 0x800)
                record_event(sizeof(*prior), prior);
            if (!blocked)
                record_event(sizeof(*item), item);
            flags |= 0x800;
            if (status < 10)
                timeout = 1;
            else if (threshold < 2)
                timeout = 200;
            else
                timeout = threshold * 200;
        }
    }
    return 0;
}
int PairLink::f_5623b0() {
    CreationLock lock(pair_lock);
    flags &= ~0x4000u;
    if (category == 4) {
        use_backup(side);
        if (advance_state()) {
            flags |= 0x40000;
            return 3;
        }
    }
    flags &= ~0x40000u;
    ++pending;
    switch (threshold) {
    case 2:
        if (pending % 2 == 0 && pending > 10)
            break;
        flags &= ~0x2400u;
        break;
    case 3:
        if (pending % 3 != 1 && pending > 10)
            break;
        flags &= ~0x2400u;
        break;
    default:
        flags &= ~0x2400u;
    }
    return 1;
}
__declspec(dllexport) int __cdecl support_55f1f0(PairLink *q) {
    CreationLock lock(pair_lock);
    CreationLock task(task_lock);
    if (condition_store->current.available() && condition_store->current.current()->mode() > 1)
        q->support_560f00();
    if ((q->side == 0 && q->players[0].raw != device_input[0].raw) ||
        (q->side == 1 && q->players[1].raw != device_input[0].raw)) {
        ++q->length;
        if (q->peak < q->length)
            q->peak = q->length;
        q->idle = 0;
    } else {
        ++q->idle;
        q->length = 0;
        if (q->idle >= 120)
            q->peak = 0;
    }
    return 1;
}
__declspec(dllexport) int __cdecl support_55f450(PairLink *q) {
    CreationLock lock(pair_lock);
    CreationLock task(task_lock);
    if (condition_store->current.available()) {
        auto *node = condition_store->current.current();
        if (node->mode() <= 1) {
            q->players[0].prev_raw = q->players[0].raw;
            q->players[0].raw = device_input[0].raw;
            q->players[0].update();
            q->players[1].prev_raw = q->players[1].raw;
            q->players[1].raw = 0;
            q->players[1].update();
        } else {
            q->flags &= ~0x1000u;
            q->status = q->wait;
            q->support_561130(0);
            q->support_560f00();
            if (!q->threshold)
                return q->f_5623b0();
        }
    }
    return 1;
}
