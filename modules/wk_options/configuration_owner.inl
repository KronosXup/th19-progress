#include "task_owner.h"
#include <cstdlib>
static inline void destroyTaskStorage(void *p) {
    acquire(allocation_guard);
    ::operator delete(p);
    _Mtx_unlock(&allocation_guard);
}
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
        destroyTaskStorage(e);
    }
}
class OptionTaskInf : public TaskInf {
public:
    unsigned other;
    NoticeSelection choice;
    OptionClock first;
    MenuPos position;
    OptionClock second,third;
    int close_on_cancel,phase;
    __declspec(dllexport) int update_menu();
    __declspec(dllexport) void change_phase(int value);
    __declspec(dllexport) ~OptionTaskInf() noexcept override;
    void disable() override {
        update->flags|=2;
        draw->flags|=2;
    }
};
static_assert(sizeof(OptionTaskInf)==0x13c && offsetof(OptionTaskInf,choice)==0x14&&offsetof(OptionTaskInf,first)==0xec&&offsetof(OptionTaskInf,position)==0x100&&offsetof(OptionTaskInf,second)==0x10c&&offsetof(OptionTaskInf,third)==0x120);
extern "C" {extern Lock chain_lock;extern OptionTaskInf *option_menu;}
OptionTaskInf::~OptionTaskInf() noexcept {
    auto *manager=chain_manager;
    if(update) {
        std::lock_guard<Lock> lock(chain_lock);
        manager->remove(update);
    }
    if(draw) {
        std::lock_guard<Lock> lock(chain_lock);
        chain_manager->remove(draw);
    }
    option_menu=nullptr;
    save_configuration();
}

static void release_option(OptionTaskInf *task) {
    if(!task)return;
    task->~OptionTaskInf();
    acquire(allocation_guard);
    ::operator delete(task);
    _Mtx_unlock(&allocation_guard);
}
