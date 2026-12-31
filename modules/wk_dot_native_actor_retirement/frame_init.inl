// Construction owns the stack and interpolation records. The caller binds the script afterwards.
inline Stack::Stack() {
    clear_bytes(storage, 0, sizeof(storage));
    top = 0;
    base = 0;
}
Frame::Frame() noexcept
    : time(0.f), section(0), position(0), unknown(0), owner(nullptr), auxiliary(0), rank(0), bases{},
      reserved(0) {}
int Context::f_5682d0(int id, int first) {
    Frame *child;
    {
        debug_memory_resource memory;
        std::pmr::polymorphic_allocator<Frame> frames(&memory);
        child = frames.new_object<Frame>();
    }
    FrameLink *node;
    {
        debug_memory_resource memory;
        std::pmr::polymorphic_allocator<FrameLink> links(&memory);
        node = links.new_object<FrameLink>();
    }
    child->owner = this;
    child->time = 0.f;
    child->position = -1;
    child->section = -1;
    child->unknown = id;
    child->rank = active->rank;
    node->item = child;
    node->prev = nullptr;
    node->next = nullptr;
    node->owner = nullptr;
    node->after(&head);
    return active->enter_section(child, first, node);
}
