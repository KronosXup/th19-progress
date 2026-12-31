extern "C" {
extern Lock worker_lock,task_lock;
extern void* card_task_manager;
extern void* card_ability_texts;
extern void (__cdecl* join_card_worker)(SceneWorker*);
extern void (__cdecl* remove_card_task)(void*,FrameTask*);
extern void (__cdecl* unload_card_bank)(Manager*,int);
extern void (__cdecl* free_card_texts)(void*);
}
struct WorkerGuard {
    Lock& lock;
    explicit WorkerGuard(Lock& v):lock(v){
        if(enter(&lock))raise_error(5);
        if(lock.depth==0x7fffffff){--lock.depth;raise_error(6);}
    }
    ~WorkerGuard() noexcept {leave(&lock);}
};
void SceneWorker::finish(){
    WorkerGuard hold(worker_lock);
    stopping=1;
    if(thread_id)join_card_worker(this);
}
SceneWorker::~SceneWorker(){
    finish();
    if(thread_id)raise_error(1);
}
inline TaskInf::TaskInf(){
    owner_flags=0;
    owner_flags|=2;
    tick_task=nullptr;
    draw_task=nullptr;
}
TaskInf::~TaskInf(){}
void TaskInf::disable(){if(tick_task)tick_task->flags|=2;if(draw_task)draw_task->flags|=2;}
void TaskInf::enable(){if(tick_task)tick_task->flags&=~2u;if(draw_task)draw_task->flags&=~2u;}
inline AbilityInf::AbilityInf(){
    effects=nullptr;
    bank=nullptr;
    menu=nullptr;
    list_count=0;
    counts[0]=0;counts[1]=0;counts[2]=0;special_count=0;
    clear_bytes(card_counters,0,sizeof(card_counters));
    main_icon.v=0;
    selected=nullptr;
    for(auto& handle:small_icons)handle.v=0;
    shown[0]=nullptr;
    clear_bytes(shown+1,0,63*sizeof(*shown));
    strip_age.previous=0;strip_age.current=0;strip_age.fraction=0.f;strip_age.slot=0;
    strip_open=0;strip_age.flags=0;
    for(auto& handle:strip)handle.v=0;
    for(auto& handle:active_icons)handle.v=0;
    active_cards[0]=nullptr;
    clear_bytes(active_cards+1,0,255*sizeof(*active_cards));
    strip_scale=0.f;last_scale=0;resources_loaded=0;owns_texts=0;
    clear_bytes(&restore_state,0,sizeof(restore_state));
    clear_bytes(cached_cards,0,sizeof(cached_cards));
    side=0;owner=nullptr;
    root.sentinel=this;root.previous=nullptr;root.next=nullptr;root.owner=nullptr;
}
AbilityInf::~AbilityInf(){
    worker.finish();
    if(tick_task){WorkerGuard hold(task_lock);remove_card_task(card_task_manager,tick_task);}
    if(draw_task){WorkerGuard hold(task_lock);remove_card_task(card_task_manager,draw_task);}
    support_4de2f0(0,nullptr);
    unload_card_bank(animation,58);unload_card_bank(animation,59);unload_card_bank(animation,60);
    if(owns_texts){
        if(card_ability_texts){WorkerGuard hold(card_heap_lock);free_card_texts(card_ability_texts);}
        card_ability_texts=nullptr;
    }
}
AbilityInf* __fastcall AbilityInf::support_407cd0(AbilityInf** storage){
    return ::new (*storage) AbilityInf;
}
