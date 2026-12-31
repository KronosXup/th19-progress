#include "state.h"
inline int Manager::retire(Object*o){
    Manager *m=this;
    Group *list=o->list; Link *node=&o->node;
    if(node==list->first.tail) list->first.tail=o->node.prev;
    if(node==list->first.head) list->first.head=o->node.next;
    if(node==list->second.tail) list->second.tail=o->node.prev;
    if(node==list->second.head) list->second.head=o->node.next;
    if(o->on_draw) callback_base[o->on_draw](o);
    o->node.detach();o->sibling.detach();
    o->parent=nullptr;o->related=nullptr;
    if(o>=&m->slots[0] && o<=&m->slots[65535]){
        m->slots[o->slot].occupied=0;
        m->available.insert_after(&m->slots[o->slot].available);
        o->release_storage();o->handle.v=0;
    }else return_external(o);
    return 0;
}

__declspec(dllexport) int __stdcall f_4cbbd0(Object*o){return animation->retire(o);}
void Group::f_4d05a0(){
    for(Link*p=first.head;p;){Link*next=p->next;animation->retire(p->object);p=next;}
    for(Link*p=second.head;p;){Link*next=p->next;f_4cbbd0(p->object);p=next;}
}
