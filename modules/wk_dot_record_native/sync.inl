// The local session has four typed stream states. The initial values come from the two recorded
// last values. The first word in each state is not touched by this entry.
void PairLink::f_563600() {
    first_rng.initialize(progress.left);
    second_rng.initialize(progress.right);
    rng1.initialize(progress.left);
    rng4.initialize(progress.right);
}
void PairLink::support_560b90() {
    CreationLock lock(pair_lock);
    if (side == 0) {
        auto *info = empty;
        info[0].flags &= ~0x10u;
        unsigned id = condition_store->current.metadata()->value();
        info[0].flags &= ~15u;
        info[1].flags = id;
        info[0].frame = int(saved[0]);
        info[0].left = saved[1];
        progress.left = saved[0];
        progress.right = info[0].left;
        info[0].right = unsigned(threshold);
        info[1].frame = int(round_options[0]);
        info[1].left = round_options[1];
        info[1].right = round_options[2];
        f_563600();
        record_event(sizeof(empty), info);
        status = 0;
    }
}
