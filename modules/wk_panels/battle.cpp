#include "graphics.h"
__forceinline void Anm::flush() {
    if (!count)
        return;
    graphics.device->SetFVF(0x144);
    auto *device = graphics.device;
    device->DrawPrimitiveUP(4, count * 2, begin, 28);
    ++submitted;
    begin = current;
    count = 0;
}

void Anm::f_4ca360() { flush(); }
int Graphics::f_534c70() {
    if (field14 != 0) {
        animation->f_4ca360();
        field14 = 0;
        return device->SetRenderState(14, 0);
    }
    return 0;
}
int Graphics::f_534cb0() {
    if (field14 != 1) {
        animation->f_4ca360();
        field14 = 1;
        return device->SetRenderState(14, 1);
    }
    return 0;
}
int Graphics::f_534cf0() {
    if (field28 != 1) {
        animation->f_4ca360();
        field28 = 1;
        return device->SetRenderState(28, 1);
    }
    return 0;
}
int Graphics::f_535d10() {
    if (field28 != 0) {
        animation->f_4ca360();
        field28 = 0;
        return device->SetRenderState(28, 0);
    }
    return 0;
}
int Graphics::f_534d30(unsigned key, unsigned value) {
    animation->f_4ca360();
    return device->SetRenderState(key, value);
}
__declspec(dllexport) void __stdcall f_535a50(const Transforms *matrices) {
    if (animation)
        animation->f_4ca360();
    graphics.device->SetTransform(2, &matrices->world);
    graphics.device->SetTransform(3, &matrices->view);
    if (animation) {
        animation->width = matrices->dims.width;
        animation->height = matrices->dims.height;
    }
}
__forceinline void Surface::create(u32 w, u32 h) {
    flags |= 1;
    graphics.device->CreateTexture(w, h, 1, 1, 21, 0, &texture, nullptr);
    bytes_per_pixel = graphics.format == 21 ? 4 : 2;
}
__declspec(dllexport) int __stdcall f_4d0b90(Surface *target, u32 width, u32 height) {
    target->create(width, height);
    return 0;
}
__declspec(dllexport) void f_401c10() {
    auto first = animation->resources;
    auto end = first + 64;
    for (auto p = first; p != end; ++p) {
        if (!*p)
            continue;
        for (int i = 0; i < (*p)->count; i++) {
            if ((*p)->targets[i].flags & 1)
                (*p)->targets[i].create((*p)->targets[i].info->width, (*p)->targets[i].info->height);
        }
    }
}

#include "notice.inl"

struct FrameRateElement {
    u8 prefix[16];
    int state;
    u8 metadata[0x1d0-0x14];
    u8 fps;
    __declspec(dllexport) int f_5505b0();
};
static_assert(__builtin_offsetof(FrameRateElement,fps)==0x1d0);
extern "C" __declspec(dllexport) const char fps_format[4]="%3d";
extern "C" __declspec(dllexport) __declspec(noinline) void __cdecl format_fps_number(Notifications *, const MessagePoint *, const char *, int);
extern "C" __declspec(noreturn) void __fastfail(unsigned);
static __forceinline void show_rate(FrameRateElement *e) {
    MessagePoint point={383.f,450.f,0.f};
    int rate=e->fps;
    unsigned ink;
    if (float(rate)<30.f)
        ink=0xff5050ff;
    else
        ink=float(rate)<50.f?0xffa0a0ff:0xffffffff;
    notifications->color=ink;
    format_fps_number(notifications,&point,fps_format,e->fps);
    notifications->color=0xffffffff;
}
__declspec(dllexport) int __cdecl f_54ff60(FrameRateElement *e) {
    if (pause_state && !(pause_state->flags&4)) {
        int state=e->state; if (state) { if (state==1) show_rate(e); }
    }
    return 1;
}
int FrameRateElement::f_5505b0() {
    if (pause_state) {
        int mode=state; if (mode) { if (mode==1) show_rate(this); }
    }
    return 1;
}
extern "C" __declspec(dllexport) __declspec(noinline) void __cdecl format_fps_number(Notifications *n,const MessagePoint *point,const char *fmt,int value) {
    if (fmt[0]!='%'||fmt[1]!='3'||fmt[2]!='d'||fmt[3])
        __fastfail(7);
    // Both UI producers pass an unsigned byte; preserve that explicit scope.
    if (unsigned(value)>255) __fastfail(7);
    char text[4];
    text[0]=value>=100?char('0'+value/100):' ';
    text[1]=value>=10?char('0'+value/10%10):' ';
    text[2]=char('0'+value%10);
    text[3]=0;
    unsigned type=n->type,shadow_type=0;
    switch(type) {
    case 6:shadow_type=8;break;
    case 7:shadow_type=9;break;
    case 10:shadow_type=11;break;
    case 12:shadow_type=13;break;
    }
    if (shadow_type) {
        unsigned saved=n->color;
        n->color=n->shadow;
        n->type=shadow_type;
        n->f_4e6c30(point,text);
        // The queue publishes the restored type before restoring its foreground color.
        volatile Notifications &visible=*n;
        visible.type=type;
        visible.color=saved;
    }
    n->f_4e6c30(point,text);
}


#include "stream.inl"
#include "clock.inl"
#include "arena.inl"
#include "chain.inl"
#include "tremor.inl"
#include "disposal.inl"

#include "screens.inl"

__forceinline void set_screen_time(Clock &t,const int &value) {
    if (!(t.flags&1)) {
        t.current=0;
        t.fraction=0.f;
        t.slot=0;
        t.flags|=1;
    }
    t.current=value;
    t.fraction=float(value);
    t.previous=int(unsigned(value)-1);
}
struct ScreenSide {
    unsigned char preceding[0x360c];
    unsigned flags;
    Clock timer;
};
static_assert(__builtin_offsetof(ScreenSide,flags)==0x360c && __builtin_offsetof(ScreenSide,timer)==0x3610);
extern "C" ScreenSide *primary_screen_side;
__declspec(dllexport) void __cdecl f_4ea560() {
    auto *host=primary_screen_side;
    ScreenEffect *effect;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<ScreenEffect> pool(&resource);
        effect=pool.allocate(1);
        effect->f_402480();
    }
    if (effect) {
        effect->side=2;
        Task *task=Chain::create_entry(reinterpret_cast<Handler>(f_4ba7f0));
        task->flags|=2;
        task->argument=effect;
        Chain::insert_update(task,24);
        effect->update=task;
        task=Chain::create_entry(reinterpret_cast<Handler>(f_4ba790));
        task->flags|=2;
        task->argument=effect;
        Chain::insert_draw(task,10);
        effect->draw=task;
        effect->update->auxiliary=f_4b9fa0;
        set_screen_time(effect->age,0);
        effect->type=2;
        effect->duration=30;
        effect->first=0;
        effect->second=0;
        effect->last=0;
    }
    set_screen_time(host->timer,30);
    host->flags|=2;
}


#include "task768.inl"

#include "slot_lifecycle.h"

__declspec(dllexport) int __cdecl f_4eda90(void *receiver) {
    auto *p=static_cast<SlotEffect *>(receiver);
    if (p->child)p->child->draw();
    return 1;
}
__declspec(dllexport) int __cdecl f_4edab0(void *receiver) {
    auto *p=static_cast<SlotEffect *>(receiver);
    animation->side=p->side;
    if (p->child && p->child->prepare())p->child->advance();
    p->age++;
    return 1;
}

struct SlotOps {
    SlotEffect *(SlotEffect::*destroy)(unsigned);
    void (ScreenEffect::*enable)();
    void (ScreenEffect::*disable)();
};
extern "C" const SlotOps slot_ops={&SlotEffect::f_40cea0,&ScreenEffect::enable,&ScreenEffect::disable};
static_assert(sizeof(SlotOps)==12);
SlotEffect::SlotEffect() {
    static_cast<volatile u32 &>(flags)=0;
    flags|=2;
    age.previous=0;
    age.current=0;
    age.fraction=0.f;
    age.slot=0;
    update=nullptr;
    draw=nullptr;
    ops=&slot_ops;
    type=0;
    child=nullptr;
    auxiliary=0;
    age.flags=0;
    extra1=0;
    extra2=0;
    side=0;
    record=nullptr;
}
SlotEffect *SlotEffect::f_40cea0(unsigned mode) noexcept {
    ops=&slot_ops;
    dispose(child);
    Task *step=update;
    Manager *mgr=chain_manager;
    child=nullptr;
    if (step) {
        remove_screen_task(mgr,step);
        mgr=chain_manager;
    }
    remove_screen_task(mgr,draw);
    ops=&common_ops;
    if (mode&1)release_sized(this,sizeof(*this));
    return this;
}
__declspec(dllexport) SlotEffect *__fastcall f_4edb10(int side) {
    SlotEffect *p;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<SlotEffect> pool(&resource);
        p=pool.new_object<SlotEffect>();
    }
    if (!p)return nullptr;
    {
        Task *task=Chain::create_entry(f_4edab0);
        task->flags|=2;
        task->argument=p;
        Chain::insert_update(task,32);
        p->update=task;
        task=Chain::create_entry(f_4eda90);
        task->flags|=2;
        task->argument=p;
        Chain::insert_draw(task,44);
        static_cast<Task *volatile &>(p->draw)=task;
        unsigned state=static_cast<volatile unsigned &>(p->age.flags);
        if (!(state&1)) {
            state|=1;
            p->age.slot=0;
            p->age.flags=state;
        }
        p->age.current=0;
        p->age.fraction=0.f;
        p->age.previous=-1;
        p->child=nullptr;
        p->side=side;
        p->record=&drop_sides[side];
        return reinterpret_cast<SlotEffect *>(drop_sides[side].members[7]=reinterpret_cast<Disposable *>(p));
    }
}

#include "menu_lifecycle.h"
int Selection::f_40a670(int target) {
    if (count != 0) {
        if (target >= count) target = count - 1;
        else if (target < 0) target = 0;
        position = target;
    check_selection:
        for (int i = 0; i < excluded_count; ++i) {
            if (excluded[i] == position) {
                if (++position >= count) position = 0;
                goto check_selection;
            }
        }
    } else {
        position = target;
    }
    return position;
}


inline void set_menu_time(Clock &t,const int &value) {
    if (!(t.flags&1)) {
        t.current=0;
        t.fraction=0.f;
        t.slot=0;
        t.flags|=1;
    }
    t.current=value;
    t.fraction=float(value);
    t.previous=int(unsigned(value)-1);
}
int MenuSmall::f_537580(const MenuPos *position_value) {
    Task *task=Chain::create_entry(task768::f_536a30);
    task->flags|=2;
    task->argument=this;
    Chain::insert_update(task,10);
    update=task;
    task=Chain::create_entry(task768::f_536a20);
    task->flags|=2;
    task->argument=this;
    Chain::insert_draw(task,92);
    draw=task;
    enable();
    choice.f_40a670(0);
    choice.wrap=1;
    set_menu_time(first,0);
    set_menu_time(second,0);
    set_menu_time(third,0);
    position=*position_value;
    return 0;
}

extern "C" __declspec(noinline) int __cdecl menu_passive_draw(void *) { return 1; }
int MenuLarge::f_51aaf0(const MenuPos *position_value) {
    Task *task=Chain::create_entry(task768::f_519760);
    task->flags|=2;
    task->argument=this;
    Chain::insert_update(task,10);
    update=task;
    {
        debug_memory_resource resource;
        std::pmr::polymorphic_allocator<Task> pool(&resource);
        task=pool.new_object<Task>();
    }
    task->flags|=3;
    task->update=menu_passive_draw;
    task->on_add=nullptr;
    task->auxiliary=nullptr;
    task->argument=this;
    Chain::insert_draw(task,92);
    draw=task;
    enable();
    choice.f_40a670(0);
    choice.wrap=1;
    set_menu_time(first,0);
    set_menu_time(second,0);
    set_menu_time(third,0);
    position=*position_value;
    return 0;
}

#include "render_schedule.inl"

#include "panel.inl"
