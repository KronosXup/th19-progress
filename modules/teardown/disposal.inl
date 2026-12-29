extern "C" Lock allocation_guard;
void __cdecl operator delete(void *) noexcept;
__forceinline void release_storage(void *ptr) {
    if (enter(&allocation_guard) != 0)
        raise_error(5);
    if (allocation_guard.depth == 0x7fffffff) {
        --allocation_guard.depth;
        raise_error(6);
    }
    ::operator delete(ptr);
    leave(&allocation_guard);
}
template <typename T> __forceinline void dispose(T *ptr) {
    if (ptr) {
        ptr->finish(0);
        release_storage(ptr);
    }
}
__forceinline void Node::reset() {
    if (next)
        next->prev = prev;
    if (prev)
        prev->next = next;
    next = nullptr;
    prev = nullptr;
    head = nullptr;
}
__forceinline void LinkHead::erase(Node *item) {
    if (tail == item)
        tail = item->prev;
    item->reset();
}
__forceinline void Node::detach() {
    if (head)
        head->erase(this);
    else
        reset();
}
__declspec(dllexport) void __stdcall f_402860(Disposable *p) { dispose(p); }
__declspec(dllexport) void __stdcall f_4078c0(void *p) {
    if (p)
        release_storage(p);
}
struct Cursor {
    static __forceinline Node *begin(Waiting &q) {
        if (q.pending[q.level]) {
            if (++q.level >= 4)
                q.level = 3;
        }
        auto *p = q.head.next;
        if (p)
            q.pending[q.level] = p->next;
        else
            q.pending[q.level] = nullptr;
        return p;
    }
    static __forceinline Node *next(Waiting &q) {
        auto *p = q.pending[q.level];
        if (p)
            q.pending[q.level] = p->next;
        return p;
    }
    static __forceinline void close(Waiting &q) {
        q.pending[q.level] = nullptr;
        if (q.level > 0)
            --q.level;
    }
};
__declspec(dllexport) void __fastcall f_4133d0(Drain *task) {
    for (Node *node = Cursor::begin(task->queue); node; node = Cursor::next(task->queue)) {
        auto *item = static_cast<Queued *>(node->object);
        item->node.detach();
        dispose(static_cast<Queued *>(node->object));
    }
    Cursor::close(task->queue);
    task->marked = 0;
}
__declspec(dllexport) int __fastcall f_418bd0(LinkedObject *p) {
    p->node.detach();
    dispose(p);
    return 0;
}
__declspec(dllexport) int __cdecl f_4b9fa0(Disposable *p) {
    dispose(p);
    return 0;
}
__declspec(dllexport) void __cdecl f_516cf0() {
    PauseState *screen = pause_state;
    pause_display = 0;
    dispose(screen);
}

__declspec(dllexport) void __fastcall f_4e3740(Disposable *ptr) { dispose(ptr); }
__declspec(dllexport) void __fastcall f_4e54d0(Disposable *ptr) { dispose(ptr); }
__declspec(dllexport) void __fastcall f_4ecba0(Disposable *ptr) { dispose(ptr); }
__declspec(dllexport) void __fastcall f_51a6e0(Disposable *ptr) { dispose(ptr); }
__declspec(dllexport) void __fastcall f_523840(Disposable *ptr) { dispose(ptr); }
__declspec(dllexport) void __fastcall f_5376f0(Disposable *ptr) { dispose(ptr); }
__declspec(dllexport) void __fastcall f_553e60(Disposable *ptr) { dispose(ptr); }
__declspec(dllexport) void __fastcall f_55c150(Disposable *ptr) { dispose(ptr); }
__declspec(dllexport) void __cdecl f_507c40() { dispose(single_5d1a40); }
__declspec(dllexport) void __cdecl f_51e090() { dispose(single_5d1bdc); }
__declspec(dllexport) void __cdecl f_55bc40() { dispose(single_5d1c18); }
__declspec(dllexport) void __fastcall f_4dd9e0(int side) {
    auto &slot = drop_sides[side].members[8];
    dispose(slot);
    slot = nullptr;
}
__declspec(dllexport) void __fastcall f_4eda10(int side) {
    auto &slot = drop_sides[side].members[7];
    dispose(slot);
    slot = nullptr;
}
__declspec(dllexport) void __fastcall f_4f7160(int side) {
    auto &slot = drop_sides[side].members[4];
    dispose(slot);
    slot = nullptr;
}
__declspec(dllexport) void __fastcall f_505e40(int side) {
    auto &slot = drop_sides[side].members[10];
    dispose(slot);
    slot = nullptr;
}
__declspec(dllexport) void __fastcall f_50b440(int side) {
    auto &slot = drop_sides[side].members[2];
    if (slot) {
        dispose(slot);
        slot = nullptr;
    }
}
__declspec(dllexport) void __fastcall f_51fd30(int side) {
    auto &slot = drop_sides[side].members[12];
    if (slot) {
        dispose(slot);
        slot = nullptr;
    }
}
__declspec(dllexport) void __fastcall f_521af0(int side) {
    auto &slot = drop_sides[side].members[3];
    dispose(slot);
    slot = nullptr;
}
__declspec(dllexport) void __fastcall f_5535e0(int side) {
    auto &slot = drop_sides[side].members[9];
    dispose(slot);
    slot = nullptr;
}
