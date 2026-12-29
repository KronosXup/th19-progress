#include "graphics.h"

__declspec(dllexport) void __cdecl f_4e75a0(Notifications *, const MessagePoint *, const char *, ...);
extern "C" {
extern const char sound_title[],sound_item[],sound_quit[],sound_cursor[];
}
struct SoundMenu {
    u8 head[0x20];
    int state,selection;
    u8 middle[0xfc-0x28];
    int effect_id;
    __declspec(dllexport) int f_552640();
};
__forceinline int draw_sound_menu(SoundMenu *menu) {
    {MessagePoint pos{0.f,0.f,0.f};f_4e75a0(notifications,&pos,sound_title);}
    switch(menu->state) {
    case 1: {
        MessagePoint pos{42.f,16.f,0.f};
        f_4e75a0(notifications,&pos,sound_item,menu->effect_id);
        pos.y+=10.f;
        f_4e75a0(notifications,&pos,sound_quit);
        pos.x-=10.f;
        pos.y=16.f+10.f*static_cast<float>(menu->selection);
        f_4e75a0(notifications,&pos,sound_cursor);
        notifications->color=0xffffffff;
        break;
    }
    default: break;
    }
    return 1;
}
__declspec(dllexport) int __cdecl f_552530(SoundMenu *menu) {return draw_sound_menu(menu);}
int SoundMenu::f_552640() {return draw_sound_menu(this);}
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
        animation->width = matrices->width;
        animation->height = matrices->height;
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

#include "captions.inl"

#include "labels.inl"
