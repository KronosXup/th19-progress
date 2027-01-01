// Executed via two task callbacks and two methods. Pause gating belongs to the primary callback only.
__declspec(dllexport) int __cdecl support_4cc980(Manager *m) {
    CreationLock lock(creation_guard);
    m->submitted = 0;
    m->sets[0].support_4cccc0();
    m->sets[1].support_4cccc0();
    return 1;
}
__declspec(dllexport) int __cdecl support_4cca30(Manager *m) {
    if (pause_state && ((pause_state->flags | (pause_state->flags >> 2)) & 1) && (pause_state->flags & 2))
        return 1;
    CreationLock lock(creation_guard);
    m->sets[0].support_4cce00();
    m->sets[1].support_4cce00();
    return 1;
}
int Manager::support_4ccc10() {
    CreationLock lock(creation_guard);
    submitted = 0;
    sets[0].support_4cccc0();
    sets[1].support_4cccc0();
    return 1;
}
int Manager::support_4ccd60() {
    CreationLock lock(creation_guard);
    sets[0].support_4cce00();
    sets[1].support_4cce00();
    return 1;
}
