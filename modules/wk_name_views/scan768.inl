namespace lines768 {
__declspec(dllexport) const char* __fastcall f_4e4110(const char *p,int *remaining) {
    char current=*p;
    while (current != '\n' && current != '\r' && static_cast<const volatile char &>(*p) != '\f' && *remaining) { ++p; --*remaining; current=*p; }
    if (*remaining) while ((*p == '\n' || *p == '\r' || *p == '\f') && *remaining) { ++p; --*remaining; }
    return p;
}
__declspec(dllexport) const char* __fastcall f_5551b0(const char *p,int *remaining) {
    while (*p != '\n' && *p != '\r' && *remaining) { ++p; --*remaining; }
    if (*remaining) while ((*p == '\n' || *p == '\r') && *remaining) { ++p; --*remaining; }
    return p;
}
}
