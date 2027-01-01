#pragma once
struct RewardPool;
struct DropWatch;
struct Profile;
struct DropView {
    u8 head[0x81570c];
    Bank *items;
};
struct FocusGate {
    u8 before[0x4b78];
    int available;
};
struct GaugeControl {
    u8 prefix[0x18];
    int active;
};
struct DropSide {
    DropView *view;
    u8 a[4];
    FocusGate *focus_gate;
    RewardPool *rewards;
    u8 b[12];
    GaugeControl *control;
    DropWatch *watch;
    u8 c[4];
    PanelOwner *panel;
    Profile *profile;
    u8 d[12];
};
struct DropMeter {
    u8 before[0x190];
    int count;
    u8 before_records[0x1b4-0x194];
    int records[256];
    u8 secondary[0x400];
    int record_count;
    __declspec(noinline) int normalize();
    __declspec(dllexport) void f_537aa0(int value,int times);
};
struct RewardList;
struct RewardNode {
    void *value;
    RewardNode *next, *previous;
    RewardList *owner;
    __forceinline void unlink_edges();
    __declspec(noinline) void detach();
};
struct RewardList {
    __declspec(noinline) void push(RewardNode *n);
    __forceinline RewardNode *first();
    __forceinline RewardNode *next();
    __forceinline void end();
    RewardNode head;
    RewardNode *last;
    RewardNode *scan[4];
    int depth;
    __forceinline void erase(RewardNode *n);
    __forceinline void attach(RewardNode *n) {
        if (head.next) {
            n->next = head.next;
            head.next->previous = n;
        }
        head.next = n;
        n->previous = &head;
        head.owner = this;
        if (last == &head)
            last = n;
    }
};
struct RewardEntry : RewardNode {
    RewardList *home;
    Object first_vm, second_vm;
    Handle effect;
    __declspec(dllexport) void f_5208e0();
    __declspec(dllexport) int f_520960();
    __declspec(dllexport) int support_520a60();
    Vec pos, velocity;
    float speed, angle;
    Clock lifetime;
    u8 to_state[0xcc8 - 0xcb4];
    int state, kind, original, unknown, flags, group, extra, notice_index, player;
    DropSide *side;
};
static_assert(sizeof(DropSide) == 60 && __builtin_offsetof(DropSide, watch) == 32);
static_assert(sizeof(RewardList) == 40 && sizeof(RewardEntry) == 0xcf0 &&
              __builtin_offsetof(RewardEntry, lifetime) == 0xca0);
extern "C" {
extern DropMeter drop_meter;
extern DropSide drop_sides[2];
}

extern "C" const int item_patterns[16][2];
