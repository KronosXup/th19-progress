extern void __stdcall project_camera(Camera*,CameraViewport*);
extern void __stdcall apply_camera(Camera*);
extern "C" {extern const float camera_play_width,camera_left_x,camera_center_x;}

// The message records have the actual original lifetime and 320-entry capacity.
int AsciiInf::drawLayer(int which) {
    int left=std::min(count,320);
    AsciiMessage *p=messages;
    if(left) do {
        if(p->layer==which) drawGlyph(p);
        ++p;
    } while(--left);
    Manager *renderer=animation;
    if(renderer->batchCount) {
        graphics.device->SetFVF(0x144);
        RenderDevice *device=graphics.device;
        device->DrawPrimitiveUP(4,renderer->batchCount*2,renderer->begin,28);
        ++renderer->batch_submit_count;
        renderer->begin=renderer->current;
        renderer->batchCount=0;
    }
    graphics.select_camera(2);
    return 1;
}
inline int AsciiInf::overlay() {
    graphics.select_camera(0);
    animation->flush();
    first_sprite.viewport=2;
    drawLayer(1);
    first_sprite.viewport=0;
    animation->flush();
    graphics.select_camera(2);
    return 1;
}
__declspec(dllexport) int __cdecl ascii_draw_hud(void *owner) {
    graphics.select_camera(2);
    return static_cast<AsciiInf*>(owner)->drawLayer(4);
}
__declspec(dllexport) int __cdecl ascii_draw_back(void *owner) {
    graphics.select_camera(2);
    return static_cast<AsciiInf*>(owner)->drawLayer(3);
}
__declspec(dllexport) int __cdecl ascii_draw_side(void *owner) {
    graphics.active=&graphics.cameras[2];
    project_camera(graphics.active,&graphics.active->view[0]);
    apply_camera(graphics.active);
    graphics.device->SetViewport(&graphics.active->view[0]);
    animation->offset.x=float(graphics.active->offset.x)+(296.f/2.f+16.f-320.f);
    animation->offset.y=float(graphics.active->offset.y);
    animation->clip.x=graphics.active->clip[0].x;
    animation->clip.y=graphics.active->clip[0].y;
    graphics.side=0;
    int value=static_cast<AsciiInf*>(owner)->drawLayer(2);
    graphics.select_camera(2);
    return value;
}
__declspec(dllexport) int __cdecl ascii_draw_overlay(void *owner) {
    return static_cast<AsciiInf*>(owner)->overlay();
}
__declspec(dllexport) int __cdecl ascii_draw_primary(void *owner) {
    return static_cast<AsciiInf*>(owner)->drawLayer(0);
}
