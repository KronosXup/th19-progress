extern "C" {
int runtime_print_legacy(unsigned __int64, char *, unsigned, const char *, void *, va_list);
int runtime_print_wide(unsigned __int64, wchar_t *, unsigned, const wchar_t *, void *, va_list);
int runtime_print_stream(unsigned __int64, void *, const char *, void *, va_list);
extern unsigned display_control[2];
extern const char rate_format[];
}
static __forceinline int call_legacy(char *dest, unsigned cap, const char *fmt, void *locale, va_list ap) {
    int n = runtime_print_legacy(*f_401f50() | 1, dest, cap, fmt, locale, ap);
    return n < 0 ? -1 : n;
}
static __forceinline int call_wide(wchar_t *dest, unsigned cap, const wchar_t *fmt, void *locale,
                                   va_list ap) {
    int n = runtime_print_wide(*f_401f50() | 1, dest, cap, fmt, locale, ap);
    return n < 0 ? -1 : n;
}
static __forceinline int call_stream(void *dest, const char *fmt, void *locale, va_list ap) {
    int n = runtime_print_stream(*f_401f50(), dest, fmt, locale, ap);
    return n;
}
#define FIXED_BUFFER(name, capacity)                                                                       \
    __declspec(dllexport) int __cdecl name(char (&buffer)[capacity], const char *fmt, ...) {               \
        va_list ap;                                                                                        \
        va_start(ap, fmt);                                                                                 \
        int rc = f_401a80(buffer, capacity, fmt, nullptr, ap);                                             \
        va_end(ap);                                                                                        \
        return rc;                                                                                         \
    }
FIXED_BUFFER(f_403ae0, 260)
FIXED_BUFFER(f_40ae90, 256)
FIXED_BUFFER(f_413f60, 128)
#undef FIXED_BUFFER
__declspec(dllexport) int __cdecl f_416360(char *out, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    int rc = call_legacy(out, ~0u, fmt, nullptr, ap);
    va_end(ap);
    return rc;
}
__declspec(dllexport) int __cdecl f_433900(void *stream, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    int rc = call_stream(stream, fmt, nullptr, ap);
    va_end(ap);
    return rc;
}
__declspec(dllexport) int __cdecl f_438390(wchar_t *out, unsigned length, const wchar_t *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    int rc = call_wide(out, length, fmt, nullptr, ap);
    va_end(ap);
    return rc;
}
__declspec(dllexport) int __cdecl f_43bb10(char *out, unsigned length, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    int rc = call_legacy(out, length, fmt, nullptr, ap);
    va_end(ap);
    return rc;
}
struct FrameTiming {
    u8 counters[0x38];
    float current;
};
__declspec(dllexport) int __cdecl f_50e8d0(const FrameTiming *timing) {
    if (graphics.screen_mode == 15 || graphics.screen_mode == 4) {
        if (display_control[0] != 2 || display_control[1] != 3)
            return 1;
    }
    float rate = timing->current;
    if (notifications) {
        unsigned ink = rate < 30.f ? 0xff5050ff : rate < 40.f ? 0xffa0a0ff : 0xffffffff;
        notifications->color = ink;
        MessagePoint pos{588.f, 470.f, 0.f};
        f_4e75a0(notifications, &pos, rate_format, double(rate) + 0.05);
        notifications->color = 0xffffffff;
    }
    return 1;
}
