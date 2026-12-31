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

void Anm::support_4ca360() { flush(); }
int Graphics::support_534c70() {
    if (field14 != 0) {
        animation->support_4ca360();
        field14 = 0;
        return device->SetRenderState(14, 0);
    }
    return 0;
}
int Graphics::support_534cb0() {
    if (field14 != 1) {
        animation->support_4ca360();
        field14 = 1;
        return device->SetRenderState(14, 1);
    }
    return 0;
}
int Graphics::support_534cf0() {
    if (field28 != 1) {
        animation->support_4ca360();
        field28 = 1;
        return device->SetRenderState(28, 1);
    }
    return 0;
}
int Graphics::support_535d10() {
    if (field28 != 0) {
        animation->support_4ca360();
        field28 = 0;
        return device->SetRenderState(28, 0);
    }
    return 0;
}
int Graphics::support_534d30(unsigned key, unsigned value) {
    animation->support_4ca360();
    return device->SetRenderState(key, value);
}
__declspec(dllexport) void __stdcall support_535a50(const Transforms *matrices) {
    if (animation)
        animation->support_4ca360();
    graphics.device->SetTransform(2, &matrices->world);
    graphics.device->SetTransform(3, &matrices->view);
    if (animation) {
        animation->shake_x = matrices->offset[0].x;
        animation->shake_y = matrices->offset[0].y;
    }
}
__forceinline void Surface::create(u32 w, u32 h) {
    flags |= 1;
    graphics.device->CreateTexture(w, h, 1, 1, 21, 0, &texture, nullptr);
    bytes_per_pixel = graphics.format == 21 ? 4 : 2;
}
__declspec(dllexport) int __stdcall support_4d0b90(Surface *target, u32 width, u32 height) {
    target->create(width, height);
    return 0;
}
__declspec(dllexport) void support_401c10() {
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

#include "stream.inl"
#include "clock.inl"
#include "arena.inl"
#include "chain.inl"
#include "tremor.inl"
#include "disposal.inl"

#include "screens.inl"

#include "materials.inl"

#include "rotated.inl"

#include "tint.inl"

#include "quad_submit.inl"

#include "quad_finish.inl"
#include "quad_prepare.inl"
#include "trails.inl"
#include "ribbon.inl"
