#include <array>
#pragma once
struct FrameTask;
struct TaskLinkOwner;
struct TaskLink {
    FrameTask *task;
    TaskLink *next,*prev;
    TaskLinkOwner *owner;
    __declspec(noinline) void unlink();
    inline void detach() {
        if(next)next->prev=prev;
        if(prev)prev->next=next;
        next=nullptr;prev=nullptr;owner=nullptr;
    }
    inline void add_after(TaskLink *value) {
        if(next){value->next=next;next->prev=value;}
        next=value;
        value->prev=this;
    }
    inline TaskLink *find(FrameTask *which) {
        for(auto *p=this;p;p=p->next) {
            if(p->task==which)return p;
        }
        return nullptr;
    }
};
struct TaskLinkOwner {
    TaskLink head;
    TaskLink *tail;
    inline void erase(TaskLink *node) {
        if(tail==node)tail=node->prev;
        node->detach();
    }
};
using FrameHandler=int(__cdecl *)(void*);
struct FrameTask {
    int priority;
    unsigned flags;
    FrameHandler update,on_add,auxiliary;
    TaskLink link;
    void *argument;
    FrameTask() {
        priority=0;flags=0;argument=nullptr;
        link.task=this;link.prev=nullptr;link.next=nullptr;link.owner=nullptr;
    }
};
struct TaskQueue {
    FrameTask update,draw;
    TaskLink *current;
    unsigned paused;
    __declspec(dllexport) __declspec(noinline) void remove(FrameTask *);
};
static_assert(sizeof(FrameTask)==0x28 && sizeof(TaskQueue)==0x58);
extern "C" TaskQueue *chain_manager;
struct NoticeSelection {
    __declspec(dllexport) int select(int);
    __declspec(dllexport) int move(int);
    __declspec(dllexport) NoticeSelection *f_40a700();
    int position,other,count;
    int saved_position[16],saved_count[16],depth;
    int excluded[16], wrap, excluded_count;
};
static_assert(sizeof(NoticeSelection)==0xd8);
class TaskInf {
public:
    unsigned state;
    FrameTask *update,*draw;
    TaskInf() {
        state=0;
        state|=2;
        update=nullptr;
        draw=nullptr;
    }
    virtual ~TaskInf() noexcept {}
    virtual void disable(){if(update)update->flags|=2;if(draw)draw->flags|=2;}
    virtual void enable(){if(update)update->flags&=~2u;if(draw)draw->flags&=~2u;}
};
