// TrophyInf's real inherited 0x58-byte owned task and integer command queue.
#include "network_queue.h"
#include "resource_log.h"
class TrophyInf;
extern "C" TrophyInf *trophy_panel;
struct TrophyRecord {
    unsigned char encoded[0x704];
    __declspec(dllexport) const char *decodeName() const;
};
static_assert(sizeof(TrophyRecord)==0x704);
// The test image supplies its own synthetic records. Exact original table
// extent is still to be confirmed; callers exercise only known in-range IDs.
extern "C" {
    extern TrophyRecord trophy_records[];
    extern char trophy_name[256];
    void __cdecl trophy_text(Manager *,Object *,unsigned,unsigned,int,int,const char*,...);
}
extern const char trophy_archive_name[],trophy_archive_failure[],trophy_title_format[],trophy_other_format[];

struct TrophyPhase {
    int previous,current,step;
    void change(int next) {previous=current;current=next;step=0;}
};
class TrophyInf : public TaskInf {
public:
    Bank *bank;
    NetworkCommandQueue pending;
    TrophyPhase phase_state;
    Clock age;
    Handle display[3];

    TrophyInf() noexcept
      : bank(nullptr) {
        phase_state.previous=0;phase_state.current=0;phase_state.step=0;
        age.previous=0;age.current=0;age.fraction=0.f;age.slot=0;age.flags=0;
        display[0].v=0;display[1].v=0;display[2].v=0;
      }
    ~TrophyInf() noexcept override {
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
    trophy_panel=nullptr;
}
    __declspec(dllexport) void transition(int next);
    __declspec(dllexport) int step();
    __declspec(dllexport) int initialize(int id);
    void activate() override {update->flags|=2;draw->flags|=2;}
};
static_assert(sizeof(TrophyInf)==0x58 && __builtin_offsetof(TrophyInf,pending)==0x14 &&
              __builtin_offsetof(TrophyInf,phase_state)==0x2c &&
              __builtin_offsetof(TrophyInf,age)==0x38 &&
              __builtin_offsetof(TrophyInf,display)==0x4c);



void TrophyInf::transition(int next) {
    phase_state.change(next);
    assign_time(age,0);
}
const char *TrophyRecord::decodeName() const {
    unsigned char key=0x77,delta=7;
    const unsigned char *source=encoded;
    unsigned char value;
    do {
        value=*source^key;
        key+=delta;
        delta+=0x10;
        trophy_name[source-encoded]=static_cast<char>(value);
        ++source;
    }while(value);
    return trophy_name;
}
extern "C" __declspec(dllexport) int __cdecl trophy_draw(void*) {return 1;}
extern "C" __declspec(dllexport) int __cdecl trophy_step(void*p) {
    return static_cast<TrophyInf*>(p)->step();
}
int TrophyInf::step() {
    switch(phase_state.current) {
    case 2:
        display[0].dispose();
        display[1].dispose();
        display[2].dispose();
        static_cast<TaskInf*>(this)->~TaskInf();
        return_storage(this);
        return 1;
    case 0:
        if(!pending.commands.empty()) {
            int id=pending.dequeue(0);
            transition(1);
            Handle handle;
            bank->support_4cb960(&handle,bank->number,0,nullptr,0.f,-1,4,nullptr);
            display[0]=handle;
            bank->support_4cb960(&handle,bank->number,7,nullptr,0.f,-1,4,nullptr);
            display[1]=handle;
            bank->support_4cb960(&handle,bank->number,8,nullptr,0.f,-1,4,nullptr);
            display[2]=handle;
            const char *name=trophy_records[id].decodeName();
            Manager *manager=animation;
            Object *object=manager->lookup(display[1]);
            if(!object)display[1].v=0;
            trophy_text(manager,object,0x80c0c0,0,9,0,trophy_title_format,name);
            manager=animation;
            object=manager->lookup(display[2]);
            if(!object)display[2].v=0;
            trophy_text(manager,object,0x80c0c0,0,9,0,trophy_other_format);
            notice.enqueue(0x4f,0);
        }
        [[fallthrough]];
    case 1:
        if(age.current>=240) {
            if(!pending.commands.empty())transition(0);
            else transition(2);
        }
        break;
    default:
        break;
    }
    age++;
    return 1;
}
int TrophyInf::initialize(int id) {
    bank=support_4ce870(0x37,trophy_archive_name);
    if(!bank) {
        report_resource_failure(&resource_log,trophy_archive_failure);
        return -1;
    }
    FrameTask *task=support_4d5a60(trophy_step);
    task->flags|=2;
    task->argument=this;
    support_4d5c70(task,17);
    update=task;
    task=create_notice_owned<FrameTask>();
    task->flags|=3;
    task->update=trophy_draw;
    task->on_add=nullptr;
    task->auxiliary=nullptr;
    task->argument=this;
    support_4d5bb0(task,91);
    draw=task;
    pending.enqueue(id);
    phase_state.change(0);
    assign_time(age,0);
    return 0;
}
__declspec(dllexport) TrophyInf *__fastcall announce_trophy(int id) {
    auto *world=network_world;
    auto &record=world->record;
    if(record.checksum!=record.network_checksum())record_status=-2;
    // The original uses record offset 0xac + the trophy identifier.
    if(world->record.payload[8+id])return nullptr;
    world->record.payload[8+id]=1;
    record.refresh();
    if(trophy_panel) {
        trophy_panel->pending.enqueue(id);
        return trophy_panel;
    }
    TrophyInf *trophy;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<TrophyInf> pool(&resource);
        trophy_panel=trophy=pool.new_object<TrophyInf>();
    }
    if(!trophy)return nullptr;
    if(trophy->initialize(id)!=0) {
        destroy_task(trophy);
        return nullptr;
    }
    return trophy;
}
