#include "notice_owner.h"
void TaskLink::unlink() {
    if(owner)owner->erase(this);
    else detach();
}
void TaskQueue::remove(FrameTask *e) {
    if(!e)return;
    auto *item=update.link.find(e);
    if(!item)item=draw.link.find(e);
    if(!item)return;
    if(current==item)current=item->next;
    if(!item->prev)return;
    item->unlink();
    e->update=nullptr;
    if(e->flags&1) {
        e->on_add=nullptr;
        e->auxiliary=nullptr;
        return_storage(e);
    }
}
__declspec(dllexport) void support_5369b0() {
    NoticeInf *panel=notice_panel;
    if(panel) {
        panel->~NoticeInf();
        return_storage(panel);
    }
}

__declspec(dllexport) void __stdcall destroy_task(TaskInf *task) {
    if(task) {
        task->~TaskInf();
        return_storage(task);
    }
}
