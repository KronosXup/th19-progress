Selection *Selection::f_40a700() {
    position = 0;
    other = 0;
    count = 999;
    clear_bytes(saved_position,0,sizeof(saved_position));
    clear_bytes(saved_count,0,sizeof(saved_count));
    depth = 0;
    clear_bytes(excluded,0,sizeof(excluded));
    wrap = 1;
    excluded_count = 0;
    return this;
}

#include "panel_types.h"
struct PanelMethods {
    Panel *(Panel::*release)(unsigned);
    void (Panel::*enable)();
    void (ScreenEffect::*disable)();
};
static_assert(sizeof(Panel)==0x100 && sizeof(PanelMethods)==12);
static_assert(__builtin_offsetof(Panel,choice)==0x28);
extern "C" const PanelMethods panel_a_ops={&Panel::close_a,&Panel::f_409d50,&ScreenEffect::disable};
extern "C" const PanelMethods panel_b_ops={&Panel::close_b,&Panel::f_409d50,&ScreenEffect::disable};

void Panel::f_409d50() {
        update->flags |= 2;
        draw->flags |= 2;
    }
inline Panel::Panel(const PanelMethods *actions) {
        static_cast<volatile unsigned &>(flags)=0;
        flags|=2;
        update=nullptr;
        draw=nullptr;
        methods=actions;
        phase=0;
        timer.previous=0;
        timer.current=0;
        timer.fraction=0;
        timer.slot=0;
        timer.flags=0;
        choice.f_40a700();
    }
inline PanelA::PanelA() : Panel(&panel_a_ops) {
        for(unsigned i=0;i<14;++i)slots[i]=0;
        extra.previous=0;extra.current=0;extra.fraction=0;extra.slot=0;extra.flags=0;
        clear_bytes(arguments,0,sizeof(arguments));
        status=0;
    }
inline PanelB::PanelB() : Panel(&panel_b_ops), slots{} {
        a=0;b=0;c=0;d=0;origin=nullptr;e=0;f=0;g=0;h=0;
        clear_bytes(arguments,0,sizeof(arguments));
        status=0;
    }
extern "C" {
int __cdecl panel_step_a(void *p) {return static_cast<PanelA *>(p)->step_a();}
int __cdecl panel_step_b(void *p) {return static_cast<PanelB *>(p)->step_b();}
int __cdecl panel_draw_a(void *) {return 1;}
int __cdecl panel_draw_b(void *) {return 1;}
extern PanelB *panel_b;
void __cdecl panel_load_a();
void __cdecl panel_load_b();
struct ScheduleTag { ScheduleTag(){} };
void __stdcall schedule_panel(void (__cdecl *fn)(), ScheduleTag);
}

template<class T> inline T *make_panel() {
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<T> pool(&resource);
    return pool.template new_object<T>();
}
template<class PanelType> inline void panel_tasks(PanelType *p,Handler step,Handler draw,void (__cdecl *load)()) {
    Task *task=Chain::create_entry(step);
    task->flags&=~2u;
    task->argument=p;
    Chain::insert_update(task,16);
    p->update=task;
    task=make_panel<Task>();
    auto bits=task->flags;
    task->update=draw;
    task->on_add=nullptr;
    task->auxiliary=nullptr;
    task->argument=p;
    task->flags=(bits & ~2u)|1;
    Chain::insert_draw(task,90);
    p->draw=task;
    schedule_panel(load,ScheduleTag{});
    Clock &time=p->timer;
    if(!(time.flags&1)) {
        time.slot=0;
        time.flags|=1;
    }
    time.current=0;
    time.fraction=0;
    time.previous=-1;

}
__declspec(dllexport) PanelA *__cdecl f_51e0f0() {
    PanelA *p;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<PanelA> pool(&resource);
        single_5d1bdc=reinterpret_cast<Disposable *>(p=pool.new_object<PanelA>());
    }
    if(!p)return nullptr;
    panel_tasks(p,panel_step_a,panel_draw_a,panel_load_a);
    p->phase=0;
    return p;
}
__declspec(dllexport) PanelB *__fastcall f_5364e0(void *owner) {
    PanelB *p;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<PanelB> pool(&resource);
        panel_b=p=pool.new_object<PanelB>();
    }
    if(!p)return nullptr;
    panel_tasks(p,panel_step_b,panel_draw_b,panel_load_b);
    p->origin=owner;
    p->phase=0;
    return p;
}
