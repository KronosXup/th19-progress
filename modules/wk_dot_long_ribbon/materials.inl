inline Texture *Anm::texture(int id) {
    int bank = id >> 8;
    if (u32(bank) >= 64)
        out_of_range();
    return resources[bank]->targets[id & 255].texture;
}
Texture *Anm::support_405030(int id) { return texture(id); }

__forceinline void Anm::use(DrawItem *item) {
    int id = animation->resources[item->bank]->materials[item->index].texture;
    if (cached_bank != id) {
        cached_bank = id;
        graphics.device->SetTexture(0, texture(id));
    }
}
void Anm::support_4c9dc0(DrawItem *item) {
    if (state != item->mode) {
        support_4ca360();
        state = item->mode;
        graphics.device->SetRenderState(15, 1);
        graphics.device->SetRenderState(206, 1);
        graphics.device->SetRenderState(207, 2);
        graphics.device->SetRenderState(208, 1);
        graphics.device->SetRenderState(209, 1);
        switch (state) {
        default:
        case 0:
            graphics.device->SetRenderState(19, 5);
            graphics.device->SetRenderState(20, 6);
            graphics.device->SetRenderState(171, 1);
            break;
        case 1:
            graphics.device->SetRenderState(19, 5);
            graphics.device->SetRenderState(20, 2);
            graphics.device->SetRenderState(171, 1);
            break;
        case 2:
            graphics.device->SetRenderState(19, 5);
            graphics.device->SetRenderState(20, 2);
            graphics.device->SetRenderState(171, 3);
            break;
        case 3:
            graphics.device->SetRenderState(15, 0);
            graphics.device->SetRenderState(19, 2);
            graphics.device->SetRenderState(20, 1);
            graphics.device->SetRenderState(171, 1);
            break;
        case 4:
            graphics.device->SetRenderState(19, 10);
            graphics.device->SetRenderState(20, 4);
            graphics.device->SetRenderState(171, 1);
            break;
        case 6:
            graphics.device->SetRenderState(19, 4);
            graphics.device->SetRenderState(20, 6);
            graphics.device->SetRenderState(171, 1);
            break;
        case 5:
            graphics.device->SetRenderState(19, 9);
            graphics.device->SetRenderState(20, 1);
            graphics.device->SetRenderState(171, 1);
            break;
        case 7:
            graphics.device->SetRenderState(19, 7);
            graphics.device->SetRenderState(20, 8);
            graphics.device->SetRenderState(171, 1);
            break;
        case 8:
            graphics.device->SetRenderState(19, 5);
            graphics.device->SetRenderState(20, 2);
            graphics.device->SetRenderState(171, 4);
            break;
        case 9:
            graphics.device->SetRenderState(19, 5);
            graphics.device->SetRenderState(20, 2);
            graphics.device->SetRenderState(171, 5);
            break;
        }
    }
    if (filter != item->filter) {
        support_4ca360();
        filter = item->filter;
        if (filter == 0) {
            graphics.device->SetSamplerState(0, 5, 2);
            graphics.device->SetSamplerState(0, 6, 2);
        } else {
            graphics.device->SetSamplerState(0, 5, 1);
            graphics.device->SetSamplerState(0, 6, 1);
        }
    }
    if (wrap_u != item->wrap_u) {
        support_4ca360();
        wrap_u = item->wrap_u;
        switch (wrap_u) {
        case 0:
            graphics.device->SetSamplerState(0, 1, 1);
            break;
        case 1:
            graphics.device->SetSamplerState(0, 1, 3);
            break;
        case 2:
            graphics.device->SetSamplerState(0, 1, 2);
            break;
        }
    }
    if (wrap_v != item->wrap_v) {
        support_4ca360();
        wrap_v = item->wrap_v;
        switch (wrap_v) {
        case 0:
            graphics.device->SetSamplerState(0, 2, 1);
            break;
        case 1:
            graphics.device->SetSamplerState(0, 2, 3);
            break;
        case 2:
            graphics.device->SetSamplerState(0, 2, 2);
            break;
        }
    }
    ++prepared;
}
void Anm::apply_stage(u8 mode) {
    if (mode == stage_mode)
        return;
    support_4ca360();
    switch (mode) {
    default:
    case 0:
        graphics.device->SetTextureStageState(0, 5, 2);
        graphics.device->SetTextureStageState(0, 6, 0);
        graphics.device->SetTextureStageState(0, 2, 2);
        graphics.device->SetTextureStageState(0, 3, 0);
        graphics.device->SetTextureStageState(0, 4, 4);
        graphics.device->SetTextureStageState(0, 1, 4);
        break;
    case 1:
        graphics.device->SetTextureStageState(0, 5, 2);
        graphics.device->SetTextureStageState(0, 6, 3);
        graphics.device->SetTextureStageState(0, 2, 2);
        graphics.device->SetTextureStageState(0, 3, 3);
        graphics.device->SetTextureStageState(0, 4, 4);
        graphics.device->SetTextureStageState(0, 1, 4);
        break;
    case 2:
        graphics.device->SetTextureStageState(0, 5, 0);
        graphics.device->SetTextureStageState(0, 6, 0);
        graphics.device->SetTextureStageState(0, 2, 0);
        graphics.device->SetTextureStageState(0, 3, 0);
        graphics.device->SetTextureStageState(0, 4, 2);
        graphics.device->SetTextureStageState(0, 1, 2);
        break;
    case 3:
        graphics.device->SetTextureStageState(0, 5, 2);
        graphics.device->SetTextureStageState(0, 6, 0);
        graphics.device->SetTextureStageState(0, 2, 2);
        graphics.device->SetTextureStageState(0, 3, 0);
        graphics.device->SetTextureStageState(0, 4, 3);
        graphics.device->SetTextureStageState(0, 1, 4);
        break;
    }
    stage_mode = mode;
}
int Anm::support_4c5fa0(DrawItem *item, StageVertex *vertices, int n) {
    if (count)
        support_4ca360();
    if (!(item->flags & 0x20000)) {
        item->flags |= 0x20000;
        StageVertex *p = vertices;
        for (int i = 0; i < n; ++i, ++p) {
            float &cx = (*p).x;
            float &cy = (*p).y;
            cx += offset_x;
            cy += offset_y;
        }
    }
    if (stage2 != 3) {
        graphics.device->SetFVF(0x144);
        stage2 = 3;
    }
    support_4c9dc0(item);
    use(item);
    if (graphics.field14) {
        animation->support_4ca360();
        graphics.field14 = 0;
        graphics.device->SetRenderState(14, 0);
    }
    if (stage2 != 1) {
        graphics.device->SetTextureStageState(0, 6, 0);
        graphics.device->SetTextureStageState(0, 3, 0);
        stage2 = 1;
    }
    graphics.device->DrawPrimitiveUP(6, n - 2, vertices, sizeof(StageVertex));
    return 0;
}
int Anm::support_4c6210(DrawItem *item, StageVertex *vertices, int n) {
    if (!item->enabled || !item->visible || !item->opacity)
        return -1;
    if (count)
        support_4ca360();
    if (!(item->flags & 0x20000)) {
        item->flags |= 0x20000;
        StageVertex *p = vertices;
        for (int i = 0; i < n; ++i, ++p) {
            float &cx = (*p).x;
            float &cy = (*p).y;
            cx += offset_x;
            cy += offset_y;
        }
    }
    use(item);
    if (stage2 != 3) {
        graphics.device->SetFVF(0x144);
        graphics.device->SetTextureStageState(0, 6, 0);
        graphics.device->SetTextureStageState(0, 3, 0);
        stage2 = 3;
    }
    support_4c9dc0(item);
    apply_stage(item->stage == 3 ? 3 : 0);
    graphics.device->DrawPrimitiveUP(5, n - 2, vertices, sizeof(StageVertex));
    return 0;
}
void Anm::support_4ca3c0() {
    count = 0;
    current = buffer;
    begin = buffer;
    pending_color = 0;
    color_current = color_data;
    color_begin = color_data;
}
extern "C" __declspec(dllexport) void reset_lists() { animation->support_4ca3c0(); }
__declspec(dllexport) int __cdecl support_4ca410(DrawItem *item) {
    animation->support_4c5fa0(item, item->vertices, 33);
    return 0;
}
