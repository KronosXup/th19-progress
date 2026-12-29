// Initial negative controls; replace the failing bodies with evidenced semantics.
Lock *MutexSet::f_401890(unsigned index) { return &entries[index]; }
SlotGuard *SlotGuard::f_401850(Lock *value) {
    held = value;
    if (enter(value)) raise_error(5);
    const int depth = value->depth;
    if (depth != 0x7fffffff) return this;
    value->depth = depth - 1;
    raise_error(6);
}
struct SlotReleaseTarget {
    virtual void release_slot(int mode) = 0;
};
void LaserPool::f_40d340(void *object) {
    if (!object) return;
    auto *target = static_cast<SlotReleaseTarget *>(object);
    target->release_slot(0);
    SlotGuard guard;
    guard.f_401850(slot_mutexes.f_401890(1));
    ::operator delete(object);
    guard.finish();
}
