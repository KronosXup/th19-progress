#include "area_platform.h"
void Notice::support_4bb8a0(int id, float horizontal) {
    enqueue(id, int(horizontal*1000.f/192.f));
}
extern "C" __declspec(dllexport) void submit_location(Notice *queue, int id, float horizontal) {
    queue->support_4bb8a0(id,horizontal);
}
extern "C" __declspec(dllexport) __declspec(noinline) void __stdcall stop_channel(int id) {
    if (id<0) {
        for (auto &channel : notice.channels) {
            auto *d = channel.device;
            channel.was_playing = 0;
            if (d) {
                unsigned value;
                d->status(&value);
                channel.was_playing = value & 1;
                channel.device->stop();
            }
        }
        return;
    }
    for (auto &entry : notice.requests) {
        if (entry.id<0) {
            entry.id = id;
            entry.count = ~0u;
            return;
        }
        if (entry.id==id) {
            entry.count = ~0u;
            return;
        }
    }
}
extern "C" __declspec(noinline) ScreenFlash *make_flash(int kind, int limit, int a, int b, int spare,
                                                       int priority, int side) {
    ScreenFlash *p;
    {
        debug_memory_resource mem;
        std::pmr::polymorphic_allocator<ScreenFlash> pool(&mem);
        p = pool.allocate(1);
        p->initialize();
    }
    if (!p) return nullptr;
    p->side=side;
    p->register_tasks(kind,limit,a,b,0,priority);
    return p;
}
struct FlashInputs { int kind, duration, a, b, spare, priority, side; };
extern "C" __declspec(dllexport) ScreenFlash *submit_flash(const FlashInputs *r) {
    return make_flash(r->kind,r->duration,r->a,r->b,r->spare,r->priority,r->side);
}
