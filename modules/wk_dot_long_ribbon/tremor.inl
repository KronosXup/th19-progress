static __forceinline unsigned direction() { return rng4.next() % 3; }
struct ScreenOps;
struct ScreenEffect {
    const ScreenOps *ops;
    u32 flags;
    Task *update, *draw;
    int type, opaque;
    int alpha, duration, first, second, last, phase;
    Clock age;
    int side;
    __declspec(dllexport) __declspec(noinline) ScreenEffect *support_402480();
    __declspec(dllexport) __declspec(noinline) ScreenEffect *support_402510(unsigned mode);
    __declspec(dllexport) __declspec(noinline) void support_4b9c50() noexcept;
    __declspec(noinline) void support_4b9d40(int kind, int limit, int a, int b, int spare, int priority);
    __declspec(noinline) ScreenEffect *base_release(unsigned mode);
    __declspec(noinline) void enable();
    __declspec(noinline) void disable();
};
struct ScreenOps {
    ScreenEffect *(ScreenEffect::*destroy)(unsigned);
    void (ScreenEffect::*enable)();
    void (ScreenEffect::*disable)();
};
extern "C" {
extern const ScreenOps common_ops, screen_ops;
void __cdecl release_sized(void *, unsigned) noexcept;
}
static_assert(sizeof(ScreenEffect) == 72 && sizeof(ScreenOps) == 12);

struct RectF {
    float left, top, right, bottom;
};
static_assert(__builtin_offsetof(ScreenEffect, age) == 0x30 &&
              __builtin_offsetof(ScreenEffect, side) == 0x44);
__declspec(dllexport) __declspec(noinline) void __fastcall support_4ba8f0(const RectF *rect, u32 color);
__declspec(dllexport) int __cdecl support_4ba010(ScreenEffect *p) {
    if (effect_stop)
        return 7;
    if (!pause_state || ((pause_state->flags >> 2 | pause_state->flags) & 1) || (pause_state->flags & 0x72))
        return 1;
    p->age++;
    float gain;
    if (p->age.current < p->first)
        gain = p->age.fraction / float(p->first);
    else if (p->age.current < p->first + p->second)
        gain = 1.f;
    else {
        const unsigned total = unsigned(p->first) + unsigned(p->second) + unsigned(p->last);
        if (p->age.current >= int(total))
            return 7;
        gain = (float(total) - p->age.fraction) / float(unsigned(p->last));
    }
    const float amplitude = float(p->duration) * gain;
    switch (direction()) {
    default:
    case 0:
        graphics.views[3].offset[p->side].x = 0.f;
        graphics.views[1].offset[p->side].x = 0.f;
        break;
    case 1:
        graphics.views[3].offset[p->side].x = amplitude;
        graphics.views[1].offset[p->side].x = amplitude * text_scale;
        break;
    case 2:
        graphics.views[3].offset[p->side].x = -amplitude;
        graphics.views[1].offset[p->side].x = -amplitude * text_scale;
        break;
    }
    switch (direction()) {
    default:
    case 0:
        graphics.views[3].offset[p->side].y = 0.f;
        graphics.views[1].offset[p->side].y = 0.f;
        break;
    case 1:
        graphics.views[3].offset[p->side].y = amplitude;
        graphics.views[1].offset[p->side].y = amplitude * text_scale;
        break;
    case 2:
        graphics.views[3].offset[p->side].y = -amplitude;
        graphics.views[1].offset[p->side].y = -amplitude * text_scale;
        break;
    }

    return 1;
}
__declspec(dllexport) int __cdecl support_4ba250(ScreenEffect *p) {
    if (effect_stop)
        return 7;
    p->age++;
    if (p->age.current >= p->duration)
        return 7;
    float amplitude = float(p->first) + float(p->second - p->first) * p->age.fraction / float(p->duration);
    // Only the shared, unscaled horizontal component changes sign in case 2.
    switch (rng4.next() % 3u) {
    default:
    case 0:
        graphics.views[3].offset[2].x = 0.f;
        graphics.views[1].offset[p->side].x = 0.f;
        graphics.views[0].offset[p->side].x = 0.f;
        graphics.views[2].offset[p->side].x = 0.f;
        break;
    case 1:
        graphics.views[3].offset[2].x = amplitude;
        graphics.views[1].offset[p->side].x = amplitude * text_scale;
        graphics.views[0].offset[p->side].x = amplitude * text_scale;
        graphics.views[2].offset[p->side].x = amplitude * text_scale;
        break;
    case 2:
        graphics.views[3].offset[2].x = -amplitude;
        graphics.views[1].offset[p->side].x = amplitude * text_scale;
        graphics.views[0].offset[p->side].x = amplitude * text_scale;
        graphics.views[2].offset[p->side].x = amplitude * text_scale;
        break;
    }
    switch (rng4.next() % 3u) {
    default:
    case 0:
        graphics.views[1].offset[p->side].y = 0.f;
        graphics.views[3].offset[2].y = 0.f;
        graphics.views[0].offset[p->side].y = 0.f;
        graphics.views[2].offset[p->side].y = 0.f;
        break;
    case 1:
        graphics.views[3].offset[2].y = amplitude;
        graphics.views[1].offset[p->side].y = amplitude * text_scale;
        graphics.views[0].offset[p->side].y = amplitude * text_scale;
        graphics.views[2].offset[p->side].y = amplitude * text_scale;
        break;
    case 2:
        graphics.views[3].offset[2].y = -amplitude;
        graphics.views[1].offset[p->side].y = -amplitude * text_scale;
        graphics.views[0].offset[p->side].y = -amplitude * text_scale;
        graphics.views[2].offset[p->side].y = -amplitude * text_scale;
        break;
    }

    return 1;
}
static __forceinline int *get_x() { return &field_bounds.x; }
static __forceinline int *get_y() { return &field_bounds.y; }
__declspec(dllexport) int __cdecl support_4ba490(ScreenEffect *p) {
    RectF r;
    r.left = float(*get_x());
    r.top = float(*get_y());
    r.right = float(*get_x()) + float(field_bounds.width);
    r.bottom = float(*get_y()) + float(field_bounds.height);
    support_4ba8f0(&r, (u32(p->second) & 0xffffffu) | (u32(p->alpha) << 24));
    return 1;
}
__declspec(dllexport) int __cdecl support_4ba520(ScreenEffect *p) {
    unsigned opacity = u32(p->second) >> 24;
    if (effect_stop)
        return 7;
    if (p->age.current < p->duration) {
        p->alpha = int(opacity) - int(float(opacity) * p->age.fraction / float(p->duration));
        if (p->alpha < 0)
            p->alpha = 0;
    } else {
        --p->first;
        p->alpha = 0;
        if (p->first <= 0)
            return 7;
        Clock &age = p->age;
        age.assign(0);
    }
    p->age++;
    return 1;
}
__declspec(dllexport) int __cdecl support_4ba5f0(ScreenEffect *p) {
    RectF r;
    switch (p->side) {
    default:
    case 0:
        r.left = 16.f;
        r.right = r.left + 296.f;
        r.bottom = 16.f + 448.f;
        break;
    case 1:
        r.left = 328.f;
        r.right = r.left + 296.f;
        r.bottom = 16.f + 448.f;
        break;
    }
    r.top = 16.f;
    support_4ba8f0(&r, u32(p->first) | (u32(p->alpha) << 24));
    return 1;
}
__declspec(dllexport) int __cdecl support_4ba670(ScreenEffect *p) {
    RectF rect = {0.f, 0.f, float(viewport_size.width), float(viewport_size.height)};
    support_4ba8f0(&rect, u32(p->first) | (u32(p->alpha) << 24));
    return 1;
}
__declspec(dllexport) int __cdecl support_4ba6d0(ScreenEffect *p) {
    int &opacity = p->alpha;
    opacity = 255;
    if (p->age.current >= p->duration)
        return 7;
    p->age++;
    return 1;
}
__declspec(dllexport) int __cdecl support_4ba700(ScreenEffect *p) {
    if (!p->phase) {
        if (p->duration && p->age.current <= p->duration) {
            p->alpha = int(p->age.fraction * 128.f / float(p->duration));
        }
    } else {
        if (p->age.current <= 8) {
            p->alpha = 128 - int(p->age.fraction * 128.f / 8.f);
        } else
            return 7;
    }
    p->age++;
    return 1;
}
__declspec(dllexport) int __cdecl support_4ba790(ScreenEffect *p) {
    RectF rect = {0.f, 0.f, float(viewport_size.width), float(viewport_size.height)};
    support_4ba8f0(&rect, u32(p->first) | (u32(p->alpha) << 24));
    return 1;
}
__declspec(dllexport) int __cdecl support_4ba7f0(ScreenEffect *p) {
    if (effect_stop)
        return 7;
    if (p->duration) {
        if (p->age.current < p->duration) {
            p->alpha = int(p->age.fraction * 255.f / float(p->duration));
            if (p->alpha < 0)
                p->alpha = 0;
        } else
            p->alpha = 255;
    }
    if (p->age.current >= p->duration + 2)
        return 7;
    if (!pause_state || !((pause_state->flags >> 2 | pause_state->flags) & 1))
        p->age++;
    return 1;
}
__declspec(dllexport) int __cdecl support_4ba880(ScreenEffect *p) {
    RectF rect = {0.f, 0.f, float(viewport_size.width), float(viewport_size.height)};
    animation->support_4ca360();
    graphics.support_401ae0(2);
    support_4ba8f0(&rect, u32(p->first) | (u32(p->alpha) << 24));
    return 1;
}
struct Corner {
    float x, y, z;
    Corner() : x(0), y(0), z(0) {}
    Corner(float a, float b, float c) : x(a), y(b), z(c) {}
};
struct ScreenVertex {
    Corner position;
    float rhw;
    u32 color;
    ScreenVertex() : rhw(0), color(0) {}
};
static_assert(sizeof(ScreenVertex) == 20);
void __fastcall support_4ba8f0(const RectF *rect, u32 color) {
    animation->support_4ca360();
    ScreenVertex vertex[4];
    vertex[0].position = Corner(rect->left, rect->top, 0.f);
    vertex[1].position = Corner(rect->right, rect->top, 0.f);
    vertex[2].position = Corner(rect->left, rect->bottom, 0.f);
    vertex[3].position = Corner(rect->right, rect->bottom, 0.f);
    for (int i = 0; i < 4; ++i) {
        vertex[i].position.x += animation->offset_x;
        vertex[i].position.y += animation->offset_y;
    }
    vertex[0].rhw = vertex[1].rhw = vertex[2].rhw = vertex[3].rhw = 1.f;
    vertex[0].color = vertex[1].color = vertex[2].color = vertex[3].color = color;
    graphics.device->SetTextureStageState(0, 4, 2);
    graphics.device->SetTextureStageState(0, 1, 2);
    graphics.device->SetTextureStageState(0, 5, 0);
    graphics.device->SetTextureStageState(0, 2, 0);
    graphics.device->SetRenderState(20, 6);
    graphics.device->SetFVF(0x44);
    graphics.device->DrawPrimitiveUP(5, 2, vertex, sizeof(ScreenVertex));
    animation->stage1 = animation->stage2 = 0xff;
    animation->cached_texture = 0;
    animation->cached_bank = -1;
    animation->state = 11;
    animation->stage3 = 0xff;
    graphics.device->SetTextureStageState(0, 4, 4);
    graphics.device->SetTextureStageState(0, 1, 4);
    graphics.device->SetTextureStageState(0, 5, 2);
    graphics.device->SetTextureStageState(0, 2, 2);
}
__declspec(dllexport) int __cdecl support_4bab60(ScreenEffect *p) {
    if (effect_stop)
        return 7;
    if (p->duration) {
        p->alpha = int(255.f - p->age.fraction * 255.f / float(p->duration));
        if (p->alpha < 0)
            p->alpha = 0;
    }
    if (p->age.current >= p->duration)
        return 7;
    p->age++;
    return 1;
}
