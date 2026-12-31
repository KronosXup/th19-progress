extern "C" {
extern Lock card_heap_lock;
void __cdecl release_card_memory(DropListener*);
}
inline void release_card(DropListener* card) {
    if(card){
        card->on_dispose(0);
        if(enter(&card_heap_lock))raise_error(5);
        if(card_heap_lock.depth==0x7fffffff){--card_heap_lock.depth;raise_error(6);}
        release_card_memory(card);
        leave(&card_heap_lock);
    }
}
void AbilityInf::support_4de0e0(){
    Manager *pool=animation;
    tick_task->flags|=2;
    draw_task->flags|=2;
    Handle* icon=small_icons;
    for(int i=0;i<64;++i,++icon){
        if(auto* old=pool->lookup(*icon)){
            old->state=1;
            for(Link* p=old->children.edges.next;p;p=p->edges.next)pool->flag_tree(p->object);
        }
        icon->v=0;
        Handle new_icon;
        bank->support_4cb960(&new_icon,bank->number,0,nullptr,0.f,-1,0,nullptr);
        pool=animation;
        *icon=new_icon;
        Object* obj=pool->lookup(new_icon);
        if(!obj)icon->v=0;
        obj->world.x=float(i)*24.f+48.f;
        obj=pool->lookup(*icon);
        if(!obj)icon->v=0;
        obj->stretch=Pair{0.4f,0.4f};
        obj->size_dirty=1;
    }
    if(auto* old=pool->lookup(main_icon)){
        old->state=1;
        for(Link* p=old->children.edges.next;p;p=p->edges.next)pool->flag_tree(p->object);
    }
    main_icon.v=0;
    Handle new_icon;
    bank->support_4cb960(&new_icon,bank->number,0,nullptr,0.f,-1,0,nullptr);
    main_icon=new_icon;
    for(DropObserver* p=root.next;p;){
        DropListener* card=p->receiver;
        p=p->next;
        if(card->id==39){
            release_card(card);
            --list_count;
            --special_count;
        }
    }
    support_4dd130();
    support_4dcf60(1);
}
