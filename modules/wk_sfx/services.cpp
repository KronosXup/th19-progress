#include "checks.h"
#include "graphics.h"
extern "C" {
Graphics graphics;
Anm *animation;
int _fltused;
}

extern "C" {
float text_scale;
Notifications *notifications;
const Displacement displacement[10] = {{2, 0}, {-1, 2}, {0, 2},  {3, 1}, {-3, -1},
                                       {2, 3}, {-2, 2}, {0, -4}, {2, 0}, {2, 0}};
void __stdcall project_view(Transforms *, ViewRect *) { __fastfail(7); }
int __cdecl text_copy(char *dst, unsigned capacity, const char *source) {
    if (!dst || !capacity || !source)
        __fastfail(7);
    for (unsigned i = 0; i < capacity; i++) {
        char value = source[i];
        dst[i] = value;
        if (!value)
            return 0;
    }
    __fastfail(7);
    return 1;
}
}
void Notifications::submit(Message *) { __fastfail(7); }

extern "C" {
unsigned __int64 print_options;
int __cdecl runtime_print(unsigned __int64, char *, unsigned, const char *, void *, char *) {
    __fastfail(7);
    return -1;
}
}
extern "C" {
int runtime_print_legacy(unsigned __int64, char *, unsigned, const char *, void *, char *) {
    __fastfail(7);
    return -1;
}
int runtime_print_wide(unsigned __int64, wchar_t *, unsigned, const wchar_t *, void *, char *) {
    __fastfail(7);
    return -1;
}
int runtime_print_stream(unsigned __int64, void *, const char *, void *, char *) {
    __fastfail(7);
    return -1;
}
unsigned display_control[2];
extern const char rate_format[] = "%2.1ffps";
}
extern "C" {
extern const char sound_title[]="Sound Test\n";
extern const char sound_item[]="S.E. %d";
extern const char sound_quit[]="Quit";
extern const char sound_cursor[]=">";
}
