// The shared selector has nine consecutive entries and an independent overlay.
// Seven of the nine are part of the regular and highlighted page operations.
__forceinline void Object::show() {
    visible = true;
    for (Link *child = children; child; child = child->next)
        child->object->f_4cb450();
}
__forceinline void Handle::show() const {
    if (auto *o = animation->lookup(*this))
        o->show();
}
__forceinline void Handle::size_for_menu() const {
    if (auto *o = animation->lookup(*this)) {
        o->scale_x = 0.67f;
        o->scale_y = 0.67f;
    }
}
__forceinline void Handle::discard(Anm *pool) {
    if (Object *o = pool->lookup(*this)) {
        o->state = 1;
        for (Link *c = o->children; c; c = c->next)
            pool->f_4cb710(c->object);
    }
    v = 0;
}
struct Selector {
    u8 other[0x5a00];
    Handle pages[9], overlay;
    __declspec(dllexport) void f_4e4160(int, int) { overlay.hide(); }
};
extern "C" Selector *selector;
__declspec(dllexport) void f_409f40() {
    Anm *pool = animation;
    for (int i = 0; i < 9; ++i)
        selector->pages[i].discard(pool);
    selector->overlay.discard(pool);
}
__declspec(dllexport) void __stdcall f_40a000(int) {
    for (int i = 0; i < 7; ++i) {
        selector->pages[i].show();
        selector->pages[i].size_for_menu();
    }
    selector->pages[7].hide();
    selector->pages[7].size_for_menu();
    selector->overlay.hide();
}
__declspec(dllexport) void f_40a110() {
    for (int i = 0; i < 7; ++i)
        selector->pages[i].hide();
    selector->pages[0].show();
    selector->pages[0].size_for_menu();
    selector->pages[7].show();
    selector->pages[7].size_for_menu();
    selector->overlay.hide();
}
__declspec(dllexport) void f_40a250() {
    for (int i = 0; i < 7; ++i)
        selector->pages[i].hide();
    selector->pages[7].hide();
    selector->overlay.hide();
}
struct OptionNode {
    void *value;
    OptionNode *next;
};
struct Options {
    u8 header[32];
    OptionNode *first;
    int unknown[2], count;
};
struct ChoiceSource {
    Options *watch;
};
extern "C" ChoiceSource options;
struct Selection {
    u8 head[0x3a4];
    int count;
    u8 before[0xfb8 - 0x3a8];
    void *rows[512];
    int forward;
    __declspec(dllexport) int f_4e0ee0() {
        auto *p = options.watch->first;
        if (forward) {
            for (int i = 0; i < options.watch->count; ++i) {
                rows[i] = p->value;
                p = p->next;
            }
        } else {
            for (int i = 0; i < options.watch->count; ++i) {
                rows[options.watch->count - i - 1] = p->value;
                p = p->next;
            }
        }
        count = options.watch->count;
        return 0;
    }
};
static_assert(__builtin_offsetof(Selection, forward) == 0x17b8 &&
              __builtin_offsetof(Selector, overlay) == 0x5a24);
void Panel::f_50fac0() {
    for (int i = 0; i < 4; ++i) {
        left[i].show();
        right[i].show();
    }
    center.show();
    for (int i = 0; i < 4; ++i) {
        first[i].show();
        second[i].show();
    }
    extra.show();
    bottom.show();
    top.show();
}
