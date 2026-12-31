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

__declspec(dllexport) int f_532bc0(Graphics *owner){
  if(graphics.offscreenPrimary){
    graphics.device->Clear(0,nullptr,3,~0u,1.f,0);graphics.device->SetRenderTarget(0,graphics.offscreenPrimary);
    const ViewRect &v=graphics.views[3].active;
    ClearBox box{v.x,v.y,v.x+v.width,v.y+v.height};
    graphics.device->Clear(1,&box,3,graphics.background,1.f,0);
  }else graphics.device->Clear(0,nullptr,3,graphics.background,1.f,0);
  Anm *a=animation;
  a->cached_texture=nullptr; a->cached_bank=-1;
  a->state=11; a->stage1=0xff; a->stage3=0xff; a->reserved_cache[0]=0xff;
  a->has_tint=0; a->multiplier=0x80808080; a->filter=0xff; a->stage_mode=0xff;
  a->height=0; a->width=0; a->stage2=0xff;
  owner->f_401ae0(2);return 1;
}

