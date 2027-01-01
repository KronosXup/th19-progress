void Manager::f_4c9dc0(Object *item) {
    if (state != item->mode) {
        flush();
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
    if (filter != item->style_flags) {
        flush();
        filter = item->style_flags;
        if (filter == 0) {
            graphics.device->SetSamplerState(0, 5, 2);
            graphics.device->SetSamplerState(0, 6, 2);
        } else {
            graphics.device->SetSamplerState(0, 5, 1);
            graphics.device->SetSamplerState(0, 6, 1);
        }
    }
    if (wrap_u != item->g[4]) {
        flush();
        wrap_u = item->g[4];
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
    if (wrap_v != item->g[3]) {
        flush();
        wrap_v = item->g[3];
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
void Manager::apply_stage(u8 mode) {
    if (mode == stage_mode)
        return;
    flush();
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
