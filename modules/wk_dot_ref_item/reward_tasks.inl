namespace TaskSystem {
struct ScreenEffect;
using Handler = int(__cdecl *)(void *);
struct Task;
struct LinkOwner;
struct ChainLink {
    Task *task;
    ChainLink *next, *prev;
    LinkOwner *owner;
    __declspec(noinline) void unlink();
    __forceinline void detach();
    __forceinline ChainLink *find(Task *value) {
        for (auto *p = this; p; p = p->next) {
            if (p->task == value) {
                return p;
            }
        }
        return nullptr;
    }
    __forceinline void add_after(ChainLink *value) {
        if (next) {
            value->next = next;
            next->prev = value;
        }
        next = value;
        value->prev = this;
    }
};
struct LinkOwner {
    ChainLink head;
    ChainLink *tail;
    __forceinline void erase(ChainLink *node);
};
static_assert(offsetof(LinkOwner, tail) == 0x10);
struct Task {
    int priority;
    u32 flags;
    Handler update, on_add;
    int(__cdecl *auxiliary)(void *);
    ChainLink link;
    void *argument;
    __forceinline Task() {
        priority = 0;
        flags = 0;
        argument = nullptr;
        link.task = this;
        link.prev = nullptr;
        link.next = nullptr;
        link.owner = nullptr;
    }
};
// The two sentinels have the same link offsets as regular nodes.
struct Manager {
    Task update, draw;
    __forceinline void remove_guarded(Task *);
    ChainLink *current;
    u32 paused;
    __declspec(noinline) void remove(Task *);
};
static_assert(sizeof(Task) == 0x28 && sizeof(Manager) == 0x58);
extern "C" Manager *chain_manager;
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
__forceinline void LinkOwner::erase(ChainLink *node) {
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
namespace Chain {
// Resource lifetime ends before the callback is attached.
__forceinline Task *create() {
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<Task> pool(&resource);
    return pool.new_object<Task>();
}
__declspec(dllexport) __declspec(noinline) Task *__stdcall create_entry(Handler fn) {
    Task *e = create();
    e->flags |= 1;
    e->update = fn;
    e->on_add = nullptr;
    e->auxiliary = nullptr;
    return e;
}
__forceinline int insert(Manager *manager, bool draw, Task *e, int priority) {
    int result = 0;
    if (e->on_add) {
        result = e->on_add(e->argument);
        e->on_add = nullptr;
    }
    acquire(chain_lock);
    e->priority = priority;
    // Equal priorities insert before existing tasks.
    auto *prev = draw ? &manager->draw.link : &manager->update.link;
    while (prev->next && prev->next->task->priority < priority) {
        prev = prev->next;
    }
    prev->add_after(&e->link);
    leave(&chain_lock);
    return result;
}
__declspec(dllexport) __declspec(noinline) int __stdcall insert_draw(Task *e, int priority) {
    return insert(chain_manager, true, e, priority);
}
__declspec(dllexport) __declspec(noinline) int __stdcall insert_update(Task *e, int priority) {
    return insert(chain_manager, false, e, priority);
}
} // namespace Chain

extern "C" { Manager* chain_manager; }
}

int RewardPool::submit(int upper){
    animation->prepare_rewards(upper==1?12:6,side);
    if(active.cursor[active.depth] && ++active.depth>=4)active.depth=3;
    auto* node=active.head.edges.next;
    active.cursor[active.depth]=node?node->edges.next:nullptr;
    while(node){
        auto* item=node->object;node=active.cursor[active.depth];
        if(node)active.cursor[active.depth]=node->edges.next;
        auto& front=item->front;auto& back=item->back;
        if(!item->state || !front.active || item->delay>0 || !upper)continue;
        front.world=back.world=item->position;
        if(front.pos.y < -8.f){
            if(back.active){
                float fade=back.pos.y+8.f;back.pos.y=8.f;
                back.alpha_value=fade>=32.f?255:u8(int((fade/32.f)*255.f));
                animation->submit_reward(&back);
            }
            item->variant=1;
        }else{
            animation->submit_reward(&front);
            item->variant=0;
        }
    }
    active.cursor[active.depth]=nullptr;if(active.depth>0)--active.depth;
    return 1;
}
extern "C" __declspec(dllexport) int __cdecl draw_rewards_upper(RewardPool* p){
    if(pause_state && (pause_state->flags&4))return 1;
    return p->submit(1);
}
extern "C" __declspec(dllexport) int __cdecl draw_rewards_lower(RewardPool* p){
    if(pause_state && (pause_state->flags&4))return 1;
    return p->submit(0);
}
inline int RewardPool::attach(int side_index){
    using namespace TaskSystem::Chain;
    drop_sides[side_index].rewards=this;side=side_index;context=&drop_sides[side_index];
    auto* task=create_entry(reinterpret_cast<TaskSystem::Handler>(update_rewards));
    task->flags&=~2u;task->argument=this;insert_update(task,38);tick_task=task;
    task=create_entry(reinterpret_cast<TaskSystem::Handler>(draw_rewards_upper));
    task->flags&=~2u;task->argument=this;insert_draw(task,35);draw_upper=task;
    task=create_entry(reinterpret_cast<TaskSystem::Handler>(draw_rewards_lower));
    task->flags&=~2u;task->argument=this;insert_draw(task,19);draw_lower=task;
    reset_round();return 0;
}
namespace TaskSystem {
void Manager::remove(Task *e) {
    if (!e) {
        return;
    }
    ChainLink *item = update.link.find(e);
    if (!item) {
        item = draw.link.find(e);
    }
    if (!item) {
        return;
    }
    if (current == item) {
        current = item->next;
    }
    if (!item->prev) {
        return;
    }
    item->unlink();
    e->update = nullptr;
    if (e->flags & 1) {
        e->on_add = nullptr;
        e->auxiliary = nullptr;
        return_storage(e);
    }
}

}

inline TaskInf::TaskInf(){task_flags=0;task_flags|=2;tick_task=nullptr;draw_upper=nullptr;}
TaskInf::~TaskInf(){}
inline void TaskInf::disable(){if(tick_task)tick_task->flags|=2u;if(draw_upper)draw_upper->flags|=2u;}
void TaskInf::enable(){if(tick_task)tick_task->flags&=~2u;if(draw_upper)draw_upper->flags&=~2u;}
void ItemInf::disable(){TaskInf::disable();if(draw_lower)draw_lower->flags|=2u;}
void PickupImage::shutdown(){
    if(void *p=buffer){ScopedLock guard(allocation_guard);::operator delete(p);}
    buffer=nullptr;size=0;handle.v=0;position=-1;
    if(deferred)for(;;){}
}
RewardItem::RewardItem():hook{},queue(nullptr) {
    effect.v=0;position={0,0,0};velocity={0,0,0};
    age.previous=0;age.current=0;age.fraction=0;age.slot=0;
    speed=0;heading=0;age.flags=0;
    for(auto& x:aux)x=0;
    state=0;kind=0;variant=0;pull_speed=0;delay=0;stamp=0;arg=0;signal=0;side=0;context=nullptr;
}
RewardItem::~RewardItem() noexcept {}
inline ItemInf::ItemInf():owner_flags(0),draw_lower(nullptr),speed(0),spare(0),requests(0),dropped(0),reserved(0),state(0),rate(0),progress(0),frame_value(0),attract_center(0,0,0),side(0),context(nullptr){}
inline void unlink_reward_task(TaskSystem::Manager* mgr,TaskSystem::Task* task){
    if(task){ScopedLock guard(chain_lock);mgr->remove(task);}
}
ItemInf::~ItemInf(){
   unlink_reward_task(TaskSystem::chain_manager,tick_task);
   unlink_reward_task(TaskSystem::chain_manager,draw_upper);
   unlink_reward_task(TaskSystem::chain_manager,draw_lower);
}
extern "C" __declspec(dllexport) ItemInf* __fastcall create_side_items(int side) {
    ItemInf* item;
    {debug_memory_resource memory;std::pmr::polymorphic_allocator<ItemInf> arena(&memory);item=arena.new_object<ItemInf>();}
    if(!item)return nullptr;
    item->attach(side);
    return item;
}
static_assert(sizeof(TaskInf)==16 && sizeof(ItemInf)==0xff908);
