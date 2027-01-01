// These are addressable, fail-closed boundary symbols. CPU probes explicitly record each call.
// No transport or file access is implemented in this module.
bool Condition::available() { return status == 15; }
PeerInfo *Condition::metadata() {
    unavailable();
    return nullptr;
}
void LocalList::append(unsigned) { unavailable(); }
void PairLink::drain() { unavailable(); }
void PairLink::notify() { unavailable(); }
int PairLink::first_phase() { return unavailable(); }
int PairLink::second_phase() { return unavailable(); }
int PairLink::third_phase() { return unavailable(); }

void PairLink::f_432b00() {
    live = {};
    empty[0] = {};
    empty[1] = {};
    drain();
    flags &= ~0x463cu;
    f_432990();
}
void PairLink::support_55eee0() {
    CreationLock guard(pair_lock);
    if (!(flags & 1))
        append_event(4);
    flags &= ~0x10000u;
}
__declspec(dllexport) void f_55efa0() {
    auto *q = paired_state;
    CreationLock guard(pair_lock);
    if (!(q->flags & 1)) {
        q->append_event(2);
        q->flags |= 0x8000;
    }
    q->flags &= ~0x10000u;
}
void PairLink::f_55f070() {
    CreationLock guard(pair_lock);
    if (!(flags & 1))
        actions.append(1);
}
__declspec(dllexport) void f_563230() {
    auto *q = paired_state;
    CreationLock guard(pair_lock);
    if (!(q->flags & 1))
        q->append_event(3);
    q->flags &= ~0x10000u;
}
__declspec(dllexport) void f_5632f0() {
    auto *q = paired_state;
    CreationLock guard(pair_lock);
    if (!(q->flags & 1)) {
        q->append_event(5);
        q->flags &= ~0x8000u;
    }
    q->flags |= 0x10000u;
}
void PairLink::f_5633c0() {
    CreationLock guard(pair_lock);
    if (!(flags & 1))
        actions.append(6);
    flags &= ~0x8000u;
}

__declspec(dllexport) int __cdecl support_55f110(PairLink *p) {
    CreationLock lock(pair_lock);
    CreationLock task(task_lock);
    return p->first_phase();
}
__declspec(dllexport) int __cdecl support_55f370(PairLink *p) {
    CreationLock lock(pair_lock);
    CreationLock task(task_lock);
    return p->second_phase();
}
__declspec(dllexport) int __cdecl support_55f5e0(PairLink *p) {
    CreationLock lock(pair_lock);
    CreationLock task(task_lock);
    return p->third_phase();
}
int PairLink::f_560da0() {
    CreationLock guard(pair_lock);
    unsigned event = ((side & 1) << 4) | 5;
    record_event(sizeof(event), &event);
    return 0;
}
int PairLink::f_560e50() {
    CreationLock guard(pair_lock);
    unsigned event = ((side & 1) << 4) | 1;
    record_event(sizeof(event), &event);
    return 0;
}
struct Received : FrameInput {
    Received() {
        flags = 0;
        frame = 0;
        keys = 0;
    }
};
int PairLink::support_560f00() {
    CreationLock guard(pair_lock);
    if (side)
        return 0;
    if (!queues.count[1])
        return 1;
    if (!(flags & 4))
        return 0;
    if (wait < queues.buffer[0][0].frame - 1 && wait >= 10)
        return 1;
    if (previous.frame != live.frame)
        previous = live;
    Received inputs[2];
    if (!queues.f_55ea20(0, &inputs[0]))
        return 1;
    queues.f_55ea20(1, &inputs[1]);
    live.left = inputs[0].keys;
    live.right = inputs[1].keys;
    live.frame = inputs[1].frame;
    live.flags = (live.flags & 0xffff8023u) | (inputs[0].flags & 0x780) | (inputs[1].flags & 0x7800) | 0x23;
    if (wait < 10)
        previous = live;
    auto *entry = static_cast<Joined *>(reserve_frame(live.flags));
    *entry = live;
    outgoing.append(reinterpret_cast<unsigned>(entry));
    if (flags & 0x400)
        record_event(sizeof(previous), &previous);
    if (!blocked) {
        if (threshold > 0 && remaining >= threshold)
            live.flags |= 0x40;
        else
            live.flags &= ~0x40u;
        record_event(sizeof(live), &live);
    }
    flags |= 0x400;
    timeout = 60;
    return 0;
}

#include "tick.inl"

#include "sync.inl"
