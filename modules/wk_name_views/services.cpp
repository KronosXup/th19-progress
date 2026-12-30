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

#include "names.h"
extern "C" int __cdecl compare_names(const char *a, const char *b) {
    auto lower_ascii = [](unsigned char c) {
        return c >= 'A' && c <= 'Z' ? unsigned(c - 'A' + 'a') : unsigned(c);
    };
    for (;;) {
        unsigned x = lower_ascii(static_cast<unsigned char>(*a++));
        unsigned y = lower_ascii(static_cast<unsigned char>(*b++));
        int diff = int(x) - int(y);
        if (diff || !x)
            return diff;
    }
}

#include "scalar_readers.inl"
