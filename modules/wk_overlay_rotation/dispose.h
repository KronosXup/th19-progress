#pragma once
struct SideRecord {
    Disposable *members[15];
};
struct LinkHead;
struct Node {
    void *object;
    Node *next, *prev;
    LinkHead *head;
    __forceinline void detach();
    __forceinline void reset();
};
struct LinkHead {
    Node head;
    Node *tail;
    __forceinline void erase(Node *);
};
struct LinkedObject : Disposable {
    u8 fields[0x128 - 4];
    Node node;
};
struct Queued {
    virtual void reserved0() = 0;
    virtual void reserved1() = 0;
    virtual void reserved2() = 0;
    virtual void reserved3() = 0;
    virtual void reserved4() = 0;
    virtual void reserved5() = 0;
    virtual void reserved6() = 0;
    virtual void reserved7() = 0;
    virtual void reserved8() = 0;
    virtual void reserved9() = 0;
    virtual void reserved10() = 0;
    virtual void reserved11() = 0;
    virtual void reserved12() = 0;
    virtual void reserved13() = 0;
    virtual void reserved14() = 0;
    virtual void reserved15() = 0;
    virtual void reserved16() = 0;
    virtual void reserved17() = 0;
    virtual void reserved18() = 0;
    virtual void reserved19() = 0;
    virtual void reserved20() = 0;
    virtual void reserved21() = 0;
    virtual void reserved22() = 0;
    virtual void reserved23() = 0;
    virtual void reserved24() = 0;
    virtual void reserved25() = 0;
    virtual void reserved26() = 0;
    virtual void reserved27() = 0;
    virtual void reserved28() = 0;
    virtual void reserved29() = 0;
    virtual void reserved30() = 0;
    virtual void reserved31() = 0;
    virtual void reserved32() = 0;
    virtual void reserved33() = 0;
    virtual void finish(int flag) = 0;
    u32 flags;
    Node node;
};
struct Waiting : LinkHead {
    Node *pending[4];
    int level;
};
struct Drain {
    u8 unknown[16];
    Waiting queue;
    int marked;
};
extern "C" {
extern SideRecord drop_sides[2];
extern Disposable *single_5d1a40, *single_5d1bdc, *single_5d1c18;
extern unsigned pause_display;
}
static_assert(sizeof(SideRecord) == 60);
static_assert(__builtin_offsetof(LinkedObject, node) == 0x128 && __builtin_offsetof(Queued, node) == 8);
static_assert(__builtin_offsetof(Drain, marked) == 0x38 && __builtin_offsetof(Waiting, pending) == 0x14);
