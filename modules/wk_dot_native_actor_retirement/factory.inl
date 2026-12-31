// Native host vtable on the successful game factory path. The script runner and teardown
// are separate module services; the standalone probe fails closed if either is reached.
extern "C" int run_actor_script(Enemy *);
#include "retirement.inl"
int SpawnContext::status(){return run_actor_script(&enemy);}
SpawnRequest::SpawnRequest(){clear_bytes(this,0,sizeof(*this));}
SpawnContext::SpawnContext():enemy(),spawn_record(),lifecycle_state{},side_index(0),side(nullptr){}
SpawnContext *ArrivalManager::create_actor(const char *name,const SpawnRequest *request){
    SpawnContext *actor;
    {debug_memory_resource memory; std::pmr::polymorphic_allocator<SpawnContext> allocator(&memory);
     actor=allocator.new_object<SpawnContext>();}
    actor->bind_script(side_index,name);
    actor->apply_spawn(request);
    enemies.prepend(&actor->enemy.membership);
    ++count;
    return actor;
}
