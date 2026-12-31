// All visible sprite nodes are marked, including children that are not in the top-level handle array.
void Anm::mark_tree_state(Object *o){
    if(!o)return;
    o->state=1;
    for(Link *n=o->children.next;n;n=n->next)mark_tree_state(n->object);
}
// The shared owner is known for a loop; individual handles can acquire the current owner themselves.
static inline void retire_visual(Handle &h,Anm *manager){
    if(auto *o=manager->lookup(h)){
        o->state=1;
        for(Link *child=o->children.next;child;child=child->next)manager->mark_tree_state(child->object);
    }
    h.v=0;
}
void Handle::mark_visible(){retire_visual(*this,animation);}
extern "C" void release_array(void *);
template<class T> static inline void drop_buffer(T *&p){
    if(p){ScopedLock lock(allocation_guard);release_array(p);p=nullptr;}
}
void ArrivalAttachment::detach_attachment(){
    primary.mark_visible();
    drop_buffer(timing);drop_buffer(shape);
    Anm *sprites=animation;for(int i=0;i<point_count-1;++i)retire_visual(segments[i],sprites);
    drop_buffer(segments);drop_buffer(positions);
}
SpawnContext::~SpawnContext() noexcept(false){
    ArrivalManager &mgr=*side->manager;
    auto &node=enemy.membership;
    if(mgr.scan==&node)mgr.scan=node.next;
    node.detach();
    if(!(enemy.status_flags&0x40000u))--mgr.count;
    if(enemy.status_flags&0x1000000u)--active_arrival_counts->side[side_index];
    if(!(enemy.status_flags&0x40000u)){
        if(enemy.status_flags&0x80u){
            side->manager->tracked_actors.at(enemy.active_link).id=0;
        }
        Anm *sprites=animation;for(auto &h:enemy.handles)retire_visual(h,sprites);
    }
    if(enemy.attachment){enemy.attachment->detach_attachment();unload(enemy.attachment);}
    enemy.attachment=nullptr;
    // ScriptHost owns the linked script frames and is destroyed after the derived payload.
}
static_assert(__builtin_offsetof(SpawnContext,enemy)+__builtin_offsetof(Enemy,attachment)==0x67fc);
static_assert(__builtin_offsetof(SpawnContext,enemy)+__builtin_offsetof(Enemy,active_link)==0x63b0);
