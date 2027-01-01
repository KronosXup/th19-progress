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
    __declspec(dllexport) NoticeSelection *support_40a700();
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
    virtual void activate(){if(update)update->flags|=2;if(draw)draw->flags|=2;}
    virtual void deactivate(){if(update)update->flags&=~2u;if(draw)draw->flags&=~2u;}
};
class NoticeInf;
extern "C" NoticeInf *notice_panel;
class NoticeInf : public TaskInf {
public:
    int phase;
    Clock time;
    NoticeSelection selection;
    std::array<unsigned,6> slots;
    unsigned a,b,c,d;
    void *origin;
    Bank *bank;
    unsigned f,g,h;
    unsigned arguments[32];
    int status;
    NoticeInf() {
        phase=0;
        time.previous=0;time.current=0;time.fraction=0;time.slot=0;time.flags=0;
        selection.support_40a700();
        slots={};
        a=0;b=0;c=0;d=0;origin=nullptr;bank=nullptr;f=0;g=0;h=0;
        clear_bytes(arguments,0,sizeof(arguments));
        status=0;
    }
    ~NoticeInf() noexcept override {
        FrameTask *job=update;
        TaskQueue *queue=chain_manager;
        if(job) {
            acquire(chain_lock);
            queue->remove(job);
            _Mtx_unlock(&chain_lock);
            queue=chain_manager;
        }
        job=draw;
        if(job) {
            acquire(chain_lock);
            queue->remove(job);
            _Mtx_unlock(&chain_lock);
        }
        animation->support_4cdc10(0x2f);
        animation->support_4cdc10(0x39);
        notice_panel=nullptr;
    }
    int step();
    void activate() override {update->flags|=2;draw->flags|=2;}
};
static_assert(sizeof(TaskInf)==0x10 && sizeof(NoticeInf)==0x1c0 && __builtin_offsetof(NoticeInf,c)==0x120);
