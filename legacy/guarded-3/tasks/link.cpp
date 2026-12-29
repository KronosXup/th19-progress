#include "chain.h"

// An owner also records the last node. A plain chain only needs the neighbors patched.
__forceinline void ChainLink::detach() {
    if (next) {
        next->prev = prev;
    }
    if (prev) {
        prev->next = next;
    }
    next = nullptr;
    prev = nullptr;
    owner = nullptr;
}
__forceinline void LinkOwner::erase(ChainLink* node) {
    if (tail == node) {
        tail = node->prev;
    }
    node->detach();
}
void ChainLink::unlink() {
    if (owner) {
        owner->erase(this);
    } else {
        detach();
    }
}
