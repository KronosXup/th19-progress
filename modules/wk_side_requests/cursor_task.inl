// The same state machine is entered as a registered C callback or a member.
struct CursorTask {
    u8 before_handle[0x654];
    Handle icon;
    Bank *bank;
    int icon_phase, cursor_phase, elapsed;
    void prepare_icon() {
        if (icon_phase == 1) {
            Handle created;
            icon = *bank->f_405530(&created, 0, 0, -1, 0);
            ++icon_phase;
        }
    }
    void show_cursor() {
        secondary_resources->start_cursor(480.f, 392.f);
        ++cursor_phase;
    }
    __declspec(dllexport) int f_531080() {
        prepare_icon();
        if (cursor_phase == 1)
            show_cursor();
        ++elapsed;
        return 1;
    }
};
static_assert(__builtin_offsetof(CursorTask, icon)==0x654 && __builtin_offsetof(CursorTask, elapsed)==0x664);
__declspec(dllexport) int __cdecl f_530f60(CursorTask *task) {
    task->prepare_icon();
    if (task->cursor_phase == 1)
        task->show_cursor();
    ++task->elapsed;
    return 1;
}
