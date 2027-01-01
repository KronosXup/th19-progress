#pragma once
struct RewardPool;
struct DropWatch;
struct Profile;
struct DropView {
    u8 head[0x81570c];
    Bank *items;
};
struct TriggerEnemy {
    u8 before_position[0x1278];Vec position;
    u8 before_id[0x6858-0x1278-sizeof(Vec)];unsigned id;
};
struct TriggerEnemies : HookQueue<TriggerEnemy> {
    Hook<TriggerEnemy> *cursors[4];
    int depth;
    Hook<TriggerEnemy> *first() {
        if(cursors[depth]&&++depth>=4)depth=3;
        auto *n=head.edges.next;
        cursors[depth]=n?n->edges.next:nullptr;return n;
    }
    Hook<TriggerEnemy> *advance() {
        auto *n=cursors[depth];if(n)cursors[depth]=n->edges.next;return n;
    }
    void end(){cursors[depth]=nullptr;if(depth>0)--depth;}
};
static_assert(sizeof(TriggerEnemies)==40&&__builtin_offsetof(TriggerEnemy,id)==0x6858);
struct FocusGate {
    u8 before_count[0x4c];
    int enemy_count;
    u8 before[0x4adc - 0x50];
    Bank *effects;
    u8 before_enemies[0x4b4c - 0x4ae0];
    TriggerEnemies enemies;
    u8 before_available[0x4b78-0x4b4c-sizeof(TriggerEnemies)];
    int available;
    __declspec(noinline) TriggerEnemy *lookupTriggerEnemy(unsigned);
};
static_assert(__builtin_offsetof(FocusGate,enemies)==0x4b4c&&__builtin_offsetof(FocusGate,available)==0x4b78);
struct AttackStatus;
struct SideAttack;
struct AttackControl {
    u8 header[0x14];
    SideAttack *object;
    int active;
};

struct DropSide {
    DropView *view;
    u8 *player;
    FocusGate *focus_gate;
    RewardPool *rewards;
    AttackStatus *status;
    u8 b[8];
    AttackControl *control;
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
    __declspec(dllexport) void support_5208e0();
    __declspec(dllexport) int support_520960();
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
