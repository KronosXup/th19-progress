#pragma once
struct RewardPool;
struct DropWatch;
struct Profile;
struct DropView;
struct DropSide {
    DropView *view;
    u8 a[8];
    RewardPool *rewards;
    u8 b[16];
    DropWatch *watch;
    u8 c[4];
    PanelOwner *panel;
    Profile *profile;
    u8 d[12];
};
struct DropMeter {
    u8 before[0x190];
    int count;
    __declspec(noinline) int normalize();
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
    u8 to_motion[0xc80 - 16];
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
