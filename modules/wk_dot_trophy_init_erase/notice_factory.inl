NoticeSelection *NoticeSelection::support_40a700() {
    position=0;
    other=0;
    count=999;
    clear_bytes(saved_position,0,sizeof(saved_position));
    clear_bytes(saved_count,0,sizeof(saved_count));
    depth=0;
    clear_bytes(excluded,0,sizeof(excluded));
    wrap=1;
    excluded_count=0;
    return this;
}
template<class T> inline T *create_notice_owned() {
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<T> pool(&resource);
    return pool.template new_object<T>();
}
__declspec(dllexport) __declspec(noinline) FrameTask *__stdcall support_4d5a60(FrameHandler fn) {
    auto *e=create_notice_owned<FrameTask>();
    e->flags|=1;
    e->update=fn;
    e->on_add=nullptr;
    e->auxiliary=nullptr;
    return e;
}
template<bool draw> inline int insert_notice_task(TaskQueue *manager,FrameTask *e,int priority) {
    int result=0;
    if(e->on_add) {
        result=e->on_add(e->argument);
        e->on_add=nullptr;
    }
    acquire(chain_lock);
    e->priority=priority;
    auto *prev=draw?&manager->draw.link:&manager->update.link;
    while(prev->next && prev->next->task->priority<priority)prev=prev->next;
    prev->add_after(&e->link);
    _Mtx_unlock(&chain_lock);
    return result;
}
__declspec(dllexport) __declspec(noinline) int __stdcall support_4d5c70(FrameTask *e,int priority) {
    return insert_notice_task<false>(chain_manager,e,priority);
}
__declspec(dllexport) __declspec(noinline) int __stdcall support_4d5bb0(FrameTask *e,int priority) {
    return insert_notice_task<true>(chain_manager,e,priority);
}
__declspec(dllexport) void __cdecl support_536960();
extern "C" {
    int __cdecl panel_step_b(void*p) {return static_cast<NoticeInf *>(p)->step();}
    int __cdecl panel_draw_b(void*) {return 1;}

    struct ScheduleTag { ScheduleTag(){} };
    void __stdcall schedule_panel(void (__cdecl *fn)(),ScheduleTag);
}
__declspec(dllexport) NoticeInf *__fastcall support_5364e0(void *owner) {
    NoticeInf *p;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<NoticeInf> pool(&resource);
        notice_panel=p=pool.new_object<NoticeInf>();
    }
    if(!p)return nullptr;
    FrameTask *task=support_4d5a60(panel_step_b);
    task->flags&=~2u;
    task->argument=p;
    support_4d5c70(task,16);
    p->update=task;
    task=create_notice_owned<FrameTask>();
    auto bits=task->flags;
    task->update=panel_draw_b;
    task->on_add=nullptr;
    task->auxiliary=nullptr;
    task->argument=p;
    task->flags=(bits&~2u)|1;
    support_4d5bb0(task,90);
    p->draw=task;
    schedule_panel(support_536960,ScheduleTag{});
    Clock &time=p->time;
    if(!(time.flags&1)) {
        time.slot=0;
        time.flags|=1;
    }
    time.current=0;
    time.fraction=0;
    time.previous=-1;
    p->origin=owner;
    p->phase=0;
    return p;
}
#include "record.h"
extern "C" int record_status;
u8 NetworkInputRecord::network_checksum() const {
    u8 sum=0;
    for(int at=reinterpret_cast<int>(payload),end=reinterpret_cast<int>(payload+sizeof(payload));at<end;++at)sum+=*reinterpret_cast<const u8 *>(at);
    return sum;
}
void NetworkInputRecord::refresh() {
    checksum=network_checksum();
    ++payload[0x2cf-0xa4+(rng4.next()&31)];
    ++checksum;
    after_payload+=2;
    ++post[(rng4.next()&31)];
}
__declspec(dllexport) int support_55a7c0() {
    if(!notice_panel) {
        auto *world=network_world;
        NetworkInputRecord &rec=world->record;
        if(rec.checksum!=rec.network_checksum())record_status=-2;
        if(static_cast<int>(world->queue_size)>0) {
            void *owner=reinterpret_cast<void *>(world->queue[--world->queue_size]);
            rec.refresh();
            support_5364e0(owner);
            return 1;
        }
    } else if(notice_panel->c==0) {
        return 1;
    } else {
        support_5369b0();
    }
    return 0;
}
