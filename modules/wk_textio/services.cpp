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
struct Provider;
extern "C" {
unsigned provider_limit = 32768;
Provider *primary_store, *large_store;
void *__cdecl transfer_bytes(void *dst, const void *src, unsigned n) {
    auto *d = static_cast<volatile unsigned char *>(dst);
    auto *s = static_cast<const unsigned char *>(src);
    for (unsigned i = 0; i < n; i++)
        d[i] = s[i];
    return dst;
}
void *__cdecl clear_bytes(void *dst, int b, unsigned n) {
    auto *d = static_cast<volatile unsigned char *>(dst);
    for (unsigned i = 0; i < n; i++)
        d[i] = static_cast<unsigned char>(b);
    return dst;
}
const wchar_t *__cdecl find_sequence(const wchar_t *str, const wchar_t *part) {
    if (!*part)
        return str;
    while (*str) {
        unsigned i = 0;
        while (part[i] && str[i] == part[i])
            ++i;
        if (!part[i])
            return str;
        ++str;
    }
    return nullptr;
}
const wchar_t *__cdecl find_code(const wchar_t *str, wchar_t key) {
    while (*str && *str != key)
        ++str;
    return *str == key ? str : nullptr;
}
const wchar_t *__cdecl find_reverse(const wchar_t *str, wchar_t key) {
    auto *last = static_cast<const wchar_t *>(nullptr);
    do {
        if (*str == key)
            last = str;
    } while (*str++);
    return last;
}
}
extern "C" const wchar_t fmt_57b4c8[] = L"%hhu";
extern "C" const wchar_t fmt_57b4d4[] = L"%hd";
extern "C" const wchar_t fmt_57b4dc[] = L"%hu";
extern "C" const wchar_t fmt_57b4e4[] = L"%d";
extern "C" const wchar_t fmt_57b4ec[] = L"%u";
extern "C" const wchar_t fmt_57b500[] = L"%f";
extern "C" const wchar_t fmt_57b4f4[] = L"%lld";
extern "C" const wchar_t fmt_57b508[] = L"true";
extern "C" const wchar_t fmt_57b514[] = L"false";

extern "C" { const char *invalid_narrow="<invalid string>"; }

extern "C" __declspec(noreturn) void __cdecl __std_terminate() { __fastfail(7); }
extern "C" __declspec(noreturn) void __cdecl __CxxFrameHandler3() { __fastfail(7); }

extern "C" { extern const float serializer_zero_float=0.f; extern const double serializer_zero_double=0.; }
