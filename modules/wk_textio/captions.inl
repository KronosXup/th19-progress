#include <stdarg.h>
extern "C" {
extern unsigned __int64 print_options;
int __cdecl runtime_print(unsigned __int64 options, char *dst, unsigned capacity, const char *format,
                          void *locale, va_list args);
}
__declspec(dllexport) __declspec(noinline) unsigned __int64 *__cdecl f_401f50() { return &print_options; }
__declspec(dllexport) __declspec(noinline) int __cdecl f_401a80(char *dst, unsigned capacity,
                                                                const char *fmt, void *locale, va_list ap) {
    const int n = runtime_print(*f_401f50(), dst, capacity, fmt, locale, ap);
    return n < 0 ? -1 : n;
}
__declspec(dllexport) inline int __cdecl f_401ac0(char *dst, unsigned capacity, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    int n = f_401a80(dst, capacity, fmt, nullptr, ap);
    va_end(ap);
    return n;
}
__declspec(dllexport) void __cdecl f_4e75a0(Notifications *q, const MessagePoint *pos, const char *fmt,
                                            ...) {
    char line[256];
    va_list ap;
    va_start(ap, fmt);
    f_401a80(line, sizeof line, fmt, nullptr, ap);
    va_end(ap);
    q->f_4e6c30(pos, line);
    q->messages[q->count - 1].type = 1;
}
