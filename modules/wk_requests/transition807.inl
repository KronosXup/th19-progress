
__declspec(dllexport) int __stdcall f_563750(int value) {
    auto *q=paired_state;
    CreationLock guard(pair_lock);
    if (!(q->flags & 0xc0)) {
        q->local=value;
        q->flags=(q->flags & ~0xa0u)|0x140u;
    }
    if (q->flags & 0x100) {
        if (!condition_store->current.available() || condition_store->current.current()->mode()<=1)
            q->flags &= ~0x100u;
        return 3;
    }
    return 0;
}

__declspec(dllexport) int __stdcall f_563460(int input) {
    auto *q=paired_state;
    CreationLock guard(pair_lock);
    if (q->side==0) {
        FrameInput data{4,input,unsigned(q->wait+3)};
        FrameInput *copy;
        {
            debug_memory_resource resource;
            std::pmr::polymorphic_allocator<Received> pool(&resource);
            copy=pool.new_object<Received>();
        }
        *copy=data;
        q->outgoing.append(reinterpret_cast<unsigned>(copy));
        capture_event(sizeof(data), &data);
        q->notify();
    }
    return 0;
}
