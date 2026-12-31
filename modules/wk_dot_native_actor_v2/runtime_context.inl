ScriptHost::ScriptHost() : state(0), current_id(0), active(nullptr), archive(nullptr) {}
ScriptHost::~ScriptHost() noexcept(false) { f_40f2f0(); }
// The release operation is separate from initialization. The intermediate list still points
// to released storage until its owner resets the context. No callbacks inspect that storage here.
Byte *Context::f_40f390() { return reinterpret_cast<Byte*>(this+1); }
__forceinline void unload(void *p) {
    if (enter(&allocation_guard))
        raise_error(5);
    if (allocation_guard.depth == 0x7fffffff) {
        --allocation_guard.depth;
        raise_error(6);
    }
    free_frame(p);
    leave(&allocation_guard);
}
void ScriptHost::f_40f2f0() {
    for (auto *p = head.next; p;) {
        Frame *task = p->item;
        auto *next = p->next;
        if (task)
            unload(task);
        unload(p);
        p = next;
    }
}
void Context::f_40f220() {
    primary.reserved &= ~1u;
    primary.time = 0.f;
    primary.position = -1;
    primary.section = -1;
    primary.unknown = -1;
    primary.owner = this;
    primary.auxiliary = 0;
    primary.lines[0].frames = 0;
    primary.lines[1].frames = 0;
    primary.lines[2].frames = 0;
    primary.lines[3].frames = 0;
    primary.lines[4].frames = 0;
    primary.lines[5].frames = 0;
    primary.lines[6].frames = 0;
    primary.lines[7].frames = 0;
    active = &primary;
    primary.stack.top = 0;
    primary.stack.base = 0;
    head.item = &primary;
    head.prev = nullptr;
    head.next = nullptr;
    head.owner = nullptr;
}

// The visible owner sequence supplies the real call context. Its entire outer procedure is not scored.
extern "C" __declspec(dllexport) int start_enemy_program(Enemy *e, const char *name, float delta) {
    e->context->f_40f2f0();
    e->context->f_40f220();
    e->context->f_56bf30(name);
    if (e->context->f_56b4e0(delta))
        return -1;
    e->status_flags |= 0x80000;
    return 0;
}
