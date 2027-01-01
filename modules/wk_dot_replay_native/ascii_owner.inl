#include "ascii_owner.h"

inline void remove_ascii_job(FrameTask *job) {
        auto *queue=chain_manager;
        if(job) {
            acquire(chain_lock);
            queue->remove(job);
            _Mtx_unlock(&chain_lock);
        }
}

AsciiInf::~AsciiInf() noexcept {
    remove_ascii_job(update);
    remove_ascii_job(draw);
    remove_ascii_job(text_update);
    remove_ascii_job(text_draw);
    remove_ascii_job(overlay_update);
    remove_ascii_job(overlay_draw);
    animation->f_4cdc10(2);
    animation->f_4cdc10(0);
    ascii_manager=nullptr;
}
void AsciiInf::activate() {
    update->flags|=2;
    draw->flags|=2;
    text_update->flags|=2;
    text_draw->flags|=2;
    overlay_update->flags|=2;
    overlay_draw->flags|=2;
}

__declspec(dllexport) void close_ascii() {
    AsciiInf *owner=ascii_manager;
    if(owner) {owner->~AsciiInf();return_storage(owner);}
}

 #include <algorithm>
#include <cstring>
void AsciiInf::expireMessages() {
    int live=0;
    int left=std::min(count,320);
    int index=-1;
    AsciiMessage *out=messages;
    AsciiMessage *in=messages;
    if(left) {
        do {
            ++index;
            if(--in->lifetime>=0) {
                if(live!=index)*out=*in;
                ++live;
                ++out;
            }
            ++in;
        }while(--left);
    }
    count=live;
}
inline int AsciiInf::nextEpoch() {
    expireMessages();
    ++epoch;
    return 1;
}
__declspec(dllexport) int __cdecl ascii_update(void *owner) {
    return static_cast<AsciiInf*>(owner)->nextEpoch();
}

// Construction and publication of the actual owner, before attaching the font
// bank and scheduled callbacks. The latter is a separate lifecycle phase.
__declspec(dllexport) AsciiInf *create_ascii_owner() {
    AsciiInf *owner;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<AsciiInf> pool(&resource);
        ascii_manager=owner=pool.new_object<AsciiInf>();
        owner->color=0xffffffffu;
        owner->shadow=0xff000000u;
        owner->first=1.f;
        owner->second=1.f;
        owner->unknown=0;
    }
    return owner;
}
