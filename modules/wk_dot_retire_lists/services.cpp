#include "state.h"
#include "checks.h"
extern "C" {Manager* animation; Lock creation_guard;
 int (__cdecl *enter_guard)(Lock*);int (__cdecl *leave_guard)(Lock*);void (__cdecl *heap_free)(void*);void (__cdecl *object_free)(Object*);
 int __cdecl enter(Lock *g) noexcept{return enter_guard(g);}
 int __cdecl leave(Lock *g) noexcept{return leave_guard(g);}
 __declspec(noreturn) void __cdecl raise_error(int){__fastfail(8);}
 __declspec(noreturn) void __cdecl __std_terminate(){__fastfail(7);}
 __declspec(noreturn) void __cdecl __CxxFrameHandler3(){__fastfail(7);}
}
class CreationLock {
    Lock &guard;

  public:
    inline explicit CreationLock(Lock &m) : guard(m) {
        if (enter(&guard))
            raise_error(5);
        if (guard.depth == 0x7fffffff) {
            --guard.depth;
            raise_error(6);
        }
    }
    inline ~CreationLock() noexcept { leave(&guard); }
    CreationLock(const CreationLock &) = delete;
    CreationLock &operator=(const CreationLock &) = delete;
};

void Object::release_storage(){
    auto mem=buffer;
    if(mem){CreationLock guard(creation_guard);heap_free(mem);}
    buffer=nullptr;size=0;handle.v=0;position=-1;
    if(deferred){for(;;){}}
}
extern "C" int __stdcall return_external(Object* o){
    if(o){o->release_storage();CreationLock guard(creation_guard);object_free(o);}
    return 0;
}

Object *Manager::lookup(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    Object *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const unsigned index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (Link *p = sets[g].first.head; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (Link *p = sets[g].second.head; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
            }
            return nullptr;
        }
        if (!slots[index].occupied) {
            result = nullptr;
        } else {
            result = slots[index].handle.v == h.v ? &slots[index] : nullptr;
            return result;
        }
    }
    return result;
}

static int __cdecl finish_empty(Object*){return 0;}
static int __cdecl finish_attached(Object *owner){
    Manager *m=animation; Handle *items=static_cast<Handle*>(owner->buffer);
    for(int i=0;i<200;++i){
        if(Object* p=m->lookup(items[i])){p->position=-1;p->enabled=0;}
        else items[i].v=0;
    }
    return 0;
}
extern "C" {QueueCallback callback_base[7]={nullptr,finish_empty,finish_attached,finish_empty,finish_empty,finish_empty,finish_empty};}
