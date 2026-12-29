__forceinline Slot::Slot() noexcept {
    type = 0;
    id = 0;
    device = nullptr;
    padIndex = 0;
    input.reset();
    memset(key, 0, sizeof(key));
    extra = 0;
}
// 401F60. Assign defaults for all four binding banks. Start replaces the first two.
Controller::Controller() noexcept
    : frame(0), count(0), focus(0), direct(nullptr), keyboard(nullptr), pad{nullptr}, selection{},
      wasFocused(0), playerOrder{} {
    for (int i = 0; i < 4; i++) {
        layout[i][0].key[1] = 1;
        layout[i][0].key[0] = 0;
        layout[i][0].key[2] = 2;
        layout[i][0].key[3] = 3;
        layout[i][0].key[4] = 4;
        layout[i][0].key[5] = -1;
        layout[i][0].key[6] = -1;
        layout[i][0].key[7] = -1;
        layout[i][0].key[8] = -1;
        layout[i][1].key[0] = 0;
        layout[i][1].key[1] = 1;
        layout[i][1].key[2] = 2;
        layout[i][1].key[3] = 5;
        layout[i][1].key[4] = 10;
        layout[i][1].key[5] = -1;
        layout[i][1].key[6] = -1;
        layout[i][1].key[7] = -1;
        layout[i][1].key[8] = -1;
        layout[i][2].key[0] = 90;
        layout[i][2].key[1] = 88;
        layout[i][2].key[2] = 67;
        layout[i][2].key[3] = 16;
        layout[i][2].key[4] = 27;
        layout[i][2].key[5] = 38;
        layout[i][2].key[6] = 40;
        layout[i][2].key[7] = 37;
        layout[i][2].key[8] = 39;
        layout[i][3].key[0] = 90;
        layout[i][3].key[1] = 88;
        layout[i][3].key[2] = 67;
        layout[i][3].key[3] = 16;
        layout[i][3].key[4] = 27;
        layout[i][3].key[5] = 71;
        layout[i][3].key[6] = 66;
        layout[i][3].key[7] = 86;
        layout[i][3].key[8] = 78;
        layout[i][4].key[0] = 40;
        layout[i][4].key[1] = 39;
        layout[i][4].key[2] = 38;
        layout[i][4].key[3] = 37;
        layout[i][4].key[4] = 27;
        layout[i][4].key[5] = 101;
        layout[i][4].key[6] = 98;
        layout[i][4].key[7] = 97;
        layout[i][4].key[8] = 99;
    }
    manager = this;
}
// Drop slots before releasing the shared device interfaces.
int __fastcall release_devices(Controller*);

int task_callback(void*);
__forceinline Controller::~Controller() {
    auto* mgr = chain_manager;
    auto* task = tick;
    if (task) {
        Hold guard(chain_lock);
        mgr->f_4d5990(task);
    }
    release_devices(this);
    manager = nullptr;
}
template <class T> __forceinline T* allocateOne() {
    debug_memory_resource mem;
    std::pmr::polymorphic_allocator<T> alloc(&mem);
    return alloc.template new_object<T>();
}
void destroy_manager() {
    Controller* p = manager;
    if (p) {
        p->~Controller();
        if (enter(&memory_lock) != 0) {
            raise_error(5);
        }
        if (memory_lock.depth == 0x7fffffff) {
            --memory_lock.depth;
            raise_error(6);
        }
        ::operator delete(p);
        leave(&memory_lock);
    }
}
__forceinline int __fastcall start_manager(Controller* c) {
    c->frame = 0;
    Task* node = allocateOne<Task>();
    node->flags |= 3;
    node->update = task_callback;
    node->on_add = nullptr;
    node->auxiliary = nullptr;
    node->argument = c;
    Chain::f_4d5c70(node, 2);
    c->tick = node;
    // Each copy moves a single 18-byte profile, including its last direction.
    memcpy(&c->layout[0][0], &key_layouts[0][0], sizeof(Bindings));
    memcpy(&c->layout[0][1], &key_layouts[0][1], sizeof(Bindings));
    memcpy(&c->layout[0][2], &key_layouts[0][2], sizeof(Bindings));
    memcpy(&c->layout[0][3], &key_layouts[0][3], sizeof(Bindings));
    memcpy(&c->layout[0][4], &key_layouts[0][4], sizeof(Bindings));
    memcpy(&c->layout[1][0], &key_layouts[1][0], sizeof(Bindings));
    memcpy(&c->layout[1][1], &key_layouts[1][1], sizeof(Bindings));
    memcpy(&c->layout[1][2], &key_layouts[1][2], sizeof(Bindings));
    memcpy(&c->layout[1][3], &key_layouts[1][3], sizeof(Bindings));
    memcpy(&c->layout[1][4], &key_layouts[1][4], sizeof(Bindings));
    refresh_devices(c);
    for (int i = 0; i < 4; i++) {
        input_view[i] = &device_input[i];
    }
    return 0;
}
Controller* create_manager() {
    Controller* p = allocateOne<Controller>();
    if (!p) {
        return nullptr;
    }
    start_manager(p);
    manager = p;
    return p;
}
// Unscored accessor. The shared configuration address is also visible to callers.
__declspec(dllexport) const int* assigned() {
    return controller_assignment;
}
