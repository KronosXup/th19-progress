extern "C" {
int __cdecl render_tick(void *);
int __cdecl render_begin(void *);
int __cdecl draw_pass_1(void *);
int __cdecl draw_pass_14(void *);
int __cdecl draw_pass_15(void *);
int __cdecl draw_pass_25(void *);
int __cdecl draw_pass_26(void *);
int __cdecl draw_pass_47(void *);
int __cdecl draw_pass_48(void *);
int __cdecl draw_pass_64(void *);
int __cdecl draw_pass_65(void *);
int __cdecl draw_pass_104(void *);
}

namespace render_schedule {
inline void draw(Handler handler, int priority) {
    Task *entry = Chain::create_entry(handler);
    entry->flags |= 2;
    entry->argument = &graphics;
    Chain::insert_draw(entry, priority);
}
}

__declspec(dllexport) int __cdecl f_534fc0() {
    graphics.previous_frame = -2;
    graphics.current_frame = 0;
    graphics.frame_slot = 0;
    Task *task = Chain::create_entry(render_tick);
    task->flags |= 2;
    task->argument = &graphics;
    task->on_add = render_begin;
    int error = Chain::insert_update(task, 1);
    if (error)
        return error;
    render_schedule::draw(draw_pass_1, 1);
    render_schedule::draw(draw_pass_14, 14);
    render_schedule::draw(draw_pass_15, 15);
    render_schedule::draw(draw_pass_25, 25);
    render_schedule::draw(draw_pass_26, 26);
    render_schedule::draw(draw_pass_47, 47);
    render_schedule::draw(draw_pass_48, 48);
    render_schedule::draw(draw_pass_64, 64);
    render_schedule::draw(draw_pass_65, 65);
    render_schedule::draw(draw_pass_104, 104);
    graphics.device->acquire_surface(0, 0, 0, &graphics.surface);
    return 0;
}
